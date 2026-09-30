# STRATEGY — SESSION 2 (1440 active min). Self-contained. Read `world` (coords), `lessons` (mechanics), `plan` (next steps).
## Where we stand (start of session 2)
- Reached T0..M2 in session 1 (M2 at ~398). Session 1 then drifted ~900 min without M3 and ENDED "STALLED" because I idled with waits. NEVER IDLE: if blocked, do world work (mine, steel, charcoal, circuits).
- Base 943,536 (plains, river east). Chunk-loaded. Standing spot: `teleport visited 944 63 536` (or 945 62 537 in water). Turbine 943 63 538 fed by HP#2 942 63 538, HP#4 943 64 538, HP#3 943 62 538 (cold/empty at end s1) -> ~22 EU/t LV net: assembler 944 63 538, wiremill 944 63 536, CR 945 63 537, electrolyzer 944 64 537. Steam furnace 942 63 539, LP macerator 943 64 536, HP extractor, PBF 935 64 538, coke oven 938 67 524. Chests 942 63 537, 944 62 535, 944 62 537, 945 62 536.
- Held at s1 end: 120 CuNi double wire (+12 in wiremill = 132, enough), 56 bronze foil, 1 LV energy hatch, 5 glass tubes, 18 tin cables, 42 tin, 16 steel, 57 raw chalcopyrite, water bucket, tools (red steel pick 219 dur -> make new pick early!).
- UNKNOWN: chest contents (Al dust ~15 from s1? circuits? hulls? motors? resin?). FIRST JOB: open every chest + machine and write an inventory line into `world`.

## M3 = an MV machine runs a recipe. Verified path (recipes checked in planning):
MV machine needs MV hull = MV casing (8 Al plates, table+wrench, or assembler circ 8) + 1 Al plate + 2 WI plates + 2 Cu cables. Cheapest: MV POLARIZER = MV hull + 4 Cu double wire + 2 steel rods + 2 Cu cables (no MV circuits). Run it on the LV net (e.g. iron rod -> magnetic rod) = M3.
Al plate: hand 2 ingots (+hammer) -> 18 Al ingots; LV BENDER 1:1 -> 9 ingots. Al ingot ONLY from EBF: 1 Al dust + circuit 1, 120 EU/t x 884 t. First Al ingot -> quest "Aluminium Ingot" 7567E885B7166603 gives +8 Al dust.
Al dust: green sapphire/sapphire electrolysis (30 EU/t, 5 dust -> 2 Al). Ruby/bauxite/clay = 60 EU/t (too high for LV). Need a sapphire source if chest Al dust < 10.

## EBF (3x3x4): bottom row N: in-bus, CONTROLLER(front N), out-bus; mid row: hatches/heatproof; S row: 2 LV energy hatches + heatproof. Layers 2-3: 16 CuNi coils ring. Top: maintenance hatch (centre-N), muffler (centre), rest heatproof. Fluid hatches optional -> ~11 heatproof + 1 in controller = 12 heatproof.
- Controller: 3 furnaces + 3 circuits + heatproof + 2 tin cables.
- Coils x16: assembler 8 CuNi dw + 8 bronze foil + 144 mB TIN ALLOY each (30 EU/t). Foil: need 128 (have 56). Tin alloy FLUID needs LV EXTRACTOR (hull+2 circuits+piston+electric pump+2 glass+2 tin cables) melting 16 tin alloy ingots (tin alloy dust = iron dust + tin dust -> furnace).
- Heatproof x12: 6 crafts of (6 invar plates + invar frame + hammer + wrench) -> 36 invar plates. Invar = 2 Fe + 1 Ni (NICKEL vein 920,488 y18-45).
- Buses: ULV/LV bus = assembler hull + chest/crate + GLUE (288/576 mB). Glue = LV CENTRIFUGE sticky resin -> 100 mB (check other glue sources first: `uses` on resin/plant ball/CR). Input bus <-> output bus by hand with screwdriver.
- Maintenance hatch = LV hull + screwdriver, wrench, cutter, hammer, crowbar, file, saw, mallet (hand) OR assembler hull circ 8 (easy!). Muffler = hull + motor + bronze pipe + tin rotor. 2nd energy hatch = hull + LV voltage coil + 2 tin cables (coil recipe in lessons).
## POWER (the big blocker). EBF recipe progresses +1/tick when powered, -2/tick when not -> needs average supply > 80 EU/t, aim >= 100-128 EU/t.
- 2 LV energy hatches (2A each) let EBF run 120 EU/t (MV) recipes. Feed each hatch from 2 turbines via cable that can carry 2A (tin 1x cable = 1A: use double cables or give each turbine its own path; check `recipes gtceu:tin_double_cable`).
- 4 LV steam turbines (have 1; +3 = 3 hulls, 3 circuits, 6 motors, 6 tin rotors, 6 bronze pipes). Each needs 64 mB/t steam -> total 256 mB/t; min ~180.
- LARGE BRONZE BOILER REJECTED: charcoal lasts only 20 ticks in it (60/min). Use HP solid boilers (15 mB/t, 1 charcoal ~8 min): need ~12-14 total (have 3). HP boiler = 5 steel plates + 2 brick BLOCKS + furnace + wrench.
- WATER AUTOMATION required (hand = 5 actions/bucket, 14 boilers need ~3.5 buckets/min): PRIMITIVE PUMP (4x3x3: 10 pump deck, 10 treated wood frame, pump hatch or LV output hatch, controller = iron ring+wood pipes+iron screw+iron rotor+treated planks+screwdriver+2 cobble slabs; treated planks = creosote bucket + 8 planks) in the base chunk near the river; pipes to boiler FRONT faces (boilers push steam out of all non-front faces -> never touch a water pipe with a boiler side). Verify pump hatch pushes into pipes with a small test before building all boilers.
- Alternative if pump fails: fewer boilers + batteries (lithium battery 120k EU; battery alloy = lead+antimony - no known veins) - last resort.
## CIRCUITS needed: bender 2, turbines 3, EBF 3, extractor 2, centrifuge 2 = ~12 basic circuits. Per circuit: 2 resistors (1 craft: 2 resin, 2 paper, 2 Cu wire, coal/charcoal dust), steel plate, 2 vacuum tubes (assembler circ 1: glass tube + steel bolt + 2 Cu wire -> 2), resin PCB (8 Cu wire + resin circuit board), 3 red alloy cables. Totals ~24 paper, ~36 resin, 12 glass tubes, ~150 Cu wire, 36 red alloy wire, 12 steel plates. Batch everything.
## HULLS needed: bender, 3 turbines, extractor, centrifuge, 2 buses, maintenance, muffler, energy hatch = ~11 LV hulls (each 8 steel plates casing + steel plate + 2 WI plates + 2 tin cables). STEEL total ~200 by hand plates / ~120 with bender -> PBF must run CONTINUOUSLY all session (1 iron + 2 charcoal, 90 s). Consider a 2nd PBF / 2nd coke oven early.

## ORDER (time checkpoints in active min)
1. (0-40) Stock-take chests/machines -> `world`. Water all boilers, fuel 1 charcoal each. Refill PBF (iron+charcoal) + coke oven (logs). New pickaxe (steel). Write inventory.
2. (40-250) BULK RAW: iron (magnetite 920,536 y16-34; copper vein 872 -25 536 has iron), copper (872 -25 536, `mine` long lists), tin (teleport visited 921 45 441, cassiterite sand), nickel (920,488 cave 921 24 488), logs (birch forest mark, 128 at a time -> coke oven), rubber trees/resin, cane at base. Keep PBF + coke oven + furnaces loaded every visit.
3. (150-400) CIRCUIT LINE: 12 circuits in batches of 4. Then LV BENDER first (quest 10ECB471A77F5136 gives 4 steel plates) -> plates 1:1, bronze foil.
4. (400-750) POWER: primitive pump + pipe test; 3 turbines; HP boilers to ~12; cabling to EBF site (plan EBF site next to turbines, open ground west of PBF or north of base). Verify >=100 EU/t with `machine` on a test load.
5. (600-1000) EBF parts: invar -> 12 heatproof; extractor -> tin alloy fluid -> 16 coils (quest Cupronickel Coils); buses (glue), maintenance, muffler, 2nd hatch, controller. Build EBF (check `multiblock`), quest EBF 1E9BE8D3F8A602DC (16 invar).
6. (1000-1250) Al: EBF Al dust -> ingots (quest +8 Al dust), bender plates, MV casing (assembler circ 8), MV hull, MV polarizer, run recipe = M3.
Checkpoint rule: at 700 if no power design verified, or 1000 if no EBF, re-plan honestly in `plan`, keep building (campaign continues after this session); never idle.
## RISKS
- Boilers dry+hot (8 times in s1): refill every episode start/end; 1 charcoal at a time until pump works. Hot dry -> break and re-place cold (not next to water).
- Action budget ~300 calls/episode incl. each parallel call: notes by call ~200.
- Lava deaths: no Nether lava sea again. Drowning: goto x y z to dry blocks.
- Broken machines lose fluids; drain first. Output slots with other items block machines.
- Inventory full -> junk chest; trash with fresh slot numbers.
