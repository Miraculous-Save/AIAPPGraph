from __future__ import annotations

from aiappgraph.contracts.graph import FunctionEdgeModel, FunctionGraphModel
from aiappgraph.navigation.contracts import NavigationContext, NavigationDecision, NavigationPlan, NavigationTarget
from aiappgraph.navigation.graph_search import collect_edges_for_path, find_function_path


UNKNOWN_TARGET_FALLBACK = "inspect clickable controls and explore conservatively"
MISSING_EDGE_FALLBACK = "if no control matches this edge hint, reassess the page and switch to explore mode"
NO_PATH_FALLBACK = "search nearby known entry points then expand frontier"


def build_navigation_plan(
    graph: FunctionGraphModel,
    context: NavigationContext,
    target: NavigationTarget,
) -> NavigationPlan:
    if not target.target_function_id or not context.current_function_id:
        return NavigationPlan(
            target_function_id=target.target_function_id,
            function_path=[],
            decisions=[
                NavigationDecision(
                    action_type="explore",
                    target_description=target.target_description or "unknown target",
                    fallback_strategy=UNKNOWN_TARGET_FALLBACK,
                    confidence=0.3,
                    why="Current function or target function is unknown.",
                )
            ],
            mode="explore",
            summary="No reliable node mapping is available, so the planner can only suggest conservative exploration.",
        )

    path = find_function_path(graph, context.current_function_id, target.target_function_id)
    if not path:
        return NavigationPlan(
            target_function_id=target.target_function_id,
            function_path=[],
            decisions=[
                NavigationDecision(
                    action_type="explore",
                    target_description=target.target_description or target.target_function_id,
                    target_function_id=target.target_function_id,
                    fallback_strategy=NO_PATH_FALLBACK,
                    confidence=0.4,
                    why="Knowledge graph has no confirmed path to the target.",
                )
            ],
            mode="explore",
            summary="The graph does not contain a confirmed path, so the planner falls back to guided exploration.",
        )

    path_edges = collect_edges_for_path(graph, path)
    decisions = [
        _build_known_path_decision(path[index], path[index + 1], path_edges[index] if index < len(path_edges) else None, index + 1)
        for index in range(len(path) - 1)
    ]
    return NavigationPlan(
        target_function_id=target.target_function_id,
        function_path=path,
        decisions=decisions,
        mode="known_path",
        summary=f"Follow {len(decisions)} known graph step(s) from {path[0]} to {path[-1]}.",
    )



def _build_known_path_decision(
    from_function_id: str,
    to_function_id: str,
    edge: FunctionEdgeModel | None,
    step_index: int,
) -> NavigationDecision:
    if edge is None:
        return NavigationDecision(
            action_type="tap",
            target_description=f"navigate from {from_function_id} to {to_function_id}",
            source_function_id=from_function_id,
            target_function_id=to_function_id,
            step_index=step_index,
            fallback_strategy=MISSING_EDGE_FALLBACK,
            confidence=0.6,
            why="The function path is known, but no edge evidence survived for this hop.",
        )

    labels = [edge.action_label] if edge.action_label else []
    target_description = _format_edge_target_description(edge, to_function_id)
    return NavigationDecision(
        action_type=edge.action_type,
        target_description=target_description,
        source_function_id=edge.from_function_id,
        target_function_id=edge.to_function_id,
        step_index=step_index,
        target_text_hint=edge.action_label or None,
        target_position_bucket=edge.action_position_bucket,
        candidate_control_labels=labels,
        fallback_strategy=MISSING_EDGE_FALLBACK,
        confidence=_edge_confidence(edge.support_count),
        support_count=edge.support_count,
        why="This step follows a confirmed function edge and reuses the strongest known control hint.",
    )



def _format_edge_target_description(edge: FunctionEdgeModel, to_function_id: str) -> str:
    label = edge.action_label.strip()
    if label:
        return f"tap control '{label}' to reach {to_function_id}"
    if edge.action_position_bucket != "unknown":
        return f"tap a {edge.action_position_bucket} control to reach {to_function_id}"
    return f"navigate from {edge.from_function_id} to {to_function_id}"



def _edge_confidence(support_count: int) -> float:
    if support_count >= 3:
        return 0.9
    if support_count == 2:
        return 0.82
    if support_count == 1:
        return 0.74
    return 0.6
