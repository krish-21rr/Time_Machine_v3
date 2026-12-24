import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from agents.schemas import ProjectInput
from config import PROJECT_CATEGORIES, SAMPLE_PROJECTS
from data.loaders import load_csv_bytes, load_json_bytes
from data.retrieval import EvidenceStore
from database.db import DatabaseManager
from reports.generate_report import generate_csv_report, generate_pdf_report
from simulation.category_impacts import build_plain_language_impacts
from simulation.environmental_model import build_past_present_future_series, run_category_simulation
from visualizations.charts import build_scenario_bar_chart, build_timeline_comparison_chart
from visualizations.maps import build_folium_map
from workflow.graph import run_decision_workflow


def test_all_10_project_categories():
    assert len(PROJECT_CATEGORIES) == 10
    for cat in PROJECT_CATEGORIES:
        inp = ProjectInput(project_name=f"Test {cat}", category=cat, scale_area_ha=500.0).model_dump()
        sim = run_category_simulation(inp)
        assert len(sim["scenarios"]) == 4

        plain = build_plain_language_impacts(inp, sim)
        assert len(plain["positive_impacts"]) >= 2
        assert len(plain["negative_impacts"]) >= 2
        assert len(plain["impact_scores"]) == 6
        assert set(plain["surrounding_changes"].keys()) == {"TODAY", "AFTER 10 YEARS", "AFTER 25 YEARS"}
        assert len(plain["surrounding_changes"]["TODAY"]["dimensions"]) == 8
        assert len(plain["future_comparisons"]) == 4


def test_jayakwadi_and_offline_langgraph_workflow():
    os.environ["GOOGLE_API_KEY"] = ""
    jay = SAMPLE_PROJECTS["Jayakwadi Dam Flow-Regulation Upgrade (Maharashtra)"]
    inputs = ProjectInput(**jay, use_llm=True).model_dump()

    state = run_decision_workflow(inputs)
    assert state["mode"] == "Offline Deterministic Engine"
    assert "plain_impacts" in state
    assert "Jayakwadi" in state["plain_impacts"]["positive_impacts"][0]
    assert len(state["scenarios"]) == 4
    assert [r["year"] for r in state["timeline_series"] if r["period"].startswith("Future")] == [2030, 2040, 2050, 2060]

    run_id = DatabaseManager().save_analysis(state)
    assert run_id >= 1
    assert build_folium_map(19.4856, 75.3706, "Jayakwadi", "Paithan") is not None
    assert build_timeline_comparison_chart(state["timeline_series"]) is not None
    assert build_scenario_bar_chart(state["scenarios"], "downstream_flow_mcm") is not None
    assert generate_pdf_report(state).startswith(b"%PDF-1.4")
    assert b"project_name" in generate_csv_report(state)


def test_evidence_ingestion():
    store = EvidenceStore()
    c1 = load_csv_bytes(b"year,flow_mcm\n2020,1200\n", "sample.csv")
    c2 = load_json_bytes(b'{"basin":"Godavari"}', "meta.json")
    assert store.add_chunks(c1["chunks"], "sample.csv", "CSV") >= 1
    assert store.add_chunks(c2["chunks"], "meta.json", "JSON") >= 1


if __name__ == "__main__":
    test_all_10_project_categories()
    test_jayakwadi_and_offline_langgraph_workflow()
    test_evidence_ingestion()
    print("ALL TESTS PASSED!")
