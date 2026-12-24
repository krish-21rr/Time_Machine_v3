import time
from typing import Any
import pandas as pd
import plotly.express as px
import streamlit as st
from streamlit_folium import st_folium

from agents.ai_guide import explain_current_view
from agents.schemas import ProjectInput
from backend.data_sources.location_images import fetch_location_image
from backend.data_sources.maharashtra_locations import MAHARASHTRA_LOCATIONS, get_location_profile
from backend.llm import is_gemini_configured
from components.immersive_ui import (
    inject_immersive_theme,
    render_glass_banner,
    render_kpi_glass,
    render_persistent_bar,
)
from config import APP_NAME, PROJECT_CATEGORIES
from data.academy_content import JAYAKWADI_CHAPTERS, JAYAKWADI_QUIZ, WITNESS_THE_CHANGE_ACTS
from data.loaders import load_csv_bytes, load_json_bytes, load_pdf_bytes
from data.retrieval import EvidenceStore
from database.db import DatabaseManager
from reports.generate_report import generate_csv_report, generate_pdf_report
from simulation.jayakwadi_model import (
    SCENARIO_ASSUMPTIONS,
    build_jayakwadi_scenario_matrix,
    get_decision_room_alternatives,
    simulate_jayakwadi_state,
)
from visualizations.earth_portal import build_3d_earth_portal
from visualizations.jayakwadi_twin import build_jayakwadi_plotly_3d, build_jayakwadi_pydeck
from visualizations.maps import build_folium_map
from workflow.graph import run_decision_workflow

st.set_page_config(
    page_title="TIME MACHINE | Environmental Digital Twin",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)

NAV_ENVS = [
    "HOME / PORTAL",
    "PAST",
    "PRESENT",
    "FUTURE",
    "SIMULATION LAB",
    "ALTERNATIVE FUTURES",
    "TIME MACHINE ACADEMY",
    "REPORTS",
]


def _get_db() -> DatabaseManager:
    if "tm_db" not in st.session_state:
        st.session_state["tm_db"] = DatabaseManager()
    return st.session_state["tm_db"]


def _init_state() -> None:
    if "active_env" not in st.session_state:
        st.session_state["active_env"] = "HOME / PORTAL"
    if "reduced_motion" not in st.session_state:
        st.session_state["reduced_motion"] = False
    if "selected_loc_key" not in st.session_state:
        st.session_state["selected_loc_key"] = "Jayakwadi Dam, Paithan (Godavari Basin)"
    if "timeline_year" not in st.session_state:
        st.session_state["timeline_year"] = 2026
    if "active_scenario" not in st.session_state:
        st.session_state["active_scenario"] = "Business as Usual"
    if "inflow_mcm" not in st.session_state:
        st.session_state["inflow_mcm"] = 2170.0
    if "rainfall_shift_pct" not in st.session_state:
        st.session_state["rainfall_shift_pct"] = 0.0
    if "env_release_pct" not in st.session_state:
        st.session_state["env_release_pct"] = 25
    if "use_llm" not in st.session_state:
        st.session_state["use_llm"] = True
    if "academy_completed" not in st.session_state:
        st.session_state["academy_completed"] = set()
    if "doc_mode_active" not in st.session_state:
        st.session_state["doc_mode_active"] = False
    if "doc_act_idx" not in st.session_state:
        st.session_state["doc_act_idx"] = 0
    if "custom_video_url" not in st.session_state:
        st.session_state["custom_video_url"] = ""
    if "langgraph_result" not in st.session_state:
        st.session_state["langgraph_result"] = None
    if "last_run_id" not in st.session_state:
        st.session_state["last_run_id"] = None


_init_state()
inject_immersive_theme(reduced_motion=st.session_state["reduced_motion"])

# Sidebar — Persistent Controls & Accessibility
with st.sidebar:
    st.markdown(f"## 🌍 {APP_NAME}")
    st.caption("Every decision creates a future.")
    st.divider()

    nav_choice = st.radio(
        "Navigate Environments",
        NAV_ENVS,
        index=NAV_ENVS.index(st.session_state["active_env"]) if st.session_state["active_env"] in NAV_ENVS else 0,
        label_visibility="collapsed",
    )
    if nav_choice != st.session_state["active_env"]:
        st.session_state["active_env"] = nav_choice

    st.divider()
    loc_keys = list(MAHARASHTRA_LOCATIONS.keys())
    loc_idx = loc_keys.index(st.session_state["selected_loc_key"]) if st.session_state["selected_loc_key"] in loc_keys else 0
    st.session_state["selected_loc_key"] = st.selectbox("Selected Location", loc_keys, index=loc_idx)

    st.session_state["reduced_motion"] = st.checkbox("Reduced Motion (Accessibility)", value=st.session_state["reduced_motion"])
    st.session_state["use_llm"] = st.checkbox("AI Environmental Guide (Gemini)", value=st.session_state["use_llm"])
    st.caption(f"Engine: {'Gemini AI Ready' if is_gemini_configured() else 'Offline Scientific Mode'}")

loc_profile = get_location_profile(st.session_state["selected_loc_key"])
active_env = st.session_state["active_env"]


def _render_time_environment(target_year: int, label_prefix: str) -> None:
    """Shared interactive Past / Present / Future time-travel renderer."""
    sc_col1, sc_col2 = st.columns([1.2, 1.0])
    with sc_col1:
        year_opts = [1955, 1976, 1995, 2010, 2026, 2030, 2040, 2050, 2060]
        cur_yr = target_year if target_year in year_opts else 2026
        sel_yr = st.select_slider("Timeline Tunnel (Past → Present → Future)", options=year_opts, value=cur_yr, key=f"tl_{label_prefix}")
        st.session_state["timeline_year"] = sel_yr
    with sc_col2:
        scen = st.selectbox(
            "Scenario Pathway (2030–2060)",
            list(SCENARIO_ASSUMPTIONS.keys()),
            index=list(SCENARIO_ASSUMPTIONS.keys()).index(st.session_state["active_scenario"]),
            key=f"sc_{label_prefix}",
        )
        st.session_state["active_scenario"] = scen

    snap = simulate_jayakwadi_state(
        year=sel_yr,
        scenario=scen,
        base_inflow_mcm=st.session_state["inflow_mcm"],
        env_release_override_pct=st.session_state["env_release_pct"] if sel_yr > 2026 else None,
        rainfall_shift_pct=st.session_state["rainfall_shift_pct"],
    )

    st.markdown(f"**Data Classification:** `{snap['data_label']}` · **Status:** `{snap['stress_status']}`")
    if sel_yr > 2026:
        st.caption(f"**Scenario Assumptions:** {SCENARIO_ASSUMPTIONS[scen]['description']}")

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        render_kpi_glass("Reservoir Level", f"{snap['reservoir_level_pct']}%", f"{snap['storage_mcm']} MCM stored")
    with k2:
        render_kpi_glass("Downstream River", f"{snap['downstream_flow_mcm']} MCM/yr", f"Env release: {snap['env_release_mcm']} MCM")
    with k3:
        render_kpi_glass("Irrigation Supply", f"{snap['irrigation_avail_mcm']} MCM/yr", f"Municipal: {snap['municipal_avail_mcm']} MCM")
    with k4:
        render_kpi_glass("Evaporation & Silt", f"{snap['evaporation_mcm']} MCM", f"Sedimentation: {snap['sedimentation_pct']}%")

    left_v, right_v = st.columns([1.25, 1.0])
    with left_v:
        try:
            st.pydeck_chart(build_jayakwadi_pydeck(water_level_pct=snap["reservoir_level_pct"]), use_container_width=True)
        except Exception:
            fmap = build_folium_map(loc_profile["latitude"], loc_profile["longitude"], loc_profile["location_name"], loc_profile["district"])
            st_folium(fmap, height=350, width=None)
    with right_v:
        st.markdown("#### AI Environmental Guide")
        guide = explain_current_view(
            question=f"Explain {loc_profile['location_name']} in {sel_yr} under {scen}.",
            location_name=loc_profile["location_name"],
            year=sel_yr,
            scenario=scen,
            sim_snapshot=snap,
            use_llm=st.session_state["use_llm"],
        )
        st.markdown(guide["explanation"])
        if st.button("Learn While Travelling Through Time (Open Academy)", key=f"acad_btn_{label_prefix}"):
            st.session_state["active_env"] = "TIME MACHINE ACADEMY"
            st.rerun()


# Persistent bar on non-portal pages
if active_env != "HOME / PORTAL":
    render_persistent_bar(
        f"{loc_profile['location_name']}, {loc_profile['district']}",
        f"Year {st.session_state['timeline_year']} ({st.session_state['active_scenario']})",
        active_env,
    )

# ---------------------------------------------------------------------------
# 1. HOME / PORTAL
# ---------------------------------------------------------------------------
if active_env == "HOME / PORTAL":
    st.markdown(
        """
        <div class="tm-portal-hero" style="text-align:center;">
            <span class="tm-badge tm-badge-obs">ENVIRONMENTAL DIGITAL TWIN</span>
            <h1 style="font-size:2.55rem; margin:0.4rem 0 0.25rem 0;">TIME MACHINE</h1>
            <p style="font-size:1.12rem; color:#2DD4BF; margin:0;">"Every decision creates a future."</p>
            <p style="color:#94A3B8; max-width:680px; margin:0.5rem auto 0 auto; font-size:0.95rem;">
                Travel through the past, present, and future of a real place. Understand its history,
                simulate environmental consequences, and discover climate-resilient solutions.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    c_earth, c_ctrl = st.columns([1.3, 1.0])
    with c_earth:
        rot = 0.0 if st.session_state["reduced_motion"] else st.slider("Rotate Earth View (°)", -45, 45, 0, key="earth_rot")
        fig_earth = build_3d_earth_portal(
            lat=loc_profile["latitude"],
            lon=loc_profile["longitude"],
            location_name=loc_profile["location_name"],
            rotation_offset=float(rot),
        )
        st.plotly_chart(fig_earth, use_container_width=True)

    with c_ctrl:
        st.markdown("#### Active Pilot Site")
        st.markdown(f"**{loc_profile['location_name']}** · {loc_profile['district']}, Maharashtra")
        st.caption(f"Coordinates: `{loc_profile['latitude']}, {loc_profile['longitude']}` · {loc_profile['river']}")
        st.write(loc_profile["summary"])

        img_info = fetch_location_image(loc_profile["wiki_title"], loc_profile["location_name"])
        if img_info.get("available") and img_info.get("image_url"):
            st.image(img_info["image_url"], caption=f"Real Photograph · {img_info['attribution']}", use_container_width=True)

        if st.button("ENTER TIME MACHINE", type="primary", use_container_width=True):
            steps = [
                "Synchronising geographical coordinates...",
                "Loading environmental baseline records...",
                "Reconstructing historical conditions...",
                "Preparing future scenarios...",
            ]
            prog = st.progress(0, text=steps[0])
            for idx, msg in enumerate(steps):
                prog.progress(int(((idx + 1) / len(steps)) * 100), text=msg)
                if not st.session_state["reduced_motion"]:
                    time.sleep(0.25)
            prog.empty()
            st.session_state["active_env"] = "PRESENT"
            st.rerun()

        if st.button("WITNESS THE CHANGE (Documentary Mode)", use_container_width=True):
            st.session_state["doc_mode_active"] = True
            st.session_state["doc_act_idx"] = 0
            st.session_state["active_env"] = "TIME MACHINE ACADEMY"
            st.rerun()

# ---------------------------------------------------------------------------
# 2. PAST / PRESENT / FUTURE
# ---------------------------------------------------------------------------
elif active_env == "PAST":
    render_glass_banner("PAST — Historical Reconstruction", "Explore pre-project river conditions and early reservoir development.", "HISTORICAL REFERENCE")
    _render_time_environment(1976 if st.session_state["timeline_year"] > 2015 else st.session_state["timeline_year"], "past")

elif active_env == "PRESENT":
    render_glass_banner("PRESENT — Current Environmental Baseline", "Inspect present-day reservoir storage, downstream flow, and water demand.", "PRESENT BASELINE")
    _render_time_environment(2026, "present")

elif active_env == "FUTURE":
    render_glass_banner("FUTURE — 2030 to 2060 Scenarios", "Explore conditional modelled futures under Business as Usual, Stress, and Climate-Resilient paths.", "MODELLED SCENARIOS")
    _render_time_environment(2050 if st.session_state["timeline_year"] <= 2026 else st.session_state["timeline_year"], "future")

# ---------------------------------------------------------------------------
# 3. SIMULATION LAB (Jayakwadi 3D Digital Twin)
# ---------------------------------------------------------------------------
elif active_env == "SIMULATION LAB":
    render_glass_banner("SIMULATION LAB — Jayakwadi 3D Digital Twin", "Conceptual 3D reconstruction of Jayakwadi Dam, Nathsagar Reservoir, Godavari River, canals & settlements.", "CONCEPTUAL 3D TWIN")

    c_p1, c_p2, c_p3 = st.columns(3)
    with c_p1:
        st.session_state["inflow_mcm"] = st.slider("Annual River Inflow (MCM)", 800.0, 3500.0, float(st.session_state["inflow_mcm"]), 50.0)
    with c_p2:
        st.session_state["env_release_pct"] = st.slider("Environmental Release Floor (%)", 5, 50, int(st.session_state["env_release_pct"]))
    with c_p3:
        st.session_state["rainfall_shift_pct"] = st.slider("Rainfall / Climate Sensitivity (%)", -35.0, 25.0, float(st.session_state["rainfall_shift_pct"]), 5.0)

    snap = simulate_jayakwadi_state(
        year=st.session_state["timeline_year"],
        scenario=st.session_state["active_scenario"],
        base_inflow_mcm=st.session_state["inflow_mcm"],
        env_release_override_pct=st.session_state["env_release_pct"],
        rainfall_shift_pct=st.session_state["rainfall_shift_pct"],
    )

    k1, k2, k3, k4, k5 = st.columns(5)
    with k1:
        render_kpi_glass("Reservoir Level", f"{snap['reservoir_level_pct']}%", f"{snap['storage_mcm']} MCM")
    with k2:
        render_kpi_glass("Inflow / Outflow", f"{snap['inflow_mcm']} / {snap['outflow_mcm']}", "MCM/year")
    with k3:
        render_kpi_glass("Downstream Flow", f"{snap['downstream_flow_mcm']} MCM", f"Eco: {snap['env_release_mcm']} MCM")
    with k4:
        render_kpi_glass("Evap & Silt", f"{snap['evaporation_mcm']} MCM", f"Silt: {snap['sedimentation_pct']}%")
    with k5:
        render_kpi_glass("Veg Health Index", f"{snap['vegetation_health_idx']}/100", snap["stress_status"])

    t1, t2, t3, t4, t5, t6 = st.columns(6)
    perspective = t1.radio("Perspective", ["Aerial", "Ground"], horizontal=True)
    use_2d = t2.checkbox("2D Folium Fallback", value=False)
    l_water = t3.checkbox("Water Layer", value=True)
    l_veg = t4.checkbox("Vegetation", value=True)
    l_ag = t5.checkbox("Agriculture", value=True)
    l_set = t6.checkbox("Settlements", value=True)

    st.caption("Conceptual Reconstruction: geometry is illustrative; water level & downstream width respond to live simulation sliders.")
    col_3d_a, col_3d_b = st.columns([1.2, 1.0])
    with col_3d_a:
        if use_2d:
            fmap = build_folium_map(19.4856, 75.3706, "Jayakwadi Dam", "Paithan, Maharashtra")
            st_folium(fmap, height=420, width=None)
        else:
            try:
                deck = build_jayakwadi_pydeck(
                    water_level_pct=snap["reservoir_level_pct"],
                    perspective=perspective,
                    layers_toggle={"water": l_water, "vegetation": l_veg, "agriculture": l_ag, "settlements": l_set},
                )
                st.pydeck_chart(deck, use_container_width=True)
            except Exception:
                fmap = build_folium_map(19.4856, 75.3706, "Jayakwadi Dam", "Paithan, Maharashtra")
                st_folium(fmap, height=420, width=None)
    with col_3d_b:
        st.plotly_chart(build_jayakwadi_plotly_3d(snap["reservoir_level_pct"]), use_container_width=True)

# ---------------------------------------------------------------------------
# 4. ALTERNATIVE FUTURES & THE DECISION ROOM
# ---------------------------------------------------------------------------
elif active_env == "ALTERNATIVE FUTURES":
    render_glass_banner("ALTERNATIVE FUTURES & THE DECISION ROOM", "Compare Business as Usual, Environmental Stress, Climate-Resilient Management, and 5 Decision Room alternatives.", "DECISION ROOM")

    matrix = build_jayakwadi_scenario_matrix(
        base_inflow_mcm=st.session_state["inflow_mcm"],
        rainfall_shift_pct=st.session_state["rainfall_shift_pct"],
    )
    mdf = pd.DataFrame(matrix)
    fig_m = px.line(
        mdf,
        x="year",
        y="reservoir_level_pct",
        color="scenario",
        markers=True,
        title="2030–2060 Reservoir Level (%) Across 3 Scenario Environments (Modelled Assumptions)",
        color_discrete_map={
            "Business as Usual": "#F59E0B",
            "Environmental Stress": "#EF4444",
            "Climate-Resilient Management": "#10B981",
        },
    )
    fig_m.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(11,24,19,0.6)", font=dict(color="#E2EFE9"), height=360)
    st.plotly_chart(fig_m, use_container_width=True)

    st.markdown("### THE DECISION ROOM — Jayakwadi Alternatives")
    alts = get_decision_room_alternatives(
        base_inflow_mcm=st.session_state["inflow_mcm"],
        rainfall_shift_pct=st.session_state["rainfall_shift_pct"],
    )
    st.dataframe(pd.DataFrame(alts), use_container_width=True, hide_index=True)

    if st.button("Run Full 5-Agent LangGraph Audit & Save to SQLite", type="primary"):
        inp = ProjectInput(
            project_name=f"Jayakwadi Decision Analysis ({st.session_state['active_scenario']})",
            category="Water and dams",
            location=f"{loc_profile['location_name']}, {loc_profile['district']}, Maharashtra",
            latitude=loc_profile["latitude"],
            longitude=loc_profile["longitude"],
            annual_inflow_mcm=st.session_state["inflow_mcm"],
            environmental_release_pct=st.session_state["env_release_pct"],
            rainfall_change_pct=st.session_state["rainfall_shift_pct"],
            use_llm=st.session_state["use_llm"],
        ).model_dump()
        res = run_decision_workflow(inp)
        st.session_state["langgraph_result"] = res
        st.session_state["last_run_id"] = _get_db().save_analysis(res)
        st.success("5-agent LangGraph verification complete and saved to SQLite! View in REPORTS.")

# ---------------------------------------------------------------------------
# 5. TIME MACHINE ACADEMY & WITNESS THE CHANGE
# ---------------------------------------------------------------------------
elif active_env == "TIME MACHINE ACADEMY":
    render_glass_banner("TIME MACHINE ACADEMY", "Documentary history, engineering, Marathi/English narration, quizzes, and Witness the Change mode.", "EDUCATIONAL DOCUMENTARY")

    # Documentary Mode ("WITNESS THE CHANGE")
    with st.expander("🎬 WITNESS THE CHANGE — Guided Visual Documentary Mode", expanded=st.session_state["doc_mode_active"]):
        idx = st.session_state["doc_act_idx"] % len(WITNESS_THE_CHANGE_ACTS)
        act = WITNESS_THE_CHANGE_ACTS[idx]
        st.markdown(f"### {act['title']}")
        st.write(act["narration"])

        act_snap = simulate_jayakwadi_state(year=act["year"], scenario=act["scenario"])
        col_doc1, col_doc2 = st.columns([1.2, 1.0])
        with col_doc1:
            try:
                st.pydeck_chart(
                    build_jayakwadi_pydeck(water_level_pct=act_snap["reservoir_level_pct"], perspective=act["perspective"]),
                    use_container_width=True,
                )
            except Exception:
                st.info(f"Act {act['act']}: Reservoir {act_snap['reservoir_level_pct']}% | Downstream {act_snap['downstream_flow_mcm']} MCM/yr")
        with col_doc2:
            render_kpi_glass("Year", str(act["year"]), act["scenario"])
            render_kpi_glass("Reservoir Level", f"{act_snap['reservoir_level_pct']}%", f"Downstream: {act_snap['downstream_flow_mcm']} MCM/yr")

        b_prev, b_next, b_replay, b_exit = st.columns(4)
        if b_prev.button("⏮ Previous Act"):
            st.session_state["doc_act_idx"] = max(0, idx - 1)
            st.rerun()
        if b_next.button("Next Act ⏭", type="primary"):
            st.session_state["doc_act_idx"] = (idx + 1) % len(WITNESS_THE_CHANGE_ACTS)
            st.rerun()
        if b_replay.button("🔄 Replay from Act I"):
            st.session_state["doc_act_idx"] = 0
            st.rerun()
        if b_exit.button("Exit Documentary"):
            st.session_state["doc_mode_active"] = False
            st.rerun()

    # Learning Progress
    done_count = len(st.session_state["academy_completed"])
    st.progress(done_count / len(JAYAKWADI_CHAPTERS), text=f"Academy Learning Progress: {done_count}/{len(JAYAKWADI_CHAPTERS)} chapters explored")

    lang = st.radio("Narration Language", ["English", "मराठी (Marathi)", "Both"], horizontal=True)
    for ch in JAYAKWADI_CHAPTERS:
        with st.expander(f"{ch['title']} ({ch['period']})", expanded=(ch["id"] == 1)):
            if lang in ("English", "Both"):
                st.write(ch["english"])
            if lang in ("मराठी (Marathi)", "Both"):
                st.info(ch["marathi"])
            st.caption(f"💡 **Did you know?** {ch['did_you_know']}")
            if st.button(f"Mark Chapter {ch['id']} Completed", key=f"ch_done_{ch['id']}"):
                st.session_state["academy_completed"].add(ch["id"])
                st.rerun()

    st.divider()
    c_vid, c_quiz = st.columns(2)
    with c_vid:
        st.markdown("#### Verified Educational Video Clip")
        if st.session_state["custom_video_url"]:
            st.video(st.session_state["custom_video_url"])
        else:
            st.info("No verified external video URL configured yet. Administrators can embed a verified documentary clip URL below.")
        new_vid = st.text_input("Administrator: Add verified YouTube/MP4 URL", value=st.session_state["custom_video_url"])
        if st.button("Save Video URL"):
            st.session_state["custom_video_url"] = new_vid
            st.rerun()

    with c_quiz:
        st.markdown("#### Quick Knowledge Check")
        score = 0
        for q_idx, q in enumerate(JAYAKWADI_QUIZ):
            ans = st.radio(q["question"], q["options"], key=f"quiz_{q_idx}")
            if ans == q["answer"]:
                score += 1
        st.caption(f"Current Quiz Score: **{score} / {len(JAYAKWADI_QUIZ)}**")

# ---------------------------------------------------------------------------
# 6. REPORTS
# ---------------------------------------------------------------------------
elif active_env == "REPORTS":
    render_glass_banner("REPORTS & EVIDENCE ARCHIVE", "Download PDF/CSV reports, upload evidence to ChromaDB, and view SQLite run history.", "VERIFIED & TRACEABLE")

    with st.expander("Upload Evidence (PDF, CSV, JSON) to ChromaDB", expanded=False):
        up = st.file_uploader("Upload document or dataset", type=["pdf", "csv", "json"])
        if up is not None:
            raw = up.read()
            parsed = load_pdf_bytes(raw, up.name) if up.name.lower().endswith(".pdf") else (
                load_csv_bytes(raw, up.name) if up.name.lower().endswith(".csv") else load_json_bytes(raw, up.name)
            )
            added = EvidenceStore().add_chunks(parsed["chunks"], parsed["source_name"], parsed["format"])
            st.success(f"Indexed {added} chunks from {up.name} into ChromaDB.")

    res = st.session_state.get("langgraph_result")
    if res:
        st.markdown(f"### Latest Verified Analysis: {res.get('project_name')}")
        st.write(res.get("executive_summary", ""))
        d1, d2 = st.columns(2)
        with d1:
            st.download_button(
                "Download Full PDF Report",
                data=generate_pdf_report(res),
                file_name="jayakwadi_time_machine_report.pdf",
                mime="application/pdf",
                type="primary",
                use_container_width=True,
            )
        with d2:
            st.download_button(
                "Download Scenario CSV",
                data=generate_csv_report(res),
                file_name="jayakwadi_scenarios.csv",
                mime="text/csv",
                use_container_width=True,
            )
    else:
        st.info("Run the 5-Agent LangGraph Audit in **ALTERNATIVE FUTURES** to generate a downloadable PDF report.")

    st.divider()
    st.markdown("#### Saved Analyses History (SQLite)")
    runs = _get_db().list_recent_runs(limit=15)
    if runs:
        st.dataframe(pd.DataFrame(runs), use_container_width=True, hide_index=True)
    else:
        st.caption("No saved analyses yet.")
