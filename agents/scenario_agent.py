from typing import Any
from agents.schemas import ScenarioOutput
from simulation.environmental_model import build_past_present_future_series


def scenario_agent_node(state: dict[str, Any]) -> dict[str, Any]:
    """
    Agent 3: Future Scenario Agent
    Builds Past, Present, and Future (2030, 2040, 2050, 2060) modelled comparisons
    across Do Nothing, Original Proposal, Modified Proposal, and Sustainable Alternative.
    """
    inp = state["inputs"]
    sim_result = state["sim_result"]
    series = build_past_present_future_series(inp, sim_result)

    f_2060 = next((r for r in series if r["year"] == 2060), series[-1])
    highlights = [
        f"By 2060 (modelled scenario, not a certainty): Original Proposal scores {f_2060['Original Proposal']}/100 vs. Sustainable Alternative {f_2060['Sustainable Alternative']}/100.",
        "Comparing 2030, 2040, 2050, and 2060 shows how early design choices compound over decades.",
    ]

    out = ScenarioOutput(timeline_series=series, horizon_highlights=highlights)
    return {
        "scenario_output": out.model_dump(),
        "timeline_series": series,
    }
