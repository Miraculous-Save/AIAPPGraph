from __future__ import annotations

from dataclasses import dataclass, field

from aiappgraph.contracts.features import PageFeatureModel


@dataclass(slots=True)
class PageInstance:
    page_instance_id: str
    depth: int
    title: str | None
    layout_path: str
    screenshot_paths: list[str]
    feature: PageFeatureModel
    raw_page_hint: str | None = None
    crawl_session_id: str | None = None
    metadata: dict[str, str] = field(default_factory=dict)
    evidence_notes: list[str] = field(default_factory=list)
