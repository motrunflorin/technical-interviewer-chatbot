"""Central configuration 
Only the Azure API key is read from ``.env``"""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")

# Runtime folders
KNOWLEDGE_DIR = PROJECT_ROOT / "knowledge"
FRONTEND_DIR = PROJECT_ROOT / "frontend"
UPLOAD_DIR = PROJECT_ROOT / "uploads"
CACHE_DIR = PROJECT_ROOT / ".cache"
LOG_DIR = PROJECT_ROOT / "logs"
GENERATED_DIR = PROJECT_ROOT / "generated_documents"
RUNTIME_DB_PATH = CACHE_DIR / "runtime.sqlite3"
KNOWLEDGE_DB_PATH = CACHE_DIR / "knowledge.sqlite3"

# Azure OpenAI
AZURE_ENDPOINT = "doesn't exist" # Replace with your Azure endpoint
AZURE_API_KEY = os.getenv("AZURE_API_KEY", "").strip()
AZURE_CHAT_MODEL = "gpt-5-mini"
AZURE_EMBEDDING_MODEL = "text-embedding-3-small"
AZURE_BASE_URL = f"{AZURE_ENDPOINT.rstrip('/')}"

PREFER_AZURE_CHAT = True
PREFER_AZURE_EMBEDDINGS = True
ENABLE_LOCAL_CHAT_FALLBACK = True
ENABLE_LOCAL_EMBEDDING_FALLBACK = True

# Estimated prices per one million tokens.
AZURE_INPUT_PRICE_PER_MILLION = 0.25
AZURE_CACHED_INPUT_PRICE_PER_MILLION = 0.025
AZURE_OUTPUT_PRICE_PER_MILLION = 2.00
LOCAL_INPUT_PRICE_PER_MILLION = 0.0
LOCAL_OUTPUT_PRICE_PER_MILLION = 0.0

# Ollama
OLLAMA_BASE_URL = "http://127.0.0.1:11434"
OLLAMA_CHAT_MODEL = "qwen3:8b"
OLLAMA_EMBEDDING_MODEL = "qwen3-embedding:8b"
OLLAMA_VISION_MODEL = "qwen2.5vl:7b"
OLLAMA_CHAT_ENDPOINT = f"{OLLAMA_BASE_URL}/api/chat"
OLLAMA_EMBEDDING_ENDPOINT = f"{OLLAMA_BASE_URL}/api/embed"
OLLAMA_TAGS_ENDPOINT = f"{OLLAMA_BASE_URL}/api/tags"

# Request limits
AZURE_TIMEOUT_SECONDS = None
EMBEDDING_TIMEOUT_SECONDS = None
OLLAMA_CONNECT_TIMEOUT_SECONDS = None
OLLAMA_WRITE_TIMEOUT_SECONDS = None

# Retrieval and prompt limits
CHUNK_SIZE_WORDS = 150
CHUNK_OVERLAP_WORDS = 25
EMBEDDING_BATCH_SIZE = 12
RETRIEVAL_TOP_K = 5
RETRIEVAL_MIN_SCORE = 0.28
MAX_RETRIEVED_CHARS = 7_000
MAX_TOOL_CONTEXT_CHARS = 5_000
MAX_FILE_CONTEXT_CHARS = 12_000
MAX_MEMORY_CONTEXT_CHARS = 5_000
MAX_SESSION_SUMMARY_CHARS = 4_000
MAX_HISTORY_MESSAGES = 14
MAX_OUTPUT_TOKENS = 1_500

# Cross-session memory
MEMORY_SESSION_LIMIT = 4
MEMORY_TURN_LIMIT_PER_SESSION = 5

# Uploads
MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_FILES_PER_TURN = 5
SUPPORTED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
SUPPORTED_TEXT_EXTENSIONS = {
    ".txt", ".md", ".json", ".csv", ".py", ".js", ".ts", ".java",
    ".c", ".cpp", ".h", ".hpp", ".sql", ".html", ".css", ".yaml", ".yml",
}

SUPPORTED_DOCUMENT_EXTENSIONS = {".pdf", ".docx"} | SUPPORTED_TEXT_EXTENSIONS
SUPPORTED_UPLOAD_EXTENSIONS = SUPPORTED_DOCUMENT_EXTENSIONS | SUPPORTED_IMAGE_EXTENSIONS

LOG_LEVEL = "INFO"

def azure_is_configured() -> bool:
    """Return ifAzure endpoint and key are usable"""

    return bool(
        AZURE_API_KEY
        and AZURE_ENDPOINT
        and "doesn't exist" not in AZURE_ENDPOINT
    )


def ensure_directories() -> None:
    """Create runtime folders"""

    for directory in (
        UPLOAD_DIR,
        CACHE_DIR,
        LOG_DIR,
        GENERATED_DIR,
    ):
        directory.mkdir(parents=True, exist_ok=True)
