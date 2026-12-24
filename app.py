from typing import Any
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

from agents.schemas import ProjectInput, extract_structured_from_description
from backend.llm import is_gemini_configured
from components.ui import inject_light_forest_theme, render_section_header, render_stat_card, risk_badge_html
from config import APP_NAME, APP_TAGLINE, CTA_TEXT, EXAMPLE_DECISIONS, PROJECT_CATEGORIES
from data.loaders import load_csv_bytes, load_json_bytes, load_pdf_bytes, load_webpage_url
from data.retrieval import EvidenceStore
from database.db import DatabaseManager
from reports.generate_report import generate_csv_report, generate_pdf_report
from simulation.environmental_model import run_category_simulation
from visualizations.charts import (
    build_nasa_monthly_precip_chart,
    build_scenario_bar_chart,
    build_timeline_comparison_chart,
)
from visualizations.maps import build_folium_map

st.set_page_config(
    page_title="TIME MACHINE — Environmental Decision Intelligence",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_light_forest_theme()

NAV_SECTIONS = [
    "A. Overview",
    "B. New Decision",
    "C. Environmental Analysis",
    "D. Future Scenarios",
    "E. Alternative Solutions",
    "F. Reports and History",
]


def _get_db() -> DatabaseManager:
    if "tm_db" not in st.session_state:
        st.session_state["tm_db"] = DatabaseManager()
    return st.session_state["tm_db"]


def _init_state() -> None:
    if "nav_section" not in st.session_state:
        st.session_state["nav_section"] = "A. Overview"
    if "decision_inputs" not in st.session_state:
        default_ex = EXAMPLE_DECISIONS["Dam on Godavari River (Jayakwadi Pilot)"]
        st.session_state["decision_inputs"] = ProjectInput(**default_ex).model_dump()
    if "analysis_result" not in st.session_state:
        st.session_state["analysis_result"] = None
    if "last_run_id" not in st.session_state:
        st.session_state["last_run_id"] = None


def _run_analysis(inputs_dict: dict[str, Any]) -> dict[str, Any]:
    from workflow.graph import run_decision_workflow

    validated = ProjectInput(**inputs_dict).model_dump()
    progress = st.progress(0, text="Starting environmental analysis...")
    status = st.empty()

    def on_step(idx: int, total: int, msg: str) -> None:
        progress.progress(min(95, int((idx / max(1, total)) * 90)), text=msg)
        status.caption(msg)

    try:
        res = run_decision_workflow(validated, on_step=on_step)
        progress.progress(100, text="Analysis complete.")
        status.empty()
        progress.empty()
        st.session_state["analysis_result"] = res
        run_id = _get_db().save_analysis(res)
        st.session_state["last_run_id"] = run_id
        return res
    except Exception as exc:
        progress.empty()
        status.empty()
        st.error(f"Analysis could not be completed: {exc}")
        return {}


_init_state()

with st.sidebar:
    st.markdown(f"### 🌿 {APP_NAME}")
    st.caption(APP_TAGLINE)
    st.divider()
    choice = st.radio(
        "Navigation",
        NAV_SECTIONS,
        index=NAV_SECTIONS.index(st.session_state["nav_section"])
        if st.session_state["nav_section"] in NAV_SECTIONS
        else 0,
        label_visibility="collapsed",
    )
    if choice != st.session_state["nav_section"]:
        st.session_state["nav_section"] = choice

    st.divider()
    ai_status = "Gemini AI Ready" if is_gemini_configured() else "Offline Scientific Mode"
    st.caption(f"**Engine Status:** {ai_status}")
    st.session_state["decision_inputs"]["use_llm"] = st.checkbox(
        "Use Gemini AI explanations", value=bool(st.session_state["decision_inputs"].get("use_llm", True))
    )

section = st.session_state["nav_section"]
inputs = st.session_state["decision_inputs"]
result = st.session_state.get("analysis_result")

# ---------------------------------------------------------------------------
# A. OVERVIEW
# ---------------------------------------------------------------------------
if section == "A. Overview":
    render_section_header(
        APP_NAME,
        "Understand how today's development and environmental decisions shape the future.",
    )
    st.markdown(f"### {CTA_TEXT}")
    st.write(
        "TIME MACHINE combines real environmental baselines (NASA POWER, World Bank, and regional water portals), "
        "transparent scientific models, and structured AI analysis to compare decisions across **Past**, **Present**, and **Future**."
    )

    q1, q2, q3 = st.columns(3)
    with q1:
        render_stat_card("Past & Present", "Real Baselines", "Historical & current climate, water, and land data")
    with q2:
        render_stat_card("2030 – 2060", "Future Scenarios", "Compare Do Nothing, Original, Modified & Sustainable paths")
    with q3:
        render_stat_card("Solutions", "Clear Trade-Offs", "Practical mitigations with transparent uncertainty")

    if st.button("Enter a New Decision →", type="primary"):
        st.session_state["nav_section"] = "B. New Decision"
        st.rerun()

    st.divider()
    st.markdown("#### Example Decisions You Can Explore")
    ex_cols = st.columns(len(EXAMPLE_DECISIONS))
    for col, (title, payload) in zip(ex_cols, EXAMPLE_DECISIONS.items()):
        with col:
            st.markdown(f"**{title}**")
            st.caption(payload["description"])
            if st.button(f"Load Example", key=f"ex_{title}", use_container_width=True):
                st.session_state["decision_inputs"] = ProjectInput(**payload).model_dump()
                st.session_state["nav_section"] = "B. New Decision"
                st.rerun()

# ---------------------------------------------------------------------------
# B. NEW DECISION
# ---------------------------------------------------------------------------
elif section == "B. New Decision":
    render_section_header(
        "New Decision",
        "Describe your proposed project in plain language or adjust structured parameters.",
    )

    nl_desc = st.text_area(
        "Describe your proposal in natural language",
        value=inputs.get("description", ""),
        height=95,
        help="Example: 'The government proposes constructing a dam on a river to improve irrigation and electricity production.'",
    )
    extracted = extract_structured_from_description(nl_desc)
    st.caption(
        f"Detected category suggestion: **{extracted['suggested_category']}** · "
        f"Key assumptions to confirm: {', '.join(extracted['missing_assumptions_to_confirm'])}"
    )

    with st.form("decision_entry_form"):
        c1, c2 = st.columns(2)
        with c1:
            p_name = st.text_input("Project name", value=inputs.get("project_name", ""))
            cat_idx = PROJECT_CATEGORIES.index(inputs.get("category", "Water and dams")) if inputs.get("category") in PROJECT_CATEGORIES else 0
            category = st.selectbox("Project category", PROJECT_CATEGORIES, index=cat_idx)
            location = st.text_input("Project location", value=inputs.get("location", ""))
            scale_ha = st.number_input("Project scale or area (hectares)", min_value=0.0, value=float(inputs.get("scale_area_ha", 3500.0)), step=50.0)
        with c2:
            lat = st.number_input("Latitude", value=float(inputs.get("latitude", 19.4856)), format="%.4f")
            lon = st.number_input("Longitude", value=float(inputs.get("longitude", 75.3706)), format="%.4f")
            s_yr = st.number_input("Expected starting year", min_value=1990, max_value=2060, value=int(inputs.get("start_year", 2026)))
            c_yr = st.number_input("Expected completion year", min_value=1990, max_value=2080, value=int(inputs.get("completion_year", 2031)))

        benefits = st.text_input("Expected benefits", value=inputs.get("benefits", ""))
        concerns = st.text_input("Known environmental concerns", value=inputs.get("concerns", ""))

        with st.expander("Confirm Key Model Parameters", expanded=True):
            if "water" in category.lower() or "dam" in category.lower():
                w1, w2, w3, w4 = st.columns(4)
                inflow = w1.number_input("Annual river inflow (MCM)", min_value=0.0, value=float(inputs.get("annual_inflow_mcm", 2170.0)), step=50.0)
                storage = w2.number_input("Reservoir storage (MCM)", min_value=0.0, value=float(inputs.get("proposed_storage_mcm", 1020.0)), step=50.0)
                downstream = w3.number_input("Baseline downstream (MCM)", min_value=0.0, value=float(inputs.get("baseline_downstream_mcm", 1450.0)), step=50.0)
                env_pct = w4.slider("Min environmental release (%)", 0, 100, int(inputs.get("environmental_release_pct", 30)))
            elif "transport" in category.lower():
                t1, t2 = st.columns(2)
                vkm = t1.number_input("Annual vehicle-km", min_value=0.0, value=float(inputs.get("annual_vehicle_km", 3200000.0)), step=50000.0)
                ef = t2.number_input("Emissions factor (kg CO2e/vkm)", min_value=0.0, value=float(inputs.get("emission_factor_kg_per_vehicle_km", 0.21)), step=0.01)
            else:
                pop = st.number_input("Nearby / affected residents", min_value=0, value=int(inputs.get("affected_population", 500)), step=50)

        analyse_clicked = st.form_submit_button("ANALYSE MY DECISION", type="primary", use_container_width=True)

    with st.expander("Upload Supporting Evidence (PDF, CSV, JSON, or Webpage) — Indexed in ChromaDB", expanded=False):
        up_file = st.file_uploader("Upload report or dataset", type=["pdf", "csv", "json"])
        if up_file is not None:
            try:
                raw = up_file.read()
                if up_file.name.lower().endswith(".pdf"):
                    parsed = load_pdf_bytes(raw, up_file.name)
                elif up_file.name.lower().endswith(".csv"):
                    parsed = load_csv_bytes(raw, up_file.name)
                else:
                    parsed = load_json_bytes(raw, up_file.name)
                store = EvidenceStore()
                added = store.add_chunks(parsed["chunks"], parsed["source_name"], parsed["format"])
                st.success(f"Indexed {added} evidence chunk(s) from {up_file.name} into ChromaDB.")
            except Exception as exc:
                st.error(f"Could not ingest file: {exc}")

        web_url = st.text_input("Or index a public research webpage URL")
        if web_url and st.button("Fetch & Index Webpage"):
            try:
                parsed_w = load_webpage_url(web_url)
                added = EvidenceStore().add_chunks(parsed_w["chunks"], parsed_w["source_name"], "Webpage", web_url)
                st.success(f"Indexed {added} chunk(s) from {parsed_w['source_name']}.")
            except Exception as exc:
                st.error(f"Could not fetch webpage: {exc}")

    if analyse_clicked:
        new_inp = dict(inputs)
        new_inp.update(
            {
                "project_name": p_name,
                "category": category,
                "description": nl_desc,
                "location": location,
                "scale_area_ha": scale_ha,
                "latitude": lat,
                "longitude": lon,
                "start_year": int(s_yr),
                "completion_year": int(c_yr),
                "benefits": benefits,
                "concerns": concerns,
            }
        )
        if "water" in category.lower() or "dam" in category.lower():
            new_inp.update(
                {
                    "annual_inflow_mcm": inflow,
                    "proposed_storage_mcm": storage,
                    "baseline_downstream_mcm": downstream,
                    "environmental_release_pct": env_pct,
                }
            )
        elif "transport" in category.lower():
            new_inp.update({"annual_vehicle_km": vkm, "emission_factor_kg_per_vehicle_km": ef})
        else:
            new_inp.update({"affected_population": pop})

        st.session_state["decision_inputs"] = new_inp
        _run_analysis(new_inp)
        st.session_state["nav_section"] = "C. Environmental Analysis"
        st.rerun()

# ---------------------------------------------------------------------------
# C. ENVIRONMENTAL ANALYSIS
# ---------------------------------------------------------------------------
elif section == "C. Environmental Analysis":
    render_section_header(
        "Environmental Analysis",
        "Past & present environmental baseline, interactive location map, and identified impacts.",
    )
    if not result:
        st.info("Run an analysis in **New Decision** first, or click below to analyse current inputs.")
        if st.button("ANALYSE MY DECISION", type="primary"):
            result = _run_analysis(inputs)
        else:
            st.stop()

    st.markdown(f"### {result.get('project_name')} — *{result.get('location')}*")
    st.write(result.get("executive_summary", ""))

    col_map, col_imp = st.columns([1.15, 1.0])
    with col_map:
        st.markdown("#### Project Location & Environmental Context")
        inp_r = result["inputs"]
        fmap = build_folium_map(
            float(inp_r["latitude"]),
            float(inp_r["longitude"]),
            result["project_name"],
            result["location"],
            result["category"],
            float(inp_r["scale_area_ha"]),
        )
        st_folium(fmap, height=380, width=None)

    with col_imp:
        st.markdown("#### Main Potential Impacts")
        imp = result.get("impact_output", {})
        st.markdown("**Direct Impacts:**")
        for d in imp.get("direct_impacts", []):
            st.markdown(f"- {d}")
        st.markdown("**Indirect Impacts:**")
        for ind in imp.get("indirect_impacts", []):
            st.markdown(f"- {ind}")

    datasets = result.get("datasets", [])
    nasa = datasets[0] if datasets else {}
    if nasa.get("available") and nasa.get("monthly_precip_mm_day"):
        fig_p = build_nasa_monthly_precip_chart(nasa["monthly_precip_mm_day"])
        if fig_p:
            st.plotly_chart(fig_p, use_container_width=True)

    with st.expander("Retrieved Environmental Datasets & Provenance", expanded=False):
        ds_df = pd.DataFrame(
            [
                {
                    "Dataset": d.get("dataset_name"),
                    "Organisation": d.get("source_org"),
                    "Period": d.get("period"),
                    "Units": d.get("units"),
                    "Retrieved": d.get("retrieval_date"),
                    "Available": d.get("available"),
                    "Limitations": d.get("limitations"),
                }
                for d in datasets
            ]
        )
        st.dataframe(ds_df, use_container_width=True, hide_index=True)

# ---------------------------------------------------------------------------
# D. FUTURE SCENARIOS
# ---------------------------------------------------------------------------
elif section == "D. Future Scenarios":
    render_section_header(
        "Future Scenarios (2030 – 2060)",
        "Compare Past, Present, and Modelled Future pathways. Modelled scenarios are conditional explorations, not certain predictions.",
    )
    if not result:
        st.info("Run an analysis first to view future scenarios.")
        if st.button("ANALYSE MY DECISION", type="primary"):
            result = _run_analysis(inputs)
        else:
            st.stop()

    series = result.get("timeline_series", [])
    if series:
        st.plotly_chart(build_timeline_comparison_chart(series), use_container_width=True)
        st.dataframe(pd.DataFrame(series), use_container_width=True, hide_index=True)

    st.divider()
    st.markdown("#### Calculated Scenario Metrics")
    sc_df = pd.DataFrame(result.get("scenarios", []))
    st.dataframe(sc_df, use_container_width=True, hide_index=True)
    numeric = [c for c in sc_df.columns if c not in ("scenario", "risk_level") and pd.api.types.is_numeric_dtype(sc_df[c])]
    if numeric:
        metric = st.selectbox("Select metric to compare", numeric)
        st.plotly_chart(build_scenario_bar_chart(result["scenarios"], metric), use_container_width=True)

# ---------------------------------------------------------------------------
# E. ALTERNATIVE SOLUTIONS
# ---------------------------------------------------------------------------
elif section == "E. Alternative Solutions":
    render_section_header(
        "Alternative Solutions & Trade-Offs",
        "Compare practical project modifications and adjust assumptions to re-run.",
    )
    if not result:
        st.info("Run an analysis first to compare alternatives.")
        if st.button("ANALYSE MY DECISION", type="primary"):
            result = _run_analysis(inputs)
        else:
            st.stop()

    st.markdown("#### Alternative Options & Trade-Off Comparison")
    alts = result.get("alternatives", [])
    if alts:
        st.dataframe(pd.DataFrame(alts), use_container_width=True, hide_index=True)

    st.markdown("#### Recommended Mitigation Measures")
    for m in result.get("mitigations", []):
        st.success(m)

    st.divider()
    st.markdown("#### Adjust Assumptions & Re-run Comparison")
    rain_sens = st.slider("Climate / Rainfall Sensitivity (%)", -35, 25, int(inputs.get("rainfall_change_pct", 0)))
    if st.button("Re-run Comparison with Updated Assumptions", type="primary"):
        inputs["rainfall_change_pct"] = float(rain_sens)
        st.session_state["decision_inputs"] = inputs
        _run_analysis(inputs)
        st.rerun()

# ---------------------------------------------------------------------------
# F. REPORTS AND HISTORY
# ---------------------------------------------------------------------------
elif section == "F. Reports and History":
    render_section_header(
        "Reports and History",
        "Download structured PDF/CSV reports, audit verification & uncertainty, and view SQLite run history.",
    )

    if result:
        ver = result.get("verification_output", {})
        st.markdown(f"**Verification Status:** `{ver.get('data_quality_badge', 'Screening Model')}`")
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Verified & Indexed Sources**")
            for v in ver.get("verified_items", []):
                st.markdown(f"- {v}")
            st.markdown("**Modelled Estimates**")
            for m in ver.get("modelled_items", []):
                st.markdown(f"- {m}")
        with c2:
            st.markdown("**Missing Information & Uncertainties**")
            for miss in ver.get("missing_information", []):
                st.warning(miss)
            for u in ver.get("uncertainty_notes", []):
                st.info(u)

        st.divider()
        d1, d2 = st.columns(2)
        safe_name = str(result.get("project_name", "time_machine")).lower().replace(" ", "_")[:35]
        with d1:
            pdf_bytes = generate_pdf_report(result)
            if st.download_button(
                "Download PDF Report",
                data=pdf_bytes,
                file_name=f"{safe_name}_report.pdf",
                mime="application/pdf",
                type="primary",
                use_container_width=True,
            ):
                if st.session_state.get("last_run_id"):
                    _get_db().record_report_export(st.session_state["last_run_id"], "PDF", f"{safe_name}_report.pdf")
        with d2:
            csv_bytes = generate_csv_report(result)
            st.download_button(
                "Download Scenario CSV",
                data=csv_bytes,
                file_name=f"{safe_name}_scenarios.csv",
                mime="text/csv",
                use_container_width=True,
            )

    st.divider()
    st.markdown("#### Saved Project & Simulation History (SQLite)")
    runs = _get_db().list_recent_runs(limit=15)
    if runs:
        st.dataframe(pd.DataFrame(runs), use_container_width=True, hide_index=True)
    else:
        st.caption("No saved analyses in the database yet.")
