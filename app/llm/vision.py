"""Local image understanding through Ollama."""

from __future__ import annotations

import base64
from pathlib import Path

import httpx

from app.core.config import (
    OLLAMA_CHAT_ENDPOINT,
    OLLAMA_CONNECT_TIMEOUT_SECONDS,
    OLLAMA_VISION_MODEL,
    OLLAMA_WRITE_TIMEOUT_SECONDS,
)


class VisionClient:
    async def analyze(self, paths: list[Path], user_prompt: str) -> str:
        if not paths:
            return ""
        
        timeout = httpx.Timeout(
            connect=OLLAMA_CONNECT_TIMEOUT_SECONDS,
            read=None,
            write=OLLAMA_WRITE_TIMEOUT_SECONDS,
            pool=OLLAMA_CONNECT_TIMEOUT_SECONDS,
        )
        
        instruction = (
            "Analyze the uploaded image(s) for a technical interview assistant. "
            "Extract visible text, code, diagrams, CV information and errors. "
            "Do not invent details that are not visible. "
            f"User request: {user_prompt.strip() or 'Analyze the images.'}"
        )
        
        payload = {
            "model": OLLAMA_VISION_MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": instruction,
                    "images": [
                        base64.b64encode(path.read_bytes()).decode("ascii")
                        for path in paths
                    ],
                }
            ],
            "stream": False,
        }
        
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(OLLAMA_CHAT_ENDPOINT, json=payload)
            response.raise_for_status()
            
        return str((response.json().get("message") or {}).get("content") or "")
