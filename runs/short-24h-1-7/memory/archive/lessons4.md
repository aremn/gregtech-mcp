# LESSONS 4 (lessons, lessons2, lessons3 full)
- s6ep14: EBF INPUT BUS = 927 68 525 (front south; mark "ebf input" 927 68 526, use_block face south, transfer in aluminium_dust). Output bus 928 68 525 (open face EAST from visited 930 67 526, transfer out).
- s6ep14: With ALL boilers fueled+hot (B2 had been empty = T1 half-starved) the EBF ran Al at ~FULL speed (301->750 in ~25 s). Slow EBF => first check B1/B2/#6/#7 fuel+temperature. Turbine buffer 1952/2048 + full steam is the normal full state (not a fault).
- s6ep14: Centrifuge 924 68 523 opens with use_block face UP standing on its top (teleport visited 924 69 523); electrolyzer 924 69 522 face SOUTH from the same spot. transfer out/in works for both.
- s6ep14: Underground magnetite mining is dark (~3 block vision): ~15 raw per 10 actions + 4 trash actions. Raw magnetite smelts to iron ingot (furnace). Vanadium magnetite does not.
- s6ep14: Nether lava: stand at mark "nether lava3" (110 61 8), use_item on x.5 59.9 z.5 sources within ~3.5 blocks. baritone goto near lava bridges safely.
- s6ep14: Cross-dimension "visited" teleport refused -> use a mark (b1west, t3top, b2north) first, then visited.
- s6ep14: episode cap 300 actions reached at ~active min 392 (~21 active min). Knowledge base (knowledge_list) has nothing beyond my notes for MV/power.

- s6ep15: `transfer out` with NO item takes EVERYTHING (junk first) -> always name the item or quick_move specific chest slots. `transfer in` (no item) moves all main-inv stacks; a 27-slot chest overflows silently.
- s6ep15: Electrolyzer stalls when its O2 output tank is full: empty bucket on cursor + click_tank 1 -> gtceu:oxygen_bucket.
- s6ep15: Crushed sulfur does NOT smelt; RAW sulfur smelts 1:1 to sulfur dust (furnace). Don't macerate raw sulfur.
- s6ep15: magnetic iron rod by hand = iron rod + 4 redstone (table). LV motor = 2 tin cable + 4 Cu wire + 2 iron rods + mag rod.
- s6ep15: Episode cap hit after ~290 actions at min ~404 (only ~12 active min!). Chest juggling ate ~60 actions. Keep inventory organized; avoid bulk transfers.

- s6ep16: LP STEAM ALLOY SMELTER runs 16 EU/t recipes: glass dust + BALL CASTING MOLD -> glass tube (320 t). Glass dust = glass + hammer (2x2). Ball mold = empty mold (4 steel plates + hammer + file) + hammer.
- s6ep16: LV ASSEMBLER 923 68 523 had NO POWER (cable 923 68 522 south side closed). Fixed: break assembler, stand IN its cell, wire cutter on cable south face, re-place from 924 69 523 (front south). Check `machine` energy of any machine that seems idle.
- s6ep16: assembler has ONE fluid tank: glue and liquid rubber can't be loaded together -> use up glue first. Extractor: rubber ingot -> 144 mB liquid rubber (bucket it out at >=1000). Conveyor in assembler = 864 mB rubber + 2 motors + tin cable (circ 1); red alloy cable = 144 mB + wire.
- s6ep16: Iron wire cutter = 3 iron plates + 2 iron rods + iron screw + file/hammer/screwdriver. Knife = iron plate + stick + file + hammer. Furnace fuel: pick up stack, button 1 on fuel slot = 1 item per click (costly) -> better: put whole stack in.
- s6ep16: chest 924 68 524 (face up from 924 69 523): 55 RAW RUBBER, ~99 resin, 32 raw gold, 18 Al ingots, steel axe, tin wire 18, bronze foil 56, 3 sugar cane.

- s6ep17: !!! DIED: teleport visited 200 33 10 (Nether sulfur vein) landed IN LAVA (lava flowed in since). Never teleport "visited" in the Nether near the vein; use a mark and baritone goto instead, check scan first.
- s6ep17: glue = centrifuge sticky resin (100 mB glue + 3 raw rubber, 400 t). Fluid hatches (EBF O2 for arsenic) = assembler LV hull + wood drum + 576 mB glue (circ 1 input / circ 2 output). Phenolic circuit board = assembler 50 mB glue + wood dust circ 1.
- s6ep17: LV chem bath crafted (2 conveyors + pump + 2 basic circuits + 2 glass + tin cable + hull). Conveyor/red alloy cable via assembler liquid rubber works. Bucket click_tank responses are stale: check `screen` after.

- s6ep18: BARITONE mine/goto gets STUCK (no digging) when no pickaxe is in the HOTBAR -> keep a good pickaxe in hotbar 3. Mining picks up tons of junk (cobble/andesite/granite/stone dust): trash_item them each pass (inventory full = lost drops).
- s6ep18: fresh vein = great yields: magnetite vein 920,296 stone layer (y30-43) gave 65 magnetite + 15 gold in ~15 actions. Old veins near base/Nether are mined out (no pyrite left near "nether vein safe").
- s6ep18: chem bath: 100 mB Hg per crushed gold; 28 crushed -> 20 silver dust + 28 purified gold. Raw pyrite smelts 1:1 to iron ingot.
- s6ep18: Large Steel Boiler = 1800 mB/t steam (tooltip). Electricity Gen MV quest: Advanced (MV) steam turbine 256 mB/t.

- s6ep19 !!! CAULDRON WASHING WORKS: hold crushed ore / impure dust, use_block on WATER CAULDRON 946 63 535 (face SOUTH from teleport visited 944 65 537) -> whole stack converted in 1 click (crushed -> purified ore; impure dust -> clean dust). Replaces ore washer + centrifuge. Purified sphalerite -> macerate = pure dust + 14% Ga.
- s6ep19: Crushed ore + hammer by hand (craft impure_X_dust, times N) = impure dust (2 hammer dur each).
- s6ep19: Water electrolysis in LV electrolyzer works (no circuit): ~3000 O2 per 1500 t run (+H2). Water poured with buckets into tank 0.
- s6ep19: LP steam furnace = 400 t (20 s) per item: SLOWER than vanilla furnace (10 s) but no fuel.
- s6ep19: BENDER placed at 923 69 523 (on top of assembler) powered by new tin cable 923 69 522 (placed on top face of cable 923 68 522 standing at 923.9 69 523.6; wire-cutter opened its south face; bender placed sneak from 924.5 69 523.5). Open bender face UP. Assembler 923 68 523 (front east) re-placed = fluid voided; now 2000 glue.
- s6ep19: Wood plate ONLY via compressor (wood dust). Cu ingot -> 4 foil in bender circ 10; Cu plate -> 4 foil circ 1. Resin printed board = assembler 4 Cu foil + wood plate + 100 glue. Resistor = assembler carbon/coal/charcoal dust + 4 fine Cu wire + 100 glue -> 2 (annealed fine wire -> 4). Vacuum tube = assembler glass tube + steel bolt + 2 Cu wire circ 1 -> 2.
- s6ep19: HP steam macerator = LP macerator + 5 WI plates + steel plate + 2 tin alloy small pipes (2x speed).

- s6ep20: PISTON recipe accepts gtceu:WOOD_PLATE as a plank -> it ate my wood plate. Keep wood plates out of inventory when crafting pistons (or use Al ingot: 4 pistons).
- s6ep20: ULV output hatch = ULV input hatch + screwdriver (2x2), and back. ULV fluid hatch cap 8000 mB. EBF re-formed by itself after swapping casings for hatches.
- s6ep20: Filled GT fluid buckets (oxygen_bucket) DON'T STACK: drawing N buckets needs N free inventory slots; the overflow lands on the cursor and machine output tanks refuse it back.
- s6ep20: Cauldron-free Ga: 18 pure sphalerite -> centrifuge -> 2 Ga; 18 sphalerite dust -> electrolyzer -> 9 Zn + 9 S + 0 Ga (7.5%, unlucky).
- s6ep20: Episode = 300 actions again (~21 active min). Bucket pouring costs 3 actions per bucket.

- s6ep21 !!! SAND DOES NOT SMELT TO GLASS in this pack (no furnace/steam furnace recipe). Glass = glass dust + BLOCK casting mold in alloy smelter (16 EU/t -> LP steam alloy smelter OK) or forming press. Glass dust = 8 quartz sand dust + 1 flint dust (table) or 1 quartz sand + 1 tiny flint. Quartz sand = sand + mortar (hand) or macerator. Flint = gravel + mortar (hand); flint dust = flint + mortar, or centrifuge 16 basalt dust -> 8 flint dust. Steel mortar (31 dur) made 16 quartz sand then broke. Iron mortar = 2 iron + 5 STONE (smooth).
- s6ep21: EBF steel recipe = iron ingot + 200 mB O2, 500 t, 120 EU/t (WI ingot 300 t). With steam-starved turbines it sits at 1-2/500 ("waiting ... power") and burns everything: made only 2 steel in ~15 min. PAUSED it with soft mallet (status "suspended"). EBF controller view: mark "ebf ctrl view" (928 69 521, on T3), machine/mallet face north.
- s6ep21: LV TRANSFORMER = LV hull + 4 tin cable + Cu cable (table, no chips) -> 4A LV <-> 1A MV.
- s6ep21: Bucket stacks: GT screens show stale tank levels; after click_tank wait 1 s before putting the empty bucket back, else the click lands on the wrong item. Filled buckets from click with a stack on cursor go into free inventory slots.
- s6ep21: HP liquid boiler fuel tank = screen tank 2 (0 water, 1 steam).

- s6ep22 !!! DIED at nether lava3: walk_to 109.5 7.5 from the mark -> fell/lava flowed onto me. Nether lava3 pool is now dangerous (flowing lava around the mark). Don't move off the mark there; only scoop sources within reach, or bring cobble & find another pool.

- s6ep23 !!! COAL = best fuel: GT coal vein (stone layer) mined 160 raw coal in ~4 actions; raw coal smelts to 2 coal (vanilla furnace, coal itself as fuel). Coke oven: 1 coal -> 1 coke + 500 mB creosote (900 t); raw coal is NOT accepted. Solid boiler takes a whole stack (1 click = hours).
- s6ep23: LP steam furnace rejects quick_move (shift-click) -> pick up stack and click slot 0.
- s6ep23: Hand fine wire (foil + wire cutter) costs ~4 wire-cutter durability each: iron cutter (69 dur left) broke after 18. Small dust: 1 dust -> 4 small (table). Diode (assembler 30 EU/t, 400 t, no circuit): 4 fine Cu wire + small GaAs + 144 mB glass. Molten glass: extractor 1 glass -> 144 mB (fast).
- s6ep23: Breaking a machine with the WRENCH while standing next to it auto-picks it up (pickup may walk you away). use_block while holding the WRENCH does a wrench action instead of opening -> hold a harmless item.
- s6ep23: Bender screen: inputs are slots 37+38 (36 rejects), circuit 40. Bender 1 silver/iron plate ~107 t.
- s6ep23: Machines keep stored EU when broken/re-placed -> a freshly placed machine running briefly does NOT prove its cable link works. Check again after ~1 min.
- s6ep23: Episode had ~300 actions, ~16 active min.

- s6ep24 !!! T1 FIX: cable 923 68 522 was simply MISSING. Removed bender+assembler, broke tin wire 923 69 522, stood in 923 68 523, placed Cu cable with use_block SNEAK on T1 south face (links T1). Wire cutter use_block face up + face south (south worked from 923 69 524, not from inside cell) opened its sides. Bender now at 923 69 522 (ON the cable, front south, open face south from 923 69 524) + assembler 923 68 523 (front south) -> both powered by T1 alone (T1 cable NOT linked east to 924 68 522/EBF). use_item with a tool = air-use ("pass"), can't hit face edges; use_block aims at face centre only.
- s6ep24: iron plate by hand = 2 iron + hammer (table). Furnace 922 68 522 (face west from mark b1west) had 31 iron.

- s6ep24 !!! CABLES BURN on over-AMPERAGE: tin/Cu single cable = 1A max. Cable 923 68 522 (T1 front) vanished twice because it linked T1 AND the main network (current from both). Use tin QUAD wire (4 single wire -> 2 double -> quad, 2x2 crafts; 4A) or keep networks separate. Check item_info for Max Amperage.
- s6ep24: a machine's FRONT does not accept energy: bender placed from the west looking east got front EAST (toward the cable) -> unpowered. Front = direction I LOOK when placing (not toward me). Stored EU in a freshly placed machine is left over from before, not proof of power.
- s6ep24: Breaking a machine with inventory FULL drops it on the ground (can fall into cable cells, unreachable). Keep 3+ free slots before breaking machines.
- s6ep24: Episode cap 300 actions reached at ~active min 585 (~23 min).

- s6ep25: Raw chalcopyrite smelts 1:1 to Cu ingot (furnace). RAW REDSTONE smelts 1 -> 5 redstone. Red alloy = Cu ingot + 4 redstone (LP steam alloy smelter OK). Vacuum tube best: assembler 18 mB molten red alloy + glass tube + steel bolt + 2 Cu wire -> 3 (40 t). Red alloy cable: assembler 144 mB liquid rubber + red alloy wire (hand = wire + rubber PLATE, plate costs 2 rubber ingots). Rubber: alloy smelter 3 raw rubber dust + 1 sulfur -> 1 ingot; LV CHEM REACTOR 9 raw + 1 S -> 1296 mB (3x better).
- s6ep25: Wrench right-click (sneak or not) on a machine face does NOT rotate its front. Placing a machine standing SOUTH looking down-north gave front north.
- s6ep25: Resistor assembler: carbon dust + 4 fine Cu wire + 100 glue -> 2 (annealed fine wire -> 4). Resin printed board: 4 Cu foil + wood plate + 100 glue. Phenolic board: wood dust + 50 glue circ 1. Glue: centrifuge sticky resin.
- s6ep25: QUARTZITE gem: nether quartz vein (netherrack quartzite ore smelts -> 4 gems). Needed for LV emitter.
- s6ep25: Episode = ~255 useful actions; check run_info at ~200.

- s6ep26: Circuit assembler recipes (viewer): basic x2 = resin board + 2 resistors + 2 red alloy WIRE + 2 vac tubes + 144 mB tin (16 EU/t); good = phenolic board + 2 basic + 2 diodes + 2 Cu wire + 144 tin. LV CA needs robot arm + emitter (QUARTZITE) + 2 conveyors + hull + 2 good.
- s6ep26: Vac tube red alloy recipe needs NO circuit and only 1 Cu wire (glass tube + steel bolt + Cu wire + 18 mB -> 3, 40 t). Steel bolt by hand: steel rod + saw -> 2; steel rod = ingot + file.
- s6ep26: Assembler fluid switch via break (pickaxe; it auto-picks up into inventory) + place_block sneak from visited 923 69 524 = front south, tank empty, power kept. Extractor same from t3top (front east ok).
- s6ep26: Red alloy wire by hand: bender red alloy ingot -> plate (80 t), plate + wire cutter (4 dur). Red alloy cable: assembler 144 mB rubber + wire (100 t).
- s6ep26: Old veins near base are MINED OUT: magnetite 920,296 (baritone mine wandered 35 blocks, cost 100 pick dur for 1 ore), Nether sulfur 200,8. Don't return; need new veins (ore_map empty).
- s6ep26: Episode had 300 actions; ~226 used by min 612 (15 active min). Parallel calls count.

- s6ep27: WIREMILL (LV, was in chest B) = cheap wire: Cu ingot circ 3 -> 8 fine wire (189 t), circ 1 -> 2 single wire; RA ingot circ 1 -> 2 RA wire. Saves wire-cutter durability. Placed 923 68 523 on quad wire south side.
- s6ep27: A machine showing 0 EU may just be on a STARVED network (T1 boilers had no fuel), not unlinked. Check a neighbouring machine's EU/progress (assembler progress going backwards = starved) BEFORE toggling cable sides with the wire cutter (each click toggles; I toggled 3x).
- s6ep27: GT machine broken with a PICKAXE drops as an item (may be hard to find); with the WRENCH it goes straight into inventory, and its contents return to inventory too.
- s6ep27: quests(quest=...) progress shows items I held before ("Raw Nether Quartz 1/1") = hint that a vein was nearby. Nether veins lie on the same 48-grid (8+48k): nether quartz/quartzite vein at 248,8 y~31-36.
- s6ep27: Assembler input slots in screen start at 37 (slot 36 refused an item). Assembler resistor recipe needs no circuit (set circuit 0 when switching from phenolic boards circ 1).
- s6ep27: Episode had ~300 actions; ~263 used by min 637 (~22 active min).

- s6ep28: Magnetic iron INGOT + file (2x2, file top-left, ingot BOTTOM-RIGHT diagonal; craft tool picks the iron-ingot recipe first) -> plain IRON ROD. Mag rod only from iron rod (+4 redstone table, or polarizer). LV motor = 2 tin cable + 4 Cu wire + 2 iron rod + 1 mag rod (3 iron each).
- s6ep28: LV piston = 3 steel plate + 2 tin cable + 2 steel rod + motor + small steel gear. Robot arm = 3 tin cable + 2 motor + 2 steel rod + piston + basic. Emitter = 2 tin cable + 4 brass rod + 2 basic + quartzite gem. CA = robot arm + 2 good + emitter + 2 conveyor + LV hull + 2 tin cable. Chem reactor rubber: 9 raw rubber + 1 S -> 1296 mB (9x better sulfur use than alloy smelter) -> build an LV CR once circuits are cheap.
- s6ep28: Wiremill Cu 33 ingots circ 1 -> 66 Cu wire in ~2 min (fast). Its single output slot blocks other outputs: empty it each visit.
- s6ep28: Furnace/steam-furnace screens: machine slots first (0 in,1 fuel/out,2 out), then player main (inv 9..35 = slot k-6 in furnace), hotbar last. Boiler screen: player main inv k = slot k-9, hotbar after.

- s6ep29: SULFUR without nether ore: macerate NETHERRACK (LP steam macerator 300 t each) -> centrifuge netherrack dust: 25% S (+7% redstone, coal). Mining netherrack with baritone costs ~1.3 pickaxe dur per block (iron pick 121->35 for 67) -> bring a spare pick.
- s6ep29: Rubber plate = 2 rubber ingots in alloy smelter + plate mold (bender can't) -> make cables via liquid rubber (extractor 144 mB/ingot, bucket at 1000).
- s6ep29: Steam machine output slots block when an unrelated item sits there (steam furnace had coal in output -> chalcopyrite stalled). LP steam compressor/macerator accept `transfer in`.
- s6ep29: PBF steel = 1500 t (75 s) per ingot with coke; EBF steel at 120 EU/t is power-starved -> use PBF for bulk steel.
- s6ep29: Small steel gear by hand = 2 steel rods + steel plate + hammer + wire cutter.
