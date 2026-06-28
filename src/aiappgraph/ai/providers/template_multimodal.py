from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from aiappgraph.ai.providers.base import ProviderRequestPayload, VisionProviderConfig
from aiappgraph.ai.providers.parsers import parse_equivalence_response
from aiappgraph.ai.types import VisionJudgeResult

if TYPE_CHECKING:
    from aiappgraph.ai.types import VisionJudgePrompt
    from aiappgraph.models.page_instance import PageInstance


@dataclass(slots=True)
class TemplateMultimodalClient:
    config: VisionProviderConfig

    def build_payload(
        self,
        page_a: PageInstance,
        page_b: PageInstance,
        prompt: VisionJudgePrompt,
    ) -> ProviderRequestPayload:
        return ProviderRequestPayload(
            model_name=self.config.model_name,
            system_prompt=prompt.system_prompt,
            user_prompt=prompt.user_prompt,
            image_paths=prompt.image_paths[: self.config.max_images_per_judge],
            metadata={
                "page_a": page_a.page_instance_id,
                "page_b": page_b.page_instance_id,
                "provider_name": self.config.provider_name,
                "prefer_full_page_over_crop": self.config.prefer_full_page_over_crop,
                "strict_json_only": self.config.strict_json_only,
            },
        )

    def send_request(self, payload: ProviderRequestPayload) -> dict:
        raise NotImplementedError(
            "TemplateMultimodalClient.send_request is intentionally left blank. "
            "Inject your real multimodal API call here and return a parsed JSON-like dict."
        )

    def judge_page_equivalence(
        self,
        page_a: PageInstance,
        page_b: PageInstance,
        prompt: VisionJudgePrompt,
    ) -> VisionJudgeResult:
        payload = self.build_payload(page_a, page_b, prompt)
        raw_response = self.send_request(payload)
        return parse_equivalence_response(raw_response)
