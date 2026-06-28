from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import networkx as nx

from aiappgraph.contracts.graph import FunctionGraphModel


def export_function_graph(graph: FunctionGraphModel, output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "function_graph.json").write_text(
        graph.model_dump_json(indent=2),
        encoding="utf-8",
    )
    nx_graph = nx.DiGraph(app_name=graph.app_name)
    for node in graph.function_nodes:
        nx_graph.add_node(node.function_id, **node.model_dump())
    for edge in graph.function_edges:
        nx_graph.add_edge(edge.from_function_id, edge.to_function_id, **edge.model_dump())
    nx.write_graphml(nx_graph, output_dir / "function_graph.graphml")


def export_pair_scores(scores: list[dict[str, Any]], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / "pair_scores.jsonl"
    with path.open("w", encoding="utf-8") as handle:
        for score in scores:
            handle.write(json.dumps(score, ensure_ascii=False) + "\n")
