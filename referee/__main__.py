"""Referee: watches the world from the server side and keeps the run's official protocol.

    python -m referee --run-dir <run> --port 25590

Independent from the orchestrator and invisible to the Player. Every protocol line carries
the SHA-256 of the previous line, so the protocol cannot be edited after the fact without
breaking the chain. Stops when <run>/referee.stop appears.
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

MILESTONES = Path(__file__).resolve().parent / "milestones.json"
POLL_S = 5
LOOPBACK = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # never proxy the game API
HEARTBEAT_S = 60
# The server thread can stall for a while (chunk generation); only a lasting silence counts as lost.
UNREACHABLE_AFTER = 3
# While a world loads (a restarted client) the server answers before the player has joined: only a player missing
# for this many polls in a row is a problem (short-24h-1 got a false violation from that race).
PLAYER_MISSING_AFTER = 12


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
    """Checks the hash chain of a protocol file."""
    prev = "0" * 64
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        entry = json.loads(line)
        claimed = entry.pop("hash")
        if entry["prev"] != prev:
            return False, f"line {n}: broken link"
        if hashlib.sha256(json.dumps(entry, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest() != claimed:
            return False, f"line {n}: content does not match its hash"
        prev = claimed
    return True, "ok"


def snapshot(port: int) -> dict | None:
    try:
        with LOOPBACK.open(f"http://127.0.0.1:{port}/referee/snapshot", timeout=15) as r:
            return json.loads(r.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, ConnectionError, json.JSONDecodeError):
        return None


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
    milestones = json.loads(MILESTONES.read_text(encoding="utf-8"))
    protocol = Protocol(args.run_dir / "protocol.jsonl")
    state_file = args.run_dir / "referee_state.json"
    stop_file = args.run_dir / "referee.stop"

    state = json.loads(state_file.read_text(encoding="utf-8")) if state_file.exists() else {
        "milestones": {}, "items_seen": [], "violations": [], "progress_events": 0, "last_progress": None}
    state.setdefault("quests_done", [])
    state.setdefault("machines_seen", [])
    items_seen = set(state["items_seen"])
    machines_seen = set(state["machines_seen"])
    quests_done = set(state["quests_done"])
    commands_seen = 0
    deaths_seen = state.get("deaths", 0)
    reachable = None
    misses = 0
    player_missing = 0
    last_heartbeat = 0.0

    if protocol.seq == 0:
        protocol.write("run_start", run=run["id"], commit=run["commit"], dirty=run["dirty"],
                       category=run["category"], world=run["world"], seed=run["seed"],
                       difficulty=run["difficulty"], budget_min=run["budget_min"], model=run["model"],
                       rules=run.get("rules", "strict"), continues=run.get("continues"))
    elif run.get("sessions") and state.get("session_marked") != run["sessions"][-1].get("session"):
        # A new session of an ended run (arena run --resume): the chain goes on, marked by the session record, once
        # (a Referee restarted within the session writes nothing). After a crash the protocol has no run_end: the
        # record says so.
        session = run["sessions"][-1]
        protocol.write("session_start", session=session.get("session"), commit=session.get("commit"),
                       dirty=session.get("dirty"), knowledge_commit=session.get("knowledge_commit"),
                       budget_min=run["budget_min"],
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
        for cmd in snap["commands"][commands_seen:]:
            problems.append(f"command executed: {cmd}")
        commands_seen = len(snap["commands"])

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
                if m["id"] not in state["milestones"] and check(m, player):
                    state["milestones"][m["id"]] = {"name": m["name"], "ts": now, "game_time": snap["gameTime"]}
                    state["progress_events"] += 1
                    state["last_progress"] = now
                    protocol.write("milestone", id=m["id"], name=m["name"], game_time=snap["gameTime"])

            if time.monotonic() - last_heartbeat > HEARTBEAT_S:
                inv = sorted(f"{i['id']}x{i['count']}" for i in player["inventory"])
                protocol.write("heartbeat", game_time=snap["gameTime"], paused=snap["paused"],
                               pos=[player["x"], player["y"], player["z"]], dimension=player["dimension"],
                               inventory_sha256=hashlib.sha256("|".join(inv).encode()).hexdigest())
                last_heartbeat = time.monotonic()

        state["items_seen"] = sorted(items_seen)
        state["quests_done"] = sorted(quests_done)
        state["machines_seen"] = sorted(machines_seen)
        state_file.write_text(json.dumps(state, indent=1), encoding="utf-8")
        time.sleep(POLL_S)

    protocol.write("run_end", milestones=list(state["milestones"]), quests=len(state["quests_done"]),
                   deaths=state.get("deaths", 0),
                   violations=len(state["violations"]))


if __name__ == "__main__":
    main()
