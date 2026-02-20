import streamlit as st
import anthropic
import base64
import json
import re

# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Dream Room Visualizer",
    page_icon="🏠",
    layout="wide",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;700;900&family=DM+Sans:wght@300;400;500&display=swap');

:root {
    --bg: #0d0d12;
    --surface: #16161f;
    --border: #2a2a3a;
    --accent: #c8a96e;
    --accent2: #7c6af5;
    --text: #e8e6f0;
    --muted: #888;
}

html, body, [data-testid="stAppViewContainer"] {
    background: var(--bg) !important;
    color: var(--text) !important;
    font-family: 'DM Sans', sans-serif;
}

[data-testid="stHeader"], [data-testid="stToolbar"] { background: transparent !important; }
[data-testid="stSidebar"] { display: none; }

h1, h2, h3 { font-family: 'Playfair Display', serif; }

.hero {
    text-align: center;
    padding: 3rem 1rem 2rem;
    position: relative;
}
.hero::before {
    content: '';
    position: absolute;
    inset: 0;
    background: radial-gradient(ellipse at 50% 0%, rgba(124,106,245,0.15) 0%, transparent 70%);
    pointer-events: none;
}
.hero-title {
    font-family: 'Playfair Display', serif;
    font-size: clamp(2.5rem, 6vw, 4.5rem);
    font-weight: 900;
    background: linear-gradient(135deg, #c8a96e 0%, #e8d5a3 40%, #7c6af5 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    line-height: 1.1;
    margin-bottom: 0.5rem;
}
.hero-sub {
    color: var(--muted);
    font-size: 1.1rem;
    letter-spacing: 0.05em;
    text-transform: uppercase;
}

.card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 1.75rem;
    margin-bottom: 1rem;
}
.card-title {
    font-family: 'Playfair Display', serif;
    font-size: 1.1rem;
    color: var(--accent);
    margin-bottom: 1rem;
    letter-spacing: 0.02em;
}

/* Style Chips */
.style-grid {
    display: flex;
    flex-wrap: wrap;
    gap: 0.6rem;
    margin-top: 0.5rem;
}
.style-chip {
    padding: 0.45rem 1rem;
    border-radius: 99px;
    border: 1px solid var(--border);
    background: var(--bg);
    color: var(--muted);
    font-size: 0.85rem;
    cursor: pointer;
    transition: all 0.2s;
}
.style-chip:hover, .style-chip.active {
    border-color: var(--accent);
    color: var(--accent);
    background: rgba(200,169,110,0.08);
}

/* Streamlit overrides */
div[data-testid="stSelectbox"] > div, div[data-testid="stTextInput"] > div > div,
div[data-testid="stNumberInput"] > div > div {
    background: var(--bg) !important;
    border-color: var(--border) !important;
    color: var(--text) !important;
    border-radius: 10px !important;
}
label[data-testid="stWidgetLabel"] { color: var(--muted) !important; font-size: 0.85rem !important; }

div[data-testid="stButton"] > button {
    background: linear-gradient(135deg, #c8a96e, #a88a50) !important;
    color: #0d0d12 !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: 1rem !important;
    padding: 0.7rem 2rem !important;
    width: 100% !important;
    letter-spacing: 0.03em;
    transition: opacity 0.2s !important;
}
div[data-testid="stButton"] > button:hover { opacity: 0.88 !important; }

.result-frame {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 20px;
    overflow: hidden;
    position: relative;
}
.result-label {
    position: absolute;
    top: 1rem; left: 1rem;
    background: rgba(13,13,18,0.8);
    backdrop-filter: blur(8px);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 0.35rem 0.75rem;
    font-size: 0.78rem;
    color: var(--accent);
    letter-spacing: 0.05em;
    text-transform: uppercase;
}
.room-specs {
    display: flex;
    gap: 1.5rem;
    flex-wrap: wrap;
    margin-top: 1rem;
    padding: 1rem 1.5rem;
    background: rgba(200,169,110,0.05);
    border-radius: 12px;
    border: 1px solid rgba(200,169,110,0.15);
}
.spec-item { text-align: center; }
.spec-value { font-size: 1.3rem; font-weight: 700; color: var(--accent); font-family: 'Playfair Display', serif; }
.spec-label { font-size: 0.75rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.05em; }

div[data-testid="stSpinner"] > div { border-top-color: var(--accent) !important; }

div[data-testid="stSlider"] > div > div { background: var(--accent) !important; }
</style>
""", unsafe_allow_html=True)

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="hero-title">Dream Room Visualizer</div>
    <div class="hero-sub">Design your perfect space with AI</div>
</div>
""", unsafe_allow_html=True)

# ── Layout ────────────────────────────────────────────────────────────────────
col_left, col_right = st.columns([1, 1.6], gap="large")

STYLES = [
    ("🌙", "Cyberpunk"),
    ("🌿", "Boho"),
    ("🏛️", "Japandi"),
    ("✨", "Art Deco"),
    ("🌊", "Coastal"),
    ("🔥", "Industrial"),
    ("🌸", "Cottagecore"),
    ("🚀", "Sci-Fi"),
    ("🎨", "Mid-Century Modern"),
    ("❄️", "Scandinavian"),
    ("🌙", "Dark Academia"),
    ("🎭", "Maximalist"),
]

ROOM_TYPES = ["Living Room", "Bedroom", "Home Office", "Kitchen", "Dining Room", "Bathroom", "Studio Apartment"]
LIGHTING = ["Natural Daylight", "Warm Evening", "Golden Hour", "Moody Night", "Bright & Airy"]
VIEW_ANGLES = ["Eye Level", "Isometric", "Corner View", "Wide Angle"]

with col_left:
    st.markdown('<div class="card"><div class="card-title">📐 Room Dimensions</div>', unsafe_allow_html=True)
    room_type = st.selectbox("Room Type", ROOM_TYPES, label_visibility="visible")
    c1, c2, c3 = st.columns(3)
    with c1:
        width = st.number_input("Width (ft)", min_value=6, max_value=50, value=14)
    with c2:
        length = st.number_input("Length (ft)", min_value=6, max_value=60, value=18)
    with c3:
        height = st.number_input("Height (ft)", min_value=7, max_value=20, value=9)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="card"><div class="card-title">🎨 Interior Style</div>', unsafe_allow_html=True)
    if "selected_style" not in st.session_state:
        st.session_state.selected_style = "Cyberpunk"
    
    # Style radio rendered as buttons via columns
    cols = st.columns(3)
    for i, (emoji, style) in enumerate(STYLES):
        with cols[i % 3]:
            if st.button(f"{emoji} {style}", key=f"style_{style}",
                         type="primary" if st.session_state.selected_style == style else "secondary"):
                st.session_state.selected_style = style

    custom_style = st.text_input("Or describe your own style…", placeholder="e.g. Elvish forest sanctuary")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="card"><div class="card-title">⚙️ Render Settings</div>', unsafe_allow_html=True)
    lighting = st.selectbox("Lighting Mood", LIGHTING)
    view_angle = st.selectbox("Camera Angle", VIEW_ANGLES)
    extra_details = st.text_area("Special requests (optional)", placeholder="Large windows, plants everywhere, exposed brick…", height=80)
    st.markdown('</div>', unsafe_allow_html=True)

    generate = st.button("✨  Generate My Dream Room")

# ── Right Panel ───────────────────────────────────────────────────────────────
with col_right:
    active_style = custom_style.strip() if custom_style.strip() else st.session_state.selected_style

    if generate:
        prompt = f"""Create a stunning, photorealistic 3D-rendered interior design visualization. 

Room: {room_type}
Dimensions: {width}ft wide × {length}ft long × {height}ft ceiling height
Style: {active_style}
Lighting: {lighting}
Camera angle: {view_angle}
Additional details: {extra_details if extra_details else 'None'}

Generate a high-quality architectural visualization that looks like a professional interior design render. Show realistic furniture, materials, textures, and lighting that perfectly embody the {active_style} aesthetic. The image should feel like it came from a luxury interior design magazine or a professional 3D rendering studio. Include relevant decor, wall treatments, flooring, and ambient details that bring the style to life."""

        with st.spinner("Rendering your dream room…"):
            try:
                client = anthropic.Anthropic()
                
                # Use Claude to generate a detailed description, then we'll display it beautifully
                # Since we can't call image generation directly, we use Claude to create
                # an extremely detailed visual description and use it to build a rich UI
                response = client.messages.create(
                    model="claude-sonnet-4-20250514",
                    max_tokens=1500,
                    messages=[{
                        "role": "user",
                        "content": f"""You are an expert interior designer and 3D visualization artist. 
                        
A client wants to visualize their dream room. Create an extremely detailed, vivid description of what this room would look like as a professional 3D render. Format your response as JSON with these fields:
- "scene_description": 2-3 sentence overall scene description (what you see when you first look at the render)
- "key_furniture": list of 5-6 main furniture pieces with material/color details  
- "color_palette": list of 4-5 colors with hex codes (authentic to the style)
- "materials": list of 4 main materials/textures used
- "lighting_details": description of lighting setup
- "focal_point": the most striking visual element
- "mood": one evocative sentence capturing the feeling
- "style_elements": list of 5 specific design elements that define this style in this room
- "pro_tips": 2 interior design tips for this style

Room details:
- Type: {room_type}
- Dimensions: {width}ft × {length}ft × {height}ft ceiling
- Style: {active_style}
- Lighting: {lighting}
- Camera: {view_angle}
- Special requests: {extra_details if extra_details else 'None'}

Respond ONLY with valid JSON, no markdown."""
                    }]
                )
                
                raw = response.content[0].text.strip()
                # Strip markdown fences if present
                raw = re.sub(r'^```json\s*', '', raw)
                raw = re.sub(r'^```\s*', '', raw)
                raw = re.sub(r'\s*```$', '', raw)
                data = json.loads(raw)
                
                # ── Display Room Concept ──────────────────────────────────
                st.markdown(f"""
                <div class="result-frame" style="padding: 2rem;">
                    <div class="result-label">AI Design Concept · {active_style}</div>
                    <br/><br/>
                    <h2 style="font-family:'Playfair Display',serif; font-size:1.6rem; color:#e8e6f0; margin-bottom:0.5rem;">
                        {active_style} {room_type}
                    </h2>
                    <p style="color:#aaa; line-height:1.7; margin-bottom:1.5rem;">
                        {data.get('scene_description','')}
                    </p>
                    <div style="background:rgba(200,169,110,0.06); border:1px solid rgba(200,169,110,0.2); 
                                border-radius:12px; padding:1rem 1.25rem; margin-bottom:1.25rem;">
                        <div style="color:#c8a96e; font-size:0.75rem; text-transform:uppercase; 
                                    letter-spacing:0.08em; margin-bottom:0.4rem;">✦ Focal Point</div>
                        <div style="color:#e8e6f0;">{data.get('focal_point','')}</div>
                    </div>
                    <div style="background:rgba(124,106,245,0.06); border:1px solid rgba(124,106,245,0.2); 
                                border-radius:12px; padding:1rem 1.25rem; margin-bottom:1.5rem;">
                        <div style="color:#7c6af5; font-size:0.75rem; text-transform:uppercase; 
                                    letter-spacing:0.08em; margin-bottom:0.4rem;">✦ Mood</div>
                        <div style="color:#e8e6f0; font-style:italic;">{data.get('mood','')}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

                # Color Palette
                palette = data.get("color_palette", [])
                if palette:
                    st.markdown('<div class="card"><div class="card-title">🎨 Color Palette</div>', unsafe_allow_html=True)
                    pal_cols = st.columns(len(palette))
                    for i, color in enumerate(palette):
                        # Extract hex if present
                        hex_match = re.search(r'#([A-Fa-f0-9]{6})', str(color))
                        hex_color = f"#{hex_match.group(1)}" if hex_match else "#888"
                        name = re.sub(r'#[A-Fa-f0-9]{6}', '', str(color)).strip(' -()')
                        with pal_cols[i]:
                            st.markdown(f"""
                            <div style="text-align:center;">
                                <div style="width:100%; height:56px; background:{hex_color}; 
                                            border-radius:10px; margin-bottom:0.4rem;
                                            border:1px solid rgba(255,255,255,0.08);"></div>
                                <div style="font-size:0.7rem; color:#888;">{hex_color}</div>
                                <div style="font-size:0.75rem; color:#bbb; margin-top:2px;">{name[:18]}</div>
                            </div>""", unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)

                # Two columns for details
                d1, d2 = st.columns(2)
                with d1:
                    st.markdown('<div class="card"><div class="card-title">🛋️ Key Furniture</div>', unsafe_allow_html=True)
                    for item in data.get("key_furniture", []):
                        st.markdown(f"<div style='padding:0.3rem 0; border-bottom:1px solid #1e1e2a; color:#ccc; font-size:0.9rem;'>• {item}</div>", unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)

                with d2:
                    st.markdown('<div class="card"><div class="card-title">🏗️ Materials & Style</div>', unsafe_allow_html=True)
                    for m in data.get("materials", []):
                        st.markdown(f"<div style='padding:0.3rem 0; border-bottom:1px solid #1e1e2a; color:#ccc; font-size:0.9rem;'>• {m}</div>", unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)

                # Style elements
                elements = data.get("style_elements", [])
                if elements:
                    st.markdown('<div class="card"><div class="card-title">✨ Defining Style Elements</div>', unsafe_allow_html=True)
                    ecols = st.columns(min(3, len(elements)))
                    for i, el in enumerate(elements):
                        with ecols[i % 3]:
                            st.markdown(f"""<div style="background:rgba(124,106,245,0.07); border:1px solid rgba(124,106,245,0.18);
                                            border-radius:8px; padding:0.6rem 0.8rem; font-size:0.85rem; color:#c0b8e8; margin-bottom:0.5rem;">
                                            {el}</div>""", unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)

                # Pro tips
                tips = data.get("pro_tips", [])
                if tips:
                    st.markdown('<div class="card"><div class="card-title">💡 Designer Tips</div>', unsafe_allow_html=True)
                    for tip in tips:
                        st.markdown(f"""<div style="display:flex; gap:0.75rem; margin-bottom:0.75rem;">
                            <span style="color:#c8a96e; font-size:1.2rem; line-height:1.4;">→</span>
                            <span style="color:#ccc; font-size:0.9rem; line-height:1.6;">{tip}</span>
                        </div>""", unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)

                # Room specs bar
                st.markdown(f"""
                <div class="room-specs">
                    <div class="spec-item"><div class="spec-value">{width}×{length}</div><div class="spec-label">Footprint (ft)</div></div>
                    <div class="spec-item"><div class="spec-value">{height}'</div><div class="spec-label">Ceiling Height</div></div>
                    <div class="spec-item"><div class="spec-value">{width*length}</div><div class="spec-label">Sq Footage</div></div>
                    <div class="spec-item"><div class="spec-value">{active_style}</div><div class="spec-label">Design Style</div></div>
                    <div class="spec-item"><div class="spec-value">{lighting.split()[0]}</div><div class="spec-label">Lighting</div></div>
                </div>
                """, unsafe_allow_html=True)

            except json.JSONDecodeError:
                st.error("Couldn't parse design data. Please try again.")
            except Exception as e:
                st.error(f"Error: {e}")

    else:
        # Placeholder state
        st.markdown(f"""
        <div class="result-frame" style="min-height: 480px; display:flex; align-items:center; justify-content:center; flex-direction:column; gap:1.5rem; padding:3rem;">
            <div style="font-size:5rem; opacity:0.3;">🏠</div>
            <div style="text-align:center;">
                <div style="font-family:'Playfair Display',serif; font-size:1.5rem; color:#555; margin-bottom:0.5rem;">
                    Your Dream Room Awaits
                </div>
                <div style="color:#444; font-size:0.9rem; max-width:300px; line-height:1.6;">
                    Configure your room dimensions and pick a style, then hit Generate to see your personalized AI interior design concept.
                </div>
            </div>
            <div style="display:flex; gap:0.75rem; flex-wrap:wrap; justify-content:center; max-width:400px;">
                {"".join(f'<div style="padding:0.3rem 0.8rem; border:1px solid #222; border-radius:99px; color:#444; font-size:0.8rem;">{e} {s}</div>' for e,s in STYLES[:6])}
            </div>
        </div>
        """, unsafe_allow_html=True)