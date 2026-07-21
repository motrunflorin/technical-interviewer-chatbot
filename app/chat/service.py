"""Public ChatService"""

from __future__ import annotations

from typing import Any

from app.chat.chat_orchestrator import ChatOrchestrator
from app.chat.session_store import SessionStore
from app.chat.session_service import SessionService
from app.chat.document_service import ChatDocumentService
from app.documents.service import DocumentService
from app.files.pipeline import FilePipeline
from app.knowledge.service import KnowledgeService
from app.llm.router import LLMRouter
from app.memory.service import MemoryService
from app.tools.registry import metadata as tool_metadata


class ChatService:
    """Used by FastAPI routes."""

    def __init__(self) -> None:
        # Connect the chat systems once 
        self.sessions = SessionStore()
        self.memory = MemoryService()
        self.knowledge = KnowledgeService()
        self.files = FilePipeline()
        self.llm = LLMRouter()

        self.session_service = SessionService(
            sessions=self.sessions,
            memory=self.memory,
            knowledge=self.knowledge,
        )
        
        self.documents = ChatDocumentService(
            sessions=self.sessions,
            document_service=DocumentService(),
        )
        
        self.orchestrator = ChatOrchestrator(
            sessions=self.sessions,
            memory=self.memory,
            knowledge=self.knowledge,
            files=self.files,
            llm=self.llm,
        )

    async def initialize(self) -> dict[str, Any]:
        return await self.knowledge.initialize()

    def new_session(self) -> str:
        return self.session_service.new_session()

    def session_detail(self, session_id: str) -> dict[str, Any]:
        return self.session_service.session_detail(session_id)

    async def chat(
        self,
        message: str,
        session_id: str | None,
        uploads: list[Any],
    ) -> dict[str, Any]:
        return await self.orchestrator.chat(
            message=message,
            session_id=session_id,
            uploads=uploads,
        )

    def dashboard(self, session_id: str) -> dict[str, Any]:
        return self.session_service.dashboard(session_id)

    def clear_session(self, session_id: str) -> None:
        self.session_service.clear_session(session_id)

    def export_session(self, session_id: str) -> dict[str, object]:
        return self.sessions.export(session_id)

    def import_session(self, payload: dict[str, object]) -> str:
        return self.sessions.import_data(payload)

    def generate_document(
        self,
        session_id: str,
        title: str,
        document_type: str,
        source: str = "session",
        message_id: int | None = None,
    ) -> dict[str, Any]:
        return self.documents.generate(
            session_id=session_id,
            title=title,
            document_type=document_type,
            source=source,
            message_id=message_id,
        )

    def attachment_path(
        self,
        session_id: str,
        attachment_id: int,
    ):
        return self.documents.attachment_path(
            session_id,
            attachment_id,
        )

    def tools_info(self) -> list[dict[str, Any]]:
        return tool_metadata()


chat_service = ChatService()