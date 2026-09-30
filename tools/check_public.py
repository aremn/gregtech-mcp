"""Refuse to commit anything that should not land in a public repo.

Checks the staged diff (default) or given files for personal paths, e-mail addresses,
secrets and machine-specific details. Generic patterns live here; anything personal to
one machine goes into local/public-denylist.txt (gitignored), one regex per line.

    python tools/check_public.py            # staged changes, used by .githooks/pre-commit
    python tools/check_public.py FILE...    # explicit files, e.g. before publishing run logs
"""

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCAL_DENYLIST = ROOT / "local" / "public-denylist.txt"

PATTERNS = {
    "user home path": r"(?i)[a-z]:[\\/]+users[\\/]+(?!<|\*|%|\{|\$|public\b|default\b|you\b|name\b)[^\\/\s\"']+",
    "unix home path": r"/(?:home|Users)/(?!<|\*|\$|you\b|name\b)[a-z0-9._-]+/",
    "e-mail": r"[A-Za-z0-9._%+-]+@(?!users\.noreply\.github\.com|anthropic\.com|example\.com)[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
    "notion link": r"(?i)notion\.(?:so|site|com)/",
    "anthropic key": r"sk-ant-[A-Za-z0-9_-]{10,}",
    "github token": r"gh[pousr]_[A-Za-z0-9]{20,}",
    "oauth token env": r"CLAUDE_CODE_OAUTH_TOKEN\s*=\s*\S{10,}",
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    # How this machine obtains and launches the game: none of it is public (see CLAUDE.md).
    "game instance path": r"(?i)AppData[\\/]+Roaming|\.minecraft[\\/]+versions",
    "launcher detail": r"(?i)\btlauncher\b|\bauth_access_token\b|\boffline[ _-]?(?:player|login|account)\b",
    "private IP": r"\b(?:192\.168|10\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b",
    # A path on another drive of this machine (C: holds only the arena's own run folders).
    "machine drive path": r"""(?i)(?:^|[\s"'=(])[d-z]:(?:\\\\|\\|/)[A-Za-z0-9_.-]{2,}(?:\\\\|\\|/)""",
    "claude project slug": r"(?i)\b[a-z]--Users-",
    "windows host name": r"\bDESKTOP-[A-Z0-9]{6,}\b",
}

# Files allowed to mention a pattern on purpose (e.g. this checker's own regexes).
ALLOW = {"tools/check_public.py"}
# Binary files cannot be read for any of the above (a screenshot may show a desktop): only these may be committed.
BINARY_ALLOW = {"mod/gradle/wrapper/gradle-wrapper.jar"}


def load_patterns() -> dict[str, re.Pattern]:
    compiled = {name: re.compile(rx) for name, rx in PATTERNS.items()}
    if LOCAL_DENYLIST.exists():
        for i, line in enumerate(LOCAL_DENYLIST.read_text(encoding="utf-8").splitlines(), 1):
            line = line.strip()
            if line and not line.startswith("#"):
                compiled[f"local denylist #{i}"] = re.compile(line)
    return compiled


def _git(*args: str) -> str:
    # quotepath off: a non-ASCII file name would otherwise come quoted and escaped, and its lines go unchecked.
    return subprocess.run(["git", "-c", "core.quotepath=off", *args], cwd=ROOT, capture_output=True, text=True,
                          encoding="utf-8", check=True).stdout


def staged_added_lines() -> list[tuple[str, str]]:
    diff = _git("diff", "--cached", "--unified=0", "--no-color", "--diff-filter=ACMR")
    out, current = [], None
    for line in diff.splitlines():
        if line.startswith("+++ "):
            name = line[4:].strip().strip('"')
            current = name[2:] if name.startswith("b/") else None
            if current:
                out.append((current, current))  # the file name itself is checked too
        elif line.startswith("+") and current:
            out.append((current, line[1:]))
    return out


def staged_binaries() -> list[str]:
    """Staged files git sees as binary ("-" "-" in numstat), except the allowed ones."""
    out = []
    for line in _git("diff", "--cached", "--numstat", "--diff-filter=ACMR").splitlines():
        added, removed, path = line.split("\t", 2)
        if added == "-" and removed == "-" and path not in BINARY_ALLOW:
            out.append(path)
    return out


def file_lines(paths: list[str]) -> list[tuple[str, str]]:
    out = []
    for p in paths:
        text = Path(p).read_text(encoding="utf-8", errors="replace")
        out.extend((p, line) for line in text.splitlines())
    return out


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    lines = file_lines(sys.argv[1:]) if len(sys.argv) > 1 else staged_added_lines()
    patterns = load_patterns()
    hits = [f"  {path}: [binary file] cannot be checked; add it to BINARY_ALLOW only if it is safe"
            for path in (staged_binaries() if len(sys.argv) == 1 else [])]
    for path, line in lines:
        if path.replace("\\", "/") in ALLOW:
            continue
        for name, rx in patterns.items():
            m = rx.search(line)
            if m:
                hits.append(f"  {path}: [{name}] ...{line[max(0, m.start() - 20):m.end() + 20].strip()}...")
    if hits:
        print("check_public: refusing, found data that must not be public:\n" + "\n".join(hits))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
