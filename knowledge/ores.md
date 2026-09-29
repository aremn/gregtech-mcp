# Ores, resources and how to find them (GTCEu Modern pack)
## Ids and smelting
- Block ids: gtceu:<mat>_ore + variants gtceu:{deepslate,tuff,granite,diorite,andesite,netherrack,blackstone,basalt}_<mat>_ore. Include tuff_/deepslate_/granite_ variants in `mine` lists. Cassiterite sand: gtceu:cassiterite_sand_ore. Nickel: garnierite_ore + nickel_ore.
- Smelt: chalcopyrite -> Cu 1:1, pyrite -> iron, magnetite -> iron, garnierite/raw nickel -> nickel, raw cassiterite SAND -> 2 tin, raw coal -> 2 coal, RAW REDSTONE -> 5 redstone, raw sulfur -> sulfur dust, raw diamond -> diamond. Vanadium magnetite -> no iron.
- Deepslate veins drop deepslate_dust / cobbled deepslate / tuff junk -> trash between rounds; keep 3-5 free slots (full inventory = lost drops).
## Finding veins
- Vein centres on a 48-block grid: x,z = 8 + 48k; independent layers by depth; many empty. SHAFT PROBE: at a centre go down in ~15 y hops, `scan radius 12 filter ore`, `mine` what's in sight. Or tunnel at y-50 to the next centre and go up.
- LIGHT TUNNELS WITH TORCHES (stick + charcoal -> 4): old "mined out" tunnels still had 100+ ores that `mine` couldn't see in the dark (119 raw magnetite in 10 min after torching).
- Breaking ores does NOT add to ore_map. Surface indicator rocks not found by scans.
- Yield: `mine 400 <list>` + `wait 240` -> ~100 raw per 4 min; cassiterite sand ~90 in 5 min. Pick wear ~170-250 dur per round.
- Depth examples (one world): magnetite y2-34; nickel y18-45; cassiterite sand y36-52 near lakes; apatite ~y9; diamond/graphite y-40..-50; chalcopyrite/copper/iron/pyrite y-20..-60; redstone + ruby + cinnabar y-41..-56. No coal vein found -> charcoal via coke oven.
- Lava in deep tunnels: never open walls blind; scan shows "(source)".
## Per resource
- Copper demand huge (wire, motors, CuNi, bronze): ~500+ Cu. Chalcopyrite is the bulk source. Veins get mined out -> know 2+.
- Iron: pyrite/magnetite/raw iron 1:1; steel needs ~1 iron each.
- Nickel: ~40 Ni for EBF invar/CuNi.
- Sulfur: overworld via centrifuge (redstone -> pyrite dust) + electrolyzer, or macerator pyrite byproduct; Nether veins dangerous (see nether).
- Resin/rubber: rubber trees (GT axe) are sparse; forests get used up; leaves persist after trees are gone (leaves without logs = no tree). Saplings: `mine gtceu:rubber_leaves` (~13 per 2.5 min). A planted sapling farm (~20 saplings, step 2) yielded 84 logs + 79 resin in one harvest after ~60 min — plant early.
- Sugar cane rare (river banks); see lv-path quest route. Sand: beaches. Gravel: underwater rivers (drowning risk) — keep some. Clay: lush caves.
- Dye/flowers: a world may have NO flowers; bone meal via composter + wheat, LV extractor -> white dye.
- Obsidian: ruined portals (nether). Green sapphire: Sapphire quest. Ruby: redstone vein / centrifuge.
