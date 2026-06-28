from aiappgraph.config import PipelineConfig
from aiappgraph.contracts.features import PageFeatureModel
from aiappgraph.dedup.equivalence import score_page_equivalence
from aiappgraph.models.page_instance import PageInstance


def make_page(page_id: str, layout_signature: str, interactive_signature: str, title_tokens: list[str], action_tokens: list[str]) -> PageInstance:
    feature = PageFeatureModel(
        page_instance_id=page_id,
        title_tokens=title_tokens,
        action_tokens=action_tokens,
        clickable_count=3,
        node_count=8,
        max_depth=3,
        control_type_histogram={"Button": 2, "Text": 4},
        clickable_type_histogram={"Button": 2},
        layout_signature=layout_signature,
        interactive_signature=interactive_signature,
        repeated_pattern_signature="",
        visual_signature="same-visual",
        incoming_action_tokens=["tap"],
        outgoing_action_tokens=["tap", "album"],
    )
    return PageInstance(
        page_instance_id=page_id,
        depth=1,
        title="发布页",
        layout_path=f"{page_id}.xml",
        screenshot_paths=[f"{page_id}.png"],
        feature=feature,
    )


def test_structure_threshold_blocks_merge() -> None:
    left = make_page("a", "aaaaaaaa", "sig-a", ["我的主页"], ["编辑资料"])
    right = make_page("b", "bbbbzzzz", "sig-b", ["他人主页"], ["关注", "私信"])
    config = PipelineConfig(dataset_dir=".", output_dir=".")  # type: ignore[arg-type]
    breakdown, _ = score_page_equivalence(left, right, config)
    assert breakdown.recommended_action == "keep_separate"


def test_high_similarity_can_merge() -> None:
    left = make_page("a", "same-layout", "sig-a", ["用户主页"], ["作品", "收藏"])
    right = make_page("b", "same-layout", "sig-b", ["用户主页"], ["作品", "收藏"])
    config = PipelineConfig(dataset_dir=".", output_dir=".")  # type: ignore[arg-type]
    breakdown, _ = score_page_equivalence(left, right, config)
    assert breakdown.structure_score == 1.0
    assert breakdown.total_score >= 0.8
