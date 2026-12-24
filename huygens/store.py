"""The memory file: `<run>/memory/huygens.json`, and every change to it.

Sections:
- now       the Player's current goal, next steps and blockers (it rewrites them)
- facts     one claim each, with a topic, a status and the evidence it rests on; the Player cannot mark a fact
            verified: only the curator can, from what the transcripts show
- skills    how-to procedures in terms of the arena's tools, true at every tier: no coordinates, no item ids
- places    what the Player last saw at a position (recorded by the arena), plus its own label and how to get at it
- projects  a few named free texts for longer plans (e.g. a bill of materials)
- journal   one summary per episode (the Player's), folded into session summaries by the curator

Old notes of a campaign that began before Huygens stay readable in `memory/archive/*.md`.
Every write goes through here: fixed fields, size limits, checks. The file is replaced atomically.
"""

from __future__ import annotations

import json
import math
import os
import re
import time
from pathlib import Path
from typing import Any

FILE = "huygens.json"
ARCHIVE = "archive"
VERSION = 1

TOPICS = ("tools", "baritone", "screens", "machines", "power", "steam", "fluids", "ores", "mining", "crafting",
          "items", "world", "danger", "quests", "time")
STATUSES = ("hypothesis", "observed", "disputed", "verified", "refuted")

FACT_MAX = 280
SEEN_MAX = 300
FACTS_MAX = 200
SKILLS_MAX = 40
SKILL_STEPS_MAX = 14
STEP_MAX = 220
PLACES_MAX = 250
LABEL_MAX = 60
ACCESS_MAX = 200
PROJECTS_MAX = 8
PROJECT_MAX = 6000
JOURNAL_MAX = 240
ENTRY_MAX = 700
NEXT_MAX = 8
BLOCKERS_MAX = 5
LINE_MAX = 220
GOAL_MAX = 300

DUPLICATE_AT = 0.6   # word overlap (Jaccard) at which a new fact is refused as a repeat of an old one
RELATED_AT = 0.25    # ... and from which the old one is shown next to the new one

_WORD = re.compile(r"[a-z0-9_]+(?::[a-z0-9_]+)?")
_STOP = set("the a an and or of to in on at is are be it its this that with for from by as not no do does can "
            "only when then than into out off up down use used you your my me i we was were will has have had".split())
_COORDS = re.compile(r"-?\d+(?:\.\d+)?[ ,]+-?\d+(?:\.\d+)?[ ,]+-?\d+(?:\.\d+)?")
_ITEM_ID = re.compile(r"\b[a-z0-9_]+:[a-z0-9_/]+\b")


class Refused(ValueError):
    """A write the memory refuses; the message tells the Player why and what to do instead."""


def words(text: str) -> set[str]:
    return {w for w in _WORD.findall(text.lower()) if len(w) > 2 and w not in _STOP}


def overlap(a: set[str], b: set[str]) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def _clip(text: Any, limit: int, what: str) -> str:
    text = " ".join(str(text or "").split())
    if len(text) > limit:
        raise Refused(f"{what} is {len(text)} characters, the limit is {limit}: say it shorter")
    return text


def empty() -> dict[str, Any]:
    return {"version": VERSION, "now": {"goal": "", "next": [], "blockers": [], "updated": ""},
            "facts": [], "skills": [], "places": [], "projects": {}, "journal": [], "counters": {"F": 0, "S": 0, "P": 0}}


class Memory:
    def __init__(self, folder: Path):
        self.folder = Path(folder)
        self.path = self.folder / FILE
        self.data = self._load()

    # ------------------------------------------------------------ file

    def _load(self) -> dict[str, Any]:
        if self.path.exists():
            data = json.loads(self.path.read_text(encoding="utf-8"))
            base = empty()
            base.update(data)
            return base
        return empty()

    def reload(self):
        self.data = self._load()

    def save(self):
        self.folder.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.data, ensure_ascii=False, indent=1), encoding="utf-8")
        os.replace(tmp, self.path)

    def exists(self) -> bool:
        return self.path.exists()

    def _next_id(self, kind: str) -> str:
        self.data["counters"][kind] = self.data["counters"].get(kind, 0) + 1
        return f"{kind}{self.data['counters'][kind]}"

    # ------------------------------------------------------------ now

    def set_now(self, where: str, goal: str | None = None, next_steps: list[str] | None = None,
                blockers: list[str] | None = None) -> dict[str, Any]:
        now = self.data["now"]
        if goal is not None:
            now["goal"] = _clip(goal, GOAL_MAX, "the goal")
        if next_steps is not None:
            if len(next_steps) > NEXT_MAX:
                raise Refused(f"at most {NEXT_MAX} next steps: keep the nearest ones, the rest belong to a project")
            now["next"] = [_clip(s, LINE_MAX, "a next step") for s in next_steps if str(s).strip()]
        if blockers is not None:
            if len(blockers) > BLOCKERS_MAX:
                raise Refused(f"at most {BLOCKERS_MAX} blockers")
            now["blockers"] = [_clip(s, LINE_MAX, "a blocker") for s in blockers if str(s).strip()]
        now["updated"] = where
        self.save()
        return now

    # ------------------------------------------------------------ facts

    def fact(self, fid: str) -> dict[str, Any]:
        for f in self.data["facts"]:
            if f["id"].lower() == fid.strip().lower():
                return f
        raise Refused(f"no fact {fid}")

    def similar_facts(self, text: str, skip: str | None = None) -> list[tuple[float, dict[str, Any]]]:
        mine = words(text)
        found = [(overlap(mine, words(f["text"])), f) for f in self.data["facts"] if f["id"] != skip]
        return sorted([x for x in found if x[0] >= RELATED_AT], key=lambda x: -x[0])[:5]

    def add_fact(self, where: str, topic: str, text: str, seen: str = "", by: str = "player",
                 status: str | None = None) -> dict[str, Any]:
        topic = topic.strip().lower()
        if topic not in TOPICS:
            raise Refused(f"topic must be one of: {', '.join(TOPICS)}")
        text = _clip(text, FACT_MAX, "a fact")
        seen = _clip(seen, SEEN_MAX, "what you saw")
        if not text:
            raise Refused("a fact needs its text")
        live = [f for f in self.data["facts"] if f["status"] != "refuted" and not f.get("kb")]  # own facts only
        if len(live) >= FACTS_MAX:
            raise Refused(f"{FACTS_MAX} facts already: retract or merge old ones first (fact_update)")
        similar = self.similar_facts(text)
        for score, f in similar:
            if score >= DUPLICATE_AT and f["status"] != "refuted":
                raise Refused(f"this repeats {f['id']} ({f['status']}): \"{f['text']}\". Use fact_update on "
                                   f"{f['id']}: confirm it with what you saw, edit it, or contradict it")
        if status is None:
            status = "observed" if seen else "hypothesis"
        fact = {"id": self._next_id("F"), "topic": topic, "text": text, "status": status,
                "evidence": [{"where": where, "seen": seen, "by": by,
                              "says": "against" if status == "refuted" else "for"}] if seen else [],
                "confirm": 1 if seen else 0, "contradict": 0, "created": where, "updated": where}
        self.data["facts"].append(fact)
        self.save()
        return {"fact": fact, "related": [{"id": f["id"], "status": f["status"], "text": f["text"]} for _, f in similar]}

    def update_fact(self, where: str, fid: str, op: str, text: str = "", seen: str = "", topic: str = "",
                    by: str = "player") -> dict[str, Any]:
        f = self.fact(fid)
        seen = _clip(seen, SEEN_MAX, "what you saw")
        if op == "confirm":
            if not seen:
                raise Refused("confirm needs `seen`: what the game showed that agrees with it")
            f["evidence"].append({"where": where, "seen": seen, "by": by, "says": "for"})
            f["confirm"] += 1
            if f["status"] == "hypothesis":
                f["status"] = "observed"
        elif op == "contradict":
            if not seen:
                raise Refused("contradict needs `seen`: what the game showed against it")
            f["evidence"].append({"where": where, "seen": seen, "by": by, "says": "against"})
            f["contradict"] += 1
            if f["status"] != "refuted":
                f["status"] = "disputed"
        elif op == "edit":
            if not text and not topic:
                raise Refused("edit needs a new `text` (or `topic`)")
            if text:
                f["text"] = _clip(text, FACT_MAX, "a fact")
            if topic:
                if topic not in TOPICS:
                    raise Refused(f"topic must be one of: {', '.join(TOPICS)}")
                f["topic"] = topic
            if seen:
                f["evidence"].append({"where": where, "seen": seen, "by": by, "says": "for"})
            if by == "player" and f["status"] == "verified":
                f["status"] = "observed" if seen else "hypothesis"  # a changed claim is no longer the checked one
        elif op == "retract":
            f["status"] = "refuted"
            f["evidence"].append({"where": where, "seen": seen or "withdrawn", "by": by, "says": "against"})
        elif op in ("verify", "refute", "reset") and by == "curator":
            f["status"] = {"verify": "verified", "refute": "refuted", "reset": "hypothesis"}[op]
            if seen:
                f["evidence"].append({"where": where, "seen": seen, "by": by,
                                      "says": "for" if op == "verify" else "against"})
        else:
            raise Refused("op must be confirm, contradict, edit or retract")
        f["updated"] = where
        self.save()
        return f

    def delete_fact(self, fid: str):
        f = self.fact(fid)
        self.data["facts"].remove(f)
        self.save()

    # ------------------------------------------------------------ skills

    def skill(self, sid: str) -> dict[str, Any]:
        for s in self.data["skills"]:
            if s["id"].lower() == sid.strip().lower() or s["name"].lower() == sid.strip().lower():
                return s
        raise Refused(f"no skill {sid}")

    def _check_skill(self, name: str, when: str, steps: list[str], expect: str, pitfalls: list[str],
                     tool_names: set[str]) -> dict[str, Any]:
        name = _clip(name, LABEL_MAX, "a skill name")
        when = _clip(when, LINE_MAX, "`when`")
        expect = _clip(expect, LINE_MAX, "`expect`")
        if not name or not steps:
            raise Refused("a skill needs a name and steps")
        if len(steps) > SKILL_STEPS_MAX:
            raise Refused(f"at most {SKILL_STEPS_MAX} steps: split it into two skills (a step may say "
                               "\"skill S3\" to run another one)")
        clean = []
        for i, s in enumerate(steps, 1):
            s = _clip(s, STEP_MAX, f"step {i}")
            low = s.lower()
            if not any(t in re.findall(r"[a-z_]+", low) for t in tool_names) and not re.search(r"\bskill\s+s\d+", low):
                raise Refused(f"step {i} names no tool: every step says which tool does it (e.g. \"use_block "
                                   "{machine} face {side}\", \"click_tank {tank}\") or \"skill S<n>\"")
            clean.append(s)
        pits = [_clip(p, LINE_MAX, "a pitfall") for p in pitfalls if str(p).strip()][:6]
        body = " ".join([name, when, expect, *clean, *pits])
        if _COORDS.search(body):
            raise Refused("a skill has no coordinates: it must work anywhere. Write {machine}, {chest}, {spot} "
                               "instead; what is where goes to place_note")
        if _ITEM_ID.search(body):
            raise Refused("a skill has no item ids: recipes and materials change from tier to tier and the "
                               "recipe viewer always has them. A skill is how to do something with the tools, true at "
                               "every tier; name things generically ({item}, a bucket, the input bus)")
        return {"name": name, "when": when, "steps": clean, "expect": expect, "pitfalls": pits}

    def add_skill(self, where: str, tool_names: set[str], name: str, when: str, steps: list[str], expect: str = "",
                  pitfalls: list[str] | None = None) -> dict[str, Any]:
        body = self._check_skill(name, when, steps, expect, pitfalls or [], tool_names)
        if any(s["name"].lower() == body["name"].lower() for s in self.data["skills"]):
            raise Refused(f"a skill named \"{body['name']}\" exists: use skill_update")
        if len([s for s in self.data["skills"] if s["status"] != "retired"]) >= SKILLS_MAX:
            raise Refused(f"{SKILLS_MAX} skills already: retire one first")
        skill = {"id": self._next_id("S"), **body, "status": "candidate", "uses": 0, "ok": 0, "failures": [],
                 "created": where, "updated": where}
        self.data["skills"].append(skill)
        self.save()
        return skill

    def update_skill(self, where: str, tool_names: set[str], sid: str, op: str, note: str = "",
                     by: str = "player", **fields: Any) -> dict[str, Any]:
        s = self.skill(sid)
        note = _clip(note, LINE_MAX, "the note")
        if op == "used":
            s["uses"] += 1
            s["ok"] += 1
            s["last"] = where
        elif op == "failed":
            if not note:
                raise Refused("failed needs a `note`: which step failed and what the game said")
            s["uses"] += 1
            s["failures"] = (s.get("failures", []) + [f"{where}: {note}"])[-5:]
            s["last"] = where
        elif op == "edit":
            merged = {k: fields.get(k) if fields.get(k) not in (None, "", []) else s[k]
                      for k in ("name", "when", "steps", "expect", "pitfalls")}
            s.update(self._check_skill(tool_names=tool_names, **merged))
        elif op == "retire":
            s["status"] = "retired"
            if note:
                s["failures"] = (s.get("failures", []) + [f"{where}: retired: {note}"])[-5:]
        elif op == "prove" and by == "curator":
            s["status"] = "proven"
        else:
            raise Refused("op must be used, failed, edit or retire")
        if op in ("used", "failed") and s["status"] == "candidate" and s["ok"] >= 3 and s["ok"] >= 2 * (s["uses"] - s["ok"]):
            s["status"] = "proven"
        s["updated"] = where
        self.save()
        return s

    # ------------------------------------------------------------ places

    def place_at(self, pos: list[int]) -> dict[str, Any] | None:
        for p in self.data["places"]:
            if p["pos"] == list(pos):
                return p
        return None

    def _new_place(self, pos: list[int], where: str) -> dict[str, Any]:
        places = self.data["places"]
        if len(places) >= PLACES_MAX:
            # Forget the place looked at longest ago that the Player never labelled.
            unlabelled = [p for p in places if not p.get("label")]
            if not unlabelled:
                raise Refused(f"{PLACES_MAX} labelled places: remove some (place_note with forget=True)")
            places.remove(min(unlabelled, key=lambda p: p.get("seen", {}).get("t", 0)))
        p = {"id": self._next_id("P"), "pos": list(pos), "what": "", "label": "", "access": "", "created": where}
        places.append(p)
        return p

    def note_place(self, where: str, pos: list[int], label: str | None = None, access: str | None = None,
                   forget: bool = False) -> dict[str, Any] | None:
        p = self.place_at(pos)
        if forget:
            if p:
                self.data["places"].remove(p)
                self.save()
            return None
        p = p or self._new_place(pos, where)
        if label is not None:
            p["label"] = _clip(label, LABEL_MAX, "the label")
        if access is not None:
            p["access"] = _clip(access, ACCESS_MAX, "`access`")
        p["updated"] = where
        self.save()
        return p

    def seen_place(self, where: str, minute: float | None, pos: list[int], what: str, text: str):
        """Recorded by the arena: what the Player just saw there (not its own words)."""
        p = self.place_at(pos) or self._new_place(pos, where)
        if what:
            p["what"] = what
        p.pop("gone", None)
        p["seen"] = {"where": where, "min": minute, "text": " ".join(text.split())[:SEEN_MAX], "t": time.time()}
        self.save()

    def gone_place(self, where: str, pos: list[int], text: str):
        p = self.place_at(pos)
        if p:
            p["gone"] = f"{where}: {text}"
            self.save()

    # ------------------------------------------------------------ projects, journal

    def write_project(self, where: str, name: str, text: str) -> dict[str, Any] | None:
        name = name.strip().lower()
        if not re.fullmatch(r"[a-z0-9_-]{1,30}", name):
            raise Refused("project names: 1-30 letters, digits, '_' or '-'")
        projects = self.data["projects"]
        if not text.strip():
            projects.pop(name, None)
            self.save()
            return None
        if len(text) > PROJECT_MAX:
            raise Refused(f"a project is at most {PROJECT_MAX} characters (this is {len(text)}): condense it")
        if name not in projects and len(projects) >= PROJECTS_MAX:
            raise Refused(f"{PROJECTS_MAX} projects already: finish or delete one (empty text deletes)")
        projects[name] = {"text": text.strip(), "updated": where}
        self.save()
        return projects[name]

    def write_journal(self, where: str, minute: float | None, text: str, kind: str = "episode") -> dict[str, Any]:
        text = _clip(text, ENTRY_MAX if kind == "episode" else 4 * ENTRY_MAX, "the journal entry")
        if not text:
            raise Refused("the entry is empty")
        journal = self.data["journal"]
        entry = {"where": where, "min": minute, "kind": kind, "text": text}
        if kind == "episode" and journal and journal[-1]["where"] == where and journal[-1].get("kind") == "episode":
            journal[-1] = entry  # one summary per episode: a second write replaces the first
        else:
            journal.append(entry)
        if len(journal) > JOURNAL_MAX:
            del journal[: len(journal) - JOURNAL_MAX]
        self.save()
        return entry

    # ------------------------------------------------------------ reading

    def archive_names(self) -> list[tuple[str, int]]:
        folder = self.folder / ARCHIVE
        return [(p.stem, p.stat().st_size) for p in sorted(folder.glob("*.md"))] if folder.exists() else []

    def archive_text(self, name: str) -> str:
        stem = name.removesuffix(".md")  # checked as a whole: a path must not lead out of the folder
        p = self.folder / ARCHIVE / f"{stem}.md"
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,40}", stem) or not p.exists():
            raise Refused(f"no archived note {name}; there are: {', '.join(n for n, _ in self.archive_names())}")
        return p.read_text(encoding="utf-8")

    def _chunks(self):
        """Everything searchable, as (ref, text) pairs."""
        d = self.data
        now = d["now"]
        yield "now", " ".join([now["goal"], *now["next"], *now["blockers"]])
        for f in d["facts"]:
            yield f["id"], render_fact(f)
        for s in d["skills"]:
            yield s["id"], render_skill(s, full=True)
        for p in d["places"]:
            yield p["id"], render_place(p)
        for name, pr in d["projects"].items():
            for i, para in enumerate(re.split(r"\n\s*\n|\n(?=#)", pr["text"])):
                if para.strip():
                    yield f"project:{name}", para.strip()
        for e in d["journal"]:
            yield f"journal {e['where']}", e["text"]
        for name, _ in self.archive_names():
            for line in self.archive_text(name).splitlines():
                if len(line.strip()) > 12:
                    yield f"archive:{name}", line.strip()

    def search(self, query: str, limit: int = 12) -> list[dict[str, str]]:
        q = words(query)
        if not q:
            raise Refused("search for some words")
        scored = []
        for ref, text in self._chunks():
            w = words(text)
            hit = len(q & w)
            if hit:
                scored.append((hit / math.sqrt(len(w) + 4), ref, text))
        scored.sort(key=lambda x: -x[0])
        return [{"ref": ref, "text": text if len(text) <= 400 else text[:400] + " …"} for _, ref, text in scored[:limit]]

    def render(self, what: str = "") -> str:
        d = self.data
        what = what.strip()
        low = what.lower()
        if low in ("", "all"):
            return "\n\n".join(self.render(x) for x in ("now", "facts", "skills", "places", "projects", "journal"))
        if low == "now":
            now = d["now"]
            lines = [f"GOAL: {now['goal'] or '(none)'}"]
            lines += [f"NEXT {i}. {s}" for i, s in enumerate(now["next"], 1)]
            lines += [f"BLOCKER: {s}" for s in now["blockers"]]
            return "\n".join(lines + ([f"(set {now['updated']})"] if now["updated"] else []))
        if low == "facts" or low.startswith("facts:"):
            topic = low.split(":", 1)[1].strip() if ":" in low else ""
            facts = [f for f in d["facts"] if not topic or f["topic"] == topic]
            if not facts:
                return f"no facts{' on ' + topic if topic else ''}"
            out = []
            for t in TOPICS:
                group = [f for f in facts if f["topic"] == t]
                if group:
                    out.append(f"## {t}\n" + "\n".join(render_fact(f) for f in group))
            return "\n".join(out)
        if low == "refuted":
            return "\n".join(render_fact(f) for f in d["facts"] if f["status"] == "refuted") or "none"
        if low == "skills":
            return "\n".join(render_skill(s) for s in d["skills"]) or "no skills"
        if low == "places" or low.startswith("places:"):
            places = d["places"]
            if ":" in low:
                nums = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", low.split(":", 1)[1])]
                if len(nums) >= 2:
                    x, z, r = nums[0], nums[1], nums[2] if len(nums) > 2 else 16
                    places = [p for p in places if math.hypot(p["pos"][0] - x, p["pos"][2] - z) <= r]
                else:
                    word = low.split(":", 1)[1].strip()
                    places = [p for p in places if word in (p["label"] + " " + p["what"]).lower()]
            return "\n".join(render_place(p) for p in places) or "no places"
        if low == "projects":
            return "\n".join(f"project:{n} ({len(p['text'])} chars, {p['updated']})" for n, p in d["projects"].items()) or "no projects"
        if low.startswith("project:"):
            name = low.split(":", 1)[1].strip()
            if name not in d["projects"]:
                raise Refused(f"no project {name}; there are: {', '.join(d['projects']) or 'none'}")
            return f"# project:{name} ({d['projects'][name]['updated']})\n{d['projects'][name]['text']}"
        if low == "journal" or low.startswith("journal:"):
            n = int(low.split(":", 1)[1]) if ":" in low and low.split(":", 1)[1].strip().isdigit() else 8
            return "\n".join(render_journal(e) for e in d["journal"][-n:]) or "the journal is empty"
        if low == "archive":
            return "\n".join(f"archive:{n} ({b} bytes)" for n, b in self.archive_names()) or "no archive"
        if low.startswith("archive:"):
            return self.archive_text(what.split(":", 1)[1].strip())
        refs = [r for r in re.split(r"[,\s]+", what) if r]
        if refs and all(re.fullmatch(r"[FSPfsp]\d+", r) for r in refs):
            out = []
            for r in refs:
                kind = r[0].upper()
                if kind == "F":
                    out.append(render_fact(self.fact(r), evidence=True))
                elif kind == "S":
                    out.append(render_skill(self.skill(r), full=True))
                else:
                    p = next((p for p in d["places"] if p["id"].lower() == r.lower()), None)
                    out.append(render_place(p) if p else f"no place {r}")
            return "\n\n".join(out)
        raise Refused("what: now | facts | facts:<topic> | refuted | skills | places | places:<x> <z> [r] | "
                           "places:<word> | projects | project:<name> | journal[:n] | archive | archive:<name> | "
                           "ids like F3 S2 P10")


def render_fact(f: dict[str, Any], evidence: bool = False) -> str:
    mark = {"verified": "VERIFIED", "refuted": "REFUTED", "disputed": "DISPUTED"}.get(f["status"], f["status"])
    origin = ", from earlier runs" if f.get("kb") else ""
    line = f"{f['id']} [{f['topic']}, {mark} +{f['confirm']}/-{f['contradict']}{origin}] {f['text']}"
    if evidence:
        for e in f["evidence"]:
            line += f"\n   {e['says']} ({e['by']}, {e['where']}): {e['seen']}"
    return line


def render_skill(s: dict[str, Any], full: bool = False) -> str:
    head = f"{s['id']} {s['name']} [{s['status']}, used {s['uses']}, ok {s['ok']}]"
    if not full:
        return head + (f": {s['when']}" if s["when"] else "")
    lines = [head, f"when: {s['when']}"] + [f"  {i}. {st}" for i, st in enumerate(s["steps"], 1)]
    if s.get("expect"):
        lines.append(f"expect: {s['expect']}")
    lines += [f"pitfall: {p}" for p in s.get("pitfalls", [])]
    lines += [f"failed: {x}" for x in s.get("failures", [])]
    return "\n".join(lines)


def render_place(p: dict[str, Any]) -> str:
    x, y, z = p["pos"]
    parts = [f"{p['id']} {x} {y} {z}"]
    if p.get("label"):
        parts.append(f"\"{p['label']}\"")
    if p.get("what"):
        parts.append(p["what"])
    line = " ".join(parts)
    if p.get("access"):
        line += f" | access: {p['access']}"
    if p.get("gone"):
        line += f" | GONE ({p['gone']})"
    elif p.get("seen"):
        s = p["seen"]
        when = s["where"] + (f", min {s['min']:.0f}" if isinstance(s.get("min"), (int, float)) else "")
        line += f" | last seen ({when}): {s['text']}"
    return line


def render_journal(e: dict[str, Any]) -> str:
    when = e["where"] + (f", min {e['min']:.0f}" if isinstance(e.get("min"), (int, float)) else "")
    tag = "SESSION " if e.get("kind") == "session" else ""
    return f"[{tag}{when}] {e['text']}"


def export_markdown(mem: Memory) -> dict[str, str]:
    """The memory as a few readable notes (for the retro, which reads notes, and for people)."""
    d = mem.data
    out = {
        "plan": mem.render("now") + "".join(f"\n\n{mem.render('project:' + n)}" for n in d["projects"]),
        "facts": mem.render("facts") + "\n\n## refuted\n" + mem.render("refuted"),
        "skills": "\n\n".join(render_skill(s, full=True) for s in d["skills"]) or "no skills",
        "places": mem.render("places"),
        "journal": "\n".join(render_journal(e) for e in d["journal"]) or "empty",
    }
    return {k: v for k, v in out.items() if v.strip()}
