"""Screen and sound recording of a run.

Video: ffmpeg captures the game window (Windows Graphics Capture), so other windows on top of it do
not end up in the video and the game does not need focus.

Sound: only the game's own sound, never the rest of the computer. Minecraft plays sound through
OpenAL Soft, which can be told (via the ALSOFT_CONF environment variable) to write its output to a
WAV file instead of the speakers. At the end the WAV is muxed into the video.

Optional: enabled by a "recording" section in arena.local.json:

    "recording": {"ffmpeg": "path/to/ffmpeg.exe", "dir": "E:/arena-recordings", "fps": 30, "crf": 18,
                  "preset": "faster", "audio": true}

Layout: <dir>/<run>/<run>.mp4 for the finished video; sound files, ffmpeg logs and other leftovers in
<dir>/.tmp/.
"""

import os
import subprocess
import threading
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
        self.muxes: list[threading.Thread] = []  # sound being added to earlier segments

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
        # A client restart must not wait for the previous segment's sound (muxing hours of video took 30 min).
        self.stop(background=True)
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

    def stop(self, background: bool = False):
        """Finishes the current segment: ffmpeg is asked to stop cleanly ('q') if it is still running
        (it ends by itself when the game window closes), then the game sound is added, in a background thread
        when a new segment starts. The final stop also waits for such background work."""
        if self.proc is None:
            if not background:
                self._join_muxes()
            return
        if self.proc.poll() is None:
            try:
                self.proc.stdin.write(b"q")
                self.proc.stdin.flush()
                self.proc.wait(timeout=20)
            except (OSError, subprocess.TimeoutExpired):
                self.proc.kill()
        self.proc = None
        args = (self.video, self.wav, self.video_started, self._name(self.part, "log"))
        if background:
            t = threading.Thread(target=self._mux_sound, args=args, name=f"mux-{self.part}")
            t.start()
            self.muxes.append(t)
        else:
            self._mux_sound(*args)
            self._join_muxes()

    def _join_muxes(self):
        for t in self.muxes:
            t.join()
        self.muxes.clear()
        # The run is over (the client is closed by now): the OpenAL config is no longer needed.
        if self.enabled:
            (self.tmp_dir / f"{self.run_id}.alsoft.ini").unlink(missing_ok=True)

    def _mux_sound(self, video: Path | None, wav: Path | None, video_started: float, log_file: Path):
        if not video or not wav or not wav.exists() or not video.exists():
            return
        # The WAV starts when the client opens its sound device: usually well after the window appears
        # (delay the sound), sometimes before (skip its start). Both clocks are wall time.
        # Measured in trial-5h-2/3: with that shift the sound still came ~0.25 s after the picture.
        shift = os.path.getctime(wav) - video_started - AUDIO_LATE_S
        # Leading silence rather than a stream start offset: some players ignore the offset and play the sound
        # early. The audio track then starts at 0 like the video.
        timing = ["-af", f"adelay={int(shift * 1000)}:all=1"] if shift > 0 else ["-af", f"atrim=start={-shift:.3f},asetpts=PTS-STARTPTS"]
        tmp = self.tmp_dir / (video.stem + ".sound.mp4")
        cmd = [str(self.ffmpeg), "-hide_banner", "-loglevel", "error", "-y",
               "-i", str(video),
               "-ignore_length", "1", "-i", str(wav),  # the header may be unfinished
               "-map", "0:v", "-map", "1:a", *timing, "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
               "-shortest", "-movflags", "+faststart", str(tmp)]
        res = subprocess.run(cmd, capture_output=True, text=True,
                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        if res.returncode == 0 and tmp.exists() and tmp.stat().st_size > 0:
            # Anything reading the video (a player, ffprobe) locks it on Windows: pair-10h-2-b lost its final
            # rename to a probe. Retry for 10 minutes, then leave the muxed file in .tmp and say so.
            for attempt in range(60):
                try:
                    os.replace(tmp, video)
                    break
                except PermissionError:
                    time.sleep(10)
            else:
                self.log(f"could not replace {video.name} (file in use); the video with sound is {tmp}")
                return
            self.log(f"game sound added to {video.name} (sound shifted {shift:+.1f} s)")
            # The sound now lives in the video. Unlinking only fails if the client still runs.
            for leftover in (wav, log_file):
                try:
                    if leftover.suffix != ".log" or leftover.stat().st_size == 0:
                        leftover.unlink()
                except OSError:
                    pass
        else:
            tmp.unlink(missing_ok=True)
            self.log(f"could not add game sound to {video.name}: {res.stderr.strip()[:200]}")
