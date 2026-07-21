"""Cosine-similarity ranking for semantic retrieval"""

from __future__ import annotations

import math

from app.knowledge.models import SearchHit, StoredChunk


def cosine_similarity(
    first: list[float],
    second: list[float],
) -> float:
    if not first or not second or len(first) != len(second):
        return 0.0

    dot = sum(a * b for a, b in zip(first, second))
    first_norm = math.sqrt(
        sum(value * value for value in first)
    )
    
    second_norm = math.sqrt(
        sum(value * value for value in second)
    )

    if first_norm == 0.0 or second_norm == 0.0:
        return 0.0

    return dot / (first_norm * second_norm)


def rank_chunks(
    query_vector: list[float],
    chunks: list[StoredChunk],
    top_k: int,
    min_score: float,
) -> list[SearchHit]:
    results: list[SearchHit] = []

    for chunk in chunks:
        score = cosine_similarity(
            query_vector,
            chunk.vector,
        )

        if score >= min_score:
            results.append(
                SearchHit(
                    category=chunk.category,
                    document_id=chunk.document_id,
                    text=chunk.text,
                    score=score,
                )
            )

    results.sort(
        key=lambda item: item.score,
        reverse=True,
    )
    
    return results[:top_k]
