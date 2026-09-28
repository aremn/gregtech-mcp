# Run short-24h-1 (one 24-hour session, pack rules)

Result: player_idle after 794 active minutes (of 1440), milestones T0, M0, M0.5, M1, M1.5 (steel at ~207 active
minutes, the fastest so far) and **M2 (an LV machine running at ~398 minutes, the first M2 in the arena)**, 49
quests, 3 deaths, 1 violation (false, see below), official **no**. Settings: 300 game actions per episode, reasoning
effort high, planning episode, category with experience, **pack rules** (first run under them: keepInventory,
teleport to own marks). Random seed 8014044828243871067. Not comparable with the earlier strict-rule runs.

## What happened
- Clay first: a lush cave near spawn gave ~680 clay balls in episode 1; steel at ~207 minutes.
- Ore by probing: vertical shafts at vein-grid centres, then `teleport` back up (217 teleports in the run). Tin,
  magnetite, copper, diamond/graphite, redstone and ruby veins found this way.
- Paper, the M2 blocker of earlier runs: an enchanted book from a quest reward macerated into 3 paper dust -> 2
  resistors -> 1 basic circuit -> LV hull -> an LV steam turbine on a boiler. The Referee counted the turbine (M2).
- After M2: Nether sulfur, extractor rubber, LV motors, a sugar cane farm once `scan` could see plants (~480 min).
  At ~780 minutes the Player concluded that MV was impossible with its tools: the LV voltage coil for an energy hatch
  needs an assembler with programmed circuit 1, and it had no way to set a machine's circuit. It ended three
  episodes at once and the idle rule ended the run.

## Tools changed during the run (four client restarts, world saved first, time not counted)
1. ~33 min: every Player action in the HUD (teleports and MCP-only tools were missing).
2. ~62 min: `teleport` refuses a mark with no floor or no room left. Deaths 1 and 2 (~60 min) were this tool's
   fault: the Player dug a shaft under a place it had stood on, teleported there twice and fell.
3. ~479 min: `chunk_load`, `transfer`, `set_mark`/`marks`, `surface_map`, and `scan` listing plants (it never
   did; the Player had searched for sugar cane blind for hours). Used at once: sugar cane found within 2 minutes,
   190 `transfer` calls, 5 `surface_map` looks. `chunk_load` was not used.
4. ~790 min: `set_circuit` (a machine's programmed circuit). It arrived after the three idle episodes had started;
   the run ended before the Player could use it.

The recording has five segments (one per client start).

## Tooling problems
- **No way to set a machine's programmed circuit** ended the run as idle with 646 minutes left. Fixed:
  `set_circuit`.
- **scan did not see plants** (no collision shape, the visual ray passed through them). Fixed.
- **Teleport into a dug-out mark** killed the Player twice. Fixed.
- **False violation "player not in the world"**: after the first client restart the Referee polled the world before
  the player had joined. Fixed in the Referee (a player missing for a minute is reported, not one poll); the
  violation stays in this run's hash-chained protocol.
- 274 `trash_item` calls: the Player cleared its inventory item by item; `transfer` (from ~479 min) moved stacks in
  bulk instead.

## Not a tooling problem
Death 3 in lava (~295 min, a lava spring behind a wall it opened). No hints were added.
