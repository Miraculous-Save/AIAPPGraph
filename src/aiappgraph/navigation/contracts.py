from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class NavigationTarget(BaseModel):
    target_function_id: str | None = None
    target_description: str | None = None


class NavigationContext(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    current_page: Any
    current_function_id: str | None = None
    available_function_ids: list[str] = Field(default_factory=list)
    recent_actions: list[str] = Field(default_factory=list)


class NavigationDecision(BaseModel):
    action_type: str
    target_description: str
    source_function_id: str | None = None
    target_function_id: str | None = None
    step_index: int | None = None
    target_bounds_hint: list[float] | None = None
    target_text_hint: str | None = None
    target_position_bucket: str | None = None
    candidate_control_labels: list[str] = Field(default_factory=list)
    fallback_strategy: str = "explore"
    confidence: float = 0.0
    support_count: int = 0
    why: str = ""


class NavigationPlan(BaseModel):
    target_function_id: str | None = None
    function_path: list[str] = Field(default_factory=list)
    decisions: list[NavigationDecision] = Field(default_factory=list)
    mode: str = "known_path"
    summary: str = ""
