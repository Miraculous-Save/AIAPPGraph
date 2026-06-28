from __future__ import annotations

from aiappgraph.contracts.artifacts import TraversalEdgeModel
from aiappgraph.models.ui_tree import UINode
from aiappgraph.utils.text import tokenize_text


def clickable_action_tokens(root: UINode) -> list[str]:
    tokens: list[str] = []
    for node in root.iter_clickable_nodes():
        tokens.extend(tokenize_text(node.text))
        center_x, center_y = node.bounds.center()
        if center_y > 0.85:
            tokens.append("bottom-action")
        elif center_y < 0.2:
            tokens.append("top-action")
        else:
            tokens.append("mid-action")
        if center_x < 0.15:
            tokens.append("left-zone")
        elif center_x > 0.85:
            tokens.append("right-zone")
    return tokens


def edge_action_tokens(edges: list[TraversalEdgeModel], page_id: str, direction: str) -> list[str]:
    tokens: list[str] = []
    for edge in edges:
        if direction == "incoming" and edge.to_page_instance_id != page_id:
            continue
        if direction == "outgoing" and edge.from_page_instance_id != page_id:
            continue
        tokens.extend(tokenize_text(edge.action.control_locator.text))
        tokens.append(edge.action.type)
    return tokens
