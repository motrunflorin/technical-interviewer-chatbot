"""Data models for the registry-based knowledge system"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class KnowledgeDocument:
    category: str
    document_id: str
    path: Path
    content: str
    always_load: bool
    description: str = ""
    tags: tuple[str, ...] = ()


@dataclass(frozen=True)
class ChunkPlan:
    chunk_id: str
    category: str
    document_id: str
    position: int
    text: str


@dataclass(frozen=True)
class StoredChunk:
    chunk_id: str
    category: str
    document_id: str
    position: int
    text: str
    vector: list[float]


@dataclass(frozen=True)
class SearchHit:
    category: str
    document_id: str
    text: str
    score: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "category": self.category,
            "document_id": self.document_id,
            "text": self.text,
            "score": round(self.score, 4),
        }


@dataclass(frozen=True)
class EmbeddingResult:
    vectors: list[list[float]]
    provider: str
    model: str
    fallback_used: bool = False
    fallback_reason: str | None = None

    @property
    def model_key(self) -> str:
        return f"{self.provider}:{self.model}"
