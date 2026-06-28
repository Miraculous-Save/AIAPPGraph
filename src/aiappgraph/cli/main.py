from __future__ import annotations

import json
from pathlib import Path

import typer

from aiappgraph.ai.vision_judge import load_vision_client_from_config
from aiappgraph.config import PipelineConfig
from aiappgraph.dedup.candidates import generate_candidate_pairs
from aiappgraph.dedup.clustering import cluster_pages
from aiappgraph.dedup.equivalence import score_page_equivalence
from aiappgraph.graph.build import build_function_graph
from aiappgraph.graph.export import export_function_graph, export_pair_scores
from aiappgraph.graph.pipeline import (
    dump_clusters,
    dump_page_features,
    dump_review_candidates,
    dump_stats,
    extract_page_features,
    load_page_instances_for_scoring,
    validate_dataset,
)
from aiappgraph.io.manifest import load_manifest
from aiappgraph.io.traversal import load_traversal_edges
from aiappgraph.logging import configure_logging

app = typer.Typer(help="Build function-level app knowledge graphs from traversal artifacts.")


@app.command("validate-dataset")
def validate_dataset_command(dataset: Path, verbose: bool = False) -> None:
    configure_logging(verbose)
    errors = validate_dataset(dataset)
    if errors:
        for error in errors:
            typer.echo(error)
        raise typer.Exit(code=1)
    typer.echo("Dataset is valid.")


@app.command("run-pipeline")
def run_pipeline_command(
    dataset: Path,
    out: Path,
    use_ai_vision: bool = False,
    vision_provider: str = "stub",
    vision_model: str = "",
    verbose: bool = False,
) -> None:
    configure_logging(verbose)
    errors = validate_dataset(dataset)
    if errors:
        for error in errors:
            typer.echo(error)
        raise typer.Exit(code=1)

    config = PipelineConfig(dataset_dir=dataset, output_dir=out, use_ai_vision=use_ai_vision)
    config.vision.enabled = use_ai_vision
    config.vision.provider_name = vision_provider
    config.vision.model_name = vision_model
    config.ensure_output_dir()
    vision_client = load_vision_client_from_config(config.vision)

    manifest = load_manifest(dataset)
    features = extract_page_features(dataset)
    dump_page_features(features, out)
    page_by_id = load_page_instances_for_scoring(dataset, features)

    pair_score_payloads = []
    review_payloads = []
    breakdowns = []
    for page_a_id, page_b_id in generate_candidate_pairs(features):
        score, ai_result = score_page_equivalence(
            page_by_id[page_a_id],
            page_by_id[page_b_id],
            config,
            vision_client=vision_client,
        )
        breakdowns.append(score)
        payload = score.model_dump()
        if ai_result is not None:
            payload["ai_result"] = {
                "same_function": ai_result.same_function,
                "confidence": ai_result.confidence,
                "summary": ai_result.summary,
                "shared_function_evidence": ai_result.shared_function_evidence,
                "different_function_evidence": ai_result.different_function_evidence,
                "risk_flags": ai_result.risk_flags,
                "recommended_action": ai_result.recommended_action,
            }
        pair_score_payloads.append(payload)
        if score.recommended_action == "needs_review":
            review_payloads.append(payload)

    export_pair_scores(pair_score_payloads, out)
    clusters = cluster_pages([feature.page_instance_id for feature in features], breakdowns)
    dump_clusters(clusters, out)
    dump_review_candidates(review_payloads, out)

    graph = build_function_graph(
        app_name=manifest.app_name,
        features=features,
        edges=load_traversal_edges(dataset / manifest.edges_path),
        clusters=clusters,
    )
    export_function_graph(graph, out)
    dump_stats(features, graph, out)
    typer.echo(json.dumps({
        "page_count": len(features),
        "function_node_count": len(graph.function_nodes),
        "function_edge_count": len(graph.function_edges),
    }, ensure_ascii=False))


@app.command("inspect-clusters")
def inspect_clusters_command(artifacts: Path) -> None:
    cluster_path = artifacts / "function_clusters.json"
    data = json.loads(cluster_path.read_text(encoding="utf-8"))
    for index, cluster in enumerate(data, start=1):
        typer.echo(f"cluster {index}: size={len(cluster)} pages={', '.join(cluster)}")


@app.command("export-graph")
def export_graph_command(dataset: Path, out: Path, verbose: bool = False) -> None:
    run_pipeline_command(dataset=dataset, out=out, verbose=verbose)


if __name__ == "__main__":
    app()
