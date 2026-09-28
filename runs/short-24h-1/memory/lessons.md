# LESSONS (verified; condensed ep16)
## Budget / tools
- EPISODE = ~300 tool calls (each parallel call counts). Use long `wait` (1 action, up to 300 s) to let machines run. Batch screen clicks. Keep 3+ free inventory slots (INVENTORY FULL interrupts; craft may consume inputs and fail).
- baritone_status since=<lastSeq> (since=0 dumps everything). wait_idle returns early on alerts; while mining use `wait 120-240` instead.
- `mine N ids...`: only targets in sight (~10 blocks); stops "no target in sight". Stops at "Have N valid items" -> use big N. In dark tunnels re-issue after moving.
- teleport visited x y z is cheap to exit shafts/water; but it can drop you into your own open shaft (died twice) -> teleport to tunnel spots. home = 943 63 536.
- goto x z near water/beaches ends UNDERWATER -> drowning. Use goto x y z of a dry block; on drowning: baritone_stop + move "jump" 2-3 s.
- Long goto from home can get "stuck" (clutter): step out first (goto 900 650).
- Game can become unreachable mid-episode: keep notes current.
- Furnaces/machines/crops only progress while I'm within ~128 blocks (chunk loaded + player near).
## Seeing / finding
- `scan radius 24 filter sugar` DOES see sugar cane by day (found 1065 63 27 from 22 blocks). Walk river banks in ~45-block hops + scan. Baritone `mine minecraft:sugar_cane` sees only ~10 blocks.
- surface_map '#' = huge mushrooms/buildings/other, not reliable for cane. Map shows only recently seen land. 10 looks/episode.
- Ore veins: grid centers x,z = 8+48k. Shaft probe: goto x y z in ~18-y hops + scan filter ore. Breaking ores does NOT mark ore_map. Vein layers differ by depth (920,536: magnetite y16-34, diamond/graphite y-40..-50; 968,536: copper/chalcopyrite y-44..-60).
- Lava: never open walls blind near lava (died). scan shows "(source)".
## Recipes / mechanics (GTCEu here)
- Paper = wood mallet (6 planks+stick) + 3 paper dust + water bucket (table) -> 2. Paper dust = 3 cane + mortar -> 2 (table). Macerator: book 3, bookshelf 9, enchanted book 3 dust.
- Resistor x2 = 2 resin + 2 paper + 2 Cu wire + coal/charcoal dust. Basic circuit = 2 resistors + steel plate + 2 vacuum tubes + resin printed board + 3 red alloy cables.
- Vacuum tube = 2 steel bolts + glass tube + 3 Cu wire. Glass tube = alloy smelter glass dust + ball mold. Glass dust = hammer + glass block (2x2 inventory craft) or 8 quartz sand dust (sand+mortar) + 1 flint dust at table. Sand does NOT smelt to glass.
- Printed board = resin board (wood plate + 2 resin) + 8 Cu wire. Wood plate = compressor(wood dust); wood dust = macerator(planks).
- Cable = wire + rubber plate. Rubber plate = alloy smelter 2 rubber ingots + plate mold. Rubber ingot = 3 raw rubber dust + 1 sulfur (alloy smelter 200t). Raw rubber = extractor(resin) x3. Sulfur = Nether (vein 200,8 y28-37).
- Red alloy = alloy smelter 1 Cu + 4 redstone. Plate = hammer + 2 ingots (table). Wire = cutter + plate. Double wire = 2 singles.
- LV hull = 2 WI plates + steel plate + 2 tin cables + LV casing (8 steel plates + wrench). MV hull (hand) = 2 WI plates + aluminium plate + 2 Cu cables + MV casing.
- Good (MV) circuit = 2 diodes + steel plate + 3 basic circuits + phenolic printed board + 2 Cu wire. EBF controller = 3 furnaces + 3 basic circuits + heatproof casing + 2 tin cables.
- EBF structure: 3x4x3, input/output bus, input/output hatch, 2 LV energy hatches, 16 cupronickel coils, 9 heatproof casings, maintenance hatch, LV muffler. Aluminium EBF 120 EU/t.
- Tools: iron hammer 6 iron+stick; file, saw, wrench (4 plates+hammer), mortar 2 iron + 5 stone. GT iron axe = 2 iron plates + iron + 2 sticks + hammer + file (fells trees, ~200 logs then breaks). Diamond pick (vanilla) 1561 dur, ~2 dur per deepslate step.
- Durability: hammer 2/plate, cutter 4/wire, file 4/rod, mortar 2/craft. Saw in inventory eats durability when crafting planks (sometimes).
- Bronze dust = 3 Cu dust + 1 Sn dust -> 3 (mortar). M1 set: LP boiler (5 bronze plates + wrench + 2 brick blocks + furnace) + LP steam furnace.
- PBF: iron + 2 charcoal -> steel 90 s; WI faster; WI block + 2 charcoal blocks = 9 steel/360 s. PBF screen: in 0-2, out 3-5; invSlot N-3, hotbar 33+N. Stand 935 63 536, face north.
- Coke oven: log -> charcoal 45 s. Full creosote tank (32000) -> idle: break/replace controller. Screen: in 0, out 1; invSlot N-7, hotbar 29+N.
- Fuel: planks 4x better than logs (1 log -> 4 planks, 1.5 smelts each); charcoal 8 smelts. Furnace does NOT smelt logs to charcoal.
- LP SOLID boiler: coal/charcoal ONLY (logs/planks/creosote bucket NOT accepted/burned). 1 charcoal ~16 min. Water ~1 bucket per 5-10 min of use. Boiler screen: player slots first (invSlot 9 -> 0, hotbar N -> 27+N), fuel slot 36, water click_tank 0. Water before fuel; a dry HOT boiler can explode (break + re-place cold).
- LP machines are steam-starved (boiler output < use). Mallet right-click pauses a machine to let steam buffer; right-click again resumes. Holding mallet when right-clicking any GT machine toggles pause (select pickaxe to open).
- Machine screens: 2-slot GT machine: invSlot N -> N-7; alloy smelter (3 slots): N-6, hotbar 30+N. Furnace: N-6, hotbar 30+N. Chest: N+18, hotbar 54+N. Inventory screen: invSlot N = menu N (9-35), hotbar 36+N.
- LP steam macerator: no byproducts. Clay block -> 4 clay dust. Extractor: resin -> 3 raw rubber.
- M2 counted with just an LV steam turbine on top of an LP boiler (filled its EU buffer).
- Breaking a machine next to water: drop can vanish. Stand on dry ground next to it.
- Creosote: coke oven tank; LP solid boiler rejects it; LIQUID boiler burns it.
- Quests: need items HELD at once (e.g. 32 firebricks, 4 paper). Clear slots before quest_submit (rewards may drop).
- Sugar cane: place with use_block face up on dirt/grass/sand horizontally next to water (same level). Check `holding` first (empty hotbar slot gets filled by picked-up blocks).
- place_nearby = fast sapling planting (puts next to you).
- Mining deepslate veins gives gtceu:deepslate_dust junk -> trash.
- Nether portal: built with baritone sel fill (obsidian from ruined portal). Nether base basalt deltas, portal 101 60 13.

## ep17
- Action budget: each click_slot counts. Prefer `transfer` (bulk move) and fewer screen() calls; check run_info every ~100 actions.
- Cane planted next to the PBF water hole (935-937,534) VANISHED; river bank 946 62 537-539 works. Harvest drops can float away in water.
- Hot dry boiler: break with pickaxe + re-place (cold) is safe; drops fuel into inventory.
- GT iron axe fells whole rubber tree from bottom log (break_block) -> resin (8 from 3 small trees).
- Baritone gets stuck on rubber trees (can't pillar); stand at base and break_block logs within reach.
- Starved LP alloy smelter resets progress; pause with mallet until steam > ~8000.

## ep18
- ACTIVE MINUTES ARE CHEAP (180 actions ~ 11 min). The 300-action episode limit is the real constraint. Use `wait 120-300` freely when machines need time.
- LP alloy smelter BRONZE (3 Cu + 1 Sn, 400 t) drains ~12800 steam per recipe; LP boiler can't keep up -> progress resets. Pause (mallet) until steam ~16000, unpause, it finishes 1 recipe. Consider hand bronze (mortar dust) or more boilers.
- Paper craft (mallet + 3 paper dust + water bucket) CONSUMES the water bucket's water (bucket gone? check) -> 2 paper.
- 1 bronze plate + wrench + hammer -> bronze small pipe. LV machine casing = 8 steel plates + wrench (16 steel by hand).
- Tiny dark ash dust fills PBF output slots: throw it (click_slot mode throw button 1).
- Sapphire quest in LV chapter has a CHECKBOX skip -> 12 green sapphire ore (big shortcut to Al).
- LV motor quest "First of Many Motors" = HOLD 6 LV motors (-> steel block). Unlocks wiremill quest.

## ep19
- POWER MATH: LP solid boiler 6 mB/t (=3 EU/t), HP solid 15 mB/t. EBF Al ingot = 120 EU/t x 884 t = 106k EU -> IMPOSSIBLE on small boilers. Need LARGE BRONZE BOILER (800 mB/t = 400 EU/t): controller = 4 tin cables + 4 basic circuits + bronze firebox casing; structure 3x4x3: 5 firebox casings, 23 steam machine casings, 2 bronze pipe casings, maintenance hatch, muffler, ULV input hatch (water) + input bus (fuel) + output hatch (steam). Feed LV turbines (64 mB/t each -> 32 EU/t).
- Alloy smelter: iron ingot + tin ingot -> 2 tin alloy (16 EU/t, 100 t). Glass = glass dust + block mold (alloy smelter only). Chest1 has 16 glass panes.
- LP smelter bronze: 16000 steam = 2 recipes (8 bronze).
- Boilers do NOT output steam through their FRONT. SNEAK + wrench right-click on a face sets the machine's front to that face (plain wrench click did nothing). HP boiler 943 62 537 now front north (open it from 944 63 536 via hole 943 62 536, face north); HP EXTRACTOR on top (943 63 537, open face north).
- HOME moved to 944 63 536 (old spot 943 63 536 is now a hole).

## ep20
- Raw redstone SMELTS to 5 redstone (furnace). Redstone vein 1064,536: `mine 300 gtceu:deepslate_redstone_ore ...` got 59 raw in ~5 min.
- Steam machine vent/output side: PLAIN wrench right-click on a face sets output+vent side to that face (sneak+wrench = front). Holding wrench when right-clicking furnaces does NOT open them - select pickaxe first.
- Picking up drops at base: machine broken from an adjacent spot is picked up only if within ~1 block horizontally & not below feet; items falling into hole 943 62 536 -> goto 943 62 536 to collect.
- Paper craft consumes the water (bucket returned empty). 2 buckets -> 2 crafts per refill trip.
- LP alloy smelter on LP boiler starved completely; on HP boiler (943 62 537) it runs (rubber ingot 200 t).

## ep21 PROGRAMMED CIRCUIT BLOCKER
- Wiremill/bender/EBF recipes need "programmed circuit N" (ghost circuit slot; wiremill screen slot 40, red alloy input shows in slot 37). Programmed circuit item = 1 basic circuit (2x2), config 0. Sneak+use_block with it on a machine sets the ghost slot to its config (0).
- CANNOT change config with tools: item GUI (use_item) shows 1 slot only (config buttons are widgets, not slots); click_slot left/right/quick_move on ghost slot 40 did NOT make red alloy wire recipe (circuit 1) start (tested ~10 variants, with transfer out/in to force recheck). clone mode not supported.
- => EBF aluminium (needs circuit 1/2) currently impossible -> M3 blocked unless a way to set config appears. Retry idea list: new tools? scroll? Don't waste >10 actions re-testing.
- LV turbine 943 63 538 front now UP; LV WIREMILL placed on top (943 64 538, open face north from home) - powered (2048 EU).
- Alloy smelter: leftover output of a different item BLOCKS the next recipe (take output before switching recipes). Rubber plate = 2 rubber ingots + plate mold. Glass = 1 glass dust + block mold (240 t).
- Hand wires: 2 ingots -> plate (hammer) -> 1 wire (cutter). Gold wire same. Coke oven gave 49 charcoal.
- Inventory fills constantly: keep ~5 free slots; transfer (not hotbar) to chest4 before crafting sessions. trash_item: ALWAYS re-check slot numbers with state right before (lost 64 redstone ep21).

## ep22
- IMPURE DUST: right-click (use_block on a side face) a WATER CAULDRON with the stack -> whole stack becomes clean dust, 1 water level. Cauldron = 7 iron plates + hammer (table). Crushed ore + hammer (2x2) -> impure dust (2 hammer dur each).
- Cauldron: use_block face UP fails ("far side", hollow shape) -> use a SIDE face. Filling: use_block (side face) with water bucket; use_item with bucket places water ABOVE it instead (flooded my home spot).
- place_nearby put the cauldron into the hole 943 62 536 (my HP boiler access) -> place blocks with use_block at a chosen face instead. Baritone `mine 1 minecraft:cauldron` retrieves blocks that break_block can't see.
- LP steam machine with blocked vent (status idle, ventBlocked true): plain wrench click on a free face sets vent there.
- Ghost circuit in electrolyzer (config 0) does not block circuit-free recipes. Green sapphire electrolysis 5 dust -> 2 Al dust + 3000 mB O2, 100 t, runs on turbine buffer.
- Aluminium Dust quest: submit, then submit again to claim.
- CIRCUIT TEST METHOD (cheap): hold programmed circuit (hotbar), use_item -> GUI (1 slot, slot 0); try a new interaction; close; item_info gtceu:programmed_circuit shows "Configuration: N" of MY stack. ep22: click_slot 0 button 0 -> still 0.
- ep22: also right-click (button 1) and quick_move on circuit GUI slot 0 -> config stays 0. All click_slot variants exhausted.

## ep23 (circuit re-check, ~15 actions)
- `craft` refuses in machine screens ("open inventory or crafting table first") -> no JEI-transfer trick for ghost circuit.
- click_slot mode swap on ghost slot 45 -> no change. Tooltip: "Use to open configuration GUI; Shift-Right-Click on a machine sets it to this circuit's value" (value stored in NBT).
- No Al route w/o EBF: Al ingot only from EBF (circuit 1/2), nuggets/blocks, arc-furnace recycling of Al items, fluid solidifier. MV casing = 8 Al plates. => M3 hard-blocked. Cupronickel coil (assembler) needs NO circuit (144mB tin alloy + 8 Cu-Ni double wire + 8 bronze foil) but double wire needs wiremill circuit 2 or 2 hand single wires.
- Tips&Tricks / Ore Gen quests give nothing useful for this.

## ep24
- Baritone `mine` uses only HOTBAR tools: red steel pick in main inv -> mined nothing for 9 min. Keep pickaxe in hotbar 5.
- Copper vein 968,536 around 966 -45 537 exhausted in sight; fresh TUFF ores (tuff_chalcopyrite/iron/pyrite) at 972 -54 545. Include tuff_* ids in mine list.
- ep24 circuit test: `move sneak` + `use_item` do NOT overlap (tools run sequentially) -> circuit GUI opens normally, config stays 0. Programmed circuit now in hotbar 8.

## ep25 (researched ~30 actions; DON'T REPEAT)
- EBF has circuit-FREE Al recipes: ruby/sapphire/green sapphire dust or gem -> 3 Al nuggets (100 EU/t, 400 t). BUT EBF itself is unbuildable: LV ENERGY HATCH needs LV VOLTAGE COIL = assembler ONLY, programmed circuit 1 (no hand recipe). Also coils = assembler only (+ tin alloy fluid from LV extractor). => EBF impossible without circuit config. M3 hard-blocked, confirmed twice.
- MV furnace = 2 good circuits (each 3 basic + 2 diodes + phenolic board(silver wire)); diodes need assembler + GaAs/wafer. Also blocked.
- Extruder (42 EU/t = MV) is the only circuit-free wire route. Cutter: CuNi block -> 9 plates (water, 30 EU/t, no circuit).
- click_slot mode throw (button 0 and 1) on ghost slot 45: slot keeps the circuit, nothing happens. ALL click modes now tested.
- Electrolyzer 943 64 538 has 4 green sapphire dust (needs 5).

## ep26 (don't repeat)
- Extra dead ends checked: liquid aluminium (fluid solidifier input) has NO recipe source; Al dust has no extractor recipe; alloy smelter makes MAGNALIUM ingot from 1 Mg + 2 Al dust (16 EU/t, no circuit) but MV casing/hull need real Al plates. Quests Cupronickel Coils / Battery Buffer / Programmed Circuits give no hatch/coil/circuit. MV quest chapter: only Blue Alloy + Multiple Channel Pipes are available (no help).

## ep28
- NEW TOOL set_circuit(x,y,z,N) sets a machine's ghost programmed circuit (within reach & sight). The ep21-27 blocker is gone. Verify it on the wiremill first.
- Cheapest MV machine = MV POLARIZER (4 Cu double wire + 2 steel rods + 2 Cu single cables + MV hull, NO circuits). Other no-good-circuit MV: rock crusher (MV piston+motor), buffer (not recipe machine). All others need 1-4 good circuits.
- MV hull hand = 2 WI plates + Al plate + 2 Cu single cables + MV casing.
