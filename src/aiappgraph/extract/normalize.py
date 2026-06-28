from __future__ import annotations

from aiappgraph.models.ui_tree import UINode


VOLATILE_KEYS = {"selected", "focused", "checked"}


def normalize_tree(node: UINode) -> UINode:
    node.attributes = {key: value for key, value in node.attributes.items() if key not in VOLATILE_KEYS}
    node.text = node.text or ""
    for child in node.children:
        normalize_tree(child)
    return node
