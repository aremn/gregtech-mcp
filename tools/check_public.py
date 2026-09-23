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
}

# Files allowed to mention a pattern on purpose (e.g. this checker's own regexes).
ALLOW = {"tools/check_public.py"}


def load_patterns() -> dict[str, re.Pattern]:
    compiled = {name: re.compile(rx) for name, rx in PATTERNS.items()}
    if LOCAL_DENYLIST.exists():
        for i, line in enumerate(LOCAL_DENYLIST.read_text(encoding="utf-8").splitlines(), 1):
            line = line.strip()
            if line and not line.startswith("#"):
                compiled[f"local denylist #{i}"] = re.compile(line)
    return compiled


def staged_added_lines() -> list[tuple[str, str]]:
    diff = subprocess.run(
        ["git", "diff", "--cached", "--unified=0", "--no-color", "--diff-filter=ACMR"],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True,
    ).stdout
    out, current = [], None
    for line in diff.splitlines():
        if line.startswith("+++ "):
            current = line[6:] if line.startswith("+++ b/") else None
        elif line.startswith("+") and current:
            out.append((current, line[1:]))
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
    hits = []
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
