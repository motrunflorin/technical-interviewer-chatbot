"""Rule-based tool selection with explicit, auditable reasons."""

from __future__ import annotations

from collections.abc import Iterable

from app.tools.base import SelectedTool, ToolContext


CODE_EXTENSIONS = {
    ".py", ".js", ".ts", ".java", ".c", ".cpp", ".h", ".hpp", ".sql",
}

CODE_REVIEW_PHRASES = (
    "code review", "review code", "analyse code", "analyze code",
    "analizeaza cod", "analizează cod", "verifica cod", "verifică cod",
)
COMPLEXITY_PHRASES = (
    "complexity", "complexitate", "cyclomatic", "ciclomatica",
    "ciclomatică", "branching", "ramuri",
)
CV_PHRASES = (
    "analyze cv", "analyse cv", "review cv", "analizeaza cv",
    "analizează cv", "resume review", "curriculum vitae",
)
INTERVIEW_PHRASES = (
    "interview question", "ask me a question", "start interview",
    "mock interview", "incepe interviul", "începe interviul",
    "intrebare de interviu", "întrebare de interviu",
    "pune-mi o intrebare", "pune-mi o întrebare",
)
FEEDBACK_PHRASES = (
    "evaluate my answer", "score my answer", "review my answer",
    "evalueaza raspunsul", "evaluează răspunsul",
    "noteaza raspunsul", "notează răspunsul",
)
DEBUGGING_PHRASES = (
    "traceback", "error", "exception", "bug", "nu merge", "timed out",
    "timeout", "permission denied", "connection refused",
)
STUDY_PLAN_PHRASES = (
    "study plan", "learning plan", "preparation plan", "plan de invatare",
    "plan de învățare", "plan de studiu", "pregatire interviu",
    "pregătire interviu",
)


def _contains_any(text: str, phrases: Iterable[str]) -> bool:
    return any(phrase in text for phrase in phrases)


class ToolSelector:
    """Select a small set of deterministic helpers for one turn."""

    def __init__(self, max_tools: int = 3) -> None:
        self.max_tools = max(1, max_tools)

    def select(self, context: ToolContext) -> list[SelectedTool]:
        text = context.message.casefold()
        extensions = {item.stored.extension for item in context.files}
        names = [item.stored.original_name.casefold() for item in context.files]
        selected: list[SelectedTool] = []

        # Keep the selection logic simple and explainable.
        has_code_file = bool(extensions.intersection(CODE_EXTENSIONS))

        if has_code_file or _contains_any(text, CODE_REVIEW_PHRASES):
            selected.append(
                SelectedTool(
                    "code_review",
                    "Code content or an explicit code-review request was detected.",
                )
            )

        if (
            (".py" in extensions or not context.files)
            and _contains_any(text, COMPLEXITY_PHRASES)
        ):
            selected.append(
                SelectedTool(
                    "complexity_analyzer",
                    "Python complexity analysis was explicitly requested.",
                )
            )

        cv_filename_detected = any(
            keyword in name
            for name in names
            for keyword in ("cv", "resume", "curriculum")
        )

        if cv_filename_detected or _contains_any(text, CV_PHRASES):
            selected.append(
                SelectedTool(
                    "cv_analyzer",
                    "A CV filename or CV-analysis request was detected.",
                )
            )

        if _contains_any(text, INTERVIEW_PHRASES):
            selected.append(
                SelectedTool(
                    "interview_question",
                    "The user requested an interview question or mock interview.",
                )
            )

        if _contains_any(text, FEEDBACK_PHRASES):
            selected.append(
                SelectedTool(
                    "candidate_feedback",
                    "The user requested evaluation of a candidate answer.",
                )
            )

        if _contains_any(text, DEBUGGING_PHRASES):
            selected.append(
                SelectedTool(
                    "debugging_assistant",
                    "An error, traceback, or debugging request was detected.",
                )
            )

        if _contains_any(text, STUDY_PLAN_PHRASES):
            selected.append(
                SelectedTool(
                    "study_plan",
                    "The user requested an interview preparation or study plan.",
                )
            )

        if context.files and not selected:
            selected.append(
                SelectedTool(
                    "read_file",
                    "Files were uploaded and no more specific tool matched.",
                )
            )

        unique: list[SelectedTool] = []
        seen: set[str] = set()

        # Avoid returning the same tool twice.
        for item in selected:
            if item.name in seen:
                continue
            seen.add(item.name)
            unique.append(item)

        return unique[: self.max_tools]


tool_selector = ToolSelector()