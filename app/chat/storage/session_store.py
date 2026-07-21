"""Storage for sessions, messages and message attachments"""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from uuid import uuid4

from app.chat.storage.database import SessionDatabase
from app.chat.storage.serializers import attachment_dict, preview

from app.core.config import (
    MAX_HISTORY_MESSAGES,
    MAX_SESSION_SUMMARY_CHARS,
    MEMORY_TURN_LIMIT_PER_SESSION,
    RUNTIME_DB_PATH,
)


class SessionStore:
    """Store conversations and attachment metadata"""

    def __init__(self, path: Path = RUNTIME_DB_PATH) -> None:
        self.path = Path(path)
        self.database = SessionDatabase(self.path)

    def create(self, title: str = "New session") -> str:
        session_id = uuid4().hex
        now = self._now()

        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO sessions (
                    session_id, title, summary, created_at, updated_at
                ) VALUES (?, ?, '', ?, ?)
                """,
                (session_id, title, now, now),
            )
            connection.commit()

        return session_id

    def ensure(self, session_id: str | None) -> str:
        if session_id and self.exists(session_id):
            return session_id
        
        return self.create()

    def exists(self, session_id: str) -> bool:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT 1 FROM sessions WHERE session_id = ?",
                (session_id,),
            ).fetchone()
            
        return row is not None

    def add_message(
        self,
        session_id: str,
        role: str,
        content: str,
        attachments: list[dict[str, Any]] | None = None,
    ) -> int | None:
        """Insert a message and optional attachment metadata
        Returns the new message id
        Empty messages allowed
        only when attachments contained
        """

        if not self.exists(session_id):
            raise ValueError("Session not found.")

        clean_content = content.strip()
        attachment_items = attachments or []

        if not clean_content and not attachment_items:
            return None

        now = self._now()

        with self._connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO messages (
                    session_id, role, content, created_at
                ) VALUES (?, ?, ?, ?)
                """,
                (session_id, role, clean_content, now),
            )
            message_id = int(cursor.lastrowid)

            for attachment in attachment_items:
                connection.execute(
                    """
                    INSERT INTO message_attachments (
                        message_id,
                        session_id,
                        kind,
                        original_name,
                        stored_name,
                        relative_path,
                        content_type,
                        size_bytes,
                        extracted_text,
                        metadata_json,
                        created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        message_id,
                        session_id,
                        str(attachment.get("kind") or "upload"),
                        str(attachment.get("original_name") or "file"),
                        str(attachment.get("stored_name") or ""),
                        str(attachment.get("relative_path") or ""),
                        str(
                            attachment.get("content_type")
                            or "application/octet-stream"
                        ),
                        int(attachment.get("size_bytes") or 0),
                        str(attachment.get("extracted_text") or ""),
                        json.dumps(
                            attachment.get("metadata") or {},
                            ensure_ascii=False,
                        ),
                        now,
                    ),
                )

            connection.execute(
                """
                UPDATE sessions
                SET updated_at = ?
                WHERE session_id = ?
                """,
                (now, session_id),
            )
            connection.commit()

        return message_id

    def add_generated_attachment(
        self,
        session_id: str,
        message_id: int,
        attachment: dict[str, Any],
    ) -> int:
        """Attach a generated downloadable document to a message"""

        if not self._message_belongs_to_session(message_id, session_id):
            raise ValueError("Message not found in the selected session.")

        now = self._now()

        with self._connect() as connection:
            cursor = connection.execute(
                """
                INSERT INTO message_attachments (
                    message_id,
                    session_id,
                    kind,
                    original_name,
                    stored_name,
                    relative_path,
                    content_type,
                    size_bytes,
                    extracted_text,
                    metadata_json,
                    created_at
                ) VALUES (?, ?, 'generated', ?, ?, ?, ?, ?, '', ?, ?)
                """,
                (
                    message_id,
                    session_id,
                    str(attachment.get("original_name") or "document"),
                    str(attachment.get("stored_name") or ""),
                    str(attachment.get("relative_path") or ""),
                    str(
                        attachment.get("content_type")
                        or "application/octet-stream"
                    ),
                    int(attachment.get("size_bytes") or 0),
                    json.dumps(
                        attachment.get("metadata") or {},
                        ensure_ascii=False,
                    ),
                    now,
                ),
            )
            connection.execute(
                "UPDATE sessions SET updated_at = ? WHERE session_id = ?",
                (now, session_id),
            )
            connection.commit()
            
            return int(cursor.lastrowid)

    def context(self, session_id: str) -> tuple[str, list[dict[str, str]]]:
        """Return compressed old context and recent messages"""

        with self._connect() as connection:
            session = connection.execute(
                "SELECT summary FROM sessions WHERE session_id = ?",
                (session_id,),
            ).fetchone()
            
            rows = connection.execute(
                """
                SELECT role, content
                FROM messages
                WHERE session_id = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (session_id, MAX_HISTORY_MESSAGES),
            ).fetchall()

        history = [
            {"role": str(row[0]), "content": str(row[1])}
            for row in reversed(rows)
        ]
        
        return (str(session[0]) if session else "", history)

    def compact(self, session_id: str) -> None:
        """Compress old model context without deleting visible history."""

        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT role, content
                FROM messages
                WHERE session_id = ?
                ORDER BY id
                """,
                (session_id,),
            ).fetchall()

            old_rows = rows[:-MAX_HISTORY_MESSAGES]

            if not old_rows:
                summary = ""
            else:
                summary = "\n".join(
                    f"{str(role).upper()}: {preview(str(content), 350)}"
                    for role, content in old_rows
                )[-MAX_SESSION_SUMMARY_CHARS:]

            connection.execute(
                "UPDATE sessions SET summary = ? WHERE session_id = ?",
                (summary, session_id),
            )
            connection.commit()

    def set_title_from_message(self, session_id: str, message: str) -> str:
        clean = " ".join(message.split()) or "File analysis"
        title = clean[:55] + ("..." if len(clean) > 55 else "")

        with self._connect() as connection:
            connection.execute(
                """
                UPDATE sessions
                SET title = ?, updated_at = ?
                WHERE session_id = ?
                  AND title IN ('New interview', 'New session')
                """,
                (title, self._now(), session_id),
            )
            connection.commit()

        return self.title(session_id)

    def title(self, session_id: str) -> str:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT title FROM sessions WHERE session_id = ?",
                (session_id,),
            ).fetchone()
            
        return str(row[0]) if row else "Session"

    def get(self, session_id: str) -> dict[str, Any] | None:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT
                    s.session_id,
                    s.title,
                    s.created_at,
                    s.updated_at,
                    COUNT(DISTINCT m.id) AS message_count
                FROM sessions AS s
                LEFT JOIN messages AS m
                    ON m.session_id = s.session_id
                WHERE s.session_id = ?
                GROUP BY
                    s.session_id, s.title, s.created_at, s.updated_at
                """,
                (session_id,),
            ).fetchone()

        if row is None:
            return None

        return {
            "session_id": str(row[0]),
            "title": str(row[1]),
            "created_at": str(row[2]),
            "updated_at": str(row[3]),
            "message_count": int(row[4]),
        }

    def list_sessions(self, limit: int = 50) -> list[dict[str, Any]]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT
                    s.session_id,
                    s.title,
                    s.created_at,
                    s.updated_at,
                    COUNT(DISTINCT m.id) AS message_count,
                    COALESCE(
                        (
                            SELECT content
                            FROM messages AS last_message
                            WHERE last_message.session_id = s.session_id
                            ORDER BY last_message.id DESC
                            LIMIT 1
                        ),
                        ''
                    ) AS last_message
                FROM sessions AS s
                LEFT JOIN messages AS m
                    ON m.session_id = s.session_id
                GROUP BY
                    s.session_id, s.title, s.created_at, s.updated_at
                ORDER BY s.updated_at DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()

        return [
            {
                "session_id": str(row[0]),
                "title": str(row[1]),
                "created_at": str(row[2]),
                "updated_at": str(row[3]),
                "message_count": int(row[4]),
                "last_message_preview": preview(str(row[5]), 90),
            }
            for row in rows
        ]

    def messages(self, session_id: str) -> list[dict[str, Any]]:
        """Return visible messages with persistent downloadable attachments."""

        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT id, role, content, created_at
                FROM messages
                WHERE session_id = ?
                ORDER BY id
                """,
                (session_id,),
            ).fetchall()

            result: list[dict[str, Any]] = []

            for row in rows:
                message_id = int(row[0])
                attachment_rows = connection.execute(
                    """
                    SELECT
                        id,
                        kind,
                        original_name,
                        stored_name,
                        relative_path,
                        content_type,
                        size_bytes,
                        extracted_text,
                        metadata_json,
                        created_at
                    FROM message_attachments
                    WHERE message_id = ?
                    ORDER BY id
                    """,
                    (message_id,),
                ).fetchall()

                attachments = [
                    attachment_dict(session_id, item)
                    for item in attachment_rows
                ]

                result.append(
                    {
                        "message_id": message_id,
                        "role": str(row[1]),
                        "content": str(row[2]),
                        "created_at": str(row[3]),
                        "attachments": attachments,
                    }
                )

        return result

    def message(self, session_id: str, message_id: int) -> dict[str, Any] | None:
        for message in self.messages(session_id):
            if int(message["message_id"]) == int(message_id):
                return message
            
        return None

    def attachment(
        self,
        session_id: str,
        attachment_id: int,
    ) -> dict[str, Any] | None:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT
                    id,
                    kind,
                    original_name,
                    stored_name,
                    relative_path,
                    content_type,
                    size_bytes,
                    extracted_text,
                    metadata_json,
                    created_at
                FROM message_attachments
                WHERE id = ? AND session_id = ?
                """,
                (attachment_id, session_id),
            ).fetchone()

        return attachment_dict(session_id, row) if row else None

    def memory_candidates(
        self,
        exclude_session: str,
        limit: int,
    ) -> list[dict[str, str]]:
        with self._connect() as connection:
            session_rows = connection.execute(
                """
                SELECT session_id, title, summary, updated_at
                FROM sessions
                WHERE session_id != ?
                ORDER BY updated_at DESC
                LIMIT ?
                """,
                (exclude_session, limit),
            ).fetchall()

            candidates: list[dict[str, str]] = []

            for session_id, title, summary, updated_at in session_rows:
                memory_text = str(summary or "").strip()

                if not memory_text:
                    message_rows = connection.execute(
                        """
                        SELECT role, content
                        FROM messages
                        WHERE session_id = ?
                        ORDER BY id DESC
                        LIMIT ?
                        """,
                        (
                            session_id,
                            MEMORY_TURN_LIMIT_PER_SESSION * 2,
                        ),
                    ).fetchall()
                    
                    memory_text = "\n".join(
                        f"- {str(role).title()}: "
                        f"{preview(str(content), 320)}"
                        for role, content in reversed(message_rows)
                    )

                if memory_text:
                    candidates.append(
                        {
                            "session_id": str(session_id),
                            "title": str(title),
                            "summary": memory_text,
                            "updated_at": str(updated_at),
                        }
                    )

        return candidates

    def count(self) -> int:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT COUNT(*) FROM sessions"
            ).fetchone()
            
        return int(row[0]) if row else 0

    def clear(self, session_id: str) -> None:
        with self._connect() as connection:
            connection.execute(
                "DELETE FROM message_attachments WHERE session_id = ?",
                (session_id,),
            )
            
            connection.execute(
                "DELETE FROM messages WHERE session_id = ?",
                (session_id,),
            )
            
            connection.execute(
                "DELETE FROM sessions WHERE session_id = ?",
                (session_id,),
            )
            
            connection.commit()

    def export(self, session_id: str) -> dict[str, object]:
        if not self.exists(session_id):
            raise ValueError("Session not found.")

        return {
            "session_id": session_id,
            "title": self.title(session_id),
            "messages": self.messages(session_id),
        }

    def import_data(self, payload: dict[str, object]) -> str:
        title = str(payload.get("title") or "Imported session")
        session_id = self.create(title)

        for message in payload.get("messages", []):
            if not isinstance(message, dict):
                continue

            role = str(message.get("role") or "user")
            content = str(message.get("content") or "")

            # imported metadata is preserved
            # files are recreated only if their 
            # relative paths exist locally
            attachments = (
                message.get("attachments")
                if isinstance(message.get("attachments"), list)
                else []
            )

            self.add_message(
                session_id,
                role,
                content,
                attachments=attachments,
            )

        self.compact(session_id)
        
        return session_id

    def _attachment_dict(
        self,
        session_id: str,
        row: sqlite3.Row | tuple[Any, ...],
    ) -> dict[str, Any]:
        metadata: dict[str, Any]

        try:
            metadata = json.loads(str(row[8] or "{}"))
        except json.JSONDecodeError:
            metadata = {}

        attachment_id = int(row[0])
        content_type = str(row[5])
        original_name = str(row[2])
        
        is_image = content_type.startswith("image/") or Path(
            original_name
        ).suffix.casefold() in {".png", ".jpg", ".jpeg", ".webp"}

        return {
            "attachment_id": attachment_id,
            "kind": str(row[1]),
            "original_name": original_name,
            "stored_name": str(row[3]),
            "relative_path": str(row[4]),
            "content_type": content_type,
            "size_bytes": int(row[6]),
            "extracted_text": str(row[7]),
            "metadata": metadata,
            "created_at": str(row[9]),
            "is_image": is_image,
            "download_url": (
                f"/api/sessions/{session_id}/attachments/{attachment_id}"
            ),
            "view_url": (
                f"/api/sessions/{session_id}/attachments/{attachment_id}"
            ),
        }

    def _message_belongs_to_session(
        self,
        message_id: int,
        session_id: str,
    ) -> bool:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT 1 FROM messages
                WHERE id = ? AND session_id = ?
                """,
                (message_id, session_id),
            ).fetchone()
            
        return row is not None

    def _connect(self) -> sqlite3.Connection:
        return self.database.connect()

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(session_id)
                        REFERENCES sessions(session_id)
                        ON DELETE CASCADE
                )
                """
            )
            
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS message_attachments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    message_id INTEGER NOT NULL,
                    session_id TEXT NOT NULL,
                    kind TEXT NOT NULL,
                    original_name TEXT NOT NULL,
                    stored_name TEXT NOT NULL,
                    relative_path TEXT NOT NULL,
                    content_type TEXT NOT NULL,
                    size_bytes INTEGER NOT NULL DEFAULT 0,
                    extracted_text TEXT NOT NULL DEFAULT '',
                    metadata_json TEXT NOT NULL DEFAULT '{}',
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(message_id)
                        REFERENCES messages(id)
                        ON DELETE CASCADE,
                    FOREIGN KEY(session_id)
                        REFERENCES sessions(session_id)
                        ON DELETE CASCADE
                )
                """
            )
            
            connection.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_messages_session
                ON messages (session_id, id)
                """
            )
            
            connection.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_attachments_message
                ON message_attachments (message_id, id)
                """
            )
            
            connection.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_sessions_updated
                ON sessions (updated_at DESC)
                """
            )
            
            connection.commit()

    @staticmethod
    def _now() -> str:
        return datetime.now(timezone.utc).isoformat()

    @staticmethod
    def _preview(value: str, limit: int) -> str:
        clean = " ".join(value.split())
        
        return clean if len(clean) <= limit else clean[: limit - 3] + "..."