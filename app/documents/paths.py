"""Generated-document paths and response metadata"""

from __future__ import annotations

import mimetypes
import re
from pathlib import Path
from typing import Any
from uuid import uuid4

from app.core.config import GENERATED_DIR


class DocumentPaths:
    def __init__(self, root: Path = GENERATED_DIR) -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    def destination(
        self,
        session_id: str,
        title: str,
        extension: str,
    ) -> Path:
        directory = self.root / self.safe_name(session_id)
        directory.mkdir(parents=True, exist_ok=True)
        name = (
            f"{self.safe_name(title) or 'document'}_"
            f"{uuid4().hex[:8]}.{extension}"
        )
        
        return directory / name

    def result(
        self,
        session_id: str,
        destination: Path,
        document_type: str,
    ) -> dict[str, Any]:
        content_type = mimetypes.guess_type(destination.name)[0]
        
        return {
            "file_name": destination.name,
            "stored_name": destination.name,
            "relative_path": str(
                destination.relative_to(self.root.parent)
            ),
            "document_type": document_type,
            "content_type": (
                content_type or "application/octet-stream"
            ),
            "size_bytes": destination.stat().st_size,
            "download_url": (
                f"/api/documents/download/"
                f"{self.safe_name(session_id)}/{destination.name}"
            ),
            "absolute_path": str(destination.resolve()),
        }

    @staticmethod
    def safe_name(value: str) -> str:
        cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", value)
        
        return cleaned.strip("_")[:80]