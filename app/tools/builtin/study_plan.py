"""Build runtime context for an LLM-generated study plan"""

from __future__ import annotations

import re
from typing import Any

from app.tools.base import Tool, ToolContext
from app.tools.utils import (
    compact_recent_messages,
    normalize_string_list,
)


def _extract_bounded_integer(
    message: str,
    patterns: tuple[str, ...],
    *,
    minimum: int,
    maximum: int,
) -> int | None:
    normalized = message.casefold()

    for pattern in patterns:
        match = re.search(pattern, normalized)

        if match:
            return max(minimum, min(int(match.group(1)), maximum))

    return None


def build_study_plan_context(context: ToolContext) -> dict[str, Any]:
    """Collect constraints; the model creates the plan"""

    requested_days = context.available_study_days

    if requested_days is None:
        requested_days = _extract_bounded_integer(
            context.message,
            (r"(\d+)\s*days?", r"(\d+)\s*zile"),
            minimum=1,
            maximum=90,
        )

    minutes_per_day = context.available_minutes_per_day

    if minutes_per_day is None:
        minutes_per_day = _extract_bounded_integer(
            context.message,
            (
                r"(\d+)\s*(?:minutes?|mins?)\s*(?:per day|daily)?",
                r"(\d+)\s*(?:minute|min)\s*(?:pe zi|zilnic)?",
            ),
            minimum=10,
            maximum=600,
        )

    requested_topic = context.metadata.get("requested_topic")

    return {
        "success": True,
        "task": "generate_study_plan",
        "user_request": context.message,
        "requested_topic": requested_topic,
        "target_role": context.target_role,
        "candidate_level": context.candidate_level or "adaptive",
        "weak_topics": normalize_string_list(context.weak_topics),
        "constraints": {
            "days": requested_days,
            "minutes_per_day": minutes_per_day,
        },
        "session_summary": context.session_summary.strip(),
        "recent_context": compact_recent_messages(context),
        "cross_session_memory": normalize_string_list(
            context.cross_session_memory
        )[-5:],
    }


study_plan_tool = Tool(
    name="study_plan",
    description=(
        "Collect goals, time constraints, and weak topics so the language "
        "model can generate a personalized study plan."
    ),
    callback=build_study_plan_context,
    knowledge_procedures=("study_plan_generation",),
)