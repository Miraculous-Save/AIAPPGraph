from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class FunctionNode:
    function_id: str
    name: str
    prototype_page_instance_id: str
    instance_page_ids: list[str] = field(default_factory=list)
    title_tokens: list[str] = field(default_factory=list)
    action_tokens: list[str] = field(default_factory=list)
    confidence: float = 0.0
