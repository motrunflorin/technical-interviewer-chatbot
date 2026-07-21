#!/usr/bin/env bash
set -Eeuo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

HOST="127.0.0.1"
PORT="8000"

echo
echo "======================================"
echo " Technical Interviewer"
echo "======================================"
echo

########################################
# Virtual environment
########################################

if [ ! -d ".venv" ]; then
    echo "[ERROR] Run ./scripts/create_env_linux.sh first."
    exit 1
fi

if [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
elif [ -f ".venv/Scripts/activate" ]; then
    source .venv/Scripts/activate
else
    echo "[ERROR] Could not activate the virtual environment."
    exit 1
fi

########################################
# Models from config.py
########################################

CHAT_MODEL="$(
    python -c \
        'from app.core.config import OLLAMA_CHAT_MODEL; print(OLLAMA_CHAT_MODEL)'
)"

EMBEDDING_MODEL="$(
    python -c \
        'from app.core.config import OLLAMA_EMBEDDING_MODEL; print(OLLAMA_EMBEDDING_MODEL)'
)"

VISION_MODEL="$(
    python -c \
        'from app.core.config import OLLAMA_VISION_MODEL; print(OLLAMA_VISION_MODEL)'
)"

########################################
# Ollama
########################################

if ! command -v ollama >/dev/null 2>&1; then
    echo "[ERROR] Ollama is not installed."
    exit 1
fi

if ! curl -fsS \
    "http://127.0.0.1:11434/api/tags" \
    >/dev/null 2>&1
then
    echo "[ollama] Starting Ollama..."
    nohup ollama serve > .ollama.log 2>&1 &

    READY=false

    for _ in {1..30}; do
        if curl -fsS \
            "http://127.0.0.1:11434/api/tags" \
            >/dev/null 2>&1
        then
            READY=true
            break
        fi

        sleep 1
    done

    if [ "$READY" = false ]; then
        echo "[ERROR] Ollama did not start. Check .ollama.log."
        exit 1
    fi
fi

ensure_model() {
    local model="$1"

    if ollama list |
        awk 'NR > 1 {print $1}' |
        grep -Fxq "$model"
    then
        echo "[ollama] $model already installed."
    else
        echo "[ollama] Pulling $model..."
        ollama pull "$model"
    fi
}

ensure_model "$CHAT_MODEL"
ensure_model "$EMBEDDING_MODEL"
ensure_model "$VISION_MODEL"

########################################
# Project folders
########################################

mkdir -p .cache uploads logs generated_documents

########################################
# Knowledge reindex
########################################

echo
echo "[knowledge] Incremental reindex..."

if ! python main.py reindex; then
    echo "[warning] Reindex failed."
    echo "[warning] Chat will start without semantic retrieval."
fi

########################################
# Stop anything already using the port
########################################

stop_port() {
    local port="$1"
    local pids=""

    echo
    echo "[server] Checking port $port..."

    # Linux and macOS.
    if command -v lsof >/dev/null 2>&1; then
        pids="$(lsof -tiTCP:"$port" -sTCP:LISTEN 2>/dev/null || true)"

        if [ -n "$pids" ]; then
            echo "[server] Stopping process(es) on port $port: $pids"
            kill -TERM $pids 2>/dev/null || true
            sleep 1

            pids="$(lsof -tiTCP:"$port" -sTCP:LISTEN 2>/dev/null || true)"
            if [ -n "$pids" ]; then
                kill -KILL $pids 2>/dev/null || true
            fi
        fi

    elif command -v fuser >/dev/null 2>&1; then
        if fuser "${port}/tcp" >/dev/null 2>&1; then
            echo "[server] Stopping process on port $port..."
            fuser -k "${port}/tcp" >/dev/null 2>&1 || true
        fi

    # Git Bash / MSYS2 on Windows.
    elif command -v powershell.exe >/dev/null 2>&1; then
        powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "
            \$connections = Get-NetTCPConnection \
                -LocalPort $port \
                -State Listen \
                -ErrorAction SilentlyContinue;

            \$processIds = \$connections |
                Select-Object -ExpandProperty OwningProcess -Unique;

            foreach (\$processId in \$processIds) {
                Write-Host \
                    '[server] Stopping Windows process' \
                    \$processId \
                    'on port $port';

                Stop-Process \
                    -Id \$processId \
                    -Force \
                    -ErrorAction SilentlyContinue;
            }
        " || true
    else
        echo "[warning] Could not automatically inspect port $port."
        echo "[warning] Install lsof/fuser or use the Windows PowerShell script."
    fi

    # Wait briefly for the operating system to release the port.
    for _ in {1..10}; do
        if command -v lsof >/dev/null 2>&1; then
            if ! lsof -iTCP:"$port" -sTCP:LISTEN >/dev/null 2>&1; then
                echo "[server] Port $port is free."
                return
            fi
        elif command -v powershell.exe >/dev/null 2>&1; then
            if powershell.exe -NoProfile -Command "
                if (
                    Get-NetTCPConnection \
                        -LocalPort $port \
                        -State Listen \
                        -ErrorAction SilentlyContinue
                ) {
                    exit 1
                }

                exit 0
            "
            then
                echo "[server] Port $port is free."
                return
            fi
        else
            return
        fi

        sleep 1
    done

    echo "[ERROR] Port $port is still in use."
    exit 1
}

stop_port "$PORT"

########################################
# Open browser
########################################

(
    sleep 2

    if command -v xdg-open >/dev/null 2>&1; then
        xdg-open \
            "http://${HOST}:${PORT}" \
            >/dev/null 2>&1 || true

    elif command -v open >/dev/null 2>&1; then
        open \
            "http://${HOST}:${PORT}" \
            >/dev/null 2>&1 || true

    elif command -v cmd.exe >/dev/null 2>&1; then
        cmd.exe /c start \
            "http://${HOST}:${PORT}" \
            >/dev/null 2>&1 || true
    fi
) &

########################################
# Start application
########################################

echo
echo "Server running at http://${HOST}:${PORT}"
echo "Press CTRL+C to stop."
echo

python main.py serve \
    --host "$HOST" \
    --port "$PORT"