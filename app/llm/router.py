"""Azure model routing with Ollama fallback"""

from __future__ import annotations

import logging

from app.core.config import (
    ENABLE_LOCAL_CHAT_FALLBACK,
    PREFER_AZURE_CHAT,
    azure_is_configured,
)
from app.llm.azure import AzureChatClient
from app.llm.models import ModelReply
from app.llm.ollama import OllamaChatClient
from app.llm.vision import VisionClient


LOGGER = logging.getLogger(__name__)


class LLMRouter:
    def __init__(self) -> None:
        self.azure = AzureChatClient()
        self.local = OllamaChatClient()
        self.vision = VisionClient()

    async def complete(self, messages: list[dict[str, str]]) -> ModelReply:
        azure_error: Exception | None = None
        
        if PREFER_AZURE_CHAT and azure_is_configured():
            try:
                return await self.azure.complete(messages)
            
            except Exception as error:
                azure_error = error
                
                LOGGER.warning("Azure chat failed; using Ollama fallback: %s", error)
                
        elif PREFER_AZURE_CHAT:
            azure_error = RuntimeError("Azure is not configured")
            
            LOGGER.info("Azure is not configured; local fallback will be used")

        # prefer Azure when possible,and the local model as a fallback
        if not ENABLE_LOCAL_CHAT_FALLBACK:
            raise azure_error or RuntimeError("No chat provider is available")

        reply = await self.local.complete(messages)
        reply.fallback_used = azure_error is not None
        reply.fallback_reason = str(azure_error) if azure_error else None
        
        return reply

    async def analyze_images(self, paths, user_prompt: str) -> str:
        return await self.vision.analyze(paths, user_prompt)
