from typing import Any
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

from agents.schemas import ProjectInput
from backend.data_sources.location_images import fetch_location_image
from backend.llm import is_gemini_configured
from components.ui import inject_light_theme, level_pill_html, render_section_header
from config import APP_NAME, APP_TAGLINE, PROJECT_CATEGORIES, SAMPLE_PROJECTS
from data.loaders import load_csv_bytes, load_json_bytes, load_pdf_bytes
from data.retrieval import EvidenceStore
from database.db import DatabaseManager
from reports.generate_report import generate_csv_report, generate_pdf_report
from simulation.category_impacts import build_plain_language_impacts
from visualizations.charts import build_scenario_bar_chart, build_timeline_comparison_chart
from visualizations.maps import build_folium_map
from workflow.graph import run_decision_workflow

st.set_page_config(
    page_title="TIME MACHINE | Environmental Decision Simulator",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_light_theme()

NAV_SECTIONS = [
    "A. EXPLORE",
    "B. MAKE A DECISION",
    "C. IMPACT ANALYSIS",
    "D. EXPLORE THE FUTURE",
    "E. REPORT",
]


def _get_db() -> DatabaseManager:
    if "tm_db" not in st.session_state:
        st.session_state["tm_db"] = DatabaseManager()
    return st.session_state["tm_db"]


def _init_state() -> None:
    if "nav_section" not in st.session_state:
        st.session_state["nav_section"] = "A. EXPLORE"
    if "decision_inputs" not in st.session_state:
        first_sample = next(iter(SAMPLE_PROJECTS.values()))
        st.session_state["decision_inputs"] = ProjectInput(**first_sample).model_dump()
    if "analysis_result" not in st.session_state:
        st.session_state["analysis_result"] = None
    if "last_run_id" not in st.session_state:
        st.session_state["last_run_id"] = None


def _run_analysis(inputs_dict: dict[str, Any]) -> dict[str, Any]:
    validated = ProjectInput(**inputs_dict).model_dump()
    progress = st.progress(0, text="Gathering location context...")
    status = st.empty()

    def on_step(idx: int, total: int, msg: str) -> None:
        progress.progress(min(95, int((idx / max(1, total)) * 90)), text=msg)
        status.caption(msg)

    try:
        res = run_decision_workflow(validated, on_step=on_step)
        progress.progress(100, text="Done.")
        status.empty()
        progress.empty()
        st.session_state["analysis_result"] = res
        st.session_state["last_run_id"] = _get_db().save_analysis(res)
        return res
    except Exception as exc:
        progress.empty()
        status.empty()
        st.error(f"Could not complete analysis: {exc}")
        return {}


_init_state()

with st.sidebar:
    st.markdown(f"## 🌿 {APP_NAME}")
    st.caption(APP_TAGLINE)
    st.divider()
    nav = st.radio(
        "Navigation",
        NAV_SECTIONS,
        index=NAV_SECTIONS.index(st.session_state["nav_section"]) if st.session_state["nav_section"] in NAV_SECTIONS else 0,
        label_visibility="collapsed",
    )
    if nav != st.session_state["nav_section"]:
        st.session_state["nav_section"] = nav

    st.divider()
    st.session_state["decision_inputs"]["use_llm"] = st.checkbox(
        "Use Gemini AI explanations", value=bool(st.session_state["decision_inputs"].get("use_llm", True))
    )
    st.caption(f"Mode: {'Gemini AI Ready' if is_gemini_configured() else 'Offline Deterministic Mode'}")

section = st.session_state["nav_section"]
inputs = st.session_state["decision_inputs"]
result = st.session_state.get("analysis_result")

# ---------------------------------------------------------------------------
# A. EXPLORE
# ---------------------------------------------------------------------------
if section == "A. EXPLORE":
    render_section_header(
        "TIME MACHINE — Explore a Decision & Its Surroundings",
        APP_TAGLINE,
    )

    c_sel, c_btn = st.columns([2.2, 1.0])
    with c_sel:
        sample_names = list(SAMPLE_PROJECTS.keys())
        chosen = st.selectbox("Choose a sample project to explore", sample_names)
    with c_btn:
        st.write("")
        if st.button("Load Selected Project", type="primary", use_container_width=True):
            st.session_state["decision_inputs"] = ProjectInput(**SAMPLE_PROJECTS[chosen]).model_dump()
            st.session_state["analysis_result"] = None
            st.rerun()

    inp = st.session_state["decision_inputs"]
    st.markdown(f"### {inp['project_name']} · *{inp['location']}*")
    st.write(inp.get("description", ""))

    # Simple Past -> Present -> Future timeline
    st.markdown("#### Simple Timeline: Past → Present → Future")
    t1, t2, t3 = st.columns(3)
    with t1:
        st.markdown(
            "<div class='tm-beige-box'><strong>PAST (Historical Context)</strong><br>"
            "Before the proposed change, local land, water, and settlements followed baseline seasonal patterns.</div>",
            unsafe_allow_html=True,
        )
    with t2:
        st.markdown(
            f"<div class='tm-beige-box'><strong>PRESENT (Today — {inp['start_year']})</strong><br>"
            f"Proposed {inp['category']} across ~{inp['scale_area_ha']:,.0f} ha at {inp['location']}.</div>",
            unsafe_allow_html=True,
        )
    with t3:
        st.markdown(
            "<div class='tm-beige-box'><strong>FUTURE (2030 – 2060)</strong><br>"
            "Outcomes depend on whether we proceed as planned, add safeguards, or pick a sustainable option.</div>",
            unsafe_allow_html=True,
        )

    col_map, col_photo = st.columns([1.25, 1.0])
    with col_map:
        st.markdown("#### Location & Current Surroundings")
        fmap = build_folium_map(
            float(inp.get("latitude", 19.4856)),
            float(inp.get("longitude", 75.3706)),
            inp["project_name"],
            inp["location"],
            inp["category"],
            float(inp.get("scale_area_ha", 500.0)),
        )
        st_folium(fmap, height=340, width=None)
    with col_photo:
        st.markdown("#### Location View")
        if "jayakwadi" in inp["location"].lower():
            img = fetch_location_image("Jayakwadi_Dam", "Jayakwadi Dam")
            if img.get("available") and img.get("image_url"):
                st.image(img["image_url"], caption=f"Real Photo · {img['attribution']}", use_container_width=True)
            else:
                st.info("Real location photo unavailable offline.")
        else:
            st.info(f"Coordinates: `{inp.get('latitude', 0):.4f}, {inp.get('longitude', 0):.4f}`. Open **MAKE A DECISION** to customize or analyse.")

    if st.button("Proceed to MAKE A DECISION →", type="primary"):
        st.session_state["nav_section"] = "B. MAKE A DECISION"
        st.rerun()

# ---------------------------------------------------------------------------
# B. MAKE A DECISION
# ---------------------------------------------------------------------------
elif section == "B. MAKE A DECISION":
    render_section_header(
        "Make a Decision",
        "Enter your proposed project details or load a sample project, then click ANALYSE MY DECISION.",
    )

    sample_choice = st.selectbox("Quick-fill from a sample project (optional)", ["Keep current inputs"] + list(SAMPLE_PROJECTS.keys()))
    if sample_choice != "Keep current inputs" and st.button("Apply Sample Project"):
        st.session_state["decision_inputs"] = ProjectInput(**SAMPLE_PROJECTS[sample_choice]).model_dump()
        st.rerun()

    with st.form("make_decision_form"):
        c1, c2 = st.columns(2)
        with c1:
            p_name = st.text_input("Project name", value=inputs.get("project_name", ""))
            location = st.text_input("Location", value=inputs.get("location", ""))
            cat_idx = PROJECT_CATEGORIES.index(inputs.get("category")) if inputs.get("category") in PROJECT_CATEGORIES else 0
            category = st.selectbox("Project category", PROJECT_CATEGORIES, index=cat_idx)
            scale_ha = st.number_input("Project size or affected area (hectares)", min_value=0.0, value=float(inputs.get("scale_area_ha", 500.0)), step=25.0)
        with c2:
            s_yr = st.number_input("Starting year", min_value=1990, max_value=2060, value=int(inputs.get("start_year", 2026)))
            c_yr = st.number_input("Expected completion year", min_value=1990, max_value=2080, value=int(inputs.get("completion_year", 2030)))
            lat = st.number_input("Latitude", value=float(inputs.get("latitude", 19.4856)), format="%.4f")
            lon = st.number_input("Longitude", value=float(inputs.get("longitude", 75.3706)), format="%.4f")

        objective = st.text_area("Main objective", value=inputs.get("description", ""), height=85)
        benefits = st.text_input("Expected benefits", value=inputs.get("benefits", ""))
        concerns = st.text_input("Known environmental concerns", value=inputs.get("concerns", ""))

        with st.expander("Optional Project Parameters (Water / Transport / Population)", expanded=False):
            p1, p2, p3 = st.columns(3)
            inflow = p1.number_input("Annual river inflow (MCM)", min_value=0.0, value=float(inputs.get("annual_inflow_mcm", 2170.0)), step=50.0)
            storage = p2.number_input("Proposed storage (MCM)", min_value=0.0, value=float(inputs.get("proposed_storage_mcm", 1020.0)), step=50.0)
            env_rel = p3.slider("Min environmental release (%)", 0, 100, int(inputs.get("environmental_release_pct", 25)))
            pop = st.number_input("Nearby / affected residents", min_value=0, value=int(inputs.get("affected_population", 500)), step=50)

        submitted = st.form_submit_button("ANALYSE MY DECISION", type="primary", use_container_width=True)

    with st.expander("Upload Supporting Files (PDF, CSV, JSON) — Optional", expanded=False):
        up = st.file_uploader("Upload report or dataset", type=["pdf", "csv", "json"])
        if up is not None:
            try:
                raw = up.read()
                parsed = load_pdf_bytes(raw, up.name) if up.name.lower().endswith(".pdf") else (
                    load_csv_bytes(raw, up.name) if up.name.lower().endswith(".csv") else load_json_bytes(raw, up.name)
                )
                added = EvidenceStore().add_chunks(parsed["chunks"], parsed["source_name"], parsed["format"])
                st.success(f"Added {added} evidence chunk(s) from {up.name}.")
            except Exception as exc:
                st.error(f"Could not read file: {exc}")

    if submitted:
        updated = dict(inputs)
        updated.update(
            {
                "project_name": p_name,
                "location": location,
                "category": category,
                "scale_area_ha": scale_ha,
                "start_year": int(s_yr),
                "completion_year": int(c_yr),
                "latitude": lat,
                "longitude": lon,
                "description": objective,
                "benefits": benefits,
                "concerns": concerns,
                "annual_inflow_mcm": inflow,
                "proposed_storage_mcm": storage,
                "environmental_release_pct": env_rel,
                "affected_population": pop,
            }
        )
        st.session_state["decision_inputs"] = updated
        _run_analysis(updated)
        st.session_state["nav_section"] = "C. IMPACT ANALYSIS"
        st.rerun()

# ---------------------------------------------------------------------------
# C. IMPACT ANALYSIS
# ---------------------------------------------------------------------------
elif section == "C. IMPACT ANALYSIS":
    render_section_header(
        "Impact Analysis",
        "Plain-language positive and negative consequences, surrounding changes, and transparent impact indicators.",
    )
    if not result:
        st.info("Click below to analyse your current project, or visit **MAKE A DECISION** first.")
        if st.button("ANALYSE MY DECISION", type="primary"):
            result = _run_analysis(inputs)
        else:
            st.stop()

    plain = result.get("plain_impacts") or build_plain_language_impacts(result["inputs"], result.get("sim_result", {}))

    st.markdown(f"### {result.get('project_name')} — *{result.get('location')}*")
    st.write(result.get("executive_summary", ""))

    # 1. Positive & Negative Impacts in words
    col_pos, col_neg = st.columns(2)
    with col_pos:
        st.markdown("#### Positive Impacts")
        for p in plain["positive_impacts"]:
            st.markdown(f"<div class='tm-pos-card'>✓ {p}</div>", unsafe_allow_html=True)
    with col_neg:
        st.markdown("#### Negative Impacts")
        for n in plain["negative_impacts"]:
            st.markdown(f"<div class='tm-neg-card'>! {n}</div>", unsafe_allow_html=True)

    st.divider()

    # 2. "HOW WILL THIS PLACE CHANGE?"
    st.markdown("### How Will This Place Change?")
    st.caption("Surrounding environment across 8 dimensions (illustrative/estimated screening, not guaranteed field telemetry).")
    stages = plain["surrounding_changes"]
    stage_tabs = st.tabs(["TODAY", "AFTER 10 YEARS", "AFTER 25 YEARS"])
    for tab, stage_name in zip(stage_tabs, ["TODAY", "AFTER 10 YEARS", "AFTER 25 YEARS"]):
        with tab:
            st.markdown(f"**{stages[stage_name]['summary']}**")
            dims = list(stages[stage_name]["dimensions"].items())
            d_left, d_right = st.columns(2)
            for idx, (k, v) in enumerate(dims):
                target = d_left if idx < 4 else d_right
                target.markdown(f"- **{k}:** {v}")

    st.divider()

    # 3. 6 Separate Impact Indicators (never combined into one misleading score)
    st.markdown("### Impact Indicators (Separate by Domain)")
    scores = plain["impact_scores"]
    s_cols = st.columns(3)
    for idx, sc in enumerate(scores):
        with s_cols[idx % 3]:
            pill = level_pill_html(sc["level"])
            st.markdown(
                f"""
                <div class="tm-score-card">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <strong>{sc['domain']}</strong> {pill}
                    </div>
                    <p style="font-size:0.86rem; margin:0.4rem 0 0.2rem 0;">{sc['explanation']}</p>
                    <div style="font-size:0.76rem; color:#52606D;">
                        <strong>Method:</strong> {sc['method']}<br>
                        <strong>Confidence:</strong> {sc['confidence']} · <em>{sc['provenance']}</em>
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

# ---------------------------------------------------------------------------
# D. EXPLORE THE FUTURE
# ---------------------------------------------------------------------------
elif section == "D. EXPLORE THE FUTURE":
    render_section_header(
        "Explore the Future (2030 – 2060)",
        "Compare Original Plan, Modified Plan, Sustainable Plan, and No Project. Future projections are conditional scenarios, not certainties.",
    )
    if not result:
        st.info("Run an analysis first to explore future scenarios.")
        if st.button("ANALYSE MY DECISION", type="primary"):
            result = _run_analysis(inputs)
        else:
            st.stop()

    plain = result.get("plain_impacts") or build_plain_language_impacts(result["inputs"], result.get("sim_result", {}))
    sel_year = st.select_slider("Select Future Year to Inspect", options=[2030, 2040, 2050, 2060], value=2040)
    st.markdown(f"<div class='tm-beige-box'><strong>What could happen by {sel_year}?</strong><br>{plain['future_explanation']}</div>", unsafe_allow_html=True)

    st.markdown("#### Side-by-Side Future Comparison")
    st.dataframe(pd.DataFrame(plain["future_comparisons"]), use_container_width=True, hide_index=True)

    series = result.get("timeline_series", [])
    if series:
        st.plotly_chart(build_timeline_comparison_chart(series), use_container_width=True)
        st.caption(
            "Explanation: The chart compares how environmental health could change from Past (1990) and Present (2025) "
            "through 2060 depending on whether we follow the Original Plan, add safeguards (Modified Plan), or pick the Sustainable Plan."
        )

    sc_df = pd.DataFrame(result.get("scenarios", []))
    numeric = [c for c in sc_df.columns if c not in ("scenario", "risk_level") and pd.api.types.is_numeric_dtype(sc_df[c])]
    if numeric:
        metric = st.selectbox("Compare Calculated Indicator", numeric)
        st.plotly_chart(build_scenario_bar_chart(result["scenarios"], metric), use_container_width=True)
        st.caption(f"Explanation: Shows the calculated screening estimate for `{metric.replace('_', ' ')}` across each option.")

# ---------------------------------------------------------------------------
# E. REPORT
# ---------------------------------------------------------------------------
elif section == "E. REPORT":
    render_section_header(
        "Readable Decision Report",
        "Complete plain-language summary, alternatives, mitigations, data sources, assumptions, and downloads.",
    )
    if not result:
        st.info("Run an analysis first to generate a report.")
        if st.button("ANALYSE MY DECISION", type="primary"):
            result = _run_analysis(inputs)
        else:
            st.stop()

    plain = result.get("plain_impacts") or build_plain_language_impacts(result["inputs"], result.get("sim_result", {}))
    ver = result.get("verification_output", {})

    st.markdown("#### 1. Project Overview & Current Condition")
    st.write(f"**Project:** {result.get('project_name')} | **Category:** {result.get('category')} | **Location:** {result.get('location')}")
    st.write(result.get("executive_summary", ""))
    st.write(result.get("research_output", {}).get("summary", ""))

    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### 2. Positive Impacts")
        for p in plain["positive_impacts"]:
            st.markdown(f"- {p}")
    with c2:
        st.markdown("#### 3. Negative Impacts")
        for n in plain["negative_impacts"]:
            st.markdown(f"- {n}")

    st.markdown("#### 4. Future Environmental Changes & Risks")
    st.write(plain["future_explanation"])
    for u in ver.get("uncertainty_notes", []):
        st.warning(u)

    st.markdown("#### 5. Better Alternatives & Recommended Mitigations")
    if result.get("alternatives"):
        st.dataframe(pd.DataFrame(result["alternatives"]), use_container_width=True, hide_index=True)
    for m in result.get("mitigations", []):
        st.success(m)

    st.markdown("#### 6. Data Sources, Assumptions & Missing Information")
    for v in ver.get("verified_items", []):
        st.markdown(f"- **Retrieved:** {v}")
    for miss in ver.get("missing_information", []):
        st.info(f"**Gap / Assumption:** {miss}")

    st.divider()
    d1, d2 = st.columns(2)
    safe_name = str(result.get("project_name", "time_machine")).lower().replace(" ", "_")[:35]
    with d1:
        st.download_button(
            "Download PDF Report",
            data=generate_pdf_report(result),
            file_name=f"{safe_name}_report.pdf",
            mime="application/pdf",
            type="primary",
            use_container_width=True,
        )
    with d2:
        st.download_button(
            "Download Scenario CSV",
            data=generate_csv_report(result),
            file_name=f"{safe_name}_scenarios.csv",
            mime="text/csv",
            use_container_width=True,
        )

    st.divider()
    st.markdown("#### Saved Project History (SQLite)")
    runs = _get_db().list_recent_runs(limit=10)
    if runs:
        st.dataframe(pd.DataFrame(runs), use_container_width=True, hide_index=True)
