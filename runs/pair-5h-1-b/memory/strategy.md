# STRATEGY (written in planning session; read first every episode)
Target: M1.5 steel well before the 270 min of the best earlier run (aim ~170 min), then try M2 (LV) with what's left.
Score = furthest milestone + time, so be fast. Milestones: T0 4 logs, M0 stone pick, M0.5 bronze ingot, M1 steam machine runs a recipe,
M1.5 steel ingot, M2 LV machine runs a recipe.
Also read knowledge base (knowledge_read steam-age, steel-pbf, tools-arena, mistakes) for slot maps and machine quirks.

## Key facts (verified from recipe viewer / quest book)
- PBF = 3x3x4 of gtceu:firebricks (32) + controller (needs 1 more firebricks) => 33 firebricks = 132 firebrick
  = 132 fireclay dust = 66 brick dust + 66 clay dust. Brick dust: mortar + minecraft:bricks BLOCK (1 grind). Clay dust: mortar + clay BLOCK (4 balls).
  => ~528 clay balls (264 smelted to bricks, 264 for clay blocks). 132 grinds. Then compressor: fireclay dust -> compressed fireclay (80 t),
  furnace -> firebrick, 4 -> firebricks block (2x2).
- PBF steel: 1 iron ingot + 2 coal/charcoal (or 1 coke) -> steel, 1800 t. With WROUGHT IRON ingot only 800 t.
- PBF controller: hammer + 3 iron rods + 2 iron screws + iron plate + firebricks + screwdriver (table). Rod = file + ingot. Screw = file + 2 bolts.
- Furnace can't make charcoal (pack nerf). Fuel furnaces with planks (1 log = 4 planks) or coal.
- Bronze: mortar 3 Cu ingot + 1 Sn ingot -> dusts -> 3 bronze dust; smelt. Plate = hammer + 2 ingots.
- Bronze budget (~50 ingots = ~50 Cu + 17 Sn): 2 LP solid boilers (5 plates + wrench + 2 brick blocks + furnace each) = 20 ingots;
  bronze_machine_casing (8 plates + hammer) = 16; 6 small pipes (wrench + plate + hammer each) = 12; piston needs 1 bronze or iron ingot + redstone.
- LP steam compressor = 6 small bronze pipes + 2 pistons + bronze_machine_casing. Piston = 3 planks + 4 cobble + iron/bronze ingot + REDSTONE (1 each).
  => need 2 redstone before the compressor (GT redstone vein deepslate y~-44; mine with gtceu:deepslate_redstone_ore id).
- The compressor running ANY recipe = M1. So build compressor as first steam machine (it is needed for steel anyway). No alloy smelter needed.

## Quests worth doing (free materials; quest_submit to claim; chain must be done in order)
1 Welcome (checkmark) -> 2 The Beginning of it All (6 logs + crafting table)
3 Charcoal? (hold 48 logs) -> 16 COAL  <- do it while logging (boiler fuel!)
4 Iron, Iron, Iron! (any 1 raw iron ore) -> 32 RAW MAGNETITE (= 32 iron)
5 STOP! Hammer time! (any hammer) -> iron plate
6 Important Tools (wrench, file, saw held) -> unlocks
7 Onwards to the Age of Bronze! (hold 32 Cu OR Sn) -> choose 32 of the OTHER (choice 0 = 32 Cu ingot, 1 = 32 Sn ingot)
8 Bronze Age? No, Steam Age! (hold 24 bronze ingots) -> 32 clay balls
9 Pressure Cookin' (probably a boiler) -> Steam Machine Behaviour (bronze machine casing) -> 4 bronze dust
10 Steam Compressor (have compressor) -> Block of Wrought Iron (9 wrought iron ingots = fast steel)
11 Primitive Blast Furnace -> 128 oak logs. Coke Oven quest also exists (not worth building).

## Route with time checkpoints (active minutes)
0-12  Surface: find dense forest near water. `mine 60 <log>` (hold >=48 for Charcoal? quest), table, wooden pick -> stone pick (M0),
      furnace x2. Claim quests 1-3. Pick base: water source + trees; record coords in `world`.
12-40 `set legitMineYLevel 16`, mine iron ores (gtceu ids: goethite, hematite, yellow_limonite, magnetite, pyrite + deepslate/granite/etc variants),
      chalcopyrite/copper, cassiterite/tin. First raw iron -> quest 4 (32 magnetite). Smelt. Craft hammer (iron hammer = 6 ingots+stick? check recipe),
      file, wrench, saw, 2 mortars. Claim 5-7. Also collect coal (gtceu:coal_ore). Stone pick -> iron pick asap; keep 2 spare picks.
40-55 Bronze: mortar Cu+Sn, smelt 50 bronze dust in several furnaces (M0.5 at first ingot). Claim quest 8 (clay).
55-70 Deep trip: legitMineYLevel -40: redstone (>=4, more for LV red alloy), coal (need ~30+), pyrite. Watch water/drowning.
70-85 Build 2 boilers + compressor at base next to an infinite water source (2x2 hole, 2 buckets; bucket = 3 iron plates + hammer).
      Boilers: water first, then coal. Compressor on a SIDE face of boiler (not front, not on top). Compress anything -> M1. Claim 9-10.
      (fallback for M1 if no redstone: LP steam alloy smelter = pipes + 2 furnaces + casing; check recipe)
In parallel from ~40 min on: gather CLAY (~530 balls: lush cave clay pools, riverbeds; `mine clay` in lush cave gave 536 in 3 min).
85-150 Fireclay chain: 6-8 furnaces smelting clay balls -> bricks (fuel = planks), craft brick blocks + clay blocks, grind with mortars (3 mortars),
      combine -> fireclay dust, compress (compressor with 2 boilers), smelt -> firebrick, craft 33 firebricks. Craft PBF controller.
150-165 Build PBF on flat cleared ground (far side first). Steel: iron + 2 coal (or wrought iron block ingots). -> M1.5 (~1.5 min per ingot).
165-300 LV attempt (M2). Needs ~20+ steel (keep PBF running continuously, 2+ coal each), rubber (rubber trees: sticky resin/rubber),
      red alloy, glass tubes, copper wires, tin cables. LV electric furnace = 2 basic circuits + 4 copper double wire + LV hull + 2 tin cables.
      Power: LV steam turbine = 2 bronze normal pipes + circuit + 2 tin rotors + LV hull + 2 LV motors + tin cable.
      Basic circuit = 2 resistors + steel plate + 2 vacuum tubes + resin printed circuit board + 3 red alloy single cable.
      LV hull = 2 wrought iron plates + steel plate + 2 tin cables + LV casing (8 steel plates + wrench). Look for rubber trees during all
      surface trips and note coords in `world`. Consider LV machine that powers from steam turbine placed next to boilers.

## Risks / fallbacks
- No Cu or Sn found: quest 7 gives 32 of the missing one once you hold 32 of the other.
- Coal short: quest 3 gives 16. Mine coal at legitMineYLevel -20 (gtceu:coal_ore, gtceu:deepslate_coal_ore, minecraft:coal_ore, minecraft:deepslate_coal_ore).
  Raw GT coal must be smelted to coal before boiler use.
- Clay short: riverbeds/swamps/lush caves; quest 8 gives 32 balls.
- Drowning: never `goto` into water; use `move jump` if air drops.
- Tool call budget ~150 per episode: batch, update notes by ~call 120.
- Never break machines with a pickaxe (use wrench). Never run long Baritone jobs far from base while furnaces run (chunk unload).

## First actions of episode 1
1. state; scan for logs/water. quest_submit Welcome. set acceptableThrowawayItems; set legitMineYLevel 70.
2. mine ~50 logs in a dense forest; craft table + wood pick; mine cobble; stone pick (M0); furnace. Claim Beginning + Charcoal?.
3. write `world` with base coords.
