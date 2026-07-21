"""Models for uploaded-file"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class StoredFile:
    original_name: str
    path: Path
    extension: str
    content_type: str
    size_bytes: int

    @property
    def is_image(self) -> bool:
        return self.extension in {".png", ".jpg", ".jpeg", ".webp"}


@dataclass
class ProcessedFile:
    stored: StoredFile
    content: str = ""
    truncated: bool = False
    metadata: dict[str, Any] | None = None

    def to_public_dict(self) -> dict[str, Any]:
        return {
            "file_name": self.stored.original_name,
            "file_path": str(self.stored.path),
            "file_type": self.stored.extension,
            "content_type": self.stored.content_type,
            "size_bytes": self.stored.size_bytes,
            "characters": len(self.content),
            "is_image": self.stored.is_image,
            "truncated": self.truncated,
            "metadata": self.metadata or {},
        }
