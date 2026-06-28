from pathlib import Path

from aiappgraph.cli.main import export_graph_command

if __name__ == "__main__":
    export_graph_command(dataset=Path("dataset"), out=Path("artifacts"))
