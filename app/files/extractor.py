"""Text and metadata extraction """

from __future__ import annotations

from pathlib import Path

from docx import Document
from PIL import Image
from pypdf import PdfReader

from app.core.config import MAX_FILE_CONTEXT_CHARS
from app.files.models import ProcessedFile, StoredFile


class FileExtractor:
    def extract(self, stored: StoredFile) -> ProcessedFile:
        if stored.is_image:
            return self._image_metadata(stored)

        extension = stored.extension
        
        if extension == ".pdf":
            text = self._read_pdf(stored.path)
        elif extension == ".docx":
            text = self._read_docx(stored.path)
        else:
            text = stored.path.read_text(encoding="utf-8", errors="replace")

        text = text.strip()
        
        return ProcessedFile(
            stored=stored,
            content=text[:MAX_FILE_CONTEXT_CHARS],
            truncated=len(text) > MAX_FILE_CONTEXT_CHARS,
        )

    @staticmethod
    def _read_pdf(path: Path) -> str:
        reader = PdfReader(str(path))
        pages = []
        
        for index, page in enumerate(reader.pages, start=1):
            pages.append(f"--- Page {index} ---\n{page.extract_text() or ''}")
            
        return "\n\n".join(pages)

    @staticmethod
    def _read_docx(path: Path) -> str:
        document = Document(str(path))
        lines = [p.text for p in document.paragraphs if p.text.strip()]
        
        for table in document.tables:
            for row in table.rows:
                lines.append(" | ".join(cell.text.strip() for cell in row.cells))
                
        return "\n".join(lines)

    @staticmethod
    def _image_metadata(stored: StoredFile) -> ProcessedFile:
        with Image.open(stored.path) as image:
            metadata = {
                "width": image.width,
                "height": image.height,
                "format": image.format,
                "mode": image.mode,
            }
            
        return ProcessedFile(stored=stored, metadata=metadata)
