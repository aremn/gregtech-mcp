# Steam age: recipes and machine mechanics (verified in run trial-5h-2 unless marked otherwise)
## Tool recipes (crafting table)
- Iron hammer = 6 iron ingots + stick. Plate = hammer + 2 ingots (this pack makes plates this way, not 1 ingot).
- File, saw, wrench: need iron plates (Important Tools quest).
- Screwdriver = file + hammer + 2 iron rods + stick.
- Wire cutter = 3 plates + file + hammer + screwdriver + 2 rods + screw.
- Knife = file + plate + hammer + stick.
- Iron mortar = 2 iron ingots + 5 minecraft:stone (smelt cobble into stone).
- Bucket = 3 iron plates + hammer. The vanilla iron pickaxe recipe works.
- Piston = 3 planks + 4 cobble + bronze ingot + redstone.
## Bronze
- Mortar turns ingots into dust. 3 copper dust + 1 tin dust -> 3 bronze dust (observed; standard GT would give 4). Smelt the dust in a furnace to get bronze ingots.
- Copper and tin were the bottleneck in both runs.
## Fuel
- The furnace does not make charcoal from logs (trial-5h-1). Burn logs/planks directly in furnaces.
- The LP steam solid boiler did not burn logs (it stayed idle with 12 logs, trial-5h-2). It burned COAL (smelt raw coal into coal).
## Machines
- LP steam solid boiler = 5 bronze plates + wrench + 2 brick BLOCKS (8 bricks) + furnace. Bricks: clay balls smelted.
- Bronze small fluid pipe = wrench + bronze plate + hammer.
- bronze_brick_casing = 5 bronze plates + hammer + 3 brick blocks (12 bricks). The quest item gtceu:bronze_machine_casing is a DIFFERENT item (8 plates). steam_machine_casing (bronze bricks) is also different.
- LP steam alloy smelter = 6 bronze small pipes + 2 furnaces + bronze_brick_casing.
- LP steam compressor = 6 pipes + 2 pistons + casing. It does NOT make plates (bender does).
- LP steam macerator = 2 diamonds + 4 pipes + bronze machine casing + 2 pistons (trial-5h-2 crafted it with 3-4 pipes; check the recipe view).
## Boiler operation
- Fill it with water BEFORE fuel (explosion risk). 1 mB water -> ~160 mB steam, so a few buckets poured by hand last a long time.
- The boiler pushes steam into adjacent machines automatically, on SIDE faces. A machine placed ON TOP got no steam; the side placement worked. (A compressor on the side got 12.8k mB.)
- Place a machine by holding it and sneak-use_block on the boiler's side face.
- First steam recipe (milestone M1): red alloy in the alloy smelter = 1 copper ingot + 4 redstone.
## Next step (not reached): steel via Primitive Blast Furnace
- The PBF needs ~32 firebrick blocks (4 firebrick each = 128 firebrick). Chain (unverified): brick dust + clay dust -> fireclay dust; compress it; smelt it into firebrick. That takes far more than 35 min. Start it right after the first steam machine.
