# HV (M4) BOM — researched s6 ep3 (recipe viewer, verified ids)
M4 = an HV machine runs a recipe (load a BIG batch: referee samples, see lessons3).
Cheapest HV machine: HV POLARIZER = HV hull + 4 SILVER double wire + 2 steel rods + 2 GOLD single cables (table). Runs iron ingots at 16 EU/t on LV power.
HV hull = HV casing + 1 SS plate + 2 POLYETHYLENE plates + 2 gold cables (table). HV casing = 8 SS plates + wrench.
=> 9 STAINLESS (SS) ingots.
## Stainless
- SS dust: MIXER 120 EU/t (MV mixer!) 600t: 6 iron dust + 1 nickel + 1 MANGANESE + 1 CHROMIUM dust, circ 3 -> 9 SS dust. (or 4 Fe + 3 invar dust + Mn + Cr, circ 1)
- SS ingot: EBF 480 EU/t x 1100 t, circ 1 (or +1000 mB nitrogen circ 2, 737 t). 528k EU/ingot. Needs HV voltage = 2x MV ENERGY HATCH (2 LV hatches only give MV 128).
- Power idea: MV 4x battery buffer (MV hull + 4 Cu quadruple wire + chest) with 4 batteries charged by the steam plant (~90 EU/t -> 1 SS ingot per ~5 min of charging); outputs 4A x 128. MV batteries = MV battery hull + 8 sodium/lithium/cadmium dust (canner).
## MV energy hatch = MV hull + MV voltage coil + 2 Cu cables + ULPIC CHIP
- ULPIC chip: cutter 120 EU/t (MV cutter) ULPIC wafer + 337 mB water -> 6 chips. ULPIC wafer: MV LASER ENGRAVER 120 EU/t, silicon wafer + SAPPHIRE LENS or BLUE GLASS LENS. Silicon wafer: cutter 64 EU/t (MV) boule + 80 mB water -> 16. Silicon BOULE: EBF 120 EU/t x 9000 t: 32 silicon dust + 1 SMALL gallium arsenide dust, circ 2.
- GaAs: mixer 7 EU/t (LV ok) 1 gallium + 1 arsenic dust circ 1 -> 2. Gallium: LV electrolyzer 2 sphalerite dust -> Zn + S + 7.5% Ga (sphalerite in Nether sulfur vein); pure sphalerite centrifuge 11%. Arsenic: EBF cobaltite dust + 3000 mB oxygen -> arsenic trioxide (120 EU/t) -> LV electrolyzer 5 -> 2 As; or MV electrolyzer 3 cobaltite -> As (60 EU/t); realgar centrifuge LV. Have 22 raw cobaltite (chest4).
## MV machines (each MV hull = MV casing(8 Al plates) + Al plate + 2 WI plates + 2 Cu cables = 9 Al)
- MV mixer = hull + 4 glass + bronze rotor + MV motor + 2 GOOD circuits. MV motor = 2 Cu cable + 4 CuNi double wire + 2 Al rods + magnetic steel rod.
- MV electrolyzer = hull + 4 SILVER single wire + glass + 2 good circuits + Cu cable. (60 EU/t recipes: clay 13 -> 2 Al + 2 Si + 2 Na + Li; ruby 6 -> 2 Al + 1 Cr; bauxite; spessartine -> Mn.)
- also need MV cutter, MV laser engraver, CR chain for polyethylene (ethylene), maybe MV distillery.
## GOOD electronic circuit (MV) = table: 2 DIODES + steel plate + 3 basic circuits + PHENOLIC PRINTED board + 2 Cu wire.
- Diode: assembler 30 EU/t: 4 fine Cu wire + 1 SMALL GaAs + 144 mB glass (extract glass).
- Phenolic printed board: 8 SILVER single wire + phenolic circuit board (table).
## Raw resource gaps (explore!)
- SILVER: galena vein (galena/silver/lead) NOT FOUND. Also for HV polarizer wire.
- MANGANESE: pyrolusite/spessartine/tantalite/grossular vein NOT FOUND (only 1 Mn per 9 SS).
- CHROMIUM: ruby (have ~29 raw + redstone vein 1064,536 deep): LV centrifuge impure ruby dust -> 11% Cr; MV electrolyzer 6 ruby dust -> 1 Cr.
- Al: dust is finite; MV electrolyzer on clay dust (73 in chest1 + lush cave) / ruby. LV: green sapphire 30 EU/t.
- Gold: 5 in chest4 (+ magnetite vein gold).
## Quest rewards: Stainless quest: 24 Cr or Mn dust (after 1st SS ingot).
## Fuel: HP liquid boiler burns LAVA bucket 240000 t vs creosote 76800 (3.1x) -> fill boilers with Nether lava (16 buckets fill a 16000 tank = hours) to end the log chore.

## s6 ep14 POWER ANALYSIS (verified in viewer)
- SS ingot ONLY via EBF 480 EU/t (1100 t; +N2 737 t). EBF voltage = hatch tier, +1 tier if >=2 hatches of that tier -> 2 MV hatches = HV. MV energy hatch (table) = MV hull + MV voltage coil + 2 Cu cable + ULPIC chip. ULPIC chip: CUTTER 120 EU/t wafer+337 water -> 6. ULPIC wafer: LASER ENGRAVER 120 EU/t silicon wafer + sapphire/blue glass lens (no cleanroom). MV transformer ALSO needs 2 ULPIC.
- MV machine on LV cable: accepts only 2A x 32V = 64 EU/t -> CANNOT run 120 EU/t recipes. Need an MV-voltage source first: MV STEAM TURBINE (table: MV hull + good circuit + 2 bronze rotor + 2 MV motor + 2 steel normal fluid pipe + Cu cable) = 256 mB/t steam -> 128 EU/t at 128 V. NEVER connect 128 V to LV hatches/machines (explode).
- Batteries all need BATTERY ALLOY (lead+antimony) -> blocked (no galena/stibnite). MV sodium battery 360k EU.
- Steam per fuel: HP SOLID boiler 1 charcoal ~9600 t x 15 mB/t = 144k steam; HP LIQUID 1000 mB lava ~36000 t x 30 = ~1M steam. LARGE BRONZE BOILER: charcoal 20 t, lava bucket 250 t at 800 mB/t = 9x / 5x WORSE -> avoid large boilers; scale with HP boilers (HP liquid = 7 steel plate + glass + steel brick casing).
- Current EBF feed: hatches 926 68 523 (T1 via 923/924/925 68 522 + X1, T2 via X1) and 928 68 523 (T3 via 928 68 522 + T4 929 68 522). 4 turbines x ~30 EU/t minus loss ~= 118-121 vs 120 needed -> runs ~10% speed. Hatch cap 4A x 31V = 124. Adding steam (every boiler hot+fueled, 5th turbine) is the cheapest Al speedup.

## s6 ep22 POWER PLAN for SS (decided)
- Fuel is the limit, not boilers. HP liquid boiler 30 mB/t (lava ~1M steam/bucket = efficient but slow). Large bronze boiler 800 mB/t, lava bucket only 250 t (200k steam) = 5x less efficient; large steel 1800 mB/t.
- Plan: LARGE BRONZE BOILER (3x4x3: 5 bronze firebox casings, 23 steam machine casings, 2 bronze pipe casings, maintenance hatch, MUFFLER hatch (any tier?), ULV input hatch (fluid fuel/water), ULV input bus, ULV output hatch (steam)) + 3 MV STEAM TURBINES (each MV hull + good circuit + 2 bronze rotors + 2 MV motors + 2 steel normal fluid pipes + Cu cable; 256 mB/t -> 128 EU/t) + existing LV plant via LV transformer => ~500 EU/t at 128 V into 2 MV energy hatches.
- Fuel for 9 SS ingots (9900 t at 800 mB/t): ~40 lava buckets. Transport idea: GT DRUM filled with buckets in the Nether (keeps fluid when broken), place above boiler input hatch.
- Circuit saver: LV CIRCUIT ASSEMBLER (needs 2 good circuits + robot arm + emitter + 2 conveyors + hull): 2 basic per set, good circuit from 2 basics.
