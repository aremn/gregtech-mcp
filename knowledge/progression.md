# Progression: timelines, recommended order, time budget
## Past runs (active minutes)
- trial-5h-3: M1 73, steel 270. pair-5h-1-a/b: M1 ~60-65; clay never solved in b, PBF not formed in a.
- pair-10h-1-a (forest spawn, 300 actions/ep): M0.5+M1 ~71, PBF formed ~207, steel ~210, portal 378, sulfur 385, alloy smelter ~440, extractor ~490, 2 basic circuits ~505, LV hull + LV battery buffer 510 (NO M2 credit for crafting/placing them). Then the extractor was lost, 8 episodes ended early "M2 unreachable", resumed at 535. Final M1.5.
  Time sinks: 3 lava deaths (~60 min + all items), clay hunting ~50 min, idling at the end.
- pair-10h-1-b (DESERT spawn, trees 1300 blocks away): M1 82, steel 282 (clay via mud->compressor, steam-starved), tin only found at 475 min (22 blind shaft probes ~90 min), portal+sulfur 515, alloy smelter 530; stuck on wood plate (no macerator = no diamonds). Final M1.5.
- Both 10h runs: M1.5 by ~210-280 is reproducible; M2 was NOT reached. The LV chain needs ~5 extra resources (sulfur, rubber/resin, diamonds, sugar cane, glass) that each cost a trip -> collect them EARLY, in parallel with the steel chain.
## Recommended order (best of both runs)
1. (0-15) Surface forest: logs (hold 48 -> Charcoal? 16 coal), table, stone pick (M0). If spawn is desert: `set legitMineYLevel 72` + `mine <log ids>` walks the surface to a forest; dead bushes give sticks. While in a forest, `mine gtceu:rubber_log` = resin + rubber logs (need ~50 resin for LV).
2. (15-50) legitMineYLevel -25 `mine` chalcopyrite/iron/pyrite/redstone/coal ids: first vein in minutes. Iron quest -> 32 magnetite. Tools. Copper/tin quest. Mortar bronze -> M0.5.
3. (50-80) Base on an infinite 2x2 water pool. 2 LP boilers, steam machines ON TOP of boilers (see steam-age). LP steam furnace = cheapest M1.
4. (60-200) Steel chain (steel-pbf). Get 2 DIAMONDS early (see ores): steam macerator cuts clay 4x and is the ONLY route to wood dust -> wood plate -> circuit boards. Run the PBF continuously from then on (stay near: chunk must be loaded).
5. While PBF runs: tin vein (surface-rock trick), sugar cane (~15), Nether (portal + sulfur 40+), rubber/resin, glass route. Then alloy smelter, extractor, circuits, hull, turbine + LV machine (lv-path).
## Rules
- Score = time to furthest milestone: NEVER end episodes early "because M2 is unreachable"; keep building toward it (a lost ~5 episodes this way).
- Stall rule (arena): run ends after a long stretch with nothing new (item/quest/machine/milestone); and three episodes in a row without any world action (only notes, recipes, state, waiting) end it too; don't sink >60 min into one blocked approach.
- Set time boxes: any search (clay, tin, diamond) that finds nothing in ~15 min -> switch method (ore grid / surface rocks), not keep tunnelling.
