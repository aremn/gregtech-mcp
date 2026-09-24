- 1 log -> 4 planks by hand here. Vanilla tools/furnace recipes normal.
- use_block needs visible face (leaves can block top face; use side face).
- 150 actions per episode (every tool call counts!): batch, avoid screen/state spam.
- Baritone `mine N` count is weird; use big N and stop manually. DANGER: mine with no visible ore -> branch-mines hundreds of blocks away and burns pickaxes. Use `mine` only near known veins, with timeout, and check pickaxe durability.
- Baritone set itemSaver false (was true) so it uses tools to 0.
- Baritone needs throwaway blocks (cobble/dirt) IN HOTBAR to pillar up. Long vertical goto may silently fail; go in steps of ~15-20 Y.
- Baritone only uses hotbar tools: swap via open_inventory + click_slot mode swap button=hotbar idx.
- Furnace quick_move: ore->input, fuel->fuel slot automatically.
- Valid baritone ids: gtceu:magnetite_ore, chalcopyrite_ore, cassiterite_ore, tin_ore, copper_ore, coal_ore, iron_ore, tetrahedrite_ore. INVALID: gtceu:limonite_ore, malachite_ore(?), hematite(?)
- raw_magnetite->iron ingot; raw_chalcopyrite->copper; raw_cassiterite->tin (seemed ~2 per raw?); raw_coal->2 coal.
- GT tools: hammer=6 iron+stick; plate=2 ingot+hammer; wrench=4 plates+hammer; file=2 plates+stick; saw=2 plates+2 sticks+file+hammer. mortar=2 iron+5 smooth stone.
- bronze dust = 3 copper dust + 1 tin dust -> 3 (hand). dust = ingot + mortar (craft times N works).
- LP steam solid boiler = 5 bronze plate + wrench + 2 bricks(block) + furnace.
- Quest 'Bronze Age? No Steam Age' (24 bronze ingots) gives 32 clay.
- Coal is scarce around here; use logs/charcoal as fuel.
- EP2: 3 copper dust + 1 tin dust -> 3 bronze dust (verified). raw chalcopyrite -> 1 copper ingot. bronze plate = 2 ingots + hammer. bucket = 3 iron plates + hammer.
- Quest item tasks don't consume; quest_submit claims reward. Got 32 clay from 315DBB3B23F95E0D.
- Furnace screen: slot 0 in,1 fuel,2 out; right-click (button 1) on stack picks half.
- NEVER `goto water` / `mine clay` without a visible reachable target: baritone explores/branch-mines hundreds of blocks away (lost ~6 min, ended 700 blocks off). Always wait_idle with short timeout and check pos.
- Mortar grinding works in 2x2 inventory grid. Mortar breaks fast (~12+ uses from 183 dur?) - bring a spare.
- Old base furnace 140,30,585 only openable via face 'up' (from 141,30,586).
- iron_mortar = 2 iron ingot + 5 minecraft:stone (smooth stone block 'stone' = smelt cobblestone) at crafting table.

- EP3: `goto water` = baritone explores randomly forever (went 700 blocks, never finds). scan never lists water (fluids not shown). use_block on a water block (or through water) fails: 'water is in the way' -> CANNOT fill bucket via use_block targeting water. Need another way (ideas untested: target a solid block so ray just passes the water? cauldron in rain?).
- Throwing items while standing still: you pick them back up. Use offhand slot / crafting grid slots as temporary storage.
- Wrench breaks GT machines and drops them (need a free inventory slot to pick up).
- Placing LP boiler + LP steam alloy smelter (on top of boiler) gave NO milestone.

- WATER PROBLEM (EP3, verified): use_block targeting a water block -> error '<water> at target in the way' (tool rejects fluid as target; water in the PATH is ignored). use_block on solid block behind a water source with empty bucket -> result 'pass', bucket NOT filled. So bucket filling via use_block seems impossible. Untested ideas: waterlogged slab (place slab into water source, then use bucket on the slab = BucketPickup?); Primitive Water Pump multiblock (quest 13901DA3D4F5C5A6, needs treated wood -> creosote/coke oven); cauldron+rain (too slow). Check knowledge/quests 'Steam Machine Behaviour' for water hints.

- EP3 end: placed cobblestone_slab into river at -518,62,352 (via use_block on -517,62,352 face west, standing at -516.4,63,352.5). use_block on the slab (faces up/north) with bucket -> 'cobblestone_slab ... in the way' (tool dislikes non-full blocks?). Next try: face 'up' from a different position (stand directly above/next to it), or a TOP slab (place slab against upper half) / waterlogged stairs; or trapdoor. Also try use_block on slab with sneak=True.

- EP4 DEATH: fell into deep river (15 deep at -517,*,350), sank to bottom y47, then baritone goto to shore pathed along bottom and I DROWNED. Lost whole inventory (tools, 15 bronze, 33 tin, 28 copper, 24 iron). NEVER enter deep water; check air.
- Baritone water-pickup theory: MovementFall into water with empty bucket in hotbar -> baritone selects bucket and right-clicks, BUT only if crosshair hits a solid block within reach (BlockPlaceHelper). Deep water = no block hit = no fill. Use SHALLOW (1-deep) water source with solid block directly under it, fall 3+ blocks into it. Untested in shallow water.
