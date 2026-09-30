"""Finding entries that may say the same thing: the script proposes, the curator decides.

Word overlap misses the same claim in other words, so this only makes a queue of candidate pairs (same topic, shared
stems or shared ids); the curator reads each pair, and each topic as a whole, and decides what is a duplicate.
"""

from __future__ import annotations

import re
from itertools import combinations
from typing import Any

_WORD = re.compile(r"[a-z0-9_]+(?::[a-z0-9_]+)?")
_STOP = set("the a an and or of to in on at is are be it its this that with for from by as not no do does can "
            "only when then than into out off up down use used you your my me i we was were will has have had "
            "so if but also just all any each one two more most very same other get gets got".split())
_ID = re.compile(r"\b[a-z0-9_]+:[a-z0-9_/]+\b|`[a-z_]+`")


def stem(w: str) -> str:
    for suffix in ("ing", "ed", "es", "s", "ly"):
        if len(w) > len(suffix) + 3 and w.endswith(suffix):
            return w[: -len(suffix)]
    return w


def stems(text: str) -> set[str]:
    return {stem(w) for w in _WORD.findall(text.lower()) if len(w) > 2 and w not in _STOP}


def ids(text: str) -> set[str]:
    return set(_ID.findall(text.lower()))


def score(a: str, b: str) -> float:
    sa, sb = stems(a), stems(b)
    base = len(sa & sb) / min(len(sa), len(sb)) if sa and sb else 0.0  # overlap of the shorter one
    shared_ids = ids(a) & ids(b)
    return min(1.0, base + 0.2 * len(shared_ids))


def candidate_pairs(facts: list[dict[str, Any]], decided: set[frozenset], at: float = 0.4) -> list[tuple[float, str, str]]:
    """Pairs of live facts in the same topic that may say the same thing (or contradict), not yet decided."""
    live = [f for f in facts if f["status"] != "refuted"]
    out = []
    for a, b in combinations(live, 2):
        if a["topic"] != b["topic"] or frozenset((a["id"], b["id"])) in decided:
            continue
        s = score(a["text"], b["text"])
        if s >= at:
            out.append((round(s, 2), a["id"], b["id"]))
    return sorted(out, reverse=True)
