# Run pair-5h-1-a (parallel pair pair-5h-1, slot 1)

Result: stalled after 161 active minutes (of 300), milestones T0, M0, M0.5 and M1 (steam machine at ~58 active
minutes, the fastest so far), no deaths, no violations, official **no**. Category: with experience (knowledge base
after the trial-5h-3 retro). Played in parallel with pair-5h-1-b on another seed; both started with a planning
episode (2.8 min). Random seed -9117522254889663297. Both games held 20 TPS for the whole pair (median 20.1,
minimum 19.4) while both were recorded.

## What happened
- Planning episode: read the quest book, recipes and knowledge base; target steel, then LV.
- Episodes 1–4: iron and GregTech tools, copper and tin, 126 raw coal; bronze (M0.5) and a steam alloy smelter (M1)
  within the first hour.
- Episodes 5–9: 600 clay balls from a clay deposit found by `mine clay`, bricks and fireclay, steam compressor and a
  second boiler, primitive blast furnace controller, all 32 firebricks placed.
- Episode 10: the furnace would not form (Baritone had broken one of its blocks on a `goto`, the Player replaced it
  and was checking the structure) when the run was stopped as stalled: the last new item was the firebricks,
  45 active minutes earlier. Building a multiblock from known blocks did not count as progress.

## Tooling problems (fixed after this run)
- Stall rule: a machine type running for the first time now counts as progress, and the default limit is 90
  minutes (the idle-episode check still ends runs whose Player gave up).
- Baritone broke a firebricks block of the finished furnace. GregTech casings, bricks, coils, hatches and buses are
  now protected from Baritone like machines.
- Stuck detection did not fire while Baritone bobbed in water in place (around tick 39 900): every bob counted as
  movement. Moving now means leaving the spot (1.5 blocks horizontally or 2 vertically).

## Not a tooling problem
Long trips for clay and iron, and a `mine birch_log` that wandered 320 blocks. No hints were added.
