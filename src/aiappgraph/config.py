from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(slots=True)
class SimilarityWeights:
    structure: float = 0.35
    clickable_controls: float = 0.2
    action_inventory: float = 0.15
    text: float = 0.15
    visual_hash: float = 0.15
    ai_vision: float = 0.25


@dataclass(slots=True)
class VisionConfig:
    enabled: bool = False
    provider_name: str = "stub"
    model_name: str = ""
    timeout_seconds: int = 60
    max_retries: int = 2
    max_images_per_judge: int = 2
    prefer_full_page_over_crop: bool = True
    strict_json_only: bool = True


@dataclass(slots=True)
class PipelineConfig:
    dataset_dir: Path
    output_dir: Path
    review_lower_bound: float = 0.6
    auto_merge_threshold: float = 0.82
    hard_structure_threshold: float = 0.55
    ambiguous_lower_bound: float = 0.68
    use_ai_vision: bool = False
    weights: SimilarityWeights = field(default_factory=SimilarityWeights)
    vision: VisionConfig = field(default_factory=VisionConfig)

    def ensure_output_dir(self) -> None:
        self.output_dir.mkdir(parents=True, exist_ok=True)
