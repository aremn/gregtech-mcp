# LESSONS 3 (s4 ep22+; lessons + lessons2 are full)
- EBF did not form after the last part was placed; BREAK + RE-PLACE the CONTROLLER forced the structure check -> formed.
- CABLE LINKING THAT WORKS: place the new cable with use_block ON AN EXISTING CABLE'S FACE (cable in hand; the face must be visible, a double cable's face is easier to hit) -> it links to that cable AND to neighbours whose sides are still open (open sides persist after the old cable is broken). Placing a cable by clicking a machine face links it to that machine. Wrench on thin cable faces = "pass"/far side, useless.
- T1 network now linked to EBF hatch 926 68 523 via double cables 925 68 522 + X1 926 68 522 (hatch showed 1008/1024 EU). Hatch 926 west face visible from 925.4 67 523.5 (ground; walk_to from centrifuge top 924.5 69 523.5).
- Liquid boilers burn creosote even when idle (steam full): B2 2750 at min 500.
- Cannot draw water out of a boiler's water tank with a bucket.
- Chest A "bricks" are brick BLOCKS (minecraft:bricks).
- Bender output slot holding a WI plate blocks the next item: empty slot 39 before loading steel.

- ep23: MULTIBLOCKS NEED INITIAL MAINTENANCE (quest "Maintenance Hatches"): wrench+screwdriver+soft mallet+hammer+wire cutter+CROWBAR in inventory, open hatch, click centre. Without it EBF stays "idle". Crowbar needs 4 dye of one colour.
- No flowers generate in this world (checked 5 places). Bone meal: composter (7 slabs; slabs = planks + saw -> 2) fed wheat (village hay -> 9 wheat). ~14 wheat/bone meal. Mortar + bone -> 4 bone meal (no bones: can't attack mobs with tools).
- Composter boxed in by blocks: use_block "up" face reports "far side" -> use a SIDE face (west) instead.
- HP liquid boiler screen: tank 0 = WATER, tank 1 = ?, tank 2 = creosote/fuel. Pump hatch 921 68 519 is not reachable (pipe on top) -> water by bucket from old base (use_item 946.5 62.9 536.5 from teleport visited 944 65 537).
- Stack single empty buckets (pickup + click another) before click_tank on coke oven -> fills one per click.

- ep24: WHITE DYE = LV EXTRACTOR 1 bone meal -> 1 white dye (20 s; no hand recipe). CROWBAR crafted (held, hotbar 0).
- ep24 !!! BLOCKER / TOOL GAP: maintenance hatch screen shows only ONE slot (36, SimpleContainer = TAPE slot). The "fix with tools" control is a separate BUTTON widget (not a slot) -> click_slot cannot press it. Tried: empty-cursor click (button 0/1, quick_move), tool on cursor (refused), use_block/sneak on hatch holding crowbar. No tool lost durability => not fixed; EBF stays "idle" (formed, Al dust + circ 1 in bus, 1008 EU). Also re-inserting Al dust did not wake it. basic_tape ("not strong enough for mechanical issues") does NOT work; duct_tape needs polyethylene/MV. Al ingot has NO other route (only EBF). => M3 blocked until a way to press the button exists (like set_circuit was added for ghost circuits). Don't spend more actions retrying the same clicks; each new episode: check the tool list for a new widget/maintenance tool, then retry.
- ep24: GT steel FLUID CELLS do nothing with click_tank (neither stack nor single, in/out tanks). Use BUCKETS (need >=1000 mB in the tank). To move <1000 mB: make more fluid first.
- Flushing a machine's fluid: break + re-place it (fluids lost, stored EU kept, cable link kept if placed in the same cell). place_block <cell> sneak=true works where use_block says "far side". Pickup after breaking can walk you INTO the emptied cell -> teleport out before re-placing.
- LV machine screens: player slots 0-35 = invSlot; bender/extractor inputs start at 37 (36 is not an input).
- Hand Cu wire: copper plate + wire cutter (2x2) -> 1 wire. Double wire = 2 single (2x2). Steel rod: steel ingot + file (table).

- ep25: BASIC TAPE (assembler 2 paper + 1 resin -> 2; hand 4 paper + resin) is REJECTED by the maintenance hatch tape slot (click with it on cursor: stays carried). Right-click hatch holding tape just opens the GUI. 2 basic tapes held (useless for maintenance; can pick up crates).
- ep25: DUCT TAPE is MV-gated: polyethylene needs ethylene (MV CR: ethanol + sulfuric acid) and ethanol needs an MV DISTILLERY (quest text). Configurable/auto maintenance hatch = HV parts. Arc furnace recycling to Al needs Al items. => No LV route to fix maintenance except the GUI button.
- Paper by hand: 3 sugar cane + mortar -> 2 paper dust (table); 3 paper dust + water bucket + WOOD mallet -> 2 paper (table). Base cane at 935-937 64-66 534 (+ water source 936 63 534; stand 935 64 534, use_item 936.9 63.85 534.1).
- Harness targeting: break_block/use_block refuse THIN cables when the aimed face touches another block (even adjacent ones). Workaround: pre-open a side with the WIRE CUTTER while the neighbour cell is still AIR, then place the next cable by clicking another cable/machine face -> it links to both. Machine front: sneak + wrench on the wanted face.
- Episode ~300 actions: this one had 159 left at min 572 after ~140 calls.

- ep26: click_tank result lags: after pouring, ALWAYS put the cursor item back and check slotNow is an empty bucket before the next pour. Clicking the tank with an EMPTY bucket on the cursor DRAINS 1000 mB out (happened once; poured back).
- ep26: furnace output slot holding a different item (iron ingots) silently blocks smelting (27 iron nuggets sat idle). Empty slot 2 before loading.
- ep26: vanilla furnace smelts iron_nugget -> WI nugget (200 t). 27 iron nuggets = 3 iron ingots crafted at the table (no saw needed).
- ep26: HP liquid boiler water drops only while steam isn't full (~70-130 mB/min); creosote ~75 mB/min always. Keep water > creosote.
- ep26: episode action budget ~300 includes every parallel call; ~20 active minutes used for ~250 actions.

- s5ep1: MAINTENANCE FIX = open hatch (teleport visited 926 72 523, use_block 926 71 525 face up), click_button 0 (all 6 tools in inventory, empty cursor) -> tools lose 2 dur = fixed. EBF then shows "working".
- s5ep1: EBF under-powered: progress oscillates 1-2 ("waiting"). Diagnose: `machine` turbines: stored 2048/2048 + full steam = NOT CONNECTED (T2 was); steam ~0 = steam-starved (T3). Hatch 926 west face visible from 924.9 69 523.5 (teleport visited 924 69 523, walk_to 925.4 523.5).
- Re-link a cable: break it with wire cutter, re-place it with use_block on the neighbour cable's face (X1 top face) -> links (T2 started outputting at once).
- Item tooltips: HP liquid boiler 30 mB/t, HP solid 15 mB/t, LV steam turbine 32 EU/t out (2048 buffer).
- HP solid boiler screen: tank 0 = WATER (tank 1 rejects), fuel slot 36. Opened via use_block face north from teleport visited 927 66 519 (both 926 & 928 68 520).
- Boiler #4 re-placed via use_block sneak on 926 66 521 face UP from 927.0 67 522.6 -> front EAST (fine).
- Coke oven screen: slot 0 logs, 1 charcoal, tank 0 creosote. Single empty bucket on cursor + click_tank 0 = 1 creosote bucket.
- Episode action budget was only ~250 this time; at min 13.5 had 61 left.

- s5ep2: A boiler between two turbines sends ALL its steam to one side (#3 -> T2 only). Check each turbine's steam tank to see who is starved.
- s5ep2: Turbine "stored 1984/2048 + steam full" = it produces at max; that alone doesn't mean it's disconnected. When the EBF fails, check EVERY boiler for fuel (B1 had 0 creosote -> T1 dead).
- s5ep2: Coke oven: a STACK of empty buckets on the cursor + click_tank 0 fills one per click (filled buckets go to the inventory). Much cheaper than single buckets.
- s5ep2: Soft mallet (wood_mallet) right-click = pause/resume a GT machine (EBF "suspended"). While the EBF runs, the other LV machines on the network get NO power -> pause the EBF to use the bender.
- s5ep2: Water: stack empty buckets in one hotbar slot, use_item x N at 946.5 62.9 536.5 (from teleport visited 944 65 537). When pouring, put each empty back on one empty-bucket stack.
- s5ep2: Episode limit was 300 actions (incl. parallel calls); reached at active min ~35.

- s5ep3: !!! BOILERS PUSH STEAM ONLY HORIZONTALLY + UP (never down). A boiler ON TOP of a turbine feeds nothing (#6 had full steam, T3 starved at 90 mB). Put boilers BELOW or BESIDE turbines.
- s5ep3: LV steam turbine eats ~64 mB/t steam at full 32 EU/t (progress x/10 ticks). HP liquid boiler gives 30 mB/t -> need 2+ per turbine.
- s5ep3: HP solid boilers drink water fast (~160 mB/min) -> removed both (in inventory) to avoid dry explosions.
- s5ep3: Stack empty buckets: in the INVENTORY screen, quick_move single buckets from main inv -> they merge into one hotbar stack (hotbar needs a free slot). Then use_item N times at water.
- s5ep3: open #4 926 67 521 / #5 928 67 521 / #3 927 68 521 all from teleport visited 927 67 522: use_block face south.

- s5ep4: Episode budget 300 actions; a full refill round (13 water + 8 creosote + stacking) costs ~120 actions. Use parallel calls; put the empty bucket back into the SAME slot the full one came from (avoids lag swaps).
- s5ep4: click_slot result right after click_tank can show a stale item; if a pour "didn't happen", check `screen` before retrying (it usually did).
- s5ep4: HP solid boiler: 1 charcoal burns ~9600 ticks?? (progress x/9600) — still add 3-4 at a time and check.
- s5ep4: Cells under T1 (923 67 521) were air: boilers can go BELOW turbines (push up). 924 67 521 (under B2) is air/grass too.

- s6ep1 !!! WATER PIPES WORK (wood small pipe 10 mB/t, 340 K limit -> must never get steam). Pump water reached #4 via chain 925 69 521 -> 925 69 520 -> 925 68 520 -> 925 67 520 -> A 926 67 520 -> #4 north face (#4 water 3626 -> 4362 in ~1 min).
  * Place pipe by use_block ON a pipe face -> links to it; by clicking a BOILER face (sneak) -> links to that boiler + to neighbour pipes whose side toward it is open.
  * WRENCH use_block on a pipe face = toggles that side's connection (both pipes; 1 dur). Works only if the face is "visible": harness treats pipes as FULL blocks for sight, and "far side" = eye on the wrong side of the face plane (eye y = feet+1.62). So pre-open a side BEFORE the neighbour cell is filled.
  * Steam safety: boilers push steam horizontally+up but NOT from their FRONT and never down. Pipes only expose their CONNECTED sides (GTCEu gating) -> connect pipes to boilers only on their bottom or FRONT face. Rotated #4 and #5 fronts to NORTH (sneak+wrench on face) for this.

- s6ep2: EBF under-power = GT progress REGRESSES on missing-energy ticks -> net speed ~12-25% at ~90/120 EU/t. Any extra power helps a lot.
- s6ep2: Coke oven input slot holds ONE log type: remove rubber logs before adding birch. Birch forest (mark) gets baritone stuck on tall trees; ~17-27 logs per trip.
- s6ep2: MV polarizer placed (sneak place_block) in the broken bender's cell kept the cable link -> powered at once (LV power OK for MV machine). Machine screen input slot = 37.
- s6ep2: Liquid boilers ~80-125 mB creosote/min each. #6 928 68 520 opens with use_block face DOWN from teleport visited 927 66 519 (pipe blocks north face).

- s6ep3 !!! REFEREE SAMPLES machine activity: 2 short polarizer runs (1.4 s each) did NOT give M3; a batch of 30 iron ingots (~40 s continuous) gave M3 within 15 s. => For machine milestones, load a BIG BATCH so the machine works for a minute+. Also: output slot holding a different item blocks the next recipe (take outputs out first).
- s6ep3: Nether portal mark lands IN the portal -> it sends you back to the overworld after a few s; walk_to 2 blocks south immediately after teleporting. Cross-dimension "visited" teleports are refused; use a MARK (e.g. t3top) to return.
- s6ep3: Liquid boiler fuel tank rejects lava while it holds creosote; pour lava (1 bucket = 1000 mB, click_tank 2, put the empty back each time) once creosote hits 0.
- s6ep3: Baritone shaft probe: `goto x -50 z` from surface digs straight down (~95 blocks in ~100 s, ~130 pick dur). Going UP works too (pillars with cobble) but sometimes stops at aquifer water -> goto an intermediate y first. Inventory fills with stone: trash between legs.
- s6ep3: LV prospector needs an LV battery (battery alloy = lead + antimony) -> not available before galena.

- s6ep4: Shaft probe costs ~70-100 steel-pick dur (surface->-32) and ~8 actions. Keep inventory slots free BEFORE digging (lost drops when full). Surface indicator rocks do NOT generate in this world (checked at 2 veins).
- s6ep4: goto X Z (xz goal) from underground makes baritone tunnel at depth (hit lava once, got set on fire) -> always teleport to surface first. Water/lake cells: baritone sinks trying to dig -> skip or offset onto dry land.
- s6ep4: craft 'gtceu:steel_pickaxe' with times=N works in one call (needs N plates, 2N ingots, 2N sticks, file+hammer).

- s6ep5: Baritone only switches to pickaxes in the HOTBAR: when the hotbar pick broke it stood still ("stuck"). Keep 2 picks in hotbar. Each trash_item = 1 action (probing ep spent ~60 of 300 on trashing) -> stash non-probe items in a chest first.
- s6ep5: goto X Z at a lake/pond ends at y61-62 in water; the next goto down makes baritone sink/drown. Fix: move jump, scan filter grass_block r8-10, goto that dry block (x y z), then dig down there. No grass in r10 = lake -> skip cell.
- s6ep5: CR route for phenolic printed circuit board: 4 silver foil + 100 mB iron(III) chloride (or 200 sodium persulfate), 30 EU/t (LV CR ok). Table route needs 8 silver wire.

- s6ep6: Shaft probe to y-12 costs ~80 pick dur, ~6 actions (teleport, goto XZ, wait, goto X+1 -12 Z, wait, state) + ~8 trash actions per 2 probes. ~20 probes per 300-action episode. `transfer in` with no item moves ALL main-inventory stacks into a chest (fast stash).
- s6ep6: If teleport fails ("no floor"/"filled"), baritone goto X Z from underground tunnels at the current depth -> then dig UP (goto X+1 55 Z) = still a valid probe.
- s6ep6: Quest "Ore Generation" text says veins at chunks 1+3k (block 24+48k) but that's outdated; real veins found at 8+48k (GTCEu Modern chunk%3==0 + random offset).
- s6ep6: Lead sources = galena/lead ore or pitchblende (uranium) only. Silver = galena, gold+mercury chem bath (70%), chalcocite 14%, electrum centrifuge.

- s6ep7: NETHER LAVA mark 111 61 12: reachable sources used up (got 9, then only 2-3 far ones). walk_to 1 block north (111.5 11.3) = DIED in lava (floor at 111 60 11 is lava-edged). Never step off the mark there; find a new lava pool for future runs. Lava buckets pour fine: #4 got 3000, #5 5000 (ep7).
- s6ep7: recipe facts: large bronze boiler lava bucket = 250 t (viewer), HP boiler 240000 t; LBB 800 mB/t (quest: fuel hog). Chem bath crushed GOLD ore + 100 mB mercury -> 70% silver dust (30 EU/t). Centrifuge 2 cinnabar dust -> 1000 mB mercury. PBF WROUGHT iron + 2 coal = steel in 800 t (vs iron 1800 t).

- s6ep9: Episode action cap 300 hit at ~min 295 (~27 active min). Parallel calls count. Inventory juggling + trace-the-cable diagnosis ate ~80 actions.
- s6ep9: Steam machine output slot holding a different item (glass tube) blocks the next recipe (rubber plate). Empty outputs before loading.
- s6ep9: Coke oven click_tank with a bucket stack while inventory FULL drops filled buckets on the ground (pick up fast; despawn 5 min). Keep >= N free slots before drawing N buckets.
- s6ep9: Machine GUI slot order varies: LV machines = player 0-35 then machine 36+; steam machines/PBF/coke oven = machine slots FIRST then player. Always `screen` once before quick_move by index.
- s6ep9: A soft mallet in hand turns every use_block on a GT machine into pause/resume. Switch hotbar before opening machines.
- s6ep9: Rubber: LV extractor on tin single cable -> 1 rubber ingot + 72 mB tin; alloy smelter 2 rubber ingots + plate mold -> 1 rubber plate. Raw rubber dust is NOT extractable (needs sulfur in alloy smelter).

- s6ep10 !!! GT MACHINE PLACEMENT FACING: front = the direction I LOOK when placing (looking north -> front north). If I stand < 2 blocks (horizontal x AND z) from the target cell, a vertical rule can make it face DOWN/UP instead. => stand >= 2 blocks away horizontally, look toward where the front must point. (Boiler front down is fine: boilers never push down anyway.)
- s6ep10: Harness sight treats pipes/cables as FULL blocks: any machine face touching a cable cannot be clicked (wrench) and a cable face touching a machine cannot be clicked (wire cutter). Order: place the cable, open its sides with WIRE CUTTER while the neighbour cells are AIR, then place the machines with the right facing (look direction). Wire cutter click on a cable face TOGGLES that side.
- s6ep10: Tin cable: 1A, loss 1V/block (double cable 2A loss 1; bare double wire loss 2). Energy at hatch = 32V - path length. 4 turbines x (32 - loss) must reach 120 for Al.
- s6ep10: LV extractor on tin single cable -> 1 rubber ingot + 144 mB tin (3 s). 2 rubber ingots + plate mold in LP alloy smelter -> rubber plate. Tin double cable = tin double wire + rubber plate (2x2). Tin single wire = tin plate + wire cutter.
- s6ep10: breaking a machine while standing next to it often auto-picks it up; `pickup` walks INTO cells (can end under cables).

- s6ep10: GT steam boilers do NOT burn logs (no steam_boiler recipe for logs). Use charcoal/coal (coke oven output slot 1).
- s6ep10: this episode had only ~300 actions; the rewiring puzzle (facing + hidden faces) cost ~60. Plan placements before acting.

- s6ep11 !!! GLASS: vanilla furnace does NOT smelt sand->glass in this pack. Route: gravel+mortar -> flint; flint+mortar -> flint dust; sand+mortar -> quartz sand; 1 flint dust + 8 quartz sand -> 8 glass dust (table); LP steam alloy smelter + block casting mold -> 1 glass per 12 s. Underwater gravel break drops flint directly sometimes.
- s6ep11: BRICKS: clay block (pond 940-942 58-59 550-551, underwater; break_block from 942.9 59.6 549.6, then move jump + pickup) -> 4 clay balls -> furnace -> brick; 4 brick -> bricks block.
- s6ep11: GT boiler placed with sneak place_block while standing EAST of it (looking west) got FRONT EAST (toward me) both times.
- s6ep11: When the EBF underperforms, `machine` every TURBINE: "stored 2048/2048 + steam full + waiting" = not outputting -> check the cell in front of it (T1's cable had vanished).
- s6ep11: Episode cap 300 actions reached at active min ~318 (~18 min). Parallel calls each count.

- s6ep12: Raw sapphire: furnace -> 1 gem; LP steam macerator -> 2 crushed + 14% Al (800 t each in LP steam). Crushed + hammer (table/2x2, 2 hammer dur) -> impure dust; LV centrifuge impure -> dust (80 t). LV electrolyzer 5 sapphire dust -> 2 Al dust + O2. Iron hammer = 6 iron + stick.
- s6ep12: Steam machine placed beside a boiler (not its front) gets steam at once (macerator south of #8).
- s6ep12: Steel plate by hand costs 2 steel ingots (table). Vanilla iron pickaxe craftable (3 iron + 2 sticks) as backup.
- s6ep12: Probe shafts ~75 pick dur each; `goto X Y Z` from underground to the next cell digs a diagonal tunnel = also a probe. Inventory fills in 2 probes -> trash stone first.
- s6ep12: Episode budget 300 actions ~ 36 active min this time (long baritone waits are cheap in actions).

- s6ep13: HP SOLID boiler burns 1 charcoal per ~9600 t (8 min) -> far cheaper fuel than creosote (liquid boilers eat ~100 mB/min). Coke oven 1 log = 1 charcoal + creosote. Solid boilers need piped water (they drink fast).
- s6ep13: use_item bucket reach ~4.5 from EYE (y+1.62); farther sources say "nothing within reach". Baritone `goto` near lava bridged with cobble safely.
- s6ep13: EBF "working" but stuck at 1-6/884 = boilers out of FUEL (check all: B1/B2/#6 were empty). Check fuel of EVERY boiler each episode start.
- s6ep13: stacking buckets costs ~2 actions per bucket; keep empty buckets stacked in ONE hotbar slot and return empties to it.
