# Campaign short-24h-1, sessions 2-6 (same world, pack rules)

Result: five more sessions in the world of `short-24h-1`, 2026-09-28 to 2026-09-29, 1442.2 active minutes between
them (campaign total 2757.2). **M3 (an MV machine runs a recipe) at ~45 minutes of session 6, ~2117 cumulative:
an MV polarizer magnetising iron**, the first M3 in the arena. Quests 55 -> 78, deaths 6 -> 9, 0 violations, official
**no**. Settings as in session 1: 300 game actions per episode, reasoning effort high, category with experience, pack
rules, peaceful, seed 8014044828243871067. New with the campaign scheme: every session opens with a planning episode
and has its own 1440-minute budget; campaign progress is counted in cumulative active minutes.

Session 1 is [`short-24h-1`](../short-24h-1/REPORT.md): 1315.0 active minutes in two parts, M2 (an LV steam turbine) at
~398 minutes, 55 quests, 6 deaths, ended stalled.

| Session | Started | Active min | Cumulative | End | Milestones | Quests | Deaths |
|---|---|---|---|---|---|---|---|
| `short-24h-1-2` | 2026-09-28 | 42.7 | 1357.7 | crashed | - | 1 | 0 |
| `short-24h-1-3` | 2026-09-28 | 6.9 | 1364.6 | operator_stop | - | 0 | 0 |
| `short-24h-1-4` | 2026-09-28 | 612.9 | 1977.5 | player_idle | - | 7 | 0 |
| `short-24h-1-5` | 2026-09-29 | 94.3 | 2071.8 | stalled (false) | - | 0 | 0 |
| `short-24h-1-6` | 2026-09-29 | 685.4 | 2757.2 | operator_stop | M3 (~2117) | 15 | 3 |

## What happened (minutes are active minutes of that session)
- **Session 2** (planning 8.1 min + 1 episode): the plan named the path to M3: an electric blast furnace (EBF) on two
  LV energy hatches for aluminium, then an MV polarizer. A primitive pump gave 1 quest at ~43 minutes. The
  orchestrator died with the operator's session that had started it; the run was closed as crashed and not redone.
- **Session 3**: planning only (86 calls, no strategy note written). The detached orchestrator kept opening console
  windows; the operator stopped it at 6.9 minutes.
- **Session 4**, the first streamed live (31 episodes, 9768 tool calls). First runs: LV bender ~108, LV centrifuge
  ~168, a high-pressure liquid boiler ~201, LV extractor ~432. Crafted: invar and heatproof casings ~359,
  cupronickel coils ~440, the EBF controller ~471, input and output buses ~490. The EBF formed with its hatches, but
  the maintenance hatch's fix is a button in its screen and no tool could press it. The Player re-checked its tool
  list every episode, ended episodes 27-31 after under 3 minutes each to save time, and the idle rule ended the session.
- **Session 5**: `click_button` fixed the maintenance at ~3 minutes; the EBF ran for the first time at ~4 but was
  starved of power. The Player relinked turbines and moved and refuelled boilers until progress climbed from ~60
  minutes. The first aluminium ingot came at ~72; 3 were in the output bus when the stall rule (90 minutes) stopped
  the session at 94.3: new items in a machine's output did not count as progress.
- **Session 6** (stall limit 240): 9 aluminium ingots -> MV casing and hull -> MV polarizer, placed and powered at
  ~42; the Referee awarded M3 at ~45 once 30 iron ingots kept it running. The Player then worked out an HV plan
  (stainless steel needs the EBF at 480 EU/t, so MV energy hatches, so wafers and chips) and found power the
  bottleneck: Nether lava for the boilers, over 80 probes for galena (silver, lead) without a find, silver from gold
  ore in an LV chemical bath (~428) instead. Also: aluminium from sapphire via the electrolyzer (18 ingots by ~400),
  LV mixer (~556), gallium arsenide -> diodes, phenolic boards, good (MV) circuits (~660). 9 of the 15 quests came in
  the first ~200 minutes, mostly for new ores found by probing. It was building an LV chemical reactor when the
  operator stopped the session at 685.4 minutes; the tools asked for during it went in before the next session.
- Deaths 7-9 (session 6, ~227, ~429 and ~525 min), all in Nether lava: one at a pool it was scooping for the boilers,
  one a `teleport` to a visited spot that lava had since flowed into, one a `walk_to` off a mark next to flowing lava.

## Tools changed between sessions (no Player tool changed during a session)
1. Before session 2: `look`, `walk_to`, `pickup` and `place_block` without Baritone (session 4: 174 `walk_to`, 194
   `place_block`, 99 `pickup`, 55 `look`); MACHINE EXPLODED / EXPLOSION NEARBY alerts; Baritone's builder refused
   next to lava (session 1 died that way); the surface map and marks saved every few minutes.
2. Before session 3: after 5 silent minutes the Player is reminded that viewers only see its text lines (session 2's
   episode 1 had none in 295 calls); `arena close` ends a run whose orchestrator died.
3. Before session 4: an interrupted orchestrator ends its run properly; broadcast scenes switch by themselves;
   Baritone faces where it goes with a smooth camera and no overlays; a line from the Player at least once a minute.
4. Before session 5: `click_button` (screens list their buttons); `wait` reports BARITONE STUCK after 30 s without
   moving; the HUD says what a silent Player is busy with; `machine` turns the camera to the machine.
5. Before session 6: the Referee counts new items in machine outputs as progress; an explicit stall limit wins over
   the inherited one (90 -> 240 for session 6).
6. Added 12 minutes after session 6 started, so not in force for it: a campaign session must complete a quest (or
   reach a milestone) every 180 active minutes, and the Player is told how long it has left. It applies from
   `short-24h-1-7`.
7. Before `short-24h-1-7`: interrupts (a new danger or a failed action stops the rest of a batch of calls; one death
   came from a batch that ran on while the Player was on fire), `teleport` refuses landings on lava, fire or long
   drops, `walk_to` stops for lava beside the way, GregTech tools by side with pipe and cable inspection, cover and
   filter screens, `observe`, compact slot listings. `arena seance` asked session 6's last episode about its
   difficulties.

From `short-24h-1-7` on, the Player's memory has a new structured form instead of the free notes published here.

## Tooling problems
- **No tool pressed a screen button** (the maintenance fix): session 4 ended idle at a built EBF. Fixed: `click_button`.
- **Items in machine outputs were not progress**: session 5 stopped as stalled while the EBF made aluminium. Fixed.
- **A detached orchestrator** opened console windows (session 3); the detached launch was reverted.
- **Lava at teleport and walk targets** cost two of session 6's deaths. Fixed after session 6.
