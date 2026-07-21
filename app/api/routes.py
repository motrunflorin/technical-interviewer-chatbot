"""FastAPI routes for chat, sessions, files, knowledge, documents"""

from __future__ import annotations

from pathlib import Path
from typing import Annotated, Any

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse

from app.api.schemas import DocumentRequest, ImportSessionRequest
from app.chat.service import chat_service
from app.core.config import (
    AZURE_CACHED_INPUT_PRICE_PER_MILLION,
    AZURE_CHAT_MODEL,
    AZURE_EMBEDDING_MODEL,
    AZURE_INPUT_PRICE_PER_MILLION,
    AZURE_OUTPUT_PRICE_PER_MILLION,
    GENERATED_DIR,
    OLLAMA_CHAT_MODEL,
    OLLAMA_EMBEDDING_MODEL,
    OLLAMA_VISION_MODEL,
)


router = APIRouter(prefix="/api")


# public endpoints
@router.get("/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "models": {
            "azure_chat": AZURE_CHAT_MODEL,
            "local_chat": OLLAMA_CHAT_MODEL,
            "azure_embeddings": AZURE_EMBEDDING_MODEL,
            "local_embeddings": OLLAMA_EMBEDDING_MODEL,
            "vision": OLLAMA_VISION_MODEL,
        },
        "knowledge": chat_service.knowledge.stats(),
        "tools": chat_service.tools_info(),
    }


@router.get("/config/public")
def public_config() -> dict[str, Any]:
    return {
        "azure_pricing_per_million": {
            "input": AZURE_INPUT_PRICE_PER_MILLION,
            "cached_input": AZURE_CACHED_INPUT_PRICE_PER_MILLION,
            "output": AZURE_OUTPUT_PRICE_PER_MILLION,
        }
    }


@router.post("/sessions/new")
def new_session() -> dict[str, Any]:
    session_id = chat_service.new_session()
    return {
        "session_id": session_id,
        "session": chat_service.sessions.get(session_id),
    }


@router.get("/sessions")
def sessions() -> list[dict[str, Any]]:
    return chat_service.sessions.list_sessions()


@router.get("/sessions/{session_id}")
def session_detail(session_id: str) -> dict[str, Any]:
    try:
        return chat_service.session_detail(session_id)
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error


@router.post("/chat")
async def chat(
    message: Annotated[str, Form()] = "",
    session_id: Annotated[str, Form()] = "",
    files: Annotated[list[UploadFile] | None, File()] = None,
) -> dict[str, Any]:
    try:
        return await chat_service.chat(
            message,
            session_id or None,
            files or [],
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error
    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"The request could not be completed: {error}",
        ) from error


@router.get(
    "/sessions/{session_id}/attachments/{attachment_id}"
)
def download_attachment(
    session_id: str,
    attachment_id: int,
) -> FileResponse:
    try:
        path, attachment = chat_service.attachment_path(
            session_id,
            attachment_id,
        )
        
    except ValueError as error:
        raise HTTPException(status_code=404, detail=str(error)) from error

    return FileResponse(
        path,
        filename=str(attachment["original_name"]),
        media_type=str(attachment["content_type"]),
        content_disposition_type=(
            "inline" if attachment.get("is_image") else "attachment"
        ),
    )


@router.get("/dashboard/{session_id}")
def dashboard(session_id: str) -> dict[str, Any]:
    return chat_service.dashboard(session_id)


@router.delete("/sessions/{session_id}")
def clear_session(session_id: str) -> dict[str, str]:
    chat_service.clear_session(session_id)
    
    return {"status": "cleared"}


@router.get("/sessions/{session_id}/export")
def export_session(session_id: str) -> JSONResponse:
    return JSONResponse(
        chat_service.export_session(session_id),
        headers={
            "Content-Disposition": (
                f'attachment; filename="session-{session_id[:8]}.json"'
            )
        },
    )


@router.post("/sessions/import")
def import_session(request: ImportSessionRequest) -> dict[str, str]:
    return {
        "session_id": chat_service.import_session(
            request.model_dump()
        )
    }


@router.get("/knowledge")
def knowledge() -> dict[str, object]:
    return chat_service.knowledge.registry_view()


@router.post("/knowledge/reindex")
async def reindex() -> dict[str, int | str]:
    try:
        return await chat_service.knowledge.reindex()
    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error)) from error


@router.post("/documents/generate")
def generate_document(
    request: DocumentRequest,
) -> dict[str, object]:
    try:
        return chat_service.generate_document(
            request.session_id,
            request.title,
            request.document_type,
            request.source,
            request.message_id,
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@router.get("/documents/download/{session_id}/{file_name}")
def download_document(
    session_id: str,
    file_name: str,
) -> FileResponse:
    safe_session = Path(session_id).name
    safe_file = Path(file_name).name
    path = GENERATED_DIR / safe_session / safe_file

    if not path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Document not found.",
        )

    return FileResponse(
        path,
        filename=safe_file,
        media_type="application/octet-stream",
    )