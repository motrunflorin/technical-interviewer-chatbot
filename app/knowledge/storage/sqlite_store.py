"""SQLite storage for indexed chunks and query embeddings"""

from __future__ import annotations

import hashlib
import json
import sqlite3
from pathlib import Path
from typing import Iterable

from app.knowledge.models import StoredChunk


class KnowledgeStore:
    def __init__(self, path: Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def load_chunks(
        self,
        provider: str,
        model: str,
    ) -> list[StoredChunk]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT
                    chunk_id,
                    document_id,
                    category,
                    position,
                    text,
                    vector_json
                FROM knowledge_chunks
                WHERE provider = ? AND model = ?
                ORDER BY category, document_id, position
                """,
                (provider, model),
            ).fetchall()

        return [
            StoredChunk(
                chunk_id=str(row[0]),
                document_id=str(row[1]),
                category=str(row[2]),
                position=int(row[3]),
                text=str(row[4]),
                vector=[
                    float(value)
                    for value in json.loads(row[5])
                ],
            )
            for row in rows
        ]

    def load_latest_chunks(
        self,
    ) -> tuple[str, str, list[StoredChunk]] | None:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT provider, model
                FROM knowledge_chunks
                GROUP BY provider, model
                ORDER BY MAX(updated_at) DESC
                LIMIT 1
                """
            ).fetchone()

        if row is None:
            return None

        provider, model = str(row[0]), str(row[1])
        
        return (
            provider,
            model,
            self.load_chunks(provider, model),
        )

    def existing_chunk_ids(
        self,
        provider: str,
        model: str,
    ) -> set[str]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT chunk_id
                FROM knowledge_chunks
                WHERE provider = ? AND model = ?
                """,
                (provider, model),
            ).fetchall()

        return {str(row[0]) for row in rows}

    def upsert_chunks(
        self,
        provider: str,
        model: str,
        chunks: Iterable[StoredChunk],
    ) -> None:
        values = [
            (
                provider,
                model,
                chunk.chunk_id,
                chunk.document_id,
                chunk.category,
                chunk.position,
                chunk.text,
                json.dumps(chunk.vector),
            )
            for chunk in chunks
        ]

        if not values:
            return

        with self._connect() as connection:
            connection.executemany(
                """
                INSERT INTO knowledge_chunks (
                    provider,
                    model,
                    chunk_id,
                    document_id,
                    category,
                    position,
                    text,
                    vector_json
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(provider, model, chunk_id)
                DO UPDATE SET
                    document_id = excluded.document_id,
                    category = excluded.category,
                    position = excluded.position,
                    text = excluded.text,
                    vector_json = excluded.vector_json,
                    updated_at = CURRENT_TIMESTAMP
                """,
                values,
            )
            
            connection.commit()

    def delete_stale(
        self,
        provider: str,
        model: str,
        active_ids: set[str],
    ) -> int:
        stale = (
            self.existing_chunk_ids(provider, model)
            - active_ids
        )

        if not stale:
            return 0

        with self._connect() as connection:
            connection.executemany(
                """
                DELETE FROM knowledge_chunks
                WHERE provider = ?
                  AND model = ?
                  AND chunk_id = ?
                """,
                [
                    (provider, model, chunk_id)
                    for chunk_id in stale
                ],
            )
            connection.commit()

        return len(stale)

    def query_embedding(
        self,
        provider: str,
        model: str,
        text: str,
    ) -> list[float] | None:
        key = self._query_key(provider, model, text)

        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT vector_json
                FROM query_embeddings
                WHERE cache_key = ?
                """,
                (key,),
            ).fetchone()

        if row is None:
            return None

        return [
            float(value)
            for value in json.loads(row[0])
        ]

    def put_query_embedding(
        self,
        provider: str,
        model: str,
        text: str,
        vector: list[float],
    ) -> None:
        key = self._query_key(provider, model, text)

        with self._connect() as connection:
            connection.execute(
                """
                INSERT OR REPLACE INTO query_embeddings (
                    cache_key,
                    provider,
                    model,
                    vector_json
                ) VALUES (?, ?, ?, ?)
                """,
                (
                    key,
                    provider,
                    model,
                    json.dumps(vector),
                ),
            )
            connection.commit()

    def count(
        self,
        provider: str,
        model: str,
    ) -> int:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT COUNT(*)
                FROM knowledge_chunks
                WHERE provider = ? AND model = ?
                """,
                (provider, model),
            ).fetchone()

        return int(row[0]) if row else 0

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.path)

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS knowledge_chunks (
                    provider TEXT NOT NULL,
                    model TEXT NOT NULL,
                    chunk_id TEXT NOT NULL,
                    document_id TEXT NOT NULL,
                    category TEXT NOT NULL,
                    position INTEGER NOT NULL,
                    text TEXT NOT NULL,
                    vector_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                        DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY(provider, model, chunk_id)
                );

                CREATE TABLE IF NOT EXISTS query_embeddings (
                    cache_key TEXT PRIMARY KEY,
                    provider TEXT NOT NULL,
                    model TEXT NOT NULL,
                    vector_json TEXT NOT NULL,
                    created_at TEXT NOT NULL
                        DEFAULT CURRENT_TIMESTAMP
                );
                """
            )
            connection.commit()

    @staticmethod
    def _query_key(
        provider: str,
        model: str,
        text: str,
    ) -> str:
        payload = (
            f"{provider}\0{model}\0{text}"
        ).encode("utf-8")
        
        return hashlib.sha256(payload).hexdigest()
