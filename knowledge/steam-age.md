# Steam age: recipes and machine mechanics
## Tool recipes (crafting table; GT tools lose 2 dur per craft use)
- Iron hammer = 6 iron + stick. Plate = hammer + 2 ingots. File = 2 plates + stick. Wrench = 4 plates + hammer. Rod = file + ingot (4 file dur). Bolt x2 = saw + rod. Screw = file + 2 bolts. Ring = hammer + rod.
- Saw = 2 plates + 2 sticks + file + hammer. Screwdriver = file + hammer + 2 iron rods + stick. Wire cutter = 3 plates + 2 rods + screw + file + hammer + screwdriver. Knife exists (rubber rings). Crowbar needs 4 dye.
- Mortar = 2 iron/steel + 5 minecraft:stone. Bucket = 3 iron plates + hammer (3x3). Wood mallet = 6 planks + stick. Flint = mortar + gravel; flint dust = mortar + flint (-> 9 tiny).
- GT axe (iron: 2 plates + iron + 2 sticks + hammer + file; steel same with steel) fells a WHOLE tree from the bottom log -> ~200 logs per iron axe; axe must be in the HOTBAR for Baritone. Steel pickaxe = 1 steel plate + 2 steel + 2 sticks + file + hammer (511 dur).
- Iron ingot + saw -> 9 nuggets. Iron nugget smelts -> wrought iron nugget; 9 -> WI ingot (3x3). Hand hammer plates cost 2 ingots; bender 1.
## Vanilla furnace in this pack
- Works: raw ores -> ingots (pyrite -> iron, chalcopyrite -> Cu, cassiterite SAND -> 2 tin, raw redstone -> 5 redstone), raw diamond -> diamond, cobble -> stone, dusts -> ingots, nuggets -> WI nuggets.
- Does NOT work: logs -> charcoal, sand -> glass. Output slot holding a different item silently blocks smelting.
## Bronze / invar
- Bronze by hand: mortar Cu/Sn -> dust (`craft times=N`), 3 Cu + 1 Sn dust -> 3 bronze dust, smelt. Alloy smelter Cu+Sn barely progresses on steam.
- Invar: LP steam ALLOY SMELTER 2 iron ingots + 1 nickel ingot -> 3 (fast on liquid-boiler steam). Tin alloy: 1 iron + 1 tin -> 2.
## Machines
- LP boiler = 5 bronze plates + wrench + 2 brick BLOCKS + furnace. HP solid boiler = 5 steel plates + 2 brick blocks + furnace + wrench. HP liquid boiler: see power.
- Small pipe = plate + wrench + hammer. Normal pipe = 3 plates + wrench + hammer. Brick casing = 5 plates + hammer + 3 brick blocks. Machine casing = 8 plates + hammer.
- LP steam furnace = 7 small pipes + brick casing + furnace (cheapest M1). Compressor = 6 pipes + 2 pistons + machine casing. Alloy smelter = 6 pipes + 2 furnaces + brick casing. Extractor = 6 pipes + piston + machine casing + GLASS. Macerator = 2 diamonds + 4 small pipes + machine casing + 2 pistons.
- Molds: empty = 4 steel plates + hammer + file; plate/ball/block = empty + hammer.
- Macerator: clay block -> 4 clay dust; raw pyrite -> 2 crushed + 14% sulfur. Extractor: resin -> 3 raw rubber, log/sapling -> 1. Steam furnace: raw iron -> iron 20 s; vanadium magnetite -> useless dust.
- Heavy LP recipes (glass block in alloy smelter) need more steam than 1 boiler: mallet-pause the machine until its steam tank fills, then unpause.
## Steam delivery / orientation
- Boilers push steam out of non-front faces (sides, up) into adjacent machines. Machines beside an HP solid or liquid boiler run fine; on LP boilers they starve.
- Plain wrench click on a face = vent side; sneak+wrench = FRONT. Vent blocked by an adjacent block -> machine stops after 1 recipe: wrench a free face. Never stand in a vent.
- Holding a mallet/wrench when right-clicking a machine pauses it/doesn't open it: select the pickaxe first. "Suspended" = mallet-paused.
## Boiler operation (see power for liquid boilers)
- Water BEFORE fuel. HP solid boilers burn water even with full steam (~70-250 mB/min). Refill every episode; feed 1-3 charcoal. Hot + dry -> pickaxe-break, re-place cold (never pour: explosion). Cold (0 C) dry boiler is safe to water.
- Boiler screen: hotbar k = slot 27+k, fuel 36; water = click bucket slot then click_tank 0 (~5 calls per bucket).
## Quirks
- Output slot holds one item type: a leftover different item blocks the next recipe (every machine). Check outputs first when "stuck".
- Breaking a GT machine loses its fluids and its ghost circuit, drops items; walk onto the spot. Never with a full inventory or next to water.
- Impure dust -> clean: right-click a WATER CAULDRON side face with the stack. Crushed + hammer -> impure.
- M1 recipes that counted: steam furnace smelting, red alloy, alloy bronze, compressor.
