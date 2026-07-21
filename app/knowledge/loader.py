"""Load prompts, facts and procedures declared in registries"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from app.core.config import KNOWLEDGE_DIR
from app.knowledge.models import KnowledgeDocument


LOGGER = logging.getLogger(__name__)


class KnowledgeLoader:
    CATEGORIES = ("prompts", "facts", "procedures")

    def __init__(self, root: Path = KNOWLEDGE_DIR) -> None:
        self.root = Path(root)

    def load(self) -> list[KnowledgeDocument]:
        documents: list[KnowledgeDocument] = []

        for category in self.CATEGORIES:
            for entry in self._registry(category):
                document = self._document(category, entry)
                if document:
                    documents.append(document)

        LOGGER.info(
            "Loaded %s registered knowledge documents",
            len(documents),
        )
        
        return documents

    def load_documents(self) -> list[KnowledgeDocument]:
        return self.load()

    def registry_view(self) -> dict[str, list[dict[str, Any]]]:
        return {
            category: self._registry(category)
            for category in self.CATEGORIES
        }

    def _registry(self, category: str) -> list[dict[str, Any]]:
        path = self.root / category / "registry.json"

        if not path.exists():
            LOGGER.warning("Missing knowledge registry: %s", path)
            return []

        data = json.loads(path.read_text(encoding="utf-8"))

        if isinstance(data, dict):
            data = data.get("documents", [])

        if not isinstance(data, list):
            raise ValueError(f"Registry must contain a list: {path}")

        return [item for item in data if isinstance(item, dict)]

    def _document(
        self,
        category: str,
        entry: dict[str, Any],
    ) -> KnowledgeDocument | None:
        document_id = str(entry.get("id") or "").strip()
        if not document_id:
            return None

        file_name = (
            document_id
            if document_id.endswith(".md")
            else f"{document_id}.md"
        )
        
        path = self.root / category / file_name

        if not path.exists():
            LOGGER.warning("Missing knowledge file: %s", path)
            return None

        content = path.read_text(encoding="utf-8").strip()
        
        if not content:
            return None

        return KnowledgeDocument(
            category=category,
            document_id=Path(file_name).stem,
            path=path,
            content=content,
            always_load=bool(entry.get("always_load", False)),
            description=str(entry.get("description") or ""),
            tags=tuple(
                str(tag)
                for tag in entry.get("tags", [])
                if tag
            ),
        )
