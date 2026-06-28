from aiappgraph.contracts.graph import FunctionEdgeModel, FunctionGraphModel, FunctionNodeModel
from aiappgraph.models.page_instance import PageInstance
from aiappgraph.contracts.features import PageFeatureModel
from aiappgraph.navigation.contracts import NavigationContext, NavigationTarget
from aiappgraph.navigation.planner import build_navigation_plan
from aiappgraph.navigation.prompting import render_navigation_prompt


def make_page(page_id: str) -> PageInstance:
    feature = PageFeatureModel(
        page_instance_id=page_id,
        title_tokens=[page_id],
        action_tokens=[page_id],
        clickable_count=1,
        node_count=1,
        max_depth=1,
        control_type_histogram={"Button": 1},
        clickable_type_histogram={"Button": 1},
        layout_signature=page_id,
        interactive_signature=page_id,
        repeated_pattern_signature="",
        visual_signature="",
        incoming_action_tokens=[],
        outgoing_action_tokens=[],
    )
    return PageInstance(
        page_instance_id=page_id,
        depth=0,
        title=page_id,
        layout_path=f"{page_id}.xml",
        screenshot_paths=[f"{page_id}.png"],
        feature=feature,
    )



def test_navigation_plan_prefers_known_path() -> None:
    graph = FunctionGraphModel(
        app_name="demo",
        function_nodes=[
            FunctionNodeModel(function_id="home", name="home", prototype_page_instance_id="p1"),
            FunctionNodeModel(function_id="publish", name="publish", prototype_page_instance_id="p2"),
        ],
        function_edges=[
            FunctionEdgeModel(
                from_function_id="home",
                to_function_id="publish",
                action_type="tap",
                action_label="+",
                action_position_bucket="bottom",
                support_count=3,
            )
        ],
    )
    context = NavigationContext(
        current_page=make_page("current"),
        current_function_id="home",
        recent_actions=["open_home"],
    )
    target = NavigationTarget(target_function_id="publish", target_description="发布页")

    plan = build_navigation_plan(graph, context, target)
    assert plan.mode == "known_path"
    assert plan.function_path == ["home", "publish"]
    assert plan.summary == "Follow 1 known graph step(s) from home to publish."
    assert plan.decisions[0].action_type == "tap"
    assert plan.decisions[0].target_text_hint == "+"
    assert plan.decisions[0].target_position_bucket == "bottom"
    assert plan.decisions[0].candidate_control_labels == ["+"]
    assert plan.decisions[0].support_count == 3
    assert plan.decisions[0].confidence == 0.9

    rendered = render_navigation_prompt(target, context, plan)
    assert rendered["mode"] == "known_path"
    assert rendered["summary"] == "Follow 1 known graph step(s) from home to publish."
    assert rendered["function_path"] == ["home", "publish"]
    assert rendered["structured_actions"] == rendered["decisions"]
    assert rendered["structured_actions"][0]["target_text_hint"] == "+"
    assert "结构化动作建议" in rendered["user_prompt"]
    assert "位置提示: bottom" in rendered["user_prompt"]



def test_navigation_plan_selects_strongest_edge_hint() -> None:
    graph = FunctionGraphModel(
        app_name="demo",
        function_nodes=[
            FunctionNodeModel(function_id="home", name="home", prototype_page_instance_id="p1"),
            FunctionNodeModel(function_id="publish", name="publish", prototype_page_instance_id="p2"),
        ],
        function_edges=[
            FunctionEdgeModel(
                from_function_id="home",
                to_function_id="publish",
                action_type="tap",
                action_label="",
                action_position_bucket="bottom",
                support_count=1,
            ),
            FunctionEdgeModel(
                from_function_id="home",
                to_function_id="publish",
                action_type="tap",
                action_label="发布",
                action_position_bucket="bottom",
                support_count=2,
            ),
        ],
    )
    context = NavigationContext(current_page=make_page("current"), current_function_id="home")
    target = NavigationTarget(target_function_id="publish", target_description="发布页")

    plan = build_navigation_plan(graph, context, target)
    assert plan.decisions[0].target_text_hint == "发布"
    assert plan.decisions[0].candidate_control_labels == ["发布"]
    assert plan.decisions[0].confidence == 0.82



def test_navigation_plan_falls_back_to_explore() -> None:
    graph = FunctionGraphModel(app_name="demo")
    context = NavigationContext(current_page=make_page("current"), current_function_id="home")
    target = NavigationTarget(target_function_id="publish", target_description="发布页")
    plan = build_navigation_plan(graph, context, target)
    assert plan.mode == "explore"
    assert plan.summary.startswith("The graph does not contain a confirmed path")
    assert plan.decisions[0].action_type == "explore"
    assert plan.decisions[0].fallback_strategy == "search nearby known entry points then expand frontier"
