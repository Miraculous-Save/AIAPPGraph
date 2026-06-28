from __future__ import annotations

import json
from collections import Counter
from pathlib import Path

from aiappgraph.contracts.features import PageFeatureModel
from aiappgraph.contracts.graph import FunctionGraphModel
from aiappgraph.extract.action_features import clickable_action_tokens, edge_action_tokens
from aiappgraph.extract.normalize import normalize_tree
from aiappgraph.extract.signatures import interactive_signature, layout_signature
from aiappgraph.extract.tree_features import clickable_histogram, control_histogram, max_depth, repeated_pattern_signature
from aiappgraph.extract.visual_features import visual_signature_for_screenshots
from aiappgraph.io.harmony_layout import parse_layout_file
from aiappgraph.io.manifest import load_manifest
from aiappgraph.io.traversal import load_page_instances, load_traversal_edges
from aiappgraph.models.page_instance import PageInstance
from aiappgraph.utils.text import tokenize_text


def validate_dataset(dataset_dir: Path) -> list[str]:
    errors: list[str] = []
    manifest = load_manifest(dataset_dir)
    pages_dir = dataset_dir / manifest.pages_dir
    layouts_dir = dataset_dir / manifest.layouts_dir
    screenshots_dir = dataset_dir / manifest.screenshots_dir
    edges_path = dataset_dir / manifest.edges_path

    for path, label in ((pages_dir, "pages_dir"), (layouts_dir, "layouts_dir"), (screenshots_dir, "screenshots_dir")):
        if not path.exists():
            errors.append(f"Missing {label}: {path}")

    page_instances = load_page_instances(pages_dir) if pages_dir.exists() else []
    known_pages = {page.page_instance_id for page in page_instances}
    for page in page_instances:
        if not (layouts_dir / page.layout_file).exists():
            errors.append(f"Missing layout for page {page.page_instance_id}: {page.layout_file}")
        for screenshot_file in page.screenshot_files:
            if not (screenshots_dir / screenshot_file).exists():
                errors.append(f"Missing screenshot for page {page.page_instance_id}: {screenshot_file}")

    for edge in load_traversal_edges(edges_path):
        if edge.from_page_instance_id not in known_pages:
            errors.append(f"Unknown from_page_instance_id in edge {edge.edge_id}: {edge.from_page_instance_id}")
        if edge.to_page_instance_id not in known_pages:
            errors.append(f"Unknown to_page_instance_id in edge {edge.edge_id}: {edge.to_page_instance_id}")

    return errors


def extract_page_features(dataset_dir: Path) -> list[PageFeatureModel]:
    manifest = load_manifest(dataset_dir)
    pages_dir = dataset_dir / manifest.pages_dir
    layouts_dir = dataset_dir / manifest.layouts_dir
    screenshots_dir = dataset_dir / manifest.screenshots_dir
    edges = load_traversal_edges(dataset_dir / manifest.edges_path)

    features: list[PageFeatureModel] = []
    for page in load_page_instances(pages_dir):
        root = parse_layout_file(
            layouts_dir / page.layout_file,
            screen_width=manifest.screen_width,
            screen_height=manifest.screen_height,
        )
        root = normalize_tree(root)
        all_nodes = root.iter_nodes()
        title_tokens = tokenize_text(page.metadata.title or page.raw_page_hint)
        action_tokens = clickable_action_tokens(root)
        feature = PageFeatureModel(
            page_instance_id=page.page_instance_id,
            title_tokens=title_tokens,
            action_tokens=action_tokens,
            clickable_count=len(root.iter_clickable_nodes()),
            node_count=len(all_nodes),
            max_depth=max_depth(root),
            control_type_histogram=dict(control_histogram(root)),
            clickable_type_histogram=dict(clickable_histogram(root)),
            layout_signature=layout_signature(root),
            interactive_signature=interactive_signature(root),
            repeated_pattern_signature=repeated_pattern_signature(root),
            visual_signature=visual_signature_for_screenshots(
                [screenshots_dir / screenshot for screenshot in page.screenshot_files]
            ),
            incoming_action_tokens=edge_action_tokens(edges, page.page_instance_id, "incoming"),
            outgoing_action_tokens=edge_action_tokens(edges, page.page_instance_id, "outgoing"),
        )
        features.append(feature)
    return features


def load_page_instances_for_scoring(dataset_dir: Path, features: list[PageFeatureModel]) -> dict[str, PageInstance]:
    manifest = load_manifest(dataset_dir)
    pages_dir = dataset_dir / manifest.pages_dir
    layouts_dir = dataset_dir / manifest.layouts_dir
    screenshots_dir = dataset_dir / manifest.screenshots_dir
    features_by_page = {feature.page_instance_id: feature for feature in features}
    page_by_id: dict[str, PageInstance] = {}
    for page in load_page_instances(pages_dir):
        feature = features_by_page[page.page_instance_id]
        page_by_id[page.page_instance_id] = PageInstance(
            page_instance_id=page.page_instance_id,
            depth=page.depth,
            title=page.metadata.title,
            layout_path=str(layouts_dir / page.layout_file),
            screenshot_paths=[str(screenshots_dir / screenshot) for screenshot in page.screenshot_files],
            feature=feature,
            raw_page_hint=page.raw_page_hint,
            crawl_session_id=page.crawl_session_id,
            metadata=page.metadata.extra,
        )
    return page_by_id


def dump_page_features(features: list[PageFeatureModel], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / "page_features.jsonl"
    with path.open("w", encoding="utf-8") as handle:
        for feature in features:
            handle.write(json.dumps(feature.model_dump(), ensure_ascii=False) + "\n")


def dump_clusters(clusters: list[list[str]], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "function_clusters.json").write_text(
        json.dumps(clusters, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def dump_review_candidates(scores: list[dict], output_dir: Path) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / "review_candidates.jsonl"
    with path.open("w", encoding="utf-8") as handle:
        for item in scores:
            handle.write(json.dumps(item, ensure_ascii=False) + "\n")


def dump_stats(features: list[PageFeatureModel], graph: FunctionGraphModel, output_dir: Path) -> None:
    stats = {
        "page_count": len(features),
        "function_node_count": len(graph.function_nodes),
        "function_edge_count": len(graph.function_edges),
        "cluster_size_histogram": dict(Counter(node.instance_count for node in graph.function_nodes)),
    }
    (output_dir / "stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2), encoding="utf-8")
