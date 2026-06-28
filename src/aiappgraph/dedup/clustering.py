from __future__ import annotations

from collections import defaultdict

from aiappgraph.contracts.features import PairScoreBreakdownModel


def cluster_pages(page_ids: list[str], pair_scores: list[PairScoreBreakdownModel]) -> list[list[str]]:
    adjacency: dict[str, set[str]] = defaultdict(set)
    for page_id in page_ids:
        adjacency[page_id]
    for score in pair_scores:
        if score.recommended_action != "merge":
            continue
        adjacency[score.page_a].add(score.page_b)
        adjacency[score.page_b].add(score.page_a)
    visited: set[str] = set()
    clusters: list[list[str]] = []
    for page_id in page_ids:
        if page_id in visited:
            continue
        stack = [page_id]
        component: list[str] = []
        while stack:
            current = stack.pop()
            if current in visited:
                continue
            visited.add(current)
            component.append(current)
            stack.extend(adjacency[current] - visited)
        clusters.append(sorted(component))
    return sorted(clusters, key=lambda cluster: (len(cluster), cluster[0]), reverse=True)
