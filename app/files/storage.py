"""Safe session upload storage"""

from __future__ import annotations

import re
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from app.core.config import MAX_UPLOAD_BYTES, SUPPORTED_UPLOAD_EXTENSIONS, UPLOAD_DIR
from app.files.models import StoredFile


class UploadStorage:
    def __init__(self, root: Path = UPLOAD_DIR) -> None:
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    async def save(self, upload: UploadFile, session_id: str) -> StoredFile:
        original_name = Path(upload.filename or "uploaded_file").name
        extension = Path(original_name).suffix.casefold()
        
        if extension not in SUPPORTED_UPLOAD_EXTENSIONS:
            supported = ", ".join(sorted(SUPPORTED_UPLOAD_EXTENSIONS))
            raise ValueError(f"Unsupported file type '{extension or 'none'}'. Supported: {supported}")

        safe_session = self._safe_name(session_id) or "default"
        safe_stem = self._safe_name(Path(original_name).stem) or "file"
        directory = self.root / safe_session
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / f"{safe_stem}_{uuid4().hex[:10]}{extension}"

        total = 0
        try:
            with path.open("wb") as output:
                while chunk := await upload.read(1024 * 1024):
                    total += len(chunk)
                    if total > MAX_UPLOAD_BYTES:
                        raise ValueError(f"'{original_name}' exceeds the 10 MB upload limit.")
                    output.write(chunk)
                    
        except Exception:
            path.unlink(missing_ok=True)
            raise
        finally:
            await upload.close()

        return StoredFile(
            original_name=original_name,
            path=path.resolve(),
            extension=extension,
            content_type=upload.content_type or "application/octet-stream",
            size_bytes=total,
        )

    @staticmethod
    def _safe_name(value: str) -> str:
        return re.sub(r"[^A-Za-z0-9_-]+", "_", value).strip("_")[:80]
