"""Persistent dashboard metrics; stored as JSON in SQLite"""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.core.config import RUNTIME_DB_PATH
from app.metrics.models import TurnMetric


class MetricsStore:
    def __init__(self, path: Path = RUNTIME_DB_PATH) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def add_turn(self, metric: TurnMetric) -> None:
        payload = metric.to_dict()
        
        with sqlite3.connect(self.path) as connection:
            connection.execute(
                "INSERT OR REPLACE INTO turns (turn_id, session_id, created_at, payload_json) VALUES (?, ?, ?, ?)",
                (metric.turn_id, metric.session_id, metric.created_at, json.dumps(payload)),
            )
            connection.commit()
            
        self.add_event(
            metric.session_id,
            "turn_completed",
            f"{metric.provider}/{metric.model}: {metric.usage.get('total_tokens', 0)} tokens",
        )

    def add_event(self, session_id: str, event_type: str, message: str) -> None:
        now = datetime.now(timezone.utc).isoformat()
        
        with sqlite3.connect(self.path) as connection:
            connection.execute(
                "INSERT INTO events (session_id, created_at, event_type, message) VALUES (?, ?, ?, ?)",
                (session_id, now, event_type, message),
            )
            connection.commit()

    def dashboard(self, session_id: str) -> dict[str, Any]:
        turns = self._turns(session_id)
        
        with sqlite3.connect(self.path) as connection:
            events = connection.execute(
                "SELECT created_at, event_type, message FROM events WHERE session_id = ? ORDER BY id DESC LIMIT 100",
                (session_id,),
            ).fetchall()

        total_input = sum(int(turn["usage"].get("input_tokens", 0)) for turn in turns)
        total_output = sum(int(turn["usage"].get("output_tokens", 0)) for turn in turns)
        total_cost = sum(float(turn["usage"].get("estimated_cost_usd", 0)) for turn in turns)
        total_latency = sum(float(turn.get("latency_ms", 0)) for turn in turns)
        
        return {
            "summary": {
                "turns": len(turns),
                "input_tokens": total_input,
                "output_tokens": total_output,
                "total_tokens": total_input + total_output,
                "estimated_cost_usd": total_cost,
                "average_latency_ms": total_latency / len(turns) if turns else 0.0,
                "tool_calls": sum(len(turn.get("tools", [])) for turn in turns),
                "retrieved_chunks": sum(len(turn.get("retrieval", [])) for turn in turns),
                "uploaded_files": len({
                    file.get("file_path")
                    for turn in turns
                    for file in turn.get("files", [])
                    if file.get("file_path")
                }),
                "fallback_turns": sum(bool(turn.get("fallback_used")) for turn in turns),
            },
            "turns": list(reversed(turns[-20:])),
            "events": [
                {"created_at": row[0], "event_type": row[1], "message": row[2]}
                for row in events
            ],
        }

    def clear(self, session_id: str) -> None:
        with sqlite3.connect(self.path) as connection:
            connection.execute("DELETE FROM turns WHERE session_id = ?", (session_id,))
            connection.execute("DELETE FROM events WHERE session_id = ?", (session_id,))
            connection.commit()

    def _turns(self, session_id: str) -> list[dict[str, Any]]:
        with sqlite3.connect(self.path) as connection:
            rows = connection.execute(
                "SELECT payload_json FROM turns WHERE session_id = ? ORDER BY created_at",
                (session_id,),
            ).fetchall()
            
        return [json.loads(row[0]) for row in rows]

    def _initialize(self) -> None:
        with sqlite3.connect(self.path) as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS turns (
                    turn_id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    payload_json TEXT NOT NULL
                )
                """
            )
            
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    message TEXT NOT NULL
                )
                """
            )
            connection.commit()



metrics_store = MetricsStore()
