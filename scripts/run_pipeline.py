from pathlib import Path

from aiappgraph.cli.main import run_pipeline_command

if __name__ == "__main__":
    run_pipeline_command(dataset=Path("dataset"), out=Path("artifacts"))
