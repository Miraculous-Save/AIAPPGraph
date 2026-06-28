from aiappgraph.contracts.artifacts import ManifestModel


def test_manifest_defaults() -> None:
    manifest = ManifestModel(app_name="demo")
    assert manifest.platform == "HarmonyOS"
    assert manifest.pages_dir == "pages"
    assert manifest.edges_path == "edges/edges.jsonl"
