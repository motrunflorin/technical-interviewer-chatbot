"""Dynamic prompt assembly"""

from __future__ import annotations

from app.core.config import (
    MAX_MEMORY_CONTEXT_CHARS,
    MAX_RETRIEVED_CHARS,
    MAX_TOOL_CONTEXT_CHARS,
)
from app.knowledge.models import KnowledgeDocument, SearchHit
from app.memory.models import MemoryEntry
from app.tools.knowledge_bridge import format_tool_results


RESPONSE_CONTRACT = """
## Response contract
- Put the user-facing response inside <answer>...</answer>.
- Put a short high-level explanation inside <rationale>...</rationale>.
- The rationale must contain 2-4 concise bullet points about evidence, tools,
  retrieved knowledge or assumptions used.
- Do not reveal hidden chain-of-thought, private scratch work or token-by-token reasoning.
- Do not place anything outside those two tags.
""".strip()


def _format_procedures(
    documents: list[KnowledgeDocument],
) -> str:
    if not documents:
        return ""

    blocks: list[str] = []
    used = 0

    for document in documents:
        block = f"### Procedure: {document.document_id}\n{document.content}"
        remaining = MAX_RETRIEVED_CHARS - used

        if remaining <= 0:
            break

        blocks.append(block[:remaining])
        used += len(blocks[-1])

    return "## Required procedures\n" + "\n\n".join(blocks)


def assemble_system_prompt(
    base_prompt: str,
    session_summary: str,
    memories: list[MemoryEntry],
    hits: list[SearchHit],
    tool_runs: list[dict],
    required_procedures: list[KnowledgeDocument],
    vision_text: str,
) -> str:
    """Assemble  prompts, memory, retrieval and procedures"""

    sections = [base_prompt, RESPONSE_CONTRACT]

    if session_summary:
        sections.append(
            "## Compressed current-session context\n" + session_summary
        )

    if memories:
        memory_parts: list[str] = []
        used = 0

        for memory in memories:
            block = f"### Previous session: {memory.title}\n{memory.summary}"
            remaining = MAX_MEMORY_CONTEXT_CHARS - used

            if remaining <= 0:
                break

            memory_parts.append(block[:remaining])
            used += len(memory_parts[-1])

        sections.append(
            "## Cross-session memory\n" + "\n\n".join(memory_parts)
        )

    procedure_section = _format_procedures(required_procedures)

    if procedure_section:
        sections.append(procedure_section)

    if hits:
        retrieval_parts: list[str] = []
        used = 0

        for hit in hits:
            block = (
                f"### {hit.category}/{hit.document_id} "
                f"(score={hit.score:.3f})\n{hit.text}"
            )
            remaining = MAX_RETRIEVED_CHARS - used

            if remaining <= 0:
                break

            retrieval_parts.append(block[:remaining])
            used += len(retrieval_parts[-1])

        sections.append(
            "## Relevant knowledge\n" + "\n\n".join(retrieval_parts)
        )

    if tool_runs:
        sections.append(
            format_tool_results(tool_runs)[:MAX_TOOL_CONTEXT_CHARS]
        )

    if vision_text:
        sections.append(
            "## Image analysis\n" + vision_text[:MAX_TOOL_CONTEXT_CHARS]
        )

    return "\n\n---\n\n".join(
        section
        for section in sections
        if section and section.strip()
    )


def build_user_content(message: str, file_names: list[str]) -> str:
    """Build the final user message"""

    clean = message.strip() or "Analyze the uploaded files."

    if not file_names:
        return clean

    return clean + "\n\nUploaded files: " + ", ".join(file_names)