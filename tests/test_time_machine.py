import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from agents.schemas import ProjectInput, extract_structured_from_description
from data.loaders import load_csv_bytes, load_json_bytes
from data.retrieval import EvidenceStore
from data.sources import fetch_nasa_power_climatology, fetch_world_bank_forest_context
from database.db import DatabaseManager
from reports.generate_report import generate_csv_report, generate_pdf_report
from simulation.environmental_model import build_past_present_future_series, run_category_simulation
from visualizations.charts import build_scenario_bar_chart, build_timeline_comparison_chart
from visualizations.maps import build_folium_map
from workflow.graph import AGENT_STEPS, run_decision_workflow


def test_nl_extraction_and_pydantic():
    ext = extract_structured_from_description(
        "The government proposes constructing a dam on a river in 2027 to improve irrigation."
    )
    assert ext["suggested_category"] == "Water and dams"
    assert ext["suggested_start_year"] == 2027
    p = ProjectInput(project_name="Test Dam", category="Water and dams")
    assert p.annual_inflow_mcm == 2170.0


def test_real_data_connectors_and_chromadb():
    nasa = fetch_nasa_power_climatology(19.4856, 75.3706)
    assert "dataset_name" in nasa and "source_url" in nasa
    wb = fetch_world_bank_forest_context("IND")
    assert "dataset_name" in wb and "source_url" in wb

    csv_parsed = load_csv_bytes(b"year,flow_mcm\n2020,1200\n2021,1350\n", "sample.csv")
    json_parsed = load_json_bytes(b'{"basin": "Godavari", "note": "test"}', "meta.json")
    store = EvidenceStore()
    n1 = store.add_chunks(csv_parsed["chunks"], "sample.csv", "CSV")
    n2 = store.add_chunks(json_parsed["chunks"], "meta.json", "JSON")
    assert n1 >= 1 and n2 >= 1
    hits = store.query("Godavari flow", n_results=2)
    assert len(hits) >= 1


def test_simulation_models():
    for cat in ["Water and dams", "Transportation", "Construction and infrastructure", "Environmental conservation"]:
        sim = run_category_simulation({"category": cat, "scale_area_ha": 400.0})
        assert len(sim["scenarios"]) == 4
        series = build_past_present_future_series({"category": cat}, sim)
        assert [r["year"] for r in series if r["period"].startswith("Future")] == [2030, 2040, 2050, 2060]


def test_5_agent_workflow_sqlite_maps_and_reports():
    os.environ["GOOGLE_API_KEY"] = ""
    steps = []
    inputs = ProjectInput(
        project_name="Jayakwadi Test",
        category="Water and dams",
        location="Paithan, Maharashtra",
        use_llm=True,
    ).model_dump()

    state = run_decision_workflow(inputs, on_step=lambda i, t, m: steps.append((i, t, m)))
    assert len(steps) == len(AGENT_STEPS) == 5
    assert state["mode"] == "Offline Deterministic Engine"
    assert len(state["scenarios"]) == 4
    assert len(state["alternatives"]) >= 3
    assert len(state["mitigations"]) >= 3

    db = DatabaseManager()
    run_id = db.save_analysis(state)
    assert run_id >= 1
    recent = db.list_recent_runs(limit=5)
    assert len(recent) >= 1

    fmap = build_folium_map(19.4856, 75.3706, "Jayakwadi Test", "Paithan, Maharashtra")
    assert fmap is not None
    assert build_timeline_comparison_chart(state["timeline_series"]) is not None
    assert build_scenario_bar_chart(state["scenarios"], "downstream_flow_mcm") is not None

    pdf = generate_pdf_report(state)
    csv = generate_csv_report(state)
    assert pdf.startswith(b"%PDF-1.4") and b"%%EOF" in pdf
    assert b"project_name" in csv


if __name__ == "__main__":
    test_nl_extraction_and_pydantic()
    test_real_data_connectors_and_chromadb()
    test_simulation_models()
    test_5_agent_workflow_sqlite_maps_and_reports()
    print("ALL TESTS PASSED!")
