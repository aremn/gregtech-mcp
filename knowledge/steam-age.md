# Steam age: recipes and machine mechanics
## Tool recipes (crafting table; GT tools lose 2 dur per craft use)
- Iron hammer = 6 iron + stick (bronze hammer = 6 bronze + stick). Plate = hammer + 2 ingots. File = 2 plates + stick. Wrench = 4 plates + hammer. Rod = file + ingot. Bolt = saw + rod. Screw = file + 2 bolts. Ring = hammer + rod.
- Saw = 2 plates + 2 sticks + file + hammer. Screwdriver = file + hammer + 2 iron rods + stick.
- Wire cutter = 3 plates + 2 rods + screw + file + hammer + screwdriver (iron ~9 iron; bronze version works too).
- Iron mortar = 2 iron + 5 minecraft:stone (smelt cobble). 2 dur per grind; 48 grinds broke a 95-dur mortar.
- Bucket = 3 iron plates + hammer. Wood (soft) mallet = 6 planks + stick. Flint = mortar + gravel.
- Piston = 3 planks + 4 cobble + 1 iron/bronze/STEEL ingot + redstone (a steel ingot gave 2 pistons).
- Crafting planks with a saw in the inventory eats saw durability.
## Bronze
- Mortar: 3 Cu dust + 1 Sn dust -> 3 bronze dust (2x2), smelt. `craft gtceu:copper_dust times=27` = 27 grinds in one call.
- Alloy smelter: 3 Cu + 1 Sn ingot -> 4 bronze (400 t).
## Fuel / smelting facts
- LP solid boiler burns COAL only (logs/planks/raw coal ignored; b re-learned this the hard way). 1 coal = 19200 t (16 min).
- Logs do NOT smelt to charcoal in furnaces here (coke oven only). Raw coal smelts to 2 coal; raw coal is not fuel. Planks/logs/sticks are fine vanilla-furnace fuel.
- NO sand->glass furnace recipe. Glass = alloy smelter glass dust + block mold. Glass dust = quartz sand dust + tiny flint dust (a used it), or hammer + glass.
- Vanilla furnace 10 s/item; LP steam furnace 20 s/item (slower!). Use many vanilla furnaces for bulk smelting.
## Machine recipes
- LP steam solid boiler = 5 bronze plates + wrench + 2 brick BLOCKS + furnace. Brick = smelt clay ball; bricks block = 4 bricks.
- Bronze small pipe = wrench + plate + hammer. Bronze normal pipe = 3 bronze plates + wrench + hammer. bronze_brick_casing = 5 plates + hammer + 3 brick blocks. bronze_machine_casing = 8 plates + hammer.
- LP steam furnace = 7 small pipes + bronze_brick_casing + furnace (cheapest M1).
- LP compressor = 6 pipes + 2 pistons + bronze_machine_casing. LP alloy smelter = 6 pipes + 2 furnaces + bronze_brick_casing. LP extractor = 6 pipes + piston + bronze_machine_casing + GLASS. LP macerator needs 2 diamonds.
- Casting molds: empty mold = 4 steel plates + hammer + file; plate/ball/block mold = empty mold + hammer.
## Steam delivery (most confusing part)
- A machine ON TOP of an LP boiler always gets steam (both runs). a found machines BESIDE a boiler got none; b fed a compressor sandwiched between 2 boilers and a steam furnace on a boiler's side fine. -> Prefer top; after placing check `machine` steam level rises.
- Bronze small pipes: a placed pipe connects only to the clicked block; connect pipe-to-pipe by wrench use_block on the pipe face toward the neighbour. Boiler pushes up into a connected pipe (a fed a 2nd machine this way).
- Steam cost = 2 mB per EU. Recipe needs full EU/t each tick; 1 LP boiler makes ~6-8 mB/t (2 boilers ~16 mB/t measured).
- !!! STARVATION DEADLOCK (b): inputs are consumed at recipe start; if steam < needed per tick, progress decays/resets and the new steam is eaten -> tank never refills, input may be LOST (b lost glass). Heavy recipes (mud_to_clay 30 EU/t = 60 mB/t; alloy smelter 16 EU/t) need a full buffer: pause the machine with a soft mallet right-click ("suspended"), let the tank fill (~3-6 min), resume. Light recipes (compressed fireclay 4 EU/t) run continuously.
- Steam machines need their VENT (back, opposite the front) in free air or they stop (ventBlocked in `machine`). Standing in a vent does heavy damage (20->3 HP).
- Placing a GT machine: FRONT FACES TOWARD THE PLAYER, like a vanilla furnace (a ep12, b ep2, both PBF placements). Plan the vent side = away from you. Verify with `machine` right after placing.
## Boiler operation
- Water BEFORE fuel. Dry + hot boiler: do NOT add water (explosion). a: pickaxe-broke it (dropped itself + fuel), re-placed, water first.
- Water ~115 mB/min per working boiler (~2 buckets per boiler per 15 min). Refill batch in one parallel call: fill bucket / open boiler / click bucket slot / click_tank 0 / put back / close.
- Boilers silently run out of coal/water between long trips -> check fuel+water at the start of every episode; cold boiler needs minutes to heat.
- Open machines with an empty hand/pickaxe: holding a wrench or mallet while right-clicking does the tool action (wrench right-click FROZE the PBF in a; mallet toggles pause).
## Machine quirks
- Output slot holds one item type: leftover of another item blocks the recipe ("waiting" forever). A recipe in progress when you swap inputs still drops its old output. Empty outputs after every swap.
- quick_move out of a GT output slot does nothing: click it (pickup) then click an empty slot.
- Breaking/moving machines is risky: b wrench-broke a steam furnace -> no item recovered; a lost an extractor; a's pickaxe-broken boiler and PBF controller DID drop (pick up by walking into the hole). Place right the first time; if you must move one, have free slots and collect immediately.
- M1 recipes that counted: red alloy, alloy-smelter bronze, steam furnace smelting cobble, compressor 9 redstone -> block.
