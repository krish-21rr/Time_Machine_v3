from typing import Any, Callable, TypedDict
from langgraph.graph import StateGraph, END

from agents.impact_agent import impact_agent_node
from agents.research_agent import research_agent_node
from agents.scenario_agent import scenario_agent_node
from agents.solution_agent import solution_agent_node
from agents.verification_agent import verification_agent_node


class DecisionState(TypedDict, total=False):
    inputs: dict[str, Any]
    project_name: str
    category: str
    location: str
    mode: str
    research_output: dict[str, Any]
    datasets: list[dict[str, Any]]
    rag_snippets: list[dict[str, Any]]
    impact_output: dict[str, Any]
    sim_result: dict[str, Any]
    scenarios: list[dict[str, Any]]
    forest_projection: dict[str, Any] | None
    plain_impacts: dict[str, Any]
    scenario_output: dict[str, Any]
    timeline_series: list[dict[str, Any]]
    solution_output: dict[str, Any]
    alternatives: list[dict[str, Any]]
    mitigations: list[str]
    verification_output: dict[str, Any]
    executive_summary: str


AGENT_STEPS = [
    ("research", "Retrieving environmental data & baselines...", research_agent_node),
    ("impact", "Calculating environmental & social impacts...", impact_agent_node),
    ("scenario", "Modelling 2030–2060 future scenarios...", scenario_agent_node),
    ("solution", "Evaluating alternative solutions & mitigations...", solution_agent_node),
    ("verification", "Verifying sources, assumptions & uncertainties...", verification_agent_node),
]


def build_decision_graph():
    graph = StateGraph(DecisionState)
    for node_id, _, fn in AGENT_STEPS:
        graph.add_node(node_id, fn)
    graph.set_entry_point(AGENT_STEPS[0][0])
    for (nid, _, _), (next_id, _, _) in zip(AGENT_STEPS, AGENT_STEPS[1:]):
        graph.add_edge(nid, next_id)
    graph.add_edge(AGENT_STEPS[-1][0], END)
    return graph.compile()


decision_workflow = build_decision_graph()


def run_decision_workflow(
    inputs: dict[str, Any],
    on_step: Callable[[int, int, str], None] | None = None,
) -> dict[str, Any]:
    """Run the 5-agent LangGraph workflow with optional progress callback."""
    state: dict[str, Any] = {"inputs": inputs or {}}
    total = len(AGENT_STEPS)
    labels = {nid: msg for nid, msg, _ in AGENT_STEPS}

    idx = 0
    for event in decision_workflow.stream({"inputs": inputs or {}}, stream_mode="updates"):
        for nid, delta in event.items():
            idx += 1
            if isinstance(delta, dict):
                state.update(delta)
            if on_step:
                on_step(idx, total, labels.get(nid, "Finalizing..."))
    return state
