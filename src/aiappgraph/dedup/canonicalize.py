from __future__ import annotations

from aiappgraph.contracts.features import PageFeatureModel
from aiappgraph.contracts.graph import FunctionNodeModel
from aiappgraph.utils.ids import stable_function_id


def build_function_nodes(clusters: list[list[str]], feature_by_page: dict[str, PageFeatureModel]) -> list[FunctionNodeModel]:
    nodes: list[FunctionNodeModel] = []
    for cluster in clusters:
        prototype = _choose_prototype(cluster, feature_by_page)
        feature = feature_by_page[prototype]
        name_tokens = feature.title_tokens or feature.action_tokens or [prototype]
        name = "_".join(name_tokens[:3])
        function_id = stable_function_id("|".join(cluster))
        nodes.append(
            FunctionNodeModel(
                function_id=function_id,
                name=name,
                prototype_page_instance_id=prototype,
                instance_page_ids=cluster,
                instance_count=len(cluster),
                title_tokens=feature.title_tokens,
                action_tokens=feature.action_tokens,
                confidence=1.0 if len(cluster) == 1 else 0.85,
            )
        )
    return nodes


def _choose_prototype(cluster: list[str], feature_by_page: dict[str, PageFeatureModel]) -> str:
    return sorted(
        cluster,
        key=lambda page_id: (
            -feature_by_page[page_id].clickable_count,
            -feature_by_page[page_id].node_count,
            page_id,
        ),
    )[0]
