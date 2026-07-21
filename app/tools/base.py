"""Shared abstractions for tools."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, TypeAlias

from app.files.models import ProcessedFile


ToolCallback: TypeAlias = Callable[["ToolContext"], Any]


@dataclass(slots=True)
class ToolContext:
    """Runtime information available to a tool"""

    message: str
    files: list[ProcessedFile] = field(default_factory=list)

    session_id: str | None = None
    session_summary: str = ""
    recent_messages: list[dict[str, Any]] = field(default_factory=list)
    cross_session_memory: list[str] = field(default_factory=list)

    candidate_level: str | None = None
    weak_topics: list[str] = field(default_factory=list)
    used_questions: list[str] = field(default_factory=list)
    target_role: str | None = None

    available_study_days: int | None = None
    available_minutes_per_day: int | None = None

    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True, slots=True)
class Tool:
    """Registered tool"""

    name: str
    description: str
    callback: ToolCallback
    knowledge_procedures: tuple[str, ...] = ()

    def execute(self, context: ToolContext) -> Any:
        """Execute the callback."""

        return self.callback(context)


@dataclass(frozen=True, slots=True)
class SelectedTool:
    """Selected tool together with an auditable reason"""

    name: str
    reason: str