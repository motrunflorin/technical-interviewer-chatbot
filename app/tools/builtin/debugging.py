"""Extract signals from errors and tracebacks"""

from __future__ import annotations

import re
from typing import Any

from app.tools.base import Tool, ToolContext
from app.tools.utils import combined_file_text


ERROR_PATTERNS = {
    "import_error": r"\b(ImportError|ModuleNotFoundError)\b",
    "type_error": r"\bTypeError\b",
    "attribute_error": r"\bAttributeError\b",
    "name_error": r"\bNameError\b",
    "syntax_error": r"\bSyntaxError\b",
    "value_error": r"\bValueError\b",
    "key_error": r"\bKeyError\b",
    "timeout": r"\b(timed out|TimeoutError|ReadTimeout|ConnectTimeout)\b",
    "permission_error": r"\b(PermissionError|permission denied|403)\b",
    "connection_error": r"\b(ConnectionError|connection refused|ConnectError)\b",
    "http_client_error": (
        r"\bHTTP/\d(?:\.\d)?\s+4\d\d\b|\bstatus code\s+4\d\d\b"
    ),
    "http_server_error": (
        r"\bHTTP/\d(?:\.\d)?\s+5\d\d\b|\bstatus code\s+5\d\d\b"
    ),
}

ENVIRONMENT_PATTERNS = {
    "virtual_environment": r"\.venv|virtualenv|venv|pip",
    "fastapi_uvicorn": r"fastapi|uvicorn|starlette",
    "ollama": r"ollama|qwen",
    "azure_openai": r"azure|openai",
    "docker": r"docker|container",
    "git": r"git|github",
}


def diagnose_error(context: ToolContext) -> dict[str, Any]:
    """Return error evidence without inventing a diagnosis"""

    text = combined_file_text(context, max_characters=40_000) or context.message

    if not text.strip():
        return {
            "success": False,
            "error": "No error message or traceback was provided.",
        }

    detected_categories = [
        name
        for name, pattern in ERROR_PATTERNS.items()
        if re.search(pattern, text, re.IGNORECASE)
    ]
    
    environment_signals = [
        name
        for name, pattern in ENVIRONMENT_PATTERNS.items()
        if re.search(pattern, text, re.IGNORECASE)
    ]
    
    relevant_lines = [
        line.strip()
        for line in text.splitlines()
        if (
            "error" in line.casefold()
            or "exception" in line.casefold()
            or "traceback" in line.casefold()
            or re.search(r'File ".+", line \d+', line)
        )
    ]

    return {
        "success": True,
        "task": "debug_error",
        "detected_categories": detected_categories or ["unknown"],
        "environment_signals": environment_signals,
        "traceback_or_error_lines": relevant_lines[-20:],
        "input_excerpt": text[-8_000:],
    }


debugging_tool = Tool(
    name="debugging_assistant",
    description=(
        "Extract error categories, environment clues, and relevant traceback "
        "lines for structured debugging."
    ),
    callback=diagnose_error,
    knowledge_procedures=("debugging_incidents",),
)