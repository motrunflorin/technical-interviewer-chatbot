"""SQLite  for compact summaries shared across conversations"""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from app.core.config import RUNTIME_DB_PATH
from app.memory.models import MemoryEntry


class MemoryStore:
    def __init__(self, path: Path = RUNTIME_DB_PATH) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def get(self, session_id: str) -> MemoryEntry | None:
        with sqlite3.connect(self.path) as connection:
            row = connection.execute(
                "SELECT session_id, title, summary, updated_at FROM memories WHERE session_id = ?",
                (session_id,),
            ).fetchone()
            
        return MemoryEntry(*row) if row else None

    def upsert(self, session_id: str, title: str, summary: str) -> None:
        now = datetime.now(timezone.utc).isoformat()
        
        with sqlite3.connect(self.path) as connection:
            connection.execute(
                """
                INSERT INTO memories (session_id, title, summary, updated_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(session_id) DO UPDATE SET
                    title = excluded.title,
                    summary = excluded.summary,
                    updated_at = excluded.updated_at
                """,
                (session_id, title, summary, now),
            )
            
            connection.commit()

    def recent(self, limit: int, exclude_session: str = "") -> list[MemoryEntry]:
        query = (
            "SELECT session_id, title, summary, updated_at FROM memories "
            "WHERE session_id != ? ORDER BY updated_at DESC LIMIT ?"
        )
        
        with sqlite3.connect(self.path) as connection:
            rows = connection.execute(query, (exclude_session, limit)).fetchall()
            
        return [MemoryEntry(*row) for row in rows]

    def count(self) -> int:
        with sqlite3.connect(self.path) as connection:
            row = connection.execute("SELECT COUNT(*) FROM memories").fetchone()
            
        return int(row[0]) if row else 0

    def delete(self, session_id: str) -> None:
        with sqlite3.connect(self.path) as connection:
            connection.execute("DELETE FROM memories WHERE session_id = ?", (session_id,))
            connection.commit()

    def _initialize(self) -> None:
        with sqlite3.connect(self.path) as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS memories (
                    session_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            
            connection.commit()
