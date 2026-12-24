from typing import Any
from agents.schemas import ImpactOutput
from simulation.category_impacts import build_plain_language_impacts
from simulation.environmental_model import run_category_simulation


def impact_agent_node(state: dict[str, Any]) -> dict[str, Any]:
    """
    Agent 2: Environmental Impact Agent
    Runs Python scientific simulation models and builds plain-language
    Positive/Negative impacts, 6 domain indicators, and surrounding-environment stages.
    """
    inp = state["inputs"]
    sim = run_category_simulation(inp)
    plain = build_plain_language_impacts(inp, sim)

    out = ImpactOutput(
        model_name=sim["model_name"],
        direct_impacts=plain["negative_impacts"],
        indirect_impacts=plain["positive_impacts"],
        calculated_scenarios=sim["scenarios"],
        units=sim["units"],
        assumptions=sim["assumptions"],
        limitations=sim["limitations"],
    )
    return {
        "impact_output": out.model_dump(),
        "sim_result": sim,
        "scenarios": sim["scenarios"],
        "forest_projection": sim.get("forest_projection"),
        "plain_impacts": plain,
    }
