# Run trial-5h-3

Result: player_idle after 272 active minutes (of 300), milestones T0, M0, M0.5, M1 and **M1.5 (first steel ingot)**,
8 quests, no deaths, no violations, official **no**. Category: with experience (knowledge base after the trial-5h-2
retro). Random seed 6045474763034214309 (taiga / frozen river spawn). Recorded from game launch, with game sound.

First run to reach steel, and the first where every milestone is clean: an audit of all Baritone commands found no
`find`, no `goto <block>` and no change to `legitMine`.

## Timeline (wall clock from run start)
- +1 min T0, +3 min M0.
- Episode 1: tin vein at the surface, copper and iron from branch mining at y 20, hammer and file. About 10 minutes lost
  when `mine spruce_log` wandered 1000 blocks.
- Episode 2: iron wrench and mortar; 64 clay in a lush cave (found through a moss block seen in a scan, then `mine clay`).
- +46 min **M0.5** bronze ingot.
- Episodes 3–4: LP steam solid boiler and alloy smelter; boiler fuelled with coal from a graphite vein.
- +68 min **M1**: the alloy smelter ran a bronze recipe on steam.
- Episodes 5–15: moved the base into the lush cave, 536 clay balls, bricks and brick dust into fireclay, a steam
  compressor, a second boiler for more steam, water hauled from a lake, the primitive blast furnace controller and
  32 firebricks; the structure was worked out without a multiblock preview.
- +271 min **M1.5**: first steel ingot from the primitive blast furnace (iron + coal, 1800 ticks).
- Episodes 16–18: with ~29 minutes left the Player judged LV out of reach and ended its episodes; the new idle check
  ended the run after three near-empty episodes.

## Tooling problems (fixed after this run)
- The quest book says to build the primitive blast furnace from the recipe viewer's multiblock preview, which the
  Player did not have. New `multiblock` tool shows a controller's structure layer by layer with a legend.
- 419 recipes make steel; the blast furnace ones were buried in pages of 6. `recipes`/`uses` now return the count per
  category (the viewer's tabs) and take a `type` filter.
- The Player spent many actions trying to fill a bucket from a waterfall. `scan` now labels water and lava
  `(source)` or `(flowing)`, and a `use_item` that does nothing says what the crosshair is on.
- Baritone dug through a furnace and machines while pathing around the base. Blocks with a block entity (furnaces,
  chests, machines, pipes) and crafting tables are now never broken by Baritone; `break_block` still can.

## Not a tooling problem
Coal was scarce and cost two long searches; the boiler ran dry once; `mine` with a high count wandered far. No hints
were added (decision of 2026-09-24).
