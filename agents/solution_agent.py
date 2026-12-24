from typing import Any
from agents.schemas import SolutionOutput


def solution_agent_node(state: dict[str, Any]) -> dict[str, Any]:
    """
    Agent 4: Solution Agent
    Generates specific, problem-linked alternatives and trade-off comparisons
    (environmental impact, resource availability, social impact, feasibility, remaining risks).
    """
    inp = state["inputs"]
    cat = str(inp.get("category", "Water and dams")).lower()

    if "water" in cat or "dam" in cat:
        alternatives = [
            {
                "option": "Original Proposal",
                "environmental_impact": "High downstream flow alteration & valley flooding",
                "resource_availability": "Maximum nominal storage",
                "social_impact": "Higher displacement risk",
                "feasibility": "Standard engineering, high capex",
                "remaining_risks": "Dry-season downstream shortages & siltation",
            },
            {
                "option": "Alternative A: Minimum Environmental Flow",
                "environmental_impact": "Moderate — protects aquatic ecosystems year-round",
                "resource_availability": "High, with guaranteed river reserve",
                "social_impact": "Protects downstream farmers and fisheries",
                "feasibility": "High (operational gate rule)",
                "remaining_risks": "Slightly lower peak irrigation storage in drought years",
            },
            {
                "option": "Alternative B: Seasonal Release Schedule",
                "environmental_impact": "Moderate — mimics natural monsoon/dry-season pulses",
                "resource_availability": "Balanced seasonal allocation",
                "social_impact": "Supports both upstream and downstream water users",
                "feasibility": "High (telemetry-guided gate operations)",
                "remaining_risks": "Requires reliable inflow forecasting",
            },
            {
                "option": "Alternative C: Smaller Reservoir / Alternative Site",
                "environmental_impact": "Low-Moderate — 30–50% smaller inundation area",
                "resource_availability": "Moderate storage",
                "social_impact": "45–72% fewer displaced residents",
                "feasibility": "Moderate (site reassessment needed)",
                "remaining_risks": "May require supplemental groundwater or check-dams",
            },
            {
                "option": "Alternative D: Watershed Recharge + Drip Irrigation",
                "environmental_impact": "Low — restores soil moisture and native vegetation",
                "resource_availability": "Distributed water savings",
                "social_impact": "Broad rural participation, zero displacement",
                "feasibility": "High over 5–10 year rollout",
                "remaining_risks": "Depends on farmer adoption and maintenance",
            },
        ]
        mitigations = [
            "Enforce a guaranteed minimum environmental flow downstream (35–42%+), especially in dry months.",
            "Adopt seasonal reservoir release schedules aligned with downstream ecological and farming calendars.",
            "Evaluate a smaller reservoir footprint paired with drip irrigation and watershed recharge.",
            "Include fish-passage corridors, sediment bypass gates, and fair community resettlement plans.",
        ]
    elif "transport" in cat:
        alternatives = [
            {
                "option": "Original Proposal",
                "environmental_impact": "Higher land clearing & vehicle emissions",
                "resource_availability": "High road throughput",
                "social_impact": "Noise & severance near settlements",
                "feasibility": "Standard highway engineering",
                "remaining_risks": "Induced traffic growth over 10–20 years",
            },
            {
                "option": "Alternative A: Wildlife Crossings + Eco-Routing",
                "environmental_impact": "Moderate — preserves habitat connectivity",
                "resource_availability": "High throughput",
                "social_impact": "Lower human-wildlife conflict",
                "feasibility": "High (underpasses/overpasses)",
                "remaining_risks": "Tailpipe emissions remain unless fleet electrifies",
            },
            {
                "option": "Alternative B: Electric Transit + Rail Freight Shift",
                "environmental_impact": "Low — ~58% lower operational CO2e",
                "resource_availability": "Higher passenger/freight efficiency",
                "social_impact": "Cleaner air and equitable mobility",
                "feasibility": "Moderate-High with phased grid investment",
                "remaining_risks": "Requires last-mile feeder connectivity",
            },
        ]
        mitigations = [
            "Add wildlife underpasses/overpasses and vegetated stormwater bioswales along the corridor.",
            "Shift commuter and freight demand toward electrified public transit and rail.",
            "Avoid old-growth forest patches and align routes with existing disturbed corridors.",
        ]
    else:
        alternatives = [
            {
                "option": "Original Proposal",
                "environmental_impact": "Full site conversion & higher resource use",
                "resource_availability": "Full proposed output",
                "social_impact": "Local land-use disturbance",
                "feasibility": "Standard delivery",
                "remaining_risks": "Long-term habitat & water stress",
            },
            {
                "option": "Alternative A: Compact Design + Green Buffers",
                "environmental_impact": "Moderate — 28–45% smaller land footprint",
                "resource_availability": "High efficiency per hectare",
                "social_impact": "Lower community disruption",
                "feasibility": "High",
                "remaining_risks": "Requires stricter zoning & storm-water design",
            },
            {
                "option": "Alternative B: Nature-Based / Dual-Use Design",
                "environmental_impact": "Low — integrates native cover & water recycling",
                "resource_availability": "Sustainable long-term yield",
                "social_impact": "Co-benefits for local livelihoods",
                "feasibility": "Moderate-High",
                "remaining_risks": "Upfront planning coordination",
            },
        ]
        mitigations = [
            "Minimise land clearing by prioritising brownfield or already-degraded sites.",
            "Incorporate rainwater harvesting, green buffers, and closed-loop water recycling.",
            "Monitor biodiversity and community water access continuously after construction.",
        ]

    out = SolutionOutput(alternatives=alternatives, mitigation_measures=mitigations)
    return {
        "solution_output": out.model_dump(),
        "alternatives": alternatives,
        "mitigations": mitigations,
    }
