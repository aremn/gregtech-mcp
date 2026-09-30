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
