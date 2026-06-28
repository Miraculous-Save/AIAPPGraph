from __future__ import annotations

from collections import Counter

from aiappgraph.models.ui_tree import UINode


def control_histogram(root: UINode) -> Counter[str]:
    return Counter(node.node_type for node in root.iter_nodes())


def clickable_histogram(root: UINode) -> Counter[str]:
    return Counter(node.node_type for node in root.iter_clickable_nodes())


def max_depth(root: UINode) -> int:
    return max((node.depth for node in root.iter_nodes()), default=0)


def repeated_pattern_signature(root: UINode) -> str:
    signatures: Counter[str] = Counter()
    for node in root.iter_nodes():
        if len(node.children) < 2:
            continue
        child_signature = "|".join(child.node_type for child in node.children)
        signatures[child_signature] += 1
    if not signatures:
        return ""
    return ";".join(f"{key}:{count}" for key, count in signatures.most_common(5))
