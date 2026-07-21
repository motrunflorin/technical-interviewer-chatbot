"""Compact long-term memory shared between interview sessions"""

from __future__ import annotations

from typing import TYPE_CHECKING

from app.memory.models import MemoryEntry
from app.memory.store import MemoryStore

from app.core.config import (
    MAX_MEMORY_CONTEXT_CHARS,
    MEMORY_SESSION_LIMIT,
    MEMORY_TURN_LIMIT_PER_SESSION,
)

if TYPE_CHECKING:
    from app.chat.session_store import SessionStore


class MemoryService:
    """Save compact summaries and load relevant context from other sessions"""

    def __init__(self, sessions: SessionStore | None = None) -> None:
        self.store = MemoryStore()
        self.sessions = sessions

    def update(
        self,
        session_id: str,
        title: str,
        user_message: str,
        assistant_answer: str,
    ) -> None:
        existing = self.store.get(session_id)
        previous_lines = existing.summary.splitlines() if existing else []
        
        new_lines = [
            f"- User: {self._compact(user_message, 280)}",
            f"- Assistant: {self._compact(assistant_answer, 320)}",
        ]
        
        keep = MEMORY_TURN_LIMIT_PER_SESSION * 2
        summary = "\n".join((previous_lines + new_lines)[-keep:])
        self.store.upsert(session_id, title, summary)

    def recent_context(self, current_session: str) -> list[MemoryEntry]:
        """Return compact memories from sessions other than the current one
        """

        entries = self.store.recent(MEMORY_SESSION_LIMIT, current_session)
        selected: list[MemoryEntry] = []
        seen = set()
        total_chars = 0

        for entry in entries:
            added = self._fit_entry(entry, total_chars)
            
            if added is None:
                break
            
            selected.append(added)
            seen.add(entry.session_id)
            total_chars += len(added.summary)

        if self.sessions is not None and len(selected) < MEMORY_SESSION_LIMIT:
            candidates = self.sessions.memory_candidates(
                exclude_session=current_session,
                limit=MEMORY_SESSION_LIMIT * 2,
            )

            for candidate in candidates:
                if candidate["session_id"] in seen:
                    continue

                entry = MemoryEntry(
                    session_id=candidate["session_id"],
                    title=candidate["title"],
                    summary=candidate["summary"],
                    updated_at=candidate["updated_at"],
                )
                
                added = self._fit_entry(entry, total_chars)
                
                if added is None:
                    break

                selected.append(added)
                seen.add(entry.session_id)
                total_chars += len(added.summary)

                if len(selected) >= MEMORY_SESSION_LIMIT:
                    break

        return selected

    def count(self) -> int:
        return self.store.count()

    @staticmethod
    def _compact(text: str, limit: int) -> str:
        clean = " ".join(text.split())
        return clean if len(clean) <= limit else clean[: limit - 3] + "..."

    @staticmethod
    def _fit_entry(
        entry: MemoryEntry,
        used_chars: int,
    ) -> MemoryEntry | None:
        remaining = MAX_MEMORY_CONTEXT_CHARS - used_chars
        
        if remaining <= 0:
            return None

        return MemoryEntry(
            session_id=entry.session_id,
            title=entry.title,
            summary=entry.summary[:remaining],
            updated_at=entry.updated_at,
        )