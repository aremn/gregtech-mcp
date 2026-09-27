# STRATEGY (run pair-10h-2-b, 600 active min). Read first every episode, then `plan`, `lessons`, `world`.
Knowledge base (knowledge_read): steam-age, steel-pbf, lv-path, ores, quests, mistakes, tools-* hold the detailed recipes/ids/quirks. Re-read the one for the current phase.

## Target
Earlier 10h runs: M1.5 at ~210-280 min, M2 NEVER reached (short ~40 min: deaths, lost extractor, no diamonds/sulfur).
Goal = M2 (LV machine running) by ~480 min. MV/HV not realistic; if M2 lands early, continue to MV (LV machines -> MV circuits) anyway.
NEVER end an episode early "because unreachable". Keep acting in the world every episode (stall rule).

## Checkpoints (active min) — if behind, cut side quests, not the main chain
T0 logs 5 | M0 stone pick 10 | M0.5 bronze 50 | M1 steam furnace running 80 | diamonds x2 by 150 | M1.5 steel 210 | Nether sulfur 290 | alloy smelter+extractor 330 | 2 circuits 420 | hull+turbine+furnace, M2 480.

## Route
1. (0-15) Forest: logs. Hold 48 logs -> quest "Charcoal?" 36DD94945D5B4A80 = 16 coal (do Welcome 25289F9E8AE01C29 + Beginning 0EAF2C5B5EB755C5 checkmarks first). Crafting table, stone picks (make 3-4 for Baritone). While in forest: `mine gtceu:rubber_log` ~30 logs = ~25 sticky resin (needed ~30 total for LV) + note sugar cane / sand / gravel / clay spots in `world`.
2. (15-50) `set legitMineYLevel -25`, mine chalcopyrite/iron/pyrite/redstone/coal ids (gtceu ids, incl. deepslate_ variants). Hold raw iron ore -> "Iron, Iron, Iron!" 1ECBA1CBFFB9F625 = 32 raw magnetite. Furnaces (many vanilla, plank fuel). Iron hammer/file/wrench/saw/mortar. Hold 32 Cu -> "Onwards to the Age of Bronze" 45969FFBF88F4FBB choice 1 = 32 TIN (solves tin!). Mortar bronze 3Cu+1Sn dust -> M0.5. Hold 24 bronze -> "Steam Age" 315DBB3B23F95E0D = 32 clay.
   Copper target overall ~150 Cu (wires eat 2 Cu each by hand, need ~50 wires + red alloy 12 + bronze). Redstone target ~70 (red alloy 48, magnetic rods 8, pistons).
3. (50-80) Base next to infinite 2x2 water. 2 LP solid boilers (coal only; water BEFORE fuel), LP steam furnace ON TOP of a boiler -> smelt something = M1. Then compressor (claim "Steam Compressor" quest BEFORE placing -> WI block).
4. (80-210) Diamonds: `set legitMineYLevel -38` mine gtceu diamond/graphite ore ids (graphite veins y-31..-44); fallback surface-rock trick (`set legitMineYLevel 72`, `mine gtceu:diamond_indicator gtceu:graphite_indicator ...`). Time box 20 min per method. Steam macerator (2 diamonds) = clay 4x cheaper AND the only wood dust source (wood plate for circuit boards). Claim "Steam Macerator" 1C50A758A1DE25CB before placing -> 32 clay dust.
   Clay: lush cave (legitMine 30, mine minecraft:clay) / river disks / mud. Fireclay -> compressor -> furnace -> firebricks; 33 firebricks blocks. PBF (3x3x4, hollow air center). Steel: 1 iron + 2 coal/90 s. Run it continuously near base. Need ~70 steel total + 4 wrought iron ingots. Big coal vein needed (~200 coal).
5. (while PBF runs) Sand (mortar -> quartz sand dust) + gravel (mortar -> flint -> flint dust -> tiny) = glass dust. Sugar cane ~10 (mortar -> paper dust; wood mallet + 3 paper dust + water bucket -> 2 paper). Rubber resin.
6. (210-300) Steel pick (obsidian) + flint&steel -> Nether portal. Nether legitMine 18-20, `mine gtceu:netherrack_sulfur_ore gtceu:blackstone_sulfur_ore gtceu:basalt_sulfur_ore` -> 40+ raw sulfur (need ~20; S is for Sulfur needs 16 held). Sulfur is NETHER-ONLY (quest book confirms).
7. (300-420) Molds: empty mold = 4 steel plates + hammer + file; + hammer -> block / ball / plate mold. LP alloy smelter (glass block, glass tube, red alloy, rubber). LP extractor (needs 1 glass) resin -> 3 raw rubber dust; 3 dust + sulfur -> rubber ingot; 2 ingots + plate mold -> rubber plate. Quest "Rubbering up" 77EA56D16A9B3BFC -> 8 rubber sheets.
   Circuit = 2 resistors + steel plate + 2 vacuum tubes + resin printed board + 3 red alloy cables.
8. (420-480) Craft 2 circuits + 1 LV hull, HOLD them, claim Electronics #1..#4 (391E853DCE86BFD0, 4ED5A9AEF7B928BA, 3CF550B81716B8B9, Red Alloy 54AF8696674766B4, then 4B979482EF026BFF) -> +1 circuit +1 hull. THEN build LV steam turbine (2 bronze normal pipes + circuit + 2 tin rotors + hull + 2 LV motors + tin cable) on a boiler, output face touching an LV electric furnace (2 circuits + 4 Cu double wire + hull + 2 tin cables). Smelt something = M2. (Turbine running alone might already count - unverified.)

## Bill of materials for M2 (approx)
Cables: 9 tin cables (hull 2, turbine 1, motors 4, furnace 2) + 6 red alloy cables = 15 rubber plates (-8 from quest) = 7 plates = 14 rubber ingots = 14 sulfur + 42 raw rubber dust (14 resin). Resin total ~25 (resistors 4, boards 4). Cu wires ~48. Steel ~70. Glass dust ~3, glass 1.

## Risks / fallbacks
- LAVA deaths (3 in a past run): never `move` blindly in dark caves; scan lava; store valuables in a chest before trips; sleep in a bed at base (sets respawn).
- Full inventory breaks everything: keep 5+ free slots, junk chest.
- Baritone burns best pick in hotbar: keep steel/iron picks in main inventory, stone picks in hotbar.
- No clay: time box 15 min per method; quest clay (32 + 32 dust) + macerator route.
- No diamonds: switch to surface-rock trick early; they gate wood plate -> circuits (hard blocker).
- Steam starvation: heavy recipes -> mallet-pause machine to buffer steam; machines ON TOP of boilers; vent free.
- Place GT machines right the first time (front faces player). Claim held-item quests before placing/consuming.
- Keep base machines loaded: don't leave on long trips while PBF runs unless loaded.

## First actions of episode 1
state -> knowledge re-read not needed (this note) -> set acceptableThrowawayItems -> quests Welcome/Beginning checkmarks -> scan logs -> mine logs to 48+ -> Charcoal quest -> table, sticks, wooden pick -> cobble -> stone picks (M0) -> write `world` (spawn, forest) -> descend for ores.
