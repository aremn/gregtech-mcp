# Runs: names and registry

## Names

`<code>-<budget hours>h-<number>[-<session>|-<letter>]`

| Code | What it is |
|---|---|
| `trial` | A short test run under 24 hours, never continued. |
| `pair` | Two parallel runs, `-a` and `-b` (later also for comparing approaches on a set seed). |
| `short` | A legitimate run from scratch to the furthest milestone: one session in its own world (a sprint). |
| `long` | A campaign: every run continues the world and notes where the previous one stopped (`--continue-from`). A long run always carries its session number, from the first (`long-24h-1-1`, `long-24h-1-2`, ...); the first session is a new run in a new world, without `--continue-from`. |

Throwaway runs (smoke tests, pipeline checks) start with `test-` or `dev-` and are not listed. The orchestrator
refuses a name outside this scheme, and a name already used on this machine or published.

**Videos** of a run are cut into parts of at most 8 hours and at least 1 hour; a tail under an hour joins the
previous part (8 + 8 + 8.5, not 8 + 8 + 8 + 0.5). Parts are numbered `<run>-1`, `<run>-2`, ... (`long-24h-1-1-1` is part 1
of session 1). The one exception is `short-24h-1`, whose second campaign session is `short-24h-1-2`: its parts are
`short-24h-1-p1`, `short-24h-1-p2`, ...

**Campaign sessions.** The budget of a long run is each session's budget: a session starts at zero active time with
its own planning episode (the game paused), in which the Player reviews its notes, inventory and marks, sees what
earlier sessions reached, and writes the plan for this session. A session ends as stalled under the stall rule of
[RULES.md](RULES.md#budget): a long stretch without growth of what the base produces, confirmed by the stall judge. A
session keeps its predecessor's milestone ruleset and stall settings unless the command line gives others
(`--milestones`, `--stall-on`, `--stall-min`, `--stall-judge`), and its budget unless `--budget-min` is given. The
category, rules, game actions per episode, effort, model and difficulty always come from the predecessor: those
options are ignored on `--continue-from`, so they are set once, on the first session. The quest rule of
`short-24h-1-7` (a quest every 180 active minutes) is gone, and a session continued from it stalls on production.

**Knowledge.** The general level of memory (`knowledge/huygens.json`) is universal: no coordinates, nothing specific
to one world, and nothing about how runs are judged. A campaign's own memory (coordinates, base layout, where things
are) lives in its runs' memory (`memory/huygens.json`), which a continuing session inherits.

## Registry

The table is rewritten by `python -m arena registry`; the Status column is kept by hand. Furthest is the last
milestone awarded under the run's own ruleset (`M...` for v1, `P...` for v2), including those of earlier sessions of
a campaign.

<!-- registry:begin -->
| Run | Started | Budget min | Category | Rules | Continues | Active min | End | Furthest | Status |
|---|---|---|---|---|---|---|---|---|---|
| `trial-1h-1` | 2026-09-24 | 60 | scratch | strict | - | 59.2 | player_idle | M0.5 | published |
| `trial-2h-1` | 2026-09-24 | 120 | scratch | strict | - | 86.0 | operator_stop | M0.5 | published |
| `trial-2h-2` | 2026-09-24 | 120 | scratch | strict | - | 18.4 | operator_stop | M0 | published |
| `trial-5h-1` | 2026-09-24 | 300 | scratch | strict | - | 55.4 | operator_stop | M0 | published |
| `trial-5h-2` | 2026-09-24 | 300 | experience | strict | - | 264.7 | operator_stop | M1 | published |
| `trial-5h-3` | 2026-09-25 | 300 | experience | strict | - | 272.0 | player_idle | M1.5 | published |
| `pair-5h-1-a` | 2026-09-25 | 300 | experience | strict | - | 160.9 | stalled | M1 | published |
| `pair-5h-1-b` | 2026-09-25 | 300 | experience | strict | - | 160.0 | partner_ended | M1 | published |
| `pair-10h-1-a` | 2026-09-26 | 600 | experience | strict | - | 551.1 | partner_ended | M1.5 | published |
| `pair-10h-1-b` | 2026-09-26 | 600 | experience | strict | - | 581.6 | player_idle | M1.5 | published |
| `pair-10h-2-a` | 2026-09-26 | 600 | experience | strict | - | 584.2 | partner_ended | M1.5 | published |
| `pair-10h-2-b` | 2026-09-26 | 600 | experience | strict | - | 581.9 | player_idle | M1 | published |
| `trial-24h-1` | 2026-09-27 | 1440 | experience | strict | - | 95.8 | operator_stop | M1 | dropped (restarted under the pack rules as short-24h-1) |
| `short-24h-1` | 2026-09-27 | 1440 | experience | pack | - | 1315.0 | stalled | M2 | published; dev: played as a campaign (a second session via --resume) before the scheme |
| `short-24h-1-2` | 2026-09-28 | 1440 | experience | pack | short-24h-1 | 42.7 | crashed | M2 | published; dev: campaign session 2; died with the session that started it (closed as crashed) |
| `short-24h-1-3` | 2026-09-28 | 1440 | experience | pack | short-24h-1-2 | 6.9 | operator_stop | M2 | published; dev: campaign session 3; stopped during planning (console windows) |
| `short-24h-1-4` | 2026-09-28 | 1440 | experience | pack | short-24h-1-3 | 612.9 | player_idle | M2 | published; dev: campaign session 4, first one streamed live; idle at a built EBF (no tool pressed its maintenance button) |
| `short-24h-1-5` | 2026-09-29 | 1440 | experience | pack | short-24h-1-4 | 94.3 | stalled | M2 | published; dev: campaign session 5; the maintenance fix worked, the EBF made 3 aluminium ingots; stopped by a false stall (output-bus items were not progress) |
| `short-24h-1-6` | 2026-09-29 | 1440 | experience | pack | short-24h-1-5 | 685.4 | operator_stop | M3 | published (campaign report in its folder); dev: campaign session 6, first M3 (an MV machine); stopped by the operator for new tools and memory |
| `short-24h-1-7` | 2026-09-30 | 1440 | experience | pack | short-24h-1-6 | 1047.2 | operator_stop | M3 | published; dev: campaign session 7, first on the structured memory; quest rule gamed by rationing tick-only quests; stopped by the operator to switch to progress v2 |
<!-- registry:end -->
