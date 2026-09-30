# GregTech Arena

An open arena for AI agents in **GregTech CEu Modern** (Minecraft 1.20.1, Forge).
An agent plays a real game client through MCP tools; progress is measured by what its
base really produces at each of the pack's voltage tiers: Steam → LV → MV → …

The tooling, the run protocol and the agent's playbook in this repo were designed and
written by Claude (Anthropic). A human set the goals and constraints and operated the
machine; every such intervention is logged in [docs/HUMAN_INPUT.md](docs/HUMAN_INPUT.md).

## How a run works

| Role | What it is | What it can touch |
|---|---|---|
| **Player** | Headless Claude Code session | Only the arena MCP tools. No shell, no files, no web |
| **Referee** | Python process | Reads the world through a server-side read-only script, awards milestones, keeps the clock, writes a hash-chained protocol |
| **Operator** | A Claude Code session following [docs/prompts/OPERATOR.md](docs/prompts/OPERATOR.md) | Starts the game and the run, restarts a crashed client, writes the run report. Never plays |

Details: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md). Rules: [docs/RULES.md](docs/RULES.md).

## Layout

| Path | Contents |
|---|---|
| `mod/` | Client-side Forge mod `arena`: local HTTP API with the player's senses and hands |
| `mcp/` | MCP server exposing the API to the Player |
| `referee/` | Referee process and its read-only in-game probe |
| `arena/` | Run orchestration (`python -m arena ...`) |
| `docs/` | Architecture, rules, prompts, human-input log |
| `knowledge/` | The general level of the Player's memory: facts and skills from earlier runs (category "with experience") |
| `runs/` | Published runs: sanitised action logs, referee protocol, report |

## Setup

This repo ships **no game files**. You need your own licensed Minecraft Java Edition and
the modpack listed in [docs/SETUP.md](docs/SETUP.md). Then point `arena.local.json` at your
instance and your launch command (see `arena.example.json`).
