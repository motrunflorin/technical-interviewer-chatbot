#!/usr/bin/env bash
set -Eeuo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PROJECT_DIR"

echo
echo "======================================"
echo " Technical Interviewer - Environment"
echo "======================================"
echo

if command -v python3 >/dev/null 2>&1; then
    PYTHON_COMMAND="python3"
elif command -v python >/dev/null 2>&1; then
    PYTHON_COMMAND="python"
else
    echo "[ERROR] Python is not installed or not available in PATH."
    exit 1
fi

if [ ! -d ".venv" ]; then
    echo "[setup] Creating virtual environment..."
    "$PYTHON_COMMAND" -m venv .venv
else
    echo "[setup] Virtual environment already exists."
fi

if [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
elif [ -f ".venv/Scripts/activate" ]; then
    source .venv/Scripts/activate
else
    echo "[ERROR] Could not activate the virtual environment."
    exit 1
fi

MARKER_FILE=".venv/.requirements-installed"
if [ ! -f "$MARKER_FILE" ] || [ requirements.txt -nt "$MARKER_FILE" ]; then
    echo "[setup] Installing dependencies..."
    python -m pip install --upgrade pip
    python -m pip install -r requirements.txt
    touch "$MARKER_FILE"
else
    echo "[setup] Requirements are already installed."
fi

mkdir -p .cache uploads logs generated_documents

echo
echo "Environment ready. Start with: ./scripts/run_linux.sh"
echo
