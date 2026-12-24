from typing import Any
from backend.llm import generate_assistant_narrative


def explain_current_view(
    question: str,
    location_name: str,
    year: int,
    scenario: str,
    sim_snapshot: dict[str, Any],
    use_llm: bool = True,
) -> dict[str, Any]:
    """
    AI Environmental Guide: explains what the user is seeing in simple educational language,
    strictly distinguishing Historical observations, Current observations, Calculated estimates,
    and Modelled scenarios.
    """
    label = sim_snapshot.get("data_label", "MODELLED_SCENARIO")
    level = sim_snapshot.get("reservoir_level_pct", 0.0)
    down = sim_snapshot.get("downstream_flow_mcm", 0.0)
    evap = sim_snapshot.get("evaporation_mcm", 0.0)
    irr = sim_snapshot.get("irrigation_avail_mcm", 0.0)
    stress = sim_snapshot.get("stress_status", "Balanced")

    deterministic = (
        f"**What you are seeing ({location_name}, Year {year} · {scenario}):**\n"
        f"- **Data Category:** `{label}`\n"
        f"- **Reservoir Level:** `{level}%` (`{sim_snapshot.get('storage_mcm', 0)} MCM` stored) | "
        f"**Downstream River Flow:** `{down} MCM/yr` | **Evaporation:** `{evap} MCM/yr`.\n"
        f"- **Irrigation Availability:** `{irr} MCM/yr` | **Status:** `{stress}`.\n\n"
        f"**Why it changed & key assumptions:** Under *{scenario}*, inflow, evaporation, and irrigation "
        f"efficiency assumptions directly drive how much water remains for downstream ecology vs. storage. "
        f"Switching toward **Climate-Resilient Management** (drip irrigation + 32% environmental flow) "
        f"improves downstream river health and drought resilience.\n\n"
        f"*Note: Screening calculations and modelled projections explore possibilities under stated assumptions; "
        f"they are not measured future telemetry.*"
    )

    if use_llm:
        text, used_llm = generate_assistant_narrative(
            question or f"Explain what is happening at {location_name} in {year} under {scenario}.",
            f"Location: {location_name}, Year: {year}, Scenario: {scenario}, Label: {label}",
            deterministic,
        )
    else:
        text, used_llm = deterministic, False

    return {"explanation": text, "used_llm": used_llm, "data_label": label}
