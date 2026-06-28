from __future__ import annotations

from pydantic import BaseModel, Field


class ManifestModel(BaseModel):
    app_name: str
    app_package: str | None = None
    platform: str = "HarmonyOS"
    dataset_version: str = "1.0"
    crawler_version: str | None = None
    screen_width: int | None = None
    screen_height: int | None = None
    pages_dir: str = "pages"
    layouts_dir: str = "layouts"
    screenshots_dir: str = "screenshots"
    edges_path: str = "edges/edges.jsonl"


class PageMetadataModel(BaseModel):
    title: str | None = None
    tags: list[str] = Field(default_factory=list)
    extra: dict[str, str] = Field(default_factory=dict)


class PageInstanceModel(BaseModel):
    page_instance_id: str
    crawl_session_id: str
    depth: int = 0
    timestamp: str | None = None
    raw_page_hint: str | None = None
    layout_file: str
    screenshot_files: list[str] = Field(default_factory=list)
    source_action_id: str | None = None
    metadata: PageMetadataModel = Field(default_factory=PageMetadataModel)


class ActionLocatorModel(BaseModel):
    text: str | None = None
    bounds: list[float] | None = None
    resource_id: str | None = None
    class_name: str | None = None
    index_path: list[int] | None = None


class EdgeActionModel(BaseModel):
    type: str = "tap"
    control_locator: ActionLocatorModel = Field(default_factory=ActionLocatorModel)


class EdgeEvidenceModel(BaseModel):
    source: str = "destination_page"
    notes: str | None = None


class TraversalEdgeModel(BaseModel):
    edge_id: str
    from_page_instance_id: str
    to_page_instance_id: str
    action: EdgeActionModel = Field(default_factory=EdgeActionModel)
    evidence: EdgeEvidenceModel = Field(default_factory=EdgeEvidenceModel)


class AgentObservationModel(BaseModel):
    page_instance_id: str
    screenshot_paths: list[str] = Field(default_factory=list)
    layout_path: str | None = None
    action_history: list[str] = Field(default_factory=list)
