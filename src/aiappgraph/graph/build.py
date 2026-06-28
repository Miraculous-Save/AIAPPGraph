from __future__ import annotations

from collections import defaultdict

from aiappgraph.contracts.artifacts import TraversalEdgeModel
from aiappgraph.contracts.features import PageFeatureModel
from aiappgraph.contracts.graph import FunctionEdgeModel, FunctionGraphModel
from aiappgraph.dedup.canonicalize import build_function_nodes


def build_function_graph(
    app_name: str,
    features: list[PageFeatureModel],
    edges: list[TraversalEdgeModel],
    clusters: list[list[str]],
) -> FunctionGraphModel:
    feature_by_page = {feature.page_instance_id: feature for feature in features}
    nodes = build_function_nodes(clusters, feature_by_page)
    page_to_function = {
        page_id: node.function_id
        for node in nodes
        for page_id in node.instance_page_ids
    }

    grouped_edges: dict[tuple[str, str, str, str, str], list[str]] = defaultdict(list)
    for edge in edges:
        from_function = page_to_function.get(edge.from_page_instance_id)
        to_function = page_to_function.get(edge.to_page_instance_id)
        if not from_function or not to_function:
            continue
        label = edge.action.control_locator.text or edge.action.control_locator.class_name or edge.action.type
        bucket = _position_bucket_from_bounds(edge.action.control_locator.bounds)
        grouped_edges[(from_function, to_function, edge.action.type, label, bucket)].append(edge.edge_id)

    function_edges = [
        FunctionEdgeModel(
            from_function_id=from_function,
            to_function_id=to_function,
            action_type=action_type,
            action_label=action_label,
            action_position_bucket=action_bucket,
            support_count=len(edge_ids),
            source_edge_ids=edge_ids,
        )
        for (from_function, to_function, action_type, action_label, action_bucket), edge_ids in grouped_edges.items()
    ]

    return FunctionGraphModel(
        app_name=app_name,
        function_nodes=nodes,
        function_edges=function_edges,
        page_to_function=page_to_function,
    )


def _position_bucket_from_bounds(bounds: list[float] | None) -> str:
    if not bounds or len(bounds) < 4:
        return "unknown"
    center_y = (bounds[1] + bounds[3]) / 2.0
    if center_y < 0.2:
        return "top"
    if center_y > 0.8:
        return "bottom"
    return "middle"
