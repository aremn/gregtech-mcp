"""What a curation must get through, and what the audit may undo. Computed by script, not by the curator.

The queue: disputed facts, facts changed since they were last reviewed, candidate duplicate pairs not yet decided,
topics with such facts not yet read as a whole (duplicates in other words show only then), and, when promoting a
run into the general level, every candidate not yet promoted or skipped. A curation session gets it by `queue`,
and when a session ends with the queue not empty, another pass is started on what is left.

The audit: the changes a session made that decide what is true (verified, refuted, merged, promoted, a checked claim
reworded) are listed from the memory before and after; an independent session judges a sample against the evidence,
and what it rejects is put back as it was.
"""

from __future__ import annotations

import copy
from typing import Any

from .similar import candidate_pairs
from .store import Memory


def decided(mem: Memory) -> set[frozenset]:
    return {frozenset(d[:2]) for d in mem.data.get("decided", [])}


def needs_review(f: dict[str, Any]) -> bool:
    return f["status"] != "refuted" and (f["status"] == "disputed" or f.get("reviewed") != f["updated"])


def queue(mem: Memory, promote: list[dict[str, Any]] | None = None, limit: int = 40) -> dict[str, Any]:
    facts = mem.data["facts"]
    todo = [f for f in facts if needs_review(f)]
    swept = set(mem.data.get("swept_now", []))
    # Topics this session touched or must review: read as a whole, where duplicates in other words show.
    here = mem.data.get("session_where")
    touched = [f for f in facts if here and f["updated"] == here and f["status"] != "refuted"]
    topics = sorted({f["topic"] for f in todo + touched} - swept)
    # Two facts that both came from the general level were compared there already.
    pairs = [x for x in candidate_pairs(facts, decided(mem))
             if not (_kb(facts, x[1]) and _kb(facts, x[2]))]
    out: dict[str, Any] = {}
    if promote:
        out["promote"] = promote[:limit]
    if todo:
        out["facts_to_review"] = [f"{f['id']} [{f['topic']}, {f['status']}] {f['text']}" for f in todo[:limit]]
    if pairs:
        out["pairs_to_decide"] = [f"{a} ~ {b} (similarity {s})" for s, a, b in pairs[:limit]]
    if topics:
        out["topics_to_sweep"] = topics
    out["left"] = {"promote": len(promote or []), "facts": len(todo), "pairs": len(pairs), "topics": len(topics)}
    return out


def empty(q: dict[str, Any]) -> bool:
    return not any(q["left"].values())


def _kb(facts: list[dict[str, Any]], fid: str) -> bool:
    return any(f["id"] == fid and f.get("kb") for f in facts)


def mark_reviewed(f: dict[str, Any]):
    f["reviewed"] = f["updated"]


# ------------------------------------------------------------ audit

def changes(before: dict[str, Any], after: dict[str, Any]) -> list[dict[str, Any]]:
    """Decisions about truth made between two states of a memory: statuses set to verified or refuted, merges,
    new verified or refuted entries (promotions), and verified or refuted claims that now say something else."""
    old = {f["id"]: f for f in before.get("facts", [])}
    out = []
    for f in after.get("facts", []):
        prev = old.get(f["id"])
        # A fact merged in an earlier session, or only from facts of this one, is judged by its status below.
        if prev is None and any(m in old for m in f.get("merged", [])):
            out.append({"kind": "merge", "id": f["id"], "text": f["text"], "status": f["status"],
                        "from": [f"{m}: {old[m]['text']}" for m in f["merged"] if m in old],
                        "evidence": f["evidence"][-3:]})
        elif prev is None:
            if f["status"] in ("verified", "refuted"):
                out.append({"kind": "new " + f["status"], "id": f["id"], "text": f["text"], "evidence": f["evidence"][-2:]})
        elif prev["status"] != f["status"] and f["status"] in ("verified", "refuted"):
            out.append({"kind": f["status"], "id": f["id"], "text": f["text"], "was": prev["status"],
                        "evidence": [e for e in f["evidence"] if e not in prev["evidence"]][-2:] or f["evidence"][-1:]})
        elif prev["text"] != f["text"] and f["status"] in ("verified", "refuted"):
            out.append({"kind": "reworded", "id": f["id"], "text": f["text"], "status": f["status"],
                        "was": prev["text"], "evidence": f["evidence"][-3:]})
    return out


def sample(items: list[dict[str, Any]], n: int = 10) -> list[dict[str, Any]]:
    """Refutations first (they take a claim away), then merges and rewordings, then verifications."""
    order = {"refuted": 0, "new refuted": 0, "merge": 1, "reworded": 1, "verified": 2, "new verified": 2}
    return sorted(items, key=lambda c: order.get(c["kind"], 3))[:n]


def revert(mem: Memory, before: dict[str, Any], item: dict[str, Any]):
    """Puts one audited change back as it was."""
    facts = mem.data["facts"]
    old = {f["id"]: f for f in before.get("facts", [])}
    current = next((f for f in facts if f["id"] == item["id"]), None)
    if item["kind"] == "merge":
        if current:
            facts.remove(current)
        # The pair is open again, or the queue would never show it.
        parts = {ref.split(":", 1)[0] for ref in item["from"]}
        mem.data["decided"] = [d for d in mem.data.get("decided", [])
                               if not (d[2:] == ["merged"] and parts.issuperset(d[:2]))]
        for ref in item["from"]:
            fid = ref.split(":", 1)[0]
            if fid in old and not any(f["id"] == fid for f in facts):
                facts.append(copy.deepcopy(old[fid]))
    elif item["kind"].startswith("new "):
        if current:
            facts.remove(current)
    elif current and item["id"] in old:
        facts[facts.index(current)] = copy.deepcopy(old[item["id"]])
    mem.save()
