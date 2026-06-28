from __future__ import annotations

from collections import deque

from aiappgraph.contracts.graph import FunctionEdgeModel, FunctionGraphModel


def find_function_path(graph: FunctionGraphModel, start_function_id: str, target_function_id: str) -> list[str]:
    if start_function_id == target_function_id:
        return [start_function_id]

    adjacency: dict[str, set[str]] = {}
    for edge in graph.function_edges:
        adjacency.setdefault(edge.from_function_id, set()).add(edge.to_function_id)
        adjacency.setdefault(edge.to_function_id, set())

    queue = deque([(start_function_id, [start_function_id])])
    visited = {start_function_id}
    while queue:
        current, path = queue.popleft()
        for neighbor in adjacency.get(current, set()):
            if neighbor in visited:
                continue
            next_path = [*path, neighbor]
            if neighbor == target_function_id:
                return next_path
            visited.add(neighbor)
            queue.append((neighbor, next_path))
    return []


def collect_edges_for_path(graph: FunctionGraphModel, function_path: list[str]) -> list[FunctionEdgeModel]:
    if len(function_path) < 2:
        return []

    edges: list[FunctionEdgeModel] = []
    for index in range(len(function_path) - 1):
        edge = select_best_edge(graph, function_path[index], function_path[index + 1])
        if edge is not None:
            edges.append(edge)
    return edges


def select_best_edge(
    graph: FunctionGraphModel,
    from_function_id: str,
    to_function_id: str,
) -> FunctionEdgeModel | None:
    candidates = [
        edge
        for edge in graph.function_edges
        if edge.from_function_id == from_function_id and edge.to_function_id == to_function_id
    ]
    if not candidates:
        return None
    return max(
        candidates,
        key=lambda edge: (
            edge.support_count,
            edge.action_label != "",
            edge.action_position_bucket != "unknown",
        ),
    )
