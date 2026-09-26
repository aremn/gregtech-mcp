# LESSONS (verified this run; see also knowledge base)
- Planning (recipe viewer): PBF center column is "air/anything"; controller front faces north in preview = outward side.
- Steam extractor = lp_steam_extractor (6 small pipes + piston + bronze machine casing + glass). resin -> 3 raw rubber dust.
- mud_to_clay compressor recipe exists (1 mud -> 1 clay block, 30 EU/t, 40 t).
- Steel plate by hand = hammer + 2 steel ingots. Wrought iron nugget = smelt iron nugget.
- Cheapest LV machine found: lv_electric_furnace (others need motors/pistons/pumps).
- ep1: `mine <logs>` with unseen targets at legitMineYLevel 70 runs ~250 blocks/min on the surface; it found trees after ~1300 blocks. Dead bushes (desert) drop sticks: `mine dead_bush` gave 69 sticks.
- Quests Charcoal? and Iron,Iron,Iron claimable without prior chain order issues (Beginning needed before Iron).
- Raw coal is NOT furnace fuel; smelts to 2 coal. Planks/logs work as fuel. quick_move coal/logs in furnace goes to fuel slot.
- `move sneak 10s` works as a sleep (200 ticks) for waiting on furnaces.
- Throwaway list must include granite/sandstone etc or Baritone gets stuck digging up (`surface` stuck).
- Thrown items get re-picked: use junk chest.
- ep1: episode = ~300 actions; ~68 active min used. Sneak `move` 10s = wait. use_block may "pass" right after sneak; retry.
- Mortar crafts: craft gtceu:copper_dust times=27 works in 1 action; 3 Cu dust + 1 Sn dust -> 3 bronze dust (27 Cu + 9 Sn -> 27 bronze dust).
- Iron plates: craft gtceu:iron_plate (hammer + 2 ingots). Bucket = 3 plates (+hammer) crafted fine.

- ep2: mining GT ores at y-25 floods inventory with deepslate_dust (60+/trip). Thrown items are re-picked instantly if you stand still: throw then `move back 1.5s`, or better place a junk chest (table 4 planks + chest 8 planks) - done at 1310 -22 -426.
- ep2: Baritone `mine` stuck (stuck:true) at a vein = inventory full. 
- ep2: LP steam furnace placed on the boiler's side (west) got steam fine; boiler water tank = click_tank 0 in boiler screen (slot 33 = hotbar6 bucket in modular UI; boiler fuel slot 36).
- ep2: craft at table: iron_plate needs hammer (2 ingots->1). bucket = 3 iron plates.
- !!! ep2: LP steam furnace placed on boiler's WEST side got front=west, VENT=east INTO the boiler -> ventBlocked:true, machine stops after 1 item. Place steam machines so the vent (back, opposite of front) faces AIR: e.g. on TOP of the boiler, or beside it while looking PARALLEL to the boiler side. Check `machine` ventBlocked right after placing.
- !!! ep2: wrench break_block on the LP steam furnace -> "broken" but NO item dropped (machine lost, 24 bronze wasted). Do NOT break/move GT machines; place them right the first time.
- ep2: filling several buckets with a full inventory: the filled buckets vanished (dropped somewhere). Keep free slots before bucket runs.
- ep3: VERIFIED mud_to_clay runs in LP steam compressor: 80 ticks/mud, but ~2.5-3.8 B steam per mud (15 B stored steam = ~4 mud). Steam is the bottleneck -> 2 boilers feeding the compressor.
- ep3: Clay block broken by hand/pick drops 4 clay balls (vanilla) -> no extractor needed for bricks. Idea: Baritone `sel 1/sel 2/sel fill minecraft:clay` then `mine clay` to convert many blocks.
- ep3: Baritone `mine furnace` refuses protected blocks and RUNS AWAY (went 138 blocks underground). Don't.
- ep3: long legitMine tunnelling (620 blocks) broke BOTH iron picks (81+136 dur). Carry spare picks and check durability.
- ep3: Boiler steam is pushed into the adjacent compressor's own 16 B tank (boiler showed empty afterwards).
- ep3: Mangrove swamp mud: `mine 200 minecraft:mud` at legitMineYLevel 63 got 64 mud in ~6 min (slow, but works; inventory full stops it).
- ep3: modular UI (boiler) menu: player inv 9-35 = 0-26, hotbar 0-8 = 27-35, boiler fuel slot 36. Compressor UI: 0 in, 1 out, player 9-35 = 2-28, hotbar = 29-37.

- !!! ep4 STEAM DEADLOCK SOLVED: GT recipe inputs are consumed at recipe START; mud_to_clay needs 60 mB steam PER TICK (2 mB/EU). 2 LP boilers give only ~12 mB/t (6 each), so once the tank is < 60 the recipe fails, progress resets, and every new 60 mB is eaten -> tank never refills (looked like "steam not arriving"). FIX: wood soft mallet (6 planks + stick) right-click = pause ("suspended"); boilers refill the 16 B tank in ~70 s (compressor tank + boiler tanks buffer). Resume with mallet -> ~4 mud per full 16 B. Careful: right-clicking the machine with the mallet in hand toggles it (switch to pickaxe to open GUI).
- ep4: GLASS CANNOT be furnace-smelted in this pack (only alloy smelter+block mold, arc furnace...). Steam extractor (needs glass) is blocked. Sand quick_move into furnace does nothing.
- ep4: Baritone `sel 1 x y z`, `sel 2 x y z`, `sel fill minecraft:clay`, then `sel cleararea` places and breaks clay blocks -> clay balls drop; walk over (goto) to pick up. Cheap way to make balls from clay blocks.
- ep4: LP boiler water use ~115 mB/min each -> 2 buckets per boiler every ~15 min.

- !!! ep5: `mine 48 acacia_log oak_log` next to visible trees still ran away 680 blocks (got only 15 logs). NEVER use `mine <logs>` here. Instead: scan filter log, then break_block logs manually / goto next to them.
- ep5: sel fill on 2-wide area (x1204-1205) got stuck & lost ~5 clay blocks (20 balls). Use the 1-wide x1204 row only.
- ep5: fireclay dust compression (8 mB/t) runs continuously without starving: boilers net +4 mB/t.
- Brick dust = bricks BLOCK (4 bricks) in mortar -> only 1 dust. So 1 fireclay = 1 clay block: 132 fireclay = 132 clay blocks total.
- ep5: diamond hunt at y-54 (legitMine + gotos) ~200 tunnel blocks: zero diamonds, `mine` oscillated "Unable to find any path". Vanilla diamonds seem absent (GT world gen). Steam macerator (2 diamonds) is NOT reachable. Don't retry.
- ep5: returning from deep: goto base straight from below got stuck (0 moved); goto an off-base surface point first (1215 70 -300) worked.
- ep5: active time counts mostly Baritone/wait time; ~300 ACTIONS per episode is the real limit. Plan per action.
- ep5 LOGS THAT WORK: goto near trees, `scan filter log radius 24`, then `mine N acacia_log` with N = held + (<= visible count). Stops cleanly ("Have N valid items"). Got 34 logs in 3 rounds (~8 actions) at acacia grove 1204-1220, -209..-260.
- ep5: pause of only ~3 min -> only 2 clay next cycle (boiler buffers not refilled). Pause >= 6 min.

- !!! ep6 COMPRESSOR OUTPUT TRAP: output slot holds only 1 item type. Leftover clay in output blocks fireclay (and vice versa) -> status "waiting" forever (looked like steam problem). Also a recipe IN PROGRESS when you swap inputs still finishes later and drops its output -> blocks the new item. Always empty output after swaps, re-check ~10 s later.
- ep6: measured: boilers ~16 mB/t total; mud costs ~4.8 B each; full buffer (16 B tank + boiler tanks) => ~7 mud then starve. Cycle: pause (mallet) ~3 min, resume. Mallet loses durability on each toggle.
- ep6: PBF steel also accepts charcoal / charcoal dust / coal dust (2 per iron ingot). Logs -> furnace -> charcoal.
- ep6: boiler coal burns 19200 ticks each (16 min) -> 13 coal lasts hours; water is the limit.
- ep6: water refill batch works in one parallel call: use_item (aim 1206.5 62.9 -320.5) / use_block boiler east / click_slot 33 / click_tank 0 / click_slot 33 / close_screen.
- !!! ep6: the 300-action limit counts EVERY tool call (state, machine, scan, sneak waits too). Ep6 used ~70 calls on water refill + waits. Budget: avoid 10s sneak waits; do Baritone trips during steam refills; check `machine` sparingly.
- ep6: log trip to acacia grove 1205-1228, -206..-216: `mine acacia_log` got stuck; break_block on visible logs + goto to collect worked (14 logs, ~15 calls). Pickaxe loses durability chopping.
- ep6: cycle yield with ~4 min pause: 10 clay. With 1 min pause: 3 clay.

- !!! ep7: LOGS DO NOT SMELT TO CHARCOAL in furnaces here (only coke oven / pyrolyse). Ep6 log->charcoal plan was void. Steel fuel = coal only (7 held) -> need coal ore mining or the 128 coal stored far west (-144 9 50).
- ep7: compressed fireclay = 4 EU/t 80 t (0.64 B steam each) -> cheap; mud (4.8 B) is the only steam bottleneck.
- !!! ep7: LP SOLID BOILER BURNS COAL ONLY (planks, logs ignored -> boiler idle; knowledge steam-age says so too - READ KNOWLEDGE FIRST). Coal budget: 1 coal/boiler/16 min + 2 coal/steel. Coal is THE resource now -> next big job = coal ore mining.
- ep7: planks crafted with saw in inventory eats saw durability.

- ep8: PBF controller placed from NORTH outside (standing 1207 65 -318 looking south, use_block on floor block up face) -> front=north = outward. Correct method: stand outside, place on the block below.
- ep8: compressed fireclay in steam compressor runs ~1 per 20-25 s (not 8 s); furnaces ~10 s per firebrick -> split over 3 furnaces.
- ep8: `mine coal ids` from base (legitMineYLevel 30 or 40) walks to ~1246 40 -499 then "Unable to find any path" -> Baritone chases a remembered unreachable ore. Don't retry from base.
- ep8: quest PBF (40DE888E6025C646) wants 32 firebricks IN INVENTORY (not consumed) -> 128 oak logs. Not worth breaking the PBF.
- ep8: far-west coal stash trip worked: base->-145 50 = 1400 blocks in ~8 min (1 goto). Coal vein there huge: `mine 300 coal ids` got ~140 raw coal in 3.5 min. Iron pick broke; STONE picks (cobble+sticks) mine coal fine.
- ep8: long goto from underground did nothing (0 moved) until I did a short hop first; then `goto X Z` (GoalXZ) worked for 930 blocks through deep tunnels. If 0 moved: short hop, then GoalXZ.
- ep8: inventory full of junk (stone_dust, tuff) -> throw with click_slot mode throw button 1 in inventory screen.
- RECIPES (ep8 looked up): steel_pickaxe = steel plate + 2 steel + file + hammer + 2 sticks (4 steel total). flint_and_steel = small steel gear + flint + small steel spring. small_steel_spring = saw + file + steel rod + WIRE CUTTER. small_steel_gear = 2 steel rods + steel plate + hammer + wire cutter. lp_steam_alloy_smelter = 6 bronze small pipes (in chest!) + 2 furnaces + bronze_brick_casing (5 bronze plates + hammer + 3 bricks BLOCKS). Coke oven brick = alloy smelter sand+clay ball -> 2, or compressed coke clay (3 clay balls + 5 sand + brick wooden form) smelted.
- Milestone M1.5 was credited only once steel ingots were in my INVENTORY (not while sitting in the PBF output).
- iron_wire_cutter = 3 iron plates + 2 iron rods + iron screw + file + hammer + screwdriver (~9 iron). Needed for flint&steel parts and wires. IRON is the next bottleneck (steel for LV ~70 + tools).
- ep8 end: `mine <iron ids>` at legitMineYLevel -25 from base went to a flooded cave at 1210 -40 -371 (sapphire/almandine/green sapphire vein there, NO iron), then "Unable to find any path", nearly drowned. Iron near base unknown -> try old mine area 1305 -25 -425 (had pyrite/iron with chalcopyrite+redstone) via goto first, then `mine`.
- !!! ep8: Baritone `mine` for iron ids ALSO fails from 1309 -22 -424 (walked 83 blocks to 1321 -24 -506 then "Unable to find any path"). Pattern: whenever Baritone has cached (seen-earlier) target ores that are unreachable, `mine` walks toward them and cancels; it never branch-mines. Workarounds to try: (a) `goto` to a fresh far area (>300 blocks from any old sighting) then `mine`; (b) Baritone setting to disable cache use, e.g. `set mineScanDroppedItems false`/`set legitMineIncludeDiagonals`… check `help set` for something like "cachedChunks"/"legitMine" ; (c) explore caves manually with scan + break_block. Coal worked at the far-west site because the ore was VISIBLE right there.

- !!! ep9: `mine` runaway tunnelling (GoalRunAwayFromMaintainY) eats ~1 pick durability per block: 1070 blocks killed a 485-dur steel pick + stone pick. Only 1 ore found. Never run blind `mine` with a valuable pick; carry stone picks (cobble+sticks, free) for it.
- ep9: Baritone `mine` "stuck" next to a known vein again = INVENTORY FULL (junk re-picked). Manual break_block (stone pick works on goethite/limonite/hematite) + walking over drops works. Keep 5+ free slots.
- ep9: throwing junk at base -> re-picked later when passing. Use junk chest 1203 64 -318.
- ep9 quest facts: Blaze/Magma cube drop SULFUR dust (pack loot change). Rubber trees in forest/jungle/swamp. Red alloy dust has NO hand recipe (mixer only) -> red alloy ingot needs alloy smelter (copper+redstone). Glass dust = hammer + glass block, or quartz sand dust + tiny flint dust. Glass tube = alloy smelter glass dust + ball mold. Resin board = wood plate + 2 resin (2x2). Printed board = board + 8 Cu wire. Resistor(x2) = 2 resin + 2 paper + 2 Cu wire + coal dust. Vacuum tube = 2 steel bolts + glass tube + 3 Cu wire. Cu wire = Cu plate + wire cutter.
- !!! ep9 ORE GRID (quest book "Ore Generation"): veins spawn at the CENTER of chunks whose chunk X and chunk Z are both = 1 mod 3 (..,-8,-5,-2,1,4,7,..,70,73,76,79,..,94,97). Block center = chunk*16+8. Usually 2 veins per such chunk: one in the stone layer, one deeper in deepslate. Vein 7 blocks tall (top ore upper 4 layers, bottom ore lower 3, between middle, sporadic anywhere). Near base centers: x in {1128,1176,1224,1272,..}, z in {-264,-312,-360,-408,..}. Verified: iron vein at ~(1128,-352), copper vein ~(1560,-264). Tin = "Cassiterite" vein (raw_tin + raw_cassiterite) or cassiterite sand vein (garnet sand, asbestos, diatomite).
- Idea: dig a vertical shaft at a vein center (goto X -55 Z) so Baritone sees both veins, then `mine` the ids.

- ep10: PROBE METHOD: vertical shaft at a vein center (goto X 55 Z, then goto X 10 Z), then `mine 64 <tin ids>` + baritone_status: goal GoalRunAwayFromMaintainY = nothing seen (stop at once); GoalBlock = a seen ore. A new `goto` overrides a running mine (no stop needed). ~6 calls/probe, ~3 min.
- ep10: stone picks last ~130 blocks; long shafts ate 8 stone picks in one episode. Baritone just stands idle (no message!) when it has NO pickaxe -> check inventory when goto does nothing.
- ep10: thrown junk is re-picked instantly (even while in a screen). In a 1x1 shaft place_nearby fails: break a wall block (force) and place the table into the hole. Carry fewer cobble stacks (they refill anyway).
- ep10: surface rocks exist (gtceu:<metal>_indicator) but none seen at probed centers (scan filter indicator).
- Quest "Ore Generation": veins may be deleted by caves / above ground -> many centers are empty.
- !!! ep10: Baritone only uses a pickaxe that is in the HOTBAR (steel pick in main inventory stayed 511/511 while Baritone stood idle). Keep the pick in hotbar slot 0.
- ep10: probes also negative: 1224/-360, 1176/-408 (13 probes, 0 tin).
- !!! ep10: GT steel pickaxe (511 dur) lasts only ~3 probes (~150-200 blocks per probe incl. travel tunnels) -> ~2 dur/block? Probing costs 4 steel per 3 probes. Stone picks ~1 probe each. Travel on the SURFACE between probes (GoalXZ from the surface) to save durability.
- ep10: center 1032/-216 is under a lake (goto into water -> drowning alert; `move jump 2s` fixed it).

- !!! ep11 BEST ORE-FINDING TRICK: `set legitMineYLevel 72` then `mine 300 gtceu:<x>_indicator ... + ore ids` on the surface. Baritone walks the surface and mines SURFACE ROCKS it sees (drops tiny dust) -> the vein is right below (tin vein at y33-41 under rocks at y68). Found tin after 22 failed shaft probes. Same trick walked into a rubber forest.
- ep11: natural obsidian: `set legitMineYLevel -54` + `mine 10 minecraft:obsidian` found some within 2 min (deep lava/water caves). GT steel pickaxe harvests obsidian (Baritone mines it; manual break_block timed out).
- ep11: portal frame by hand: use_block needs the target face VISIBLE (east face only from x greater than block, up face only from above) -> stand 2 blocks higher (Baritone goto y+2 pillars). Baritone reshuffles hotbar (obsidian slot got swapped for cobbled deepslate) -> check `holding` before each placement. Interior 2x3 is enough. Walk in with `move forward 0.3` + `move sneak 5`.
- ep11: Nether sulfur: `mine gtceu:netherrack_sulfur_ore` at legitMineYLevel 20 from portal -> 88 raw sulfur in ~3 min.
- ep11: quick_move "slotNow" not null = item did NOT move (inventory full). Keep free slots; junk chest.
- ep11: mangrove swamp water with leaves/roots traps Baritone (pathing true, 0 moved). Fix: break leaves around head, `move <dir> jump` 8-10 s to open land, then goto.

- ep12: craft tool needs a FREE inventory slot even when the result would stack; inventory full blocks everything. Throwing while standing still = instant re-pick. Keep 3+ free slots (deposit in chests).
- ep12: boilers silently ran out of COAL between episodes -> steam machines starve. Check boiler fuel/water at the start of each episode. Cold boiler needs minutes to reach >100 C.
- ep12: surface `mine` walk with minecraft:sugar_cane in the list found a big cane patch 900 blocks W (took ~15 min incl. return). It also wore the steel pick to 0 (157 dur) - carry a spare pick.
- ep12: glass (block mold) recipe lost to steam starvation (input consumed, no output). Pause smelter with mallet until steam buffer is full before feeding expensive inputs.
- ep12: the episode action limit (~300) was the binding constraint again; active time used only ~34 min.

- !!! ep14 DIAMONDS: the surface-rock trick works for diamonds: `set legitMineYLevel 72`, `mine 5 gtceu:diamond_indicator gtceu:graphite_indicator <diamond/graphite ore ids>` walked ~2300 blocks WSW (~12 min) to a diamond rock at -1094 63 679; the vein (graphite + sparse diamond) was at y-31..-41. GT diamond ore drops gtceu:raw_diamond. Should have tried this in ep5 instead of blind y-54 tunnels; the macerator (-> wood dust -> wood plate -> circuit board) was the M2 blocker.
- ep14: Baritone `mine` "Have N valid items" counts odd drops (deepslate dust) -> give a big count (200). Inventory full = drops lost / stuck; keep 5+ free slots BEFORE a mining trip.
- ep14: Baritone swaps hotbar tools itself: it moved the stone pick back to hotbar 0 over the steel pick. Throw the weak pick if you want the good one used.
