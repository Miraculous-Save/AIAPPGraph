from __future__ import annotations

import hashlib


def stable_function_id(seed: str) -> str:
    digest = hashlib.sha1(seed.encode("utf-8")).hexdigest()[:12]
    return f"function_{digest}"
