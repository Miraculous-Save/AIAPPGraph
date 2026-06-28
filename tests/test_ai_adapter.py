from aiappgraph.ai.types import VisionJudgePrompt
from aiappgraph.ai.vision_judge import StubVisionJudgeClient, TemplateVisionJudgeClient, load_vision_client_from_config
from aiappgraph.config import VisionConfig
from aiappgraph.contracts.features import PageFeatureModel
from aiappgraph.models.page_instance import PageInstance


def build_page(page_id: str) -> PageInstance:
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


def test_load_stub_vision_client() -> None:
    client = load_vision_client_from_config(VisionConfig())
    assert isinstance(client, StubVisionJudgeClient)


def test_load_template_vision_client() -> None:
    client = load_vision_client_from_config(
        VisionConfig(enabled=True, provider_name="template", model_name="demo-model")
    )
    assert isinstance(client, TemplateVisionJudgeClient)


def test_template_vision_client_is_explicitly_unimplemented() -> None:
    client = load_vision_client_from_config(
        VisionConfig(enabled=True, provider_name="template", model_name="demo-model")
    )
    page = build_page("page-a")
    prompt = VisionJudgePrompt(system_prompt="system", user_prompt="user", image_paths=["page-a.png"])
    try:
        client.judge_page_equivalence(page, page, prompt)
    except NotImplementedError as exc:
        assert "Inject your real multimodal API call here" in str(exc)
    else:
        raise AssertionError("Expected template client to require manual API implementation")
