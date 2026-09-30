# General knowledge (generated from huygens.json; do not edit by hand)

90 facts, 0 refuted, 3 skills. Statuses: verified = checked against the Players' own tool calls; observed = seen in play, not checked; refuted = shown wrong (kept so it is not learned again).

## tools
F10 [tools, VERIFIED +1/-0] `set_circuit x y z N` sets a machine's programmed (ghost) circuit without opening it; N=0 clears it ("circuit":"none").
F11 [tools, observed +1/-0] Keep 3-5 free inventory slots: with all 36 used, mined blocks and drops (incl. a broken machine's drop) stay on the ground or are lost, and tools/crafts get interrupted.
F12 [tools, observed +1/-0] Every tool call counts toward the per-episode action budget (~300-400), including each parallel call and click_slot; results report actionsLeft. Use long waits (1 call) while machines or mining run.
F15 [tools, observed +1/-0] keepInventory is on (a death costs no items) and `teleport` reaches own marks: home/set_mark marks, last death point, world spawn, places stood on, and mapped veins. New places are reached on foot.
F21 [tools, observed +1/-0] place_block with sneak=true places the held block against a chest/machine without opening it, and works where use_block says "far side". A wandering trader or dropped item in the cell blocks placement.
F24 [tools, observed +1/-0] Pickup radius is small (~1-5 blocks): walk onto drops, or use `pickup` nearby.
F25 [tools, observed +1/-0] Holding a mallet or wrench when right-clicking a machine acts on it (pause / set side) instead of opening it: select another item (e.g. pickaxe) first. "Suspended" status = mallet-paused.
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
F23 [screens, observed +1/-0] Slot maps seen: furnace 0 in/1 fuel/2 out; PBF in 0-2, out 3-5; coke oven in 0, out 1; chest 0-26; boilers fuel 36, hotbar k -> 27+k; LV machines: player 0-35, inputs from 37, output ~39, circuit 40. `screen` lists owners/invSlot — check it.
## machines
F44 [machines, observed +1/-0] A placed GT machine's FRONT faces opposite to the player's current facing (place_block doesn't re-aim): `look` the opposite way first. Sneak+wrench on a visible face sets the front any time.
F46 [machines, VERIFIED +1/-0] GT electric multiblocks with a maintenance hatch stay idle until maintenance is fixed: open the hatch with wrench, screwdriver, soft mallet, hammer, wire cutter and crowbar in the inventory (empty cursor) and press its button with click_button; the tools lose durability.
F47 [machines, observed +1/-0] Basic tape was rejected by the maintenance hatch's tape slot; duct tape needs polyethylene. (short-24h-1-4)
F48 [machines, observed +1/-0] A multiblock may not form after its last part is placed: pickaxe-breaking and re-placing the controller forced the structure check and it formed (EBF, short-24h-1-4).
F49 [machines, observed +1/-0] A machine's output slot holds one item type: a leftover different item blocks the next recipe (every machine incl. vanilla furnace). Check outputs first when a machine seems stuck.
F50 [machines, observed +1/-0] Breaking a GT machine loses the fluids in its tanks and its programmed circuit and drops its items; don't break it with a full inventory or next to water (drops lost). Re-placed in the same cell it usually kept its cable link.
F51 [machines, observed +1/-0] The LV assembler has one fluid input tank; to switch fluids the Player broke and re-placed it (fluid lost).
F52 [machines, observed +1/-0] The primitive blast furnace can freeze ("working", progress stuck, mallet no help); pickaxe-breaking and re-placing the controller re-forms it. Never right-click it holding a wrench. Check its progress every episode.
F53 [machines, VERIFIED +1/-0] PBF steel: iron ingot + fuel (coal or charcoal) -> steel in 1800 ticks (90 s) per ingot, with tiny dark ash as a by-product; wrought iron is faster (800 t) and coke dust takes 1500 t.
F54 [machines, observed +1/-0] Coke oven: a log -> 1 charcoal + 250-500 mB creosote in ~45 s. Its 32000 mB tank fills after ~64 logs and the oven STOPS: drain creosote every visit (click_tank with a stack of empty buckets). One coke oven fed about one PBF.
F90 [machines, observed +1/-0] ~400 min went into an EBF before the maintenance hatch was tested, then it sat blocked. Test a multiblock's risky unknowns (maintenance screen, cable linking, power delivery) cheaply before investing in its parts.
F91 [machines, observed +1/-0] EBF shape that formed: 3x3x4 — bottom layer controller (side centre, facing out) + buses/energy hatches/heatproof casings; layers 2-3 a ring of 16 cupronickel coils (hollow centre); top muffler in the centre facing up, maintenance hatch in the top/bottom ring.
F92 [machines, observed +1/-0] PBF shape: 3x3x4 of firebricks with a hollow (air) centre, controller in the middle of one side of layer 2 facing outward; ~32-33 firebrick blocks. Coke oven: 3x3x3 hollow shell of 26 coke bricks + controller in a side centre.
## power
F36 [power, VERIFIED +1/-0] An LV steam turbine outputs EU only from its front face (machine shows energyOutSides = front). Aim its front at the cable/consumer.
F37 [power, observed +1/-0] LV steam turbine: up to 64 mB/t steam -> 32 EU/t (2 mB steam = 1 EU), 16000 mB steam tank, 2048 EU buffer. It reportedly idles below ~640 mB stored steam (short-24h-1).
F38 [power, observed +1/-0] An LV machine without enough power shows "waiting", reason "Insufficient Inputs: GTCEu Energy", and its progress creeps/decays; recipe progress is +1 per powered tick, -2 per unpowered tick, so supply must exceed ~2/3 of the recipe's EU/t or it never finishes.
F39 [power, observed +1/-0] Several machines on one small grid all starve and none completes; inputs can be LOST when a recipe stalls (~40% pyrite lost running two 30 EU/t machines together). Mallet-pause all but one; a paused machine still fills its buffer.
F40 [power, observed +1/-0] LV machines hold 2048 EU and take 32 V input. LV machines accepted power even on their front face (inputVoltage 32 with front toward the cable).
F41 [power, observed +1/-0] Measured plants: 1 HP solid boiler -> turbine ~7.5 EU/t; 2 liquid boilers on 1 turbine ~30 EU/t; 5 liquid boilers + 3 turbines only ~45 EU/t delivered at the EBF (short-24h-1-4).
F42 [power, hypothesis +1/-0] A multiblock with 2+ energy hatches of its top tier reportedly gets the next voltage tier (2 LV hatches -> 128 V), allowing MV recipes like EBF aluminium (120 EU/t). LV energy hatch: 1024 EU buffer, 2 A in.
F43 [power, observed +1/-0] Tin cable carries 1 A; use double cables where several turbines share a segment. Separate turbine networks never merged by placement alone.
F45 [power, observed +1/-0] Cable/pipe linking: a new piece links to the block clicked and to neighbours whose side toward it is already open (open sides persist). With a cable in hand, use_block on an existing cable's visible face links it; a wire cutter can pre-open a side.
## steam
F26 [steam, observed +1/-0] A hot boiler that ran dry explodes when water is poured in: `machine` it right before every pour (noWater + high temperature = don't pour; pickaxe-break it and re-place it cold). A cold (0 C) dry boiler is safe to water.
F27 [steam, observed +1/-0] Boilers make steam only above 100 degrees and keep using water while hot, even unfueled or with full steam; they ran dry between episodes many times. Water before fuel, keep water above fuel, check every episode.
F28 [steam, observed +1/-0] Steam output: LP solid boiler ~6 mB/t, HP solid ~15 mB/t, HP liquid ~30 mB/t (short-24h-1).
F29 [steam, observed +1/-0] Solid boilers burn coal/charcoal but rejected logs and creosote. HP solid ~8 min per charcoal, LP ~16 min.
F30 [steam, observed +1/-0] The HP liquid boiler burns creosote (~250 mB per 3600 ticks, and keeps burning ~75-100 mB/min even when idle). With coke-oven creosote this was the best power fuel found; charcoal goes to the PBF.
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
F66 [ores, observed +1/-0] Furnace smelting of raw ores (per KB): chalcopyrite -> copper, pyrite/magnetite -> iron, garnierite -> nickel, cassiterite sand -> 2 tin, raw redstone -> 5 redstone, raw coal -> 2 coal. Vanadium magnetite gives no iron.
F67 [ores, observed +1/-0] Ore vein centres lie on a 48-block grid (x,z = 8 + 48k), in independent layers by depth, and many are empty. Probe a centre by going down in ~15-block hops and scanning (radius ~12, filter ore).
F68 [ores, observed +1/-0] Vein depths seen in one world (vary by world): magnetite y2-34; nickel y18-45; cassiterite sand y36-52 near lakes; diamond/graphite y-40..-50; chalcopyrite/copper/iron/pyrite y-20..-60; redstone+ruby+cinnabar y-41..-56.
F69 [ores, observed +1/-0] Breaking ores did not add markers to ore_map, and scans did not find surface indicator rocks (short-24h-1).
## mining
F70 [mining, observed +1/-0] Mining yield: `mine 400 <list>` + `wait 240` gave ~100 raw ore per 4 min (cassiterite sand ~90 in 5 min); a pickaxe loses ~170-250 durability per round. Deepslate veins fill the inventory with junk: trash it between rounds.
## crafting
F22 [crafting, observed +1/-0] `craft ... times=N` crafts in batches; craft is refused while a machine screen is open. `recipes <id>` is the recipe viewer (fluids are not indexed); `item_info` shows an item's tooltip.
F55 [crafting, observed +1/-0] The vanilla furnace in this pack does not turn logs into charcoal nor sand into glass; it smelts raw ores, dusts, cobble and nuggets. Charcoal early comes from the coke oven.
F80 [crafting, observed +1/-0] GT crafting tools (hammer, file, saw, wrench...) are not consumed in recipes but lose durability (~2 per craft). Hand-hammered plates cost 2 ingots each; the bender makes 1:1.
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
## quests
F57 [quests, VERIFIED +1/-0] "Charcoal?" quest (36DD94945D5B4A80): holding ~48 logs claims 16 coal. It is locked until The Beginning of it All (0EAF2C5B5EB755C5) is done.
F58 [quests, VERIFIED +1/-0] "Iron, Iron, Iron!" (1ECBA1CBFFB9F625): holding any iron-bearing raw ore claims 32 raw magnetite. Its text says Fortune does not work on GregTech ores.
F59 [quests, observed +1/-0] Early quest rewards (per KB): Onwards to the Age of Bronze (45969FFBF88F4FBB) hold 32 Cu or Sn -> 32 of either; Steam Age (315DBB3B23F95E0D) hold 24 bronze -> 32 clay balls; Steam Macerator (1C50A758A1DE25CB) -> 32 clay dust (claim before placing).
F60 [quests, observed +1/-0] PBF quest (40DE888E6025C646): hold 32 firebrick blocks -> 128 oak logs; claim BEFORE building the PBF. It unlocks the Nether and Malding quests.
F61 [quests, observed +1/-0] Paper route: Journey to the Nether (7CAD6FF241A827F7, just enter the Nether) gives a red steel pickaxe + an enchanted book (-> paper); "Greg has struck again" (76B70EF552B35779) hold 4 paper -> 32 sugar cane.
F62 [quests, observed +1/-0] Steam/LV quest rewards (per KB): Rubber saplings 5193DD03C0742548 -> 8 saplings; Sticky Resin 3144DC68B266730C hold 32 -> 24 redstone; Steam Extractor 1436DB89E21264F3 -> 64 resin; Steam alloy smelter 48AED37B4E20A99A -> 8 bronze plates; High Pressure -> 12 iron/WI/steel.
F63 [quests, observed +1/-0] LV quest rewards (per KB): LV Assembler (hold it) -> 4 circuits + LV hull; LV Bender 10ECB471A77F5136 -> 4 steel plates; Electronics #4 4B979482EF026BFF hold 2 circuits + hull (claim before placing); Sapphire quest checkbox -> 12 green sapphire ore; Aluminium Dust -> 7 Al dust.
F64 [quests, observed +1/-0] No quest rewards aluminium ingots, voltage coils, energy hatches or heating coils (short-24h-1-4 search).
## time
F13 [time, observed +1/-0] Episodes that do almost nothing (a handful of actions, or pure waiting) get the run ended as player_idle/stalled — happened 3 times. When blocked, still do real world work (mine, make steel, build power, explore).
F88 [time, observed +1/-0] Milestones: an LV steam turbine running on a boiler and filling its buffer counted as M2; hulls/parts alone never counted. M1 counted from steam machine recipes (steam furnace, alloy smelter, compressor).
F89 [time, observed +1/-0] Past pace (active min): best run M1 ~98, steel ~206, coke oven ~240, M2 ~398. With a written bill of materials a later session ran ~2x faster than planned (bender 104, EBF formed 497).
F95 [time, observed +2/-0] The world advances only while the player is active: furnaces, PBF and other machines made little progress between episodes, even in a chunk-loaded base (chunk_load is meant to keep an area running while you are away).

## refuted
none

## skills

S1 Refill a steam boiler with water safely [candidate, used 0, ok 0]
when: A boiler's water is low (check it every episode) and there is no automatic water supply.
  1. machine the boiler first: if noWater is true while temperature is high, do NOT pour; pickaxe-break it and re-place it cold
  2. fill empty buckets at water with use_item
  3. use_block on a visible face of the boiler (pickaxe held, not wrench/mallet) to open its screen
  4. click_slot the water bucket to pick it up, then click_tank 0 to pour
  5. close_screen and machine it again to confirm the water level
expect: Water tank rises ~1000 mB per bucket; boiler keeps producing steam.
pitfall: watering a hot dry boiler exploded it
pitfall: click_tank results lag: verify before the next click
pitfall: boilers keep eating water while hot even without fuel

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
