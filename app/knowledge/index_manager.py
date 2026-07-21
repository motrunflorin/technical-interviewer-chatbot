"""Incremental indexing and in-memory knowledge state"""

from __future__ import annotations

import hashlib
import logging
from pathlib import Path
from typing import Any

from app.core import config
from app.knowledge.catalog import KnowledgeCatalog
from app.knowledge.chunking import chunk_text
from app.knowledge.embeddings import EmbeddingClient
from app.knowledge.models import ChunkPlan, StoredChunk
from app.knowledge.store import KnowledgeStore


LOGGER = logging.getLogger(__name__)


def _config_path(*names: str) -> Path:
    for name in names:
        value = getattr(config, name, None)
        if value is not None:
            return Path(value)

    raise AttributeError(
        "Missing KNOWLEDGE_STORE_PATH, KNOWLEDGE_DB_PATH, "
        "or KNOWLEDGE_EMBEDDINGS_PATH in app.core.config"
    )


def _preferred_provider_model() -> tuple[str, str]:
    prefer_azure = bool(
        getattr(config, "PREFER_AZURE_EMBEDDINGS", True)
    )
    
    azure_ready = bool(
        getattr(config, "azure_is_configured")()
        if callable(
            getattr(config, "azure_is_configured", None)
        )
        else False
    )

    if prefer_azure and azure_ready:
        return (
            "azure",
            str(config.AZURE_EMBEDDING_MODEL),
        )

    return (
        "local",
        str(config.OLLAMA_EMBEDDING_MODEL),
    )


class KnowledgeIndexManager:
    def __init__(
        self,
        catalog: KnowledgeCatalog,
    ) -> None:
        self.catalog = catalog
        self.embeddings = EmbeddingClient()
        self.store = KnowledgeStore(
            _config_path(
                "KNOWLEDGE_STORE_PATH",
                "KNOWLEDGE_DB_PATH",
                "KNOWLEDGE_EMBEDDINGS_PATH",
            )
        )

        provider, model = _preferred_provider_model()
        self.active_provider = provider
        self.active_model = model
        self.chunks: list[StoredChunk] = []
        self.is_ready = False

    @property
    def chunk_count(self) -> int:
        return len(self.chunks)

    @property
    def retrieval_available(self) -> bool:
        return bool(self.chunks)

    async def initialize(self) -> dict[str, Any]:
        self.catalog.reload()

        chunks = self.store.load_chunks(
            self.active_provider,
            self.active_model,
        )

        if not chunks:
            latest = self.store.load_latest_chunks()
            if latest is not None:
                (
                    self.active_provider,
                    self.active_model,
                    chunks,
                ) = latest

        self.chunks = self._valid_chunks(chunks)
        self.is_ready = True
        return self.stats()

    async def reindex(self) -> dict[str, Any]:
        documents = self.catalog.reload()
        plans = self._plans([
            document
            for document in documents
            if not document.always_load
        ])
        
        active_ids = {plan.chunk_id for plan in plans}

        preferred_provider, preferred_model = (
            _preferred_provider_model()
        )
        
        existing_ids = self.store.existing_chunk_ids(
            preferred_provider,
            preferred_model,
        )
        
        missing = [
            plan
            for plan in plans
            if plan.chunk_id not in existing_ids
        ]

        generated_count = 0
        removed_count = 0
        fallback_used = False
        fallback_reason: str | None = None
        provider = preferred_provider
        model = preferred_model

        batch_size = int(
            getattr(config, "EMBEDDING_BATCH_SIZE", 16)
        )

        for start in range(0, len(missing), batch_size):
            batch = missing[start:start + batch_size]
            result = await self.embeddings.embed(
                [plan.text for plan in batch]
            )

            if (
                result.provider != provider
                or result.model != model
            ):
                provider = result.provider
                model = result.model

                actual_existing = self.store.existing_chunk_ids(
                    provider,
                    model,
                )
                batch = [
                    plan
                    for plan in batch
                    if plan.chunk_id not in actual_existing
                ]

                if not batch:
                    fallback_used = (
                        fallback_used
                        or result.fallback_used
                    )
                    
                    fallback_reason = (
                        result.fallback_reason
                        or fallback_reason
                    )
                    
                    continue

                result = await self.embeddings.embed(
                    [plan.text for plan in batch],
                    preferred=(
                        "local"
                        if provider == "local"
                        else "azure"
                    ),
                    allow_fallback=False,
                )

            chunks = [
                StoredChunk(
                    chunk_id=plan.chunk_id,
                    document_id=plan.document_id,
                    category=plan.category,
                    position=plan.position,
                    text=plan.text,
                    vector=vector,
                )
                
                for plan, vector in zip(
                    batch,
                    result.vectors,
                )
            ]
            
            self.store.upsert_chunks(
                result.provider,
                result.model,
                chunks,
            )
            
            generated_count += len(chunks)
            provider = result.provider
            model = result.model
            fallback_used = (
                fallback_used
                or result.fallback_used
            )
            
            fallback_reason = (
                result.fallback_reason
                or fallback_reason
            )

        removed_count = self.store.delete_stale(
            provider,
            model,
            active_ids,
        )

        self.active_provider = provider
        self.active_model = model
        self.chunks = self._valid_chunks(
            self.store.load_chunks(provider, model)
        )
        
        self.is_ready = True

        report = {
            "documents": len(documents),
            "planned_chunks": len(plans),
            "generated_chunks": generated_count,
            "reused_chunks": (
                len(plans) - generated_count
            ),
            "removed_chunks": removed_count,
            "provider": provider,
            "model": model,
            "fallback_used": fallback_used,
            "fallback_reason": fallback_reason,
        }

        LOGGER.info(
            "Knowledge reindex complete: provider=%s "
            "model=%s planned=%s generated=%s "
            "reused=%s removed=%s",
            provider,
            model,
            len(plans),
            generated_count,
            report["reused_chunks"],
            removed_count,
        )
        
        return report

    def stats(self) -> dict[str, Any]:
        return {
            "documents": len(self.catalog.documents),
            "indexed_chunks": len(self.chunks),
            "provider": self.active_provider,
            "model": self.active_model,
            "retrieval_available": bool(self.chunks),
            "is_ready": self.is_ready,
        }

    def _valid_chunks(
        self,
        chunks: list[StoredChunk],
    ) -> list[StoredChunk]:
        valid_documents = {
            (
                document.category,
                document.document_id,
            )
            
            for document in self.catalog.documents
            if not document.always_load
        }
        return [
            chunk
            for chunk in chunks
            if (
                chunk.category,
                chunk.document_id,
            ) in valid_documents
        ]

    @staticmethod
    def _plans(
        documents: list[Any],
    ) -> list[ChunkPlan]:
        chunk_size = int(
            getattr(
                config,
                "CHUNK_SIZE_WORDS",
                getattr(
                    config,
                    "KNOWLEDGE_CHUNK_SIZE",
                    220,
                ),
            )
        )
        
        overlap = int(
            getattr(
                config,
                "CHUNK_OVERLAP_WORDS",
                getattr(
                    config,
                    "KNOWLEDGE_CHUNK_OVERLAP",
                    40,
                ),
            )
        )

        plans: list[ChunkPlan] = []

        for document in documents:
            chunks = chunk_text(
                document.content,
                chunk_size=chunk_size,
                overlap=overlap,
            )

            for position, text in enumerate(chunks):
                plans.append(
                    ChunkPlan(
                        chunk_id=_chunk_id(
                            document.category,
                            document.document_id,
                            position,
                            text,
                        ),
                        document_id=document.document_id,
                        category=document.category,
                        position=position,
                        text=text,
                    )
                )

        return plans


def _chunk_id(
    category: str,
    document_id: str,
    position: int,
    text: str,
) -> str:
    payload = (
        f"{category}\0{document_id}\0"
        f"{position}\0{text}"
    ).encode("utf-8")
    
    return hashlib.sha256(payload).hexdigest()
