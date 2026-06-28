from __future__ import annotations

from aiappgraph.ai.prompts import build_graph_expansion_prompt
from aiappgraph.contracts.graph import FunctionGraphModel
from aiappgraph.exploration.contracts import DiscoveryDecision, GraphMutation, ObservedPageSnapshot


def find_best_matching_function_node(snapshot: ObservedPageSnapshot, graph: FunctionGraphModel) -> str | None:
    normalized_title = (snapshot.title or "").strip().lower()
    for node in graph.function_nodes:
        if normalized_title and normalized_title in {token.lower() for token in node.title_tokens}:
            return node.function_id
    return None


def propose_new_function_node(
    snapshot: ObservedPageSnapshot,
    nearest_known_nodes: list[str],
    action_history: list[str],
) -> DiscoveryDecision:
    prompt = build_graph_expansion_prompt(snapshot, nearest_known_nodes, action_history)
    return DiscoveryDecision(
        decision_type="needs_review",
        proposed_function_name=snapshot.title or snapshot.page_instance_id,
        confidence=0.5,
        why=prompt.user_prompt,
    )


def build_graph_mutation(decision: DiscoveryDecision) -> GraphMutation:
    if decision.decision_type == "mapped_existing":
        return GraphMutation(
            mutation_type="attach_evidence",
            node_payload={"function_id": decision.mapped_function_id},
        )
    return GraphMutation(
        mutation_type="add_node",
        node_payload={"name": decision.proposed_function_name, "confidence": decision.confidence},
        edge_payload={"from_function_id": decision.proposed_edge_from} if decision.proposed_edge_from else None,
    )
