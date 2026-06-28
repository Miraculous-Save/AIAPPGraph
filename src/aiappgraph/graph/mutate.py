from __future__ import annotations

from aiappgraph.contracts.graph import FunctionEdgeModel, FunctionGraphModel, FunctionNodeModel
from aiappgraph.exploration.contracts import GraphMutation


def apply_graph_mutation(graph: FunctionGraphModel, mutation: GraphMutation) -> FunctionGraphModel:
    if mutation.mutation_type == "attach_evidence":
        return graph

    if mutation.mutation_type == "add_node" and mutation.node_payload:
        node = FunctionNodeModel(
            function_id=str(mutation.node_payload.get("function_id") or mutation.node_payload.get("name") or "new_function"),
            name=str(mutation.node_payload.get("name") or "new_function"),
            prototype_page_instance_id=str(mutation.node_payload.get("prototype_page_instance_id") or "unknown"),
            instance_page_ids=[],
            instance_count=0,
            confidence=float(mutation.node_payload.get("confidence") or 0.0),
        )
        graph.function_nodes.append(node)
        if mutation.edge_payload and mutation.edge_payload.get("from_function_id"):
            graph.function_edges.append(
                FunctionEdgeModel(
                    from_function_id=str(mutation.edge_payload["from_function_id"]),
                    to_function_id=node.function_id,
                    action_type="discover",
                    action_label="newly_discovered",
                    action_position_bucket="unknown",
                    support_count=1,
                    source_edge_ids=[],
                )
            )
    return graph
