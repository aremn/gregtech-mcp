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
