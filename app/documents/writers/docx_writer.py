"""DOCX generation"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from docx import Document
from docx.shared import Inches

from app.documents.attachments import resolve_attachment_path


class DocxWriter:
    def write_content(
        self,
        path: Path,
        title: str,
        content: str,
    ) -> None:
        document = Document()
        document.add_heading(title, level=1)
        self._add_blocks(document, content)
        document.save(path)

    def write_session(
        self,
        path: Path,
        title: str,
        messages: list[dict[str, Any]],
        project_root: Path,
    ) -> None:
        document = Document()
        document.add_heading(title, level=1)
        document.add_paragraph(
            "Conversation exported from Sir Askalott."
        )

        for message in messages:
            document.add_heading(
                str(message.get("role") or "unknown").title(),
                level=2,
            )
            
            document.add_paragraph(
                str(message.get("content") or "")
            )

            for attachment in message.get("attachments") or []:
                self._add_attachment(
                    document,
                    attachment,
                    project_root,
                )

        document.save(path)

    def _add_attachment(
        self,
        document: Document,
        attachment: dict[str, Any],
        project_root: Path,
    ) -> None:
        name = str(
            attachment.get("original_name") or "attachment"
        )
        
        document.add_heading(f"Attachment: {name}", level=3)
        
        document.add_paragraph(
            f"Type: {attachment.get('content_type') or 'unknown'} | "
            f"Size: {int(attachment.get('size_bytes') or 0)} bytes"
        )

        local_path = resolve_attachment_path(
            project_root,
            attachment,
        )

        if (
            attachment.get("is_image")
            and local_path
            and local_path.is_file()
        ):
            try:
                document.add_picture(
                    str(local_path),
                    width=Inches(5.8),
                )
            except Exception as error:
                document.add_paragraph(
                    f"Image could not be embedded: {error}"
                )
        else:
            preview = str(
                attachment.get("extracted_text") or ""
            ).strip()
            if preview:
                document.add_paragraph(preview[:4000])

    @staticmethod
    def _add_blocks(document: Document, content: str) -> None:
        for block in content.split("\n\n"):
            clean = block.strip()
            if not clean:
                continue
        
            if clean.startswith("### "):
                document.add_heading(clean[4:], level=3)
            elif clean.startswith("## "):
                document.add_heading(clean[3:], level=2)
            elif clean.startswith("# "):
                document.add_heading(clean[2:], level=1)
            else:
                document.add_paragraph(clean)