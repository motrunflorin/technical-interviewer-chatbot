"""One-turn chat orchestration"""

from __future__ import annotations

import logging
import time
from typing import Any
from uuid import uuid4

from app.chat.attachments import attachment_payloads
from app.chat.context_builder import build_tool_context, extract_used_questions
from app.chat.prompt_builder import assemble_system_prompt, build_user_content
from app.chat.vision_service import analyze_images
from app.llm.token_counter import token_counter
from app.metrics.console import print_turn
from app.metrics.models import TurnMetric
from app.metrics.store import metrics_store
from app.tools.executor import tool_executor
from app.tools.knowledge_bridge import required_procedure_ids
from app.tools.selector import tool_selector


LOGGER = logging.getLogger(__name__)


class ChatOrchestrator:
    """Coordination of files, memory, tools, retrieval, model and persistence."""

    def __init__(
        self,
        *,
        sessions: Any,
        memory: Any,
        knowledge: Any,
        files: Any,
        llm: Any,
    ) -> None:
        self.sessions = sessions
        self.memory = memory
        self.knowledge = knowledge
        self.files = files
        self.llm = llm

    async def chat(
        self,
        message: str,
        session_id: str | None,
        uploads: list[Any],
    ) -> dict[str, Any]:
        clean_message = message.strip()

        if not clean_message and not uploads:
            raise ValueError("A message or at least one file is required.")

        # keep track of current session and turn
        # before processing anything else
        session_key = self.sessions.ensure(session_id)
        turn_id = uuid4().hex[:12]
        started = time.perf_counter()
        trace: list[dict[str, Any]] = []

        processed_files = await self.files.process_many(
            uploads,
            session_key,
        )
        
        persisted_attachments = attachment_payloads(processed_files)

        if processed_files:
            trace.append({
                "step": "files",
                "detail": f"Stored and extracted {len(processed_files)} file(s).",
            })

        vision_text = await analyze_images(
            llm=self.llm,
            processed_files=processed_files,
            message=clean_message,
            trace=trace,
        )

        session_summary, history = self.sessions.context(session_key)
        memories = self.memory.recent_context(session_key)

        trace.append({
            "step": "memory",
            "detail": (
                f"Loaded {len(history)} recent message(s), a compressed "
                f"session summary, and {len(memories)} previous-session "
                "summary or summaries."
            ),
        })

        tool_context = build_tool_context(
            message=clean_message,
            processed_files=processed_files,
            session_id=session_key,
            session_summary=session_summary,
            history=history,
            memories=memories,
            used_questions=extract_used_questions(history),
        )
        
        selected = tool_selector.select(tool_context)
        
        trace.append({
            "step": "tool_selection",
            "detail": (
                ", ".join(
                    f"{item.name}: {item.reason}"
                    for item in selected
                )
                if selected else "No deterministic tool was needed."
            ),
        })

        tool_runs = await tool_executor.execute_many(
            selected,
            tool_context,
        )
        
        procedure_ids = required_procedure_ids(tool_runs)
        
        required_procedures = self.knowledge.documents_by_ids(
            "procedures",
            procedure_ids,
        )

        if required_procedures:
            trace.append({
                "step": "tool_procedures",
                "detail": (
                    "Loaded procedure documents: "
                    + ", ".join(
                        document.document_id
                        for document in required_procedures
                    )
                ),
            })

        retrieval_query = self._retrieval_query(
            clean_message,
            processed_files,
        )
        
        hits, embedding_info = await self._retrieve(
            retrieval_query,
            trace,
        )

        system_prompt = assemble_system_prompt(
            self.knowledge.base_prompt(),
            session_summary,
            memories,
            hits,
            tool_runs,
            required_procedures,
            vision_text,
        )
        
        user_content = build_user_content(
            clean_message,
            [file.stored.original_name for file in processed_files],
        )
        
        messages = [
            {"role": "system", "content": system_prompt},
            *history,
            {"role": "user", "content": user_content},
        ]

        trace.append({
            "step": "prompt_assembly",
            "detail": (
                f"System prompt={len(system_prompt)} characters; "
                f"history={len(history)} messages; "
                f"estimated input={token_counter.count_messages(messages)} tokens."
            ),
        })

        reply = await self.llm.complete(messages)
        
        trace.append({
            "step": "model",
            "detail": (
                f"Used {reply.provider}/{reply.model}; "
                f"fallback={reply.fallback_used}."
            ),
        })

        user_message_id = self.sessions.add_message(
            session_key,
            "user",
            user_content,
            attachments=persisted_attachments,
        )
        
        assistant_message_id = self.sessions.add_message(
            session_key,
            "assistant",
            reply.answer,
        )

        self.sessions.compact(session_key)
        title = self.sessions.set_title_from_message(
            session_key,
            clean_message,
        )
        
        self.memory.update(
            session_key,
            title,
            user_content,
            reply.answer,
        )

        metric = TurnMetric(
            turn_id=turn_id,
            session_id=session_key,
            question=clean_message or "[files only]",
            answer=reply.answer,
            provider=reply.provider,
            model=reply.model,
            usage=reply.usage.to_dict(),
            latency_ms=(time.perf_counter() - started) * 1000,
            model_rationale=reply.rationale,
            trace=trace,
            tools=tool_runs,
            retrieval=[hit.to_dict() for hit in hits],
            files=[file.to_public_dict() for file in processed_files],
            embedding=embedding_info,
            memory_count=len(memories),
            fallback_used=reply.fallback_used,
            fallback_reason=reply.fallback_reason,
        )
        
        metrics_store.add_turn(metric)
        print_turn(metric)

        user_message = (
            self.sessions.message(session_key, user_message_id)
            if user_message_id else None
        )

        return {
            "reply": reply.answer,
            "session_id": session_key,
            "user_message_id": user_message_id,
            "assistant_message_id": assistant_message_id,
            "attachments": (
                user_message.get("attachments", [])
                if user_message else []
            ),
            "turn": metric.to_dict(),
        }

    async def _retrieve(
        self,
        query: str,
        trace: list[dict[str, Any]],
    ):
        try:
            hits, info = await self.knowledge.search(query)
            trace.append({
                "step": "retrieval",
                "detail": (
                    f"Retrieved {len(hits)} chunk(s) with "
                    f"{info.get('provider')}/{info.get('model')}; "
                    f"cache_hit={info.get('query_cache_hit')}."
                ),
            })
            
            return hits, info
        
        except Exception as error:
            LOGGER.warning("Retrieval failed: %s", error)
            trace.append({
                "step": "retrieval_error",
                "detail": str(error),
            })
            
            return [], {
                "provider": self.knowledge.active_provider,
                "model": self.knowledge.active_model,
                "query_cache_hit": False,
                "fallback_used": False,
                "fallback_reason": str(error),
            }

    @staticmethod
    def _retrieval_query(
        message: str,
        processed_files: list[Any],
    ) -> str:
        parts = [message]
        parts.extend(
            file.content[:1000]
            for file in processed_files
            if file.content
        )
        
        return "\n".join(part for part in parts if part).strip()