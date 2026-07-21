"""Persistent cross-session memory models"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MemoryEntry:
    session_id: str
    title: str
    summary: str
    updated_at: str
