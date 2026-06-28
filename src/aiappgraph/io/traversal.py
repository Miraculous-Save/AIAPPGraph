from __future__ import annotations

import json
from pathlib import Path

from aiappgraph.contracts.artifacts import PageInstanceModel, TraversalEdgeModel


def load_page_instances(pages_dir: Path) -> list[PageInstanceModel]:
    items: list[PageInstanceModel] = []
    for page_path in sorted(pages_dir.glob("*.json")):
        items.append(PageInstanceModel.model_validate_json(page_path.read_text(encoding="utf-8")))
    return items


def load_traversal_edges(edges_path: Path) -> list[TraversalEdgeModel]:
    items: list[TraversalEdgeModel] = []
    if not edges_path.exists():
        return items
    with edges_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            items.append(TraversalEdgeModel.model_validate(json.loads(line)))
    return items
