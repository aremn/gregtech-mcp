# Steam age: recipes and machine mechanics
## Tool recipes (crafting table)
- Iron hammer = 6 iron + stick. Plate = hammer + 2 ingots. File = 2 plates + stick. Wrench = 4 plates + hammer.
- Saw = 2 plates + 2 sticks + file + hammer. Screwdriver = file + hammer + 2 iron rods + stick. Rod = file + ingot.
- Iron mortar = 2 iron ingots + 5 minecraft:stone (smelt cobble; `mine stone` wanders). 255 durability, 2 per grind.
- Bucket = 3 iron plates + hammer. Vanilla iron pickaxe works. Planks crafted with a saw in inventory give more planks.
- Piston = 3 planks + 4 cobble + 1 iron OR bronze ingot + 1 redstone (both verified).
## Bronze
- Mortar: ingot -> dust (gtceu:copper_dust etc). 3 Cu dust + 1 Sn dust -> 3 bronze dust (shapeless); smelt. `craft ... times=64` does many grinds in 1 action.
- Alloy smelter: 3 Cu + 1 Sn -> 4 bronze (16 EU/t, steam-hungry).
## Fuel
- No charcoal from a furnace in this pack. LP solid boiler burns COAL only: ignored logs (verified again in a), planks, lava, raw coal. 1 coal = 19200 ticks.
- Furnace: 1 coal = 8 items; different fuel item in the fuel slot swaps instead of stacking. Logs->planks for furnace fuel.
## Machines
- LP steam solid boiler = 5 bronze plates + wrench + 2 brick BLOCKS + furnace.
- Bronze small fluid pipe = wrench + plate + hammer. bronze_brick_casing = 5 plates + hammer + 3 brick blocks. bronze_machine_casing = 8 plates + hammer.
- LP steam FURNACE = 7 small pipes + bronze_brick_casing + furnace: NO redstone -> cheapest M1 (a: smelted cobble). 400 t/item (slower than vanilla furnace).
- LP steam compressor = 6 pipes + 2 pistons + bronze_machine_casing. Alloy smelter = 6 pipes + 2 furnaces + casing. Macerator needs 2 diamonds.
- Steam machines run recipes up to 32 EU/t.
- Output slot holding a DIFFERENT item blocks the recipe (steam furnace idle with 1 stone). Empty outputs.
## Boiler operation
- Water BEFORE fuel (hot+dry+water = explosion). Heats ~4-5 min to working temp. Machines get steam only when hot.
- Water use ~100 mB/min under load (a: 4.5B -> 1.8B in ~28 min). Keep an infinite source or many buckets.
- Steam faces: compressor ON TOP of the boiler got steam (pair-5h-1-a, verified); side faces work. Front face didn't feed a machine in trial-5h-3 (quest text says all faces except bottom — unresolved).
- Open boiler/machines with a PICKAXE held (wrench right-click = wrench action). Water: water bucket on cursor, click_tank 0. Right-clicking the boiler with a bucket does not fill it.
- One LP boiler starves a compressor (~30 s per fireclay). Use 2 boilers per compressor.
- DRY HOT BOILER FIX: wrench it off and re-place (temp resets).
- !!! Pickaxe-breaking a GT machine destroys it. Use the wrench.
- Placing a machine: front = the direction you LOOK when placing. Stand >=2 blocks away (bounding box blocks placement); use_block sneak on the neighbour face.
- M1 recipes that counted: red alloy, bronze in alloy smelter, steam furnace smelting cobble, compressor 9 redstone -> redstone block.
