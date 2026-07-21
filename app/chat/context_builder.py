"""Build runtime context for tools"""

from __future__ import annotations

import re
from typing import Any

from app.tools.base import ToolContext


def extract_used_questions(
    history: list[dict[str, str]],
) -> list[str]:
    questions: list[str] = []

    for message in history:
        if message.get("role") != "assistant":
            continue

        for candidate in re.findall(
            r"[^?\n]{8,500}\?",
            str(message.get("content", "")),
        ):
            cleaned = " ".join(candidate.split())
            if cleaned:
                questions.append(cleaned)

    return questions[-15:]


def build_tool_context(
    *,
    message: str,
    processed_files: list[Any],
    session_id: str,
    session_summary: str,
    history: list[dict[str, str]],
    memories: list[Any],
    used_questions: list[str],
) -> ToolContext:
    return ToolContext(
        message=message,
        files=processed_files,
        session_id=session_id,
        session_summary=session_summary,
        recent_messages=history,
        cross_session_memory=[
            f"{memory.title}: {memory.summary}"
            for memory in memories
        ],
        used_questions=used_questions,
    )