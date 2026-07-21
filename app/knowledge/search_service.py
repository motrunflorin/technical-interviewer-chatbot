"""Semantic retrieval over the active knowledge chunks"""

from __future__ import annotations

from typing import Any

from app.core import config
from app.knowledge.models import SearchHit
from app.knowledge.retrieval import rank_chunks


class KnowledgeSearchService:
    def __init__(self, index: Any) -> None:
        self.index = index

    async def search(
        self,
        query: str,
    ) -> tuple[list[SearchHit], dict[str, Any]]:
        clean = query.strip()

        if not clean or not self.index.chunks:
            return [], {
                "provider": self.index.active_provider,
                "model": self.index.active_model,
                "query_cache_hit": False,
                "fallback_used": False,
                "fallback_reason": None,
            }

        cached = self.index.store.query_embedding(
            self.index.active_provider,
            self.index.active_model,
            clean,
        )
        
        cache_hit = cached is not None

        if cached is None:
            result = await self.index.embeddings.embed(
                [clean],
                preferred=(
                    "local"
                    if self.index.active_provider == "local"
                    else "azure"
                ),
                allow_fallback=True,
            )
            
            vector = result.vectors[0]

            if (
                result.provider != self.index.active_provider
                or result.model != self.index.active_model
            ):
                self.index.active_provider = result.provider
                self.index.active_model = result.model
                self.index.chunks = (
                    self.index.store.load_chunks(
                        result.provider,
                        result.model,
                    )
                )

            self.index.store.put_query_embedding(
                result.provider,
                result.model,
                clean,
                vector,
            )
            
            info = {
                "provider": result.provider,
                "model": result.model,
                "fallback_used": result.fallback_used,
                "fallback_reason": result.fallback_reason,
            }
        else:
            vector = cached
            
            info = {
                "provider": self.index.active_provider,
                "model": self.index.active_model,
                "fallback_used": False,
                "fallback_reason": None,
            }

        top_k = int(
            getattr(config, "RETRIEVAL_TOP_K", 5)
        )
        
        min_score = float(
            getattr(config, "RETRIEVAL_MIN_SCORE", 0.30)
        )

        hits = rank_chunks(
            query_vector=vector,
            chunks=self.index.chunks,
            top_k=top_k,
            min_score=min_score,
        )

        return hits, {
            **info,
            "query_cache_hit": cache_hit,
        }
