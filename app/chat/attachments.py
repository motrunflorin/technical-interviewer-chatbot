"""Convert processed files to persistent metadata"""

from __future__ import annotations

from pathlib import Path
from typing import Any


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def attachment_payloads(
    processed_files: list[Any],
) -> list[dict[str, Any]]:
    return [
        attachment_payload(file)
        for file in processed_files
    ]


def attachment_payload(processed_file: Any) -> dict[str, Any]:
    stored = processed_file.stored
    path = Path(stored.path).resolve()

    try:
        relative_path = str(path.relative_to(PROJECT_ROOT))
    except ValueError:
        relative_path = str(path)

    size_bytes = getattr(stored, "size_bytes", None)
    
    if size_bytes is None:
        size_bytes = path.stat().st_size if path.is_file() else 0

    return {
        "kind": "upload",
        "original_name": stored.original_name,
        "stored_name": getattr(stored, "stored_name", path.name),
        "relative_path": relative_path,
        "content_type": getattr(
            stored,
            "content_type",
            "application/octet-stream",
        ),
        "size_bytes": int(size_bytes),
        "extracted_text": str(processed_file.content or ""),
        "metadata": processed_file.to_public_dict(),
    }