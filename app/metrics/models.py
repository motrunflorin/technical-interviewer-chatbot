"""Turn and tool metric models"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Any


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass
class ToolMetric:
    name: str
    success: bool
    duration_ms: float
    selection_reason: str
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class TurnMetric:
    turn_id: str
    session_id: str
    question: str
    answer: str
    provider: str
    model: str
    usage: dict[str, Any]
    latency_ms: float
    model_rationale: str
    trace: list[dict[str, Any]] = field(default_factory=list)
    tools: list[dict[str, Any]] = field(default_factory=list)
    retrieval: list[dict[str, Any]] = field(default_factory=list)
    files: list[dict[str, Any]] = field(default_factory=list)
    embedding: dict[str, Any] = field(default_factory=dict)
    memory_count: int = 0
    fallback_used: bool = False
    fallback_reason: str | None = None
    success: bool = True
    error: str | None = None
    created_at: str = field(default_factory=utc_now)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
