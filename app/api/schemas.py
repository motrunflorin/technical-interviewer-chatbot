"""Request models used by the HTTP API"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


class ImportSessionRequest(BaseModel):
    """Portable session payload"""

    title: str = "Imported interview"
    messages: list[dict[str, Any]] = Field(default_factory=list)


class DocumentRequest(BaseModel):
    """Generate a document from a  session"""

    session_id: str
    title: str = "Sir Askalott document"
    document_type: Literal["docx", "pdf", "md", "txt", "json"]
    source: Literal["session", "message"] = "session"
    message_id: int | None = None