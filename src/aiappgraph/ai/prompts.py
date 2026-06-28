from __future__ import annotations

from aiappgraph.ai.types import VisionJudgePrompt
from aiappgraph.models.page_instance import PageInstance
from aiappgraph.navigation.contracts import NavigationContext, NavigationPlan, NavigationTarget
from aiappgraph.exploration.contracts import ObservedPageSnapshot

SYSTEM_PROMPT = """
你是一名严谨的移动应用页面功能判定专家。你的任务不是判断两张图是否看起来相似，
也不是判断它们是否来自同一个 App，而是判断：这两个页面是否属于同一‘功能页面’。

请优先关注：
1. 页面承担的核心任务是否一致
2. 顶部/底部固定导航是否一致
3. 核心操作按钮是否一致
4. 可交互区域的布局和角色是否一致
5. 页面从用户视角提供的功能是否一致

请忽略或明显降权以下动态内容：
- 用户头像、昵称、ID
- 商品内容、笔记内容、封面图
- 点赞数、评论数、时间、浏览数
- 列表中具体卡片的文案或图片差异

严格约束：
- 不能仅因为“整体很像”就判定同功能
- 如果一个页面是“编辑资料”，另一个是“关注/私信他人主页”，应判定为不同功能
- 如果两个页面只是展示不同用户/不同内容，但固定结构、核心按钮、页面任务一致，可以判定为同功能
- 如果结构明显不一致，即使视觉风格接近，也不要轻易判定同功能

请仅返回 JSON，字段必须包含：
- same_function: true/false
- confidence: 0 到 1 之间的小数
- summary: 1 到 3 句中文结论
- shared_function_evidence: 字符串数组
- different_function_evidence: 字符串数组
- risk_flags: 字符串数组
- recommended_action: merge | keep_separate | needs_review
""".strip()

NAVIGATION_SYSTEM_PROMPT = """
你是一名移动应用导航规划专家。你的任务是基于已有知识图谱、当前页面观测和目标功能，
给出保守、可执行的下一步导航建议。

要求：
- 优先使用图谱中已知的路径和边
- 不要编造不存在的路径
- 如果无法确认到达目标的路径，请明确输出探索建议
- 输出应兼顾结构化执行和自然语言解释
""".strip()

EXPANSION_SYSTEM_PROMPT = """
你是一名应用知识图谱扩图专家。你的任务是判断当前页面是否已经能够映射到已有功能节点，
如果不能，再保守地提出候选新节点和新边。

要求：
- 不能因为内容不同就随意创建新节点
- 只有当页面任务、核心控件和主要交互结构明显不同，才建议新增节点
- 如果更像已有节点的新实例，应返回映射到已有节点
- 输出必须是结构化 JSON
""".strip()


def build_equivalence_prompt(page_a: PageInstance, page_b: PageInstance, rules_summary: str | None = None) -> VisionJudgePrompt:
    user_prompt = f"""
请判断以下两个页面是否属于同一功能页面。

页面 A:
- page_instance_id: {page_a.page_instance_id}
- 标题: {page_a.title or ''}
- 布局路径: {page_a.layout_path}
- 可点击数: {page_a.feature.clickable_count}
- 结构签名: {page_a.feature.layout_signature}
- 交互签名: {page_a.feature.interactive_signature}
- 标题词: {', '.join(page_a.feature.title_tokens)}
- 动作词: {', '.join(page_a.feature.action_tokens)}

页面 B:
- page_instance_id: {page_b.page_instance_id}
- 标题: {page_b.title or ''}
- 布局路径: {page_b.layout_path}
- 可点击数: {page_b.feature.clickable_count}
- 结构签名: {page_b.feature.layout_signature}
- 交互签名: {page_b.feature.interactive_signature}
- 标题词: {', '.join(page_b.feature.title_tokens)}
- 动作词: {', '.join(page_b.feature.action_tokens)}

规则层摘要:
{rules_summary or '无'}

特别要求：
- 请结合截图与结构摘要，判断两个页面是否承担相同功能
- 如果你认为只是“不同用户主页”或“不同内容详情页”，请明确指出
- 结论必须保守，证据不足时请选择 needs_review
""".strip()
    image_paths = [*page_a.screenshot_paths[:1], *page_b.screenshot_paths[:1]]
    return VisionJudgePrompt(system_prompt=SYSTEM_PROMPT, user_prompt=user_prompt, image_paths=image_paths)


def build_navigation_prompt(
    target: NavigationTarget,
    context: NavigationContext,
    plan: NavigationPlan,
) -> VisionJudgePrompt:
    step_lines = []
    for decision in plan.decisions:
        label_hint = ", ".join(decision.candidate_control_labels) or "无"
        step_lines.append(
            "- step {step}: {action} | 目标: {target_desc} | 文本提示: {text_hint} | 位置提示: {position_hint} | 兜底: {fallback}".format(
                step=decision.step_index or "?",
                action=decision.action_type,
                target_desc=decision.target_description,
                text_hint=decision.target_text_hint or label_hint,
                position_hint=decision.target_position_bucket or "无",
                fallback=decision.fallback_strategy,
            )
        )

    user_prompt = f"""
目标功能节点: {target.target_function_id or target.target_description}
当前页面: {context.current_page.page_instance_id}
当前页面疑似节点: {context.current_function_id or 'unknown'}
已知候选路径: {' -> '.join(plan.function_path) if plan.function_path else '无已知路径'}
最近动作历史: {', '.join(context.recent_actions) or '无'}
规划模式: {plan.mode}
规划摘要: {plan.summary or '无'}
结构化动作建议:
{chr(10).join(step_lines) if step_lines else '- 无'}

请输出面向手机 agent 的下一步导航建议，并优先复用知识图谱中已知路径；
如果无法确认路径，请输出探索建议和保守的 fallback。
优先使用已有边上的控件文本提示、位置提示和支持度较高的动作证据。
""".strip()
    return VisionJudgePrompt(
        system_prompt=NAVIGATION_SYSTEM_PROMPT,
        user_prompt=user_prompt,
        image_paths=context.current_page.screenshot_paths[:1],
    )


def build_graph_expansion_prompt(
    snapshot: ObservedPageSnapshot,
    nearest_known_nodes: list[str],
    action_history: list[str],
) -> VisionJudgePrompt:
    user_prompt = f"""
当前页面: {snapshot.page_instance_id}
标题: {snapshot.title or ''}
最近动作历史: {', '.join(action_history) or '无'}
最相近的已有功能节点: {', '.join(nearest_known_nodes) or '无'}
页面摘要: {snapshot.summary}

请判断该页面是否可以映射到已有功能节点；若不能，请保守地提出候选新节点名称、功能说明和可能的新边。
如果证据不足，请返回 needs_review 或 mapped_existing。
""".strip()
    return VisionJudgePrompt(
        system_prompt=EXPANSION_SYSTEM_PROMPT,
        user_prompt=user_prompt,
        image_paths=snapshot.screenshot_paths[:1],
    )
