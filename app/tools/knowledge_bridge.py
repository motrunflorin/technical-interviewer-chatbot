"""Bridge tool output to the prompt-building layer"""

from __future__ import annotations

import json
from typing import Any


def required_procedure_ids(tool_results: list[dict[str, Any]]) -> list[str]:
    """Return de-duplicated procedure IDs requested by executed tools"""

    result: list[str] = []
    seen: set[str] = set()

    for tool_result in tool_results:
        for procedure_id in tool_result.get("knowledge_procedures", []):
            normalized = str(procedure_id).strip()

            if not normalized or normalized in seen:
                continue

            seen.add(normalized)
            result.append(normalized)

    return result


def format_tool_results(tool_results: list[dict[str, Any]]) -> str:
    """Format tool outputs as evidence for the LLM"""

    if not tool_results:
        return ""

    sections = [
        "## Deterministic tool evidence",
        (
            "Use these results as supporting evidence. Apply the linked "
            "knowledge procedures before producing the final answer. Do not "
            "copy tool output mechanically and do not invent missing evidence."
        ),
    ]

    for result in tool_results:
        sections.extend(
            [
                "",
                f"### Tool: {result.get('name', 'unknown')}",
                f"Selection reason: {result.get('selection_reason', '')}",
                "Knowledge procedures: "
                + ", ".join(result.get("knowledge_procedures", [])),
                f"Execution success: {bool(result.get('success'))}",
                "Structured output:",
                "```json",
                json.dumps(
                    result.get("output", {}),
                    ensure_ascii=False,
                    indent=2,
                    default=str,
                ),
                "```",
            ]
        )

    return "\n".join(sections)