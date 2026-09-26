# Steel via Primitive Blast Furnace (built+formed in trial-5h-3, pair-10h-1-a, pair-10h-1-b)
## Materials chain
- Clay dust: clay BLOCK + mortar -> 1 clay dust. Brick dust: bricks BLOCK (4 bricks) + mortar -> 1. `craft times=64` in one call.
- Steam MACERATOR shortcut (2 diamonds): clay ball -> 1 clay dust, brick -> 1 brick dust => 4x less clay. Quest "Steam Macerator" gives 32 clay dust. Macerating is fast (10 bricks <1 min).
- brick dust + clay dust -> 2 fireclay dust. Compressor -> compressed fireclay (4 EU/t, ~20-25 s each on steam). Vanilla furnace -> firebrick (10 s; split over 3+ furnaces). 4 firebrick (2x2) -> gtceu:firebricks.
- Need 33 firebricks blocks (32 + controller) = 132 fireclay. Mortar route ~528 clay balls; macerator route ~132.
- Controller = hammer + 3 iron rods + 2 iron screws + iron plate + firebricks + screwdriver.
## Clay sources (gate of the chain; world-dependent)
- Lush cave: `set legitMineYLevel 30` + `mine 600 minecraft:clay` gave 600 balls in 4 min (pair-5h-1-a). Failed in 3 other runs -> time box 15 min.
- Quest "Steam Age" 32 balls.
- RIVER clay disks (1.20 rivers, y53-61 under 1-9 water): find with surface walk + `scan filter clay radius 24`. Baritone won't mine underwater clay and diving gotos DROWN you. Manual (a): shallow = stand on a bridge block, break_block within reach, collect floating drops; deep = stand on bridge above, break it, fall in, `move sneak 2.5s`, break clay under feet, `move jump 3.5s` (with forward). ~76 balls in 15 min.
- MUD route (b, verified): mangrove swamp `set legitMineYLevel 63` + `mine 200 minecraft:mud` ~64 mud / 6 min. Compressor mud_to_clay: 1 mud -> 1 clay block but 30 EU/t -> needs mallet pause cycles (see steam-age), ~10 clay per 4-min cycle with 2 boilers. Slow: b's clay took ~100 min.
- Clay block broken -> 4 balls. Mass conversion: Baritone `sel 1 x y z`, `sel 2 x y z`, `sel fill minecraft:clay`, `sel cleararea` on a 1-wide row, then walk over drops.
## Structure
- 3x3x4: floor 9 firebricks; layers 2-4 ring of 8; controller = middle of one side in layer 2, facing OUTWARD.
- Keep the hollow center AIR: a's PBF would not form until a Baritone scaffold plank was removed from the center (recipe viewer says "air/anything"; clear it anyway).
- Placement that worked (a+b): stand OUTSIDE the side the front should face, use_block on the layer-1 block below the controller spot (face up) -> front faces you (outward). Check `machine` formed.
- Fast build (b): `sel 1`/`sel 2` corners + `sel fill gtceu:firebricks` (floor) / `sel walls gtceu:firebricks` (a ring layer in 4 s). goto targets must be air (goto a block breaks it).
## Operation
- 1 iron ingot + 2 coal (coal dust/charcoal also) -> steel 1800 t (90 s); wrought iron ingot 800 t. No block recipes (ingot by ingot). No steam. Output slot 3.
- Runs only while its chunk is loaded (you nearby). Ash can block it: empty outputs. Milestone M1.5 counted only once steel was in the INVENTORY.
- Never right-click it holding the wrench (froze "working" at fixed progress; fix = pickaxe-break controller, re-place from outside).
- Wrought iron: quest "Steam Compressor" = WI block (9 ingots). Iron ingot -> 9 nuggets -> smelt -> WI nuggets -> 9 = WI ingot.
## Steel demand to M2 (a's count): hull 9 plates (18) per hull, 2 molds (16), circuits 2 each, bolts, flint&steel, steel pick 4 -> ~70 steel for 2 hulls. Iron is the next bottleneck: raw pyrite smelts 1:1 to iron.
