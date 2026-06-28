from __future__ import annotations

from pydantic import BaseModel, Field


class FunctionNodeModel(BaseModel):
    function_id: str
    name: str
    role: str = "generic"
    prototype_page_instance_id: str
    instance_page_ids: list[str] = Field(default_factory=list)
    instance_count: int = 0
    title_tokens: list[str] = Field(default_factory=list)
    action_tokens: list[str] = Field(default_factory=list)
    confidence: float = 0.0
    evidence_page_ids: list[str] = Field(default_factory=list)


class FunctionEdgeModel(BaseModel):
    from_function_id: str
    to_function_id: str
    action_type: str
    action_label: str
    action_position_bucket: str
    support_count: int = 0
    source_edge_ids: list[str] = Field(default_factory=list)


class FunctionGraphModel(BaseModel):
    app_name: str
    function_nodes: list[FunctionNodeModel] = Field(default_factory=list)
    function_edges: list[FunctionEdgeModel] = Field(default_factory=list)
    page_to_function: dict[str, str] = Field(default_factory=dict)
