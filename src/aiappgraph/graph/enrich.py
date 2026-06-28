from __future__ import annotations

from aiappgraph.contracts.features import PairScoreBreakdownModel


def review_candidates(pair_scores: list[PairScoreBreakdownModel]) -> list[PairScoreBreakdownModel]:
    return [score for score in pair_scores if score.recommended_action == "needs_review"]
