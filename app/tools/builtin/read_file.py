"""Return already extracted uploaded-file content and metadata"""

from __future__ import annotations

from typing import Any

from app.tools.base import Tool, ToolContext


MAX_PREVIEW_CHARACTERS = 5_000


def read_files(context: ToolContext) -> dict[str, Any]:
    files: list[dict[str, Any]] = []

    for item in context.files:
        public = item.to_public_dict()
        content = str(item.content or "")
        public["content_preview"] = content[:MAX_PREVIEW_CHARACTERS]
        public["content_character_count"] = len(content)
        public["content_truncated"] = len(content) > MAX_PREVIEW_CHARACTERS
        files.append(public)

    return {
        "success": True,
        "task": "analyze_uploaded_files",
        "file_count": len(files),
        "files": files,
    }


read_file_tool = Tool(
    name="read_file",
    description=(
        "Return bounded extracted text and metadata from uploaded documents, "
        "code files, or vision-processed images."
    ),
    callback=read_files,
    knowledge_procedures=("file_analysis",),
)