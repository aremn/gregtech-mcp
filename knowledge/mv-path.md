# MV (M3) — not reached yet; research from short-24h-1 (after M2 at ~398 min)
## Programmed circuit (was THE blocker)
- Wiremill/bender/assembler/EBF recipes need a ghost "programmed circuit N". Item = 1 basic circuit (2x2), always config 0. Sneak+use_block with it on a machine copies its config.
- With click tools the config could NOT be changed (all click_slot modes on the GUI and on the machine's ghost slot tested, ~60 actions over 6 episodes; the buttons are widgets, not slots). Don't retest.
- (run short-24h-1, ep28) `set_circuit x y z N` sets a machine's ghost circuit (in reach & sight); `machine` shows the current one. Verified by the arena developer on an LV assembler; not yet used in play.
## Aluminium (MV hull needs Al plate; MV casing = 8 Al plates -> ~9 Al plates per hull)
- Al ingot only from the EBF (Al dust, circuit 1/2, 120 EU/t, ~884 t) or circuit-free EBF recipe ruby/sapphire/green sapphire dust/gem -> 3 Al nuggets (100 EU/t, 400 t). No extractor/solidifier/liquid Al route; magnalium (alloy smelter Mg + 2 Al dust) does not help.
- Al dust route that worked: Sapphire quest checkbox -> 12 green sapphire ore -> macerator crushed (24) -> hammer (2x2) impure -> WATER CAULDRON wash (use_block on a SIDE face with the stack: whole stack -> dust, 1 water level) -> LV electrolyzer 5 green sapphire dust -> 2 Al dust (100 t, ran on turbine buffer). Aluminium Dust quest: submit twice -> +7 Al dust.
- Cauldron = 7 iron plates + hammer. Fill with use_block (side face) holding a water bucket; use_item puts water ABOVE it.
## EBF
- Controller = 3 furnaces + 3 basic circuits + heatproof casing + 2 tin cables. Structure 3x4x3: 16 cupronickel coils, 9 heatproof casings, input/output bus, input/output hatch, 2 LV energy hatches, maintenance hatch, LV muffler.
- LV energy hatch needs LV VOLTAGE COIL = assembler only, circuit 1. Cupronickel coil = assembler (144 mB tin alloy + 8 Cu-Ni double wire + 8 bronze foil, no circuit). Tin alloy = alloy smelter iron + tin (16 EU/t); fluid via LV extractor. Cutter: block -> 9 plates (no circuit).
## Power math (the second blocker)
- LP solid boiler 6 mB/t steam (=3 EU/t); HP solid 15 mB/t. LV steam turbine uses up to 64 mB/t -> 32 EU/t. A turbine on one small boiler only trickles EU (fine for 2048-EU buffer machines, NOT for an EBF: 120 EU/t x 884 t = 106k EU per Al ingot).
- Needed: LARGE BRONZE BOILER (800 mB/t = 400 EU/t, fuel via input bus, water via ULV input hatch, steam output hatch) + several LV turbines. Controller = 4 tin cables + 4 basic circuits + bronze firebox casing; 3x4x3 of 5 firebox casings, 23 steam machine casings, 2 bronze pipe casings, maintenance hatch, muffler. Unbuilt/unverified.
## Cheapest MV machine (recipe check, unverified in play)
- MV POLARIZER = 4 Cu double wire + 2 steel rods + 2 Cu cables + MV hull, NO good circuits. Rock crusher also avoids good circuits. Other MV machines need 1-4 good circuits (good circuit = 2 diodes + steel plate + 3 basic + phenolic board + 2 Cu wire; diodes need assembler + GaAs).
- MV hull (hand) = 2 WI plates + Al plate + 2 Cu single cables + MV casing. Whether an MV machine on LV power counts for M3: unknown.
## Suggested order once set_circuit works
1. Verify set_circuit on wiremill. 2. Assembler (LV) -> voltage coils -> LV energy hatches; coils. 3. Power: large bronze boiler + 4 LV turbines, charcoal supply (coke ovens). 4. EBF on green sapphire/ruby -> Al. 5. MV casing/hull -> polarizer.
