from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(slots=True)
class NormalizedBounds:
    left: float
    top: float
    right: float
    bottom: float

    @property
    def width(self) -> float:
        return max(0.0, self.right - self.left)

    @property
    def height(self) -> float:
        return max(0.0, self.bottom - self.top)

    @property
    def area(self) -> float:
        return self.width * self.height

    def center(self) -> tuple[float, float]:
        return ((self.left + self.right) / 2.0, (self.top + self.bottom) / 2.0)


@dataclass(slots=True)
class UINode:
    node_id: str
    node_type: str
    text: str | None
    clickable: bool
    bounds: NormalizedBounds
    depth: int
    index_path: tuple[int, ...]
    attributes: dict[str, Any]
    children: list["UINode"]

    def iter_nodes(self) -> list["UINode"]:
        result = [self]
        for child in self.children:
            result.extend(child.iter_nodes())
        return result

    def iter_clickable_nodes(self) -> list["UINode"]:
        return [node for node in self.iter_nodes() if node.clickable]
