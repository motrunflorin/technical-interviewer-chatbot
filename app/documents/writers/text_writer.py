"""Markdown, text, and JSON"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class TextWriter:
    def write_content(
        self,
        path: Path,
        title: str,
        content: str,
        kind: str,
    ) -> None:
        if kind == "json":
            payload = {"title": title, "content": content}
            
            path.write_text(
                json.dumps(
                    payload,
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
            
        elif kind == "md":
            path.write_text(
                f"# {title}\n\n{content.strip()}\n",
                encoding="utf-8",
            )
            
        else:
            path.write_text(
                f"{title}\n\n{content.strip()}\n",
                encoding="utf-8",
            )

    def write_session(
        self,
        path: Path,
        title: str,
        messages: list[dict[str, Any]],
        kind: str,
    ) -> None:
        if kind == "json":
            path.write_text(
                json.dumps(
                    {"title": title, "messages": messages},
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
            
            return

        lines = (
            [f"# {title}", ""]
            if kind == "md"
            else [title, "=" * len(title), ""]
        )

        for message in messages:
            role = str(
                message.get("role") or "unknown"
            ).title()
            
            lines.extend(
                [f"## {role}" if kind == "md" else role.upper(), ""]
            )
            
            lines.extend([
                str(message.get("content") or ""),
                "",
            ])

            for attachment in message.get("attachments") or []:
                if kind == "md":
                    lines.append(
                        f"- Attachment: [{attachment.get('original_name')}]"
                        f"({attachment.get('download_url')})"
                    )
                    
                else:
                    lines.append(
                        f"ATTACHMENT: {attachment.get('original_name')} "
                        f"({attachment.get('content_type')})"
                    )
                    
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")