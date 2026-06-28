from aiappgraph.contracts.artifacts import TraversalEdgeModel
from aiappgraph.contracts.features import PageFeatureModel
from aiappgraph.graph.build import build_function_graph


def feature(page_id: str, title: str) -> PageFeatureModel:
    return PageFeatureModel(
        page_instance_id=page_id,
        title_tokens=[title],
        action_tokens=[title],
        clickable_count=2,
        node_count=5,
        max_depth=2,
        control_type_histogram={"Button": 2},
        clickable_type_histogram={"Button": 2},
        layout_signature=page_id,
        interactive_signature=page_id,
        repeated_pattern_signature="",
        visual_signature="",
        incoming_action_tokens=[],
        outgoing_action_tokens=[],
    )


def test_build_function_graph_collapses_clusters() -> None:
    features = [feature("home-1", "home"), feature("home-2", "home"), feature("publish-1", "publish")]
    edges = [
        TraversalEdgeModel.model_validate(
            {
                "edge_id": "e1",
                "from_page_instance_id": "home-1",
                "to_page_instance_id": "publish-1",
                "action": {"type": "tap", "control_locator": {"text": "+", "bounds": [0.45, 0.9, 0.55, 0.98]}},
                "evidence": {"source": "destination_page"},
            }
        )
    ]
    clusters = [["home-1", "home-2"], ["publish-1"]]
    graph = build_function_graph("demo", features, edges, clusters)

    assert len(graph.function_nodes) == 2
    assert len(graph.function_edges) == 1
    assert graph.function_edges[0].support_count == 1
