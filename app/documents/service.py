"""Public document-generation"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from app.documents.paths import DocumentPaths
from app.documents.writers.docx_writer import DocxWriter
from app.documents.writers.pdf_writer import PdfWriter
from app.documents.writers.text_writer import TextWriter


class DocumentService:
    SUPPORTED_TYPES = {"docx", "pdf", "md", "txt", "json"}

    def __init__(self) -> None:
        self.paths = DocumentPaths()
        self.docx = DocxWriter()
        self.pdf = PdfWriter()
        self.text = TextWriter()

    def create_content_document(
        self,
        session_id: str,
        title: str,
        document_type: str,
        content: str,
    ) -> dict[str, Any]:
        return self.create_message_document(
            session_id=session_id,
            title=title,
            document_type=document_type,
            content=content,
        )

    def create_message_document(
        self,
        *,
        session_id: str,
        title: str,
        document_type: str,
        content: str,
    ) -> dict[str, Any]:
        kind = self._validate(document_type)
        destination = self.paths.destination(
            session_id,
            title,
            kind,
        )

        # each writer handles one document format
        if kind == "docx":
            self.docx.write_content(destination, title, content)
        elif kind == "pdf":
            self.pdf.write_content(destination, title, content)
        else:
            self.text.write_content(
                destination,
                title,
                content,
                kind,
            )

        return self.paths.result(
            session_id,
            destination,
            kind,
        )

    def create_session_report(
        self,
        session_id: str,
        title: str,
        document_type: str,
        messages: list[dict[str, Any]],
        project_root: Path,
    ) -> dict[str, Any]:
        kind = self._validate(document_type)
        destination = self.paths.destination(
            session_id,
            title,
            kind,
        )

        if kind == "docx":
            self.docx.write_session(
                destination,
                title,
                messages,
                project_root,
            )
            
        elif kind == "pdf":
            self.pdf.write_session(
                destination,
                title,
                messages,
                project_root,
            )
            
        else:
            self.text.write_session(
                destination,
                title,
                messages,
                kind,
            )

        return self.paths.result(
            session_id,
            destination,
            kind,
        )

    def _validate(self, document_type: str) -> str:
        normalized = document_type.casefold().strip().lstrip(".")
        if normalized not in self.SUPPORTED_TYPES:
            raise ValueError(
                "Unsupported document type. Supported: "
                + ", ".join(sorted(self.SUPPORTED_TYPES))
            )
            
        return normalized