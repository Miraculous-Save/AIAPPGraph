from __future__ import annotations

from aiappgraph.exploration.contracts import ExplorationFrontier, ObservedPageSnapshot


def build_frontier(snapshot: ObservedPageSnapshot, candidate_actions: list[str]) -> ExplorationFrontier:
    return ExplorationFrontier(
        page_instance_id=snapshot.page_instance_id,
        candidate_actions=[action for action in candidate_actions if action],
    )
