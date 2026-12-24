from typing import Any
from agents.schemas import ResearchOutput
from data.retrieval import EvidenceStore
from data.sources import gather_all_traceable_sources


def research_agent_node(state: dict[str, Any]) -> dict[str, Any]:
    """
    Agent 1: Research Agent
    Retrieves real environmental datasets (NASA POWER, World Bank, India/Maharashtra portals)
    and queries ChromaDB for uploaded PDF/CSV/JSON/webpage evidence.
    """
    inp = state["inputs"]
    lat = float(inp.get("latitude", 19.4856) or 19.4856)
    lon = float(inp.get("longitude", 75.3706) or 75.3706)
    loc = str(inp.get("location", "Maharashtra, India"))
    cat = str(inp.get("category", "Water and dams"))

    datasets = gather_all_traceable_sources(lat, lon, loc)

    # Query ChromaDB if user uploaded documents
    rag_snippets: list[dict[str, Any]] = []
    try:
        store = EvidenceStore()
        if store.count() > 0:
            rag_snippets = store.query(f"{cat} {loc} {inp.get('description', '')}", n_results=4)
    except Exception:
        rag_snippets = []

    factors_map = {
        "Water and dams": ["River flow & seasonal availability", "Downstream communities & ecology", "Rainfall & evaporation", "Land inundation"],
        "Transportation": ["Tailpipe emissions & air quality", "Habitat fragmentation", "Fuel consumption", "Runoff & noise"],
        "Environmental conservation": ["Canopy cover & biodiversity", "Carbon storage", "Watershed protection", "Community livelihoods"],
    }
    factors = factors_map.get(cat, ["Land conversion & soil", "Vegetation & biodiversity", "Water & energy demand", "Local communities"])

    nasa = datasets[0] if datasets else {}
    nasa_line = (
        f"NASA POWER climatology at ({lat:.2f}, {lon:.2f}): ~{nasa.get('annual_precipitation_mm')} mm/yr rainfall, "
        f"mean temperature {nasa.get('mean_temperature_c')} °C."
        if nasa.get("available")
        else "NASA POWER climatology could not be retrieved in this session."
    )

    out = ResearchOutput(
        summary=f"Retrieved {sum(1 for d in datasets if d.get('available'))} active environmental sources for {loc}. {nasa_line}",
        environmental_factors=factors,
        datasets=datasets,
        rag_snippets=rag_snippets,
    )
    return {
        "research_output": out.model_dump(),
        "datasets": datasets,
        "rag_snippets": rag_snippets,
    }
