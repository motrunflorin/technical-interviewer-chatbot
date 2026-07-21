"""Connect session messages and attachments to the documents system"""

from __future__ import annotations

from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[2]


class ChatDocumentService:
    def __init__(self, *, sessions: Any, document_service: Any) -> None:
        self.sessions = sessions
        self.document_service = document_service

    def generate(
        self,
        *,
        session_id: str,
        title: str,
        document_type: str,
        source: str,
        message_id: int | None,
    ) -> dict[str, Any]:
        if source == "message":
            if message_id is None:
                raise ValueError(
                    "message_id is required for message generation."
                )

            message = self.sessions.message(session_id, message_id)
            
            if message is None:
                raise ValueError("Message not found.")

            result = self.document_service.create_message_document(
                session_id=session_id,
                title=title,
                document_type=document_type,
                content=str(message.get("content") or ""),
            )
            
            attachment_id = self.sessions.add_generated_attachment(
                session_id,
                message_id,
                {
                    "original_name": result["file_name"],
                    "stored_name": result["stored_name"],
                    "relative_path": result["relative_path"],
                    "content_type": result["content_type"],
                    "size_bytes": result["size_bytes"],
                    "metadata": {
                        "document_type": result["document_type"],
                        "source": "message",
                    },
                },
            )
            
            result["attachment_id"] = attachment_id
            
            return result

        messages = self.sessions.messages(session_id)
        
        if not messages:
            raise ValueError(
                "The current session has no messages to export."
            )

        return self.document_service.create_session_report(
            session_id=session_id,
            title=title,
            document_type=document_type,
            messages=messages,
            project_root=PROJECT_ROOT,
        )

    def attachment_path(
        self,
        session_id: str,
        attachment_id: int,
    ):
        attachment = self.sessions.attachment(
            session_id,
            attachment_id,
        )
        
        if attachment is None:
            raise ValueError("Attachment not found.")

        relative_path = str(
            attachment.get("relative_path") or ""
        ).strip()
        
        path = (PROJECT_ROOT / relative_path).resolve()

        try:
            path.relative_to(PROJECT_ROOT.resolve())
        except ValueError as error:
            raise ValueError("Invalid attachment path.") from error

        if not path.is_file():
            raise ValueError("Attachment file no longer exists.")

        return path, attachment