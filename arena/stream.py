"""The broadcast: OBS scenes that show only the game window, and a pause screen between episodes.

    python -m arena stream setup     create or refresh the arena's scenes in the local OBS
    python -m arena stream game      show the game
    python -m arena stream pause     show the pause screen
"""

from .config import Config
from .obs import Obs, ObsError

GAME_SCENE = "Arena · Game"
PAUSE_SCENE = "Arena · Pause"
WINDOW = "Arena · game window"
# obs-websocket's window string is title:class:executable, with ':' in a part written as #3A.
WINDOW_MATCH = "GregTech Community Pack Modern:GLFW30:java.exe"
WIDTH, HEIGHT, FPS = 1280, 720, 30  # the game window's own size: no scaling anywhere
BG = 0xFF1E1A16  # ABGR
TEXT_FONT = {"face": "Segoe UI", "size": 44, "style": "Regular", "flags": 0}


def _obs(cfg: Config) -> Obs:
    if not cfg.obs:
        raise SystemExit('no "obs" settings in arena.local.json')
    return Obs(cfg.obs)


def _ensure_scene(obs: Obs, name: str):
    if name not in {s["sceneName"] for s in obs.call("GetSceneList")["scenes"]}:
        obs.call("CreateScene", sceneName=name)


def _ensure_input(obs: Obs, scene: str, name: str, kind: str, settings: dict) -> int:
    existing = {i["inputName"] for i in obs.call("GetInputList")["inputs"]}
    if name in existing:
        obs.call("SetInputSettings", inputName=name, inputSettings=settings, overlay=True)
        items = {i["sourceName"]: i["sceneItemId"] for i in obs.call("GetSceneItemList", sceneName=scene)["sceneItems"]}
        if name in items:
            return items[name]
        return obs.call("CreateSceneItem", sceneName=scene, sourceName=name)["sceneItemId"]
    return obs.call("CreateInput", sceneName=scene, inputName=name, inputKind=kind, inputSettings=settings)["sceneItemId"]


def _fill(obs: Obs, scene: str, item: int):
    obs.call("SetSceneItemTransform", sceneName=scene, sceneItemId=item, sceneItemTransform={
        "positionX": 0, "positionY": 0, "boundsType": "OBS_BOUNDS_SCALE_INNER", "boundsAlignment": 0,
        "boundsWidth": WIDTH, "boundsHeight": HEIGHT, "alignment": 5})


def _centre_text(obs: Obs, scene: str, name: str, text: str):
    item = _ensure_input(obs, scene, name, "text_gdiplus_v3",
                         {"text": text, "font": TEXT_FONT, "color": 0xFFE8E8E8, "align": "center",
                          "valign": "center", "extents": True, "extents_cx": WIDTH - 160, "extents_cy": HEIGHT - 160,
                          "extents_wrap": True})
    obs.call("SetSceneItemTransform", sceneName=scene, sceneItemId=item, sceneItemTransform={
        "positionX": 80, "positionY": 80, "alignment": 5, "boundsType": "OBS_BOUNDS_NONE"})


def _order(obs: Obs, scene: str, names: list[str]):
    """Bottom to top."""
    items = {i["sourceName"]: i["sceneItemId"] for i in obs.call("GetSceneItemList", sceneName=scene)["sceneItems"]}
    for index, name in enumerate(names):
        obs.call("SetSceneItemIndex", sceneName=scene, sceneItemId=items[name], sceneItemIndex=index)


def setup(cfg: Config):
    with _obs(cfg) as obs:
        if not obs.call("GetStreamStatus")["outputActive"]:
            obs.call("SetVideoSettings", baseWidth=WIDTH, baseHeight=HEIGHT, outputWidth=WIDTH, outputHeight=HEIGHT,
                     fpsNumerator=FPS, fpsDenominator=1)
        # The global desktop and microphone sources would put the host's own sound and voice on air.
        for i in obs.call("GetInputList")["inputs"]:
            if i["inputKind"] in ("wasapi_output_capture", "wasapi_input_capture"):
                obs.call("SetInputMute", inputName=i["inputName"], inputMuted=True)
        for scene in (GAME_SCENE, PAUSE_SCENE):
            _ensure_scene(obs, scene)
            _fill(obs, scene, _ensure_input(obs, scene, f"{scene} · background", "color_source_v3",
                                            {"color": BG, "width": WIDTH, "height": HEIGHT}))
        # Under the window: seen only while there is no game window (a client restart, between sessions).
        _centre_text(obs, GAME_SCENE, "Arena · no window", "GregTech Arena\n\nThe game is restarting…")
        _fill(obs, GAME_SCENE, _ensure_input(obs, GAME_SCENE, WINDOW, "window_capture",
                                             {"window": WINDOW_MATCH, "method": 2, "priority": 2, "cursor": False,
                                              "client_area": True, "compatibility": False}))
        _order(obs, GAME_SCENE, [f"{GAME_SCENE} · background", "Arena · no window", WINDOW])
        _centre_text(obs, PAUSE_SCENE, "Arena · pause text",
                     "GregTech Arena\n\nPause: the Player is between episodes\n(reading its notes, planning, or waiting "
                     "for the network)")
        _order(obs, PAUSE_SCENE, [f"{PAUSE_SCENE} · background", "Arena · pause text"])
        obs.call("SetCurrentProgramScene", sceneName=GAME_SCENE)
    print(f"OBS scenes ready: {GAME_SCENE}, {PAUSE_SCENE}; desktop sound and microphone muted")


def show(cfg: Config, what: str):
    with _obs(cfg) as obs:
        obs.call("SetCurrentProgramScene", sceneName=GAME_SCENE if what == "game" else PAUSE_SCENE)


__all__ = ["setup", "show", "ObsError"]
