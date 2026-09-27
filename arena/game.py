"""Controlling the game client through the mod's orchestrator endpoints."""

import json
import os
import subprocess
import time
import urllib.error
import urllib.request

from . import desktop
from .config import ROOT, Config

DETACHED = getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NO_WINDOW", 0)
# The game API is on loopback: never route it through a proxy from the environment.
LOOPBACK = urllib.request.build_opener(urllib.request.ProxyHandler({}))


class Game:
    def __init__(self, cfg: Config, log=print):
        self.cfg = cfg
        self.log = log
        # While True, the game window gets no mouse/keyboard input from the person at the computer.
        self.locked = False
        self._placed: set[int] = set()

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

    # ------------------------------------------------------------ window

    def _window(self, hwnd: int):
        w = self.cfg.window
        if hwnd not in self._placed:
            desktop.place(hwnd, w["corner"], w["width"], w["height"])
            self._placed.add(hwnd)
        desktop.lock_input(hwnd, self.locked)

    def guard_window(self):
        """Keeps the game window in its corner and its input locked/unlocked as required."""
        pid = desktop.listener_pid(self.cfg.api_port)
        if pid:
            for hwnd in desktop.java_windows(pid):
                self._window(hwnd)

    def window_handle(self) -> int | None:
        pid = desktop.listener_pid(self.cfg.api_port)
        return next(iter(desktop.java_windows(pid)), None) if pid else None

    def set_locked(self, locked: bool):
        self.locked = locked
        self.guard_window()

    # ------------------------------------------------------------ lifecycle

    def launch(self, timeout: float = 300, on_window=None, env: dict | None = None):
        """Starts the game and waits for the API. Keeps the window in its corner and hands focus back.

        `on_window(hwnd)` is called once, as soon as the game window appears (e.g. to start recording
        before anything else happens).
        """
        self.log(f"launching game: {' '.join(self.cfg.launch_command)}")
        focus = desktop.foreground()
        before = desktop.java_windows()
        subprocess.Popen(self.cfg.launch_command, cwd=ROOT, creationflags=DETACHED,
                         env=os.environ | (env or {}), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        deadline = time.monotonic() + timeout
        announced = False
        while time.monotonic() < deadline:
            new = desktop.java_windows() - before
            for hwnd in new:
                self._window(hwnd)
            if new and on_window and not announced:
                on_window(next(iter(new)))
                announced = True
            if new and desktop.foreground() in new:
                desktop.restore_focus(focus)
            if self.api("GET", "/ping", timeout=2):
                self.guard_window()
                return
            time.sleep(0.5)
        raise TimeoutError(f"timed out after {timeout:.0f}s waiting for the arena API")

    def ensure_running(self, timeout: float = 300, on_window=None, env: dict | None = None):
        """Game up and the arena API answering; launches it if needed."""
        if self.api("GET", "/ping") is None:
            self.launch(timeout, on_window, env)
        else:
            self.guard_window()

    def at_title(self) -> bool:
        s = self.state()
        return bool(s and not s.get("inWorld") and (s.get("screen") or {}).get("type") == "TitleScreen")

    def in_world(self) -> bool:
        s = self.api("GET", "/ping")
        return bool(s and s.get("inWorld"))

    def create_world(self, world: str, seed: str, difficulty: str, timeout: float = 600,
                     keep_inventory: bool = False) -> dict:
        self.wait("title screen", self.at_title, 180)
        res = self.api("POST", "/world/create", {"world": world, "seed": seed, "difficulty": difficulty,
                                                 "keepInventory": keep_inventory})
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
        """Kills the process listening on the API port (the game client)."""
        pid = desktop.listener_pid(self.cfg.api_port)
        if pid:
            self.log(f"killing game pid {pid}")
            subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)
        self._placed.clear()
