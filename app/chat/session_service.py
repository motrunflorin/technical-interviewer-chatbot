"""Session application operations"""

from __future__ import annotations

from typing import Any

from app.metrics.store import metrics_store


class SessionService:
    def __init__(self, *, sessions: Any, memory: Any, knowledge: Any) -> None:
        self.sessions = sessions
        self.memory = memory
        self.knowledge = knowledge

    def new_session(self) -> str:
        session_id = self.sessions.create()
        metrics_store.add_event(
            session_id,
            "session_created",
            "New session created",
        )
        
        return session_id

    def session_detail(self, session_id: str) -> dict[str, Any]:
        session = self.sessions.get(session_id)
        
        if session is None:
            raise ValueError("Session not found.")

        return {
            "session": session,
            "messages": self.sessions.messages(session_id),
            "dashboard": self.dashboard(session_id),
        }

    def dashboard(self, session_id: str) -> dict[str, Any]:
        data = metrics_store.dashboard(session_id)
        data["knowledge"] = self.knowledge.stats()
        data["memory"] = {
            "stored_sessions": self.memory.count(),
            "used_by_new_interviews": True,
        }
        
        data["sessions"] = self.sessions.list_sessions()
        
        return data

    def clear_session(self, session_id: str) -> None:
        self.sessions.clear(session_id)
        metrics_store.clear(session_id)