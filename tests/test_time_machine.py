import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from agents.ai_guide import explain_current_view
from agents.schemas import ProjectInput, extract_structured_from_description
from data.academy_content import JAYAKWADI_CHAPTERS, JAYAKWADI_QUIZ, WITNESS_THE_CHANGE_ACTS
from data.loaders import load_csv_bytes, load_json_bytes
from data.retrieval import EvidenceStore
from data.sources import fetch_nasa_power_climatology, fetch_world_bank_forest_context
from database.db import DatabaseManager
from reports.generate_report import generate_csv_report, generate_pdf_report
from simulation.environmental_model import build_past_present_future_series, run_category_simulation
from simulation.jayakwadi_model import (
    build_jayakwadi_scenario_matrix,
    get_decision_room_alternatives,
    simulate_jayakwadi_state,
)
from visualizations.earth_portal import build_3d_earth_portal
from visualizations.jayakwadi_twin import build_jayakwadi_plotly_3d, build_jayakwadi_pydeck
from visualizations.maps import build_folium_map
from workflow.graph import AGENT_STEPS, run_decision_workflow


def test_immersive_portal_and_jayakwadi_twin():
    earth = build_3d_earth_portal()
    assert len(earth.data) == 2

    past = simulate_jayakwadi_state(year=1955)
    present = simulate_jayakwadi_state(year=2026)
    stress = simulate_jayakwadi_state(year=2050, scenario="Environmental Stress")
    resilient = simulate_jayakwadi_state(year=2050, scenario="Climate-Resilient Management")
    assert past["data_label"] == "HISTORICAL_REFERENCE"
    assert present["data_label"] == "PRESENT_BASELINE"
    assert "ASSUMPTIONS" in stress["data_label"]
    assert resilient["downstream_flow_mcm"] > stress["downstream_flow_mcm"]

    matrix = build_jayakwadi_scenario_matrix()
    assert len(matrix) == 12  # 4 years x 3 scenarios
    alts = get_decision_room_alternatives()
    assert len(alts) == 5

    deck = build_jayakwadi_pydeck(water_level_pct=65.0)
    fig3d = build_jayakwadi_plotly_3d(water_level_pct=65.0)
    assert deck is not None and len(fig3d.data) == 2

    guide = explain_current_view("Explain 2050", "Jayakwadi Dam", 2050, "Climate-Resilient Management", resilient, use_llm=False)
    assert guide["used_llm"] is False
    assert "MODELLED_SCENARIO" in guide["explanation"]


def test_academy_and_documentary():
    assert len(JAYAKWADI_CHAPTERS) == 9
    assert all("marathi" in c and "english" in c for c in JAYAKWADI_CHAPTERS)
    assert len(JAYAKWADI_QUIZ) == 3
    assert len(WITNESS_THE_CHANGE_ACTS) == 5


def test_existing_5_agent_workflow_and_storage():
    os.environ["GOOGLE_API_KEY"] = ""
    ext = extract_structured_from_description("Constructing a dam on a river in 2027.")
    assert ext["suggested_category"] == "Water and dams"

    nasa = fetch_nasa_power_climatology(19.4856, 75.3706)
    wb = fetch_world_bank_forest_context("IND")
    assert "dataset_name" in nasa and "dataset_name" in wb

    store = EvidenceStore()
    csv_parsed = load_csv_bytes(b"year,flow_mcm\n2020,1200\n", "sample.csv")
    json_parsed = load_json_bytes(b'{"basin":"Godavari"}', "meta.json")
    assert store.add_chunks(csv_parsed["chunks"], "sample.csv", "CSV") >= 1
    assert store.add_chunks(json_parsed["chunks"], "meta.json", "JSON") >= 1

    sim = run_category_simulation({"category": "Water and dams"})
    assert len(sim["scenarios"]) == 4
    assert len(build_past_present_future_series({"category": "Water and dams"}, sim)) == 9

    inputs = ProjectInput(project_name="Jayakwadi Test", category="Water and dams", use_llm=False).model_dump()
    state = run_decision_workflow(inputs)
    assert len(state["scenarios"]) == 4

    run_id = DatabaseManager().save_analysis(state)
    assert run_id >= 1
    assert build_folium_map(19.4856, 75.3706, "Jayakwadi", "Paithan") is not None
    assert generate_pdf_report(state).startswith(b"%PDF-1.4")
    assert b"project_name" in generate_csv_report(state)


if __name__ == "__main__":
    test_immersive_portal_and_jayakwadi_twin()
    test_academy_and_documentary()
    test_existing_5_agent_workflow_and_storage()
    print("ALL TESTS PASSED!")
