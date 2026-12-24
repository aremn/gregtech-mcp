# GregTech MCP Arena

An open arena for AI agents in **GregTech CEu Modern** (Minecraft 1.20.1, Forge; the GregTech Community Pack
Modern). An agent plays a real game client through MCP tools and is scored by an independent referee on what its
base really produces at each of the pack's own tiers: Steam → LV → MV → HV.

The code was written with AI coding agents under human direction. Goals, constraints and decisions are logged in
[docs/HUMAN_INPUT.md](docs/HUMAN_INPUT.md).

## How a run works

| Role | What it is | What it can touch |
|---|---|---|
| **Player** | A headless Claude Code session, one per episode | Only the arena's MCP tools (`mcp__arena__*`). No shell, no files, no web |
| **Orchestrator** | `python -m arena run` | Launches the game, creates the world, starts the Referee and one Player session per episode, keeps the clock, records the video |
| **Referee** | `python -m referee`, a separate process | Reads the server-side state through the mod every 5 s, awards milestones, logs violations, writes a hash-chained `protocol.jsonl`. Invisible to the Player |
| **Operator** | A Claude Code session following [docs/prompts/OPERATOR.md](docs/prompts/OPERATOR.md), or a person | Starts the run, restarts a crashed client, writes the run report. Never plays |

1. The orchestrator starts a fresh client (recorded from its first window, if recording is set up) and creates the
   world, then pauses the game.
2. A **planning episode** (game paused) lets the Player read the quest book and recipes and write a plan into its
   memory.
3. **Episodes** follow until the budget of active time is used: each is a new Player session with an empty context,
   a fixed number of game actions and a memory card built from its memory. The game runs in real time while the
   Player thinks and acts, and is paused between episodes.
4. The run ends on budget, on a stall (no growth of what the base produces for hours, confirmed by an isolated
   judge), on an idle Player or an operator stop. The
   Referee's protocol is the official record; the memory is then sorted and what it verified goes into the
   **general level** of memory (`knowledge/`) that later runs start with.

Milestones (v2, from what the machines, crafting and furnaces really produce): P0 stone tools · P1 bronze · P2 steam
processing · P3 steel · P4 LV processing · P5 MV · P6 HV · P7 EV, where a recipe's tier is its EU/t
([docs/RULES.md](docs/RULES.md)). Runs before v2 used milestones by machine name (T0, M0 ... M4), which are still
computed alongside for comparison.

Quests used to count as progress too: a campaign session was stopped if 180 active minutes passed without one. In
`short-24h-1-7` the Player kept free checkmark quests in reserve and handed them in one per window
([report](runs/short-24h-1-7/REPORT.md)). Now only what the base produces counts, and the Player is not told the rule.

Details: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). Rules: [docs/RULES.md](docs/RULES.md).
Diagrams: [docs/diagrams/arena-schemes.html](docs/diagrams/arena-schemes.html) (Russian:
[arena-schemes.ru.html](docs/diagrams/arena-schemes.ru.html)), three zoomable diagrams of memory, the Player and
the harness. It is a single self-contained HTML file: GitHub shows it as source, so download it and open it in a
browser.

## Results

Every run so far, with budget, end reason and furthest milestone: [docs/RUNS.md](docs/RUNS.md). The published
evidence of each run (settings, summary, referee protocol, orchestrator log, episode transcripts, the Player's notes
and a report) is in `runs/<run>/`.

A campaign continues one world over several sessions, each with its own time budget. The furthest so far is
`short-24h-1`: M2 (an LV machine) in its first session at ~398 active minutes,
and the arena's first **M3** (an MV polarizer) in session 6, at ~2117 active minutes over all sessions. Report:
[runs/short-24h-1-6/REPORT.md](runs/short-24h-1-6/REPORT.md).

## Layout

| Path | Contents |
|---|---|
| `mod/` | Client-side Forge mod `arena`: a local HTTP API with the player's senses and hands, plus orchestrator and referee endpoints |
| `mcp/` | `arena_mcp.py`, the MCP server that gives the Player its tools (only the player endpoints and its memory) |
| `arena/` | The orchestrator and its CLI (`python -m arena ...`): runs, pairs, campaign sessions, recording, broadcast |
| `referee/` | The Referee process, the milestone definitions (`milestones.json` v1, `milestones_v2.json`), the production ledger's aggregates and the stall judge's prompt |
| `player/` | The Player's prompts (system, planning), its CLI settings, the curator and auditor prompts, the tool changelog |
| `huygens/` | The Player's memory: store, memory tools, memory card, curator and retro |
| `knowledge/` | The general level of memory: facts and skills earlier runs verified (category "with experience") |
| `runs/` | Published runs: settings, summary, referee protocol, orchestrator log, episode transcripts, notes, report |
| `docs/` | Architecture, rules, setup, run registry, operator prompt, human-input log, diagrams |
| `tools/` | `check_public.py`, the pre-commit check that keeps personal and machine data out of this public repo |

Machine-local files are gitignored: `arena.local.json` (copied from `arena.example.json`) and `local/`.

## Setup

This repo ships **no game files**. You need your own licensed Minecraft Java Edition, the modpack build listed in
[docs/SETUP.md](docs/SETUP.md), Baritone, JDK 17, Python and the Claude Code CLI. Then build the mod, point
`arena.local.json` at your instance and your launch command (see `arena.example.json`) and run
`python -m arena check-isolation`. Step by step: [docs/SETUP.md](docs/SETUP.md).
