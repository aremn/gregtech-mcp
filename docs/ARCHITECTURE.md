# Architecture

## Components

```
Operator (Claude Code, full tools)            Referee (python -m referee)
   │ python -m arena run start                   │ polls /referee/* every few s
   ▼                                              │ hash-chained protocol.jsonl
Orchestrator (python -m arena) ──────────────────┤
   │ launches game via arena.local.json           │
   │ POST /world/create (title screen only)       ▼
   │ spawns Player episodes             Game client + integrated server
   ▼                                     └ mod `arena` (127.0.0.1)
Player (headless Claude Code)                  /state /baritone ...   ← player senses & hands
   │ MCP stdio                                  /world/* /game/*       ← orchestrator only
   ▼                                            /referee/*             ← referee only
mcp/arena_mcp.py ── exposes only player endpoints + memory (huygens/)/recipes/quests
```

## Trust boundaries

**The Player is the only party whose play counts, and it has no shell.** It is started as
a headless Claude Code process with:

| Flag / env | Effect |
|---|---|
| `--system-prompt-file player/SYSTEM.md` | Replaces the default coding-assistant prompt |
| `--strict-mcp-config --mcp-config <run>/mcp.json` | The arena MCP server is the only MCP server; account connectors are not loaded |
| `--permission-mode dontAsk --allowedTools "mcp__arena__*"` | Every other tool (Bash, Read, Write, Web*) is denied without prompting |
| `--tools ""` | No built-in tools at all (no shell, files or web), only the MCP tools |
| `--setting-sources local` + `--settings player/settings.json` | Ignores user/project settings of the host machine (the Player's cwd has no local settings) |
| `--no-session-persistence` | Nothing of the session is kept by the CLI; the orchestrator keeps the transcript |
| `CLAUDE_CONFIG_DIR=<run>/claude-config` | Fresh config: no host memory, no host CLAUDE.md, no history |
| cwd `<runs_root>/<run>/player`, outside the user profile | No CLAUDE.md files are discovered from parent directories |
| `CLAUDE_CODE_OAUTH_TOKEN` from `local/` | Auth without touching the host's config dir |

Everything the Player can do goes through `mcp/arena_mcp.py`, which forwards only the
player endpoints of the mod. Those endpoints act like a player: slot clicks, use/attack,
Baritone. A few change server state directly because a player of this pack does them through a menu, not with
hands: teleport to own marks (pack rules), deleting items (the recipe viewer's trash slot), a machine's programmed
circuit, and FTB Chunks force-loading; the Referee logs teleports and deletions. World-creation, pause and referee
endpoints exist in the same mod but are not reachable through MCP.

A pre-run smoke test (`python -m arena check-isolation`) asks a Player session to list its
tools and quote its instructions; the run refuses to start if anything beyond `mcp__arena__*`
shows up.

**The Operator has full tools and is not trusted to be honest; it is made accountable.**
- The protocol records the repo commit; a dirty working tree marks the run unofficial.
- The Referee writes `protocol.jsonl` where each line carries the SHA-256 of the previous one.
- The world is saved whenever the game pauses (between episodes, at the end); saves are not archived per milestone.
- The action log is written by the mod, not by any agent (`<game_dir>/arena/logs/actions-<date>.jsonl`); at the end
  of a session its part is copied into the run folder as `actions.jsonl` and published with the run.
- The mod's HTTP API has no authentication: the world, game, developer and referee endpoints are out of the Player's
  reach only because the MCP server does not forward them and the Player has no shell. The Referee and the
  orchestrator use them directly (the orchestrator polls the referee snapshot to confirm pauses).
- The Operator prompt forbids touching the game after start except restarting a crashed client, which is itself logged.

## Episodes and memory

GregTech does not fit into a context window. Instead of relying on automatic compaction,
a run is split into **episodes**: each is a fresh Player session that starts from its
memory and must leave it updated. An episode ends when the Player yields or runs out of game actions (the MCP
server counts them: `--episode-actions`, 150 by default; lookups, memory tools, `wait_idle`, `close_screen` and
`respawn` are free), or when the orchestrator asks it to wrap up (budget, stall, operator stop). The Orchestrator then
starts the next one with the remaining budget. Losing everything not kept in memory is the design, not an
accident: it forces the Player to keep real memory.

Before the first episode, a **planning episode** (episode 0, `--plan-min`, default 30) lets the Player prepare the
way a person does before a session: with the game paused and game actions refused, it reads the quest book, the
recipe viewer and (with experience) what earlier runs verified, and writes its goal, next steps and a `strategy` project into
memory. Its time counts as active time. The orchestrator keeps a copy as `<run>/strategy-initial.md`; the retro reads
it next to the final memory to compare the plan with what happened.

**Memory ("Huygens", `huygens/`).** The Player does not write files. Its memory is one JSON file,
`<run>/memory/huygens.json`, changed only through tools with fixed fields (all free):

| Part | Tools | What it holds |
|---|---|---|
| Goal and next steps | `now_set` | the goal, up to 8 next steps, up to 5 blockers |
| Journal | `journal_write` | one summary per episode (the curator folds a session into one entry) |
| Facts | `fact_add`, `fact_update` | one claim each: topic, status (hypothesis, observed, disputed, verified, refuted), evidence, counters. The Player cannot verify its own facts; a wrong one stays as refuted so it is not learned again. A new fact that repeats an old one is refused; related ones come back with it |
| Skills | `skill_add`, `skill_update` | routines as steps that name tools; no coordinates, no item ids (true at every tier; recipes stay in the recipe viewer); uses and successes counted |
| Places | `place_note` | the Player's label and how to get at a position; the arena itself records what the Player last saw there (a machine's state, a chest's contents) |
| Projects | `project_write` | up to 8 longer plan texts |
| Archive | (read only) | free-text notes of a campaign that began before Huygens, in `memory/archive/` |

`memory_read` and `memory_search` read any of it. Every episode (and planning) opens with a **memory card** built by a
script (`huygens/card.py`), not by a model: the goal and next steps, the last journal entry, the last game calls of
the previous episode from its transcript, and an index of the rest (disputed facts in full). Failed calls that
Players hit again and again get an **instinct** hint (`huygens/instincts.py`): what to check, never a pointer into
memory; a failure repeated in one episode is pointed out.

**Tool changes.** The Developer lists what changed in the Player's tools in `player/CHANGES.md` (an entry per
change set: tools added or removed, behaviour that changed, in the Player's terms). A campaign or resumed session
tells the Player the entries since its previous session once, in the planning prompt and the first episode;
`run.json` records the last entry told (`changes_seen`). A brand-new run is told nothing.

**Two levels.** A run's memory holds its world and what it learned. The **general level**
(`knowledge/huygens.json`, readable copy `knowledge/GENERAL.md`, `huygens/general.py`) holds facts and skills true in
any world, in the same format, and replaces the old markdown knowledge base. A run *with experience* starts with the
general level inside its own memory, each entry linked by `kb` and marked "from earlier runs"; a campaign session
pulls in what is new there. The Player reads, confirms and contradicts these like its own facts.

**Curator and retro** (`huygens/curator.py`, `player/CURATOR.md`, `player/AUDITOR.md`). Isolated sessions with the
curator MCP server (`huygens/curator_mcp.py`), started by the orchestrator; nobody has to start or check them:
- *sort* before the planning episode of a campaign session (skipped when the previous session's retro sorted the
  memory already; `--no-curate`): merges duplicates, settles disputed facts, verifies or refutes claims against the
  evidence, folds the journal, prunes; a memory that is still old-style notes is migrated first;
- *retro* after every run that ended normally (`--no-retro`; by hand: `arena retro <run>`): sorts the run's memory,
  then promotes into the general level the candidates a rule picks (facts verified against the evidence or seen in
  two episodes, refutations, proven skills, general facts the run confirmed or contradicted), and commits only
  `knowledge/huygens.json` and `GENERAL.md`. Two retros of a pair take turns (a lock);
- `arena kb-migrate`, once: the markdown knowledge base into the general level.

The evidence is every game call the Player made and what came back (`huygens/evidence.py`; memory calls and Referee
data are not evidence). Guards, all by script:
- a queue (`huygens/review.py`): facts changed since they were reviewed, candidate duplicate pairs, topics to read
  whole (where duplicates in other words show), candidates to promote; while it is not empty another pass starts
  (three at most), and what is left goes into the report;
- verified or refuted must cite calls (run#episode.call) that exist and contain what the verdict quotes;
- an independent audit session judges a sample of the decisions (refutations, merges, verifications, promotions)
  against the evidence, and those it rejects are put back;
- nothing on the general level is deleted: merges keep all evidence, wrong facts are refuted and kept.
Reports, transcripts and the memory before each session stay in `<run>/curator/`; the orchestrator log gets one line
per step. Curator time is not active time.

| Memory | Where | Tools | Lifetime |
|---|---|---|---|
| Run memory | `<run>/memory/huygens.json` | memory tools above | The run, and the campaign's later sessions |
| General level | `knowledge/huygens.json` in the repo, loaded into the run's memory | memory tools above | Across runs, category *with experience* only |

**Parallel pairs.** `arena pair --id <pair> ...` plays two runs at once on one machine, each in its own copy of
the game instance ("slot": directory, API port, window corner in `arena.local.json`), with the same settings and
knowledge base and different random seeds. Each ends on its own (budget, idle Player, stall); an operator stop
or a crash of one run also stops the other, in a way that still lets its Player bring its memory up to date. One retro then reads both runs' memory (prefixed with the run id)
and is told they were parallel, so it can compare them and keep the best of each.

**Sessions.** `arena run --id <run> --resume [--budget-min N]` continues an ended run as a new session: the same
world, memory and protocol (the Referee writes `session_start` and the hash chain goes on), active time and episode
numbers carry on, and the knowledge base is refreshed, so a retro between sessions reaches the Player (the
campaign idea). `run.json` records each session's commit and knowledge-base commit; the video gets a new segment.
This is for repairs (a crash, a stop to fix a tool). A campaign session is a new run instead:
`arena run --id <run>-<n> --continue-from <previous run>` plays on in the previous run's world with a copy of its memory
and of the Referee's record (milestones are not awarded twice); the new protocol opens with `run_start` naming the
previous run, its last hash and its active time, so the chain across sessions can be followed. Each session has its
own budget from zero and opens with a planning episode (`player/PLANNING-SESSION.md`): the Player sees what earlier
sessions reached, reviews its memory (sorted by the curator), inventory and marks with the game paused, and plans this session.
An interrupted orchestrator (Ctrl+C, Ctrl+Break, a closing console) ends the run the normal way (`interrupted`),
and one that crashes writes a `crashed` summary. One killed outright cannot write anything: `arena close <run>`
stops what is left of it (the Player session, the client), lists the unfinished video segment and writes the
`crashed` summary, and `--continue-from` or `--resume` of such a run does this by itself. Names and the registry of
runs: [RUNS.md](RUNS.md).

**Seance** (`arena seance <run> <episode> "question"`): a finished episode's transcript is turned back into a
Claude Code session and resumed with a question, in that episode's own context (same model, prompt and isolation;
every tool call is refused). The Player can tell what got in its way while it still remembers it; used to find tool
problems after a session. Answers are kept next to the episodes.

**Video.** The orchestrator only records: one file per client launch plus the game sound, listed in
`<run>.segments.json` next to the videos. Adding the sound, joining the segments, voice-over, subtitles and cutting
into parts (at most 8 hours, at least 1) happen in a separate pipeline started after the run
(`post_run` in `arena.local.json`), so it never holds up the next session.

**Broadcast.** With an `obs` section in `arena.local.json` (obs-websocket of a local OBS), `arena stream setup`
builds two scenes: the game window only, and a card that says why the game is not shown. The orchestrator starts
`arena stream watch <run>` next to each run, which follows the orchestrator log and switches between them
(an episode is running, or: loading, planning, between episodes, network, usage limit, session over). The game plays
its sound into an output device nobody listens to (`soundDevice` in the instance's `options.txt`), which OBS
captures; with `"audio": false` in the recording settings the local recording then has no sound.

After a run, the **retro** promotes what the run verified into the general level of memory and commits it
(see Curator and retro); the next run records which knowledge commit it started from.

Large reference data never lives in context. The Player looks it up on demand:
`recipes` / `uses` (the in-game recipe viewer), `quests` (the quest book), `state` / `scan`.

## Recipe viewer parity

The recipe tools return exactly what a human sees in the pack's recipe viewer (EMI/JEI):
recipes from the client recipe manager, including GregTech machine recipes with EU/t,
duration and circuit number. Search by name or id, recipes producing an item, recipes
consuming an item. No recursive crafting-tree calculator: the Player plans itself.

## Quests

The `quests` tool exposes the pack's quest book as the player sees it: chapters, quests,
descriptions, tasks, completion checkmarks. The Player's prompt presents quests as hints
from the pack authors, not as orders.

## Budget and scoring

- Budget: **2 hours of active time** per run for now (5 hours planned), capped by `max_budget_min` in the machine-local config. Time spent waiting on subscription rate
  limits or a crashed client is excluded; the game is paused during such waits.
- The game is **not** paused while the Player thinks: like a human, thinking costs game time.
- Early stop (docs/RULES.md): what the stall rule counts does not grow for `--stall-min` active minutes. With
  `--stall-on production` (default with milestones v2, 300 min) that is the Referee's `growth_events`; with `progress`
  (v1, 90 min) any progress event. With the stall judge on, such a window is a candidate: the orchestrator
  (`arena/stall.py`) looks at it between episodes, where the game is paused anyway, and wraps up an episode that runs
  on 30 min past it. The **stall judge** (`arena/judge.py`) builds a dossier of game evidence only (the protocol of the
  window and the one before, the Player's calls from the mod's action log counted by endpoint with coordinates, tool
  names from the transcripts, never their text or inputs; at most 30k characters) and asks an isolated Claude session
  (`run_episode` with an empty MCP config and `--tools ""`: no tool at all; prompt `referee/JUDGE.md`; 10 min timeout;
  the Player's model and effort; its cost goes into the log). `no_growth` closes the run as *stalled*
  (`summary.json` `stall_judge`); `growth`, `unclear`, an error or a timeout start a new window. Its files are in
  `<run>/judge/`; the Referee copies each verdict into the protocol. Episodes are not started with under 2 minutes
  left.
- The Player's status file (`status.json`, read by the MCP server: `run_info` shows the session, episode, active time,
  budget and milestones) carries nothing about the stall rule; the orchestrator keeps that in `operator_status.json`,
  which the MCP server never reads. The orchestrator log gets a line for every quest completed and for what counted as
  growth.
- Score: the furthest milestone reached within budget, plus active time to each milestone.

## Referee

The Referee reads authoritative server-side state through the mod's `/referee/*`
endpoints and awards milestones defined in `docs/RULES.md`. It never exposes anything to the Player.

- `GET /referee/snapshot`: inventory, game mode, difficulty, cheats flag, command usage, quest progress, GregTech
  machines running a recipe near the player, teleports and deletions.
- `GET /referee/ledger?since=<seq>`: the **production ledger**, events the mod collects on the server thread in a ring
  buffer (50,000 events, a `boot` id per world load, a count of `dropped` events): `recipe` (a mixin at the head of
  GregTech's `RecipeLogic#onRecipeFinish`, the path every machine takes: machine, position, recipe, kind
  electric/steam/primitive, signed EU/t of the original recipe, + consumed and - generated, EU/t and duration actually
  run, parallels, overclocks, guaranteed outputs), `craft` (Forge's crafting event, server side, with a flag for a
  craft that only reshapes one material) and `smelt` (taking items out of a furnace). Polling it is not written into
  the action log.

The Referee keeps only aggregates of the ledger in `referee_state.json` (`referee/production.py`; they carry over a
campaign's sessions): recipes and items produced for the first time, counts of produced items, processing time per
tier per minute of game time for the last hour, the tier frontier. It computes both milestone rulesets: v1 from the
snapshot, v2 from the ledger; the run's own (`run.json` `milestones`) writes `milestone`, the other one
`milestone_shadow`, and a session that changes the ruleset swaps them so nothing is awarded twice. Protocol records
beyond milestones: `recipe_first`, `produced_first`, `production` (per heartbeat: recipes and minutes per tier, for
generators and by hand, per machine type), `ledger_gap` (buffer overflow, a restarted client, or machines running with
no finished recipe arriving: the hook is broken), `quest`, `judge` (the stall judge's verdicts, copied from
`<run>/judge/` so that the protocol keeps a single writer), `run_start`/`session_start`/`run_end` with the ruleset.
