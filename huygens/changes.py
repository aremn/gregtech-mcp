"""The changelog of the Player's tools (`player/CHANGES.md`), told to the Player once at the start of a session.

The Developer adds an entry after changing the tools: a `## <id>` heading (ids in order, e.g. "2026-09-30a") and
bullet lines saying, in the Player's terms, what was added, removed or behaves differently. Nothing about how the
arena works inside. A session is told the entries after the last one its previous session saw (run.json
`changes_seen`); a brand-new run starts from the tools as they are and is told nothing.
"""

from __future__ import annotations

import re
from pathlib import Path

HEADING = re.compile(r"^##\s+(\S+)\s*$")


def parse(path: Path) -> list[tuple[str, str]]:
    """[(id, text)] in file order; text without the heading."""
    if not path.exists():
        return []
    entries: list[tuple[str, list[str]]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        m = HEADING.match(line)
        if m:
            entries.append((m.group(1), []))
        elif entries:
            entries[-1][1].append(line)
    return [(i, "\n".join(lines).strip()) for i, lines in entries if "\n".join(lines).strip()]


def render(entries: list[tuple[str, str]], since: str) -> str:
    ids = [i for i, _ in entries]
    new = entries[ids.index(since) + 1:] if since in ids else entries
    if not new:
        return ""
    return ("# Changes to your tools since your last session\n"
            "Check the tool list for the details of each. Skills and facts in your memory written before these changes "
            "may describe the old way.\n\n" + "\n".join(text for _, text in new))
