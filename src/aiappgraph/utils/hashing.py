from __future__ import annotations

import hashlib
from collections import Counter
from pathlib import Path


def sha1_file_prefix(path: Path, prefix_bytes: int = 4096) -> str:
    digest = hashlib.sha1()
    with path.open("rb") as handle:
        digest.update(handle.read(prefix_bytes))
    return digest.hexdigest()


def counter_similarity(left: Counter[str], right: Counter[str]) -> float:
    if not left and not right:
        return 1.0
    left_keys = set(left)
    right_keys = set(right)
    union = left_keys | right_keys
    if not union:
        return 1.0
    numerator = sum(min(left[key], right[key]) for key in union)
    denominator = sum(max(left[key], right[key]) for key in union)
    return numerator / denominator if denominator else 1.0
