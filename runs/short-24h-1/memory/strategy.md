# STRATEGY (written in planning session; self-contained. Read knowledge base entries steam-age, steel-pbf, lv-path, mistakes when you reach that phase.)
Budget 1440 active min. Target: M2 (LV machine runs a recipe) by ~700 min; stretch: M3 exploration after.
Past runs: M1 ~60-90, steel ~210-280, M2 NEVER reached in 10h runs (blockers: paper/sugar cane, sulfur/Nether, clay, diamonds).
NEW RULES this run: keepInventory ON (death costs no items), teleport to home/death/spawn/visited places/VEINS on ore_map.
`mine` only takes targets IN SIGHT (~10 blocks). No blind search. Finding ores = surface rocks (gtceu:<mat>_indicator) -> break -> `ore_map` -> `teleport vein x z` -> dig down (goto x y z) to the vein's Y -> `mine` what you see.

## Milestones & time checkpoints (active min)
T0 4 logs (5) | M0 stone pick (10) | M0.5 bronze ingot (60) | M1 steam machine recipe (100) | M1.5 steel (260) | M2 LV machine (700) | M3 stretch.
If behind a checkpoint by >60 min: cut side-quests, go straight for the blocker.

## Phase 1 (0-30): surface
1. quest_submit Welcome 25289F9E8AE01C29, then Beginning 0EAF2C5B5EB755C5 (checkmarks).
2. Logs: `mine 48 <log ids>` (T0). Hold 48 logs -> quest "Charcoal?" 36DD94945D5B4A80 -> 16 coal. Table, sticks, wood pick, stone pick (M0).
3. WHILE ON SURFACE (daylight) watch for & note coords in `world`: SUGAR CANE (take ALL, need >=6; `scan filter sugar`), water, clay (river/lake bottoms, `scan filter clay`), sand, gravel, rubber trees (gtceu:rubber_log), villages (glass panes, bookshelves -> paper dust in macerator = 9 each!), lava pools, obsidian.
4. Break every surface rock you see (`scan filter indicator`, break_block) -> ore_map. Want veins: chalcopyrite/copper, cassiterite/tin, magnetite/iron, coal, redstone, graphite/diamond.
5. BASE: surface, next to real water (not ocean edge), near forest. set_home there. Make 2x2 infinite water pool. Chest for junk.

## Phase 2 (30-100): bronze + M1
- Quests: Iron,Iron,Iron 1ECBA1CBFFB9F625 (hold any raw iron -> 32 raw magnetite). Onwards to Bronze 45969FFBF88F4FBB (hold 32 Cu or Sn -> choose the OTHER metal: choice 0=32Cu,1=32Sn). "Bronze Age? No, Steam Age!" 315DBB3B23F95E0D (hold 24 bronze -> 32 CLAY BALLS).
- Tools: iron hammer (6 iron+stick), file, wrench, saw, mortar (2 iron + 5 smooth stone). Mortar: 3 Cu dust + 1 Sn dust -> bronze dust -> smelt = M0.5.
- M1 cheapest: LP boiler (5 bronze plates + wrench + 2 brick BLOCKS + furnace) + LP steam furnace (7 bronze small pipes + bronze brick casing + furnace) ON TOP of boiler. Boiler: water first, then COAL/CHARCOAL only.
- Then LP macerator (2 diamonds + 4 small pipes + machine casing + 2 pistons; piston needs redstone), claim "Steam Macerator" 1C50A758A1DE25CB (32 clay dust) BEFORE placing. LP compressor: claim "Steam Compressor" 07415D6305C3B1D2 (wrought iron block = 9 WI ingots -> hull + HP extractor plates) BEFORE placing. LP alloy smelter.
- One boiler per machine, machine on top. 3-4 boilers eventually.

## Phase 3 (100-260): steel
- PBF = 32 firebricks blocks + controller. 128 fireclay = 64 clay dust + 64 brick dust. Quest gives 32 clay balls + 32 clay dust -> only ~64 more clay balls needed. Clay balls: macerate 1->1 clay dust; smelt ->brick -> macerate -> brick dust.
- Hold 32 firebricks + controller -> claim PBF quest 40DE888E6025C646 (128 oak logs) BEFORE building. Build with `sel clear` then sel fill/walls.
- 1 iron + 2 coal -> steel (90s). Keep it loaded: iron ~110, coal ~200 total needed. Diamonds: graphite veins (y -31..-51).

## Phase 4 (in parallel with PBF, 260-700): LV chain via Electronics #4 (saves 1 circuit + 1 hull)
Electronics #4 4B979482EF026BFF: HOLD 2 basic circuits + 1 LV hull -> +1 circuit +1 hull. Prereqs: #1 391E853DCE86BFD0 (resistor; needs Sticky Resin 3144DC68B266730C + "Greg has struck again" 76B70EF552B35779 = 4 paper -> 32 SUGAR CANE), #2 4ED5A9AEF7B928BA (wood plate + printed board; needs macerator), #3 3CF550B81716B8B9 (2 vacuum tubes; needs "Glass, at last!" 249374557D095913 <- Malding 22997534983F6812 (plate+ball+block molds) + Steam Alloy Smelter 48AED37B4E20A99A), Red Alloy 54AF8696674766B4 (-> 16 Cu), Rubbering up 77EA56D16A9B3BFC (-> 8 rubber sheets; needs S is for Sulfur 236C886D50A99785 (hold 16 sulfur; after Journey to the Nether 7CAD6FF241A827F7) + Steam Extractor 1436DB89E21264F3 = HP steam extractor (LP extractor + 5 tin alloy small pipes + steel plate + 2 WI plates) -> 16-64 resin).
Rubber tree quest 5193DD03C0742548 (8 rubber saplings) -> Sticky Resin quest (hold 32 -> 24 redstone).
Build: LV steam turbine (1 circuit + hull + 2 LV motors + 2 tin rotors + 2 bronze normal pipes + tin cable) fed steam by boilers, output face touching LV electric furnace (2 circuits + hull + 4 Cu double wire + 2 tin cables). Smelt something = M2. (Turbine alone may count - check run_info after turbine runs.)
BOM approx: Cu ~120 (32 wires for circuits + 16 motors + 16 furnace + red alloy + bronze), tin ~70, iron ~110, steel ~50-70, redstone ~40, resin ~30, sulfur ~16-20, rubber plates 15 (8 from quest), 4 glass tubes, 4 paper (6 cane) + quest paper, 2 wood plates, 2+ diamonds, sand+flint for glass dust (glass panes from quest/villages can be hammered to glass dust too).
Nether: obsidian by casting (see knowledge nether) OR find a ruined portal; flint&steel needs steel parts. Sulfur ore at Nether y10-30.

## Key risks & fallbacks
- Sugar cane not found -> villages (bookshelves/books macerate to paper dust), wander rivers with `goto x z` + scan. Plant cane at base.
- Clay -> river/lake bottom clay (break_block from bank), lush caves, badlands terracotta.
- Drowning: never goto x y z over water; `move jump` on alerts. Lava: no blind gotos in dark caves.
- Boilers: water before fuel; coal/charcoal only; vent free; one machine on top.
- Inventory full -> junk chest, trash_item junk dusts.
- Every ~25 actions update `plan` and `log`. Never end an episode early.

## First actions of episode 1
state -> run_info -> quest_submit Welcome/Beginning -> scan (logs, sugar, water, indicator) -> mine logs.
