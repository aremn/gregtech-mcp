# Steam age: recipes and machine mechanics
## Tool recipes (crafting table; GT tools lose 2 dur per craft use)
- Iron hammer = 6 iron + stick. Plate = hammer + 2 ingots. File = 2 plates + stick. Wrench = 4 plates + hammer. Rod = file + ingot. Bolt x2 = saw + rod. Screw = file + 2 bolts. Ring = hammer + rod.
- Saw = 2 plates + 2 sticks + file + hammer. Screwdriver = file + hammer + 2 iron rods + stick. Wire cutter = 3 plates + 2 rods + screw + file + hammer + screwdriver.
- Iron mortar = 2 iron + 5 minecraft:stone; 255 dur, 2 per grind. Bucket = 3 iron plates + hammer. Wood mallet = 6 planks + stick. Flint = mortar + gravel. Iron knife, brick form exist (brick form used for coke clay).
- GT iron axe = 2 iron plates + iron + 2 sticks + hammer + file: fells a WHOLE tree from the bottom log (break_block) -> 130+ logs/min; ~200 logs per axe. Also fells rubber trees -> resin.
- Piston = 3 planks + 4 cobble + metal ingot + redstone. Saw in inventory: 1 log -> 6 planks (sometimes eats saw dur).
- Flint & steel = small steel gear + flint + small steel spring.
## Bronze
- Mortar: 3 Cu dust + 1 Sn dust -> 3 bronze dust (`craft ... times=N`), smelt in vanilla furnace (faster than a starved steam furnace).
- Alloy smelter 3 Cu + 1 Sn -> 4 bronze (400 t) drains ~12800 steam/recipe: LP boiler can't keep up, progress resets. Pause with mallet until ~16000 steam -> 2 recipes.
## Fuel
- LP/HP SOLID boiler burns COAL/CHARCOAL only (1 = 19200 t ~16 min in LP). Logs, planks, raw coal, creosote buckets NOT burned. Liquid boiler burns creosote.
- Logs do NOT smelt to charcoal in a furnace: use the COKE OVEN (steel-pbf). Planks 4x better furnace fuel than logs (1 log -> 4-6 planks).
## Machines
- LP boiler = 5 bronze plates + wrench + 2 brick BLOCKS + furnace. HP solid boiler (steel-based) gives quest High Pressure (12 iron/WI/steel).
- Small pipe = plate + wrench + hammer. Normal pipe = 3 plates + wrench + hammer. Brick casing = 5 plates + hammer + 3 brick blocks. Machine casing = 8 plates + hammer.
- LP steam furnace = 7 small pipes + brick casing + furnace (cheapest M1). Compressor = 6 pipes + 2 pistons + machine casing. Alloy smelter = 6 pipes + 2 furnaces + brick casing. Extractor = 6 pipes + piston + machine casing + GLASS. Macerator needs 2 diamonds + pistons.
- Molds: empty = 4 steel plates + hammer + file; plate/ball/block = empty + hammer.
- Macerator: clay block -> 4 clay dust; no byproducts on LP. Extractor: resin -> 3 raw rubber (300 t).
## Steam delivery / orientation
- One machine on TOP of each boiler (sneak + use_block top face). Boilers do not output through their FRONT.
- Plain wrench click on a face = output/VENT side there; sneak+wrench = FRONT there. LP machine idle with ventBlocked -> wrench a free face. Never stand in a vent ("boiled alive").
- Holding a mallet (or wrench) when right-clicking a GT machine toggles pause / does not open it: select the pickaxe first. Mallet pause = let steam buffer fill, then unpause.
- LP boiler 6 mB/t, far below alloy smelter/heavy recipes; HP boiler ran the alloy smelter (rubber ingots) where LP starved completely. Cold boiler needs minutes to heat.
## Boiler operation
- Water BEFORE fuel. Water ~1 bucket per 5-10 min of use; check every episode start. DRY + HOT: don't add water; pickaxe-break (fuel drops to you) and re-place cold, then water. Found dry+hot 5 times in short-24h-1 - fill before leaving, keep fuel low.
- Boiler screen: click_tank 0 with water bucket; fuel = menu 36.
## Quirks
- Output slot holds one item type: leftover different item blocks the next recipe (take output before switching).
- Breaking a machine next to water: drop can vanish (lost an LP extractor twice across runs). Stand on dry ground within ~1 block.
- Tiny dark ash fills PBF outputs: throw it.
- Impure dust -> clean: water cauldron (see mv-path). Crushed + hammer (2x2) -> impure.
- M1 recipes that counted: steam furnace smelting, red alloy, alloy bronze, compressor.
