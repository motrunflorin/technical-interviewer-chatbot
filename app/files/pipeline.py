"""Upload storage and extraction"""

from __future__ import annotations

from fastapi import UploadFile

from app.core.config import MAX_FILES_PER_TURN
from app.files.extractor import FileExtractor
from app.files.models import ProcessedFile
from app.files.storage import UploadStorage


class FilePipeline:
    def __init__(self) -> None:
        self.storage = UploadStorage()
        self.extractor = FileExtractor()

    async def process_many(
        self,
        uploads: list[UploadFile],
        session_id: str,
    ) -> list[ProcessedFile]:
        if len(uploads) > MAX_FILES_PER_TURN:
            raise ValueError(f"A maximum of {MAX_FILES_PER_TURN} files is allowed per turn.")

        processed = []
        
        for upload in uploads:
            # save each upload and extract its content before the chat continues
            stored = await self.storage.save(upload, session_id)
            processed.append(self.extractor.extract(stored))
            
        return processed
