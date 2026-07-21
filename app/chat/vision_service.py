"""Local image-analysis helper"""

from __future__ import annotations

import logging
from typing import Any

from app.core.config import OLLAMA_VISION_MODEL


LOGGER = logging.getLogger(__name__)


async def analyze_images(
    *,
    llm: Any,
    processed_files: list[Any],
    message: str,
    trace: list[dict[str, Any]],
) -> str:
    image_paths = [
        file.stored.path
        for file in processed_files
        if file.stored.is_image
    ]

    if not image_paths:
        return ""

    try:
        result = await llm.analyze_images(image_paths, message)
        trace.append({
            "step": "vision",
            "detail": (
                f"Analyzed {len(image_paths)} image(s) with "
                f"{OLLAMA_VISION_MODEL}."
            ),
        })
        
        return result
    
    except Exception as error:
        trace.append({
            "step": "vision_error",
            "detail": str(error),
        })
        
        LOGGER.warning("Vision failed: %s", error)
        
        return ""