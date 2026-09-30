# LESSONS (verified; condensed ep32)
## Budget / tools
- EPISODE = ~300 tool calls (each parallel call counts). Long `wait` (1 action, up to 300 s) lets machines run. Active minutes are cheap; actions are the limit.
- Keep 3+ free inventory slots (INVENTORY FULL interrupts; craft may consume inputs and fail). trash_item: re-check slot numbers with state right before.
- baritone_status since=<lastSeq>. wait_idle returns early on alerts; while mining use `wait 180-240` instead.
- `mine N ids...`: only targets in sight (~10 blocks); stops "no target in sight". In dark tunnels re-issue after moving. Baritone `mine` uses only HOTBAR tools (keep pickaxe in hotbar 5). Keep throwaway blocks (basalt/netherrack) for bridging.
- teleport visited x y z: cheap; can drop you into your own open shaft. home = 944 63 536.
- goto x z near water ends UNDERWATER. Use goto x y z of a dry block; on drowning: baritone_stop + move "jump".
- Machines/furnaces only progress while chunk loaded: BASE IS CHUNK-LOADED (chunks around 938,521).
- Swap an item from main inventory into the hotbar: open_inventory + click_slot <menu slot> mode swap button <hotbar#>.
- close_screen returns a carried bucket to inventory.
## Seeing / finding
- scan radius 24 filter sugar sees cane by day. Dark tunnels: scan/mine see only ~3 blocks. Nether lava-lit areas: scan sees 24.
- Ore veins: grid centers x,z = 8+48k, layers at different depths. Breaking ores does NOT mark ore_map.
- Vein probe that worked (ep32): horizontal tunnel at y-50 to a grid center, then goto up ~25 blocks, scan r12 filter ore -> copper at 872,536 y-25.
- Lava: never open walls blind near lava. scan shows "(source)".
## Recipes / mechanics (GTCEu here)
- Paper = mallet + 3 paper dust + water bucket (consumes water) -> 2. Paper dust = 3 cane + mortar -> 2.
- Resistor x2 = 2 resin + 2 paper + 2 Cu wire + coal dust. Basic circuit = 2 resistors + steel plate + 2 vacuum tubes + resin printed board + 3 red alloy cables. Vacuum tube = 2 steel bolts + glass tube + 3 Cu wire. Glass tube = alloy smelter glass dust + ball mold.
- Cable = wire + rubber plate (2x2). Rubber plate = alloy smelter 2 rubber ingots + plate mold. Rubber ingot = 3 raw rubber + 1 sulfur (200 t). Raw rubber: extractor resin->3, log->1, sapling->1, 16 leaves->1. Raw sulfur -> furnace -> sulfur dust 1:1.
- Red alloy = alloy smelter 1 Cu + 4 redstone. Hand plate = hammer + 2 ingots. Wire = cutter + plate. Foil = hammer + plate -> 2. Fine wire = cutter + foil.
- LV hull = 2 WI plates + steel plate + 2 tin cables + LV casing (8 steel plates + wrench). MV hull = 2 WI plates + Al plate + 2 Cu cables + MV casing (8 Al plates).
- LV conveyor = 6 rubber plates + 2 motors + tin cable. LV energy hatch = hull + LV voltage coil + 2 tin cables (hand). Voltage coil = assembler: magnetic iron rod + 16 fine steel wire, circuit 1. Magnetic iron rod = iron rod + 4 redstone (table). Wiremill: 1 steel -> 8 fine steel wire (circuit 3). LV wiremill = 4 motors + 2 tin cables + 2 circuits + hull. LV macerator = piston + motor + diamond + 3 tin cables + hull + 2 circuits.
- EBF: controller 3 furnaces + 3 circuits + heatproof casing + 2 tin cables; 16 cupronickel coils (assembler: 8 CuNi double wire + 8 bronze foil + 144 mB tin alloy), 9 heatproof, buses, 2 energy hatches, maintenance, muffler. Al dust recipe 120 EU/t x 884 t, circuit 1; circuit-free ruby/sapphire -> 3 Al nuggets (100 EU/t).
- set_circuit(x,y,z,N) sets a machine's ghost circuit (ep28 tool). Programmed circuit items can't be configured by clicks.
- Tools: iron hammer 6 iron+stick; file, saw, wrench, mortar. GT iron axe fells whole rubber tree from bottom log (break_block) -> logs + resin.
- Bronze dust = 3 Cu + 1 Sn dust (mortar). PBF: iron + 2 charcoal -> steel 90 s. Screen in 0-2, out 3-5. Tiny dark ash fills output: throw it (mode throw button 1).
- Coke oven: log -> 1 charcoal + creosote, 45 s. Full creosote tank (32000) -> idle.
- LP SOLID boiler: coal/charcoal ONLY. Water before fuel; a hot DRY boiler can explode (break + re-place cold). Boiler screen: click_tank 0 = WATER. Boilers push steam out of all non-front sides incl. into adjacent machines.
- POWER: LP solid boiler 6 mB/t steam (=3 EU/t), HP 15 mB/t. LV turbine 64 mB/t -> 32 EU/t. EBF needs 120 EU/t (large bronze boiler or many boilers/batteries).
- LP machines on LP boilers are steam-starved; LP alloy smelter runs fine between HP boiler 942 63 535 and LP boiler 943 63 536.
- Mallet right-click pauses a GT machine. Holding wrench/mallet when right-clicking machines doesn't open them: select pickaxe first.
- Steam machine vent/output side: plain wrench click on a face. SNEAK + wrench on a face = set FRONT (works for turbine: energy out of front).
- Alloy smelter: leftover output of a different item BLOCKS the next recipe.
- Impure dust -> clean: right-click WATER CAULDRON (side face) with the stack. Crushed ore + hammer -> impure dust. Raw ore -> crushed needs macerator.
- Electrolyzer: pyrite 3 dust -> 2 S; chalcopyrite 4 -> Cu+Fe+2S; green sapphire 5 -> 2 Al dust. All need macerator for dust.
- Chemical reactor: 9 raw rubber + 1 sulfur -> 1296 mB rubber.
- Quests: need items HELD at once. Robot arm quest -> 1 circuit; Piston quest -> 4 gears; Assembler quest -> 4 circuits + LV hull; Conveyor quest claimed ep32. Aluminium Dust quest: submit twice.
## Nether
- Nether portal 101 60 13 (basalt deltas). teleport to mark "nether portal" puts you IN the portal: any wait/goto sends you back to the overworld. Immediately `teleport visited <nether spot>` (e.g. 197 45 8) after arriving.
- LAVA-POOL ORES: sulfur ores at 200-218, y30, z5-25 are the FLOOR of a 1-deep lava sea (lava y31). `sel 1/2` on the y31 layer + `sel replace minecraft:lava minecraft:basalt` fills it, then `sel cleararea` on an INNER sub-area (keep 2-block ring) exposes ores -> `mine` works (18 raw sulfur in 1 min). 2nd fill: Baritone walked into lava and I DIED. Use small regions, stop at once on IN LAVA.
- Nether probes (ep32) for tetrahedrite (likely y80-120): 248,8 y40 quartz; 200,-40 y38 quartz; 152,8 y38/y100 nothing; 104,8 y100 nothing.
## Misc verified
- Mining copper vein: `mine 400 <list>` + `wait 240` -> ~100 raw per 4 min; trash deepslate_dust/cobbled_deepslate/tuff between rounds. Red steel pick wear ~250 dur per round.
- Rubber trees felled: spawn area, 640,530, 940-1100 birch forest, 1096,40, 895-898,-240/-251. Rubber saplings: `mine 200 gtceu:rubber_leaves` in a rubber forest -> saplings; plant with place_nearby.
- Sugar cane: place with use_block face up on dirt next to water. River bank 946 62 537-539 works.
- Breaking a machine next to water: drop can vanish. Picking up drops at base: stand within ~1 block.

- ep33: DIED AGAIN in Nether sulfur lava area (sel cleararea at 208-212,29-31,12-18 -> lava flowed in). DO NOT GO BACK to the Nether lava sulfur floor. Get sulfur from pyrite/chalcopyrite electrolysis instead.
- LP solid boiler: 1 charcoal burns 19200 ticks (16 min)! Fuel is cheap; water is the thing to keep up.
- Rubber saplings planted at 920-929,549-553 grew: 1 tree at 920 68 553 (felled ep33: 5 logs + 4 resin). Re-check every few episodes.

## ep34 verified
- VANILLA FURNACE: logs->charcoal and sand->glass DO NOT WORK in this pack (only coke oven for charcoal; glass = alloy smelter glass dust + block mold). Cobble->stone works.
- Glass dust: 8 quartz sand (sand + mortar, table) + 1 flint dust (gravel+mortar->flint; flint+mortar->flint dust) -> 8 glass dust (table). Steel mortar = 2 steel + 5 stone.
- LP alloy smelter BESIDE boilers was starved; ON TOP of HP boiler it fills instantly. LP boiler also pushed steam into CR beside it, so side output exists but top is reliable.
- Hand tin plate = hammer + 2 tin ingots (2 hammer dur). Tin wire = cutter + plate.
- Boilers run dry between episodes (boiler2 had 2000 water -> dry). Check water every episode; hot+dry -> break & re-place before adding water.
- CR stalls (progress decays) when power runs out; inputs already consumed.
- Budget: this episode ran out of actions at ~300 without noticing; count parallel calls. Update notes every ~50 actions.

## ep35 verified (CABLES / power layout)
- GT machines do NOT accept energy on their FRONT face. Turbine outputs only from its front.
- Tin cable blocks connect ONLY on the face clicked when placing: cable placed against block X connects to X; block placed against a cable face connects that face. Cables placed next to each other do NOT auto-connect. Wire cutter needs the face visible; faces touching another block count as hidden.
- use_block visibility = face the ray actually hits; stand level with the target face (e.g. in water at 945 62 537/538) to click side faces. Cable "up" faces were refused from every spot I tried.
- Breaking a GT machine LOSES its fluid (lost 864 mB rubber). Drain first. Drops of broken machines: walk onto them (move) to pick up.
- CR output tank drain: click_tank needed 2 clicks with empty bucket (1000 mB only).
- HP solid boiler: 1 charcoal = 9600 ticks. Recipe 5 steel plates + 2 brick blocks + furnace + wrench.
- Iron nugget -> furnace -> wrought iron nugget (9 -> WI ingot). Plates by hammer cost 2 ingots.

## ep36 verified
- COKE OVEN full of creosote (idle): break controller 938 67 524 with pickaxe (fluid is lost), re-place by clicking 937 67 524 face EAST from 938 65 522 -> formed again, empty tank. Logs inside drop; walk forward to pick up.
- LP alloy smelter on HP boiler: Cu+Sn->bronze (16 EU/t) barely progresses. Bronze by hand is cheaper: craft copper_dust/tin_dust with mortar (times N, inventory 2x2), bronze_dust (3 Cu + 1 Sn dust -> 3), furnace.
- Iron nuggets craft needs a SAW (saw broke). Raw diamond smelts in furnace -> diamond.
- LP STEAM MACERATOR built (2 diamond, 4 small bronze pipes, bronze machine casing, 2 steel-pistons) on LP boiler 943 63 536 top = 943 64 536 (open face EAST from home). raw pyrite: 800 ticks each (40 s), -> 2 crushed + 14% sulfur.
- Electrolyzer 943 64 538 showed 2048/2048 EU stored (maybe powered?). Has 4 green sapphire dust + circuit.
- CR placed at 945 63 537 by standing on chest4 (945 63 536) and use_block cable 944 63 537 face EAST -> powered.
- Water source for bucket now: use_item 945.5 62.8 535.5 (537.5 is blocked by CR).

## ep37 verified
- GT machine recipe with insufficient EU/t supply does NOT progress (progress decays). CR rubber = 16 EU/t x 600 t; electrolyzer pyrite much cheaper (3 runs from a 2048 buffer). One HP boiler -> turbine ~7.5 EU/t only.
- Mallet-paused machines still fill their energy buffer; pausing others gives power to one machine.
- HP boiler water use ~115 mB/min at full heat (4000 mB ~35 min). LP ~half.
- Breaking a boiler with pickaxe: drop lands in the block space; must walk/move right next to it (move forward) to pick up. Drop next to water can be lost.
- Placing a machine where a face is only reachable via another machine: select it, use_block <machine> face <side> sneak=true.
- Boiler screen: bucket = slot 34 (invSlot 7). CR screen differs (bucket invSlot 7 = slot 7). click_tank result "slotNow" may be stale; check with screen.
- Hand plates cost 2 hammer durability per craft (impure dust too).
- Primitive pump multiblock exists (water source): 4x3x3, pump deck x10, treated wood frame x10, pump hatch, controller (iron ring/screw/rotor, wood pipes, treated planks = creosote bucket + 8 planks).

## ep38 verified
- CR stall fix: mallet-pause CR ~20 s (buffer fills to 2048), unpause -> recipe runs through (buffer covers small EU/t deficit). With both HP boilers hot it then keeps running.
- Water bucket held + use_block on boiler just opens the screen; then click bucket slot + click_tank 0 (5 actions/bucket). click_tank sometimes doesn't register first time: verify with machine.
- CR/assembler screens: player slots 0-35 = invSlot (bucket invSlot1 = slot 1). CR rubber tank = tank 3 (1 click = 1000 mB). Assembler rubber tank = tank 0. Assembler opens from 945 62 538 face east.
- Right-clicking a machine slot while CARRYING a different item SWAPS them (lost bucket into boiler fuel slot once). Put carried items down first.
- Machine placement onto cable up-face is refused by the visibility check; place against a cable SIDE face instead (wiremill: from 944 63 535 clicked cable 944 63 537 face north).
- HP boiler placed on top of turbine via sneak use_block turbine face up from electrolyzer top (teleport visited 944 65 537) -> front up; steam flows down into turbine.
- Wiremill: 1 tin/Cu ingot -> 2 single wire (circuit 1): much cheaper than hammer+cutter. Hand steel plate = 2 steel.
- Cassiterite: teleport visited 921 45 441 + `mine 128 gtceu:cassiterite_sand_ore` -> ~90 raw in 5 min. Stone for cobble: `mine 24 stone`.

## ep39 verified
- Steam machines placed BESIDE an HP boiler (sneak use_block on boiler side face) get steam fine (LP steam furnace south of HP#2, alloy smelter south of HP#4). Earlier "starved beside boiler" was LP boilers.
- Boiler water use is tiny while its steam tank is full (turbine idle).
- Steam furnace: raw vanadium magnetite -> vanadium magnetite DUST (no iron). Raw iron -> iron ingot works (20 s each).
- Wiremill/assembler/steam furnace: an output slot holding a different item blocks the next recipe -> empty outputs.
- Wiremill screen: player slots 0-35 = invSlot, machine slots 36+. Boiler screen: hotbar invSlot n = slot 27+n. PBF: machine 0-5, then invSlot 9.. at 6.
- LV energy input hatch crafted by hand (hull + LV voltage coil + 2 tin cables). LV casing = 8 steel plates.
- Breaking a GT machine: its items drop; walk onto the block spot (baritone goto) to pick up.
- !!! CORRECTION ep39: HP boilers DO burn water even with a full steam tank (~95 mB/min each). HP#3 (3800) and HP#4 (4000) ran DRY within ~40 active min. Refill EVERY episode start AND before ending. HP#4 was broken (cold re-place needed); HP#3 left hot+dry (do NOT add water to a hot dry boiler: break it first, it sits at water level -> drop may be lost; stand on 943 62 539 and move/goto the spot).

## ep41 verified
- HP boiler screen: slots 0-26 = invSlot 9-35, 27-35 = hotbar 0-8, 36 = FUEL in, 37 = out. Bucket hotbar1 = slot 28. Put 1 charcoal: click stack, right-click 36, click back.
- Wiremill screen: machine in 37/38, OUT = 39, circuit 40 (NOT 38).
- HP boiler under load uses ~250 mB water/min. 1 charcoal ~8 min. Safer: feed 1 charcoal at a time with >=3000 water.
- M3 re-checked ep41: aluminium ingot only via EBF (or arc-furnace recycling); no MV quest gives Al. Infeasible.

## s2 planning (recipe viewer, verified)
- Large bronze boiler: charcoal = 20 ticks, creosote bucket = 80 ticks (800 mB/t steam) -> unusable fuel-wise. Small boiler: charcoal 19200 t (LP), creosote bucket 76800 t.
- Electrolyzer: ruby/bauxite/clay Al recipes = 60 EU/t (above LV 32); sapphire/green sapphire = 30 EU/t (OK).
- LV lithium battery 120k EU. Battery buffer: 2A in / 1A out per battery. Battery hull needs battery alloy (lead+antimony).
- Glue (buses): LV centrifuge sticky resin -> 100 mB glue. Buses have no hand recipe (only in<->out with screwdriver). Maintenance hatch: assembler LV hull circ 8.
- Recipe progress: powered tick +1, unpowered tick -2 (damping) -> machine needs supply > 2/3 of its EU/t.

## s4 planning (recipe viewer, verified)
- LV energy hatch: 32 V, 2A in, 4096 EU buffer. EBF quest: min 120 EU/t, suggests separate generator line.
- Solid boiler fuels: lava bucket 240000 t (LP), creosote bucket 76800 t, charcoal 19200 t, plant ball 900 t. HP liquid boiler = 30 mB/t (7 steel plates + glass + steel brick casing [5 WI plates + 3 bricks blocks + hammer]).
- Wood normal fluid pipe: 3 planks + saw + mallet; 30 mB/t, max 340 K (steam would burn it).
- Glue: only LV centrifuge (sticky resin -> 3 raw rubber dust + 100 mB glue, 5 EU/t). Centrifuge = hull + 4 circuits + 2 motors + 2 tin cables.
- With glue in the assembler: resistors x2 = charcoal dust + 4 fine Cu wire + 100 glue; resin printed board = 4 Cu foil + wood plate + 100 glue; vacuum tubes x2 = glass tube + steel bolt + 2 Cu wire (circ 1); x3 with 18 mB red alloy.
- Bender: steel ingot -> plate 1:1 (circ 1, 24 EU/t). LV casing assembler 8 plates circ 8. Assembler hull needs polyethylene (no) -> hulls by hand.
- Tin double cable = double wire + 144 mB rubber (assembler); quadruple = 288 mB. Single tin cable = 1A.
- PBF: iron + 2 charcoal 1800 t; wrought iron + 2 charcoal 800 t; coke gem/dust 1 per steel (1500/600 t).
- Invar: alloy smelter 2 Fe dust + 1 Ni dust -> 3 invar. Heatproof casing: assembler 6 invar plates + invar frame circ 6 -> 2. Invar frame: assembler 4 invar rods circ 4.

## s4 ep1 verified
- Primitive pump (plains) formed; hatch refills 500 mB in seconds, cap 1000 mB. `machine` on pump hatch errors; open it with use_block (face up) -> tanks show water; click_tank with empty bucket fills.
- Small wood fluid pipe = 1 plank + saw + mallet (table), 1 each. `machine` can't inspect pipes.
- Raw pyrite smelts in vanilla furnace -> iron ingot 1:1. Raw iron/copper furnace ok (charcoal = 8 items).
- Rubber leaves persist after trees are felled: leaves without logs = no tree. `mine gtceu:rubber_leaves` in jungle -> ~13 saplings/2.5 min, then slows (pathing).
- Steel axe = 2 steel plates + steel + 2 sticks + file + hammer. Steel pickaxe = 1 steel plate + 2 steel + 2 sticks + file + hammer. Steel wire cutter = 3 plates + 2 steel rods + steel screw + file + hammer + screwdriver.
- Circuit by hand = 2 resistors (2 resin + 2 paper + 2 Cu wire + charcoal dust -> 2) + steel plate + 2 vacuum tubes + resin printed board (resin circuit board [wood plate + 2 resin] + 8 Cu wire) + 3 red alloy cables => 4 resin/circuit. Circuit assembler doubles output (needs 144 mB tin fluid).
- Inventory full while `mine` = drops lost; trash deepslate dust between rounds; ~2 rounds per trip.
- CABLE TOPOLOGY (reasoned, untested): each placed cable/machine connects only to the block clicked (+ later blocks clicked onto it) -> separate turbine networks can NEVER merge by placement alone. Machine front always faces the player (opposite of look dir, incl. vertical), so a turbine can't be placed facing the cable it was clicked on. Plan: build one cable tree first, then wire-cutter the cable face toward an EMPTY turbine cell (visible) to open that side, then place the turbine there looking toward the cable side (front faces cable). Test once before building the plant. Alternative: 2 separate trees, one per EBF energy hatch (hatch placed facing out, cable clicked onto hatch front).

## s4 ep2 verified
- World only advances while I'm active (PBF made 3 steel between episodes). Furnaces/PBF progress = active time.
- Wood plate ONLY via compressor (wood dust); wood dust = macerator 1 plank -> 1 dust (196 t). Bucket = 3 iron plates + hammer. Steel bolt = saw + steel rod (-> 2).
- Resistor accepts charcoal dust (mortar + charcoal). Red alloy cable = assembler red alloy wire + 144 mB rubber.
- HP boiler pushes ALL its stored steam into an adjacent LP machine on placement; turbine below drains steam first -> side LP machines starve until boiler hot. Turbine idle below ~640 mB.
- Steam machine vent blocked by an adjacent machine -> stops after 1 recipe: wrench-click a free face (compressor: east face from 945 62 538).
- Wrench-right-click on PBF did not break it (still formed). Always select pickaxe before opening machines.
- Magnetic iron rod needs the 3x3 table.
