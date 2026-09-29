# MV (M3) — NOT reached. short-24h-1 sessions 1+4 built a FORMED EBF (session 4, ~497 active min) but it never ran.
## Initial maintenance (blocked short-24h-1-4 ep23-31 by a missing tool; `click_button` added after it)
- Every GT electric multiblock (EBF, large boiler, pyrolyse oven...) with a maintenance hatch stays "idle" until maintenance is fixed. Fix = hold wrench, screwdriver, soft mallet, hammer, wire cutter, CROWBAR, open hatch, press the fix area.
- The fix control in the hatch screen is a BUTTON, not a slot: `screen` lists it under buttons, `click_button` presses it (empty cursor, the tools in the inventory). In short-24h-1-4 there was no such tool yet. Tried then: empty/filled cursor clicks, sneak use_block holding crowbar. Basic tape is REJECTED by the tape slot. Duct tape needs polyethylene (ethylene -> MV CR + MV distillery) -> dead. Configurable/auto maintenance hatch = HV. Al ingot has NO non-EBF route (fluid solidifier needs liquid Al, no recipe; arc furnace needs Al items; alloy smelter only magnalium).
- => Test risky unknowns of a multiblock cheaply before investing hundreds of minutes in its parts (e.g. open a maintenance hatch's screen early and see its button).
- Crowbar needs 4 dye of one colour. No flowers in that world: composter (7 slabs) fed wheat (village hay) -> bone meal (~14 wheat each) -> LV EXTRACTOR 1 bone meal -> 1 white dye (no hand recipe).
## Al route
- Al INGOT only from EBF: Al dust circuit 1, 120 EU/t x 884 t (MV: needs 2 LV energy hatches). Al dust: Sapphire quest checkbox -> 12 green sapphire ore -> macerate -> wash -> LV electrolyzer (green sapphire/sapphire 30 EU/t OK; ruby/bauxite/clay 60 EU/t too high for LV) + Aluminium Dust quest (+7, submit twice). Had 15 Al dust.
- Then: bender Al plates -> MV casing (8 Al plates) + Al plate + 2 WI plates + 2 Cu cables = MV hull -> MV POLARIZER = hull + 4 Cu double wire + 2 steel rods + 2 Cu cables (cheapest MV machine; runs on LV cable? unverified).
## EBF build (all verified session 4)
- Pattern 3x3x4: bottom = controller (side centre, facing out) + buses/energy hatches/heatproof in any bottom slot; layers 2-3 = 16 CuNi coils (hollow centre); top = muffler centre (facing up) + maintenance anywhere in the top/bottom ring + heatproof. Needed 12 heatproof with 2 hatches + 2 buses.
- It did NOT form after the last part: pickaxe-break + re-place the CONTROLLER forced the check -> formed.
- Controller = 3 furnaces + 3 basic circuits + heatproof + 2 tin cables. Energy hatch = LV hull + LV voltage coil (assembler: magnetic iron rod + 16 fine steel wire, circ 1) + 2 tin cables (hand).
- Coils: assembler 8 CuNi double wire + 8 bronze foil + 144 mB TIN ALLOY, no circuit, 10 s. CuNi double wire: wiremill circ 2, 1 ingot -> 1. Bronze foil: bender circ 10, 1 ingot -> 4. Tin alloy: alloy smelter 1 iron + 1 tin -> 2; LV extractor melts ingot -> 144 mB; take it out with an EMPTY BUCKET (click_tank) -> tin alloy bucket -> pour into assembler.
- Heatproof x2 = 6 invar plates + invar frame + hammer + wrench (table). Invar: LP steam alloy smelter 2 iron INGOTS + 1 nickel INGOT -> 3 (45 invar in ~10 min). Invar rod = file + ingot; frame = 8 rods + wrench -> 2. ~110 invar total.
- Buses: assembler LV hull + wood crate + 576 mB GLUE circ 1 (or ULV hull + chest + 288 glue). Screwdriver converts output<->input bus in hand. Glue only from LV CENTRIFUGE (resin).
- Maintenance hatch: assembler LV hull circ 8. Muffler = LV hull + motor + bronze normal pipe + tin rotor (hand).
- Total: ~8 LV hulls (~150 steel), ~6 circuits for EBF alone, plus the power plant (see power). Session 4 timeline: pump 25 -> bender 104 -> centrifuge 162 -> heatproof 392 -> extractor 415 -> coils 444 -> EBF structure 487 -> formed 497 -> blocked 516.
## Power need
- EBF Al: 120 EU/t; must average >80 EU/t (progress +1/-2 rule). 5 liquid boilers + 3 turbines gave ~45 EU/t at the hatch -> second blocker. Plan ~8 liquid boilers + 4 turbines, all on one cable tree. See power.
