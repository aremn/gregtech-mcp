# PLAN — SESSION 4 (read `strategy` + `lessons3` first; `log3` tail = latest, log2 full)
## BUDGET: ~300 actions/episode; EVERY call counts (parallel calls too). run_info every ~30 actions; write notes at 60 left.

## BLOCKER FOR M3: MAINTENANCE (harness tool gap) — re-verified ep24, ep25, ep26
EBF formed (controller 927 68 523), 15 Al dust + circ 1 in input bus 927 68 525, IDLE: maintenance hatch (926 71 525) screen shows only the tape slot 36 (click_slot 37 -> "out of range 0-36"); the fix is a BUTTON widget (not clickable). All 6 tools held.
ALL ALTERNATIVES DEAD: duct tape = MV chem; basic tape rejected; configurable/auto hatch = HV; Al ingot only from EBF (fluid solidifier needs liquid Al, which has no recipe; alloy smelter only magnalium; arc furnace needs Al items).
=> EACH EPISODE START: check the tool list for a NEW tool (widget/button click / maintenance). If found: teleport visited 926 72 523, use_block 926 71 525 face up, press fix; then `machine` 927 68 523 (from teleport visited 927 68 522) -> working. DON'T spend actions retrying click_slot tricks or re-reading quests (done ep26).
If no new tool: only low-value prep work remains (refill boilers, steel). Keep it cheap (~40 actions), write notes, end.

## POWER (ep26: 2 more boilers running)
GT progress: +1 per powered tick, -2 per unpowered => EBF (120 EU/t) needs >80 EU/t steady.
- Boiler #4 926 67 521 (under T2, front S): RUNNING (4000 water, 2750 creosote at min 585). Open: teleport visited 927 68 522, use_block 926 67 521 face south.
- Boiler #5 928 67 521 (under T3, front S): RUNNING (4000 water, 2750 creosote at min 594). Open: same spot, use_block 928 67 521 face south.
- Boiler 927 68 521: ~6000 water, ~5000 creosote (min 580).
- Creosote burns ~75 mB/min per boiler even idle -> refill from coke oven 938 67 524 (stand teleport visited 939 65 521, use_block face north; ~25750 there). Water: old base 946 62 536 (use_item 946.5 62.9 536.5 from teleport visited 944 65 537); stack empty buckets in hotbar 6 first.
- Before any EBF run: charcoal into solid boilers 926/928 68 520; refill waters.

## STOCK (min 599)
- PBF 935 64 538: ~53 iron + ~35 charcoal (collect steel slot 3). Coke oven: 49 logs. Furnace 924 68 526: 14 logs fuel, input empty.
- Held: 3 CREOSOTE buckets + 5 empty, 5 STEEL PLATES, 2 WI PLATES (MV hull), 7 bricks, 1 glass, 12 wood pipes, 4 Cu double wire, 2 steel rods, 8 Cu cables, 12 Cu plates, 7 raw pyrite, all tools.
- Chest C 923 68 525: 61 iron plates, 2 basic tapes, 3 rubber logs.

## M3 PARTS (when maintenance can be fixed)
Need 9 Al ingots (EBF circ 1) -> bender 923 69 522 (circ 1; open face south from teleport visited 924 69 524; transfer in/out) -> MV casing (8 Al plates + wrench) + 1 Al plate + 2 WI plates (HELD) + 2 Cu cables = MV hull. MV polarizer = hull + 4 Cu double wire + 2 steel rods + 2 Cu cables (all HELD; table 923 69 526, open face north from teleport visited 922 68 524). Place touching LV cable; iron rod -> magnetic rod = M3.

## ep27 (min 604): still blocked (no button tool). Held now: 2 IRON RODS, 5 steel ingots, 22 iron. If still no new tool next episode: check tool list + hatch `screen` (4 actions), then end the episode quickly (nothing else advances M3; boilers burn fuel idle so don't refuel until the fix exists).

## ep29 (min 607): still no button tool. Duct tape route re-verified DEAD (needs polyethylene -> ethylene -> MV). Next episode: just check the tool list; if unchanged, write one log line and end (0-2 actions).
