# Progression timelines and recommended order
## Past runs
- trial-5h-1: only M0 in 55 min. trial-5h-2: M1 at 152 min. trial-5h-3: M1 73 min, steel (M1.5) at 270 min.
- pair-5h-1-a: M0 early, bronze ~50 min, M1 ~65 min (LP steam FURNACE smelting cobble). Lush-cave clay at ~95 min (600 balls/4 min). PBF fully built by ~160 min but `machine` said formed:false -> run ended "stalled" at 161 min (~95 active min with no new milestone). Losses: 150-action limit per episode (water refills 6 actions/bucket, many clicks), one boiler starving the compressor, controller placed with wrong facing twice.
- pair-5h-1-b: M1 ~60 min (compressor: 9 redstone -> redstone block). Then stuck on CLAY: no lush cave found, swamp clay under water (Baritone won't mine it), diamond hunt for macerator failed, picks broke, mangrove swamp traps. Ended at 160 min with no PBF progress.
- Lesson from the pair: M1 at ~60 min is reproducible. The steel chain decides the run; its gate is CLAY. World luck (lush cave) made the difference.
## Recommended order
1. (0-10 min) Welcome/Beginning quests; on the SURFACE in a dense forest `mine` ~50 logs (hold 48 -> "Charcoal?" 16 coal). Table, picks (M0), furnaces.
2. (10-35) Iron: any raw iron -> quest 32 magnetite. Hammer, file, wrench, saw, screwdriver, 2 mortars, bucket, spare picks (3).
3. (30-50) Cu/Sn: legitMineYLevel -25 found big chalcopyrite veins fast in both runs (y16 failed in b). Take 32 of one -> quest gives 32 of the other. Also coal (raw coal smelts to 2) and redstone (only needed for compressor pistons).
4. (50-65) Bronze via mortar (M0.5). M1: cheapest = LP steam furnace (7 small pipes + bronze_brick_casing + furnace, NO redstone) or compressor (needs 2 redstone for pistons; needed for steel anyway).
5. From ~50 min in parallel: CLAY. Try lush cave: `set legitMineYLevel 30` + `mine 600 minecraft:clay` (worked in a). If no clay within ~15 min, consider mud->clay (compressor, unverified in steam) — see steel-pbf.
6. 2 boilers + infinite water next to the compressor from the start. Fireclay chain -> PBF -> steel. Verify PBF formation early (see steel-pbf).
7. Tool fact: the arena ends a run as "stalled" after a stretch with no new item, quest, machine type running for the first time, or milestone (45 active min in pair-5h-1, 90 min since); don't sink >60 min into one blocked approach.
