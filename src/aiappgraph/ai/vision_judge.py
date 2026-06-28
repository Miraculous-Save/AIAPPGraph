from __future__ import annotations

from typing import Protocol

from aiappgraph.ai.providers.base import VisionProviderConfig
from aiappgraph.ai.providers.template_multimodal import TemplateMultimodalClient
from aiappgraph.ai.types import VisionJudgePrompt, VisionJudgeResult
from aiappgraph.config import VisionConfig
from aiappgraph.models.page_instance import PageInstance


class VisionJudgeClient(Protocol):
    def judge_page_equivalence(
        self,
        page_a: PageInstance,
        page_b: PageInstance,
        prompt: VisionJudgePrompt,
    ) -> VisionJudgeResult:
        ...


class StubVisionJudgeClient:
    def judge_page_equivalence(
        self,
        page_a: PageInstance,
        page_b: PageInstance,
        prompt: VisionJudgePrompt,
    ) -> VisionJudgeResult:
        return VisionJudgeResult(
            same_function=None,
            confidence=0.0,
            summary="AI vision judge is not configured.",
            risk_flags=["not_available"],
            recommended_action="needs_review",
        )


class TemplateVisionJudgeClient(TemplateMultimodalClient):
    pass


def load_vision_client_from_config(config: VisionConfig) -> VisionJudgeClient:
    if not config.enabled or config.provider_name == "stub":
        return StubVisionJudgeClient()
    if config.provider_name == "template":
        provider_config = VisionProviderConfig.from_runtime_config(config)
        return TemplateVisionJudgeClient(provider_config)
    raise ValueError(f"Unsupported vision provider: {config.provider_name}")
