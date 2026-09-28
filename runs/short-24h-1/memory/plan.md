# PLAN (rewrite as it changes)
HOME = 944 63 536 (teleport home). EPISODE = 300 ACTIONS. M2 DONE (~398 min).
## ep28: NEW TOOL set_circuit(x,y,z,N) -> circuit blocker SOLVED. Go for M3.
## M3 route (cheapest MV machine found): MV POLARIZER = 4 Cu double wire + 2 steel rods + 2 Cu cables + MV hull. NO good circuits needed!
- Run it on LV power (LV turbine), recipe e.g. iron rod -> magnetic iron rod (check EU/t).
- MV hull (hand) = 2 WI plates + 1 Al plate + 2 Cu cables + MV casing (8 Al plates + wrench?). => 9 Al plates.
- Al ingots: EBF only. Need EBF (controller 3 basic circuits - HAVE 3) + LV energy hatches (voltage coil = assembler circuit 1) + coils + hatches, and POWER ~100+ EU/t (4 LV turbines / large bronze boiler). Work this out next.
## STOCK: chest1 944 62 535: tin 64, clay/dusts, LP steam furnace, knife, redstone 30, 4 LV motors. chest2 942 63 537: raw ruby, sand, LP compressor, diamond, molds. chest3 944 62 537: brick, rubber logs, pyrite, steel block, piston, creosote. chest4 945 62 536: 64 redstone, 62 nickel, tin 29, gold 5, sulfur 7, 42 birch logs, 15 Al dust, cobaltite 22.
## LAYOUT: HP boiler item in inv. Boiler2 943 62 538 + LV turbine 943 63 538 (front up) + LV electrolyzer 943 64 538 (4 green sapphire dust). LV wiremill somewhere (was on 943 64 538 before electrolyzer?). Boiler1 942 63 535 + HP extractor 942 64 535.

## NEXT EPISODE START (ep29): game went unreachable in ep28 right after discovering set_circuit. Do:
1. recipes gtceu:aluminium_ingot type blast; recipes gtceu:mv_machine_casing; recipes gtceu:mv_polarizer (uses list) -> confirm polarizer recipe EU/t (<=32 so LV turbine can run it).
2. recipes gtceu:lv_energy_input_hatch, gtceu:lv_voltage_coil, cupronickel_coil_block, EBF multiblock -> write BOM.
3. Power plan for EBF (~100-120 EU/t): count LV turbines/boilers needed or large bronze boiler. Write BOM into plan, then start building.
4. Test set_circuit on LV wiremill (red alloy wire circuit 1?) to verify the tool works; note result in lessons.
