"""Screen and sound recording of a run.

Video: ffmpeg captures the game window (Windows Graphics Capture), so other windows on top of it do
not end up in the video and the game does not need focus.

Sound: only the game's own sound, never the rest of the computer. Minecraft plays sound through
OpenAL Soft, which can be told (via the ALSOFT_CONF environment variable) to write its output to a
WAV file instead of the speakers.

The recorder only records. Each finished segment (a new one starts with every client launch) is appended to
<dir>/<run>/<run>.segments.json with its WAV and the sound's time shift; adding the sound, joining and cutting the
video are the video pipeline's job (mux_sound below), so the end of a run never waits for them.

Optional: enabled by a "recording" section in arena.local.json:

    "recording": {"ffmpeg": "path/to/ffmpeg.exe", "dir": "E:/arena-recordings", "fps": 30, "crf": 18,
                  "preset": "faster", "audio": true}

Layout: <dir>/<run>/<run>.mp4, <run>-part2.mp4 ... for the segments; sound files, ffmpeg logs and other
leftovers in <dir>/.tmp/.
"""

import json
import os
import subprocess
import time
from pathlib import Path

from .config import ROOT

AUDIO_LATE_S = 0.25  # capture latency of the picture relative to the game's sound file


class Recorder:
    def __init__(self, settings: dict | None, run_id: str, log=print):
        self.settings = settings or {}
        self.run_id = run_id
        self.log = log
        self.proc: subprocess.Popen | None = None
        self.part = 0
        self.hwnd: int | None = None
        self.files: list[str] = []
        self.video: Path | None = None
        self.video_started = 0.0
        self.pending_wav: Path | None = None   # WAV of the client about to be launched
        self.wav: Path | None = None           # WAV belonging to the current video segment

    @property
    def enabled(self) -> bool:
        return bool(self.settings.get("ffmpeg") and self.settings.get("dir"))

    @property
    def ffmpeg(self) -> Path:
        path = Path(self.settings["ffmpeg"])
        return path if path.is_absolute() else ROOT / path

    def _name(self, part: int, ext: str) -> Path:
        """Videos go into <dir>/<run>/; sound files, logs and other leftovers into <dir>/.tmp/."""
        stem = self.run_id if part == 1 else f"{self.run_id}-part{part}"
        return (self.run_dir if ext == "mp4" else self.tmp_dir) / f"{stem}.{ext}"

    @property
    def run_dir(self) -> Path:
        return Path(self.settings["dir"]) / self.run_id

    @property
    def tmp_dir(self) -> Path:
        return Path(self.settings["dir"]) / ".tmp"

    def launch_env(self) -> dict[str, str]:
        """Environment for launching the game client: routes its sound into a WAV for this segment."""
        if not self.enabled or not self.settings.get("audio", True):
            return {}
        self.tmp_dir.mkdir(parents=True, exist_ok=True)
        wav = self._name(self.part + 1, "wav")
        wav.unlink(missing_ok=True)
        ini = self.tmp_dir / f"{self.run_id}.alsoft.ini"
        ini.write_text("drivers=wave\nfrequency=48000\nchannels=stereo\nsample-type=int16\n"
                       f"[wave]\nfile={wav.as_posix()}\n", encoding="utf-8")
        self.pending_wav = wav
        return {"ALSOFT_CONF": str(ini)}

    def start(self, hwnd: int | None):
        """Starts a new video segment for the given window; a no-op when recording is not configured."""
        if not self.enabled:
            return
        if not hwnd:
            self.log("recording: game window not found, not recording")
            return
        self.stop()
        self.hwnd = hwnd
        self.part += 1
        out = self._name(self.part, "mp4")
        out.parent.mkdir(parents=True, exist_ok=True)
        self.tmp_dir.mkdir(parents=True, exist_ok=True)
        fps = int(self.settings.get("fps", 30))
        # gfxcapture needs a D3D11 device; width/height -2 keeps even sizes for yuv420p.
        graph = (f"gfxcapture=hwnd={hwnd}:max_framerate={fps}:capture_cursor=0:width=-2:height=-2,"
                 "hwdownload,format=bgra,format=yuv420p")
        cmd = [str(self.ffmpeg), "-hide_banner", "-loglevel", "error", "-y",
               "-init_hw_device", "d3d11va=d3d", "-filter_hw_device", "d3d",
               "-filter_complex", graph,
               # Near-lossless enough to survive YouTube's re-encode; keyframe every 2 s for seeking.
               "-c:v", "libx264", "-preset", self.settings.get("preset", "faster"),
               "-crf", str(self.settings.get("crf", 18)), "-g", str(fps * 2), "-r", str(fps),
               "-movflags", "+frag_keyframe+empty_moov",  # a crash still leaves a playable file
               str(out)]
        self.proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                                     stderr=open(self._name(self.part, "log"), "w"),
                                     creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        self.video = out
        self.video_started = time.time()
        self.wav, self.pending_wav = self.pending_wav, None
        self.files.append(str(out))
        self.log(f"recording to {out}" + (f" (+ game sound {self.wav.name})" if self.wav else ""))

    @property
    def manifest(self) -> Path:
        return self.run_dir / f"{self.run_id}.segments.json"

    def stop(self, final: bool = False):
        """Finishes the current segment: ffmpeg is asked to stop cleanly ('q') if it is still running (it ends by
        itself when the game window closes); the segment goes into the manifest for the video pipeline."""
        if self.proc is not None:
            if self.proc.poll() is None:
                try:
                    self.proc.stdin.write(b"q")
                    self.proc.stdin.flush()
                    self.proc.wait(timeout=20)
                except (OSError, subprocess.TimeoutExpired):
                    self.proc.kill()
            self.proc = None
            self._record_segment()
        if final and self.enabled:
            # The run is over (the client is closed by now): the OpenAL config is no longer needed.
            (self.tmp_dir / f"{self.run_id}.alsoft.ini").unlink(missing_ok=True)

    def _record_segment(self):
        if not self.video:
            return
        entry = {"video": str(self.video), "log": str(self._name(self.part, "log")), "started": self.video_started,
                 "wav": str(self.wav) if self.wav else None, "sound_shift_s": None}
        if self.wav and self.wav.exists():
            # The WAV starts when the client opens its sound device: usually well after the window appears
            # (delay the sound), sometimes before (skip its start). Both clocks are wall time.
            # Measured in trial-5h-2/3: with that shift the sound still came ~0.25 s after the picture.
            entry["sound_shift_s"] = round(os.path.getctime(self.wav) - self.video_started - AUDIO_LATE_S, 3)
        segments = json.loads(self.manifest.read_text(encoding="utf-8")) if self.manifest.exists() else []
        segments = [s for s in segments if s["video"] != entry["video"]] + [entry]
        self.manifest.write_text(json.dumps(segments, indent=1), encoding="utf-8")


def mux_sound(ffmpeg: Path, segment: dict, tmp_dir: Path) -> str:
    """Adds a segment's game sound to its video in place (the video pipeline's first step). Returns what happened;
    raises RuntimeError on failure. The WAV is deleted once its sound is in the video."""
    video = Path(segment["video"])
    wav = Path(segment["wav"]) if segment.get("wav") else None
    shift = segment.get("sound_shift_s")
    if not video.exists():
        raise RuntimeError(f"{video} is missing")
    if not wav or not wav.exists() or shift is None:
        return f"{video.name}: no sound file, left as is"
    # Leading silence rather than a stream start offset: some players ignore the offset and play the sound early.
    # The audio track then starts at 0 like the video.
    timing = ["-af", f"adelay={int(shift * 1000)}:all=1"] if shift > 0 else ["-af", f"atrim=start={-shift:.3f},asetpts=PTS-STARTPTS"]
    tmp = tmp_dir / (video.stem + ".sound.mp4")
    cmd = [str(ffmpeg), "-hide_banner", "-loglevel", "error", "-y",
           "-i", str(video),
           "-ignore_length", "1", "-i", str(wav),  # the header may be unfinished
           "-map", "0:v", "-map", "1:a", *timing, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
           "-shortest", str(tmp)]
    res = subprocess.run(cmd, capture_output=True, text=True, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    if res.returncode != 0 or not tmp.exists() or tmp.stat().st_size == 0:
        tmp.unlink(missing_ok=True)
        raise RuntimeError(f"could not add game sound to {video.name}: {res.stderr.strip()[:300]}")
    # Anything reading the video (a player, ffprobe) locks it on Windows: retry for 10 minutes.
    for _ in range(60):
        try:
            os.replace(tmp, video)
            break
        except PermissionError:
            time.sleep(10)
    else:
        raise RuntimeError(f"could not replace {video.name} (file in use); the video with sound is {tmp}")
    wav.unlink(missing_ok=True)
    log = Path(segment["log"]) if segment.get("log") else None
    if log and log.exists() and log.stat().st_size == 0:
        log.unlink()
    return f"{video.name}: game sound added (shifted {shift:+.1f} s)"
