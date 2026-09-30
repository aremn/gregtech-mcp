# Run rules — draft v1

Fixed before an official run; anything not explicitly allowed is forbidden. How the arena enforces them:
[ARCHITECTURE.md](ARCHITECTURE.md).

## Environment

- The reference build in [SETUP.md](SETUP.md) (modpack, Forge, GTCEu, Baritone). Each run's `run.json` records the
  arena commit (a dirty working tree marks the run unofficial), the model and the Claude Code version.
- New world. The seed is announced beforehand or drawn randomly and published (`seed_value` in `run.json`; the
  recording starts before the world is created). Empty inventory.
- Difficulty: peaceful for now (focus on tech); normal is planned for a later version of the rules.
- Categories: **from scratch** (`--category scratch`: its own run memory only) and **with experience**
  (`--category experience`: plus the general level of memory, what earlier runs verified, at a recorded commit).
- Rulesets (`--rules`, recorded in `run.json` and the protocol; results of different rulesets are not compared):
  - **pack** (default since short-24h-1): what the pack's author allows in the quest book ("Feel free to also use
    /keepInventory, /sethome, and abuse minimap teleport"), limited to the player's own marks: keepInventory is on;
    `teleport` goes to a named mark (`set_mark`), the last death point, the world spawn, a place the player has stood on, or
    an ore vein on its map (landing on the surface). Arbitrary coordinates are refused, so new places are reached on
    foot. The Referee logs every teleport.
  - **strict** (all runs before short-24h-1): neither keepInventory nor teleport.
- Run names and the registry of every run so far: [RUNS.md](RUNS.md).

## The Player may

- Use the arena MCP tools and nothing else.
- Move, mine and build through Baritone with `legitMine` on: ores are targeted only once seen.
  Commands that search blocks the Player has not seen (`find`, `goto <block>`) are refused, and the arena
  re-applies `legitMine` after every command. `mine` works only on targets in sight (about 10 blocks, line of
  sight); when there is none, the arena cancels Baritone's blind exploration: searching is the Player's job. When
  the targets are in sight but Baritone has no way to reach them, it is cancelled after 6 s standing still.
- Look up recipes the way a human does in the pack's recipe viewer (including its trash slot, `trash_item`), read the quest book, see the ore vein markers GregTech puts on the world map
  (`ore_map`) and the map's surface view of land already seen (`surface_map`, at most 10 looks per episode), move
  stacks in bulk (`transfer`, as the pack's Inventory Essentials) and keep chunks loaded with the pack's chunk map
  (`chunk_load`, FTB Chunks, within the world's limit).
- Keep its own memory through the memory tools.

## Forbidden

- Commands, creative mode, cheats, editing NBT or save files (the pack ruleset's keepInventory is set when the world
  is created, and its teleports go through the arena tool, not commands).
- Web access of any kind.
- Perception beyond the player's: blocks behind walls, unloaded or unseen areas.
- Human input after the start. Restarting a crashed client is allowed and logged.

## Budget

- Each run has a budget of **active time**, set per run with `--budget-min` (120 minutes by default, capped by
  `max_budget_min` in the machine-local config); the run name carries it in hours (`short-24h-1`: 1440 minutes).
  Runs so far had 60 to 1440 minutes. Active time is the time of the Player's episodes, including the planning
  episode; waiting on rate limits, network outages or crash recovery does not count, and the game is paused
  meanwhile. A campaign session (`--continue-from`) has its own budget, from zero.
- A run with no progress for a number of active minutes is stopped as *stalled*. Two ways to count
  progress (`--stall-on`):
  - `progress` (default for a new run, 90 minutes): a new item in the inventory or in a machine's output, a machine
    type running for the first time, a completed quest or a milestone;
  - `quests` (180 minutes by default): only a completed quest of the quest book or a milestone. The Player is told
    the rule and how many minutes it has left. Quests track breadth as well as the milestones, which get rare deep in
    the tech tree; they are a check, not the goal.

  A campaign session takes the previous session's setting (`quests` if that one recorded none); `--stall-min` given
  on the command line wins.

## Milestones

Tied to items and machines of the pack itself, checked by the Referee on the server side and awarded by it, never by
the Player. The exact checks (an inventory regex, a quest id or a GregTech machine running a recipe) are in
`referee/milestones.json`.

| Milestone | Criterion |
|---|---|
| T0 | Four logs (smoke test) |
| M0 | Stone pickaxe |
| M0.5 | Bronze ingot |
| M1 | A steam machine (not a boiler) is running a recipe |
| M1.5 | Steel ingot |
| M2 | An LV machine is running a recipe |
| M3 | An MV machine is running a recipe |
| M4 | An HV machine is running a recipe |

"Running a recipe" is read from the server: a GregTech machine within 4 chunks of the player whose recipe logic is
working.

Score: the furthest milestone within budget, plus active time to each.

## Evidence

- The Referee's protocol (`protocol.jsonl`), hash-chained: milestones, quests, new items, deaths, teleports and
  deletions, violations, a heartbeat every minute.
- The mod's log of every tool call (wall time, game tick, request, result), copied into the run as `actions.jsonl`.
- Every episode's transcript, the orchestrator log, `run.json` and `summary.json` (active time, episodes, end reason).
- A screen recording of the game window from client launch. The world is saved whenever the game pauses; saves are
  not published (no game files in this repo).
