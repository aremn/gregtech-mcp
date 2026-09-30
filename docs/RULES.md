# Run rules — draft v1

Fixed before an official run; anything not explicitly allowed is forbidden.

## Environment

- Pinned versions, published with each run: modpack, Forge, GTCEu, Baritone, arena commit, model.
- New world. The seed is announced beforehand or drawn randomly and published. Empty inventory.
- Difficulty: v1 peaceful (focus on tech), v2 normal.
- Categories: **from scratch** (its own run memory only) and **with experience** (plus the general level of memory, what earlier runs verified, at a recorded commit).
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
  sight); when there is none, the arena cancels Baritone's blind exploration: searching is the Player's job.
- Look up recipes the way a human does in the pack's recipe viewer (including its trash slot, `trash_item`), read the quest book, see the ore vein markers GregTech puts on the world map
  (`ore_map`) and the map's surface view of land already seen (`surface_map`, at most 10 looks per episode), move
  stacks in bulk (`transfer`, as the pack's Inventory Essentials) and keep chunks loaded with the pack's chunk map
  (`chunk_load`, FTB Chunks, within the world's limit).
- Keep its own memory and plans.

## Forbidden

- Commands, creative mode, cheats, editing NBT or save files (the pack ruleset's keepInventory is set when the world
  is created, and its teleports go through the arena tool, not commands).
- Web access of any kind.
- Perception beyond the player's: blocks behind walls, unloaded or unseen areas.
- Human input after the start. Restarting a crashed client is allowed and logged.

## Budget

- Currently **2 hours** of active time per run (a 5-hour category is planned once costs are measured). Waiting on rate limits or crash recovery does not count; the game is paused meanwhile.
- A run with no progress (new quest, milestone, machine running for the first time, or a new item in the inventory or in a machine's output) for `--stall-min` active minutes (90 by default) is stopped as *stalled*. Campaign sessions count only quests: at least one quest of the quest book (or a milestone) every 180 active minutes (`--stall-on quests`), and the Player is told how long it has left. Quests track breadth as well as the milestones, which get rare deep in the tech tree; they are a check, not the goal.

## Milestones

Tied to items and quests of the pack itself (`config/ftbquests`); exact quest ids in `docs/MILESTONES.md`.
Awarded by the Referee, never by the Player.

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

"Running a recipe" is read from the server: a GregTech machine within 4 chunks of the player whose
recipe logic is working. Definitions live in `referee/milestones.json`.

Score: the furthest milestone within budget, plus active time to each.

## Evidence

- JSONL log of every tool call, written by the mod: wall time, game tick, request, result.
- Referee protocol, hash-chained.
- World save at every milestone, screen recording.
- Active and wall time, tokens, rate-limit waits.
