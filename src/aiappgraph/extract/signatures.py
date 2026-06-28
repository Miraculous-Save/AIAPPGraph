from __future__ import annotations

import hashlib

from aiappgraph.models.ui_tree import UINode


def layout_signature(root: UINode) -> str:
    payload = ";".join(f"{node.depth}:{node.node_type}:{int(node.clickable)}" for node in root.iter_nodes())
    return hashlib.sha1(payload.encode("utf-8")).hexdigest()


def interactive_signature(root: UINode) -> str:
    payload = ";".join(
        f"{node.node_type}:{node.text}:{round(node.bounds.left, 2)}:{round(node.bounds.top, 2)}"
        for node in root.iter_clickable_nodes()
    )
    return hashlib.sha1(payload.encode("utf-8")).hexdigest()
