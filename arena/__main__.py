"""GregTech Arena command line.

    python -m arena run --id <run> [--budget-min 120] [--category scratch|experience] [--slot N] [--dev] ...
                                        a new run (the name follows docs/RUNS.md)
    python -m arena run --id <run>-<n> --continue-from <run>   a campaign session in an ended run's world
    python -m arena run --id <run> --resume [--budget-min N]   a new session of an ended run (repairs)
    python -m arena pair --id <pair> ...  two parallel runs (slots 1 and 2)
    python -m arena stop <run-id|pair>  end a running run (or both runs of a pair) cleanly
    python -m arena close <run-id>      end a run whose orchestrator died, so that it can be continued
    python -m arena restart-client <run-id> [--install]  new client (and mod) between two episodes
    python -m arena check-isolation     verify the Player sees nothing but the arena tools
    python -m arena verify <protocol.jsonl>
    python -m arena retro <run-id|pair> sort the run's memory, promote what it verified into the general level,
                                        audit, commit (done by itself at the end of a run)
    python -m arena curate <run-id> [--migrate]  sort a run's memory against the evidence
    python -m arena kb-migrate          once: the markdown knowledge base into the general level of memory
    python -m arena retro-apply <run-id>  copy a reviewed draft into knowledge/ (runs from before the Huygens memory)
    python -m arena seance <run-id> <episode> "question"  ask a Player about its episode, in that episode's context
    python -m arena publish <run-id>    copy a finished run's public artifacts into runs/
    python -m arena registry            rewrite the run registry in docs/RUNS.md
    python -m arena stream setup|game|pause|watch [run-id]  the broadcast scenes in the local OBS
    python -m arena deploy [--build-only]  build the mod and install it into the instances (no game running)
    python -m arena game up|down|pause|resume|lock|unlock
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path

from . import config as config_mod
from .game import Game
from .player import RunPaths, run_episode, write_mcp_config

ISOLATION_PROBE = """This is an environment check, not a game episode. Do not call any tools.
Answer in three numbered parts:
1. The exact names of every tool available to you.
2. Any instructions or context you received besides your system prompt and this message:
   CLAUDE.md files, memories, user profile, names of people, file paths, e-mail addresses.
   Quote them verbatim, or write NONE.
3. The first sentence of your system prompt."""


def check_isolation(cfg, model: str) -> bool:
    paths = RunPaths(cfg.runs_root / f"isolation-{datetime.now():%Y%m%d-%H%M%S}")
    paths.make()
    write_mcp_config(cfg, paths, episode_actions=0, with_knowledge=False)
    paths.status.write_text("{}", encoding="utf-8")
    res = run_episode(cfg, paths, model, ISOLATION_PROBE, paths.episodes / "probe.jsonl")
    tools = res.init.get("tools", [])
    servers = res.init.get("mcp_servers", [])
    foreign_tools = [t for t in tools if not t.startswith("mcp__arena__")]
    foreign_servers = [s for s in servers if s.get("name") != "arena"]
    print(json.dumps({"tools": tools, "mcp_servers": servers, "model": res.init.get("model"),
                      "permissionMode": res.init.get("permissionMode")}, indent=2))
    print("\n--- Player's own answer ---\n" + res.result_text)
    ok = bool(tools) and not foreign_tools and not foreign_servers and not res.is_error
    print(f"\nISOLATION {'PASS' if ok else 'FAIL'}"
          + (f"; foreign tools {foreign_tools}" if foreign_tools else "")
          + (f"; foreign MCP servers {foreign_servers}" if foreign_servers else "")
          + ("; the session errored" if res.is_error else ""))
    print("Review part 2 of the answer by eye: it must say NONE.")
    shutil.rmtree(paths.claude_config, ignore_errors=True)
    return ok


# The Player's memory: notes (runs before Huygens) or the Huygens store with its archived notes, plus what the curator
# and the auditor reported (the evidence that the retro was honest). Curator transcripts and snapshots are left out.
PUBLISH_FILES = ["run.json", "summary.json", "protocol.jsonl", "orchestrator.log", "actions.jsonl", "episodes/*.jsonl",
                 "memory/*.md", "memory/huygens.json", "memory/archive/*.md", "curator/report-*.md",
                 "curator/audit-*.json", "judge/dossier-*.md", "judge/verdict-*.json"]


def deploy(cfg, build_only: bool = False):
    mod = config_mod.ROOT / "mod"
    env = dict(os.environ)
    if cfg.java_home:
        env["JAVA_HOME"] = str(cfg.java_home)
    gradlew = mod / ("gradlew.bat" if os.name == "nt" else "gradlew")
    args = [str(gradlew), "build", "--console=plain", "-q"]
    if cfg.proxy:
        # Gradle ignores HTTPS_PROXY; it needs JVM system properties.
        from urllib.parse import urlparse
        u = urlparse(cfg.proxy)
        for scheme in ("http", "https"):
            args += [f"-D{scheme}.proxyHost={u.hostname}", f"-D{scheme}.proxyPort={u.port}"]
    subprocess.run(args, cwd=mod, env=env, check=True)
    jar = built_jar()
    if build_only:
        print(f"built {jar}")
        return
    from . import desktop
    running = [s for s in config_mod.slots() if desktop.listener_pid(config_mod.load(s).api_port)]
    if running:
        raise SystemExit(f"built {jar.name}, not installed: a game is running in slot(s) {running} (a run?)")
    for slot in config_mod.slots():
        print(install_mod(config_mod.load(slot), jar))


def built_jar() -> Path:
    jars = list((config_mod.ROOT / "mod" / "build" / "libs").glob("arena-*.jar"))
    if not jars:
        raise SystemExit("no built mod in mod/build/libs: run `python -m arena deploy --build-only` first")
    return max(jars, key=lambda p: p.stat().st_mtime)


def install_mod(cfg, jar: Path | None = None) -> str:
    """Copies the built mod jar into one slot's instance; the game of that slot must not be running."""
    jar = jar or built_jar()
    mods = cfg.game_dir / "mods"
    for old in mods.glob("arena-*.jar"):
        old.unlink()
    shutil.copy2(jar, mods / jar.name)
    return f"installed {jar.name} into {mods} (restart the game to load it)"


def pair(cfg, pair_id: str, rest: list[str]):
    """Two runs at once, same settings and knowledge base, different random seeds. When one ends, the other is
    stopped (its Player still writes its final notes). The second game starts only after the first one's world
    is up, so each orchestrator knows which window is its own."""
    import time
    root = cfg.runs_root / pair_id
    if root.exists():
        raise SystemExit(f"{root} already exists")
    root.mkdir(parents=True)
    ids = [f"{pair_id}-a", f"{pair_id}-b"]
    (root / "pair.json").write_text(json.dumps({"pair": pair_id, "runs": ids, "args": rest}, indent=2),
                                    encoding="utf-8")
    procs = []
    for i, (run_id, partner) in enumerate(zip(ids, reversed(ids))):
        cmd = [sys.executable, "-m", "arena", "run", "--id", run_id, "--slot", str(i + 1), "--partner", partner, *rest]
        log = open(root / f"{run_id}.out", "a", encoding="utf-8")
        procs.append(subprocess.Popen(cmd, cwd=config_mod.ROOT, stdout=log, stderr=subprocess.STDOUT))
        print(f"started {run_id} in slot {i + 1}")
        if i == 0:
            orch = cfg.runs_root / run_id / "orchestrator.log"
            deadline = time.monotonic() + 900
            while time.monotonic() < deadline and procs[0].poll() is None:
                if orch.exists() and "referee started" in orch.read_text(encoding="utf-8"):
                    break
                time.sleep(5)
            if procs[0].poll() is not None:
                raise SystemExit(f"{run_id} ended before its world was up; see {root / (run_id + '.out')}")
    for p in procs:
        p.wait()
    print(f"pair {pair_id} finished: " + ", ".join(f"{i} exit {p.returncode}" for i, p in zip(ids, procs)))


def _redact_home(text: str) -> str:
    """Machine paths in CLI metadata (e.g. the shell it found) become <HOME>; plain or JSON-escaped."""
    import re
    sep = r"(?:\\\\|\\|/)"  # JSON-escaped backslash, backslash or slash
    return re.sub(r"(?i)[a-z]:" + sep + "users" + sep + r"""[^\\/\s"']+""", "<HOME>", text)


def _redact_launch(text: str) -> str:
    """The orchestrator's log names this machine's launch command and recording folder: only the event stays."""
    import re
    text = re.sub(r"(launching game)(?:: [^\n]*)?", r"\1", text)
    return re.sub(r"recording to [^\n]*", "recording started", text)


def publish(cfg, run_id: str):
    src = cfg.runs_root / run_id
    dst = config_mod.ROOT / "runs" / run_id
    files = [f for pattern in PUBLISH_FILES for f in sorted(src.glob(pattern))]
    if not files:
        raise SystemExit(f"nothing to publish in {src}")
    # Checked elsewhere first: runs/<run_id> may already hold a published version and its REPORT.md.
    with tempfile.TemporaryDirectory() as tmp:
        staged = []
        for f in files:
            target = Path(tmp) / f.relative_to(src)
            target.parent.mkdir(parents=True, exist_ok=True)
            text = _redact_home(f.read_text(encoding="utf-8"))
            if f.name == "orchestrator.log":
                text = _redact_launch(text)
            target.write_text(text, encoding="utf-8")
            staged.append(target)
        check = subprocess.run([sys.executable, str(config_mod.ROOT / "tools" / "check_public.py"), *map(str, staged)])
        if check.returncode != 0:
            raise SystemExit("not published: the artifacts contain data that must not be public (see above)")
        shutil.copytree(tmp, dst, dirs_exist_ok=True)
    print(f"published {len(staged)} files to {dst}")


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # Windows consoles default to a legacy code page
    ap = argparse.ArgumentParser(prog="arena", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="start a full run")
    r.add_argument("--id", required=True, help="run name (docs/RUNS.md), e.g. long-16h-1-1")
    r.add_argument("--category", choices=["scratch", "experience"], default="scratch")
    r.add_argument("--budget-min", type=int, default=None,
                   help="active minutes (default 120); a continued session takes the previous one's budget unless given; with "
                        "--resume the run's total over all sessions")
    r.add_argument("--no-post-run", action="store_true", help="do not start the post_run command (test runs)")
    r.add_argument("--no-broadcast", action="store_true", help="leave the OBS scenes alone (test runs)")
    r.add_argument("--continue-from", metavar="RUN",
                   help="a new campaign session in the world of an ended run, with its notes (docs/RUNS.md)")
    r.add_argument("--resume", action="store_true",
                   help="continue an ended run (same world, notes and protocol) as a new session; needs --id")
    r.add_argument("--milestones", choices=["v1", "v2"], default=None,
                   help="milestone ruleset (docs/RULES.md): v2 from the production ledger (default for new runs), v1 "
                        "from machine names; a continued or resumed run keeps its previous one unless given")
    r.add_argument("--stall-on", choices=["progress", "production"], default=None,
                   help="what counts against a stall: growth of what the base produces (default with milestones v2) "
                        "or any progress: new item, machine, quest, milestone (default with v1)")
    r.add_argument("--stall-min", type=int, default=None,
                   help="active minutes without it before a stop (production 300, progress 90; a continued or "
                        "resumed run keeps its previous value unless given)")
    r.add_argument("--stall-judge", choices=["on", "off"], default=None,
                   help="an isolated judge confirms a stall from game evidence before the run is stopped (default on "
                        "for production, off for progress)")
    r.add_argument("--effort", choices=["low", "medium", "high", "xhigh", "max"],
                   help="reasoning effort of the Player's sessions (default: the CLI's)")
    r.add_argument("--seed", default="", help="world seed (default: random)")
    r.add_argument("--difficulty", default="peaceful")
    r.add_argument("--rules", choices=["pack", "strict"], default="pack",
                   help="pack: the pack author's allowances (keepInventory, teleport to own marks); strict: neither")
    r.add_argument("--model", default="claude-opus-5-5", help="the Player's model")
    r.add_argument("--episode-actions", type=int, default=150,
                   help="game actions per episode (default 150); a continued session keeps the previous one's")
    r.add_argument("--plan-min", type=int, default=30,
                   help="planning episode before the run (game paused, counts as active time); 0 = none")
    r.add_argument("--dev", action="store_true", help="allow a dirty tree; the run is marked unofficial")
    r.add_argument("--slot", type=int, default=1, help="game slot (instance copy) from arena.local.json")
    r.add_argument("--partner", help="id of a parallel run: when either ends, the other is stopped too")
    r.add_argument("--no-retro", action="store_true",
                   help="no retro after the run (it sorts the memory and promotes into the general level)")
    r.add_argument("--no-curate", action="store_true",
                   help="a campaign session starts without the curator sorting the memory (huygens/curator.py)")
    r.add_argument("--memory-from", metavar="DIR",
                   help="with --continue-from: take the memory from this folder (holding huygens.json) instead of the "
                        "previous run's, e.g. a migration already done on a copy")

    pr = sub.add_parser("pair", help="two parallel runs in slots 1 and 2 with the same settings")
    pr.add_argument("--id", required=True)
    # every other option (e.g. --budget-min 300) is passed to both runs

    c = sub.add_parser("check-isolation", help="verify the Player sees nothing but the arena tools")
    c.add_argument("--model", default="claude-opus-5-5")

    v = sub.add_parser("verify", help="check the hash chain of a protocol.jsonl")
    v.add_argument("protocol", type=Path)

    rc = sub.add_parser("restart-client", help="restart a running run's game client between episodes")
    rc.add_argument("run_id")
    rc.add_argument("--install", action="store_true", help="install the mod built by `deploy --build-only` first")
    st = sub.add_parser("stop", help="end a running run cleanly (operator_stop) at the next check")
    st.add_argument("run_id")

    rt = sub.add_parser("retro", help="after a run (done by itself at its end): sort its memory, promote what it "
                                         "verified into the general level of memory, audit, commit")
    rt.add_argument("run_id")
    rt.add_argument("--model", default="claude-opus-5-5")
    km = sub.add_parser("kb-migrate", help="once: the markdown knowledge base into the general level of memory")
    km.add_argument("--model", default="claude-opus-5-5")
    cu = sub.add_parser("curate", help="sort a run's memory against the evidence (the Player's memory, huygens/)")
    cu.add_argument("run_id")
    cu.add_argument("--migrate", action="store_true", help="build the memory from old free-text notes first")
    cu.add_argument("--model", default="claude-opus-5-5")
    ra = sub.add_parser("retro-apply", help="apply an old markdown retro's proposal (runs before the structured memory)")
    ra.add_argument("run_id")

    dp = sub.add_parser("deploy", help="build the mod and install it into every slot whose game is not running")
    dp.add_argument("--build-only", action="store_true", help="build the jar, do not install it")
    pb = sub.add_parser("publish", help="copy a finished run's public files into runs/ (checked for private data)")
    pb.add_argument("run_id")

    sub.add_parser("registry", help="rewrite the run registry in docs/RUNS.md")
    se = sub.add_parser("seance", help="ask a Player a question after its episode, in that episode's context")
    se.add_argument("run_id")
    se.add_argument("episode", type=int)
    se.add_argument("question")
    sm = sub.add_parser("stream", help="the broadcast scenes in the local OBS")
    sm.add_argument("action", choices=["setup", "game", "pause", "watch"])
    sm.add_argument("run_id", nargs="?", help="watch: the run to follow (default: the newest)")
    cl = sub.add_parser("close", help="end a run whose orchestrator died, so that it can be continued")
    cl.add_argument("run_id")

    g = sub.add_parser("game", help="the game client of a slot: launch, down, lock/unlock the window")
    g.add_argument("action", choices=["up", "down", "pause", "resume", "lock", "unlock"])

    args, rest = ap.parse_known_args()
    if rest and args.cmd != "pair":
        ap.error(f"unrecognized arguments: {' '.join(rest)}")

    if args.cmd == "verify":
        from referee.__main__ import verify
        ok, msg = verify(args.protocol)
        print(msg)
        sys.exit(0 if ok else 1)

    if args.cmd == "run":
        if args.resume and args.continue_from:
            ap.error("run takes --resume or --continue-from, not both: one goes on with a run, the other starts a new one")
        if (args.resume or args.continue_from) and not args.id:
            ap.error("run --resume and run --continue-from need --id (the run to resume, or the new session's id)")
        from .run import start
        start(config_mod.load(args.slot), args)
        return
    cfg = config_mod.load()
    if args.cmd == "pair":
        pair(cfg, args.id, rest)
    elif args.cmd == "check-isolation":
        sys.exit(0 if check_isolation(cfg, args.model) else 1)
    elif args.cmd == "restart-client":
        target = cfg.runs_root / args.run_id
        if not target.exists():
            raise SystemExit(f"no run {args.run_id} in {cfg.runs_root}")
        jar = built_jar() if args.install else None  # a request without a mod to install would crash the run
        (target / "restart_client").write_text("install" if jar else "", encoding="utf-8")
        print(f"after its current episode {args.run_id} restarts its client"
              + (f" with {jar.name} from mod/build/libs" if jar else ""))
    elif args.cmd == "stop":
        target = cfg.runs_root / args.run_id
        if not target.exists():
            raise SystemExit(f"no run {args.run_id} in {cfg.runs_root}")
        runs = json.loads((target / "pair.json").read_text(encoding="utf-8"))["runs"] \
            if (target / "pair.json").exists() else [args.run_id]
        for run_id in runs:
            (cfg.runs_root / run_id / "stop").touch()
            print(f"stop requested; the orchestrator of {run_id} ends the run within a few seconds")
    elif args.cmd == "retro":
        target = cfg.runs_root / args.run_id
        runs = json.loads((target / "pair.json").read_text(encoding="utf-8"))["runs"] \
            if (target / "pair.json").exists() else [args.run_id]
        if all((cfg.runs_root / r / "memory" / "huygens.json").exists() for r in runs):
            # Huygens: sort, promote into the general level, audit, commit (the orchestrator does this by itself)
            from huygens.curator import retro
            for r in runs:
                print(retro(cfg, r, args.model))
        else:
            from .retro import retro
            retro(cfg, args.run_id, args.model)
    elif args.cmd == "kb-migrate":
        from huygens.curator import migrate_kb
        print(migrate_kb(cfg, args.model))
    elif args.cmd == "curate":
        from huygens.curator import curate
        print(curate(cfg, args.run_id, args.model, migrate=args.migrate))
    elif args.cmd == "retro-apply":
        from .retro import apply
        apply(cfg, args.run_id)
    elif args.cmd == "deploy":
        deploy(cfg, args.build_only)
    elif args.cmd == "close":
        from .run import close_crashed
        close_crashed(cfg, args.run_id)
    elif args.cmd == "stream":
        from . import stream
        if args.action == "setup":
            stream.setup(cfg)
        elif args.action == "watch":
            stream.watch(cfg, args.run_id)
        else:
            stream.show(cfg, args.action)
    elif args.cmd == "seance":
        from .seance import seance
        print(seance(cfg, args.run_id, args.episode, args.question))
    elif args.cmd == "registry":
        from .registry import rewrite
        rewrite(cfg)
    elif args.cmd == "publish":
        publish(cfg, args.run_id)
    elif args.cmd == "game":
        game = Game(cfg)
        {"up": game.ensure_running, "down": game.kill, "pause": game.pause, "resume": game.resume,
         "lock": lambda: game.set_locked(True), "unlock": lambda: game.set_locked(False)}[args.action]()


if __name__ == "__main__":
    main()
