"""Evidence: every tool call the Player made in a run (and the sessions before it), with what came back.

The curator checks memory against this: only what the Player itself saw, never the Referee's data.
A call is referred to as "<run>#<episode>.<call>", e.g. "short-24h-1-6#31.45".
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

from .store import words

RESULT_KEEP = 4000
# The Player's own memory is not evidence of anything: checking notes against notes goes in circles.
NOT_EVIDENCE = ("notes_", "memory_", "fact_", "skill_", "now_set", "journal_", "place_note", "project_", "knowledge_")


@dataclass
class Call:
    ref: str
    tool: str
    args: str
    result: str
    said: str  # the Player's text just before the call
    words: frozenset


def chain(run_dir: Path) -> list[Path]:
    """The run and the campaign sessions it continues, oldest first."""
    out, seen = [], set()
    d = Path(run_dir)
    while d.exists() and d not in seen:
        seen.add(d)
        out.append(d)
        try:
            meta = json.loads((d / "run.json").read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            break
        prev = (meta.get("continues") or {}).get("run")
        if not prev:
            break
        d = d.parent / prev
    return out[::-1]


def _text(content) -> str:
    if isinstance(content, list):
        return " ".join(str(c.get("text", "")) for c in content if isinstance(c, dict))
    return str(content or "")


def load(runs: list[Path]) -> list[Call]:
    calls: list[Call] = []
    for run in runs:
        for f in sorted((run / "episodes").glob("ep-*.jsonl")):
            m = re.match(r"ep-(\d+)", f.name)
            ep = int(m.group(1)) if m else 0
            uses: dict[str, tuple[int, str, str, str]] = {}
            said, n = "", 0
            for raw in f.read_text(encoding="utf-8", errors="replace").splitlines():
                try:
                    event = json.loads(raw)
                except json.JSONDecodeError:
                    continue
                content = (event.get("message") or {}).get("content")
                if not isinstance(content, list):
                    continue
                for block in content:
                    kind = block.get("type")
                    if kind == "text" and event.get("type") == "assistant":
                        said = " ".join(str(block.get("text", "")).split())[:300]
                    elif kind == "tool_use":
                        n += 1
                        name = block.get("name", "").removeprefix("mcp__arena__")
                        args = json.dumps(block.get("input") or {}, ensure_ascii=False)
                        uses[block["id"]] = (n, name, args, said)
                    elif kind == "tool_result" and block.get("tool_use_id") in uses:
                        i, name, args, before = uses.pop(block["tool_use_id"])
                        if name.startswith(NOT_EVIDENCE):
                            continue
                        result = _text(block.get("content"))[:RESULT_KEEP]
                        calls.append(Call(f"{run.name}#{ep}.{i}", name, args, result, before,
                                          frozenset(words(f"{name} {args} {result}"))))
    return calls


class Evidence:
    def __init__(self, runs: list[Path]):
        self.calls = load(runs)
        self.by_ref = {c.ref: i for i, c in enumerate(self.calls)}

    def search(self, query: str, tool: str = "", limit: int = 15) -> list[str]:
        q = words(query)
        if not q:
            return []
        hits = []
        for i, c in enumerate(self.calls):
            if tool and c.tool != tool:
                continue
            score = len(q & c.words)
            if score:
                hits.append((score, i))
        hits.sort(key=lambda x: (-x[0], -x[1]))
        return [self._line(self.calls[i], q) for _, i in hits[:limit]]

    def _line(self, c: Call, q: set[str]) -> str:
        low = c.result.lower()
        at = min([low.find(w) for w in q if low.find(w) >= 0] or [0])
        start = max(0, at - 150)
        snippet = ("…" if start else "") + c.result[start:start + 450]
        return f"{c.ref} {c.tool} {c.args[:160]} -> {' '.join(snippet.split())}"

    def read(self, ref: str, around: int = 2) -> str:
        if ref not in self.by_ref:
            raise KeyError(f"no call {ref} (refs look like run#episode.call)")
        i = self.by_ref[ref]
        run_ep = ref.split(".")[0]
        out = []
        for j in range(max(0, i - around), min(len(self.calls), i + around + 1)):
            c = self.calls[j]
            if c.ref.split(".")[0] != run_ep:
                continue
            mark = ">>" if j == i else "  "
            out.append(f"{mark} {c.ref}\n   Player said before: {c.said}\n   {c.tool} {c.args}\n   -> {c.result[:2500]}")
        return "\n".join(out)
