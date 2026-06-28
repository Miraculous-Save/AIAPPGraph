from pathlib import Path

from aiappgraph.cli.main import validate_dataset_command

if __name__ == "__main__":
    validate_dataset_command(dataset=Path("dataset"))
