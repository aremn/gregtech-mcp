# LESSONS 2 (s4 ep3+; `lessons` is full)
- HP boiler ON TOP of turbine (HP#4, front up) does NOT feed the turbine (12000 mB steam stored, turbine got ~0.6 mB/t). Boilers likely export UP + sides only, not DOWN. Put boilers BELOW or BESIDE turbines. HP#4 only feeds its side steam machines.
- HP solid boiler REJECTS creosote bucket. Charcoal only.
- LP alloy smelter on HP#2 top (942 64 538, open face up from 944 65 537): Cu ingot + 4 redstone -> red alloy, 5 s each, works.
- Water for HP#4: use_item 946.5 62.9 536.5 from 944 65 537 (no teleport) -> 5 actions/bucket.
- HP#2 942 63 538 opens with use_block face WEST from 940 62 540 (water: use_item 940.5 62.8 541.5).
- Small steel gear by hand costs 4 wire-cutter durability. Hand birch planks: 1 log -> 4.
- Circuit assembler recipe: 2 circuits from board + 2 resistors + 2 red alloy WIRE + 2 tubes + 144 mB tin (16 EU/t).
- !!! FUEL IDEA: recipe viewer steam_boiler: creosote bucket = 76800 ticks (solid HP boiler rejects it -> it's a LIQUID boiler fuel). HP liquid boiler (7 steel plates + glass + steel brick casing) 30 mB/t steam = 2x HP solid. Coke oven makes creosote free (28 B stored). => power plant = HP LIQUID boilers on creosote, not solid boilers on charcoal (charcoal all goes to PBF: coke oven 1/45 s = exactly 1 PBF). TEST with 1 liquid boiler first.
- Chest2 had 84 crushed pyrite + 27 raw pyrite: both smelt to iron 1:1 (furnace).
- PBF can FREEZE ("working" but progress stuck for many min, mallet toggle doesn't help). FIX: break controller with pickaxe (935 64 538 from 935 63 536), step in (look south + move "forward jump") to pick up items, teleport back to 935 63 536, place_block 935 64 538 -> re-forms facing north; reload. Check PBF progress each episode!
- PBF screen: quick_move of charcoal doesn't go in; pick up stack + click slot 1.

- !!! s4ep4: HP#3 (943 62 538) EXPLODED (destroyed) when I poured water into it: it had 1276 water 20 min earlier, hot, unfueled, but turbine load drained it to 0. HOT boilers keep boiling water even without fuel (HP#4 3060->1678 in ~25 min at 400-750 C). RULE: run `machine` on a hot boiler IMMEDIATELY before pouring; noWater=true + hot => break & re-place, never pour.
- HP#2 942 63 538 was hot+dry: broke with pickaxe from 940 62 540, pickup radius 5 got it, re-placed with place_block sneak=true -> front west, cold. Screen: bucket hotbar0 = slot 27, charcoal hotbar1 = slot 28, fuel = 36.
- Electrolyzer "suspended" = mallet-paused: mallet right-click to resume.

## s4 ep5 verified
- POWER SHARING KILLS PROGRESS: turbine gives ~10-15 EU/t in bursts (idle <640 mB steam); with 4 machines drawing, NONE completes (all decay). MALLET-PAUSE all but one or two cheap machines. Wiremill alone: 31 Cu -> 62 wire in ~3 min. Assembler vacuum tubes = 7 EU/t (cheap). Bender 24 EU/t and CR 16 EU/t need a paused-then-unpaused buffer trick.
- Paper: savanna village 865-890,205-241 has NO bookshelves. No cane at cane river 1065,27, east beach 1070,540 / 1068,490, river 1045,430 (deep water: drowned nearly, baritone swims). Chemical bath makes paper from wood dust (LV machine, later).
- HP liquid boiler recipe id "steam_boiler_lava_steel": 7 steel plates + GLASS BLOCK + steel brick casing (5 WI plates + 3 bricks blocks + hammer). Glass block = alloy smelter glass dust + BLOCK casting mold (hammer + empty mold). Coke oven: 500 mB creosote per log.
- Broken furnace -> furnace item (break_block with pickaxe, auto-picked).
- Iron nuggets: 1 iron -> 9 (saw, 2 dur each craft).

## s4 ep7 verified
- Invar: alloy smelter 2 iron INGOTS + 1 nickel INGOT -> 3 invar (16 EU/t) — no dusts needed. Raw garnierite/nickel smelt -> nickel ingot (steam furnace ok).
- Nickel vein 920,488: baritone goto 921 24 489 from base works (teleport spots there are filled). `mine` garnierite+nickel ores -> 12 raw Ni + 35 garnierite in ~4 min (inventory must have free slots!).
- Block casting mold = hammer + empty mold (4 steel plates + hammer + file). Glass block = alloy smelter glass dust + block mold. Glass dust: gravel->flint->flint dust (mortar), sand->quartz sand (mortar, 1 dur each), 8 quartz + 1 flint dust -> 8 glass dust.
- Coke oven reset: breaking the controller drops its logs INSIDE the hollow (938 67 525); broke brick 938 66 524 to walk in, pickup, re-placed brick + controller (937 67 524 face east). 64 logs = exactly 32000 mB creosote (tank full at end).
- HP boiler water use under load ~70 mB/min (2874 -> 817 in ~30 min).
- Baritone mining can swap hotbar items (pickaxe moved to main inventory) — re-check hotbar after mining.
- LV sodium battery 80k EU; battery hull needs battery alloy (lead+antimony) -> not viable now.

## s4 ep8 verified
- ACTION BUDGET: ep8 had only ~200 actions (run_info episode_actions_left). CHECK run_info EARLY (every ~40 actions) and write notes with >=30 left.
- use_block on tin CABLE faces is refused ("far side"/"not visible") from every spot tried. place_block into a cell picks a SOLID neighbour (never the cable). Cable side connections PERSIST after the machine there is broken: a new machine placed in that cell (any face) gets power. Powered cells now: 944 63 536 (centrifuge), 944 64 537 (bender), 945 63 537 (CR), 944 63 538 (assembler). NOT powered: 943 63 536, 943 62 537.
- Breaking a GT machine resets its ghost circuit.
- HP boiler: 1 charcoal = 8 min; power died because all boiler fuel was gone. Feed 3 charcoal each per visit. Water use ~70 mB/min.
- HP#3 (943 62 538) now opens only from 943.5 62 541.3 (walk_to from 943 62 540) face SOUTH - head UNDERWATER there (~15 s air): be quick, 6 clicks max, then teleport away.
- Centrifuge: resin 400 t (20 s), 5 EU/t; output 3 raw rubber dust + 100 mB glue each. Input slot index 37 (36 rejects resin).
- Wire cutter (iron) = 3 iron plates + 2 iron rods + iron screw (file + 2 bolts; bolt = saw + rod -> 2) + file + hammer + screwdriver. Iron rod = file + iron ingot (hand).
- Resistor (assembler) = charcoal dust + 4 fine Cu wire + 100 mB glue -> 2 (6 EU/t). Fine Cu wire: wiremill Cu ingot circ 3 -> 8.

## s4 ep9 verified
- Pump hatch auto-outputs water to its FRONT face; set front with sneak+wrench click on the wanted face. Primitive pump fills 16000 mB in ~1 min.
- HP liquid boiler: creosote 250 mB / 3600 t (fuel tank = click_tank 2). Water tank 0.
- A machine output slot holding another item silently blocks recipes (alloy smelter had a glass tube; assembler a Cu cable). Check outputs first when "stuck".
- LP steam alloy smelter glass block needs more steam than 1 HP boiler supplies: mallet-pause it until its tank is 16000, then unpause.
- `machine`/use_block visibility is picky: shift position by a few tenths (walk_to within 0.2) if "not in sight".
- Episode action budget ~300 incl. every call; this episode ended at ~20 active min.

## s4 ep10 verified (PLANT MECHANICS - key)
- PIPES MERGE: pipe P4 placed (sneak use_block) against the boiler TOP face connected to the boiler AND to old pipe P3 whose south side was open from an earlier (broken) P4 -> water flowed hatch->P1..P4->boiler (1600 mB in 5 s). So: a new pipe/cable connects to the clicked block + neighbours with sides already open toward it. Open sides persist after breaking.
- SNEAK + WRENCH on a VISIBLE machine face sets FRONT (boiler front up via top face). Liquid boiler placed by clicking ground got a horizontal front (south) -> fix with wrench.
- Pump water route now: hatch 921 68 519 (front up) -> small wood pipes 921 69 519 -> 922 69 519 -> 922 69 520 -> 922 69 521 -> HP LIQUID BOILER 922 68 521 (front UP). Stand 922.5 68 522.7 to see its top face / machine it.
- Clicking pipe faces works from open spots (use_block face south of 922 69 519 from 922.5 68 521.6).
- BARITONE MINE moved my pickaxe from hotbar 8 to main inv (put cobble in hotbar 8) -> mined NOTHING for 200 s. Fix: `set allowInventory false` (resets each session? re-set) + pickaxe in HOTBAR 0. Copper vein 865 -28 528 gave 25 raw iron, 72 chalcopyrite, 28 raw Cu, 22 pyrite in ~3 min (pick wear ~170 dur).
- Base HP solid boilers ran dry/cold while I was away -> LV machines stalled mid-recipe (inputs lost). Don't rely on base charcoal boilers.
- Coke oven hatch = chest + coke oven bricks block + wood drum (4 planks + 2 long iron rods, assembler circ 2). Likely auto-pushes fluids/items out its front (unverified). Bronze quadruple fluid pipe = 4 small bronze pipes (1 bronze plate each), 4 channels, 40 mB/t.
- Assembler resistor recipe needs no circuit (charcoal dust + 4 fine Cu wire + 100 glue -> 2). Fine Cu wire by hand: cutter + Cu foil (craft times N). Bender circ 10: 1 Cu ingot -> 4 foil (63 t).
- Throwing from PBF output with mode throw sometimes moved ash to my inventory instead; trash_item it.
- Magnetic STEEL rod = polarizer only. For LV motors use iron variant: 2 tin cables + 4 Cu wire + 2 IRON rods + magnetic IRON rod (iron rod + 4 redstone at table). Made 6 steel rods (ep10) - use for steel bolts/screws.
- ep10 end: new steel pickaxe 511 held; old one ~100 dur.

## s4 ep11 verified
- HP liquid boiler front UP: NO steam out of the front/top (wood pipe on top survived, water still flows). Steam goes sideways into an adjacent turbine (T1 got 10000+ mB at once).
- LV machines whose FRONT faces the cable still receive power (assembler/wiremill front toward cable: inputVoltage 32).
- Placing a GT machine by clicking a neighbour's side: front = toward the player's horizontal side OR toward the clicked block (B2 got front WEST facing turbine). Always check `machine` and fix with sneak+wrench on the wanted face (top face needs eye above it: stand on a machine/1-block step).
- Glue: click_tank with a STACK of empty buckets fills one bucket per click into inventory (1000 mB each; <1000 left can't be taken). Glue bucket pours into assembler tank.
- Wood pipe joining: wrench right-click on a pipe's side face opens that side (costs 1 wrench dur); then place the next pipe against a machine/any block next to it -> it links. use_block with a pipe item on another pipe's face can FAIL (thin hitbox); place_block with sneak on the machine below works.
- Iron nugget -> WI ingot needs the 3x3 table (9 nuggets). Bucket = 3 iron plates at table.
- Turbine/machines at base could only be broken after removing neighbours (need a visible face).

## s4 ep12 verified
- New cable placed with place_block sneak=true against a boiler face (neighbour of old cable C1 whose side was open) -> it joined C1's network; machines then placed by use_block sneak on the new cable's side faces got power.
- Assembler has ONE fluid tank: to switch glue->rubber, break + re-place it (fluid lost, items drop, power link persists).
- Coke oven stops at 32000 mB creosote: drain buckets every visit (stack of empty buckets + click_tank fills one per click).
- Wiremill loses its ghost circuit when broken: set_circuit again.
- Parallel click_slot/click_tank bursts sometimes report stale slotNow; verify with screen.
- ~300 actions per episode: this one ran out at ~min 272 after ~270 calls. Check run_info every ~60 actions.

## s4 ep13 verified
- Steam machines placed directly beside a liquid boiler get steam at once (LP steam furnace next to B2: 16000 mB immediately).
- Bender input slot = 37 (36 rejects). Iron rod by hand costs 4 file durability each. 4 tin bolts -> 2 tin screws (screw needs 2 bolts?).
- `mine` log trips spam saplings/sticks -> inventory fills -> wait_idle interrupts each time. Free 4+ slots first.
- Furnace screen: player main invSlot k = slot k-6, hotbar n = slot 30+n. Alloy smelter (LP) screen: machine slots 0,1 in, 2 out; player main k = slot k-6.
- HP steam liquid boiler burns ~100 mB creosote/min each while T1 loaded.
- EBF: GTCEu multiblock with >=2 energy hatches of the highest tier gets tier+1 max voltage (2 LV hatches -> MV 128 V), so Al (120 EU/t) is allowed.

## s4 ep14 verified
- Bender "waiting (missing input, power or output space)" with low stored EU was just a leftover different item (tin plate) in output slot 39. Check outputs first.
- Steam machines beside a boiler steal its steam: T1 had only 84 mB when steam furnace was beside B2. Keep steam machines away from turbine boilers.
- `sel cleararea` through a depleted vein: 210 blocks -> 15 ores, ~200 pick durability (1 per block). Only worth it in dense vein cores. Dark tunnels: `mine` gets stuck ("unable to find path").
- Placing a cable against a turbine needs sneak=true (else opens the turbine). Machine placed by use_block on the block BELOW (face up) while standing south -> front SOUTH. HP solid boiler placed sneak against a turbine's north face from the north -> front DOWN.
- Coke oven bucket fill with FULL inventory drops the filled buckets on the ground: free slots first.
- Ore map: breaking ores (baritone or break_block) did NOT add markers.
- Quest "Invar" 76F61E499780C30B: hold 3 invar ingots -> Invar Mining Hammer. "We Need More Steel!" (2nd PBF + 52 firebricks + 32 steel) -> 64 coke.

## s4 ep15 verified
- DARKNESS was why `mine` found nothing in old tunnels: place torches (place_nearby) -> scan/mine see 10-16 blocks. Magnetite tunnels 920,515-545 gave 119 raw in 10 min. Torches = stick + charcoal (x4).
- Bender left-over plate gets bent into foil when you remove the stack -> blocks output: clear output AFTER removing inputs, then check `machine`.
- LP steam alloy smelter makes invar fast (45 invar in ~10 min) on B1 steam.
- Invar rod: table, file + ingot (x1). Invar frame: 8 rods + wrench -> 2 (table).
- `mine N` stops at "Have N valid items" (counts inventory total): use large N.
- Episode ended after ~300 actions at ~38 active min again: plan ~6 big jobs per episode.

## s4 ep16 verified
- NEVER break a machine with a FULL inventory: the drop can vanish/not be pickable (lost the CR). Free 2+ slots first.
- Episode = ~300 actions but only ~12 active minutes: active time is NOT the constraint; actions are.
- Wiremill/bender input slot 37 (36 rejects). Resistors: assembler 4 runs = 32 s with glue.
- Placing a machine into a cell with a dropped item inside: item gets stuck (unpickable) until the block is broken again.
- Glass dust (hand, 2x2) = quartz sand dust + TINY flint dust. Glass block (hammer) -> glass dust too.

## s4 ep17 verified
- SULFUR: centrifuge 10 redstone -> 5 pyrite dust (+Si, ruby, 3000 mB mercury; tanks 32000). Electrolyzer pyrite dust -> 2 S (30 EU/t). Chalcopyrite electrolysis = 60 EU/t (too high for LV).
- POWER IS ~30 EU/t MAX (T1 fed by B1+B2). Two 30 EU/t machines at once -> both stall and INPUTS ARE LOST (lost 6 of 10 pyrite). Run ONE machine at a time; mallet-pause others (mallet on coke oven also pauses it - select pickaxe first!).
- A new machine placed beside B1 soaks up to 32000 mB steam into its input tank (electrolyzer) -> turbine starves until full.
- Machine re-placed in the wiremill cell 925 68 522 got NO power (cable link not kept this time). The bender cell 922 68 522 (beside C1) did work.
- Rubber plate = alloy smelter 2 rubber ingots + plate mold (no bender recipe). Rubber ring = knife + rubber plate. Pump: tin screw + tin rotor (4 tin plates + screw + ring + hammer/file/screwdriver) + 2 rubber rings + bronze pipe + motor + tin cable + wrench + screwdriver.
- Episode had only ~270 actions: check run_info every ~50 actions.

## s4 ep18 verified
- Molten TIN ALLOY can be taken from the extractor out tank with an empty bucket (click_slot bucket, click_tank 0) -> gtceu:tin_alloy_bucket (1000 mB). Extractor: tin alloy ingot -> 144 mB, 87 t.
- Cassiterite SAND smelts to 2 tin each (7 smelts -> 14 tin).
- Alloy smelter: 1 iron (ingot or dust) + 1 tin -> 2 tin alloy.
- Glass: 1 gravel -> flint (mortar) -> flint dust (mortar) + 8 quartz sand (table) -> 8 glass dust -> LP alloy smelter + BLOCK mold -> 8 glass (~12 s each). Empty mold = table (steel plates + hammer + file), block mold = empty mold + hammer.
- Placing a machine on a cable: stand ON TOP of an adjacent machine for line of sight, use_block sneak=true on the cable's top face with the machine in hand -> placed above and powered.
- Screwdriver converts ULV/LV output bus <-> input bus (hand craft): build 2 of the same.
- ULV hull needs 9 WI plates + 2 RA cables + 2 wood plates: LV hull (steel) is cheaper for us.
- Furnace screen: player hotbar n = slot 30+n, main k = slot k-6. Furnace 926 68 525 opens with face WEST from S.

## s4 ep19 verified
- Assembler break+re-place (sneak place_block against furnace) kept power & flushed glue tank. CuNi coil = 8 dw + 8 bronze foil + 144 tin alloy, no circuit, 10 s.
- Bender placed ON TOP of C1 cable (standing on centrifuge top, use_block sneak face up on cable) -> powered. Bronze ingot circ 10 -> 4 foil.
- Two machines on the same small grid: the first one hogs power, the other waits (extractor at 0 EU while bender ran) - no loss seen this time.
- Baritone `mine` needs full ids (minecraft:birch_log, gtceu:rubber_log). It hand-mined logs with the axe in main inventory: PUT THE TOOL IN HOTBAR. Axe (84 dur) broke during a 200-log trip.
- LV hull = LV casing (8 steel plates) + steel plate + 2 WI plates + 2 tin cables. Maintenance hatch = assembler LV hull circ 8 (30 EU/t). Muffler = hull + motor + bronze pipe + tin rotor. ULV bus = ULV hull + CHEST + 288 glue circ 1 (7 EU/t); LV bus = LV hull + wood crate + 576 glue. Steel axe = 2 steel plates + steel ingot + 2 sticks + hammer + file.
- PBF: iron + 2 charcoal -> steel 1800 t; WI + 2 charcoal 800 t; iron + 1 COKE DUST 1500 t.
- Large boiler burns a creosote bucket in 80 t: useless. HP liquid boiler is the creosote user.
- !!! FURNACE DOES NOT MAKE CHARCOAL FROM LOGS in this pack (recipe removed). Charcoal only: coke oven (1 log -> 1 charcoal + 250 mB creosote, 900 t) or PYROLYSE OVEN (LV multiblock, circ 1: 16 logs -> 20 charcoal + 4000 creosote, 64 EU/t, 640 t). => steel rate is capped by coke ovens: BUILD MORE COKE OVENS (26 coke oven bricks each) or a pyrolyse oven later. Logs themselves are fine furnace fuel.

## s4 ep20 verified
- Raw redstone SMELTS to 5 redstone (furnace). Glass block + hammer (2x2) -> glass dust. Vacuum tube assembler circ 1: glass tube + bolt + 2 Cu wire -> 2 (fluid in tank doesn't block it).
- Muffler = LV hull + LV motor + bronze normal pipe (3 bronze plates + wrench + hammer) + tin rotor (4 tin plates + tin screw + tin ring + hammer/file/screwdriver). Maintenance = assembler LV hull circ 8 (5 s).
- ULV hull = ULV casing + WI plate + 2 RA cables + 2 wood plates. ULV input bus = assembler ULV hull + chest + 288 glue circ 1.
- Old base (943-948, 532-538) is flooded: walking there drowns you in seconds; items dropped there are lost. Use teleport visited 945 62 537 only for chest4 (open face SOUTH), then leave.
- Broken furnace drop sometimes lands inside a cell; it got picked up later anyway.
- Episode had ~300 actions; ~12 active min.

## s4 ep21 verified
- !!! GT MACHINE PLACEMENT FACING: front = OPPOSITE of my current facing (yaw from last walk/look; place_block does NOT re-aim yaw). Eye >2 above block & within 2 horiz -> DOWN?/UP; eye below block y -> DOWN. RECIPE: `look <dir opposite of wanted front>` then place_block. (look south -> front north worked for energy hatch.)
- LV energy hatch buffer 1024 EU (not 4096). Energy hatch input = front face (assumed).
- EBF pattern: bottom 3x3 = controller (north-centre) + any mix of buses/hatches/heatproof; top centre = muffler; maintenance anywhere in top/bottom ring.
