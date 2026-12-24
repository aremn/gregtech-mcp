"""Referee: watches the world from the server side and keeps the run's official protocol.

    python -m referee --run-dir <run> --port 25590

Independent from the orchestrator and invisible to the Player. Every protocol line carries
the SHA-256 of the previous line, so an edited or missing line breaks the chain. The chain has no
secret: it does not catch someone who also rewrites every later hash. Stops when <run>/referee.stop appears.

Two sources, both read-only: a snapshot of the server state (/referee/snapshot: rules, inventory, quests, machines
running near the player) and the production ledger (/referee/ledger: every recipe a GregTech machine finished, every
craft and smelt; referee/production.py). Two milestone rulesets are computed side by side: v1 (referee/milestones.json,
from the snapshot) and v2 (referee/milestones_v2.json, from the ledger). The run's own ruleset (run.json "milestones",
v1 when absent) writes `milestone`; the other one is kept in shadow (`milestone_shadow`) for comparison.
The ledger also gives the production stall rule its signal: `growth_events` counts events that show the base can do
something new (production.growth). The stall judge's verdicts (<run>/judge/verdict-<n>.json, written by the
orchestrator) are copied into the protocol as `judge`, so the protocol keeps a single writer.
"""

import argparse
import hashlib
import json
import re
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

from referee.production import Ledger

HERE = Path(__file__).resolve().parent
MILESTONES = HERE / "milestones.json"
MILESTONE_FILES = {"v1": MILESTONES, "v2": HERE / "milestones_v2.json"}
POLL_S = 5
LOOPBACK = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # never proxy the game API
HEARTBEAT_S = 60
# The server thread can stall for a while (chunk generation); only a lasting silence counts as lost.
UNREACHABLE_AFTER = 3
# While a world loads (a restarted client) the server answers before the player has joined: only a player missing
# for this many polls in a row is a problem (short-24h-1 got a false violation from that race).
PLAYER_MISSING_AFTER = 12
# Machines running near the player for this long with no finished recipe in the ledger: its hook is not working.
LEDGER_SILENT_S = 600
LEDGER_READS_PER_POLL = 20  # the mod returns at most 5000 events per read


class Protocol:
    def __init__(self, path: Path):
        self.path = path
        self.prev = "0" * 64
        self.seq = 0
        self.last_kind = None
        if path.exists():  # resume after a referee restart
            for line in path.read_text(encoding="utf-8").splitlines():
                entry = json.loads(line)
                self.prev, self.seq, self.last_kind = entry["hash"], entry["seq"], entry["type"]

    def write(self, kind: str, **data):
        self.seq += 1
        entry = {"seq": self.seq, "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                 "type": kind, "data": data, "prev": self.prev}
        body = json.dumps(entry, sort_keys=True, ensure_ascii=False)
        entry["hash"] = hashlib.sha256(body.encode("utf-8")).hexdigest()
        self.prev = entry["hash"]
        with open(self.path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def verify(path: Path) -> tuple[bool, str]:
    """Checks the hash chain of a protocol file. A file cut at the end has a valid chain, but no run_end."""
    prev, kind = "0" * 64, None
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        entry = json.loads(line)
        claimed = entry.pop("hash")
        if entry["prev"] != prev:
            return False, f"line {n}: broken link"
        if hashlib.sha256(json.dumps(entry, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest() != claimed:
            return False, f"line {n}: content does not match its hash"
        prev, kind = claimed, entry["type"]
    return True, "ok" if kind == "run_end" else "ok, but there is no run_end: the run crashed or the end was cut"


def snapshot(port: int) -> dict | None:
    try:
        with LOOPBACK.open(f"http://127.0.0.1:{port}/referee/snapshot", timeout=15) as r:
            return json.loads(r.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, ConnectionError, json.JSONDecodeError):
        return None


def ledger(port: int, since: int) -> dict | None:
    try:
        with LOOPBACK.open(f"http://127.0.0.1:{port}/referee/ledger?since={since}", timeout=15) as r:
            return json.loads(r.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, ConnectionError, json.JSONDecodeError):
        return None


def milestone_ruleset(state: dict, ruleset: str):
    """The run's ruleset owns state["milestones"], the other one state["milestones_shadow"]. A campaign session that
    changes the ruleset swaps them: the old ruleset's milestones go into shadow (never awarded twice), the new one
    goes on from what it had in shadow (nothing, for sessions played before the ledger existed)."""
    state.setdefault("milestones", {})
    state.setdefault("milestones_shadow", {})
    if state.get("milestones_ruleset", "v1") != ruleset:
        state["milestones"], state["milestones_shadow"] = state["milestones_shadow"], state["milestones"]
    state["milestones_ruleset"] = ruleset


def check(milestone: dict, player: dict) -> bool:
    c = milestone["check"]
    if c["type"] == "inventory":
        rx = re.compile(c["match"])
        return sum(i["count"] for i in player["inventory"] if rx.search(i["id"])) >= c.get("min", 1)
    if c["type"] == "quest":
        return c["id"] in player.get("questsCompleted", [])
    if c["type"] == "machine_working":
        rx = re.compile(c["match"])
        return any(rx.search(m) for m in player.get("machinesWorking", []))
    raise ValueError(f"unknown check type {c['type']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", required=True, type=Path)
    ap.add_argument("--port", type=int, default=25590)
    ap.add_argument("--player", default="Claude")
    args = ap.parse_args()

    run = json.loads((args.run_dir / "run.json").read_text(encoding="utf-8"))
    ruleset = run.get("milestones", "v1")
    milestones = json.loads(MILESTONE_FILES["v1"].read_text(encoding="utf-8"))
    milestones_v2 = json.loads(MILESTONE_FILES["v2"].read_text(encoding="utf-8"))
    protocol = Protocol(args.run_dir / "protocol.jsonl")
    state_file = args.run_dir / "referee_state.json"
    stop_file = args.run_dir / "referee.stop"

    state = json.loads(state_file.read_text(encoding="utf-8")) if state_file.exists() else {
        "milestones": {}, "items_seen": [], "violations": [], "progress_events": 0, "last_progress": None}
    state.setdefault("quests_done", [])
    state.setdefault("machines_seen", [])
    state.setdefault("growth_events", 0)
    state.setdefault("judge_seen", [])
    milestone_ruleset(state, ruleset)
    production = Ledger(state.setdefault("ledger", {}), milestones_v2)
    items_seen = set(state["items_seen"])
    machines_seen = set(state["machines_seen"])
    quests_done = set(state["quests_done"])
    deaths_seen = state.get("deaths", 0)
    reachable = None
    misses = 0
    player_missing = 0
    last_heartbeat = 0.0
    ledger_read = False      # the ledger was read by this process (a new boot after that is a client restart)
    working_since = None     # machines seen running near the player since (monotonic)
    last_recipe = time.monotonic()

    def now_ts() -> str:
        return datetime.now(timezone.utc).isoformat(timespec="seconds")

    def grow(what: str):
        state["growth_events"] += 1
        state["last_growth"] = {"what": what, "ts": now_ts()}

    def award(rs: str, mid: str, name: str, game_time):
        """A milestone of ruleset `rs`: the run's own, or one kept in shadow. Either is growth."""
        active = rs == ruleset
        book = state["milestones"] if active else state["milestones_shadow"]
        if mid in book:
            return
        book[mid] = {"name": name, "ts": now_ts(), "game_time": game_time}
        if active:
            state["progress_events"] += 1
            state["last_progress"] = now_ts()
        protocol.write("milestone" if active else "milestone_shadow", id=mid, name=name, ruleset=rs,
                       game_time=game_time)
        grow(f"milestone {mid} ({rs})")

    def v2_book() -> dict:
        return state["milestones"] if ruleset == "v2" else state["milestones_shadow"]

    def v1_book() -> dict:
        return state["milestones"] if ruleset == "v1" else state["milestones_shadow"]

    def read_ledger(game_time):
        nonlocal ledger_read, last_recipe
        led = state["ledger"]
        for _ in range(LEDGER_READS_PER_POLL):
            since = led.get("seq", 0) if led.get("boot") else 0
            res = ledger(args.port, since)
            if res is None or not res.get("ok"):
                return
            if res["boot"] != led.get("boot"):
                if ledger_read and led.get("boot"):
                    # Events made between the last read and the restart are gone.
                    protocol.write("ledger_gap", reason="client restart", game_time=game_time)
                led.update({"boot": res["boot"], "seq": 0, "dropped": 0})
                if since:
                    continue  # read the new record from its start
            ledger_read = True
            if res.get("dropped", 0) > led.get("dropped", 0):
                protocol.write("ledger_gap", dropped=res["dropped"] - led.get("dropped", 0), reason="buffer overflow",
                               game_time=game_time)
                led["dropped"] = res["dropped"]
            events = res.get("events", [])
            reached = set(v2_book())
            for kind, data, is_growth in production.feed(events, reached):
                if kind == "milestone_v2":
                    award("v2", data["id"], data["name"], data["game_time"])
                    continue
                protocol.write(kind, **data)
                if is_growth:
                    grow(f"{kind} {data.get('recipe') or data.get('item')} ({data.get('tier')})")
            if any(e.get("type") == "recipe" for e in events):
                last_recipe = time.monotonic()
            if events:
                led["seq"] = events[-1]["seq"]
            if not events or led["seq"] >= res.get("seq", 0):
                return

    def judge_verdicts():
        """The orchestrator's stall judge leaves its verdicts in <run>/judge/; the protocol gets each once."""
        for f in sorted((args.run_dir / "judge").glob("verdict-*.json")):
            try:
                v = json.loads(f.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                continue
            if v.get("n") in state["judge_seen"]:
                continue
            state["judge_seen"].append(v.get("n"))
            protocol.write("judge", n=v.get("n"), verdict=v.get("verdict"), reasons=str(v.get("reasons", ""))[:500],
                           window_min=v.get("window_min"), dossier_sha256=v.get("dossier_sha256"))

    if protocol.seq == 0:
        protocol.write("run_start", run=run["id"], commit=run["commit"], dirty=run["dirty"],
                       category=run["category"], world=run["world"], seed=run["seed"],
                       difficulty=run["difficulty"], budget_min=run["budget_min"], model=run["model"],
                       rules=run.get("rules", "strict"), continues=run.get("continues"), milestones=ruleset)
    elif run.get("sessions") and state.get("session_marked") != run["sessions"][-1].get("session"):
        # A new session of an ended run (arena run --resume): the chain goes on, marked by the session record, once
        # (a Referee restarted within the session writes nothing). After a crash the protocol has no run_end: the
        # record says so.
        session = run["sessions"][-1]
        protocol.write("session_start", session=session.get("session"), commit=session.get("commit"),
                       dirty=session.get("dirty"), knowledge_commit=session.get("knowledge_commit"),
                       budget_min=run["budget_min"], milestones=ruleset,
                       previous_end="run_end" if protocol.last_kind == "run_end" else "no run_end (crashed)")
        state["session_marked"] = session.get("session")
        state_file.write_text(json.dumps(state, indent=1), encoding="utf-8")

    while not stop_file.exists():
        snap = snapshot(args.port)
        now = datetime.now(timezone.utc).isoformat(timespec="seconds")
        if snap is None or not snap.get("inWorld"):
            misses += 1
            if reachable is not False and misses >= UNREACHABLE_AFTER:
                protocol.write("world_unreachable")
                reachable = False
            time.sleep(POLL_S)
            continue
        if reachable is False:
            protocol.write("world_reachable", game_time=snap["gameTime"])
        reachable = True
        misses = 0
        if snap["world"] == run["world"]:
            try:
                read_ledger(snap["gameTime"])
            except Exception as e:  # noqa: BLE001 - a bad event must not stop the rule checks; referee.log has it
                print(f"ledger read failed: {e!r}", flush=True)
        judge_verdicts()

        # Rule checks against authoritative server state.
        problems = []
        if snap["world"] != run["world"]:
            problems.append(f"wrong world loaded: {snap['world']}")
        if snap["allowCommands"]:
            problems.append("cheats enabled on the world")
        if snap["difficulty"] != run["difficulty"]:
            problems.append(f"difficulty is {snap['difficulty']}")
        # The "pack" rules take the pack author's allowances: keepInventory and teleports to the player's own marks
        # (the mod refuses any other target); under "strict" neither is allowed.
        pack = run.get("rules", "strict") == "pack"
        if snap.get("keepInventory", False) != pack:
            problems.append(f"keepInventory is {snap.get('keepInventory')} under {run.get('rules', 'strict')} rules")
        for entry in snap.get("teleports", []):
            if entry["n"] <= state.get("teleports_seen", 0):
                continue
            state["teleports_seen"] = entry["n"]
            if entry["type"] == "teleport" and not pack:
                problems.append(f"teleport under strict rules: {entry['detail']}")
            else:
                protocol.write(entry["type"], detail=entry["detail"], game_time=snap["gameTime"])
        # The whole list each time: it starts again with every client, and a known violation is not written twice.
        problems += [f"command executed: {cmd}" for cmd in snap["commands"]]

        player = next((p for p in snap["players"] if p["name"] == args.player), None)
        player_missing = player_missing + 1 if player is None else 0
        if player_missing >= PLAYER_MISSING_AFTER:
            problems.append("player not in the world")
        elif player is not None and player["gameMode"] != "survival":
            problems.append(f"game mode {player['gameMode']}")
        for p in problems:
            if p not in state["violations"]:
                state["violations"].append(p)
                protocol.write("violation", detail=p, game_time=snap["gameTime"])

        if player is not None:
            if player.get("deaths", 0) > deaths_seen:
                deaths_seen = player["deaths"]
                state["deaths"] = deaths_seen
                protocol.write("death", total=deaths_seen, pos=[player["x"], player["y"], player["z"]],
                               game_time=snap["gameTime"])
            for item in player["inventory"]:
                if item["id"] not in items_seen:
                    items_seen.add(item["id"])
                    state["progress_events"] += 1
                    state["last_progress"] = now
                    protocol.write("new_item", item=item["id"], game_time=snap["gameTime"])
            # So is a new item made by a machine and still lying in its output (short-24h-1-5 was stopped as stalled
            # while its blast furnace had made aluminium ingots into the output bus).
            for item_id in player.get("machineOutputs", []):
                if item_id not in items_seen:
                    items_seen.add(item_id)
                    state["progress_events"] += 1
                    state["last_progress"] = now
                    protocol.write("new_item", item=item_id, source="machine output", game_time=snap["gameTime"])
            # A machine type running for the first time is progress too (building a multiblock yields no new
            # item or quest; pair-5h-1-a was stopped as stalled while assembling its blast furnace).
            for machine in player.get("machinesWorking", []):
                if machine not in machines_seen:
                    machines_seen.add(machine)
                    state["progress_events"] += 1
                    state["last_progress"] = now
                    protocol.write("machine_first_run", machine=machine, game_time=snap["gameTime"])
            for quest in player.get("questsCompleted", []):
                if quest not in quests_done:
                    quests_done.add(quest)
                    state["progress_events"] += 1
                    state["last_progress"] = now
                    protocol.write("quest", id=quest, game_time=snap["gameTime"])
            for m in milestones:
                if m["id"] not in v1_book() and check(m, player):
                    award("v1", m["id"], m["name"], snap["gameTime"])
            # A second guard on the ledger's hook: machines keep running and no recipe ever finishes.
            # A paused game finishes no recipe either, so a pause starts the wait again.
            if player.get("machinesWorking") and not snap["paused"]:
                working_since = working_since or time.monotonic()
                silent = min(time.monotonic() - working_since, time.monotonic() - last_recipe)
                if silent > LEDGER_SILENT_S and not state["ledger"].get("silent_reported"):
                    state["ledger"]["silent_reported"] = True
                    protocol.write("ledger_gap", reason="silent: machines run but no finished recipe arrives",
                                   game_time=snap["gameTime"])
            else:
                working_since = None

            if time.monotonic() - last_heartbeat > HEARTBEAT_S:
                inv = sorted(f"{i['id']}x{i['count']}" for i in player["inventory"])
                protocol.write("heartbeat", game_time=snap["gameTime"], paused=snap["paused"],
                               pos=[player["x"], player["y"], player["z"]], dimension=player["dimension"],
                               inventory_sha256=hashlib.sha256("|".join(inv).encode()).hexdigest())
                interval = production.take_interval()
                if interval:
                    protocol.write("production", game_time=snap["gameTime"], frontier=state["ledger"]["frontier"],
                                   **interval)
                last_heartbeat = time.monotonic()

        state["items_seen"] = sorted(items_seen)
        state["quests_done"] = sorted(quests_done)
        state["machines_seen"] = sorted(machines_seen)
        state_file.write_text(json.dumps(state, indent=1), encoding="utf-8")
        time.sleep(POLL_S)

    judge_verdicts()  # a verdict that ended the run
    protocol.write("run_end", milestones=list(state["milestones"]), quests=len(state["quests_done"]),
                   deaths=state.get("deaths", 0),
                   violations=len(state["violations"]), ruleset=ruleset,
                   milestones_shadow=list(state["milestones_shadow"]), growth_events=state["growth_events"])
    state_file.write_text(json.dumps(state, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
