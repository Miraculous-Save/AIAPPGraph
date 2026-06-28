from __future__ import annotations

from aiappgraph.ai.prompts import build_navigation_prompt
from aiappgraph.navigation.contracts import NavigationContext, NavigationPlan, NavigationTarget


def render_navigation_prompt(
    target: NavigationTarget,
    context: NavigationContext,
    plan: NavigationPlan,
) -> dict[str, object]:
    prompt = build_navigation_prompt(target, context, plan)
    structured_actions = [decision.model_dump() for decision in plan.decisions]
    return {
        "system_prompt": prompt.system_prompt,
        "user_prompt": prompt.user_prompt,
        "image_paths": prompt.image_paths,
        "mode": plan.mode,
        "summary": plan.summary,
        "function_path": plan.function_path,
        "decisions": structured_actions,
        "structured_actions": structured_actions,
    }
