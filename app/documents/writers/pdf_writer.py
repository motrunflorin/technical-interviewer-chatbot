"""PDF generation"""

from __future__ import annotations

from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import (
    Image,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
)

from app.documents.attachments import (
    resolve_attachment_path,
    scaled_image_size,
)


class PdfWriter:
    def write_content(
        self,
        path: Path,
        title: str,
        content: str,
    ) -> None:
        styles = getSampleStyleSheet()
        
        story: list[Any] = [
            Paragraph(escape(title), styles["Title"]),
            Spacer(1, 12),
        ]
        
        self._append_blocks(story, content, styles)
        self._build(path, title, story)

    def write_session(
        self,
        path: Path,
        title: str,
        messages: list[dict[str, Any]],
        project_root: Path,
    ) -> None:
        styles = getSampleStyleSheet()
        
        role_style = ParagraphStyle(
            "Role",
            parent=styles["Heading2"],
            spaceBefore=12,
            spaceAfter=6,
        )
        
        attachment_style = ParagraphStyle(
            "Attachment",
            parent=styles["Heading3"],
            spaceBefore=8,
            spaceAfter=4,
        )

        story: list[Any] = [
            Paragraph(escape(title), styles["Title"]),
            Spacer(1, 8),
            Paragraph(
                "Conversation exported from Sir Askalott.",
                styles["BodyText"],
            ),
            Spacer(1, 12),
        ]

        for message in messages:
            story.append(
                Paragraph(
                    escape(
                        str(
                            message.get("role") or "unknown"
                        ).title()
                    ),
                    role_style,
                )
            )
            
            self._append_blocks(
                story,
                str(message.get("content") or ""),
                styles,
            )

            for attachment in message.get("attachments") or []:
                story.extend(
                    self._attachment_story(
                        attachment,
                        project_root,
                        styles,
                        attachment_style,
                    )
                )

        self._build(path, title, story)

    def _attachment_story(
        self,
        attachment: dict[str, Any],
        project_root: Path,
        styles: Any,
        attachment_style: Any,
    ) -> list[Any]:
        name = str(
            attachment.get("original_name") or "attachment"
        )
        
        items: list[Any] = [
            Paragraph(
                escape(f"Attachment: {name}"),
                attachment_style,
            ),
            Paragraph(
                escape(
                    f"Type: {attachment.get('content_type') or 'unknown'} | "
                    f"Size: {int(attachment.get('size_bytes') or 0)} bytes"
                ),
                styles["BodyText"],
            ),
            Spacer(1, 5),
        ]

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
                width, height = scaled_image_size(local_path)
                items.append(
                    KeepTogether([
                        Image(
                            str(local_path),
                            width=width,
                            height=height,
                        ),
                        Spacer(1, 8),
                    ])
                )
            except Exception as error:
                items.append(
                    Paragraph(
                        escape(
                            f"Image could not be embedded: {error}"
                        ),
                        styles["BodyText"],
                    )
                )
        else:
            preview = str(
                attachment.get("extracted_text") or ""
            ).strip()
            if preview:
                items.append(
                    Paragraph(
                        escape(preview[:4000]).replace(
                            "\n",
                            "<br/>",
                        ),
                        styles["Code"],
                    )
                )

        return items

    @staticmethod
    def _append_blocks(
        story: list[Any],
        content: str,
        styles: Any,
    ) -> None:
        for block in content.split("\n\n"):
            clean = block.strip()
            
            if not clean:
                continue
            
            story.append(
                Paragraph(
                    escape(clean).replace("\n", "<br/>"),
                    styles["BodyText"],
                )
            )
            
            story.append(Spacer(1, 7))

    @staticmethod
    def _build(path: Path, title: str, story: list[Any]) -> None:
        SimpleDocTemplate(
            str(path),
            pagesize=A4,
            title=title,
            rightMargin=42,
            leftMargin=42,
            topMargin=42,
            bottomMargin=42,
        ).build(story)