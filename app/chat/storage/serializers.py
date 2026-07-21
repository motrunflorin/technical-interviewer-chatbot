"""Serialization for session rows"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def preview(value: str, limit: int) -> str:
    clean = " ".join(value.split())
    
    return clean if len(clean) <= limit else clean[: limit - 3] + "..."


def attachment_dict(
    session_id: str,
    row: tuple[Any, ...],
) -> dict[str, Any]:
    
    try:
        metadata = json.loads(str(row[8] or "{}"))
    except json.JSONDecodeError:
        metadata = {}

    attachment_id = int(row[0])
    content_type = str(row[5])
    original_name = str(row[2])
    
    is_image = (
        content_type.startswith("image/")
        or Path(original_name).suffix.casefold()
        in {".png", ".jpg", ".jpeg", ".webp"}
    )

    url = f"/api/sessions/{session_id}/attachments/{attachment_id}"

    return {
        "attachment_id": attachment_id,
        "kind": str(row[1]),
        "original_name": original_name,
        "stored_name": str(row[3]),
        "relative_path": str(row[4]),
        "content_type": content_type,
        "size_bytes": int(row[6]),
        "extracted_text": str(row[7]),
        "metadata": metadata,
        "created_at": str(row[9]),
        "is_image": is_image,
        "download_url": url,
        "view_url": url,
    }