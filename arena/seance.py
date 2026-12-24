"""Speak with Dead: a question to a Player after its episode, in that episode's own context.

    python -m arena seance <run> <episode> "question"

The CLI runs an episode without saving a session, but the transcript holds every message (thinking included, as
signed blocks). It is turned back into a Claude Code session, the episode prompt first, and that session is resumed
with the question: same model, effort, system prompt and isolation as the Player. The tools stay listed (the
transcript refers to them) but every call is refused (ARENA_MODE=seance): no game, no notes, no knowledge base; the
Player answers only from what it had in mind when the episode ended. Answers are kept next to the episodes.
"""

import argparse
import json
import re
import subprocess
import uuid
from datetime import datetime
from pathlib import Path

from .config import ROOT, Config
from .player import PLAYER_SETTINGS, SYSTEM_PROMPT, RunPaths, environment


def _episode_prompt(cfg: Config, paths: RunPaths, n: int) -> str:
    """The prompt episode n started with (it is not in the transcript), rebuilt the way the orchestrator builds it.
    Milestones are today's, not those of that moment."""
    from .run import Run
    run_meta = json.loads((paths.root / "run.json").read_text(encoding="utf-8"))
    log = (paths.root / "orchestrator.log").read_text(encoding="utf-8")
    m = re.search(rf"episode {n} starting \(active ([0-9.]+) min\)", log)
    active_s = float(m.group(1)) * 60 if m else 0.0
    opts = argparse.Namespace(**{k: run_meta.get(k) for k in (
        "category", "rules", "budget_min", "stall_min", "stall_on", "episode_actions", "effort", "model")})
    opts.stall_on = opts.stall_on or "progress"
    opts.rules = opts.rules or "strict"  # every run before the setting existed (docs/RULES.md)
    r = Run.__new__(Run)
    r.cfg, r.opts, r.paths, r.run_meta, r.id = cfg, opts, paths, run_meta, paths.root.name
    r.continued = bool(run_meta.get("continues"))
    r.resumed, r.planned, r.first_resumed_episode = False, True, -1
    r.log = print
    return r.episode_prompt(n, active_s)


def _session(transcript: Path, prompt: str, sid: str, cwd: Path) -> list[dict]:
    lines, parent = [], None

    def add(kind: str, message: dict, stamp: str | None):
        nonlocal parent
        me = str(uuid.uuid4())
        lines.append({"type": kind, "message": message, "uuid": me, "parentUuid": parent, "sessionId": sid,
                      "cwd": str(cwd), "isSidechain": False, "userType": "external",
                      "timestamp": stamp or datetime.now().astimezone().isoformat()})
        parent = me

    add("user", {"role": "user", "content": prompt}, None)
    for raw in transcript.read_text(encoding="utf-8").splitlines():
        try:
            event = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if event.get("type") in ("assistant", "user") and event.get("message"):
            add(event["type"], event["message"], event.get("timestamp"))
    return lines


def seance(cfg: Config, run_id: str, episode: int, question: str) -> str:
    paths = RunPaths(cfg.runs_root / run_id)
    found = sorted(paths.episodes.glob(f"ep-{episode:03d}-*.jsonl"))
    found = [f for f in found if "-plan-" not in f.name]
    if not found:
        raise SystemExit(f"no transcript of episode {episode} in {paths.episodes}")
    transcript = found[-1]
    run_meta = json.loads((paths.root / "run.json").read_text(encoding="utf-8"))

    sid = str(uuid.uuid4())
    home = paths.root / "seance"
    config_dir = home / "claude-config"
    cwd = paths.player_cwd
    project = config_dir / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(cwd))
    project.mkdir(parents=True, exist_ok=True)
    session = _session(transcript, _episode_prompt(cfg, paths, episode), sid, cwd)
    (project / f"{sid}.jsonl").write_text("\n".join(json.dumps(x, ensure_ascii=False) for x in session) + "\n",
                                          encoding="utf-8")
    mcp_config = home / "mcp.json"
    mcp_config.write_text(json.dumps({"mcpServers": {"arena": {
        "type": "stdio", "command": str(cfg.mcp_python), "args": [str(ROOT / "mcp" / "arena_mcp.py")],
        "env": {"ARENA_MODE": "seance", "ARENA_PORT": "1"}}}}), encoding="utf-8")

    env = environment(cfg, paths)
    env["CLAUDE_CONFIG_DIR"] = str(config_dir)
    cmd = [str(cfg.claude), "-p", "--resume", sid, "--output-format", "stream-json", "--verbose",
           "--model", run_meta.get("model", "claude-opus-5-5"), "--system-prompt-file", str(SYSTEM_PROMPT),
           "--tools", "", "--strict-mcp-config", "--mcp-config", str(mcp_config),
           "--permission-mode", "dontAsk", "--allowedTools", "mcp__arena__*",
           "--setting-sources", "local", "--settings", str(PLAYER_SETTINGS),
           *(["--effort", run_meta["effort"]] if run_meta.get("effort") else [])]
    res = subprocess.run(cmd, cwd=cwd, env=env, input=question.encode("utf-8"), capture_output=True, timeout=1800,
                         creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    out = res.stdout.decode("utf-8", errors="replace")
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    (paths.episodes / f"seance-{episode:03d}-{stamp}.jsonl").write_text(out, encoding="utf-8")
    answer = ""
    for raw in out.splitlines():
        try:
            event = json.loads(raw)
        except json.JSONDecodeError:
            continue
        if event.get("type") == "result":
            answer = str(event.get("result", ""))
    if not answer:
        raise SystemExit(f"no answer (exit {res.returncode}): {out[-1500:]} {res.stderr.decode(errors='replace')[-800:]}")
    (paths.episodes / f"seance-{episode:03d}-{stamp}.md").write_text(
        f"# Seance: {run_id} episode {episode}\n\n## Question\n\n{question}\n\n## Answer\n\n{answer}\n", encoding="utf-8")
    return answer
