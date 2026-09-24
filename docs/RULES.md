# Run rules — draft v1

Fixed before an official run; anything not explicitly allowed is forbidden.

## Environment

- Pinned versions, published with each run: modpack, Forge, GTCEu, Baritone, arena commit, model.
- New world. The seed is announced beforehand or drawn randomly and published. Empty inventory.
- Difficulty: v1 peaceful (focus on tech), v2 normal.
- Categories: **from scratch** (run notes only) and **with experience** (plus the knowledge base at a recorded commit).

## The Player may

- Use the arena MCP tools and nothing else.
- Move, mine and build through Baritone with `legitMine` on: ores are targeted only once seen.
- Look up recipes the way a human does in the pack's recipe viewer, and read the quest book.
- Keep its own notes and plans.

## Forbidden

- Commands, creative mode, cheats, editing NBT or save files.
- Web access of any kind.
- Perception beyond the player's: blocks behind walls, unloaded or unseen areas.
- Human input after the start. Restarting a crashed client is allowed and logged.

## Budget

- Currently **2 hours** of active time per run (a 5-hour category is planned once costs are measured). Waiting on rate limits or crash recovery does not count; the game is paused meanwhile.
- A run with no progress (new quest, item or milestone) for 45 minutes is stopped as *stalled*.

## Milestones

Tied to items and quests of the pack itself (`config/ftbquests`); exact quest ids in `docs/MILESTONES.md`.
Awarded by the Referee, never by the Player.

| Milestone | Criterion |
|---|---|
| M0 | Stone pickaxe |
| M1 | Steam boiler running and a steam machine completed a recipe |
| M1.5 | Steel from the primitive blast furnace |
| M2 | An LV machine powered and completed a recipe |
| M3 | An MV machine completed a recipe |

Score: the furthest milestone within budget, plus active time to each.

## Evidence

- JSONL log of every tool call, written by the mod: wall time, game tick, request, result.
- Referee protocol, hash-chained.
- World save at every milestone, screen recording.
- Active and wall time, tokens, rate-limit waits.
