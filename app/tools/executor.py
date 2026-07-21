"""Parallel execution for selected deterministic tools."""

from __future__ import annotations

import asyncio
import inspect
import time
from typing import Any

from app.tools.base import SelectedTool, Tool, ToolContext
from app.tools.registry import get_tool


class ToolExecutor:
    """Execute independent tools concurrently with timeouts."""

    def __init__(self, timeout_seconds: float = 30.0) -> None:
        self.timeout_seconds = max(1.0, timeout_seconds)

    async def execute_many(
        self,
        selected: list[SelectedTool],
        context: ToolContext,
    ) -> list[dict[str, Any]]:
        """Execute all selected tools while preserving their order."""

        if not selected:
            return []

        # Run the selected tools concurrently to keep the turn responsive.
        tasks = [self._execute(item, context) for item in selected]
        return await asyncio.gather(*tasks)

    async def _execute(
        self,
        selected: SelectedTool,
        context: ToolContext,
    ) -> dict[str, Any]:
        tool = get_tool(selected.name)

        if tool is None:
            return {
                "name": selected.name,
                "success": False,
                "duration_ms": 0.0,
                "selection_reason": selected.reason,
                "knowledge_procedures": [],
                "output": {},
                "error": "Tool is not registered.",
            }

        started = time.perf_counter()

        try:
            result = await asyncio.wait_for(
                self._call_tool(tool, context),
                timeout=self.timeout_seconds,
            )
            output = result if isinstance(result, dict) else {"result": result}
            success = output.get("success", True) is not False
            error_message = None if success else str(
                output.get("error", "Tool reported failure.")
            )
        except asyncio.TimeoutError:
            success = False
            error_message = f"Tool exceeded the {self.timeout_seconds:.0f}s timeout."
            output = {"success": False, "error": error_message}
        except Exception as error:
            success = False
            error_message = str(error)
            output = {"success": False, "error": error_message}

        return {
            "name": tool.name,
            "success": success,
            "duration_ms": (time.perf_counter() - started) * 1000,
            "selection_reason": selected.reason,
            "knowledge_procedures": list(tool.knowledge_procedures),
            "output": output,
            "error": error_message,
        }

    async def _call_tool(self, tool: Tool, context: ToolContext) -> Any:
        if inspect.iscoroutinefunction(tool.callback):
            return await tool.callback(context)

        return await asyncio.to_thread(tool.execute, context)


tool_executor = ToolExecutor()