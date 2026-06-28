from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class VisionJudgePrompt:
    system_prompt: str
    user_prompt: str
    image_paths: list[str]


@dataclass(slots=True)
class VisionJudgeResult:
    same_function: bool | None
    confidence: float
    summary: str
    shared_function_evidence: list[str] = field(default_factory=list)
    different_function_evidence: list[str] = field(default_factory=list)
    risk_flags: list[str] = field(default_factory=list)
    recommended_action: str = "needs_review"
    raw_response: dict[str, Any] | None = None
