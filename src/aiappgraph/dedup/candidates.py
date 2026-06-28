from __future__ import annotations

from itertools import combinations

from aiappgraph.contracts.features import PageFeatureModel


def generate_candidate_pairs(features: list[PageFeatureModel]) -> list[tuple[str, str]]:
    pairs: list[tuple[str, str]] = []
    for left, right in combinations(features, 2):
        if not _coarse_match(left, right):
            continue
        pairs.append((left.page_instance_id, right.page_instance_id))
    return pairs


def _coarse_match(left: PageFeatureModel, right: PageFeatureModel) -> bool:
    same_clickable_band = abs(left.clickable_count - right.clickable_count) <= max(2, min(left.clickable_count, right.clickable_count, 4))
    has_text_overlap = bool(set(left.title_tokens + left.action_tokens) & set(right.title_tokens + right.action_tokens))
    same_visual = bool(left.visual_signature and left.visual_signature == right.visual_signature)
    same_repeat_pattern = left.repeated_pattern_signature == right.repeated_pattern_signature
    return same_clickable_band and (has_text_overlap or same_visual or same_repeat_pattern)
