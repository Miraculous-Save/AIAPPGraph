from __future__ import annotations

from aiappgraph.models.ui_tree import NormalizedBounds


def normalize_bounds(left: float, top: float, right: float, bottom: float, screen_width: int | None, screen_height: int | None) -> NormalizedBounds:
    width = float(screen_width or 1)
    height = float(screen_height or 1)
    return NormalizedBounds(
        left=max(0.0, left / width),
        top=max(0.0, top / height),
        right=max(0.0, right / width),
        bottom=max(0.0, bottom / height),
    )


def position_bucket(bounds: NormalizedBounds) -> str:
    _, center_y = bounds.center()
    if center_y < 0.2:
        return "top"
    if center_y > 0.8:
        return "bottom"
    return "middle"
