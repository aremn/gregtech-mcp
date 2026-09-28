# Setup

The arena does not distribute Minecraft, the modpack or any launcher. Install them yourself
with a licensed copy of Minecraft Java Edition.

## Reference build

Results in `runs/` were produced on exactly this build. Other versions may work but are
not comparable.

| Component | Version | Source |
|---|---|---|
| Minecraft Java Edition | 1.20.1 | minecraft.net |
| Forge | 47.3.6 | files.minecraftforge.net |
| GregTech CEu Modern Community Pack | 1.14.0 (GTCEu 7.0.2) | github.com/GregTechCEu/GregTech-Modern-Community-Pack |
| Baritone | 1.10.5, `baritone-api-forge-1.10.5.jar`, sha1 `36915642c33c21c9225f89e0c1c53804c4231c72` | github.com/cabaletta/baritone/releases |
| Java | 17 | any JDK 17 |

## Steps

1. Install the modpack into its own instance (a separate game directory; do not reuse a world you care about).
2. Put the Baritone jar into the instance's `mods/`.
3. Build the arena mod and put it into `mods/`:
   ```bash
   cp path/to/baritone-api-forge-1.10.5.jar mod/libs/
   cd mod && ./gradlew build        # needs JAVA_HOME pointing at JDK 17
   # -> mod/build/libs/arena-<version>.jar
   ```
4. In the instance's `options.txt` set `pauseOnLostFocus:false` (the agent plays in the background), and in
   `config/fpsreducer/fpsreducer-client.toml` set `enableFpsReducer = false`: the game window is never focused
   during a run, and the pack's FPS Reducer would drop it to 10 FPS (choppy recordings; game logic is unaffected).
5. Copy `arena.example.json` to `arena.local.json` and fill in:
   - `game_dir`: the instance directory (the one containing `mods/`, `saves/`, `config/`)
   - `launch_command`: whatever starts that instance on your machine, as an argv list
   - `proxy` (optional): if your network needs an HTTP proxy to reach the Claude API. The Claude CLI
     ignores OS proxy settings and only reads `HTTPS_PROXY`; the arena passes this value to the Player.
     Game traffic on 127.0.0.1 never goes through a proxy.
   - `recording` (optional): an ffmpeg 8+ build with Windows Graphics Capture (`gfxcapture`) and a folder for
     videos. The orchestrator records the game window for the whole run (other windows on top do not
     show up) and closes the file cleanly at the end. It leaves the game sound as a separate file per segment;
     `arena.recorder.mux_sound` adds it to the video, which a post-run pipeline is expected to call.
6. MCP server dependencies:
   ```bash
   cd mcp && python -m venv .venv && .venv/Scripts/python -m pip install "mcp[cli]" httpx
   ```

## Memory for long or parallel runs

A client needs about 2 GB of live heap in the Steam Age, but G1 keeps whatever heap it once grew into. With
`-Xmx10G`, two parallel clients held 10–12.5 GB each after four hours and nearly exhausted a 32 GB machine's commit
limit. Launch the game with a smaller cap and let G1 give free heap back, for example:

    -Xmx6G -XX:+UseG1GC -XX:MinHeapFreeRatio=10 -XX:MaxHeapFreeRatio=30 -XX:G1PeriodicGCInterval=120000

A client that is already running can be shrunk without a restart:
`jcmd <pid> VM.set_flag MinHeapFreeRatio 10`, `jcmd <pid> VM.set_flag MaxHeapFreeRatio 30`, then `jcmd <pid> GC.run`
(a pause of about a second).
