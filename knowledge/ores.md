# Ores, resources and how to find them (GTCEu Modern pack)
## Ids and smelting
- Block ids: gtceu:<mat>_ore + variants gtceu:{deepslate,tuff,granite,diorite,andesite,netherrack,blackstone,basalt}_<mat>_ore. Include tuff_/deepslate_ variants in `mine` lists. Cassiterite sand: gtceu:cassiterite_sand_ore.
- Smelt 1:1: chalcopyrite -> Cu, pyrite -> iron, magnetite -> iron, garnierite -> nickel. Raw cassiterite(sand) -> tin. Raw coal -> 2 coal. RAW REDSTONE -> 5 redstone. Raw sulfur -> sulfur dust. Raw diamond -> diamond. Vanadium magnetite -> no iron.
- Deepslate veins drop gtceu:deepslate_dust / cobbled deepslate / tuff junk -> trash between rounds; keep 3-5 free slots.
## Finding veins (`mine` only sees ~10 blocks; ~3 in dark tunnels)
- Vein centers on a 48-block grid: x,z = 8 + 48k. Each center has independent layers by depth; many are empty. Veins get MINED OUT (a Cu vein was empty on return) -> find 2+ copper veins.
- SHAFT PROBE: at a grid center, goto down in ~15 y hops, `scan radius 12 filter ore` at each stop, `mine N <ids>` what is in sight. Variant that worked: horizontal tunnel at y-50 to the next grid center, then go up ~25 blocks and scan.
- Breaking ores does NOT add to ore_map. Surface indicator rocks were not found by scans (grass occludes).
- Yield: `mine 400 <list>` + `wait 240` -> ~100 raw per 4 min; cassiterite sand `mine 128` -> ~90 raw in 5 min. Pick wear ~250 dur per round in deepslate.
- Depth examples (one world only): magnetite y16-34; nickel (garnierite/cobaltite/pentlandite) y18-45; cassiterite sand y36-52 under/near lakes; apatite ~y9; diamond/graphite y-40..-50 (3-9 raw diamond per visit); chalcopyrite/copper/iron/pyrite y-20..-60; redstone + RUBY y-41..-56. No coal vein found -> charcoal via coke oven.
- Lava in deep tunnels: never open walls blind; scan shows "(source)".
## Per resource
- Copper demand is huge (wires, motors, CuNi, bronze): ~500+ Cu used by 1250 min. Chalcopyrite is the bulk source.
- Tin: quest 32 Sn; cassiterite sand veins (lake areas).
- Clay: steel-pbf. Sand: beaches/lake shores; quest Minor Test -> 128 sand.
- Sulfur: see nether (overworld pyrite/chalcopyrite electrolysis is safer).
- Resin/rubber: rubber trees (GT axe), Sticky Resin quest, HP extractor quest. Rubber trees are sparse; forests get used up. Saplings: `mine 200 gtceu:rubber_leaves` in a rubber forest -> ~12; planted saplings grew only ~1 tree over many episodes.
- Sugar cane: rare; river banks. See lv-path for the quest route.
- Obsidian: ruined portals — see nether. Green sapphire: Sapphire quest. Ruby: redstone vein.
