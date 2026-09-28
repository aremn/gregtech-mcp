# Steam age: recipes and machine mechanics
## Tool recipes (crafting table; GT tools lose 2 dur per craft use)
- Iron hammer = 6 iron + stick. Plate = hammer + 2 ingots. File = 2 plates + stick. Wrench = 4 plates + hammer. Rod = file + ingot. Bolt x2 = saw + rod. Screw = file + 2 bolts. Ring = hammer + rod.
- Saw = 2 plates + 2 sticks + file + hammer. Screwdriver = file + hammer + 2 iron rods + stick. Wire cutter = 3 plates + 2 rods + screw + file + hammer + screwdriver.
- Mortar = 2 iron (or steel) + 5 minecraft:stone; 2 dur per grind. Bucket = 3 iron plates + hammer. Wood mallet = 6 planks + stick. Flint = mortar + gravel; flint dust = mortar + flint.
- GT iron axe = 2 iron plates + iron + 2 sticks + hammer + file: fells a WHOLE tree from the bottom log (break_block) -> 130+ logs/min; ~200 logs per axe. Fells rubber trees -> logs + resin.
- Piston = 3 planks + 4 cobble + metal ingot + redstone. Iron nuggets need a SAW (ingot -> nuggets). Iron nugget smelts to wrought iron nugget (9 -> WI ingot).
- Flint & steel = small steel gear + flint + small steel spring.
## Vanilla furnace in this pack
- Works: ores/raw -> ingots, raw diamond -> diamond, cobble -> stone, dusts -> ingots.
- Does NOT work: logs -> charcoal (use coke oven), sand -> glass (glass = alloy smelter glass dust + block mold).
## Bronze
- By hand is cheapest: mortar Cu/Sn ingot -> dust (`craft times=N`), 3 Cu dust + 1 Sn dust -> 3 bronze dust, smelt (furnace or steam furnace).
- Alloy smelter Cu+Sn -> bronze is steam-heavy; barely progressed even on an HP boiler.
## Fuel
- Solid boilers burn COAL/CHARCOAL only (LP: 1 charcoal = 19200 t ~16 min; HP: 9600 t ~8 min). Logs, planks, raw coal, creosote NOT burned. Liquid boiler burns creosote.
## Machines
- LP boiler = 5 bronze plates + wrench + 2 brick BLOCKS + furnace. HP solid boiler = 5 steel plates + 2 brick blocks + furnace + wrench (quest High Pressure -> 12 iron/WI/steel).
- Small pipe = plate + wrench + hammer. Normal pipe = 3 plates + wrench + hammer. Brick casing = 5 plates + hammer + 3 brick blocks. Machine casing = 8 plates + hammer.
- LP steam furnace = 7 small pipes + brick casing + furnace (cheapest M1). Compressor = 6 pipes + 2 pistons + machine casing. Alloy smelter = 6 pipes + 2 furnaces + brick casing. Extractor = 6 pipes + piston + machine casing + GLASS. Macerator = 2 diamonds + 4 small pipes + machine casing + 2 pistons.
- Molds: empty = 4 steel plates + hammer + file; plate/ball/block = empty + hammer.
- Macerator: clay block -> 4 clay dust; raw pyrite -> 2 crushed + 14% sulfur (800 t on LP). Extractor: resin -> 3 raw rubber, log/sapling -> 1. Steam furnace: raw iron -> iron (20 s); chalcopyrite -> Cu 1:1; raw vanadium magnetite -> useless dust.
- Primitive pump multiblock exists (water source; unbuilt).
## Steam delivery / orientation
- Boilers push steam out of all non-FRONT faces into adjacent machines (top and sides). Machines beside/on an HP boiler run fine; LP boilers are too weak for alloy smelter/heavy recipes.
- Plain wrench click on a face = output/VENT side; sneak+wrench = FRONT there. LP machine idle with ventBlocked -> wrench a free face. Never stand in a vent.
- Holding a mallet/wrench when right-clicking a GT machine toggles pause / does not open it: select the pickaxe first. Mallet pause still fills buffers.
## Boiler operation (lost most time here)
- Water BEFORE fuel. HP boilers burn water even with a full steam tank: ~95 mB/min idle, ~250 mB/min under turbine load; LP ~half. 4000 mB lasts ~15-40 min. Refill every episode start and end. Feed 1 charcoal at a time with >=3000 water.
- DRY + HOT: do not add water; pickaxe-break (drop lands in its block space; walk into it to pick up; next to water it can be lost) and re-place cold, then water. A dry boiler that has cooled to 0 C is safe to water.
- Boiler screen: water = click_tank 0 after clicking the bucket slot; fuel = menu 36. Carrying a different item and clicking a slot SWAPS them (lost a bucket into the fuel slot).
## Quirks
- Output slot holds one item type: leftover different item blocks the next recipe (alloy smelter, wiremill, assembler, steam furnace).
- Breaking a GT machine loses its fluid and drops its items; walk onto the spot to collect.
- Tiny dark ash fills PBF outputs: throw it.
- Impure dust -> clean: right-click a WATER CAULDRON side face with the stack. Crushed + hammer (2x2) -> impure. Cauldron = 7 iron plates + hammer.
- M1 recipes that counted: steam furnace smelting, red alloy, alloy bronze, compressor.
