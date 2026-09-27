# Steam age: recipes and machine mechanics
## Tool recipes (crafting table; GT tools lose 2 dur per craft use)
- Iron hammer = 6 iron + stick. Plate = hammer + 2 ingots. File = 2 plates + stick. Wrench = 4 plates + hammer. Rod = file + ingot. Bolt x2 = saw + rod. Screw = file + 2 bolts. Ring = hammer + rod.
- Saw = 2 plates + 2 sticks + file + hammer. Screwdriver = file + hammer + 2 iron rods + stick.
- Wire cutter = 3 plates + 2 rods + screw + file + hammer + screwdriver.
- Iron mortar = 2 iron + 5 minecraft:stone (smelted cobble); 255 dur, 2 per grind.
- Bucket = 3 iron plates + hammer. Wood (soft) mallet = 6 planks + stick (gtceu:wood_mallet). Flint = mortar + gravel.
- Piston = 3 planks + 4 cobble + iron/bronze/steel ingot + REDSTONE (no redstone = no piston = no compressor/extractor; b stalled here).
- Saw in inventory: 1 log -> 6 planks (uses saw durability, saw stays in grid).
## Bronze
- Mortar: 3 Cu dust + 1 Sn dust -> 3 bronze dust (2x2), smelt. `craft gtceu:copper_dust times=27` = 27 grinds in one call.
- Alloy smelter: 3 Cu + 1 Sn -> 4 bronze (400 t, 16 EU/t = 32 mB/t: one LP boiler cannot sustain it, needs mallet-pause).
## Fuel / smelting
- LP solid boiler burns COAL or CHARCOAL only (19200 t = 16 min each). Logs, planks, RAW coal are accepted in the slot but NOT burned (both pair-10h-2 runs lost boiler time to this).
- Logs do NOT smelt to charcoal. Raw coal -> 2 coal. Planks/logs fine vanilla furnace fuel.
- No sand->glass furnace recipe (see lv-path glass).
- Vanilla furnace 10 s/item; LP steam furnace 20 s/item + ~1150 mB steam/item -> use many vanilla furnaces (a ran 8).
## Machine recipes
- LP steam solid boiler = 5 bronze plates + wrench + 2 brick BLOCKS + furnace.
- Bronze small pipe = wrench + plate + hammer. Normal pipe = 3 plates + wrench + hammer. bronze_brick_casing = 5 plates + hammer + 3 brick blocks. bronze_machine_casing = 8 plates + hammer.
- LP steam furnace = 7 small pipes + brick casing + furnace (cheapest M1). LP compressor = 6 pipes + 2 pistons + machine casing. LP alloy smelter = 6 pipes + 2 furnaces + brick casing. LP extractor = 6 pipes + piston + machine casing + GLASS. LP macerator needs 2 diamonds + pistons.
- Casting molds: empty mold = 4 steel plates + hammer + file; plate/ball/block mold = empty mold + hammer.
## Steam delivery
- pair-10h-2-a: an LP boiler fed ONLY the machine directly on top (not sides). Earlier b fed side machines. -> Always put the machine on top; one machine per boiler; check `machine` steam rising.
- Placing on a boiler: sneak + use_block on the boiler's top face; front faces the player. Machines open from any face.
- Steam cost 2 mB/EU; 1 LP boiler ~6-8 mB/t when hot; from cold it needs ~8 min to reach ~400C before machines run.
- Recipe speeds on 1 LP boiler (a): macerator raw chalcopyrite 800 t (40 s), clay/brick -> dust 15 t; compressor fireclay 160 t; extractor resin 300 t; alloy smelter rubber ingot 200 t, rubber plate ~2 s with full buffer.
- STARVATION: heavy recipes (alloy smelter 16 EU/t, mud_to_clay 30 EU/t) sit at 1/400 forever. Fix = soft mallet right-click (pause) ~3-4 min until 16000 mB, right-click again -> runs fast. Or 2 boilers per machine. CAREFUL: right-clicking with the mallet in hand toggles pause instead of opening.
- VENT (back side) must be free air (`machine` shows ventBlocked). Standing in a vent hurts a lot. Wrench click on a face (no sneak) sets vent/output side; sneak+wrench sets front. Point vents UP or away from walkways.
## Boiler operation
- Water BEFORE fuel. Dry + hot: do NOT add water; pickaxe-break it (drops itself; walk to pick up), re-place (temp 0), then water.
- Water use: ~115-130 mB/min per working boiler (a: 5900 -> 24 mB in 45 min). 16000 mB max. Check water every ~20 min and at every episode start; before ending an episode fill water and limit coal (a found it dry+hot twice).
- Boiler screen: click_tank 0 with a water bucket on cursor = water; tank 1 steam; fuel = menu 36.
## Machine quirks
- Output slot holds one item type: a leftover different item blocks the recipe ("waiting" - looks like steam starvation but is not; a lost a long time to 2 coke oven bricks in the output).
- quick_move out of a GT output slot may fail: pick up + click empty slot.
- Pickaxe-broken GT machines/boilers DROP (may fall off the boiler: walk around). Take items out first. Wrench-breaking lost a machine once (older run).
- M1 recipes that counted: red alloy, alloy-smelter bronze, steam furnace smelting, compressor redstone block.
