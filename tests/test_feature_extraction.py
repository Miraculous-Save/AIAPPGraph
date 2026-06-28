from aiappgraph.extract.action_features import clickable_action_tokens
from aiappgraph.extract.signatures import interactive_signature, layout_signature
from aiappgraph.extract.tree_features import clickable_histogram, control_histogram, repeated_pattern_signature
from aiappgraph.models.ui_tree import NormalizedBounds, UINode


def build_tree() -> UINode:
    return UINode(
        node_id="root",
        node_type="Root",
        text="",
        clickable=False,
        bounds=NormalizedBounds(0, 0, 1, 1),
        depth=0,
        index_path=(),
        attributes={},
        children=[
            UINode(
                node_id="card-1",
                node_type="Card",
                text="笔记卡片",
                clickable=True,
                bounds=NormalizedBounds(0.1, 0.2, 0.9, 0.4),
                depth=1,
                index_path=(0,),
                attributes={},
                children=[],
            ),
            UINode(
                node_id="card-2",
                node_type="Card",
                text="笔记卡片",
                clickable=True,
                bounds=NormalizedBounds(0.1, 0.45, 0.9, 0.65),
                depth=1,
                index_path=(1,),
                attributes={},
                children=[],
            ),
        ],
    )


def test_feature_extractors() -> None:
    root = build_tree()
    assert control_histogram(root)["Card"] == 2
    assert clickable_histogram(root)["Card"] == 2
    assert repeated_pattern_signature(root) == "Card|Card:1"
    assert layout_signature(root)
    assert interactive_signature(root)
    assert clickable_action_tokens(root).count("mid-action") == 2
