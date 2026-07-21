"""Attachment helpers shared by DOCX and PDF writers"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from PIL import Image as PillowImage
from reportlab.lib.units import inch


def resolve_attachment_path(
    project_root: Path,
    attachment: dict[str, Any],
) -> Path | None:
    relative = str(attachment.get("relative_path") or "").strip()
    
    if not relative:
        return None

    root = project_root.resolve()
    candidate = (root / relative).resolve()

    try:
        candidate.relative_to(root)
    except ValueError:
        return None

    return candidate


def scaled_image_size(path: Path) -> tuple[float, float]:
    with PillowImage.open(path) as image:
        width, height = image.size

    max_width = 6.4 * inch
    max_height = 7.2 * inch
    scale = min(max_width / width, max_height / height, 1.0)
    
    return width * scale, height * scale