# General knowledge (generated from huygens.json; do not edit by hand)

96 facts, 1 refuted, 8 skills. Statuses: verified = checked against the Players' own tool calls; observed = seen in play, not checked; refuted = shown wrong (kept so it is not learned again).

## tools
F10 [tools, VERIFIED +1/-0] `set_circuit x y z N` sets a machine's programmed (ghost) circuit without opening it; N=0 clears it ("circuit":"none").
F11 [tools, observed +3/-0] Keep 3-5 free inventory slots: with all 36 used, drops (incl. a broken machine's) stay on the ground or are lost, and craft refuses 'inventory full' even when the result would stack. screen's 'yoursEmpty' count and the INVENTORY FULL alert are unreliable.
F15 [tools, observed +1/-0] keepInventory is on (a death costs no items) and `teleport` reaches own marks: home/set_mark marks, last death point, world spawn, places stood on, and mapped veins. New places are reached on foot.
F21 [tools, observed +1/-0] place_block with sneak=true places the held block against a chest/machine without opening it, and works where use_block says "far side". A wandering trader or dropped item in the cell blocks placement.
F24 [tools, observed +1/-0] Pickup radius is small (~1-5 blocks): walk onto drops, or use `pickup` nearby.
F25 [tools, observed +8/-0] use_tool leaves the tool selected; holding a mallet or wrench when right-clicking a machine acts on it (mallet toggles pause, wrench sets sides; on a furnace: no screen, durability lost) instead of opening it. select_hotbar another item first. "Suspended" status = mallet-paused.
## baritone
F1 [baritone, VERIFIED +1/-0] Baritone `mine` only targets blocks in sight (about 10 blocks, line of sight); with none visible it stops and must be re-issued after moving closer.
F2 [baritone, VERIFIED +1/-0] `mine N <ids>` counts the targets already in the inventory ("Have N valid items") and stops once the total reaches N, so use a large N (e.g. 400).
F3 [baritone, observed +1/-0] In dark tunnels scan/mine see only ~3 blocks; placing torches restores ~10-16. Old "mined out" tunnels still held 100+ ores after torching (short-24h-1).
F4 [baritone, observed +1/-0] Baritone uses only hotbar tools and can move the pickaxe out of the hotbar itself, then mines nothing; `set allowInventory false` (re-set each session) and re-check the hotbar after mining (short-24h-1-4).
F5 [baritone, observed +1/-0] Baritone won't mine blocks touching fluid, and gets stuck on tall trees (break the bottom log with a GT axe instead).
F6 [baritone, observed +1/-0] `goto x z` near water can end underwater and Baritone swims into deep rivers: goto x y z of a dry block; if drowning, baritone_stop + move jump. `goto` onto a block position breaks that block.
F7 [baritone, observed +1/-0] Baritone `sel` builder: stale selections persist and wrecked a base; always `sel clear` first, then sel 1 / sel 2 and fill/walls/shell/replace/cleararea (uses hotbar blocks). `sel shell` built a coke oven shell in ~7 s.
F9 [baritone, observed +1/-0] The arena refuses Baritone `goto <block name>`, `find` and `goto water`.
## screens
F18 [screens, observed +1/-0] click_tank: with a filled bucket on the cursor it pours into the tank; with an empty bucket it drains 1000 mB; with a stack of empty buckets it fills one per click into the inventory. Its result lags: check screen/machine before the next click. Boiler water can't be drained.
F19 [screens, observed +1/-0] Clicking a slot while carrying a different item swaps them; close_screen returns the carried item. Hotbar swap: open_inventory + click_slot mode swap button <hotbar#>. Recheck slot numbers before trash_item (they shift).
F23 [screens, observed +3/-0] Slot maps seen: furnace 0 in/1 fuel/2 out; PBF in 0-2, out 3-5; coke oven in 0, out 1; chest 0-26; boilers fuel 36, hotbar k -> 27+k; LV machines: player 0-35, inputs from 37 (wiremill 37-38, out 39, circuit 40; circuit assembler 37-42, out 43). Check `screen`.
F99 [screens, observed +9/-0] In LV/MV GT machine screens (bender, assembler, wiremill, mixer, extractor, MV electrolyzer) menu slot 36 is not an input: a stack clicked or spread there stays on the cursor. The first item input is slot 37; quick_move from an inventory slot also loads. Check `screen`.
## machines
F44 [machines, observed +1/-0] A placed GT machine's FRONT faces opposite to the player's current facing (place_block doesn't re-aim): `look` the opposite way first. Sneak+wrench on a visible face sets the front any time.
F46 [machines, VERIFIED +2/-0] GT electric multiblocks with a maintenance hatch stay idle until maintenance is fixed: open the hatch with wrench, screwdriver, soft mallet, hammer, wire cutter and crowbar in the inventory (empty cursor) and press its button with click_button; the tools lose durability.
F47 [machines, observed +1/-0] Basic tape was rejected by the maintenance hatch's tape slot; duct tape needs polyethylene. (short-24h-1-4)
F48 [machines, observed +1/-0] A multiblock may not form after its last part is placed: pickaxe-breaking and re-placing the controller forced the structure check and it formed (EBF, short-24h-1-4).
F49 [machines, VERIFIED +4/-0] A machine's output slot holds one item type: a leftover different item blocks the next recipe (every machine incl. vanilla furnace). Check outputs first when a machine seems stuck.
F50 [machines, observed +1/-0] Breaking a GT machine loses the fluids in its tanks and its programmed circuit and drops its items; don't break it with a full inventory or next to water (drops lost). Re-placed in the same cell it usually kept its cable link.
F51 [machines, observed +1/-0] The LV assembler has one fluid input tank; to switch fluids the Player broke and re-placed it (fluid lost).
F52 [machines, observed +1/-0] The primitive blast furnace can freeze ("working", progress stuck, mallet no help); pickaxe-breaking and re-placing the controller re-forms it. Never right-click it holding a wrench. Check its progress every episode.
F53 [machines, VERIFIED +1/-0] PBF steel: iron ingot + fuel (coal or charcoal) -> steel in 1800 ticks (90 s) per ingot, with tiny dark ash as a by-product; wrought iron is faster (800 t) and coke dust takes 1500 t.
F54 [machines, observed +1/-0] Coke oven: a log -> 1 charcoal + 250-500 mB creosote in ~45 s. Its 32000 mB tank fills after ~64 logs and the oven STOPS: drain creosote every visit (click_tank with a stack of empty buckets). One coke oven fed about one PBF.
F90 [machines, observed +1/-0] ~400 min went into an EBF before the maintenance hatch was tested, then it sat blocked. Test a multiblock's risky unknowns (maintenance screen, cable linking, power delivery) cheaply before investing in its parts.
F91 [machines, observed +1/-0] EBF shape that formed: 3x3x4 — bottom layer controller (side centre, facing out) + buses/energy hatches/heatproof casings; layers 2-3 a ring of 16 cupronickel coils (hollow centre); top muffler in the centre facing up, maintenance hatch in the top/bottom ring.
F92 [machines, observed +1/-0] PBF shape: 3x3x4 of firebricks with a hollow (air) centre, controller in the middle of one side of layer 2 facing outward; ~32-33 firebrick blocks. Coke oven: 3x3x3 hollow shell of 26 coke bricks + controller in a side centre.
F100 [machines, observed +3/-0] The LP steam macerator gives ONLY the first output when recycling machines or cables (LV sifter -> steel dust only; chem bath -> 28 rubber dust only; Cu cable -> rubber only). Check `uses` for the first output, or use an LV macerator/extractor to get the metals.
F102 [machines, observed +5/-0] The primitive blast furnace keeps turning iron ingots + coke (1 coke per steel) into steel unattended, even with the Player away (20-26 steel waiting after long gaps); it was the bulk steel source while the EBF steel recipe (iron + O2, 120 EU/t) stalled on a weak steam plant.
F104 [machines, observed +4/-0] Recipe viewer input counts were wrong for GT electrolyzer runs: almandine shown 2x but a run ate 20 dust (-> 2 Al, 3 Fe, 3 Si, O2; 18 never started); clay shown 5, a run ate ~13 (-> 2 Al dust + Na, Li, Si, water). Watch a real run. A full output tank stops the machine.
F105 [machines, observed +5/-0] LV circuit assembler basic circuit (tin recipe) sat 'Insufficient Inputs: Item' with 1 vacuum tube although the viewer shows 1x; with 2-3 tubes + resin board + 2 resistors + red alloy wire it started at once (200 t -> 2 circuits). The good-circuit recipe ran with viewer counts.
F106 [machines, observed +2/-0] LP steam macerator on raw gem ores takes 800 ticks (40 s) per raw ore at full steam: raw sapphire -> 2 crushed; raw emerald yield was high (32 crushed from ~9 raw). Placed against a boiler's side it got steam at once.
F107 [machines, observed +2/-0] LV extractor: 10 glass dust -> 1440 mB molten glass (~15 s); rubber dust -> 144 mB liquid rubber. With its fluid output side set (wrench) toward an adjacent assembler (not its front) and auto-output on (screwdriver), it pushes the fluid into the assembler's tank.
## power
F36 [power, VERIFIED +1/-0] An LV steam turbine outputs EU only from its front face (machine shows energyOutSides = front). Aim its front at the cable/consumer.
F37 [power, observed +1/-0] LV steam turbine: up to 64 mB/t steam -> 32 EU/t (2 mB steam = 1 EU), 16000 mB steam tank, 2048 EU buffer. It reportedly idles below ~640 mB stored steam (short-24h-1).
F38 [power, observed +3/-0] An LV machine without enough power shows "waiting", reason "Insufficient Inputs: GTCEu Energy", and its progress creeps/decays; recipe progress is +1 per powered tick, -2 per unpowered tick, so supply must exceed ~2/3 of the recipe's EU/t or it never finishes.
F39 [power, observed +1/-0] Several machines on one small grid all starve and none completes; inputs can be LOST when a recipe stalls (~40% pyrite lost running two 30 EU/t machines together). Mallet-pause all but one; a paused machine still fills its buffer.
F40 [power, observed +1/-0] LV machines hold 2048 EU and take 32 V input. LV machines accepted power even on their front face (inputVoltage 32 with front toward the cable).
F41 [power, observed +1/-0] Measured plants: 1 HP solid boiler -> turbine ~7.5 EU/t; 2 liquid boilers on 1 turbine ~30 EU/t; 5 liquid boilers + 3 turbines only ~45 EU/t delivered at the EBF (short-24h-1-4).
F42 [power, hypothesis +1/-0] A multiblock with 2+ energy hatches of its top tier reportedly gets the next voltage tier (2 LV hatches -> 128 V), allowing MV recipes like EBF aluminium (120 EU/t). LV energy hatch: 1024 EU buffer, 2 A in.
F43 [power, observed +1/-0] Tin cable carries 1 A; use double cables where several turbines share a segment. Separate turbine networks never merged by placement alone.
F45 [power, observed +1/-0] Cable/pipe linking: a new piece links to the block clicked and to neighbours whose side toward it is already open (open sides persist). With a cable in hand, use_block on an existing cable's visible face links it; a wire cutter can pre-open a side.
F97 [power, REFUTED +1/-0] GT machines do NOT accept energy on their FRONT face (an LV machine whose front faces its cable gets no power).
F98 [power, observed +1/-0] An MV machine (MV polarizer) placed on the LV cable network got power and ran its low-EU recipe (iron ingot magnetizing), showing inputVoltage 128 and an 8192 EU buffer.
F103 [power, observed +3/-0] An LV transformer switched to step-up (screwdriver once), fed by tin cables from LV steam turbines, powered an MV 120 EU/t recipe, but only while the EBF on the same net was mallet-paused (its progress is kept); otherwise the EBF's energy hatches took all the power.
## steam
F26 [steam, observed +1/-0] A hot boiler that ran dry explodes when water is poured in: `machine` it right before every pour (noWater + high temperature = don't pour; pickaxe-break it and re-place it cold). A cold (0 C) dry boiler is safe to water.
F27 [steam, observed +1/-0] Boilers make steam only above 100 degrees and keep using water while hot, even unfueled or with full steam; they ran dry between episodes many times. Water before fuel, keep water above fuel, check every episode.
F28 [steam, observed +1/-0] Steam output: LP solid boiler ~6 mB/t, HP solid ~15 mB/t, HP liquid ~30 mB/t (short-24h-1).
F29 [steam, observed +1/-0] Solid boilers burn coal/charcoal but rejected logs and creosote. HP solid ~8 min per charcoal, LP ~16 min.
F30 [steam, observed +6/-0] HP liquid boiler fuel: creosote ~250 mB per 3600 ticks (~70-100 mB/min even idle; 1 bucket ~12-15 min); lava ~32 mB/min (1 bucket ~31 min). A coke oven makes ~333 mB creosote/min (enough for ~4 boilers) until its input runs out. Charcoal goes to the PBF.
F31 [steam, observed +1/-0] Boilers push steam out of non-front faces (sides and up) into adjacent machines/turbines. An HP boiler placed on top of a turbine did not feed it; place boilers beside or below. Machines beside an LP boiler starve, beside HP boilers run fine.
F32 [steam, observed +1/-0] Steam machines next to a turbine's boiler steal its steam; a newly placed neighbour first soaks up to 32000 mB into its own tank (LV machines have a 32000 mB steam tank).
F33 [steam, observed +1/-0] Steam machines have a vent side: plain wrench click on a face sets the vent, sneak+wrench sets the FRONT. A vent blocked by a block stops the machine after one recipe. Never stand in a vent.
F34 [steam, observed +1/-0] Heavy LP steam recipes (e.g. glass block in the alloy smelter) need more steam than one LP boiler gives: mallet-pause the machine until its steam tank fills, then unpause.
F35 [steam, observed +1/-0] The large bronze boiler burned a charcoal in 20 ticks and a creosote bucket in 80 ticks: useless as a fuel-efficient power source.
## fluids
F77 [fluids, observed +1/-0] A primitive pump multiblock (controller, pump hatch, pump decks, treated wood frames) refilled ~16000 mB water/min in plains; the pump hatch pushes out of its FRONT (sneak+wrench the wanted face). This ended bucket refills of boilers.
F78 [fluids, observed +1/-0] Small wood fluid pipe: 30 mB/t, max 340 K, so it must never touch a boiler's steam side; a pipe chain pump hatch -> boiler water worked. Placing a pipe via use_block on another thin pipe often fails: place_block sneak against the block below.
F79 [fluids, observed +1/-0] HP liquid boiler has three 16000 mB tanks: steam out, water in, fuel in (screen: tank 0 = water, tank 2 = fuel).
## ores
F65 [ores, VERIFIED +1/-0] GT ore blocks come in stone variants (deepslate_, tuff_, granite_, diorite_, andesite_, netherrack_, blackstone_, basalt_ + material_ore): include the variants in `mine` lists.
F66 [ores, observed +3/-0] Furnace smelting of raw ores: chalcopyrite -> copper, pyrite/magnetite -> iron, garnierite -> nickel, cassiterite sand -> 2 tin, raw redstone -> 5 redstone, raw coal -> 2 coal (raw coal itself is not a fuel: start the furnace on planks/sticks). Vanadium magnetite gives no iron.
F67 [ores, observed +1/-0] Ore vein centres lie on a 48-block grid (x,z = 8 + 48k), in independent layers by depth, and many are empty. Probe a centre by going down in ~15-block hops and scanning (radius ~12, filter ore).
F68 [ores, observed +1/-0] Vein depths seen in one world (vary by world): magnetite y2-34; nickel y18-45; cassiterite sand y36-52 near lakes; diamond/graphite y-40..-50; chalcopyrite/copper/iron/pyrite y-20..-60; redstone+ruby+cinnabar y-41..-56.
F69 [ores, observed +1/-0] Breaking ores did not add markers to ore_map, and scans did not find surface indicator rocks (short-24h-1).
## mining
F70 [mining, observed +1/-0] Mining yield: `mine 400 <list>` + `wait 240` gave ~100 raw ore per 4 min (cassiterite sand ~90 in 5 min); a pickaxe loses ~170-250 durability per round. Deepslate veins fill the inventory with junk: trash it between rounds.
## crafting
F22 [crafting, observed +1/-0] `craft ... times=N` crafts in batches; craft is refused while a machine screen is open. `recipes <id>` is the recipe viewer (fluids are not indexed); `item_info` shows an item's tooltip.
F55 [crafting, observed +3/-0] The vanilla furnace in this pack does not turn logs into charcoal nor sand into glass. Glass came from glass dust (quartz sand from sand + mortar, + tiny flint dust) in an alloy smelter with the block casting mold (steam works). Charcoal early comes from the coke oven.
F80 [crafting, observed +1/-0] GT crafting tools (hammer, file, saw, wrench...) are not consumed in recipes but lose durability (~2 per craft). Hand-hammered plates cost 2 ingots each; the bender makes 1:1.
F108 [crafting, observed +3/-0] Pack recipes take gtceu wood plates as planks: the piston recipe eats them, and craft(crafting_table) without a recipe id consumes 4 wood plates when carried. Store wood plates first or give the planks recipe id.
## items
F81 [items, observed +1/-0] A GT axe fells a whole tree from the bottom log (~200 logs per iron axe); it must be in the hotbar for Baritone. Birch forest gave ~65 logs per 4-min round; saplings/sticks fill the inventory every ~60 logs.
F82 [items, observed +1/-0] Sulfur without the Nether: LV centrifuge redstone -> pyrite dust (+ Si, ruby, mercury), then LV electrolyzer pyrite dust -> sulfur + iron dust (30 EU/t). The macerator also gives sulfur as a pyrite byproduct.
F83 [items, observed +1/-0] Glue comes only from the LV centrifuge (sticky resin -> raw rubber dust + glue). Assembler recipes with glue made circuit parts (resistors, boards) without paper, making basic circuits routine (~6 in ~100 min).
F84 [items, observed +1/-0] Aluminium ingots had no route besides the EBF (fluid solidifier had no liquid Al recipe; arc furnace needs Al items). Al dust came from the Sapphire/Aluminium Dust quests and electrolyzing green sapphire.
F85 [items, observed +1/-0] The crowbar needs 4 dye of one colour; with no flowers, white dye came from bone meal (composter fed wheat) in the LV extractor (no hand recipe).
F86 [items, observed +1/-0] Impure dust becomes clean dust by right-clicking a water cauldron's side face with the stack; crushed ore + hammer -> impure dust.
F87 [items, observed +1/-0] Paper: sugar cane + mortar -> paper dust; paper dust + wooden mallet + water bucket (bucket returned) -> paper. Paper was the M2 blocker in several runs (cane search ~150 min).
F93 [items, observed +1/-0] Demand seen: ~70 steel to reach M2, ~250 more for the M3 attempt; ~500+ copper (chalcopyrite is the bulk source; veins get mined out, know 2+); ~40 nickel and ~110 invar for an EBF.
## world
F73 [world, observed +1/-0] Resource spots seen: clay in lush caves (~680 balls from one) and river bottoms; sand on beaches; gravel underwater in rivers; sugar cane rare on river banks; obsidian in ruined portals (10 in one). A world may have no flowers.
F74 [world, observed +1/-0] Rubber trees are sparse and forests get used up (leaves without logs = no tree). A planted rubber sapling farm (~20 saplings) yielded 84 logs + 79 resin in one harvest after ~60 min: plant early.
F75 [world, observed +1/-0] Nether: vein centres at the same 48-grid; one sulfur vein (y28-37, sulfur + pyrite + sphalerite) gave 122 raw sulfur in one trip. Basalt deltas and floor ores under 1-deep lava seas are deadly: don't dig in lava seas.
F76 [world, observed +1/-0] Obsidian by casting: pour lava into a 1-deep pit on solid floor, pour water against the far wall above it, pick the water back up, mine the obsidian (11 in ~15 min, pair-10h-2-a).
## danger
F8 [danger, observed +1/-0] Using Baritone sel fill/clear on lava killed the player several times (Nether lava seas); the builder is now refused when lava is in or next to the selection — use place_block there.
F16 [danger, observed +1/-0] `teleport visited` can put you into your own open shaft, into water, or into a portal (the next wait/goto then sends you through): pick a dry, safe spot beside it.
F71 [danger, observed +1/-0] Lava deaths came from dark-cave gotos and opening deep tunnel walls blind: use short hops, light tunnels, and scan first (scan marks lava "(source)").
F72 [danger, observed +1/-0] Drowning happened in flooded tunnels, underwater river gravel/clay digging and bucket work next to water; on the DROWNING alert stop Baritone and move jump.
F101 [danger, observed +2/-0] Nether lava: breaking a block next to hidden lava or next to a source being scooped let flowing lava into the Player's cell within seconds (placing a block into it put the Player IN lava): two deaths. Only scoop sources visible without breaking blocks, from 2+ blocks away.
## quests
F57 [quests, VERIFIED +1/-0] "Charcoal?" quest (36DD94945D5B4A80): holding ~48 logs claims 16 coal. It is locked until The Beginning of it All (0EAF2C5B5EB755C5) is done.
F58 [quests, VERIFIED +1/-0] "Iron, Iron, Iron!" (1ECBA1CBFFB9F625): holding any iron-bearing raw ore claims 32 raw magnetite. Its text says Fortune does not work on GregTech ores.
F59 [quests, observed +1/-0] Early quest rewards (per KB): Onwards to the Age of Bronze (45969FFBF88F4FBB) hold 32 Cu or Sn -> 32 of either; Steam Age (315DBB3B23F95E0D) hold 24 bronze -> 32 clay balls; Steam Macerator (1C50A758A1DE25CB) -> 32 clay dust (claim before placing).
F60 [quests, observed +1/-0] PBF quest (40DE888E6025C646): hold 32 firebrick blocks -> 128 oak logs; claim BEFORE building the PBF. It unlocks the Nether and Malding quests.
F61 [quests, observed +1/-0] Paper route: Journey to the Nether (7CAD6FF241A827F7, just enter the Nether) gives a red steel pickaxe + an enchanted book (-> paper); "Greg has struck again" (76B70EF552B35779) hold 4 paper -> 32 sugar cane.
F62 [quests, observed +1/-0] Steam/LV quest rewards (per KB): Rubber saplings 5193DD03C0742548 -> 8 saplings; Sticky Resin 3144DC68B266730C hold 32 -> 24 redstone; Steam Extractor 1436DB89E21264F3 -> 64 resin; Steam alloy smelter 48AED37B4E20A99A -> 8 bronze plates; High Pressure -> 12 iron/WI/steel.
F63 [quests, observed +1/-0] LV quest rewards (per KB): LV Assembler (hold it) -> 4 circuits + LV hull; LV Bender 10ECB471A77F5136 -> 4 steel plates; Electronics #4 4B979482EF026BFF hold 2 circuits + hull (claim before placing); Sapphire quest checkbox -> 12 green sapphire ore; Aluminium Dust -> 7 Al dust.
F64 [quests, observed +1/-0] No quest rewards aluminium ingots, voltage coils, energy hatches or heating coils (short-24h-1-4 search).

## refuted
F97 [power, REFUTED +1/-0] GT machines do NOT accept energy on their FRONT face (an LV machine whose front faces its cable gets no power).

## skills

S1 Pour fuel or water buckets into a boiler [candidate, used 11, ok 11]
when: A liquid boiler is low on creosote/lava, or a boiler needs water by hand
  1. `machine` the boiler first: note temperature, water, fuel. If it is hot AND has no water, do NOT pour water: break it with the pickaxe and re-place it cold
  2. Teleport to the boiler's standing spot (see places) and use_block the listed face to open its screen
  3. click_slot the filled bucket (it goes onto the cursor)
  4. click_tank 2 for fuel (creosote/lava) or click_tank 0 for water
  5. click_slot the same slot again to put the empty bucket back; repeat for the next bucket
  6. close_screen, then `machine` the boiler to confirm the new amounts (click results lag)
expect: Each bucket adds 1000 mB; boiler shows the new level and keeps working
pitfall: An EMPTY bucket on the cursor + click_tank drains 1000 mB out
pitfall: The fuel tank refuses lava while creosote is still in it
pitfall: Keep water above fuel; a hot dry boiler explodes when watered
pitfall: Clicking a slot while carrying a different item swaps them

S2 Mine a known ore vein [proven, used 0, ok 0]
when: You need a batch of raw ore from a vein you have found or mapped.
  1. trash_item or store junk until 4+ slots are free; select_hotbar the pickaxe
  2. teleport to the vein (or walk there); place torches with place_block if the tunnel is dark
  3. scan with filter ore to see which ore blocks are in sight
  4. baritone mine with a large count and every stone variant of the wanted ore
  5. wait 180-240 s (one call) while it mines, then state to check inventory and hotbar
  6. trash_item stone/deepslate junk, then baritone mine again after moving when it said no target in sight
expect: Roughly 100 raw ore per 4-minute round in a good vein.
pitfall: mine stops at the requested total counting what you already carry
pitfall: a full inventory leaves drops on the ground
pitfall: never open walls blind at depth: lava

S3 Fix a multiblock's maintenance hatch [candidate, used 0, ok 0]
when: A formed GT electric multiblock with a maintenance hatch stays idle.
  1. state to check wrench, screwdriver, soft mallet, hammer, wire cutter and crowbar are all in the inventory
  2. use_block on the maintenance hatch with an empty cursor to open its screen
  3. screen to list its buttons, then click_button the fix button
  4. close_screen, then machine the controller to see it working
expect: The tools each lose a little durability and the multiblock starts its recipe.
pitfall: basic tape was rejected by the tape slot

S4 Load or unload a machine or chest by item name [proven, used 0, ok 0]
when: Moving specific items between the inventory and a GT machine, furnace or chest
  1. Teleport to the listed standing spot and use_block the listed face
  2. `transfer out` with the item named to take outputs (clear leftover byproducts that block the next recipe)
  3. `transfer in` with the item named (include_hotbar if it sits in the hotbar) to load inputs; set_circuit if the recipe needs a circuit
  4. close_screen and `machine` it: status working and progress rising
expect: Only the named stacks move; the machine starts its recipe
pitfall: transfer without an item moves EVERYTHING
pitfall: Some steam machines refuse shift-click: pick up the stack and click the input slot
pitfall: A full chest silently refuses items
pitfall: An output slot holding a different item blocks the recipe

S5 Fill buckets from a machine tank [proven, used 6, ok 6]
when: Taking creosote from the coke oven, liquid rubber/glue/oxygen out of an LV machine, or molten metal from the extractor
  1. state: check there is one free inventory slot per bucket wanted (filled GT buckets do not stack); trash_item or store junk if not
  2. use_block the machine's listed face from its standing spot to open its screen
  3. click_slot your stack of empty buckets so the whole stack is on the cursor
  4. click_tank <tank> once per bucket: each click fills one bucket into the inventory
  5. click_slot to put the rest of the empty stack back, then `screen` to count the filled buckets
expect: One filled bucket per click (only while the tank holds >= 1000 mB)
pitfall: With a full inventory the filled buckets drop on the ground
pitfall: Less than 1000 mB cannot be taken
pitfall: GT fluid cells do nothing with click_tank

S6 Probe a grid centre for an ore vein [proven, used 2, ok 2]
when: Looking for a new vein (veins sit at grid centres 8+48k)
  1. trash_item or store junk first: keep 5+ free slots and 2 pickaxes in the HOTBAR
  2. teleport to a known dry surface spot near the centre (or baritone goto x z from the surface, never from underground)
  3. baritone goto the centre at a deeper y in ~15-30 block hops (it digs a shaft); wait_idle
  4. scan radius 12 filter ore at each depth (place_nearby torches if dark)
  5. baritone mine N with the full ore id list incl. deepslate/tuff/granite variants; wait 180-240
  6. trash_item stone/deepslate junk between rounds; note the result in the probe map project
expect: ~70-100 pick durability and ~6-8 actions per probe; a fresh vein gives dozens of ores in a few minutes
pitfall: goto x z at a lake ends in water and baritone sinks: pick a dry grass block (scan filter grass_block) and goto x y z
pitfall: Teleporting onto an open shaft drops you down it
pitfall: Full inventory = lost drops and unreliable probes: the tunnel's dug ores ARE the probe, so trash stone/netherrack/basalt after every hop
pitfall: Never open walls blind near lava
pitfall: Nether: a 48-block tunnel hop costs ~100 pickaxe durability; carry many stone pickaxes (blackstone) + crafting table + sticks
pitfall: Nether lava pockets stop baritone mid-hop: teleport 'visited' to another probed centre and approach from there

S7 Swap a machine into a powered cable cell [proven, used 17, ok 15]
when: Putting a new or different LV/MV machine where an old one sat on the cable (e.g. to flush a fluid tank or temporarily use another machine)
  1. state: keep 3+ free inventory slots (a drop with a full inventory can vanish)
  2. use_block the old machine and transfer out its items; skill S3 on its tank to save fluid worth keeping
  3. break_block the old machine with the WRENCH selected (goes straight to the inventory)
  4. select_hotbar the new machine, place_block the same cell with sneak=true from the usual standing spot
  5. `machine` it: check front and energy; set the front with use_tool wrench sneak on the wanted side if needed; set_circuit again (circuits are lost)
  6. `machine` again after ~1 min (or `observe`) to confirm progress rises while it works
expect: The new machine is powered through the cable sides that were already open in that cell
pitfall: Stored EU carries over, so a short run does not prove the link
pitfall: Once a re-placed machine got no power: check the cable side toward it with the wire cutter
pitfall: Fluids in the old machine are lost (also the way to flush a tank)
pitfall: A broken machine may drop as an item instead of going to the inventory, sometimes into the cable cell below; walk_to exactly onto the cell centre and pickup. Two machines were lost this way (s7ep24, s7ep34)
pitfall: pickup can walk you INTO the cell: teleport back before placing
pitfall: Crafting can move the wrench out of the hotbar: check `state`

S8 Lava run: refuel liquid boilers from a deep lava pool [proven, used 5, ok 4]
when: Liquid boilers are empty and the EBF/turbines starve; a marked lava-pool standing spot exists
  1. teleport to the lava-pool mark; alerts_mute LAVA NEARBY 10 min
  2. place the drum with place_block on a solid cell within reach (check it is EMPTY with `machine`; craft it alone in the 2x2 grid to empty it)
  3. scan filter 'lava (source)' radius 8; if sources are out of reach, baritone goto a cell nearer (carry cobblestone: Baritone bridges over lava with it)
  4. select the bucket; use_item aimed at a source's top face edge nearest you (y = source y + 0.9); then use_block the placed drum with the lava bucket (2 actions per 1000 mB)
  5. repeat until the drum holds ~15000 mB (machine on the drum shows it)
  6. break the drum with the pickaxe, then `pickup` radius 6 BEFORE teleporting (it drops on the ground)
  7. at the plant: place the drum where a bucket can reach it (see place notes) or keep it; per boiler: bucket use_block drum, use_block boiler face, click_slot bucket, click_tank 2, click_slot back, close_screen
expect: Fuel tank shows 1000-2000 mB lava; steam appears; EBF progress climbs faster
pitfall: Never walk off the pool mark; never break a block next to hidden lava (death in the Nether s7ep20)
pitfall: Drum item on the cursor + click_tank dumps ALL of it into one tank
pitfall: A deepslate ceiling can block the aim: break it if nothing is above it
pitfall: Scooped sources do not come back: scan again each trip
