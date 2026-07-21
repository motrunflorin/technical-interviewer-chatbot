"""Command-line entry point for serving, reindexing and tests."""

from __future__ import annotations

import argparse
import asyncio
import subprocess
import sys

import uvicorn


# Keep the CLI entry point focused on a few simple actions.
def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Technical Interviewer")
    parser.add_argument("command", nargs="?", choices=("serve", "reindex", "test"), default="serve")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--reload", action="store_true")
    return parser.parse_args()


async def reindex() -> None:
    from app.core.logging import setup_logging
    from app.knowledge.service import KnowledgeService

    setup_logging()
    report = await KnowledgeService().initialize()
    print("Knowledge reindex report:")
    for key, value in report.items():
        print(f"  {key}: {value}")


def main() -> None:
    args = parse_args()
    if args.command == "reindex":
        asyncio.run(reindex())
        return
    if args.command == "test":
        raise SystemExit(subprocess.call([sys.executable, "-m", "pytest", "-q"]))
    uvicorn.run("app.api.app:app", host=args.host, port=args.port, reload=args.reload)


if __name__ == "__main__":
    main()
