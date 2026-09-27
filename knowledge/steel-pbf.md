# Steel via Primitive Blast Furnace (formed in trial-5h-3, pair-10h-1-a/b, pair-10h-2-a)
## Materials chain
- Clay dust: clay BLOCK + mortar -> 1 dust; brick dust: bricks BLOCK + mortar -> 1. Macerator (2 diamonds): clay ball -> 1 clay dust, brick -> 1 brick dust (4x cheaper). Terracotta (any color) and clay block macerate to 4 clay dust.
- brick dust + clay dust -> 2 fireclay dust. Compressor -> compressed fireclay (160 t on LP steam). Vanilla furnace -> firebrick. 4 firebrick -> gtceu:firebricks.
- Need 33 firebricks blocks = 132 fireclay (~132 clay balls via macerator; ~528 via mortar).
- Compressor WATER: ~1 bucket per 10-15 compressions incl. heating (b). b ran out of water with 63 dust left -> no steel. Infinite water pool first.
- Controller = hammer + 3 iron rods + 2 iron screws + iron plate + firebricks + screwdriver.
## Clay sources (world-dependent; the gate of the chain)
- [OUTDATED since short-24h-1: `mine` no longer searches blindly; it only takes targets in sight (~10 blocks), so this Y-level search does not happen any more] Lush caves: legitMine -20..30 + `mine 2000 minecraft:clay` (a: 256 balls in 5 min, lush cave under base at y-16..-9; older run 600 in 4 min). Failed in several other runs -> time box 15 min.
- Quest "Steam Age" 32 balls; quest "Steam Macerator" 32 clay dust.
- [OUTDATED since short-24h-1: `mine` no longer searches blindly; it only takes targets in sight (~10 blocks), so this Y-level search does not happen any more] SWAMP finder (b): `set legitMineYLevel 64` + `mine 400 minecraft:clay minecraft:lily_pad` -> lily pads are visible from afar and lead to swamps with clay in pond bottoms. Plain `mine clay` at 63/64 ran 5000 blocks with nothing (b). Daylight only; at y63 it swims (drowning).
- Wooded badlands: terracotta blocks (4 clay dust each via macerator), 25 in 30 s with `mine <terracotta ids>`.
- Underwater clay: Baritone won't mine it. Stand on the bank/surface, iron shovel break_block (reach ~4.5), `move jump` after each break for air, collect floating balls. ~4 balls/block.
- Mud route (older b): mangrove mud -> compressor mud_to_clay (30 EU/t, mallet cycles), very slow.
## Structure
- 3x3x4: floor 9 firebricks; layers 2-4 ring of 8; controller = middle of one side in layer 2, facing OUTWARD; hollow center AIR (remove Baritone scaffolds).
- Place controller: stand outside, use_block on the block below its spot (face up) -> front faces you.
- Fast build: `sel clear` FIRST (old selections are applied too; this destroyed base parts in both pair-10h-2 runs), then `sel 1`/`sel 2` + `sel fill gtceu:firebricks` (floor) / `sel walls gtceu:firebricks` (rings) -> whole PBF in seconds.
## Operation
- 1 iron + 2 coal (or charcoal/coal dust) -> steel 1800 t (90 s); wrought iron ingot -> steel 800 t (40 s). Output slot 3. No steam.
- Runs only while chunk loaded (you within ~100 blocks). Empty ash/outputs. M1.5 counts once steel is in the inventory.
- Never right-click it holding a wrench (freezes).
- Wrought iron: "Steam Compressor" quest = WI block; iron nuggets smelt to WI nuggets.
- Load e.g. 31 iron + 62 coal before a trip within range; a produced ~90 steel over ~250 min this way.
## Demand to M2: ~70 steel (2 hulls 36, molds 24 for plate+ball+block, circuit plates, bolts, flint&steel gear/spring, picks). Iron ~110: raw pyrite smelts 1:1 to iron.
