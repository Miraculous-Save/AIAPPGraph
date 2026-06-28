from pathlib import Path

from aiappgraph.cli.main import inspect_clusters_command

if __name__ == "__main__":
    inspect_clusters_command(artifacts=Path("artifacts"))
