"""Checks for uploaded or pasted code"""

from __future__ import annotations

import ast
import re
from typing import Any

from app.tools.base import Tool, ToolContext


CODE_EXTENSIONS = {
    ".py", ".js", ".ts", ".java", ".c", ".cpp", ".h", ".hpp", ".sql",
}


def _guess_extension(source: str) -> str:
    normalized = source.casefold()

    if "#include" in source or "std::" in source:
        return ".cpp"
    
    if re.search(r"\b(const|let|function)\b", source):
        return ".js"
    
    if re.search(r"\b(select|insert|update|delete)\b", normalized):
        return ".sql"
    
    if re.search(r"\b(public|private)\s+class\b", normalized):
        return ".java"
    
    return ".py"


def _finding(
    severity: str,
    code: str,
    detail: str,
    line: int | None = None,
) -> dict[str, Any]:
    result: dict[str, Any] = {
        "severity": severity,
        "code": code,
        "detail": detail,
    }
    
    if line is not None:
        result["line"] = line
        
    return result


def _review_python(
    source: str,
    findings: list[dict[str, Any]],
    metrics: dict[str, int],
) -> None:
    try:
        tree = ast.parse(source)
    except SyntaxError as error:
        findings.append(
            _finding("high", "python_syntax_error", error.msg, error.lineno)
        )
        
        return

    functions = [
        node
        for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
    ]
    
    classes = [node for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
    metrics["functions"] = len(functions)
    metrics["classes"] = len(classes)

    for function in functions:
        end_line = getattr(function, "end_lineno", function.lineno) or function.lineno
        length = end_line - function.lineno + 1

        if length > 45:
            findings.append(
                _finding(
                    "medium",
                    "long_function",
                    f"Function '{function.name}' has {length} lines.",
                    function.lineno,
                )
            )

        if not function.name.startswith("_") and not ast.get_docstring(function):
            findings.append(
                _finding(
                    "low",
                    "missing_docstring",
                    f"Public function '{function.name}' has no docstring.",
                    function.lineno,
                )
            )

    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler) and node.type is None:
            findings.append(
                _finding(
                    "medium",
                    "bare_except",
                    "Bare except catches every exception.",
                    node.lineno,
                )
            )

        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            if node.func.id in {"eval", "exec"}:
                findings.append(
                    _finding(
                        "high",
                        "dynamic_execution",
                        f"Use of {node.func.id} can execute untrusted code.",
                        node.lineno,
                    )
                )



def _review_source(name: str, extension: str, source: str) -> dict[str, Any]:
    findings: list[dict[str, Any]] = []
    lines = source.splitlines()
    metrics = {
        "lines": len(lines),
        "characters": len(source),
        "functions": 0,
        "classes": 0,
    }

    if extension == ".py":
        _review_python(source, findings, metrics)

    credential_pattern = re.compile(
        r"(api[_-]?key|password|secret|token)\s*[:=]\s*['\"][^'\"]+['\"]",
        re.IGNORECASE,
    )

    for line_number, line in enumerate(lines, start=1):
        if credential_pattern.search(line):
            findings.append(
                _finding(
                    "high",
                    "possible_hardcoded_credential",
                    "Possible credential stored directly in code.",
                    line_number,
                )
            )
            
        if len(line) > 110:
            findings.append(
                _finding(
                    "low",
                    "long_line",
                    f"Line contains {len(line)} characters.",
                    line_number,
                )
            )
            
        if "TODO" in line or "FIXME" in line:
            findings.append(
                _finding(
                    "low",
                    "unfinished_marker",
                    "Unresolved TODO or FIXME marker.",
                    line_number,
                )
            )

    return {
        "name": name,
        "extension": extension,
        "metrics": metrics,
        "findings": findings,
    }


def review_code(context: ToolContext) -> dict[str, Any]:
    """Return  findings; the LLM applies review policy"""

    code_files = [
        item
        for item in context.files
        if item.stored.extension in CODE_EXTENSIONS
    ]
    
    sources: list[tuple[str, str, str]] = [
        (item.stored.original_name, item.stored.extension, item.content or "")
        for item in code_files[:5]
        if (item.content or "").strip()
    ]

    if not sources and context.message.strip():
        sources.append(
            ("pasted_code", _guess_extension(context.message), context.message)
        )

    if not sources:
        return {"success": False, "error": "No code was provided."}

    reviewed_files = [
        _review_source(name, extension, source)
        for name, extension, source in sources
    ]

    return {
        "success": True,
        "task": "review_code",
        "reviewed_file_count": len(reviewed_files),
        "finding_count": sum(len(item["findings"]) for item in reviewed_files),
        "files": reviewed_files,
    }


code_review_tool = Tool(
    name="code_review",
    description=(
        "Run deterministic syntax, maintainability, and simple security "
        "checks on uploaded or pasted code."
    ),
    callback=review_code,
    knowledge_procedures=("code_review",),
)