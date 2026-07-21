"""In-memory catalog of registered Markdown documents"""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from app.core.config import KNOWLEDGE_DIR
from app.knowledge.loader import KnowledgeLoader
from app.knowledge.models import KnowledgeDocument


class KnowledgeCatalog:
    def __init__(self) -> None:
        self.loader = KnowledgeLoader(KNOWLEDGE_DIR)
        self.documents: list[KnowledgeDocument] = []
        self.reload()

    def reload(self) -> list[KnowledgeDocument]:
        self.documents = self.loader.load()
        
        return self.documents

    def base_prompt(self) -> str:
        sections = [
            (
                f"## {document.category}: "
                f"{document.document_id}\n\n"
                f"{document.content}"
            )
            for document in self.documents
            if document.always_load
        ]
        
        return "\n\n---\n\n".join(sections)

    def documents_by_ids(
        self,
        category: str,
        document_ids: list[str],
    ) -> list[KnowledgeDocument]:
        requested = set(document_ids)
        
        return [
            document
            for document in self.documents
            if document.category == category
            and document.document_id in requested
        ]

    def registry_view(
        self,
        *,
        indexed_chunks: int,
    ) -> dict[str, Any]:
        registries: dict[
            str,
            list[dict[str, Any]],
        ] = defaultdict(list)

        for document in self.documents:
            registries[document.category].append({
                "id": document.document_id,
                "always_load": document.always_load,
                "description": (
                    document.description
                    or _first_text_line(document.content)
                ),
                "tags": list(document.tags),
            })

        return {
            "stats": {
                "documents": len(self.documents),
                "always_loaded": sum(
                    document.always_load
                    for document in self.documents
                ),
                "retrievable_documents": sum(
                    not document.always_load
                    for document in self.documents
                ),
                "indexed_chunks": indexed_chunks,
            },
            "registries": dict(registries),
        }


def _first_text_line(content: str) -> str:
    for line in content.splitlines():
        clean = line.strip().lstrip("#").strip()
        if clean:
            return clean[:180]
        
    return ""
