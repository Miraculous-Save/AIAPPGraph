from __future__ import annotations

from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ObservedPageSnapshot(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    page_instance_id: str
    title: str | None = None
    screenshot_paths: list[str] = Field(default_factory=list)
    ui_tree: Any | None = None
    summary: str = ""
    incoming_action: str | None = None


class ExplorationFrontier(BaseModel):
    page_instance_id: str
    candidate_actions: list[str] = Field(default_factory=list)


class DiscoveryDecision(BaseModel):
    decision_type: str
    mapped_function_id: str | None = None
    proposed_function_name: str | None = None
    proposed_edge_from: str | None = None
    confidence: float = 0.0
    why: str = ""


class GraphMutation(BaseModel):
    mutation_type: str
    node_payload: dict[str, object] | None = None
    edge_payload: dict[str, object] | None = None
