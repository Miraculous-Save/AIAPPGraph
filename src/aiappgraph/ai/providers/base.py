from __future__ import annotations

from dataclasses import dataclass
from typing import Any, TYPE_CHECKING

if TYPE_CHECKING:
    from aiappgraph.ai.vision_judge import VisionJudgePrompt, VisionJudgeResult
    from aiappgraph.models.page_instance import PageInstance

from aiappgraph.config import VisionConfig


@dataclass(slots=True)
class ProviderRequestPayload:
    model_name: str
    system_prompt: str
    user_prompt: str
    image_paths: list[str]
    metadata: dict[str, Any]


@dataclass(slots=True)
class VisionProviderConfig:
    provider_name: str
    model_name: str
    timeout_seconds: int
    max_retries: int
    max_images_per_judge: int
    prefer_full_page_over_crop: bool
    strict_json_only: bool

    @classmethod
    def from_runtime_config(cls, config: VisionConfig) -> "VisionProviderConfig":
        return cls(
            provider_name=config.provider_name,
            model_name=config.model_name,
            timeout_seconds=config.timeout_seconds,
            max_retries=config.max_retries,
            max_images_per_judge=config.max_images_per_judge,
            prefer_full_page_over_crop=config.prefer_full_page_over_crop,
            strict_json_only=config.strict_json_only,
        )
