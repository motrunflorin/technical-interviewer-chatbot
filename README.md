# Technical Interviewer

Chatbot for technical interviews, document/image analysis,
semantic retrieval, deterministic tools, persistent sessions 
and with a live dashboard.

## Main features

- Azure `gpt-5-mini` chat with automatic `qwen3:8b` fallback.
- Azure `text-embedding-3-small` embeddings with `qwen3-embedding:8b` fallback.
- Local image understanding with `qwen2.5vl:7b`.

- technical facts/procedures are retrieved on demand.
- Chunk overlap, embedding cache, incremental reindex and retrieval thresholds.
- PDF, DOCX, text, source-code and image uploads.
- Multiple persistent interview sessions: create, switch back, and continue each conversation independently.
- Compact cross-session memory provides continuity between interviews.
- Live dashboard with per-turn input/output/total tokens, cost, tools, retrieval,
  embedding provider, model rationale and processing trace.
- Console and JSONL logging.
- DOCX/PDF/Markdown/text conversation reports.

### Local models needed

```bash
ollama pull qwen3:8b 
ollama pull qwen2.5vl:7b
ollama pull qwen3-embedding:8b
```

## Configuration

Only the API key belongs in `.env`:

```env
AZURE_API_KEY="your key"
```

Edit the Azure resource endpoint in `app/core/config.py`:

```python
AZURE_ENDPOINT = "your endpoint"
```

The Azure values must match the deployment names in `app/core/config.py`:

```python
AZURE_CHAT_MODEL = "gpt-5-mini"
AZURE_EMBEDDING_MODEL = "text-embedding-3-small"
```

## Knowledge reindexing

Reindex the knowledge base after adding, removing or modifying files from (it is done automatically with ./run_linux.sh || ./run_windows.ps1):

```text
knowledge/prompts/
knowledge/facts/
knowledge/procedures/
```

You should also reindex after changing:

- a `registry.json` file;
- the embedding model;
- chunk size or chunk overlap;
- embedding or retrieval configuration.

### Linux/macOS

```bash
python main.py reindex
```

### Windows PowerShell

```powershell
.\.venv\Scripts\python.exe main.py reindex
```

The reindex process:

1. reads the knowledge registries;
2. loads the Markdown documents;
3. splits the documents into overlapping chunks;
4. generates embeddings for new or modified chunks;
5. reuses cached embeddings for unchanged chunks;
6. removes outdated chunks from deleted or modified documents.

The application startup scripts also run reindexing automatically before starting the server.

## Linux/macOS

```bash
chmod +x scripts/create_env.sh scripts/run_app.sh
./scripts/create_env.sh
./scripts/run_app.sh
```

## Windows PowerShell

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\scripts\create_env.ps1
.\scripts\run_app.ps1
```

## Tests

```bash
python main.py test
```

## Keyboard shortcuts

- Enter: send
- Shift+Enter: newline
- Ctrl/Cmd+K: focus message box
- Ctrl/Cmd+N: new interview
- Click any item under **Interviews** to reopen and continue that saved session
- Escape: close knowledge modal