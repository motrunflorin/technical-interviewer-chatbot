"""Azure OpenAI chat client"""

from __future__ import annotations

from typing import Any

from openai import AsyncOpenAI

from app.llm.models import ModelReply
from app.llm.parsing import parse_model_output
from app.llm.pricing import build_usage
from app.llm.token_counter import token_counter
from app.core.config import (
    AZURE_API_KEY,
    AZURE_BASE_URL,
    AZURE_CHAT_MODEL,
    AZURE_TIMEOUT_SECONDS,
    MAX_OUTPUT_TOKENS,
)


class AzureChatClient:
    async def complete(self, messages: list[dict[str, str]]) -> ModelReply:
        client = AsyncOpenAI(
            base_url=AZURE_BASE_URL,
            api_key=AZURE_API_KEY,
            timeout=AZURE_TIMEOUT_SECONDS,
        )
        
        response = await client.chat.completions.create(
            model=AZURE_CHAT_MODEL,
            messages=messages,
            max_completion_tokens=MAX_OUTPUT_TOKENS,
        )
        
        raw = response.choices[0].message.content or ""
        answer, rationale = parse_model_output(raw)

        usage_object: Any = response.usage
        input_tokens = int(getattr(usage_object, "prompt_tokens", 0) or 0)
        output_tokens = int(getattr(usage_object, "completion_tokens", 0) or 0)
        prompt_details = getattr(usage_object, "prompt_tokens_details", None)
        completion_details = getattr(usage_object, "completion_tokens_details", None)
        cached_tokens = int(getattr(prompt_details, "cached_tokens", 0) or 0)
        reasoning_tokens = int(getattr(completion_details, "reasoning_tokens", 0) or 0)

        if input_tokens <= 0:
            input_tokens = token_counter.count_messages(messages)
            
        if output_tokens <= 0:
            output_tokens = token_counter.count_text(raw)

        return ModelReply(
            answer=answer,
            rationale=rationale,
            provider="azure",
            model=AZURE_CHAT_MODEL,
            usage=build_usage(
                "azure",
                input_tokens,
                output_tokens,
                cached_tokens,
                reasoning_tokens,
            ),
        )
