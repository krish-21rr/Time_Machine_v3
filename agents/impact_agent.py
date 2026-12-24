from typing import Any
from agents.schemas import ImpactOutput
from simulation.environmental_model import run_category_simulation


def impact_agent_node(state: dict[str, Any]) -> dict[str, Any]:
    """
    Agent 2: Environmental Impact Agent
    Runs the Python scientific simulation models and separates calculated metrics
    from qualitative environmental & social impact assessments.
    """
    inp = state["inputs"]
    sim = run_category_simulation(inp)
    cat = str(inp.get("category", "Water and dams"))

    if "water" in cat.lower() or "dam" in cat.lower():
        direct = [
            "The dam may change how much water reaches towns and farms downstream, especially in dry months.",
            "Creating a reservoir floods valley land and may require relocating nearby homes or farms.",
        ]
        indirect = [
            "Reduced seasonal river pulses can affect downstream fish habitats, wetlands, and groundwater recharge.",
            "Reservoir water availability can boost regional crop irrigation and clean hydropower generation.",
        ]
    elif "transport" in cat.lower():
        direct = [
            "Road or corridor construction clears vegetation along the route and increases local noise/dust.",
            "Vehicle traffic produces ongoing carbon emissions depending on fleet fuel and distance.",
        ]
        indirect = [
            "Corridors can split wildlife movement paths unless crossings are built.",
            "Faster transit can reduce congestion idling and improve rural market access.",
        ]
    else:
        direct = [
            "Developing the site converts existing land and disturbs topsoil and vegetation.",
            "Construction and operations add local water, energy, and emissions demand.",
        ]
        indirect = [
            "Surrounding habitats and stormwater drainage patterns may shift over time.",
            "Local employment and infrastructure access may improve alongside land-use pressure.",
        ]

    out = ImpactOutput(
        model_name=sim["model_name"],
        direct_impacts=direct,
        indirect_impacts=indirect,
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
    }
