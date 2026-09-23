"""Controlling the game client through the mod's orchestrator endpoints."""

import json
import re
import subprocess
import time
import urllib.error
import urllib.request

from .config import ROOT, Config

DETACHED = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NO_WINDOW", 0)
# The game API is on loopback: never route it through a proxy from the environment.
LOOPBACK = urllib.request.build_opener(urllib.request.ProxyHandler({}))


class Game:
    def __init__(self, cfg: Config, log=print):
        self.cfg = cfg
        self.log = log

    def api(self, method: str, path: str, body: dict | None = None, timeout: float = 10.0) -> dict | None:
        """None when the game is not reachable."""
        data = json.dumps(body).encode() if body is not None else (b"" if method == "POST" else None)
        req = urllib.request.Request(self.cfg.api + path, data=data, method=method,
                                     headers={"Content-Type": "application/json"})
        try:
            with LOOPBACK.open(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            return json.loads(e.read().decode("utf-8") or "{}") | {"http": e.code}
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            return None

    def wait(self, what: str, predicate, timeout: float, every: float = 2.0):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            value = predicate()
            if value:
                return value
            time.sleep(every)
        raise TimeoutError(f"timed out after {timeout:.0f}s waiting for {what}")

    def state(self) -> dict | None:
        return self.api("GET", "/state")

    def launch(self):
        self.log(f"launching game: {' '.join(self.cfg.launch_command)}")
        subprocess.Popen(self.cfg.launch_command, cwd=ROOT, creationflags=DETACHED,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def ensure_running(self, timeout: float = 300):
        """Game up and the arena API answering; launches it if needed."""
        if self.api("GET", "/ping") is None:
            self.launch()
            self.wait("arena API", lambda: self.api("GET", "/ping"), timeout, every=3)

    def at_title(self) -> bool:
        s = self.state()
        return bool(s and not s.get("inWorld") and (s.get("screen") or {}).get("type") == "TitleScreen")

    def in_world(self) -> bool:
        s = self.api("GET", "/ping")
        return bool(s and s.get("inWorld"))

    def create_world(self, world: str, seed: str, difficulty: str, timeout: float = 600) -> dict:
        self.wait("title screen", self.at_title, 180)
        res = self.api("POST", "/world/create", {"world": world, "seed": seed, "difficulty": difficulty})
        if not res or not res.get("ok"):
            raise RuntimeError(f"world creation refused: {res}")
        self.wait("world to load", self.in_world, timeout, every=3)
        return res

    def load_world(self, world: str, timeout: float = 600):
        self.wait("title screen", self.at_title, 180)
        res = self.api("POST", "/world/load", {"world": world})
        if not res or not res.get("ok"):
            raise RuntimeError(f"world load refused: {res}")
        self.wait("world to load", self.in_world, timeout, every=3)

    def _paused(self) -> bool | None:
        snap = self.api("GET", "/referee/snapshot", timeout=15)
        return snap.get("paused") if snap and snap.get("inWorld") else None

    def _set_paused(self, paused: bool, attempts: int = 5) -> bool:
        """Pause or resume and confirm it; a loading screen can swallow the first request."""
        for _ in range(attempts):
            self.api("POST", "/game/pause" if paused else "/game/resume")
            time.sleep(1.0)
            if self._paused() == paused:
                return True
        self.log(f"warning: could not confirm game {'pause' if paused else 'resume'}")
        return False

    def pause(self):
        return self._set_paused(True)

    def resume(self):
        return self._set_paused(False)

    def kill(self):
        """Kills whatever process listens on the API port (the game client)."""
        out = subprocess.run(["netstat", "-ano", "-p", "TCP"], capture_output=True, text=True).stdout
        pids = {m.group(1) for m in re.finditer(rf"127\.0\.0\.1:{self.cfg.api_port}\s+\S+\s+LISTENING\s+(\d+)", out)}
        for pid in pids:
            self.log(f"killing game pid {pid}")
            subprocess.run(["taskkill", "/PID", pid, "/T", "/F"], capture_output=True)
