# Ores, resources and how to find them (GTCEu Modern pack)
## Ids and smelting
- Block ids: gtceu:<mat>_ore + variants gtceu:{deepslate,tuff,granite,diorite,andesite,netherrack,blackstone,basalt}_<mat>_ore. Include tuff_/deepslate_ variants in `mine` lists. Iron ore id: gtceu:yellow_limonite_ore.
- Drops smelt 1:1 (chalcopyrite -> Cu, pyrite -> iron, magnetite -> iron, garnierite -> nickel). Raw cassiterite(sand) -> 2 tin. Raw coal -> 2 coal. RAW REDSTONE -> 5 redstone (furnace). Raw sulfur -> sulfur dust. Raw diamond -> diamond.
- Deepslate veins drop gtceu:deepslate_dust junk -> trash; keep 5 free slots.
## Finding veins (short-24h-1 method; `mine` only sees ~10 blocks now)
- Vein centers on a 48-block grid: x,z = 8 + 48k (verified many times). Each center has independent layers by depth; many centers are empty.
- SHAFT PROBE: at a grid center, `goto x y z` down in ~15-18 y hops, `scan filter ore` at each stop, then `mine N <ids>` what is in sight; re-issue after moving in dark tunnels. Probe ~6 centers to find Cu, iron, tin, diamond.
- Breaking ores does NOT add to ore_map (short-24h-1). Surface indicator rocks were not found by scans (grass occludes).
- Depth examples (one world, don't rely): magnetite y16-34; nickel (garnierite/cobaltite) y18-45; cassiterite sand y36-52 under/near lakes; apatite ~y9-32; garnet ~y-10; diamond/graphite/coal y-40..-50; chalcopyrite/copper/iron/pyrite y-44..-60; redstone + RUBY y-41..-56 (59-64 raw redstone in ~5 min); kyanite. Coal veins were never found in short-24h-1 -> charcoal via coke oven instead.
- Lava in deep tunnels: never open walls blind; scan shows "(source)".
## Per resource
- Tin: quest 32 Sn; cassiterite sand veins (lake areas).
- Diamonds: graphite veins deepslate (9 raw in one visit). Need 2 for the macerator.
- Clay: see steel-pbf. Sand: beaches/lake shores; quest Minor Test -> 128 sand.
- Sulfur: Nether vein (nether). Resin: rubber trees, felled with GT iron axe; Sticky Resin quest; HP extractor quest.
- Rubber saplings: `mine 200 gtceu:rubber_leaves` in a rubber forest -> 12 saplings. Plant with place_nearby.
- Sugar cane: rare; river banks inland. See lv-path for the quest route.
- Obsidian: ruined portals (10 obsidian incl. buried ones) — see nether.
- Green sapphire: Sapphire quest checkbox (mv-path). Ruby: redstone vein.
