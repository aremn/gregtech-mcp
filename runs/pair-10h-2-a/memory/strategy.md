# STRATEGY (run pair-10h-2-a, 600 active min, 300 actions/episode)
Target: M2 (LV machine runs a recipe). Past best in this pack: M1.5 at ~210-280 min; M2 never reached (short ~40 min: deaths, lost extractor, no diamonds).
READ KB FIRST each new episode when unsure: knowledge_read steam-age, steel-pbf, lv-path, ores, mistakes, quests, tools-arena, tools-baritone.

## Milestone route + time checkpoints (active minutes)
T0 logs / M0 stone pick ........ by 15
M0.5 bronze ingot (mortar) ..... by 50
M1 steam machine recipe ........ by 85 (compressor compressing fireclay, or alloy smelter)
M1.5 steel (PBF) ............... by 190
M2 LV turbine + LV electric furnace running ... by 450-500
If behind by >60 min at any checkpoint: cut optional quests, never cut diamonds/resin/sulfur prep.

## Ordered steps
1 (0-15) Surface: 48+ logs (hold 48 -> quest "Charcoal?" 36DD94945D5B4A80 = 16 coal; first tick Welcome 25289F9E8AE01C29, Beginning 0EAF2C5B5EB755C5). Table, sticks, wood pick, stone pick x3 (Baritone burns picks). If rubber trees seen: `mine 40 gtceu:rubber_log` (resin!). Note sugar cane / sand / water / clay seen.
2 (15-55) `set legitMineYLevel -25`, `mine` gtceu chalcopyrite/iron/pyrite/redstone/coal ids (+deepslate_ variants). Hold raw iron -> quest Iron 1ECBA1CBFFB9F625 = 32 raw magnetite. Iron hammer (6 iron+stick), mortar (2 iron+5 stone), file, saw, wrench. Hammer in hotbar -> crushed ore (smelts 1:1). Tin: quest "Onwards to the Age of Bronze" 45969FFBF88F4FBB with 32 Cu held -> choose 1 = 32 TIN. Mortar Cu+Sn dust (3:1) -> bronze dust -> smelt -> M0.5.
   Also here: DIAMONDS. `set legitMineYLevel -54`, `mine gtceu:diamond_ore gtceu:deepslate_diamond_ore gtceu:graphite_ore gtceu:deepslate_graphite_ore` timebox 15 min; else surface-rock trick (gtceu:diamond_indicator / graphite_indicator at legitMine 72). Need 2 (macerator), 4+ nice.
3 (55-90) BASE next to 2x2 infinite water (make it). Chest for junk. Bed (sleep once = respawn). 2 LP solid boilers (5 bronze plates + wrench + 2 brick blocks + furnace), COAL ONLY, water before fuel. Machines ON TOP of boilers. Build order: COMPRESSOR (claim "Steam Compressor" 07415D6305C3B1D2 while holding it BEFORE placing -> WI block), MACERATOR (claim quest 1C50A758A1DE25CB -> 32 clay dust), ALLOY SMELTER. Front faces player; vent side free air.
4 (90-190) Steel: clay. Quest "Steam Age" 315DBB3B23F95E0D (hold 24 bronze) -> 32 clay balls. Clay search timebox 15 min per method: lush cave legitMine 30 `mine 600 minecraft:clay`; river clay disks. Macerator: clay ball->clay dust, brick->brick dust. 132 fireclay dust -> compressor -> furnace -> 132 firebrick -> 33 firebricks blocks. HOLD 32 firebricks -> claim PBF quest 40DE888E6025C646 before building (free, unlocks Nether+Malding). PBF 3x3x4, controller facing out, center air. Steel = 1 iron + 2 coal, 90 s. Keep it running whenever at base.
5 (while PBF runs, 190-330): alloy smelter bronze (3Cu+1Sn->4); sugar cane 15+; sand 10 (mortar -> quartz sand dust); gravel->flint (mortar) -> flint dust -> tiny; rubber logs/resin 40+; redstone 60+.
   Steel ~70 total: 3 molds (plate, ball, block; empty mold = 4 steel plates + hammer + file) -> quest Malding 22997534983F6812 -> glass dust -> glass block + glass tube -> quest "Glass, at last!" 249374557D095913 (2-16 glass). LP extractor (needs 1 glass). HP extractor = LP extractor + 5 tin alloy small pipes + steel plate + 2 WI plates -> quest 1436DB89E21264F3 (16-64 resin).
   Nether: flint&steel (steel gear+spring route, see KB nether) + 10 obsidian (y-54 or cast). Enter -> Journey quest 7CAD6FF241A827F7; mine 40+ sulfur (legitMine 18-20, netherrack/blackstone/basalt sulfur ore ids) -> "S is for Sulfur" 236C886D50A99785. Backup/extra sulfur: macerator on raw pyrite gives 14% sulfur + 2 crushed; macerating crushed pyrite again 14% (~0.4 S per raw pyrite, runs in background).
6 (330-480) Rubber: extractor resin -> 3 raw rubber dust; alloy smelter 3 dust + 1 sulfur -> rubber ingot; 2 ingots + plate mold -> rubber plate. Quest "Rubbering up" 77EA56D16A9B3BFC -> 8 rubber sheets. Sticky Resin quest (hold 32) -> 24 redstone.
   Circuits x2 (then quest "Electronics #4" 4B979482EF026BFF while HOLDING 2 circuits + 1 hull, before placing anything -> +1 circuit +1 hull). Needs #1 391E853DCE86BFD0, #2 4ED5A9AEF7B928BA, #3 3CF550B81716B8B9, Red Alloy 54AF8696674766B4 done.
   Then LV steam turbine on/fed by boiler steam, touching LV electric furnace; smelt something -> M2. Try milestone check after turbine alone runs too.

## M2 bill of materials (verified recipes in viewer, planning session)
- Basic circuit = 2 resistors + steel plate + 2 vacuum tubes + resin printed board + 3 red alloy cables.
  Resistor craft (x2 out) = 2 resin + 2 paper + 2 Cu wire + coal dust. Paper = wood(soft) mallet + 3 paper dust + water bucket -> 2; paper dust = 3 sugar cane + mortar -> 2.
  Vacuum tube = 2 steel bolts + glass tube + 3 Cu wire. Board = wood plate + 2 resin; printed = + 8 Cu wire. Wood plate = compressor(wood dust), wood dust = macerator(planks/logs) ONLY.
- LV hull = 2 WI plates + steel plate + 2 tin cables + LV casing (8 steel plates + wrench).
- Turbine = 2 bronze normal pipes + circuit + 2 tin rotors + hull + 2 LV motors + tin cable. Motor = 2 tin cables + 4 Cu wire + 2 iron rods + magnetic iron rod. Tin rotor = 4 tin plates + tin screw + tin ring + hammer + file + screwdriver.
- LV electric furnace = 2 circuits + 4 Cu double wire + hull + 2 tin cables.
- Cable = wire + rubber plate (2x2). Wire = plate + wire cutter. Plate = hammer + 2 ingots (hand).
- Totals (1 hull built + 1 from quest, 2 circuits built + 1 quest): Cu wire ~48 (=96 Cu), tin cables 9, red alloy cables 6 (red alloy = alloy smelter Cu + redstone; 12 ingots), rubber plates 15 (-8 quest = 7 -> 14 rubber ingots, 14 sulfur, 14 resin), resin total ~45, paper 4, glass tubes 4, steel ~70, bronze plates ~67 (=134 bronze).
- Grand raw: Cu ~230, Sn ~80, iron ~110, redstone ~60, coal ~180, clay ~150 balls (macerator route), 2+ diamonds, sulfur 16+ (quest) , sugar cane 6+, sand ~6, flint 1-2.

## Main risks -> fallbacks
- Lava deaths (3 in a past run): no long gotos through dark caves; no blind `move` underground; valuables in base chest; bed at base.
- Drowning: never goto underwater targets.
- No diamonds: surface-rock trick early; timebox tunnels 15 min.
- Clay missing: quests (32 balls + 32 clay dust), rivers, mud->compressor fallback.
- Steam starvation of heavy recipes: mallet-pause trick; 3rd boiler.
- Full inventory: keep 5+ free slots, junk chest.
- Placing machines wrong (front faces me): plan vent side; verify with `machine`.
- Never end an episode early; update notes every ~25 actions.

## FIRST ACTIONS of episode 1
state -> scan logs -> quest Welcome tick -> get 48+ logs -> claim Charcoal? -> table + picks (M0) -> write world note with spawn coords -> legitMine -25 ore run.
