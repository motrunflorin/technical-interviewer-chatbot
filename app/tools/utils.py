"""Small helpers shared by tools"""

from __future__ import annotations

from typing import Any

from app.tools.base import ToolContext


def normalize_string_list(value: Any) -> list[str]:
    """Convert an optional value to a clean list of strings"""

    if value is None:
        return []

    if isinstance(value, str):
        cleaned = value.strip()
        
        return [cleaned] if cleaned else []

    if isinstance(value, (list, tuple, set)):
        result: list[str] = []

        for item in value:
            cleaned = str(item).strip()

            if cleaned:
                result.append(cleaned)

        return result

    return []


def context_value(
    context: ToolContext,
    attribute_name: str,
    metadata_name: str | None = None,
    default: Any = None,
) -> Any:
    """Read an explicit context attribute, then optional metadata"""

    value = getattr(context, attribute_name, None)

    if value not in (None, "", [], {}):
        return value

    key = metadata_name or attribute_name
    metadata_value = context.metadata.get(key)

    if metadata_value not in (None, "", [], {}):
        return metadata_value

    return default


def combined_file_text(
    context: ToolContext,
    *,
    max_characters: int = 30_000,
) -> str:
    """Combine already extracted file content with a safe size limit"""

    parts: list[str] = []
    used_characters = 0

    for processed_file in context.files:
        content = str(processed_file.content or "").strip()

        if not content:
            continue

        remaining = max_characters - used_characters

        if remaining <= 0:
            break

        parts.append(content[:remaining])
        used_characters += min(len(content), remaining)

    return "\n\n".join(parts)


def compact_recent_messages(
    context: ToolContext,
    *,
    limit: int = 6,
    max_characters: int = 4_000,
) -> list[dict[str, str]]:
    """Return a compact serializable view of recent messages"""

    compact: list[dict[str, str]] = []
    used_characters = 0

    for message in context.recent_messages[-limit:]:
        role = str(message.get("role", "unknown"))
        content = str(message.get("content", "")).strip()

        if not content:
            continue

        remaining = max_characters - used_characters

        if remaining <= 0:
            break

        preview = content[:remaining]
        compact.append({"role": role, "content": preview})
        used_characters += len(preview)

    return compact