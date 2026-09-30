# PLAN — SESSION 5 (read `strategy` first; `lessons3` = latest mechanics; `log3` = latest history)
## STATUS (s5 ep4 end, active min ~81)
- EBF (927 68 523) Al recipe running: 624/884 at min 80.2, rate ~76 t/min (~12 min/ingot). 1 Al INGOT waiting in output bus 928 68 525 (view from 930 67 526: baritone goto 930 67 526). 2nd ingot due ~min 84.
- MATH: EBF needs 120 EU/t; progress +1 powered tick / -2 unpowered => net = 3f-2 with f = delivered/120. Now ~83 delivered (f .69). Every +1 EU/t matters: 87 -> ~4 min/ingot; 120 -> <1 min.
- ep4 ADDED spare HP SOLID boiler UNDER T1 at 923 67 521 (T1 had only 60/64 mB/t). Open from teleport visited 924 67 519, use_block face EAST. 5000 water + 3 charcoal at min 80.
- T3 928 68 521 is STARVED (313 mB steam; gets #5 + #6 = 60). T3 has no free face. Idea: turn T3 front SOUTH straight into cable 928 68 522 (saves 2 cable blocks of loss) and put a boiler at 929 68 521 (after removing cable 929 68 521/522). Needs relinking cable 928 68 522 to T3 (see lessons3 cable linking). ~20 actions, +~4 EU/t.
## Boiler levels at min ~78-80 (creosote ~75/min, water ~100/min liquid, ~160/min solid)
- #3 927 68 521 ~5000 water / ~2000 creo; #4 926 67 521 ~4300/~1300; #5 928 67 521 ~4000/~2100; #6 928 68 520 ~6300/~2300; solid 926 68 520 ~4800 + charcoal; solid(new) 923 67 521 5000 + 3 charcoal; B1/B2 16000 (pump) / 3500 creo.
- => next ep (~min 82+): #4 creosote runs out ~min 95, others ~min 105; solid boilers need charcoal every ~8 min per piece (put 3-4 each).
- Coke oven 938 67 524 has NO LOGS (11k creosote left). Refill logs from chest C 923 68 525 (birch logs). Hold 74 charcoal, 13 empty buckets.
- Chest 924 68 524 (open face up from teleport visited 924 69 523): 18 STICKY RESIN, 64 raw rubber dust (+55), tin wire 18, LP alloy smelter, torches...
## NEXT
1. Check EBF + all boilers (water AND creosote/charcoal). Collect Al ingots from bus.
2. Optional speedup (T3 reorientation, above) or T4 (strategy BOM).
3. Need 9 Al ingots: bender -> 9 plates -> MV casing (8 plates + wrench, table) -> MV hull (casing + 1 Al plate + 2 WI plates + 2 Cu cables) -> MV polarizer (parts chest C 923 68 525) -> run iron rod => M3. Pause EBF with soft mallet to power the bender.

## ep4 final additions (min ~81)
- Coke oven now has 9 birch logs (chest C had only 9; C also has 19 RUBBER logs, 12 WOOD SMALL FLUID PIPES, 26 tin ingots, 12 tin alloy, 43 iron plates, 37 raw redstone, 6 silicon, 8 Cu cables, 4 Cu double wire, 2 steel rods). Coke oven creosote ~6k left -> need more logs soon (birch forest mark / rubber farm 922-928,538-548).
- HOLD 5 CREOSOTE buckets + 8 empty, 74 charcoal.
- IDEA (saves ~100 actions/episode): pipe pump water (pipe network at y69: 924 69 521, 925 69 521 above B2) to the other boilers with the 12 wood small fluid pipes from chest C. Boilers accept water from pipes on any side.
- Waited out the end of ep4 letting EBF run (boilers fine until ~min 95).

## ep4 END (active min ~92): EBF made ingots #2 and #3 (3 Al ingots in bus 928 68 525 now; #4 at 166/884 at min ~91). Rate now ~110-130 t/min (~7-8 min/ingot) thanks to the solid boiler under T1.
- #4 got +2 creosote at min ~91 (2000 creo, water 2238 -> needs WATER first next ep). Holding 3 creosote buckets + 10 empty. Next ep FIRST: water run (#4, #3, #5, solid boilers), charcoal in both solid boilers (926 68 520, 923 67 521).

## s5 ep5 (very short, ended after ~15 actions at min ~93)
- EBF 239/884 ("waiting" flicker). T2 full steam (15.5k), T3 STARVED (233 mB). Water: #4 2175, #3 3246, #5 2205 (creo 2000/750/1000) at min ~92 -> WATER RUN URGENT next ep (these last ~20 min). Solids/#6 not checked.
- Took 12 WOOD SMALL FLUID PIPES from chest C (now in hotbar 2). Buckets merged into ONE stack of 10 (trick: transfer in bucket w/ include_hotbar to a chest, then transfer out). Hold 3 creosote.
- PIPE PLAN (gt6-style pipes, like cables): existing pump pipes 922 69 520, 924 69 521 (above B2), 925 69 521 (end). New pipe placed by clicking an existing pipe's face links to it; to link to a boiler: first WRENCH the previous pipe's face toward the empty cell (pre-open), then place the new pipe by clicking the BOILER face -> links both. Candidate route: 925 68 521 / 925 67 521 (feeds #4) / 924 67 521 (solid under T1); 927 68 520 (solid 926 W, #6 E, #3 S); 927 67 521 (#4, #5). Need to look at which cells are air first. Pump ~250 mB/s in plains (unverified) = plenty.
