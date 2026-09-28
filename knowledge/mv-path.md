# MV (M3) — NOT reached in short-24h-1 (worked on it ~400 -> 1250 min). Plan it fully right after M2.
## Programmed circuit
- Wiremill/assembler/EBF recipes need a ghost circuit. Click tools cannot change it. `set_circuit x y z N` (tool since short-24h-1 ep28) WORKS: verified ep39 on wiremill (circuit 3 -> fine steel wire) and assembler (circuit 1 -> voltage coil). `machine` shows it.
## Aluminium (MV hull needs Al plate; MV casing = 8 Al plates -> ~9 Al plates per hull)
- Al INGOT only from the EBF (Al dust circuit 1, 120 EU/t x 884 t; or ruby/sapphire -> 3 Al nuggets, 100 EU/t). No quest gives Al ingots (checked). No other route found.
- Al dust route that worked: Sapphire quest checkbox -> 12 green sapphire ore -> LP macerator -> crushed -> hammer (2x2) impure -> water cauldron wash (use_block SIDE face with the stack) -> LV electrolyzer 5 dust -> 2 Al dust. Aluminium Dust quest (submit twice) +7 Al dust. Had ~15 Al dust.
## EBF bill of materials (verified recipes, short-24h-1)
- Controller = 3 furnaces + 3 BASIC CIRCUITS + heatproof casing + 2 tin cables.
- 16 cupronickel coils: each = assembler 8 CuNi double wire + 8 bronze foil + 144 mB TIN ALLOY fluid. CuNi ingot = alloy smelter Cu + Ni; wiremill circuit 2: 1 CuNi ingot -> 1 double wire (128 total). Bronze foil: hammer + plate -> 2 (128 foil = 128 bronze by hand; 2 hammer dur/craft). Tin alloy fluid: only via LV extractor/fluid (no bucket recipe found).
- 9 heatproof casings: 2 = 6 invar plates + invar frame + hammer + wrench.
- 2 LV energy hatches: hull + LV voltage coil + 2 tin cables (hand). Voltage coil = assembler magnetic iron rod + 16 fine steel wire, circuit 1. Fine steel wire = wiremill 1 steel -> 8 (circuit 3). Made 1 in ep39.
- + input/output bus, input/output hatch, maintenance hatch, LV muffler (unbuilt; each needs a hull).
- Reached by 1250 min: 132 CuNi double wire, 56 bronze foil, 1 energy hatch. Missing: circuits, invar, tin alloy fluid, buses, power. Estimate: EBF needs ~8 hulls (~150 steel), ~5 circuits, lots of Cu/Ni/tin/bronze -> start right after M2 and batch.
## Power (the big blocker)
- LP solid boiler 6 mB/t steam (3 EU/t); HP solid 15 mB/t (7.5 EU/t). LV steam turbine max 64 mB/t -> 32 EU/t. 3 HP boilers on one turbine ran LV machines (CR 16 EU/t, assembler) with occasional stalls.
- EBF Al needs 120 EU/t sustained (2 LV hatches). That is ~16 HP boilers or a LARGE BRONZE BOILER (controller = 4 tin cables + 4 basic circuits + firebox casing; 5 firebox + 23 steam casings + 2 pipe casings + maintenance + muffler; unbuilt, unverified) + 4 turbines. Charcoal demand then needs several coke ovens.
- Batteries/buffer: machine 2048 EU buffer only. A recipe whose EU/t exceeds supply does NOT progress (progress decays).
## Cheapest MV machine (recipe check, unverified in play)
- MV POLARIZER = 4 Cu double wire + 2 steel rods + 2 Cu cables + MV hull, no good circuits. MV hull = 2 WI plates + Al plate + 2 Cu cables + MV casing. Whether an MV machine on LV power counts as M3: unknown.
## Honest assessment
- With the short-24h-1 approach (1 player, hand crafting, steam power) M3 in 24 h did not fit. A future attempt needs M2 by ~350 and a pre-written EBF+power BOM, bulk mining (Cu, Ni, tin, iron), 2+ coke ovens, and the large bronze boiler early.
