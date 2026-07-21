"""Console and JSONL logging"""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone

from app.core.config import LOG_DIR, LOG_LEVEL, ensure_directories


class JsonLineFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "time": datetime.now(timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        
        event_data = getattr(record, "event_data", None)
        
        if isinstance(event_data, dict):
            payload.update(event_data)
            
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
            
        return json.dumps(payload, ensure_ascii=False, default=str)


def setup_logging() -> None:
    ensure_directories()
    root = logging.getLogger()
    
    if root.handlers:
        return

    root.setLevel(LOG_LEVEL)

    console = logging.StreamHandler()
    console.setFormatter(logging.Formatter("%(levelname)s | %(name)s | %(message)s"))
    root.addHandler(console)

    file_handler = logging.FileHandler(LOG_DIR / "app.jsonl", encoding="utf-8")
    file_handler.setFormatter(JsonLineFormatter())
    root.addHandler(file_handler)
