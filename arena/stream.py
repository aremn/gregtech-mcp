"""The broadcast: OBS scenes that show only the game window, and a card while the game is not played.

    python -m arena stream setup          create or refresh the arena's scenes in the local OBS
    python -m arena stream game|pause     switch by hand
    python -m arena stream watch [RUN]    follow a run's orchestrator log (default: the newest run) and switch the
                                          scenes by themselves: the game while an episode runs, the card otherwise
"""

import re
import time
from pathlib import Path

from .config import Config
from .obs import Obs, ObsError

GAME_SCENE = "Arena · Game"
PAUSE_SCENE = "Arena · Pause"
WINDOW = "Arena · game window"
# obs-websocket's window string is title:class:executable, with ':' in a part written as #3A.
WINDOW_MATCH = "GregTech Community Pack Modern:GLFW30:java.exe"
WIDTH, HEIGHT, FPS = 1280, 720, 30  # the game window's own size: no scaling anywhere
SOUND = "Arena · game sound"
# The game plays into this output device (soundDevice in the instances' options.txt) and OBS listens to it: an
# output nobody hears, so the host is not disturbed and nothing else of the computer gets on air.
SOUND_DEVICE = "Steam Streaming Speakers"
SOUND_DB = -14.0  # block breaking peaked into the yellow at 0 dB (set by ear on the first live session)

# Colours are ABGR.
BG = 0xFF1D1816
ACCENT = 0xFF3DA3E8  # amber
TITLE_COLOUR, TEXT_COLOUR, DIM_COLOUR = 0xFFF2F2F2, 0xFFCFCFCF, 0xFF8A8A8A
FONT = "Segoe UI"

# The last matching line of the orchestrator log decides what is on air. (pattern, scene, card text)
STATES = [
    (r"episode \d+ starting|network back; game resumed", "game", None),
    (r"launching game|restarting the client|game unreachable", "game", None),  # no window: the game card shows
    (r"paused until the Player starts", "pause", "Loading the world…"),
    (r"curator: (migrating|sorting)", "pause", "Between sessions: the Player's memory is being sorted\n(game paused; "
                                               "this time is not counted)"),
    (r"stall judge: reviewing", "pause", "Between episodes: the referee reviews the session\n(game paused; this time "
                                         "is not counted)"),
    (r"planning episode starting", "pause", "The Player is planning this session\n(game paused while it reads its "
                                            "memory, the quest book and the recipes)"),
    # No card between episodes: the next one starts within a second or two, a card there only flickered.
    (r"the Claude API is unreachable", "pause", "Waiting for the network\n(game paused; this time is not counted)"),
    (r"rate limited; game paused, waiting (\d+) min", "pause", "Usage limit reached\n(game paused, back in about "
                                                               "{0} min; this time is not counted)"),
    (r"run finished|run closed after", "pause", "This session is over\n(the next one continues the same world)"),
]


def _obs(cfg: Config) -> Obs:
    if not cfg.obs:
        raise SystemExit('no "obs" settings in arena.local.json')
    return Obs(cfg.obs)


def _ensure_scene(obs: Obs, name: str):
    if name not in {s["sceneName"] for s in obs.call("GetSceneList")["scenes"]}:
        obs.call("CreateScene", sceneName=name)


def _ensure_input(obs: Obs, scene: str, name: str, kind: str, settings: dict) -> int:
    if name in {i["inputName"] for i in obs.call("GetInputList")["inputs"]}:
        obs.call("SetInputSettings", inputName=name, inputSettings=settings, overlay=True)
        items = {i["sourceName"]: i["sceneItemId"] for i in obs.call("GetSceneItemList", sceneName=scene)["sceneItems"]}
        if name in items:
            return items[name]
        return obs.call("CreateSceneItem", sceneName=scene, sourceName=name)["sceneItemId"]
    return obs.call("CreateInput", sceneName=scene, inputName=name, inputKind=kind, inputSettings=settings)["sceneItemId"]


def _place(obs: Obs, scene: str, item: int, x: float, y: float, **extra):
    obs.call("SetSceneItemTransform", sceneName=scene, sceneItemId=item, sceneItemTransform={
        "positionX": x, "positionY": y, "alignment": 5, "boundsType": "OBS_BOUNDS_NONE", **extra})


def _text(obs: Obs, scene: str, name: str, text: str, size: int, colour: int, y: int, height: int, bold=False):
    item = _ensure_input(obs, scene, name, "text_gdiplus_v3", {
        "text": text, "font": {"face": FONT, "size": size, "style": "Bold" if bold else "Regular", "flags": int(bold)},
        "color": colour, "align": "center", "valign": "center", "extents": True, "extents_cx": WIDTH - 160,
        "extents_cy": height, "extents_wrap": True})
    _place(obs, scene, item, 80, y)


def _card(obs: Obs, scene: str, prefix: str, status: str):
    """Background, title, an accent rule, a status line and a footer."""
    bg = _ensure_input(obs, scene, f"{prefix} · background", "color_source_v3",
                       {"color": BG, "width": WIDTH, "height": HEIGHT})
    _place(obs, scene, bg, 0, 0)
    _text(obs, scene, f"{prefix} · title", "GregTech Arena", 78, TITLE_COLOUR, 170, 110, bold=True)
    rule = _ensure_input(obs, scene, f"{prefix} · rule", "color_source_v3", {"color": ACCENT, "width": 140, "height": 5})
    _place(obs, scene, rule, (WIDTH - 140) / 2, 300)
    _text(obs, scene, f"{prefix} · status", status, 34, TEXT_COLOUR, 330, 170)
    _text(obs, scene, f"{prefix} · footer", "An AI plays GregTech CEu Modern from scratch", 22, DIM_COLOUR,
          HEIGHT - 80, 40)


def _order(obs: Obs, scene: str, names: list[str]):
    """Bottom to top; items not named keep their place above."""
    items = {i["sourceName"]: i["sceneItemId"] for i in obs.call("GetSceneItemList", sceneName=scene)["sceneItems"]}
    for index, name in enumerate(n for n in names if n in items):
        obs.call("SetSceneItemIndex", sceneName=scene, sceneItemId=items[name], sceneItemIndex=index)


def setup(cfg: Config):
    with _obs(cfg) as obs:
        if not obs.call("GetStreamStatus")["outputActive"]:
            obs.call("SetVideoSettings", baseWidth=WIDTH, baseHeight=HEIGHT, outputWidth=WIDTH, outputHeight=HEIGHT,
                     fpsNumerator=FPS, fpsDenominator=1)
        # The global desktop and microphone sources would put the host's own sound and voice on air.
        for i in obs.call("GetInputList")["inputs"]:
            if i["inputKind"] in ("wasapi_output_capture", "wasapi_input_capture") and i["inputName"] != SOUND:
                obs.call("SetInputMute", inputName=i["inputName"], inputMuted=True)
        for scene in (GAME_SCENE, PAUSE_SCENE):
            _ensure_scene(obs, scene)
        # Under the window: seen only while there is no game window (a client restart, between sessions).
        _card(obs, GAME_SCENE, "Arena · game card", "The game is starting…")
        window = _ensure_input(obs, GAME_SCENE, WINDOW, "window_capture",
                               {"window": WINDOW_MATCH, "method": 2, "priority": 2, "cursor": False,
                                "client_area": True, "compatibility": False})
        obs.call("SetSceneItemTransform", sceneName=GAME_SCENE, sceneItemId=window, sceneItemTransform={
            "positionX": 0, "positionY": 0, "alignment": 5, "boundsType": "OBS_BOUNDS_SCALE_INNER",
            "boundsAlignment": 0, "boundsWidth": WIDTH, "boundsHeight": HEIGHT})
        card = [f"Arena · game card · {p}" for p in ("background", "rule", "title", "status", "footer")]
        _order(obs, GAME_SCENE, card + [WINDOW])
        _card(obs, PAUSE_SCENE, "Arena · pause card", "Pause")
        _sound(obs)
        # Items of the first version of these scenes.
        for old in ("Arena · Game · background", "Arena · Pause · background", "Arena · no window", "Arena · pause text"):
            if old in {i["inputName"] for i in obs.call("GetInputList")["inputs"]}:
                obs.call("RemoveInput", inputName=old)
        obs.call("SetCurrentProgramScene", sceneName=GAME_SCENE)
    print(f"OBS scenes ready: {GAME_SCENE}, {PAUSE_SCENE}; desktop sound and microphone muted")


def _sound(obs: Obs):
    """A capture of the game's output device in both scenes (one source: it keeps playing across a switch)."""
    devices = [d for d in obs.call("GetInputPropertiesListPropertyItems", inputName=_any_output(obs),
                                   propertyName="device_id")["propertyItems"] if SOUND_DEVICE in d["itemName"]]
    if not devices:
        # The source without a device of its own would put the host's desktop sound on air.
        if SOUND in {i["inputName"] for i in obs.call("GetInputList")["inputs"]}:
            obs.call("RemoveInput", inputName=SOUND)
        print(f"no output device named like {SOUND_DEVICE!r}: the broadcast has no game sound")
        return
    for scene in (GAME_SCENE, PAUSE_SCENE):
        _ensure_input(obs, scene, SOUND, "wasapi_output_capture", {"device_id": devices[0]["itemValue"]})
    obs.call("SetInputMute", inputName=SOUND, inputMuted=False)
    obs.call("SetInputVolume", inputName=SOUND, inputVolumeDb=SOUND_DB)
    print(f"game sound: {devices[0]['itemName']}")


def _any_output(obs: Obs) -> str:
    for i in obs.call("GetInputList")["inputs"]:
        if i["inputKind"] == "wasapi_output_capture":
            return i["inputName"]
    obs.call("CreateInput", sceneName=PAUSE_SCENE, inputName=SOUND, inputKind="wasapi_output_capture",
             inputSettings={})
    return SOUND


def show(cfg: Config, what: str, status: str | None = None):
    with _obs(cfg) as obs:
        _show(obs, what, status)


def _show(obs: Obs, what: str, status: str | None):
    if status is not None:
        obs.call("SetInputSettings", inputName="Arena · pause card · status", inputSettings={"text": status},
                 overlay=True)
    obs.call("SetCurrentProgramScene", sceneName=GAME_SCENE if what == "game" else PAUSE_SCENE)


def state_of(log_text: str) -> tuple[str, str | None]:
    """What the broadcast shows for an orchestrator log: the state of its last line that means something."""
    for line in reversed(log_text.splitlines()):
        for pattern, scene, card in STATES:
            m = re.search(pattern, line)
            if m:
                return scene, card.format(*m.groups()) if card else None
    return "pause", "Starting…"


def _newest_log(cfg: Config) -> Path | None:
    logs = list(cfg.runs_root.glob("*/orchestrator.log"))
    return max(logs, key=lambda p: p.stat().st_mtime) if logs else None


def watch(cfg: Config, run_id: str | None = None, poll_s: float = 2.0):
    """Runs until stopped. Survives OBS being closed or restarted, and a new session starting (without a run id it
    follows whichever run's log was written last)."""
    shown = None
    obs = None
    while True:
        log = cfg.runs_root / run_id / "orchestrator.log" if run_id else _newest_log(cfg)
        if log is not None and log.exists():
            wanted = state_of(log.read_text(encoding="utf-8", errors="replace"))
            if (log, wanted) != shown:
                try:
                    obs = obs or _obs(cfg)
                    _show(obs, *wanted)
                    shown = (log, wanted)
                    print(f"{time.strftime('%H:%M:%S')} {log.parent.name}: {wanted[0]}"
                          + (f" ({wanted[1].splitlines()[0]})" if wanted[1] else ""), flush=True)
                except (ObsError, OSError, TimeoutError) as e:
                    print(f"{time.strftime('%H:%M:%S')} OBS not reachable ({e}); retrying", flush=True)
                    obs = None
                    time.sleep(10)
                except Exception as e:  # noqa: BLE001 - a dropped websocket; reconnect on the next change
                    print(f"{time.strftime('%H:%M:%S')} OBS connection lost ({type(e).__name__}); reconnecting",
                          flush=True)
                    obs = None
                    time.sleep(10)
        time.sleep(poll_s)
