# Ores, resources and how to find them (GTCEu Modern pack)
## Ids and smelting
- Block ids: gtceu:<mat>_ore + variants gtceu:{deepslate,tuff,granite,diorite,andesite,netherrack,blackstone,basalt}_<mat>_ore. Use gtceu ids in `mine` (minecraft:redstone_ore found nothing).
- Smelting: chalcopyrite/malachite/raw copper -> Cu ingot; raw cassiterite -> 2 tin; raw tin -> tin; PYRITE and all raw iron ores (goethite, hematite, limonite, magnetite) -> iron ingot 1:1; raw coal -> 2 coal; raw redstone -> ~3-4 redstone; raw sulfur -> 1 sulfur dust; gtceu:raw_diamond -> diamond.
- Mining with the GT HAMMER as pickaxe drops CRUSHED ORE, which smelts 1:1 to ingots (a: 73 crushed chalcopyrite in 3 min; hammer wears fast).
- GT ores drop junk (stone/deepslate dust, 60+/trip) -> inventory fills -> Baritone "stuck" and drops lost. 5+ free slots before trips.
## Ore grid (quest book "Ore Generation", b verified)
- Veins sit at the CENTER of chunks whose chunk X and chunk Z are both ≡ 1 mod 3 (..., -5, -2, 1, 4, 7, ...); block center = chunk*16+8 (x = ..., -40, 8, 56, 104, ... every 48 blocks). Usually 2 per center: stone layer and deepslate layer. Vein ~7 tall. Many centers are empty (caves/air ate them).
- Blind shaft probing cost b 22 probes / ~90 min for 0 tin. Don't.
## SURFACE-ROCK TRICK (best finder, b ep11/ep14)
- Veins leave gtceu:<mat>_indicator rocks on the surface above them. `set legitMineYLevel 72`, then `mine 300 gtceu:<mat>_indicator <ore ids>`: Baritone walks the surface, breaks rocks it sees (tiny dust drops) -> dig straight down there; vein ~25-100 blocks below. Found tin (100 blocks from base) after all else failed, and diamond (2300 blocks away, ~12 min). Also walks into forests/rubber/sugar cane if those ids are in the list.
## Per resource
- Copper/iron/pyrite/redstone: legitMineYLevel -25 finds chalcopyrite/pyrite/iron veins within minutes (5 runs). Redstone veins y-15..-45.
- Tin: cassiterite veins (tin_ore + cassiterite_ore) y16-42 in 10h runs; `mine` at legitMine 14 found one in a (2 calls, 700 blocks). Or quest 32 tin.
- Coal: gtceu coal veins y5-32; big veins give 140-250 raw coal in minutes.
- Diamonds: only gtceu diamond ore inside graphite veins (y-31..-44). a: `mine <diamond ids>` at legitMine -54 found one in ~10 min (later a rich vein: 33 raw). b: blind y-54 tunnels failed; surface-rock trick found one. Don't add graphite to lists unless hunting diamonds.
- Obsidian: natural at y-54 (`mine 10 minecraft:obsidian` at legitMine -54, found in 2 min in b) or cast: water poured next to a lava pool. GT steel pickaxe harvests obsidian (heldCanHarvest true). Obsidian over lava = crust: drops fall in lava.
- Sulfur: Nether only in practice (see nether). Blazes/magma cubes drop sulfur dust.
- Rubber trees (gtceu:rubber_log) in forest/jungle/swamp; Baritone-mined rubber logs drop sticky resin (~1 per log). a: `mine 40 gtceu:rubber_log` near a forest -> 51 logs + 42 resin in 6 min.
- Sugar cane: river/lake banks; b walked 900 blocks for 64. Gravel: `mine gravel` at legitMine 45.
- Clay/mud: see steel-pbf.
