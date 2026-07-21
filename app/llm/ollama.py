"""Local Ollama chat client without a response read timeout."""

from __future__ import annotations

from typing import Any

import httpx

from app.core.config import (
    MAX_OUTPUT_TOKENS,
    OLLAMA_CHAT_ENDPOINT,
    OLLAMA_CHAT_MODEL,
    OLLAMA_CONNECT_TIMEOUT_SECONDS,
    OLLAMA_WRITE_TIMEOUT_SECONDS,
)

from app.llm.models import ModelReply
from app.llm.parsing import parse_model_output
from app.llm.pricing import build_usage
from app.llm.token_counter import token_counter


class OllamaChatClient:
    async def complete(self, messages: list[dict[str, str]]) -> ModelReply:
        timeout = httpx.Timeout(
            connect=OLLAMA_CONNECT_TIMEOUT_SECONDS,
            read=None,
            write=OLLAMA_WRITE_TIMEOUT_SECONDS,
            pool=OLLAMA_CONNECT_TIMEOUT_SECONDS,
        )
        
        payload = {
            "model": OLLAMA_CHAT_MODEL,
            "messages": messages,
            "stream": False,
            "options": {"num_predict": MAX_OUTPUT_TOKENS},
        }
        
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.post(OLLAMA_CHAT_ENDPOINT, json=payload)
            response.raise_for_status()
            data: dict[str, Any] = response.json()

        raw = str((data.get("message") or {}).get("content") or "")
        answer, rationale = parse_model_output(raw)
        
        input_tokens = int(
            data.get("prompt_eval_count") or token_counter.count_messages(messages)
        )
        
        output_tokens = int(
            data.get("eval_count") or token_counter.count_text(raw)
        )
        
        return ModelReply(
            answer=answer,
            rationale=rationale,
            provider="local",
            model=str(data.get("model") or OLLAMA_CHAT_MODEL),
            usage=build_usage("local", input_tokens, output_tokens),
        )
