from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class TraversalEdge:
    edge_id: str
    from_page_instance_id: str
    to_page_instance_id: str
    action_type: str
    action_label: str
    action_position_bucket: str
    source_edge_ids: list[str] = field(default_factory=list)
