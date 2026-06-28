from __future__ import annotations

from collections import Counter

from aiappgraph.ai.prompts import build_equivalence_prompt
from aiappgraph.ai.vision_judge import StubVisionJudgeClient, VisionJudgeClient, VisionJudgeResult
from aiappgraph.config import PipelineConfig
from aiappgraph.contracts.features import PairScoreBreakdownModel
from aiappgraph.models.page_instance import PageInstance
from aiappgraph.utils.hashing import counter_similarity
from aiappgraph.utils.text import token_counter


def score_page_equivalence(
    page_a: PageInstance,
    page_b: PageInstance,
    config: PipelineConfig,
    vision_client: VisionJudgeClient | None = None,
) -> tuple[PairScoreBreakdownModel, VisionJudgeResult | None]:
    left = page_a.feature
    right = page_b.feature

    structure_score = _signature_similarity(left.layout_signature, right.layout_signature)
    clickable_score = counter_similarity(
        Counter(left.clickable_type_histogram),
        Counter(right.clickable_type_histogram),
    )
    action_score = counter_similarity(
        token_counter(left.outgoing_action_tokens + left.incoming_action_tokens),
        token_counter(right.outgoing_action_tokens + right.incoming_action_tokens),
    )
    text_score = counter_similarity(
        token_counter(left.title_tokens + left.action_tokens),
        token_counter(right.title_tokens + right.action_tokens),
    )
    visual_score = _signature_similarity(left.visual_signature, right.visual_signature)

    ai_result: VisionJudgeResult | None = None
    ai_vision_score = 0.0
    should_call_ai = config.use_ai_vision and structure_score >= config.hard_structure_threshold * 0.8
    if should_call_ai:
        client = vision_client or StubVisionJudgeClient()
        prompt = build_equivalence_prompt(
            page_a,
            page_b,
            rules_summary=(
                f"structure={structure_score:.3f}, clickable={clickable_score:.3f}, "
                f"action={action_score:.3f}, text={text_score:.3f}, visual={visual_score:.3f}"
            ),
        )
        ai_result = client.judge_page_equivalence(page_a, page_b, prompt)
        if ai_result.same_function is True:
            ai_vision_score = ai_result.confidence
        elif ai_result.same_function is False:
            ai_vision_score = max(0.0, 1.0 - ai_result.confidence)

    score_components = [
        (structure_score, config.weights.structure),
        (clickable_score, config.weights.clickable_controls),
        (action_score, config.weights.action_inventory),
        (text_score, config.weights.text),
        (visual_score, config.weights.visual_hash),
    ]
    if ai_result is not None and ai_result.same_function is not None:
        score_components.append((ai_vision_score, config.weights.ai_vision))

    weighted_sum = sum(score * weight for score, weight in score_components)
    active_weight_sum = sum(weight for _, weight in score_components)
    total_score = weighted_sum / active_weight_sum if active_weight_sum else 0.0

    reasons: list[str] = []
    if structure_score < config.hard_structure_threshold:
        reasons.append("structure_below_hard_threshold")
    if ai_result is not None and ai_result.risk_flags:
        reasons.extend(ai_result.risk_flags)

    recommended_action = _recommend_action(
        structure_score=structure_score,
        total_score=total_score,
        config=config,
        ai_result=ai_result,
    )
    breakdown = PairScoreBreakdownModel(
        page_a=page_a.page_instance_id,
        page_b=page_b.page_instance_id,
        structure_score=structure_score,
        clickable_score=clickable_score,
        action_score=action_score,
        text_score=text_score,
        visual_score=visual_score,
        ai_vision_score=ai_vision_score,
        total_score=total_score,
        recommended_action=recommended_action,
        reasons=reasons,
    )
    return breakdown, ai_result


def _recommend_action(
    structure_score: float,
    total_score: float,
    config: PipelineConfig,
    ai_result: VisionJudgeResult | None,
) -> str:
    if structure_score < config.hard_structure_threshold:
        return "keep_separate"
    if ai_result is not None and ai_result.recommended_action == "keep_separate":
        return "keep_separate"
    if total_score >= config.auto_merge_threshold:
        return "merge"
    if total_score >= config.ambiguous_lower_bound:
        return "needs_review"
    return "keep_separate"


def _signature_similarity(left: str, right: str) -> float:
    if not left and not right:
        return 1.0
    if not left or not right:
        return 0.0
    if left == right:
        return 1.0
    overlap = sum(1 for a, b in zip(left, right, strict=False) if a == b)
    return overlap / max(len(left), len(right))
