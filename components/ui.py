import streamlit as st
from config import COLORS


def inject_light_forest_theme() -> None:
    """Apply an off-white, deep forest green, and dark charcoal editorial theme."""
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
            letter-spacing: -0.02em;
        }}

        section[data-testid="stSidebar"] {{
            background-color: #FFFFFF;
            border-right: 1px solid {COLORS['border']};
        }}

        .tm-banner {{
            background-color: {COLORS['surface']};
            border: 1px solid {COLORS['border']};
            border-left: 5px solid {COLORS['primary']};
            border-radius: 12px;
            padding: 1.35rem 1.6rem;
            margin-bottom: 1.2rem;
            box-shadow: 0 2px 10px rgba(27, 67, 50, 0.05);
        }}

        .tm-card {{
            background-color: {COLORS['surface']};
            border: 1px solid {COLORS['border']};
            border-radius: 12px;
            padding: 1rem 1.2rem;
            margin-bottom: 0.75rem;
            box-shadow: 0 1px 6px rgba(15, 23, 42, 0.04);
            transition: box-shadow 0.2s ease, transform 0.2s ease;
        }}
        .tm-card:hover {{
            box-shadow: 0 4px 14px rgba(27, 67, 50, 0.09);
            transform: translateY(-1px);
        }}

        .tm-metric-label {{
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: {COLORS['muted_text']};
            font-weight: 600;
        }}
        .tm-metric-val {{
            font-size: 1.55rem;
            font-weight: 700;
            color: {COLORS['primary']};
            margin-top: 0.15rem;
        }}
        .tm-metric-sub {{
            font-size: 0.80rem;
            color: {COLORS['accent']};
            margin-top: 0.15rem;
        }}

        .tm-pill {{
            display: inline-block;
            padding: 0.2rem 0.65rem;
            border-radius: 999px;
            font-size: 0.75rem;
            font-weight: 600;
        }}
        .tm-pill-green {{ background: #DCFCE7; color: #166534; }}
        .tm-pill-amber {{ background: #FEF3C7; color: #92400E; }}
        .tm-pill-red   {{ background: #FEE2E2; color: #991B1B; }}
        .tm-pill-grey  {{ background: #E2E8F0; color: #475569; }}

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
        <div class="tm-banner">
            <h2 style="margin:0; font-size:1.55rem;">{title}</h2>
            <p style="margin:0.35rem 0 0 0; color:#52606D; font-size:0.95rem;">{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_stat_card(label: str, value: str, sub: str = "") -> None:
    st.markdown(
        f"""
        <div class="tm-card">
            <div class="tm-metric-label">{label}</div>
            <div class="tm-metric-val">{value}</div>
            <div class="tm-metric-sub">{sub}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def risk_badge_html(risk: str) -> str:
    r = (risk or "").lower()
    if r == "low":
        return '<span class="tm-pill tm-pill-green">Low Risk</span>'
    if r == "moderate":
        return '<span class="tm-pill tm-pill-amber">Possible Concern</span>'
    if r == "high":
        return '<span class="tm-pill tm-pill-red">Significant Risk</span>'
    return '<span class="tm-pill tm-pill-grey">Insufficient Data</span>'
