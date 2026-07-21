"""Token-cost estimation for Azure and local providers"""

from __future__ import annotations

from app.core.config import (
    AZURE_CACHED_INPUT_PRICE_PER_MILLION,
    AZURE_INPUT_PRICE_PER_MILLION,
    AZURE_OUTPUT_PRICE_PER_MILLION,
    LOCAL_INPUT_PRICE_PER_MILLION,
    LOCAL_OUTPUT_PRICE_PER_MILLION,
)
from app.llm.models import Usage


def build_usage(
    provider: str,
    input_tokens: int,
    output_tokens: int,
    cached_input_tokens: int = 0,
    reasoning_tokens: int = 0,
) -> Usage:
    safe_input = max(0, int(input_tokens))
    safe_output = max(0, int(output_tokens))
    safe_cached = min(safe_input, max(0, int(cached_input_tokens)))
    safe_reasoning = max(0, int(reasoning_tokens))

    if provider == "azure":
        input_price = AZURE_INPUT_PRICE_PER_MILLION
        cached_price = AZURE_CACHED_INPUT_PRICE_PER_MILLION
        output_price = AZURE_OUTPUT_PRICE_PER_MILLION
    else:
        input_price = LOCAL_INPUT_PRICE_PER_MILLION
        cached_price = LOCAL_INPUT_PRICE_PER_MILLION
        output_price = LOCAL_OUTPUT_PRICE_PER_MILLION

    uncached_input = safe_input - safe_cached
    
    cost = (
        uncached_input * input_price
        + safe_cached * cached_price
        + safe_output * output_price
    ) / 1_000_000

    return Usage(
        input_tokens=safe_input,
        cached_input_tokens=safe_cached,
        output_tokens=safe_output,
        reasoning_tokens=safe_reasoning,
        input_price_per_million=input_price,
        cached_input_price_per_million=cached_price,
        output_price_per_million=output_price,
        estimated_cost_usd=cost,
    )
