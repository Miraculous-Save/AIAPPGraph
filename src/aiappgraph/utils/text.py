from __future__ import annotations

import re
from collections import Counter

_DYNAMIC_NUMBER = re.compile(r"\d+")
_WHITESPACE = re.compile(r"\s+")
_TOKEN_SPLIT = re.compile(r"[^\w一-鿿]+")


def normalize_text(value: str | None) -> str:
    if not value:
        return ""
    text = value.strip().lower()
    text = _DYNAMIC_NUMBER.sub("<num>", text)
    text = _WHITESPACE.sub(" ", text)
    return text


def tokenize_text(value: str | None) -> list[str]:
    normalized = normalize_text(value)
    if not normalized:
        return []
    return [token for token in _TOKEN_SPLIT.split(normalized) if token]


def token_counter(values: list[str]) -> Counter[str]:
    counter: Counter[str] = Counter()
    for value in values:
        counter.update(tokenize_text(value))
    return counter
