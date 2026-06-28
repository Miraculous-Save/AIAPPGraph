from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path

from aiappgraph.models.ui_tree import UINode
from aiappgraph.utils.geometry import normalize_bounds
from aiappgraph.utils.text import normalize_text

_BOUNDS_PATTERN = re.compile(r"\[(\d+),(\d+)\]\[(\d+),(\d+)\]")


def parse_layout_file(layout_path: Path, screen_width: int | None = None, screen_height: int | None = None) -> UINode:
    root = ET.fromstring(layout_path.read_text(encoding="utf-8"))
    return _parse_element(root, depth=0, index_path=(), screen_width=screen_width, screen_height=screen_height)


def _parse_element(
    element: ET.Element,
    depth: int,
    index_path: tuple[int, ...],
    screen_width: int | None,
    screen_height: int | None,
) -> UINode:
    bounds = _parse_bounds(element.attrib.get("bounds", "[0,0][0,0]"), screen_width, screen_height)
    children = [
        _parse_element(child, depth + 1, index_path + (index,), screen_width, screen_height)
        for index, child in enumerate(list(element))
    ]
    return UINode(
        node_id=element.attrib.get("id", "/".join(map(str, index_path)) or "root"),
        node_type=element.attrib.get("type") or element.tag,
        text=normalize_text(element.attrib.get("text") or element.attrib.get("content-desc")),
        clickable=_as_bool(element.attrib.get("clickable")),
        bounds=bounds,
        depth=depth,
        index_path=index_path,
        attributes=dict(element.attrib),
        children=children,
    )


def _parse_bounds(raw_bounds: str, screen_width: int | None, screen_height: int | None):
    match = _BOUNDS_PATTERN.match(raw_bounds)
    if not match:
        return normalize_bounds(0, 0, 0, 0, screen_width, screen_height)
    left, top, right, bottom = map(float, match.groups())
    return normalize_bounds(left, top, right, bottom, screen_width, screen_height)


def _as_bool(value: str | None) -> bool:
    return str(value).lower() in {"1", "true", "yes"}
