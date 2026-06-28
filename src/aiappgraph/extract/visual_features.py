from __future__ import annotations

from pathlib import Path

from aiappgraph.utils.hashing import sha1_file_prefix


def visual_signature_for_screenshots(paths: list[Path]) -> str:
    hashes = [sha1_file_prefix(path) for path in paths if path.exists()]
    return "|".join(sorted(hashes))
