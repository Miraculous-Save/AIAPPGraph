from __future__ import annotations

from pydantic import BaseModel, Field


class PageFeatureModel(BaseModel):
    page_instance_id: str
    title_tokens: list[str] = Field(default_factory=list)
    action_tokens: list[str] = Field(default_factory=list)
    clickable_count: int = 0
    node_count: int = 0
    max_depth: int = 0
    control_type_histogram: dict[str, int] = Field(default_factory=dict)
    clickable_type_histogram: dict[str, int] = Field(default_factory=dict)
    layout_signature: str = ""
    interactive_signature: str = ""
    repeated_pattern_signature: str = ""
    visual_signature: str = ""
    incoming_action_tokens: list[str] = Field(default_factory=list)
    outgoing_action_tokens: list[str] = Field(default_factory=list)


class PairScoreBreakdownModel(BaseModel):
    page_a: str
    page_b: str
    structure_score: float
    clickable_score: float
    action_score: float
    text_score: float
    visual_score: float
    ai_vision_score: float = 0.0
    total_score: float
    recommended_action: str
    reasons: list[str] = Field(default_factory=list)
