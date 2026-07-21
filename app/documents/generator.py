"""Document generator"""

from __future__ import annotations

from app.documents.service import DocumentService


document_generator = DocumentService()
DocumentGenerator = DocumentService

__all__ = ["DocumentGenerator", "document_generator"]