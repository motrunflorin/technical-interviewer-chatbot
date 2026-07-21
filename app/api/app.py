"""FastAPI application + static frontend hosting"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import router
from app.chat.service import chat_service
from app.core.config import FRONTEND_DIR, ensure_directories
from app.core.logging import setup_logging


setup_logging()
ensure_directories()


# initialize chat service at app start
@asynccontextmanager
async def lifespan(_: FastAPI):
    await chat_service.initialize()
    yield


app = FastAPI(
    title="Technical Interviewer",
    lifespan=lifespan,
)
app.include_router(router)
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/favicon.ico", include_in_schema=False)
def favicon() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "favicon.svg", media_type="image/svg+xml")
