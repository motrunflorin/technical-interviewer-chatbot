"""Collect objective signals from a candidate answer"""

from __future__ import annotations

import re
from typing import Any

from app.tools.base import Tool, ToolContext
from app.tools.utils import compact_recent_messages


REASONING_MARKERS = (
    "because", "therefore", "so that", "as a result", "deoarece",
    "pentru că", "pentru ca", "prin urmare", "astfel",
)

EXAMPLE_MARKERS = (
    "for example", "for instance", "such as", "de exemplu",
    "spre exemplu", "cum ar fi",
)

TRADE_OFF_MARKERS = (
    "trade-off", "tradeoff", "however", "on the other hand", "depends",
    "totuși", "pe de altă parte", "depinde", "avantaj", "dezavantaj",
)


def _matching_markers(
    normalized_answer: str,
    markers: tuple[str, ...],
) -> list[str]:
    return [marker for marker in markers if marker in normalized_answer]


def collect_answer_evidence(context: ToolContext) -> dict[str, Any]:
    """Return measurable signals for LLM-based evaluation"""

    answer = context.message.strip()

    if not answer:
        return {"success": False, "error": "No candidate answer was provided."}

    normalized = answer.casefold()
    words = re.findall(r"\b[\w+#.-]+\b", answer, re.UNICODE)
    
    sentences = [
        part.strip()
        for part in re.split(r"(?<=[.!?])\s+", answer)
        if part.strip()
    ]
    
    quantified_details = re.findall(
        r"\b\d+(?:[.,]\d+)?\s*"
        r"(?:%|ms|s|seconds?|minutes?|hours?|users?|requests?|records?|rows?|x)\b",
        normalized,
    )

    return {
        "success": True,
        "task": "evaluate_candidate_answer",
        "candidate_answer": answer,
        "question": str(context.metadata.get("interview_question", "")).strip(),
        "evidence": {
            "word_count": len(words),
            "sentence_count": len(sentences),
            "reasoning_markers": _matching_markers(
                normalized, REASONING_MARKERS
            ),
            "example_markers": _matching_markers(
                normalized, EXAMPLE_MARKERS
            ),
            "trade_off_markers": _matching_markers(
                normalized, TRADE_OFF_MARKERS
            ),
            "quantified_details": quantified_details[:12],
            "contains_code_block": "```" in answer,
            "contains_question": "?" in answer,
        },
        "candidate_level": context.candidate_level,
        "weak_topics": context.weak_topics,
        "session_summary": context.session_summary.strip(),
        "recent_context": compact_recent_messages(context),
    }


candidate_feedback_tool = Tool(
    name="candidate_feedback",
    description=(
        "Collect measurable evidence from a candidate answer so the language "
        "model can score it using the evaluation procedure."
    ),
    callback=collect_answer_evidence,
    knowledge_procedures=("candidate_answer_evaluation",),
)