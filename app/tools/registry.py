"""Central registry for tools."""

from __future__ import annotations

from typing import Any

from app.tools.base import Tool
from app.tools.builtin.candidate_feedback import candidate_feedback_tool
from app.tools.builtin.code_review import code_review_tool
from app.tools.builtin.complexity import complexity_tool
from app.tools.builtin.cv_analyzer import cv_analyzer_tool
from app.tools.builtin.debugging import debugging_tool
from app.tools.builtin.interview_question import interview_question_tool
from app.tools.builtin.read_file import read_file_tool
from app.tools.builtin.study_plan import study_plan_tool


TOOLS: tuple[Tool, ...] = (
    read_file_tool,
    code_review_tool,
    cv_analyzer_tool,
    interview_question_tool,
    candidate_feedback_tool,
    complexity_tool,
    debugging_tool,
    study_plan_tool,
)

TOOL_REGISTRY: dict[str, Tool] = {tool.name: tool for tool in TOOLS}


def get_tool(name: str) -> Tool | None:
    """Return a tool by name"""

    return TOOL_REGISTRY.get(name)


def metadata() -> list[dict[str, Any]]:
    """Return user metadata for dashboards and prompts"""

    return [
        {
            "name": tool.name,
            "description": tool.description,
            "knowledge_procedures": list(tool.knowledge_procedures),
        }
        for tool in TOOLS
    ]