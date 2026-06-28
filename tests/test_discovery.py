from aiappgraph.contracts.graph import FunctionGraphModel, FunctionNodeModel
from aiappgraph.exploration.contracts import DiscoveryDecision, ObservedPageSnapshot
from aiappgraph.exploration.discovery import build_graph_mutation, find_best_matching_function_node, propose_new_function_node
from aiappgraph.graph.mutate import apply_graph_mutation


def test_find_best_matching_function_node_by_title() -> None:
    graph = FunctionGraphModel(
        app_name="demo",
        function_nodes=[
            FunctionNodeModel(
                function_id="publish",
                name="publish",
                prototype_page_instance_id="p1",
                title_tokens=["发布页"],
            )
        ],
    )
    snapshot = ObservedPageSnapshot(page_instance_id="page-x", title="发布页", summary="发布入口页面")
    assert find_best_matching_function_node(snapshot, graph) == "publish"


def test_propose_new_function_node_returns_review_candidate() -> None:
    snapshot = ObservedPageSnapshot(page_instance_id="page-y", title="新功能页", summary="一个未知功能页面")
    decision = propose_new_function_node(snapshot, ["home"], ["tap +"])
    assert decision.decision_type == "needs_review"
    assert decision.proposed_function_name == "新功能页"


def test_apply_graph_mutation_adds_new_node() -> None:
    graph = FunctionGraphModel(app_name="demo")
    decision = DiscoveryDecision(
        decision_type="new_node",
        proposed_function_name="素材精选",
        proposed_edge_from="publish",
        confidence=0.8,
    )
    mutation = build_graph_mutation(decision)
    updated = apply_graph_mutation(graph, mutation)
    assert len(updated.function_nodes) == 1
    assert updated.function_nodes[0].name == "素材精选"
