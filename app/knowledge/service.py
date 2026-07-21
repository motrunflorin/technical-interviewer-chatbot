from __future__ import annotations

from typing import Any

from app.knowledge.catalog import KnowledgeCatalog
from app.knowledge.index_manager import KnowledgeIndexManager
from app.knowledge.models import KnowledgeDocument, SearchHit
from app.knowledge.search_service import KnowledgeSearchService


class KnowledgeService:
    def __init__(self) -> None:
        self.catalog = KnowledgeCatalog()
        self.index = KnowledgeIndexManager(self.catalog)
        self.search_service = KnowledgeSearchService(
            self.index
        )

    @property
    def documents(self) -> list[KnowledgeDocument]:
        return self.catalog.documents

    @property
    def chunks(self):
        return self.index.chunks

    @property
    def active_provider(self) -> str:
        return self.index.active_provider

    @property
    def active_model(self) -> str:
        return self.index.active_model

    @property
    def is_ready(self) -> bool:
        return self.index.is_ready

    @property
    def retrieval_available(self) -> bool:
        return self.index.retrieval_available

    async def initialize(self) -> dict[str, Any]:
        return await self.index.initialize()

    async def reindex(self) -> dict[str, Any]:
        return await self.index.reindex()

    async def search(
        self,
        query: str,
    ) -> tuple[list[SearchHit], dict[str, Any]]:
        return await self.search_service.search(query)

    def base_prompt(self) -> str:
        return self.catalog.base_prompt()

    def get_always_loaded_text(self) -> str:
        return self.base_prompt()

    def documents_by_ids(
        self,
        category: str,
        document_ids: list[str],
    ) -> list[KnowledgeDocument]:
        return self.catalog.documents_by_ids(
            category,
            document_ids,
        )

    def stats(self) -> dict[str, Any]:
        return self.index.stats()

    def registry_view(self) -> dict[str, Any]:
        return self.catalog.registry_view(
            indexed_chunks=self.index.chunk_count,
        )
