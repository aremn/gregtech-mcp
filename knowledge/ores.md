# Ores, resources and how to find them (GTCEu Modern pack)
## Ids and smelting
- Block ids: gtceu:<mat>_ore + variants gtceu:{deepslate,tuff,granite,diorite,andesite,netherrack,blackstone,basalt}_<mat>_ore. Use gtceu ids in `mine` (vanilla minecraft:iron_ore etc. rejected/found nothing). Iron ore id: gtceu:yellow_limonite_ore (not limonite).
- Drops: raw_chalcopyrite, minecraft:raw_copper, minecraft:raw_iron, raw pyrite, raw magnetite... all smelt 1:1 (pyrite -> iron). Raw cassiterite -> 2 tin; raw_cassiterite_sand -> 2 tin; raw tin -> 1. Raw coal -> 2 coal (raw coal is not fuel). Raw redstone -> 5 redstone. Raw sulfur -> sulfur dust. gtceu:raw_diamond -> diamond.
- Pickaxe needed for raw ores. GT HAMMER mining gives crushed ore: metal crushed ores smelted 1:1 in an older run; crushed redstone is useless early (b). Use an iron pick on redstone.
- Macerator raw pyrite -> 2 crushed + 14% sulfur (viewer; not a real sulfur source).
- GT ores drop stone/deepslate dust junk -> keep 5+ free slots; junk chest.
## Ore grid
- Veins at centers of chunks with chunkX, chunkZ ≡ 1 mod 3 (block x/z = ..., -40, 8, 56, ... every 48; a saw offsets like -552/-600/-504 so verify locally). Stone + deepslate layer per center; many empty. Blind shaft probing = waste.
## Finders (what worked)
- [OUTDATED since short-24h-1: `mine` no longer searches blindly; it only takes targets in sight (~10 blocks), so this Y-level search does not happen any more] UNDERGROUND runaway `mine` at the right legitMineYLevel is the most reliable finder: Cu/iron/pyrite at -20..-25 (2-5 min, every run); diamond/graphite/coal at -38..-42 (2-6 min in both pair-10h-2 runs: 22-55 raw diamond + ~30 raw coal); redstone -30 (a: 64 raw in one run); tin/cassiterite at 38 (b: 2.5 min, dripstone caves y35-56). DANGER: runaway tunnels go under oceans -> start far inland (see mistakes).
- [OUTDATED since short-24h-1: `mine` no longer searches blindly; it only takes targets in sight (~10 blocks), so it no longer walks the surface from rock to rock; `ore_map` now lists the veins your broken rocks revealed] SURFACE-ROCK trick: `set legitMineYLevel 72`, `mine 2000 gtceu:<mat>_indicator <ore ids>` walks the surface breaking indicator rocks (tiny dust) and mines exposed ores. a: coal vein 356 raw coal (920 blocks, ~5 min), cassiterite sand vein 102 raw (~8 min), redstone rocks (b: 135 tiny). Failed in snowy peaks/ocean (b tin). Check inventory for tiny_<mat>_dust every ~2-3 min: it silently broke a diamond rock once and the spot was unknown.
- Blind `mine` for rare ores from a base with cached unreachable targets ping-pongs ("Unable to find any path"). Move 300+ blocks away first.
## Per resource
- Coal: gtceu coal veins (surface-exposed ones at y48-69 found by the surface trick) + graphite veins contain coal. Need ~200+ for PBF.
- Tin: quest 32 Sn; cassiterite/tin veins y16-56; cassiterite sand veins near surface.
- Diamonds: inside graphite veins y-31..-51 (see finder).
- Obsidian: see nether (cast; Baritone `mine obsidian` failed in pair-10h-2-a every time because natural obsidian touches fluid).
- Sulfur: Nether only in practice.
- Rubber trees: `mine 60 gtceu:rubber_log` at legitMine 72 near a forest -> 35 logs + 27 resin in 4 min (a), 75 logs + 69 resin (b, with redstone indicator list). Gets stuck in jungle vines/canopy.
- Sugar cane: river/lake banks inland; NOT found by a in 4000+ blocks around an ocean-ringed jungle. Scout early (lv-path).
- Clay/mud/terracotta: see steel-pbf. Sand: beaches. Water: 2 buckets -> 2x2 pool; breaking minecraft:ice gives a source.
