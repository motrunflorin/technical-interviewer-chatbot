"""Provider-neutral language model response models"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any


@dataclass
class Usage:
    input_tokens: int = 0
    cached_input_tokens: int = 0
    output_tokens: int = 0
    reasoning_tokens: int = 0
    input_price_per_million: float = 0.0
    cached_input_price_per_million: float = 0.0
    output_price_per_million: float = 0.0
    estimated_cost_usd: float = 0.0

    @property
    def total_tokens(self) -> int:
        return self.input_tokens + self.output_tokens

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["total_tokens"] = self.total_tokens
        return data


@dataclass
class ModelReply:
    answer: str
    rationale: str
    provider: str
    model: str
    usage: Usage
    fallback_used: bool = False
    fallback_reason: str | None = None
