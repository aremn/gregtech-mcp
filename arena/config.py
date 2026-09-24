"""Machine-local configuration (arena.local.json, gitignored)."""

import json
import shutil
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCAL = ROOT / "local"


@dataclass(frozen=True)
class Config:
    game_dir: Path
    launch_command: list[str]
    api_port: int
    runs_root: Path
    claude: Path
    mcp_python: Path
    java_home: Path | None
    proxy: str | None
    window: dict
    max_budget_min: int | None
    recording: dict | None

    @property
    def api(self) -> str:
        return f"http://127.0.0.1:{self.api_port}"


def _find_claude(explicit: str | None) -> Path:
    if explicit:
        return Path(explicit)
    found = shutil.which("claude")
    if not found:
        raise SystemExit("claude CLI not found on PATH; set \"claude\" in arena.local.json")
    path = Path(found)
    # npm installs a .cmd shim; call the real binary so arguments are not re-parsed by cmd.exe.
    native = path.parent / "node_modules" / "@anthropic-ai" / "claude-code" / "bin" / "claude.exe"
    return native if native.exists() else path


def load() -> Config:
    path = ROOT / "arena.local.json"
    if not path.exists():
        raise SystemExit("arena.local.json is missing: copy arena.example.json and fill it in (see docs/SETUP.md)")
    raw = json.loads(path.read_text(encoding="utf-8"))
    mcp_python = ROOT / "mcp" / ".venv" / "Scripts" / "python.exe"
    if not mcp_python.exists():
        mcp_python = ROOT / "mcp" / ".venv" / "bin" / "python"
    return Config(
        game_dir=Path(raw["game_dir"]),
        launch_command=list(raw["launch_command"]),
        api_port=int(raw.get("api_port", 25590)),
        runs_root=Path(raw.get("runs_root", "C:/arena-runs")),
        claude=_find_claude(raw.get("claude")),
        mcp_python=Path(raw.get("mcp_python", mcp_python)),
        java_home=Path(raw["java_home"]) if raw.get("java_home") else None,
        proxy=raw.get("proxy") or None,
        window={"corner": "top-right", "width": 1280, "height": 720} | raw.get("window", {}),
        max_budget_min=raw.get("max_budget_min"),
        recording=raw.get("recording"),
    )


def oauth_token() -> str:
    """Long-lived token from `claude setup-token`, kept out of git in local/."""
    # Notepad and friends like to append .txt; accept both.
    path = next((p for p in (LOCAL / "claude-oauth-token", LOCAL / "claude-oauth-token.txt") if p.exists()), None)
    if path is None or not path.read_text(encoding="utf-8").strip():
        raise SystemExit(
            "local/claude-oauth-token is missing. Run `claude setup-token` yourself and save the token "
            "into that file. The Player uses it so it never touches your own Claude config.")
    return path.read_text(encoding="utf-8").strip()
