import re
from typing import Any
from pydantic import BaseModel, Field


class ProjectInput(BaseModel):
    project_name: str = Field(default="Environmental Decision Proposal")
    category: str = Field(default="Water and dams")
    description: str = Field(default="")
    location: str = Field(default="Jayakwadi Dam, Paithan, Maharashtra")
    latitude: float = Field(default=19.4856)
    longitude: float = Field(default=75.3706)
    scale_area_ha: float = Field(default=3500.0, ge=0.0)
    start_year: int = Field(default=2026, ge=1900, le=2100)
    completion_year: int = Field(default=2031, ge=1900, le=2150)
    benefits: str = Field(default="")
    concerns: str = Field(default="")
    annual_inflow_mcm: float = Field(default=2170.0, ge=0.0)
    proposed_storage_mcm: float = Field(default=1020.0, ge=0.0)
    baseline_downstream_mcm: float = Field(default=1450.0, ge=0.0)
    environmental_release_pct: int = Field(default=30, ge=0, le=100)
    annual_vehicle_km: float = Field(default=3200000.0, ge=0.0)
    emission_factor_kg_per_vehicle_km: float = Field(default=0.21, ge=0.0)
    affected_population: int = Field(default=4500, ge=0)
    rainfall_change_pct: float = Field(default=0.0)
    use_llm: bool = Field(default=True)


class ResearchOutput(BaseModel):
    summary: str
    environmental_factors: list[str]
    datasets: list[dict[str, Any]]
    rag_snippets: list[dict[str, Any]] = Field(default_factory=list)


class ImpactOutput(BaseModel):
    model_name: str
    direct_impacts: list[str]
    indirect_impacts: list[str]
    calculated_scenarios: list[dict[str, Any]]
    units: dict[str, str]
    assumptions: list[str]
    limitations: str


class ScenarioOutput(BaseModel):
    timeline_series: list[dict[str, Any]]
    horizon_highlights: list[str]


class SolutionOutput(BaseModel):
    alternatives: list[dict[str, Any]]
    mitigation_measures: list[str]


class VerificationOutput(BaseModel):
    verified_items: list[str]
    modelled_items: list[str]
    missing_information: list[str]
    uncertainty_notes: list[str]
    data_quality_badge: str


def extract_structured_from_description(description: str) -> dict[str, Any]:
    """
    Extract structured project category, missing-assumption prompts, and parameters
    from a natural-language project description.
    """
    txt = (description or "").lower()
    if any(k in txt for k in ["dam", "river", "reservoir", "irrigation", "hydro"]):
        category = "Water and dams"
        missing = ["Annual river inflow (MCM)", "Proposed reservoir storage (MCM)", "Minimum downstream release (%)"]
    elif any(k in txt for k in ["highway", "road", "rail", "transport", "traffic", "metro"]):
        category = "Transportation"
        missing = ["Estimated annual vehicle-km", "Corridor length / land area (ha)"]
    elif any(k in txt for k in ["solar", "wind", "power plant", "energy"]):
        category = "Energy"
        missing = ["Land area required (ha)", "Expected capacity (MW)"]
    elif any(k in txt for k in ["forest", "tree", "deforest", "conservation"]):
        category = "Environmental conservation"
        missing = ["Current forest area (ha)", "Annual loss or restoration rate"]
    elif any(k in txt for k in ["factory", "industrial", "plant"]):
        category = "Industrial development"
        missing = ["Site area (ha)", "Water & energy demand"]
    elif any(k in txt for k in ["city", "urban", "township", "housing"]):
        category = "Urban development"
        missing = ["Development footprint (ha)", "Projected population"]
    elif any(k in txt for k in ["farm", "agricult", "crop"]):
        category = "Agriculture"
        missing = ["Cultivated area (ha)", "Irrigation water demand"]
    else:
        category = "Construction and infrastructure"
        missing = ["Project footprint (ha)", "Nearby population"]

    # Extract any year mentioned
    years = [int(y) for y in re.findall(r"\b(20[2-6]\d)\b", description or "")]
    start_year = min(years) if years else 2026
    return {
        "suggested_category": category,
        "suggested_start_year": start_year,
        "missing_assumptions_to_confirm": missing,
    }
