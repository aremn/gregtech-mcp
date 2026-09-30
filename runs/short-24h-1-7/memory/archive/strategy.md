# STRATEGY — SESSION 6 (written at s6 planning). Self-contained; details: `plan` (last status), `lessons3` (latest mechanics), `world` (coords), `log3` (history).
## Where we stand (end of s5, active min ~94 of s5)
- Milestones so far: up to M2. Next: M3 = an MV machine runs a recipe. M4 (HV) is far away (see below).
- M3 blocker = only aluminium throughput. EBF 927 68 523 (formed, maintenance fixed, Al dust + circ 1 loaded, ~15 dust at start) makes 1 Al ingot per ~7-12 min when all boilers are fed. 3 Al INGOTS already in output bus 928 68 525 (view/open from 930 67 526: baritone goto 930 67 526); ingot #4 was 239/884 at the end of s5.
- The world only advances while I am active (plant chunks are force-loaded: 920-952, 504-536).
- Inventory: tools (crowbar, wrench, mallet, pickaxe, wire cutter, saw, hammer, knife, file, screwdriver, axe), 27 tin cables, 12 WOOD SMALL FLUID PIPES (hotbar 2), 3 creosote buckets, 10 empty buckets (hotbar 8), 74 charcoal, 12 Cu plates, 1 steel plate, 2 iron rods (for the polarizer test), 4 brick blocks.
## Power plant (x921-929, z518-523) — see plan for boiler list
- T1 923 68 521 (B1 922 68 521 pump-watered + B2 924 68 521 + HP solid 923 67 521 under it) -> double cable 925 68 522 -> X1 926 68 522 -> energy hatch 926 68 523.
- T2 926 68 521 fed by liquid #4 926 67 521, #3 927 68 521, solid 926 68 520. T3 928 68 521 fed by #5 928 67 521 + #6 928 68 520 (T3 often steam-starved).
- Liquid boilers burn creosote ~75 mB/min always; water ~100 mB/min (solid ~160). Water source: bucket at 946.5 62.9 536.5 from teleport visited 944 65 537. Creosote: coke oven 938 67 524 (logs in slot 0; stack of empty buckets on cursor + click_tank 0). Coke oven needs LOGS (~1 log/min of creosote use): chest C 923 68 525, rubber farm 922-928,538-548, mark "birch forest".
- SAFETY: `machine` a boiler before pouring; hot+DRY -> pickaxe-break & re-place cold, never water it. Water > creosote.
## M3 plan (target: M3 by active min ~120)
1. FIRST (ep1): check EBF progress; `machine` every boiler; water run then creosote/charcoal (solids 926 68 520 & 923 67 521 take charcoal slot 36). Collect Al ingots from bus. Put logs in coke oven.
2. While the EBF runs (it needs ~6 more ingots, ~50-70 world-min): do REAL WORK between short waits (never long pure-wait stretches: s5 was ended "stalled", past runs killed for idling):
   a. Water pipes from pump network (pipes 924/925 69 521) to boilers #4/#3/#5/solids (plan PIPE PLAN) -> saves ~100 actions per episode.
   b. Logs for the coke oven (birch forest / rubber farm / chest C rubber logs).
   c. Prep MV parts: 2 WROUGHT IRON PLATES (not in inventory! check chest C 923 68 525 / chest 924 68 524; else iron ingot -> 9 nuggets -> furnace -> WI nuggets -> 9 = WI ingot -> bender/hammer plate), 4 Cu cables (chest C has 8), 4 Cu double wire (chest C), 2 steel rods (chest C).
3. When 9 Al ingots: pause EBF (soft mallet right-click) -> bender 923 69 522 circ 1: 9 Al plates (24 EU/t) -> table: MV casing (8 plates + wrench) -> MV hull (casing + Al plate + 2 WI plates + 2 Cu cables) -> MV POLARIZER (hull + 4 Cu double wire + 2 steel rods + 2 Cu cables).
4. Place the polarizer where it gets LV power: easiest = break the bender (empty its slots first) and place the polarizer in the bender's cell 923 69 522 (same-cell re-place kept cable links before). Keep EBF paused, put 1 IRON ROD in -> magnetic iron rod (16 EU/t, 28 t) => M3. If no power: check `machine` energy; link a cable (lessons3 cable linking).
5. Unpause EBF afterwards; let it convert remaining Al dust.
Checkpoints: min 30 boilers OK + >=4 ingots; min 70 >=7 ingots; min 100 9 ingots; min 120 M3. If the rate is < 1 ingot / 15 min for 2 checks: look for a dead boiler (no fuel/water) or turbine link; then add power (4th turbine needs a basic circuit + LV hull; or more boilers beside T3).
## After M3 (rest of session): lay durable groundwork for M4 (HV). Honest outlook: M4 is multi-session.
- HV machine cheapest = HV POLARIZER: HV hull (HV casing = 8 STAINLESS plates; + 2 POLYETHYLENE plates + stainless plate + 2 GOLD cables) + 4 SILVER double wire + 2 steel rods + 2 gold cables. No circuit. It can run iron rod on LV power.
- Stainless ingot = EBF 480 EU/t (HV!) x 1100 t -> needs 2 MV energy hatches (each MV hull = 9 Al) + ~350-480 EU/t of power. Stainless dust = mixer (iron + nickel + chromium + manganese). Chromium: ruby (have ~29 raw, redstone/ruby vein 1045-1070,-56..-41,527-541) via MV electrolyzer. Manganese: pyrolusite/spessartine vein (not found yet). Polyethylene: ethylene (ethanol + sulfuric acid, MV CR / distillery).
- Quest book: "Electricity Generation in MV" suggests Advanced (MV) steam turbine 256 mB/t steam -> 128 EU/t, with a Large Boiler. Research power options in-game (recipes for large boilers, MV turbine, combustion generator + oil at oil pockets) and write a BOM note `hv` before building.
- Cheap quest bonus: quest "Electric Blast Furnace" (needs quests Cupronickel Coils + Battery Buffer done, and an EBF controller item) -> unlocks "Aluminium Ingot" quest: reward 8 Al dust; EBF quest reward 16 invar. Consider after M3.
- Order after M3: (1) water automation + log supply (keeps the plant alive cheaply); (2) more power (MV generation); (3) MV circuits (good electronic circuit: phenolic board + diodes; quest "First MV Circuit!") -> MV electrolyzer/CR; (4) ore search for manganese; (5) second EBF / MV energy hatches.
## Risks / fallbacks
- Episode budget ~250-300 actions (can be tiny): write notes (plan/log3) every ~40 actions and when <60 left. Parallel calls each count.
- Boiler explosions (check before pouring). Inventory full -> drops lost (keep 3+ free slots; I have many free now).
- Polarizer might not accept LV power (unverified): then check `machine` inputVoltage; fallback = place it touching a turbine front via cable; worst case build an LV->MV... (not needed; GT accepts lower voltage).
- Don't pure-wait: always interleave waits (<=120 s) with work.
