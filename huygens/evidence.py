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
        count: dict[int, int] = {}  # an episode retried after a rate limit has two transcripts: the numbers go on
        for f in sorted((run / "episodes").glob("ep-*.jsonl")):
            m = re.match(r"ep-(\d+)", f.name)
            ep = int(m.group(1)) if m else 0
            uses: dict[str, tuple[int, str, str, str]] = {}
            said = ""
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
                        count[ep] = count.get(ep, 0) + 1
                        name = block.get("name", "").removeprefix("mcp__arena__")
                        args = json.dumps(block.get("input") or {}, ensure_ascii=False)
                        uses[block["id"]] = (count[ep], name, args, said)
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

    def _nearest(self, ref: str) -> int:
        """The call itself, or the nearest game call of that episode (memory calls are not in the evidence)."""
        if ref in self.by_ref:
            return self.by_ref[ref]
        m = re.fullmatch(r"(.+#\d+)\.(\d+)", ref.strip())
        if not m:
            raise KeyError(f"no call {ref} (refs look like run#episode.call)")
        same = [(abs(int(c.ref.rsplit(".", 1)[1]) - int(m.group(2))), i) for i, c in enumerate(self.calls)
                if c.ref.rsplit(".", 1)[0] == m.group(1)]
        if not same:
            raise KeyError(f"no episode {m.group(1)} in the evidence (episodes() lists them)")
        return min(same)[1]

    def episodes(self) -> list[str]:
        """Every episode in the evidence with its number of game calls."""
        counts: dict[str, int] = {}
        for c in self.calls:
            key = c.ref.rsplit(".", 1)[0]
            counts[key] = counts.get(key, 0) + 1
        return [f"{k}: {n} calls" for k, n in counts.items()]

    def episode(self, run_ep: str, start: int = 0, limit: int = 80) -> list[str]:
        """One episode's game calls in order, one short line each."""
        rows = [c for c in self.calls if c.ref.rsplit(".", 1)[0] == run_ep.strip()]
        out = []
        for c in rows[start:start + limit]:
            failed = '"ok":false' in c.result.replace(" ", "")[:30] or '"error"' in c.result[:60]
            out.append(f"{c.ref} {c.tool} {c.args[:90]} -> {'FAILED ' + c.result[:120] if failed else c.result[:80]}")
        return out

    def read(self, ref: str, around: int = 2) -> str:
        i = self._nearest(ref)
        ref = self.calls[i].ref
        run_ep = ref.split(".")[0]
        out = []
        for j in range(max(0, i - around), min(len(self.calls), i + around + 1)):
            c = self.calls[j]
            if c.ref.split(".")[0] != run_ep:
                continue
            mark = ">>" if j == i else "  "
            out.append(f"{mark} {c.ref}\n   Player said before: {c.said}\n   {c.tool} {c.args}\n   -> {c.result[:2500]}")
        return "\n".join(out)


def supports(ev: "Evidence", seen: str) -> tuple[bool, str]:
    """Does `seen` cite real calls and quote what they showed? Every ref in it must exist, and at least half of its
    own words must occur in the cited calls. This stops invented citations, not a wrong number among right words: that
    is for the audit to catch."""
    refs = re.findall(r"[\w.-]+#\d+\.\d+", seen)
    if not refs:
        return False, "cite the call it rests on (run#episode.call)"
    text_words: set[str] = set()
    for ref in refs:
        if ref not in ev.by_ref:
            return False, f"there is no game call {ref}"
        text_words |= ev.calls[ev.by_ref[ref]].words  # not `said`: what the Player expected is not what it saw
    quoted = words(re.sub(r"[\w.-]+#\d+\.\d+", " ", seen))
    if len(quoted) < 2:
        return False, "say what the call showed, in its own terms (values, messages)"
    found = len(quoted & text_words) / len(quoted)
    if found < 0.5:
        missing = ", ".join(sorted(quoted - text_words)[:8])
        return False, (f"the cited calls do not show that: only {found:.0%} of its words are in them (not found: "
                       f"{missing}). Quote what they actually showed")
    return True, ""
