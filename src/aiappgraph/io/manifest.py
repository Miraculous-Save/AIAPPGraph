from __future__ import annotations

from pathlib import Path

from aiappgraph.contracts.artifacts import ManifestModel


def load_manifest(dataset_dir: Path) -> ManifestModel:
    manifest_path = dataset_dir / "manifest.json"
    return ManifestModel.model_validate_json(manifest_path.read_text(encoding="utf-8"))
