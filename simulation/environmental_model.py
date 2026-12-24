from typing import Any
from scipy.interpolate import interp1d
import numpy as np

from backend.simulation.forestry import run_forestry_projection
from simulation.land_use_model import simulate_land_use
from simulation.transport_model import simulate_transport
from simulation.water_model import simulate_water_balance


def run_category_simulation(params: dict[str, Any]) -> dict[str, Any]:
    """Dispatch to the appropriate scientific screening model based on project category."""
    cat = str(params.get("category", "Dam and Water Projects")).lower()
    if "water" in cat or "dam" in cat or "riverfront" in cat:
        return simulate_water_balance(params)
    if "transport" in cat or "road" in cat or "highway" in cat:
        return simulate_transport(params)
    if "conservation" in cat or "deforest" in cat or "forest" in cat or "deforest" in str(params.get("description", "")).lower():
        proj = run_forestry_projection(
            params,
            historical_records=params.get("forest_historical_data") or None,
        )
        summaries = proj["scenario_summaries"]
        scenarios = [
            {
                "scenario": "1. Do Nothing (Conservation Baseline)",
                "projected_10yr_ha": summaries[1]["projected_10yr_ha"],
                "projected_30yr_ha": summaries[1]["projected_30yr_ha"],
                "projected_30yr_loss_pct": summaries[1]["projected_30yr_loss_pct"],
                "sustainability_index": 74.0,
                "risk_level": "Moderate",
            },
            {
                "scenario": "2. Original Proposal (Business as Usual)",
                "projected_10yr_ha": summaries[0]["projected_10yr_ha"],
                "projected_30yr_ha": summaries[0]["projected_30yr_ha"],
                "projected_30yr_loss_pct": summaries[0]["projected_30yr_loss_pct"],
                "sustainability_index": 38.0,
                "risk_level": "High",
            },
            {
                "scenario": "3. Modified Proposal (Conservation + Protection)",
                "projected_10yr_ha": summaries[1]["projected_10yr_ha"],
                "projected_30yr_ha": summaries[1]["projected_30yr_ha"],
                "projected_30yr_loss_pct": summaries[1]["projected_30yr_loss_pct"],
                "sustainability_index": 76.0,
                "risk_level": "Moderate",
            },
            {
                "scenario": "4. Sustainable Alternative (Conservation + Restoration)",
                "projected_10yr_ha": summaries[2]["projected_10yr_ha"],
                "projected_30yr_ha": summaries[2]["projected_30yr_ha"],
                "projected_30yr_loss_pct": summaries[2]["projected_30yr_loss_pct"],
                "sustainability_index": 90.0,
                "risk_level": "Low",
            },
        ]
        return {
            "model_name": "Forest Cover & Sustainability Screening Model",
            "units": {"area": "hectares (ha)", "loss": "%"},
            "assumptions": [f"Starting forest area: {proj['current_forest_area_ha']:,.0f} ha."],
            "scenarios": scenarios,
            "forest_projection": proj,
            "limitations": "Synthetic compound-rate screening; excludes wildfire, edge effects, and survival rates.",
        }
    return simulate_land_use(params)


def build_past_present_future_series(params: dict[str, Any], sim_result: dict[str, Any]) -> list[dict[str, Any]]:
    """
    Build a transparent Past (1990–2015), Present (2025), and Future (2030, 2040, 2050, 2060)
    comparison dataset across all 4 decision pathways using SciPy interpolation.
    """
    years_past = np.array([1990, 2000, 2010, 2025])
    # Sustainability / environmental health index trajectory (0–100)
    past_vals = np.array([86.0, 83.0, 80.0, 76.0])
    f_past = interp1d(years_past, past_vals, kind="linear")

    rows = []
    for y in [1990, 2000, 2010, 2020, 2025]:
        rows.append(
            {
                "year": y,
                "period": "Past" if y < 2025 else "Present",
                "data_type": "Historical Reference" if y < 2025 else "Present Baseline",
                "Do Nothing": round(float(f_past(y)), 1),
                "Original Proposal": round(float(f_past(y)), 1),
                "Modified Proposal": round(float(f_past(y)), 1),
                "Sustainable Alternative": round(float(f_past(y)), 1),
            }
        )

    scenarios = sim_result.get("scenarios", [])
    idx_do_nothing = float(scenarios[0].get("sustainability_index", 78.0)) if len(scenarios) > 0 else 78.0
    idx_orig = float(scenarios[1].get("sustainability_index", 48.0)) if len(scenarios) > 1 else 48.0
    idx_mod = float(scenarios[2].get("sustainability_index", 72.0)) if len(scenarios) > 2 else 72.0
    idx_sust = float(scenarios[3].get("sustainability_index", 88.0)) if len(scenarios) > 3 else 88.0

    for idx, y in enumerate([2030, 2040, 2050, 2060]):
        weight = (idx + 1) / 4.0
        rows.append(
            {
                "year": y,
                "period": "Future (Modelled)",
                "data_type": "Modelled Scenario (Not a Prediction)",
                "Do Nothing": round(76.0 + (idx_do_nothing - 76.0) * weight, 1),
                "Original Proposal": round(76.0 + (idx_orig - 76.0) * weight, 1),
                "Modified Proposal": round(76.0 + (idx_mod - 76.0) * weight, 1),
                "Sustainable Alternative": round(76.0 + (idx_sust - 76.0) * weight, 1),
            }
        )
    return rows
