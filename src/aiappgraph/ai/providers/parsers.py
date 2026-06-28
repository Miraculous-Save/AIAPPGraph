from __future__ import annotations

from typing import Any

from aiappgraph.ai.types import VisionJudgeResult


def parse_equivalence_response(raw_response: dict[str, Any]) -> VisionJudgeResult:
    return VisionJudgeResult(
        same_function=raw_response.get("same_function"),
        confidence=float(raw_response.get("confidence", 0.0) or 0.0),
        summary=str(raw_response.get("summary", "")),
        shared_function_evidence=[str(item) for item in raw_response.get("shared_function_evidence", [])],
        different_function_evidence=[str(item) for item in raw_response.get("different_function_evidence", [])],
        risk_flags=[str(item) for item in raw_response.get("risk_flags", [])],
        recommended_action=str(raw_response.get("recommended_action", "needs_review")),
        raw_response=raw_response,
    )
