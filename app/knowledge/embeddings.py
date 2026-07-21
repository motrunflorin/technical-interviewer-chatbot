"""Azure embeddings with Ollama fallback"""

from __future__ import annotations

import logging
from typing import Literal

import httpx
from openai import AsyncOpenAI

from app.core.config import (
    AZURE_API_KEY,
    AZURE_BASE_URL,
    AZURE_EMBEDDING_MODEL,
    AZURE_TIMEOUT_SECONDS,
    EMBEDDING_TIMEOUT_SECONDS,
    ENABLE_LOCAL_EMBEDDING_FALLBACK,
    OLLAMA_EMBEDDING_ENDPOINT,
    OLLAMA_EMBEDDING_MODEL,
    PREFER_AZURE_EMBEDDINGS,
    azure_is_configured,
)

from app.knowledge.models import EmbeddingResult


LOGGER = logging.getLogger(__name__)
Provider = Literal["azure", "local"]


class EmbeddingClient:
    async def embed(
        self,
        texts: list[str],
        preferred: Provider | None = None,
        allow_fallback: bool = True,
    ) -> EmbeddingResult:
        clean = [text.strip() for text in texts]
        
        if not clean or any(not text for text in clean):
            raise ValueError("Embedding input cannot be empty")

        use_azure = preferred == "azure" or (
            preferred is None and PREFER_AZURE_EMBEDDINGS
        )
        
        azure_error: Exception | None = None

        if use_azure and azure_is_configured():
            try:
                vectors = await self._azure(clean)
                return EmbeddingResult(
                    vectors=vectors,
                    provider="azure",
                    model=AZURE_EMBEDDING_MODEL,
                )
                
            except Exception as error:
                azure_error = error
                
                LOGGER.warning("Azure embeddings failed: %s", error)
                
                if not allow_fallback:
                    raise
        elif use_azure:
            azure_error = RuntimeError(
                "Azure embeddings are not configured"
            )
            
            if not allow_fallback:
                raise azure_error

        if preferred == "azure" and not allow_fallback:
            raise azure_error or RuntimeError(
                "Azure embeddings unavailable"
            )

        if (
            preferred == "local"
            or ENABLE_LOCAL_EMBEDDING_FALLBACK
            or not use_azure
        ):
            vectors = await self._local(clean)
            
            return EmbeddingResult(
                vectors=vectors,
                provider="local",
                model=OLLAMA_EMBEDDING_MODEL,
                fallback_used=azure_error is not None,
                fallback_reason=(
                    str(azure_error)
                    if azure_error
                    else None
                ),
            )

        raise azure_error or RuntimeError(
            "No embedding provider is available"
        )

    async def _azure(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        client = AsyncOpenAI(
            base_url=AZURE_BASE_URL,
            api_key=AZURE_API_KEY,
            timeout=AZURE_TIMEOUT_SECONDS,
        )
        
        response = await client.embeddings.create(
            model=AZURE_EMBEDDING_MODEL,
            input=texts,
        )
        
        return [
            [float(value) for value in item.embedding]
            for item in response.data
        ]

    async def _local(
        self,
        texts: list[str],
    ) -> list[list[float]]:
        timeout = httpx.Timeout(EMBEDDING_TIMEOUT_SECONDS)

        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(
                OLLAMA_EMBEDDING_ENDPOINT,
                json={
                    "model": OLLAMA_EMBEDDING_MODEL,
                    "input": (
                        texts
                        if len(texts) > 1
                        else texts[0]
                    ),
                },
            )
            
            response.raise_for_status()

        vectors = response.json().get("embeddings")
        if (
            not isinstance(vectors, list)
            or len(vectors) != len(texts)
        ):
            raise ValueError(
                "Ollama returned an invalid embedding response"
            )

        return [
            [float(value) for value in vector]
            for vector in vectors
        ]
