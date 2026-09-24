"""Screen recording of a run: ffmpeg capturing the game window (Windows Graphics Capture).

Captures the window itself, so other windows on top of it do not end up in the video and the
game does not need focus. Optional: enabled by a "recording" section in arena.local.json:

    "recording": {"ffmpeg": "path/to/ffmpeg.exe", "dir": "E:/arena-recordings", "fps": 30, "crf": 18, "preset": "faster"}
"""

import subprocess
from pathlib import Path

from .config import ROOT


class Recorder:
    def __init__(self, settings: dict | None, run_id: str, log=print):
        self.settings = settings or {}
        self.run_id = run_id
        self.log = log
        self.proc: subprocess.Popen | None = None
        self.part = 0
        self.hwnd: int | None = None
        self.files: list[str] = []

    @property
    def enabled(self) -> bool:
        return bool(self.settings.get("ffmpeg") and self.settings.get("dir"))

    def start(self, hwnd: int | None):
        """Starts a new segment for the given window; a no-op when recording is not configured."""
        if not self.enabled:
            return
        if not hwnd:
            self.log("recording: game window not found, not recording")
            return
        self.stop()
        self.hwnd = hwnd
        self.part += 1
        out_dir = Path(self.settings["dir"])
        out_dir.mkdir(parents=True, exist_ok=True)
        out = out_dir / (f"{self.run_id}.mp4" if self.part == 1 else f"{self.run_id}-part{self.part}.mp4")
        ffmpeg = Path(self.settings["ffmpeg"])
        if not ffmpeg.is_absolute():
            ffmpeg = ROOT / ffmpeg
        fps = int(self.settings.get("fps", 30))
        # gfxcapture needs a D3D11 device; width/height -2 keeps even sizes for yuv420p.
        graph = (f"gfxcapture=hwnd={hwnd}:max_framerate={fps}:capture_cursor=0:width=-2:height=-2,"
                 "hwdownload,format=bgra,format=yuv420p")
        cmd = [str(ffmpeg), "-hide_banner", "-loglevel", "error", "-y",
               "-init_hw_device", "d3d11va=d3d", "-filter_hw_device", "d3d",
               "-filter_complex", graph,
               # Near-lossless enough to survive YouTube's re-encode; keyframe every 2 s for seeking.
               "-c:v", "libx264", "-preset", self.settings.get("preset", "faster"),
               "-crf", str(self.settings.get("crf", 18)), "-g", str(fps * 2), "-r", str(fps),
               "-movflags", "+frag_keyframe+empty_moov",  # a crash still leaves a playable file
               str(out)]
        self.proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                                     stderr=open(out.with_suffix(".log"), "w"),
                                     creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        self.files.append(str(out))
        self.log(f"recording to {out}")

    def stop(self):
        """Asks ffmpeg to finish cleanly ('q'), kills it if it does not."""
        if not self.proc or self.proc.poll() is not None:
            self.proc = None
            return
        try:
            self.proc.stdin.write(b"q")
            self.proc.stdin.flush()
            self.proc.wait(timeout=20)
        except (OSError, subprocess.TimeoutExpired):
            self.proc.kill()
        self.proc = None
