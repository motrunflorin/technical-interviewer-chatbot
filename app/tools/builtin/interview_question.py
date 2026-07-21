"""Build runtime context for LLM-generated interview questions"""

from __future__ import annotations

from typing import Any

from app.tools.base import Tool, ToolContext
from app.tools.utils import (
    compact_recent_messages,
    normalize_string_list,
)


def build_question_context(context: ToolContext) -> dict[str, Any]:
    """Collect information required for one adaptive question"""

    requested_topic = context.metadata.get("requested_topic")

    return {
        "success": True,
        "task": "generate_interview_question",
        "user_request": context.message,
        "requested_topic": requested_topic,
        "candidate_level": context.candidate_level or "adaptive",
        "target_role": context.target_role,
        "weak_topics": normalize_string_list(context.weak_topics),
        "session_summary": context.session_summary.strip(),
        "recent_context": compact_recent_messages(context),
        "questions_to_avoid": normalize_string_list(
            context.used_questions
        )[-15:],
        "cross_session_memory": normalize_string_list(
            context.cross_session_memory
        )[-5:],
    }


interview_question_tool = Tool(
    name="interview_question",
    description=(
        "Collect session context that the language model uses to generate "
        "one original adaptive interview question."
    ),
    callback=build_question_context,
    knowledge_procedures=("adaptive_questioning",),
)