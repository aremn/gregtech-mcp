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
- A run stops as *stalled* when what the stall rule counts does not grow for `--stall-min` active minutes
  (`--stall-on`, recorded in `run.json`):
  - **production** (default with milestones v2; 300 minutes): growth of what the base can produce, from the
    production ledger (below). Growth is a milestone of either ruleset, a recipe completed for the first time at most
    one tier below the tier frontier (the highest tier of processing recipes completed so far; generators by the same
    rule, without moving the frontier), or an item produced for the first time by such a recipe; crafted and smelted
    items only while the frontier is not above steam. Quests are not growth.
  - **progress** (default with v1; 90 minutes): any new quest, milestone, machine running for the first time, or new
    item in the inventory or in a machine's output.
- **Stall judge** (`--stall-judge`, on by default for production, off for progress). A window without growth is only a
  candidate. Between episodes, with the game paused (not counted as active time), an isolated Claude session with no
  tools reads a dossier of game evidence (the Referee's record of the window and the window before it, the Player's
  calls counted by endpoint with the places they touched, the machine types that worked or stood; never anything
  the Player wrote) and answers `growth`, `no_growth` or `unclear`. Only `no_growth` ends the run as stalled; an
  error or a timeout (10 minutes) counts as `unclear`, and a new window starts. The dossier and the verdict are kept
  in `<run>/judge/` and published with the run; the protocol records each verdict. An episode still running 30 active
  minutes after the window closed is wrapped up so that the judge can look.
- The Player is told the intent (grow what the base can produce; a session that stops growing may be ended by the
  organisers), never the rule, the threshold or a countdown. Quests are the pack authors' hints, not a measure: the
  quest stall rule of earlier campaign sessions (a quest every 180 minutes, with a countdown shown to the Player) is
  gone, and a session continued from one stalls on production.
- A campaign session keeps the previous session's milestone ruleset and stall settings; `--milestones`, `--stall-on`,
  `--stall-min` and `--stall-judge` given on the command line win.

## Milestones

Awarded by the Referee from server-side state, never by the Player. Two rulesets (`--milestones`, recorded in
`run.json` and the protocol); the run's own writes `milestone`, the other is computed in shadow (`milestone_shadow`)
for comparison. Results under different milestone rulesets are not compared.

### v2: production (default for new runs)

From the **production ledger**: the mod reports every recipe a GregTech machine finishes (a hook into GregTech's
recipe logic, the one path all machines take, including steam machines, the primitive blast furnace and the coke
oven), every craft and every stack taken out of a furnace. A recipe's tier is set by its EU/t as the recipe viewer
shows it (voltage x amperage of the original recipe; overclocking changes neither the tier nor the count): the lowest
tier T with EU/t <= V(T), V = 8, 32, 128, 512, 2048 ... for ULV, LV, MV, HV, EV ... Recipes of steam machines are tier
*steam*, of the primitive blast furnace, the coke oven and the charcoal pile *primitive*. Generators (EU out, and
boilers) never count as processing. Processing time is the recipes' real duration (after overclocking); machines
running side by side add up.

| Milestone | Name (shown to the Player) | Criterion |
|---|---|---|
| P0 | Stone tools | a stone pickaxe crafted |
| P1 | Bronze | 9 bronze ingots produced in all (crafting, smelting, machines) |
| P2 | Steam processing | steam machines' recipes finished: 10 min of their time within any 60 min of game time |
| P3 | Steel | 16 steel ingots produced |
| P4 | LV processing | electric recipes above 8 EU/t (LV and up): 10 min within any 60 min |
| P5 | MV processing | the same above 32 EU/t |
| P6 | HV processing | the same above 128 EU/t |
| P7 | EV processing | the same above 512 EU/t |

Only guaranteed outputs are counted (chanced ones are not known when the recipe finishes). A craft that only
reshapes one material (the result and every input are forms of the same GregTech material: nuggets into an ingot, a
block into ingots) produces nothing. Quest rewards are put into the inventory directly and are never production.
Definitions live in `referee/milestones_v2.json` (thresholds are data). The Player sees the names, not the criteria.

Known gaps: remaking one's own material through machines (an ingot macerated into dust and smelted again) counts as
production; items taken out of a furnace by a hopper are not seen; a shift-click out of a furnace with a full
inventory counts the stack that stayed behind; machines that have never finished a recipe are not in the ledger.

### v1: machine names (all runs before progress v2)

Tied to items and machines of the pack itself; the exact checks (an inventory regex, a quest id or a GregTech
machine running a recipe) are in `referee/milestones.json`.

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
recipe logic is working, sampled every few seconds. Definitions live in `referee/milestones.json`. Known weaknesses,
which v2 answers: the tier is the machine's name, not the energy it runs on (an MV machine on an LV cable counts), a
generator counts as a machine at work, and a machine that ran once and was taken apart still counts.

Score: the furthest milestone within budget, plus active time to each.

Planned, not in effect: re-checking later that a milestone's production still exists, audits of stall windows for
the report only (no effect on the run), a second, independent scale for reports (depth in the tech tree), closing
the remake-through-machines gap, and limits on teleports as micro-positioning.

## Evidence

- The Referee's protocol (`protocol.jsonl`), hash-chained: milestones (and those of the other ruleset, in shadow),
  quests, new items, first recipes and first products, production per tier every minute, gaps in the production
  record, the stall judge's verdicts, deaths, teleports and deletions, violations, a heartbeat every minute.
- The mod's log of every tool call (wall time, game tick, request, result), copied into the run as `actions.jsonl`.
- Every episode's transcript, the orchestrator log, `run.json` and `summary.json` (active time, episodes, end reason),
  and the stall judge's dossiers and verdicts (`judge/`).
- A screen recording of the game window from client launch. The world is saved whenever the game pauses; saves are
  not published (no game files in this repo).
