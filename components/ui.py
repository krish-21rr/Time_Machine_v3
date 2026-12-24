import streamlit as st
from config import COLORS


def inject_light_theme() -> None:
    """Apply the clean off-white, deep forest green, and muted beige theme."""
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700&display=swap');

        .stApp {{
            background-color: {COLORS['bg']};
            color: {COLORS['text']};
            font-family: 'Inter', system-ui, sans-serif;
        }}

        h1, h2, h3, h4 {{
            font-family: 'Plus Jakarta Sans', 'Inter', sans-serif !important;
            color: {COLORS['primary']} !important;
            letter-spacing: -0.015em;
        }}

        section[data-testid="stSidebar"] {{
            background-color: {COLORS['surface']};
            border-right: 1px solid {COLORS['border']};
        }}

        .tm-header {{
            background-color: {COLORS['surface']};
            border: 1px solid {COLORS['border']};
            border-left: 5px solid {COLORS['primary']};
            border-radius: 12px;
            padding: 1.25rem 1.5rem;
            margin-bottom: 1.1rem;
            box-shadow: 0 2px 8px rgba(27, 67, 50, 0.05);
        }}

        .tm-beige-box {{
            background-color: {COLORS['beige']};
            border: 1px solid {COLORS['border']};
            border-radius: 12px;
            padding: 1rem 1.2rem;
            margin-bottom: 0.85rem;
        }}

        .tm-pos-card {{
            background-color: {COLORS['pos_bg']};
            border: 1px solid {COLORS['pos_border']};
            border-left: 4px solid {COLORS['pos_text']};
            color: {COLORS['pos_text']};
            border-radius: 10px;
            padding: 0.85rem 1rem;
            margin-bottom: 0.6rem;
        }}

        .tm-neg-card {{
            background-color: {COLORS['neg_bg']};
            border: 1px solid {COLORS['neg_border']};
            border-left: 4px solid {COLORS['neg_text']};
            color: {COLORS['neg_text']};
            border-radius: 10px;
            padding: 0.85rem 1rem;
            margin-bottom: 0.6rem;
        }}

        .tm-score-card {{
            background-color: {COLORS['surface']};
            border: 1px solid {COLORS['border']};
            border-radius: 10px;
            padding: 0.9rem 1rem;
            margin-bottom: 0.65rem;
            box-shadow: 0 1px 4px rgba(0, 0, 0, 0.03);
        }}

        .tm-pill {{
            display: inline-block;
            padding: 0.16rem 0.6rem;
            border-radius: 999px;
            font-size: 0.74rem;
            font-weight: 600;
        }}
        .tm-pill-low {{ background: #DCFCE7; color: #166534; }}
        .tm-pill-mod {{ background: #FEF3C7; color: #92400E; }}
        .tm-pill-high {{ background: #FEE2E2; color: #991B1B; }}
        .tm-pill-unc {{ background: {COLORS['unc_bg']}; color: {COLORS['unc_text']}; }}

        div.stButton > button[kind="primary"] {{
            background-color: {COLORS['primary']} !important;
            border-color: {COLORS['primary']} !important;
            color: #FFFFFF !important;
            font-weight: 600;
            border-radius: 8px;
        }}
        div.stButton > button[kind="primary"]:hover {{
            background-color: {COLORS['secondary']} !important;
            border-color: {COLORS['secondary']} !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_section_header(title: str, subtitle: str) -> None:
    st.markdown(
        f"""
        <div class="tm-header">
            <h2 style="margin:0; font-size:1.55rem;">{title}</h2>
            <p style="margin:0.3rem 0 0 0; color:#52606D; font-size:0.95rem;">{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def level_pill_html(level: str) -> str:
    lv = (level or "").lower()
    if "low" in lv:
        return f'<span class="tm-pill tm-pill-low">{level}</span>'
    if "moderate" in lv:
        return f'<span class="tm-pill tm-pill-mod">{level}</span>'
    if "high" in lv or "critical" in lv:
        return f'<span class="tm-pill tm-pill-high">{level}</span>'
    return f'<span class="tm-pill tm-pill-unc">{level}</span>'
