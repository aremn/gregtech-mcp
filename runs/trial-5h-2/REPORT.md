# Run trial-5h-2

Result: operator_stop after 265 active minutes (of 300), milestones T0, M0, M0.5 and **M1** (first steam machine
recipe), 21 quests, 1 death, no violations, official **no**. Category: with experience (knowledge base from trial-5h-1).
Random seed -6087880395384220114 (jungle spawn). Recorded from game launch, with game sound.

## Timeline (wall clock from run start)
- +2 min T0 logs, +5 min M0 stone pickaxe.
- Episodes 1–3: iron, then a long search for copper and tin; tin vein far away (~660 65 517), copper under a new base
  in a forest (~125 66 -546). Five furnaces, iron mortar, bronze dust.
- +98 min **M0.5** bronze ingot.
- Episode 4: `goto water` found no surface water nearby, went 737 blocks and dug a shaft into an underground water
  pocket: **drowned**, lost everything (including a crafted boiler and alloy smelter). Rebuilt from the furnaces at base.
- Episode 5–6: found a river with clay, dove for clay, crafted bricks, LP steam solid boiler, LP steam alloy smelter and
  LP steam compressor; filled the boiler with a bucket, fuelled it with coal.
- +154 min **M1**: a steam machine ran a recipe.
- Episodes 7–8: redstone, diamonds, pistons; crafted and placed an LP steam macerator.
- Episode 9: with ~33 minutes left the Player judged the next milestone (steel via a primitive blast furnace, which
  needs a lot of fireclay) out of reach and ended its episode; episodes 10–15 ended after a few calls each. Stopped by
  the operator.

## Fairness: M1 is tainted
Baritone's `goto <block>` searches every loaded chunk, seen or not, and its goal shows where it found the block. The
arena's own `baritone` tool description listed `goto <block_id>`, so the Player used it (4 times; also twice in
trial-2h-1):
- `goto water` (episode 4) led into a water pocket underground: the death.
- `goto minecraft:clay` (episode 5) showed clay under a river (222 57 -790) that the Player had not seen; the bricks for
  the boiler and the alloy smelter's casing came from that clay. **M1 therefore relied on x-ray** and does not count
  as an honest result, even for an unofficial run.
- `goto oak_planks` (episode 7) pointed to a buried structure; the path failed.

Fixed after this run: `find` and `goto <block>` are refused, the tool description no longer offers them, and the
arena re-applies `legitMine` after every Baritone command (the Player never tried to turn it off).

## Tooling problems (fixed after this run)
- Under water: Baritone cannot path under water and nothing let the Player swim up. New `move` tool holds
  movement keys (e.g. `jump` to swim up); checked in a flooded shaft (9 blocks up, air restored).
- Crafting with a full inventory left GT tools in the grid, and closing the screen dropped them (a wrench was lost).
  `craft` now refuses without a free slot and reports items left in the grid; `close_screen` refuses to drop items
  unless `force`.
- "Choose one" quest rewards could not be claimed. `quests(quest=...)` lists the options, `quest_submit(choice=...)`
  claims one.
- The idle check needed fewer than 5 calls per episode; a Player that had given up used 4–7. Episodes shorter than a
  minute now count as idle too.

## Not a tooling problem
Long searches for ores and water, inventory management. No hints were added
(decision of 2026-09-24).
