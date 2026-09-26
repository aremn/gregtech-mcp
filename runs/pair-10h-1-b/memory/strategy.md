# STRATEGY (run pair-10h-1-b, budget 600 active min, 300 actions/episode)
Target: M1.5 (steel) solidly, M2 (LV machine runs) as the stretch. M3 unrealistic -> don't plan for it.
Past best: M1 ~60-75 min, steel ~270 min (5h runs). Clay was the gate for steel; SULFUR (Nether) + rubber is the gate for LV.
Read knowledge base (knowledge_list/read: early-game, steam-age, steel-pbf, tools-arena, tools-baritone, quests, ores, mistakes) when unsure - it has slot maps & ids.

## Checkpoints (active min)
- 10: logs + stone pick (T0, M0).  40: iron tools.  70: bronze (M0.5) + M1 (steam machine ran).
- 180: steel (M1.5).  260: ~70 steel stockpiled + Nether portal.  330: 45+ sulfur, rubber.  450: M2.
- If steel not by 240: all-in on steel, forget LV. If no sulfur route by 400: just keep going on anything new (avoid "stalled").

## Phase 1 (0-70): Stone -> Bronze -> M1  (proven path, see knowledge early-game)
1. Quests Welcome 25289F9E8AE01C29 (checkmark) -> Beginning 0EAF2C5B5EB755C5. Dense forest on surface, `set legitMineYLevel 70`, mine logs to HOLD 48 -> quest "Charcoal?" 36DD94945D5B4A80 = 16 coal. Table, wooden->stone pick (M0), 3 furnaces.
2. Iron: any raw iron -> quest 1ECBA1CBFFB9F625 = 32 raw magnetite. Tools: hammer (keep in slots 9-35!), file, wrench, saw, screwdriver, 2-3 mortars, bucket, iron picks x3.
3. `set legitMineYLevel -25`, `mine 300 gtceu:chalcopyrite_ore gtceu:deepslate_chalcopyrite_ore gtceu:cassiterite_ore gtceu:deepslate_cassiterite_ore gtceu:tin... (+ coal, redstone ids)`. Hold 32 Cu or Sn ingots -> quest 45969FFBF88F4FBB pick the other metal. Get ~20 redstone too (compressor pistons + red alloy later).
4. Bronze via mortar (3 Cu dust + 1 Sn dust -> 3 bronze dust, smelt) => M0.5. Hold 24 bronze -> quest 315DBB3B23F95E0D = 32 clay balls.
5. Base next to an INFINITE 2x2 water pool. 2 LP solid boilers + LP steam compressor (6 pipes+2 pistons+bronze machine casing). Compressor running 9 redstone -> redstone block = M1. (Or LP steam furnace = cheapest.) Water BEFORE coal.

## Phase 2 (70-180): Steel via Primitive Blast Furnace
- Need 33 firebricks -> 132 fireclay dust = 66 clay dust + 66 brick dust ≈ 528 clay balls. 3 mortars.
- CLAY: `set legitMineYLevel 30`, `mine 600 minecraft:clay` looking for a LUSH CAVE (timebox 15 min, then move 300+ blocks and retry). Fallback: mud (mangrove swamp surface `mine minecraft:mud`, or water bottle on dirt) -> steam compressor mud_to_clay (1 mud -> 1 clay BLOCK, 30 EU/t: verified recipe exists, fits steam 32 EU/t). Clay block + mortar -> clay dust directly.
- Chain: clay block+mortar->clay dust; bricks block+mortar->brick dust; brick+clay dust->2 fireclay; compressor->compressed fireclay; furnace->firebrick; 2x2->firebricks. Many furnaces (6+).
- Structure (multiblock tool verified): 3x3x4. Floor 9 firebricks; layers 2-4 ring of 8, CENTER = "air / anything" (scaffold there is OK). Controller in layer 2, middle of one side, facing OUTWARD (face direction = look direction when placing -> stand in center hole looking out, or place from outside then check). Check `machine` formed early.
- Run: iron ingot + 2 coal (or coal dust/charcoal) -> steel 1800 t; wrought iron ingot 800 t. Quest Steam Compressor 07415D6305C3B1D2 gives wrought iron block (compressor must be in inventory). Wrought iron nuggets = smelt iron nuggets (9 -> WI ingot); hull needs 2 WI plates each.
- Build a 2nd PBF if clay allows (steel need ~70).

## Phase 3 (180-450): LV = LV electric furnace (cheapest LV machine) + LV steam turbine for power
Parts (verified recipes):
- lv_electric_furnace = 2 basic circuits + 4 copper double wire + LV hull + 2 tin cables.
- lv_steam_turbine = 2 bronze normal fluid pipes + circuit + 2 tin rotors + LV hull + 2 LV motors + tin cable.
- LV hull = 2 WI plates + steel plate + 2 tin cables + LV casing (8 steel plates). Steel plate = hammer + 2 steel ingots (steam forge hammer: 3 -> 2).
- LV motor = 2 tin cables + 4 Cu wire + 2 iron rods + magnetic iron rod.
- Basic circuit = 2 resistors + steel plate + 2 vacuum tubes + resin printed board + 3 RED ALLOY CABLES.
- Resistor(x2) = 2 resin + 2 paper + 2 Cu wire + coal dust. Vacuum tube = 2 steel bolts + glass tube + 3 Cu wire. Glass tube = alloy smelter glass dust + ball casting mold. Mold = empty mold (4 steel plates + hammer + file) + hammer. Plate casting mold likewise (for rubber sheets).
- Wires: plate + wire cutter tool (tin plate -> tin wire). Cable = wire + rubber plate (2x2).
- Totals: 3 circuits, 11 tin cables + 9 red alloy cables = ~20 rubber plates = 40 rubber ingots = 40 SULFUR + 120 raw rubber dust (40 sticky resin in steam extractor, 1 resin -> 3 dust). Steel ≈ 36 (hulls) + 6 (circuits) + 16 (2 molds) + bolts ≈ 65-70 ingots.
- Rubber ingot = alloy smelter 3 raw rubber dust + 1 sulfur. Rubber plate = alloy smelter 2 rubber ingots + plate mold. Quest "Rubbering up" 77EA56D16A9B3BFC rewards 8 rubber sheets.
- SULFUR: only Nether in practice (overworld sulfur only as macerator byproducts in electric machines). Nether sulfur vein y10-30 (raw sulfur smelts to 1 dust; netherrack_sulfur_ore smelts to 2). Blazes / magma cubes drop sulfur dust in this pack. Quest "S is for Sulfur" 236C886D50A99785 needs 16.
- Portal: obsidian cast in place (lava bucket into cobble mold + water) or find a ruined portal; flint_and_steel = small steel gear + flint + small steel spring. Or light by lava next to frame. Bring food, blocks, spare picks. Mark portal coords in `world`.
- Resin: rubber trees (gtceu:rubber_log); Baritone mining rubber logs drops sticky resin. Collect ~50 while in forests early (cheap!).

## Things to gather opportunistically early (cheap now, needed later)
rubber logs/resin (50), sugar cane (paper, ~10), sand (glass), redstone (40: red alloy + pistons), coal lots (steel needs 2 coal/ingot -> 140 coal), flint (gravel).

## Risks & fallbacks
- No lush cave: mud route; quest clay (32); don't grind underwater swamp clay.
- Stalled rule: always produce something new every <40 min (new item/quest/machine).
- Episode = 300 actions: batch parallel calls, update notes by ~action 200.
- Deaths: never `goto water`; carry food; respawn and recover within 5 min.
- Machines: break only with wrench. Keep >=3 free inventory slots, junk chest at base.
