"""Starting the Player: an isolated, headless Claude Code session per episode."""

import json
import os
import re
import subprocess
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path

from .config import ROOT, Config, oauth_token

SYSTEM_PROMPT = ROOT / "player" / "SYSTEM.md"
PLAYER_SETTINGS = ROOT / "player" / "settings.json"

# Only these environment variables reach the Player process; nothing else from the host.
PASSTHROUGH_ENV = ("SYSTEMROOT", "WINDIR", "COMSPEC", "PATHEXT", "TEMP", "TMP",
                   "NUMBER_OF_PROCESSORS", "PROCESSOR_ARCHITECTURE", "OS",
                   # Network: the CLI does not read the OS proxy settings, only these.
                   "HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY")

LIMIT_RE = re.compile(r"(usage|rate)[ _-]?limit|limit reached|hit your limit", re.I)


@dataclass
class RunPaths:
    root: Path

    @property
    def player_cwd(self) -> Path: return self.root / "player"
    @property
    def claude_config(self) -> Path: return self.root / "claude-config"
    @property
    def notes(self) -> Path: return self.root / "memory"
    @property
    def knowledge(self) -> Path: return self.root / "knowledge"
    @property
    def mcp_config(self) -> Path: return self.root / "mcp.json"
    @property
    def status(self) -> Path: return self.root / "status.json"
    @property
    def episodes(self) -> Path: return self.root / "episodes"

    def make(self):
        for p in (self.player_cwd, self.claude_config, self.notes, self.episodes):
            p.mkdir(parents=True, exist_ok=True)


@dataclass
class EpisodeResult:
    exit_code: int | None
    seconds: float
    result_text: str = ""
    is_error: bool = False
    rate_limited: bool = False
    reset_at: float | None = None
    stopped_by: str | None = None
    tool_calls: int = 0
    acting_calls: int = 0  # calls that change the world (not reading notes, recipes, state or waiting)
    usage: dict = field(default_factory=dict)
    init: dict = field(default_factory=dict)


def write_mcp_config(cfg: Config, paths: RunPaths, episode_actions: int, with_knowledge: bool, planning: bool = False,
                     rules: str = "strict"):
    env = {
        "ARENA_RULES": rules,
        "ARENA_PORT": str(cfg.api_port),
        "ARENA_NOTES_DIR": str(paths.notes),
        "ARENA_STATUS_FILE": str(paths.status),
        "ARENA_EPISODE_ACTIONS": str(episode_actions),
    }
    if with_knowledge:
        env["ARENA_KNOWLEDGE_DIR"] = str(paths.knowledge)
    if planning:
        env["ARENA_MODE"] = "planning"
    # Which of the Player's turns is running (the orchestrator writes it at the start of each message): calls sent
    # together in one turn are a batch, and an interrupt stops the rest of that batch.
    env["ARENA_TURN_FILE"] = str(paths.root / "turn")
    config = {"mcpServers": {"arena": {
        "type": "stdio",
        "command": str(cfg.mcp_python),
        "args": [str(ROOT / "mcp" / "arena_mcp.py")],
        "env": env,
    }}}
    paths.mcp_config.write_text(json.dumps(config, indent=2), encoding="utf-8")


def command(cfg: Config, paths: RunPaths, model: str, system_prompt: Path = SYSTEM_PROMPT,
            effort: str | None = None) -> list[str]:
    return [*_base_command(cfg, paths, model, system_prompt), *(["--effort", effort] if effort else [])]


def _base_command(cfg: Config, paths: RunPaths, model: str, system_prompt: Path) -> list[str]:
    return [
        str(cfg.claude), "-p",
        "--output-format", "stream-json", "--verbose",
        # Pieces of a message as it is being written: the orchestrator shows viewers that the Player is thinking or
        # writing a note. They are not kept in the transcript.
        "--include-partial-messages",
        "--model", model,
        "--system-prompt-file", str(system_prompt),
        "--tools", "",                       # no built-in tools at all: no shell, no files, no web
        "--strict-mcp-config", "--mcp-config", str(paths.mcp_config),
        "--permission-mode", "dontAsk",
        "--allowedTools", "mcp__arena__*",
        "--setting-sources", "local",        # the Player cwd has no local settings; host settings are ignored
        "--settings", str(PLAYER_SETTINGS),
        "--no-session-persistence",
    ]


def environment(cfg: Config, paths: RunPaths) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if k.upper() in PASSTHROUGH_ENV}
    # System directories only: the user's own PATH entries would reveal their home folder.
    root = Path(os.environ.get("SYSTEMROOT", "C:/Windows"))
    env["PATH"] = os.pathsep.join(str(p) for p in (root / "System32", root, root / "System32" / "Wbem",
                                                   root / "System32" / "WindowsPowerShell" / "v1.0"))
    if cfg.proxy:
        env.update({"HTTP_PROXY": cfg.proxy, "HTTPS_PROXY": cfg.proxy})
    # The Player's MCP server talks to the game on loopback; that must never go through a proxy.
    no_proxy = {p for p in (env.get("NO_PROXY") or env.get("no_proxy") or "").split(",") if p}
    env["NO_PROXY"] = ",".join(sorted(no_proxy | {"localhost", "127.0.0.1", "::1"}))
    env.update({
        "CLAUDE_CONFIG_DIR": str(paths.claude_config),
        "CLAUDE_CODE_OAUTH_TOKEN": oauth_token(),
        "DISABLE_AUTOUPDATER": "1",
        "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
        "HOME": str(paths.player_cwd),
        "USERPROFILE": str(paths.player_cwd),
    })
    return env


def _kill_tree(proc: subprocess.Popen):
    subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True)


def run_episode(cfg: Config, paths: RunPaths, model: str, prompt: str, transcript: Path,
                should_stop=lambda: None, grace_s: float = 180.0, on_text=lambda text: None,
                system_prompt: Path = SYSTEM_PROMPT, effort: str | None = None,
                on_activity=lambda what: None, on_turn=lambda: None) -> EpisodeResult:
    """Runs one Player session to completion.

    `should_stop()` is polled every few seconds; when it returns a reason, the Player is told to
    wrap up (via status.json, which the MCP server reads) and killed if it has not stopped after
    `grace_s` seconds.
    """
    started = time.monotonic()
    proc = subprocess.Popen(
        command(cfg, paths, model, system_prompt, effort), cwd=paths.player_cwd, env=environment(cfg, paths),
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    proc.stdin.write(prompt.encode("utf-8"))
    proc.stdin.close()

    result = EpisodeResult(exit_code=None, seconds=0.0)
    stop_reason: list[str] = []

    def watchdog():
        wrap_since = None
        while proc.poll() is None:
            if wrap_since is None:
                reason = should_stop()
                if reason:
                    stop_reason.append(reason)
                    wrap_since = time.monotonic()
            elif time.monotonic() - wrap_since > grace_s:
                _kill_tree(proc)
                return
            time.sleep(3)

    threading.Thread(target=watchdog, daemon=True).start()

    try:
        _read(proc, transcript, result, on_text, on_activity, on_turn)
    except BaseException:
        # The orchestrator is being interrupted: the Player's CLI has a console of its own and would play on.
        _kill_tree(proc)
        raise
    result.exit_code = proc.wait()
    result.seconds = time.monotonic() - started
    result.stopped_by = stop_reason[0] if stop_reason else None
    return result


NOTE_NAME_RE = re.compile(r'"name"\s*:\s*"([A-Za-z0-9_-]+)"')


def _read(proc: subprocess.Popen, transcript: Path, result: EpisodeResult, on_text, on_activity=lambda what: None,
          on_turn=lambda: None):
    writing: dict[str, str] = {}  # the tool call being written: its name and the input so far
    with open(transcript, "w", encoding="utf-8") as out:
        for raw in proc.stdout:
            line = raw.decode("utf-8", errors="replace").rstrip("\n")
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                out.write(line + "\n")
                if LIMIT_RE.search(line):
                    result.rate_limited = True
                continue
            if event.get("type") == "stream_event":
                if (event.get("event") or {}).get("type") == "message_start":
                    on_turn()  # before any tool call of this message runs
                _activity(event.get("event") or {}, writing, on_activity)
                continue
            out.write(line + "\n")
            out.flush()
            if event.get("type") in ("assistant", "user"):
                on_activity(None)  # a whole message or a tool result arrived: the Player is visibly acting
            _absorb(event, result)
            if event.get("type") == "assistant":
                for block in event.get("message", {}).get("content", []):
                    if block.get("type") == "text" and block.get("text", "").strip():
                        on_text(block["text"].strip())


def _activity(event: dict, writing: dict[str, str], on_activity):
    """What the Player is busy with while a message is being written: 'thinking', or the tool call it is writing
    (for a note, which note once its name has been written). Never the contents."""
    kind = event.get("type")
    if kind == "content_block_start":
        block = event.get("content_block") or {}
        if block.get("type") == "thinking":
            on_activity("thinking")
        elif block.get("type") == "tool_use":
            writing.clear()
            writing["tool"] = block.get("name", "").removeprefix("mcp__arena__")
            writing["input"] = ""
            on_activity(writing["tool"])
    elif kind == "content_block_delta" and writing.get("tool") == "notes_write":
        delta = event.get("delta") or {}
        if delta.get("type") == "input_json_delta" and "name" not in writing:
            writing["input"] += delta.get("partial_json", "")
            m = NOTE_NAME_RE.search(writing["input"])
            if m:
                writing["name"] = m.group(1)
                on_activity(f"notes_write:{m.group(1)}")


# Tools that only look, read or wait. A Player that does nothing else has stopped playing.
PASSIVE_TOOLS = {"notes_list", "notes_read", "notes_write", "knowledge_list", "knowledge_read", "run_info", "quests",
                 "recipes", "uses", "search_items", "multiblock", "item_info", "ore_map", "surface_map", "marks", "look", "state", "machine", "scan", "screen", "wait",
                 "baritone_status", "wait_idle"}


def _absorb(event: dict, result: EpisodeResult):
    kind = event.get("type")
    if kind == "system" and event.get("subtype") == "init":
        result.init = event
    elif kind == "assistant":
        for block in event.get("message", {}).get("content", []):
            if block.get("type") == "tool_use":
                result.tool_calls += 1
                if block.get("name", "").removeprefix("mcp__arena__") not in PASSIVE_TOOLS:
                    result.acting_calls += 1
    elif kind == "result":
        result.result_text = str(event.get("result", ""))
        result.is_error = bool(event.get("is_error"))
        result.usage = event.get("usage", {}) | {
            k: event[k] for k in ("total_cost_usd", "num_turns", "duration_ms") if k in event}
        if result.is_error and LIMIT_RE.search(result.result_text):
            result.rate_limited = True
            # Older CLIs report "...limit reached|<unix time of reset>".
            m = re.search(r"\|(\d{10})\b", result.result_text)
            if m:
                result.reset_at = float(m.group(1))
