# STRATEGY (written in planning episode; read fully each episode)
Budget 300 min active. Best earlier run: M1 at 73 min, steel (M1.5) at 270 min. TARGET: M1.5 by ~150 min, then push LV (M2) with the rest.
Milestones: T0 4 logs, M0 stone pick, M0.5 bronze ingot, M1 steam machine runs a recipe, M1.5 ONE steel ingot, M2 LV machine runs a recipe.
Also read the knowledge base (knowledge_read steam-age, steel-pbf, mistakes, tools-arena, tools-baritone). It has verified slot maps and quirks.

## KEY INSIGHTS (verified in the recipe viewer / quest book during planning)
- M1.5 needs only ONE steel ingot: PBF recipe = 1 iron ingot + 2 coal (or 2 charcoal / coal dust) -> 1 steel, 90 s. Wrought iron ingot: 40 s.
- Charcoal can NOT be made in a furnace (only in a coke oven). Coal = gtceu:coal_ore -> raw coal -> smelt.
- QUEST REWARDS SAVE MINING (claim with quest_submit <id>; first tick "Welcome" 25289F9E8AE01C29):
  - Welcome (checkmark) -> "The Beginning of it All" 0EAF2C5B5EB755C5 (6 logs + crafting table)
  - "Charcoal?" 36DD94945D5B4A80: hold 48 logs -> 16 COAL (boiler fuel + steel!). Do this while chopping.
  - "Iron, Iron, Iron!" 1ECBA1CBFFB9F625: hold any raw iron ore -> 32 RAW MAGNETITE (= 32 iron).
  - "STOP! Hammer time!" 7DEB73FD649BDFB6: any hammer -> iron plate.
  - "Important Tools" 2001CB4968D3E0A2: wrench + file + saw (no reward, but it unlocks the next one).
  - "Onwards to the Age of Bronze!" 45969FFBF88F4FBB: hold 32 copper OR tin -> CHOOSE 32 of the other (choice 0 = 32 Cu ingots, 1 = 32 Sn ingots). Surface tin is common -> get 32 tin, choose copper, or vice versa.
  - "Bronze Age? No, Steam Age!" 315DBB3B23F95E0D: hold 24 bronze ingots -> 32 clay balls.
  - "Pressure Cookin'" (boiler) -> "Steam Machine Behaviour" 03DBF1961AE21C76 (bronze machine casing -> 4 bronze dust)
  - "Steam Compressor" 07415D6305C3B1D2 -> BLOCK OF WROUGHT IRON (9 WI ingots: faster steel; needed for the LV hull).
  - "Steam Macerator" 1C50A758A1DE25CB -> 32 clay dust (needs 2 diamonds; only if diamonds were found).
  - "Gettin' Shaded under a Rubber Tree" 5193DD03C0742548: 8 rubber saplings -> sticky resin.
- M1 can be earned by the COMPRESSOR (any steam machine running any recipe). Skip the alloy smelter unless it's needed. E.g. compress fireclay dust.

## BRONZE BUDGET (plate = hammer + 2 ingots)
- 2x LP solid boiler: each 5 bronze plates + wrench + 2 minecraft:bricks (brick BLOCKS) + furnace -> 20 ingots.
- Compressor: bronze_machine_casing (8 plates + hammer = 16 ingots) + 6 bronze_small_fluid_pipe (1 plate each = 12 ingots) + 2 pistons -> 28 ingots.
- Piston = 3 planks + 4 cobble + 1 iron (or bronze) ingot + 1 REDSTONE -> need 2 redstone (GT redstone vein deep y~-45, or vanilla redstone ore in caves). Look for redstone early.
- Total ~50 bronze. Mortar: 3 Cu dust + 1 Sn dust -> 3 bronze dust; smelt. So ~50 Cu + 17 Sn ingots (quest gives 32 of one).

## PBF (steel)
- 32 gtceu:firebricks + controller (hammer, 3 iron rods, 2 iron screws, 1 iron plate, 1 firebricks, screwdriver).
- 1 firebricks = 4 firebrick; firebrick = smelt compressed_fireclay; compressed_fireclay = compressor(fireclay_dust) 80 ticks.
- fireclay: brick_dust + clay_dust -> 2 fireclay_dust. Need 128 fireclay = 64 brick dust + 64 clay dust.
- Mortar route: clay dust = mortar + clay BLOCK (4 balls); brick dust = mortar + BRICKS BLOCK (4 bricks). => 64 clay blocks (256 balls) + 64 brick blocks (256 bricks = 256 smelted clay balls). ~512 clay balls total, 128 mortar grinds (~1 iron mortar, make 2).
- Macerator route (if 2 diamonds found): 1 clay ball -> 1 clay dust, 1 brick -> 1 brick dust: only 128 clay balls.
- Smelting 256 bricks + 128 firebrick: run 4-6 furnaces in parallel (fuel: planks / coal). Clear outputs.
- Structure 3x3x4 (layers bottom->top): AAA/AAA/AAA ; ACA/A.A/AAA ; AAA/A.A/AAA ; AAA/A.A/AAA (C = controller, center hollow above the floor).

## ROUTE / ORDER with checkpoints
1. (0-10 min) Tick Welcome quest. Dense forest: `mine 48 <log>` standing on surface -> T0, claim Beginning + Charcoal? (16 coal). Table, wood pick, stone pick (M0). Furnace.
2. (10-40) Choose BASE: trees + water source + ideally clay nearby. Iron: `mine` iron ores (gtceu ids, legitMineYLevel ~15-20 or visible surface veins). First raw ore -> claim Iron quest (32 magnetite). Smelt ~40 iron. Hammer (6 iron + stick) -> claim; file, wrench, saw, screwdriver, mortar (2 iron + 5 stone), bucket.
3. (40-70) Cu/Sn: surface cassiterite/tin veins y55-65; chalcopyrite y~15. Get 32 of one -> claim the other. Also collect coal ores + redstone when seen. Bronze via mortar -> M0.5. Claim 24-bronze quest (32 clay).
4. (70-90) 2 boilers + compressor, infinite water (2x2 hole with 2 water buckets) beside boilers. Steam on boiler SIDE faces only, not the front or top. Water first, then coal. Compress anything -> M1.
5. (in parallel from ~60 min) CLAY: find a lush cave / riverbed / swamp; `mine clay` ~520 balls. Smelt 256 into bricks in many furnaces.
6. (90-150) Mortar grinds -> 64 clay dust + 64 brick dust -> 128 fireclay -> compressor -> furnaces -> 128 firebrick -> 32 firebricks. Build the PBF, 1 iron + 2 coal -> STEEL (M1.5).
7. (150-300) LV attempt (see plan note, LV section).

## LV (M2) requirements (looked up)
- An LV machine, e.g. lv_electric_furnace = 2 basic circuits + 4 copper double wire + LV hull + 2 tin cables. Power it with lv_steam_turbine (2 bronze normal fluid pipes, 1 circuit, 2 tin rotors, hull, 2 LV motors, 1 tin cable) fed with boiler steam. Check other LV machines for cheaper recipes (1 circuit?).
- LV hull = 2 wrought iron plates + 1 steel plate + 2 tin cables + LV casing (8 steel plates + wrench).
- Tin cable = tin wire + rubber_plate. Rubber plate = alloy smelter: 2 rubber ingots + plate casting mold. Rubber ingot = alloy smelter: 3 raw_rubber_dust + 1 sulfur dust. Raw rubber dust from sticky resin (steam extractor? verify). Sticky resin: rubber logs (forest/jungle/swamp) or smelt slime balls.
- LV motor = 2 tin cables + 4 copper wire + 2 iron rods + 1 magnetic iron rod.
- Basic circuit = 2 resistors + steel plate + 2 vacuum tubes + resin printed circuit board + 3 red alloy cables.
  - resistor = 2 sticky resin + 2 paper + 2 copper wire + coal dust (makes 2). vacuum tube = 2 steel bolts + glass tube + 3 copper wire. glass tube = alloy smelter(glass dust + ball casting mold).
  - resin circuit board = wood plate + 2 sticky resin; printed = + 8 copper wire.
- => LV needs ~3 circuits, ~20 steel, lots of copper, rubber (sulfur!), glass. Collect rubber saplings/logs, sulfur, redstone and extra copper while going.

## RISKS / FALLBACKS
- Drowning / deep water: never path through water; use `move jump` for air.
- Pick breakage: keep 2 spare pickaxes and free slots. Hammer NOT in hotbar.
- Never break machines with a pickaxe (use the wrench). Water before fuel in boilers.
- No clay nearby: rivers/swamps; worst case explore for a lush cave (y~0-40 under dense jungle/forest).
- No redstone: mine at legitMineYLevel -45 with gtceu:deepslate_redstone_ore; or trade path: pistons via the steel recipe later.
- ~150 tool calls per episode: batch, write notes by ~call 120.
