"""Document-generation"""

from app.documents.service import DocumentService
from app.documents.generator import document_generator

__all__ = ["DocumentService", "document_generator"]