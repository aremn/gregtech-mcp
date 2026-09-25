# Steam age: recipes and machine mechanics (verified in runs trial-5h-2/3)
## Tool recipes (crafting table)
- Iron hammer = 6 iron ingots + stick. Plate = hammer + 2 ingots (not 1).
- File = 2 plates + stick. Wrench = 4 plates + hammer. Saw = 2 plates + 2 sticks + file + hammer.
- Screwdriver = file + hammer + 2 iron rods + stick. Knife = file + plate + hammer + stick.
- Wire cutter = 3 plates + file + hammer + screwdriver + 2 rods + screw.
- Iron mortar = 2 iron ingots + 5 minecraft:stone (smelt cobble). Loses 2 durability per grind.
- Bucket = 3 iron plates + hammer. Vanilla iron pickaxe recipe works.
- Piston = 3 planks + 4 cobble + bronze ingot + redstone (the craft used bronze; whether iron works is unverified).
## Bronze
- Raw chalcopyrite smelts straight into copper ingots.
- Mortar: craft gtceu:copper_dust / tin_dust directly from ingots. 3 Cu dust + 1 Sn dust -> 3 bronze dust; smelt it.
- Alloy smelter: 3 Cu ingot + 1 Sn ingot -> 4 bronze, 16 EU/t, 400 ticks (better ratio than mortar, but steam-hungry).
## Fuel
- Furnace made no charcoal from logs (trial-5h-1). Convert logs to planks (4/log, 1.5 items each) before fuelling.
- LP SOLID boiler: burns COAL. It refused or ignored logs, planks, lava buckets and raw coal (raw coal sits in the slot without burning). GT raw coal smelts into 2 coal. 1 coal = 19200 ticks (16 min) of burn.
- Lava needs the LP steam LIQUID boiler (7 bronze plates + glass + bronze_brick_casing, unverified).
## Machines
- LP steam solid boiler = 5 bronze plates + wrench + 2 brick BLOCKS + furnace.
- Bronze small fluid pipe = wrench + bronze plate + hammer.
- bronze_brick_casing = 5 bronze plates + hammer + 3 brick blocks. (gtceu:bronze_machine_casing is a different item.)
- LP steam alloy smelter = 6 small pipes + 2 furnaces + casing. LP steam compressor = 6 pipes + 2 pistons + casing (does NOT make plates).
- LP steam macerator = 2 diamonds + pipes + casing + 2 pistons.
## Boiler operation
- Water BEFORE fuel. Heats ~1 deg/23 ticks (~4 min to 400 deg). Machines get steam only above ~400 deg.
- Water use ~100 mB/min at 500 deg: 1000 mB lasts ~10 min under load. Keep an infinite water source next to it, or pour many buckets (buckets stack to 16).
- Steam goes into adjacent machines on SIDE faces. It does NOT come out of the boiler's FRONT face or reach a machine on top. To rotate a machine's front: hold the wrench and use_block sneak=true on the face you want as the front (non-sneak did nothing).
- Right-clicking a machine while holding a wrench = wrench action (it changed the output side). Select a pickaxe before opening machines.
- One LP boiler can't keep a 16 EU/t alloy smelter or a compressor at full speed. Use 2 boilers per machine and don't run two machines on one boiler.
- DRY HOT BOILER FIX: break it with the WRENCH (drops the item) and re-place it. The temperature resets to 0; then add water + coal. Otherwise a dry boiler cools ~1 deg/2 s; water added at 97 deg was safe.
- !!! Breaking a GT machine with a PICKAXE destroyed it (no item drop; contents dropped). Remove machines only with the wrench.
- Steam recipes that counted for M1: red alloy (1 Cu + 4 redstone), bronze in the alloy smelter.
