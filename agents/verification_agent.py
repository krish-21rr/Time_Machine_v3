from typing import Any
from agents.schemas import VerificationOutput
from backend.llm import generate_explanation, is_gemini_configured


def verification_agent_node(state: dict[str, Any]) -> dict[str, Any]:
    """
    Agent 5: Verification Agent
    Audits data quality, separates verified measurements from modelled estimates,
    flags missing information, and generates a plain-language executive summary.
    """
    inp = state["inputs"]
    datasets = state.get("datasets", [])
    sim = state.get("sim_result", {})

    verified_items = []
    missing_info = []
    for ds in datasets:
        if ds.get("available"):
            verified_items.append(
                f"{ds['dataset_name']} ({ds['source_org']}, {ds['period']}, retrieved {ds['retrieval_date']})"
            )
        else:
            missing_info.append(f"{ds['dataset_name']}: {ds.get('limitations', 'Unavailable')}")

    if state.get("rag_snippets"):
        verified_items.append(f"Uploaded user evidence indexed in ChromaDB ({len(state['rag_snippets'])} matching chunks).")
    else:
        missing_info.append("No site-specific EIA PDF or local gauge CSV uploaded by user.")

    modelled_items = [
        f"{sim.get('model_name', 'Screening Model')} — deterministic calculations with stated assumptions.",
        "2030–2060 timeline scenarios are conditional modelled comparisons, not certain predictions.",
    ]
    uncertainty_notes = [
        sim.get("limitations", "Screening calculations do not replace detailed engineering or field surveys."),
        "Do not select a final project option without site-level ecological, hydrological, and community validation.",
    ]

    badge = "Verified Baseline + Screening Model" if verified_items else "Screening Model (Limited Local Data)"
    out = VerificationOutput(
        verified_items=verified_items,
        modelled_items=modelled_items,
        missing_information=missing_info,
        uncertainty_notes=uncertainty_notes,
        data_quality_badge=badge,
    )

    fallback_summary = (
        f"**{inp.get('project_name')}** ({inp.get('category')}) at **{inp.get('location')}** was analysed "
        f"using {len(verified_items)} retrieved environmental dataset(s) and the {sim.get('model_name', 'screening model')}. "
        "Review the scenario comparisons, trade-offs, and uncertainties below before making decisions."
    )

    findings = [
        state.get("research_output", {}).get("summary", ""),
        f"Model used: {sim.get('model_name', 'Screening Model')}.",
    ]
    if inp.get("use_llm") and is_gemini_configured():
        exec_summary = generate_explanation(inp, state.get("scenarios", []), findings, fallback_summary)
        mode = "Gemini AI + Scientific Engine"
    else:
        exec_summary = fallback_summary
        mode = "Offline Deterministic Engine"

    return {
        "verification_output": out.model_dump(),
        "executive_summary": exec_summary,
        "mode": mode,
        "project_name": inp.get("project_name", "Environmental Decision"),
        "category": inp.get("category", "Other"),
        "location": inp.get("location", "Unspecified"),
    }
