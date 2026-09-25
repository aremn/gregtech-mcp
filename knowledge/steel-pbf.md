# Steel via Primitive Blast Furnace (trial-5h-3 made steel; pair-5h-1-a built it but never got it to form)
## Materials chain
- Clay dust: clay BLOCK (4 balls) + mortar -> 1 clay dust (a clay ball gives only small clay dust).
- Brick dust: minecraft:bricks BLOCK (4 bricks) + mortar -> 1 brick dust. `craft times=64` grinds many in 1 action.
- brick_dust + clay_dust -> 2 fireclay dust. LP compressor: fireclay dust -> compressed fireclay. Furnace -> firebrick. 4 firebrick (2x2) -> gtceu:firebricks.
- Need 32 firebricks placed + 1 in the controller = 33 = 132 fireclay = 66 brick dust + 66 clay dust ≈ 528 clay balls (264 smelted to bricks). 3 mortars.
- Controller = hammer + 3 iron rods + 2 iron screws + iron plate + firebricks + screwdriver.
## Clay sources (the gate of the whole chain)
- Lush cave: `set legitMineYLevel 30` + `mine 600 minecraft:clay` found one in ~4 min and gave 600 balls (a). In b no lush cave was ever found.
- Quest "Steam Age" gives 32 balls.
- Swamp clay is under water: manual break_block from a Baritone cobble bridge, ~3 blocks per 4 actions, many drops float away. Poor.
- Steam macerator shortcut: clay ball -> 1 clay dust, brick -> 1 brick dust, terracotta -> 4 clay dust (only 128 balls needed) but needs 2 diamonds (rare).
- UNVERIFIED: compressor recipe gtceu:compressor/mud_to_clay: 1 minecraft:mud -> 1 clay BLOCK (30 EU/t, so a steam compressor should run it). Mud: mangrove swamps (under water, swamp traps Baritone) or water bottle on dirt. Test with a few mud first.
## Structure
- 3x3 footprint, 4 high. Layer 1 (floor) full 9. Layers 2-4: ring of 8, center AIR. Controller = middle block of one side in layer 2, facing OUTWARD.
- Controller facing = direction you look when placing it. Placed from outside looking in -> faced wrong (west); wrench right-click and sneak-wrench did NOT rotate it (a). Place it looking outward from the inside center, or re-place it.
- Check with `machine <controller>`: `formed`. In a, all 32 blocks + controller facing out still gave formed:false (cause unknown). Suspects: Baritone cobbled_deepslate scaffold in the hollow center or a ring spot, a floor block missing, leaves growing into top spots, a firebricks block Baritone broke on a goto to a block position. Debug: stand in the center and `scan radius 2`, check all 32 positions and the 3 air spots. Place the controller EARLY (after floor + layer 2) and check which layer it complains about, if the tool says.
- Build far side first; goto targets must be AIR spots (goto to a block breaks it).
## Operation
- Open controller with pickaxe. 1 iron + 2 coal (or charcoal/coal dust; or 1 coke) -> steel, 1800 t. Wrought iron ingot: 800 t. Output slot 3. No steam needed.
## Timing
- trial-5h-3: M1 -> steel ~200 min. pair-5h-1-a: M1 (65) -> PBF built (160), ~95 min, mostly clay/bricks smelting, compressor starved (1 boiler), water refills, action limits. 2 boilers + infinite water from the start; 6+ furnaces for bricks/firebrick.
