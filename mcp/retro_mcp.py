"""MCP server for the retro session after a run: the Player's own notes (read-only) and a draft of
the cross-run knowledge base (read/write). No game tools.

Environment, set by `python -m arena retro`:
    ARENA_NOTES_DIR       the finished run's notes (read-only here)
    ARENA_KNOWLEDGE_DIR   the knowledge-base draft to edit
"""

import os
import re
from pathlib import Path
from typing import Any

from mcp.server.mcpserver import MCPServer

NOTES_DIR = Path(os.environ["ARENA_NOTES_DIR"])
KNOWLEDGE_DIR = Path(os.environ["ARENA_KNOWLEDGE_DIR"])
NAME = re.compile(r"^[A-Za-z0-9_-]{1,40}$")
ENTRY_MAX_BYTES = 20_000
TOTAL_MAX_BYTES = 80_000

mcp = MCPServer(
    name="retro",
    instructions="Retro after a GregTech Arena run: read your run notes, then curate the knowledge base "
                 "that future runs will read.",
)


def _path(base: Path, name: str) -> Path:
    name = name.removesuffix(".md")
    if not NAME.match(name):
        raise ValueError("names: 1-40 chars of letters, digits, '_' or '-'")
    return base / f"{name}.md"


def _listing(base: Path) -> list[dict[str, Any]]:
    return [{"name": p.stem, "bytes": p.stat().st_size} for p in sorted(base.glob("*.md"))
            if p.name.lower() != "readme.md"]


@mcp.tool()
async def notes_list() -> dict[str, Any]:
    """Your notes from the run that just ended."""
    return {"ok": True, "notes": _listing(NOTES_DIR)}


@mcp.tool()
async def notes_read(name: str) -> dict[str, Any]:
    """Read one of your run notes."""
    try:
        p = _path(NOTES_DIR, name)
    except ValueError as e:
        return {"ok": False, "error": str(e)}
    if not p.exists():
        return {"ok": False, "error": f"no note '{name}'"}
    return {"ok": True, "name": p.stem, "content": p.read_text(encoding="utf-8")}


@mcp.tool()
async def knowledge_list() -> dict[str, Any]:
    """The knowledge base as it stands (what earlier runs left), with sizes."""
    return {"ok": True, "entries": _listing(KNOWLEDGE_DIR),
            "limits": {"entry_bytes": ENTRY_MAX_BYTES, "total_bytes": TOTAL_MAX_BYTES}}


@mcp.tool()
async def knowledge_read(name: str) -> dict[str, Any]:
    """Read one knowledge-base entry."""
    try:
        p = _path(KNOWLEDGE_DIR, name)
    except ValueError as e:
        return {"ok": False, "error": str(e)}
    if not p.exists():
        return {"ok": False, "error": f"no entry '{name}'"}
    return {"ok": True, "name": p.stem, "content": p.read_text(encoding="utf-8")}


@mcp.tool()
async def knowledge_write(name: str, content: str) -> dict[str, Any]:
    """Replace a knowledge-base entry (empty content deletes it). One topic per entry.

    Limits: 20 KB per entry, 80 KB in total — future Players read this at the start of every episode.
    """
    try:
        p = _path(KNOWLEDGE_DIR, name)
    except ValueError as e:
        return {"ok": False, "error": str(e)}
    if not content:
        p.unlink(missing_ok=True)
        return {"ok": True, "deleted": p.stem}
    size = len(content.encode("utf-8"))
    others = sum(e["bytes"] for e in _listing(KNOWLEDGE_DIR) if e["name"] != p.stem)
    if size > ENTRY_MAX_BYTES or others + size > TOTAL_MAX_BYTES:
        return {"ok": False, "error": f"too large (entry {size} B, total {others + size} B); condense"}
    p.write_text(content, encoding="utf-8")
    return {"ok": True, "name": p.stem, "bytes": size}


if __name__ == "__main__":
    mcp.run()
