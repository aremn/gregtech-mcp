# LESSONS (this run; KB has older ones — read knowledge_read mistakes/tools-arena)
- 300 actions per episode this run (run_info). Batch work, write notes by ~action 200.
- Sulfur (needed for rubber -> all cables -> LV) exists only in the Nether (quest book confirms). Steel pickaxe has diamond mining level -> can mine obsidian.
- Quest rewards that cut LV cost: Rubbering up (8 rubber sheets), Electronics #4 (+1 circuit +1 LV hull), Sticky Resin 32 held (24 redstone), Steam Compressor (wrought iron block).

- (ep1) Baritone `mine` at legitMine -25 travelled 300+ blocks through caves in minutes; found a big chalcopyrite/copper/iron/pyrite vein. Iron pick in main inv gets used; one iron pick vanished (broke) after ~150 blocks of digging up/down.
- (ep1) Baritone often "stuck" (0 movement) mining in cramped spots next to furnaces/tables; also long vertical gotos stop midway -> use 30-50 block steps. `surface` said "No higher location found" under a river.
- (ep1) place_nearby fails in 1-wide tunnels; break 1 block and use_block on its floor 'up' face instead.
- (ep1) Actions burn fast: ~260 actions in 40 min. Batch crafts in one parallel call. craft into full inventory fails -> keep 3 free slots; furnace input slot works as a junk bin.
- (ep1) select_hotbar the right slot before place_nearby (placed planks/sand by mistake twice). New crafted items go to first free slot (hotbar first).

- (ep1) Base table -249,64,252 is boxed: east=chest, south=furnace -> open it from NORTH or WEST face (stand at -249.5,63,250.5 or -250.5,63,252.5), or place a new table.

- (ep2) !!! `mine <logs>` with legitMineYLevel -25 dug down and ran 520 blocks away. Set legitMineYLevel 70 before mining logs/sand, and never `mine` right next to the cramped base (gets stuck).
- (ep2) World/furnace time only advances while tools run: waiting for furnaces costs actions. Give Baritone useful long jobs while smelting; split input over many furnaces.
- (ep2) quick_move of a HOTBAR stack in a furnace screen moves it to main inventory, not into the furnace. Pick up + click slot 0 instead.
- (ep2) Mortar: 2 durability per grind. Bronze plate = hammer + 2 ingots. Small bronze pipe = wrench+plate+hammer. Brick = smelt clay ball; bricks block = 4 brick (2x2).
- (ep2) NO furnace recipe sand->glass in this pack (glass only via alloy smelter glass dust + block mold, etc). Steam furnace idles on sand; cobble works.
- (ep2) Steam furnace slot map: machine in=0, out=1; inv n -> n-7, hotbar k -> 29+k. Boiler: inv 9-35 -> 0-26, hotbar k -> 27+k, fuel 36, water tank 0.
- (ep2) No steel shortcut: PBF only (compressor recipes need steel nuggets). Compressor: 1 minecraft:mud -> 1 clay BLOCK (30 EU/t, 40 t) - mud from mangrove swamp. Firebricks = 4 gtceu:firebrick (2x2).

- (ep3) THROWN items are re-picked instantly when you then stand/mine nearby -> throwing is NOT disposal. Use a junk chest or place blocks. Full inventory = ore drops lost silently. Check pickaxe durability; carry spare picks (craft iron pick = 3 iron + 2 sticks at a table).
- (ep3) `mine clay` legit at y30 wandered 300-500 blocks per call and gave up ("Unable to find any path") 3 times -> no lush cave nearby. `mine <diamond ids>` at legitMineYLevel -54 found a gtceu diamond/graphite vein after ~3 calls (~10 min). GT diamond ore drops gtceu:raw_diamond; smelt -> diamond.
- (ep3) Macerator route cuts clay need 4x: clay ball -> 1 clay dust, brick -> 1 brick dust (vs 4 balls each with mortar). Steam Macerator quest 1C50A758A1DE25CB -> 32 clay dust.

- (ep3) CLAY: surface `explore` + `scan filter clay radius 24` every 60 s found river clay disks (1.20 rivers have them, y60-61 under 1-2 water). Baritone `mine clay` won't mine underwater clay. Manual: goto a y63 spot over water (Baritone bridges), break_block within reach, drops float -> goto surface y62 + `move jump` to collect. ~2 blocks/3 actions. Got 76 balls in ~15 min.
- (ep3) Baritone gotos into water: it dives and you drown (air 0, took damage). Always `move jump 1-2s` right after, and prefer standing on bridge blocks.
- (ep3) Raw redstone smelts to more redstone (50 raw -> 60+). Mortar grinding 48 ingots broke a 95-dur mortar.

- (ep4) quick_move from a GT machine OUTPUT slot does nothing: click (pickup) it then click an empty inv slot.
- (ep4) Steam machine VENT side (back) must be free air or machine halts (ventBlocked). Standing in the vent = big damage (20->3 HP in seconds).
- (ep4) Steam macerator is fast (10 bricks in <1 min). Machines placed with sneak use_block on boiler side got front=north.
- (ep4) `mine` tin at legitMineYLevel 14: 2 calls, 300+400 blocks travel, found tin/cassiterite vein -386,18,317 (22 raw in ~8 min). Pickaxe drains ~70 dur per trip.
- (ep4) Bronze piston recipe uses iron too (iron piston: 3 planks+4 cobble+iron+redstone -> 1).
- (ep4) Machines/furnaces at base only run while I'm near (chunk loaded). Long mining trips (300 blocks) = zero processing. Plan trips while nothing is queued, or stay <100 blocks.
- (ep4) LP boiler steam is split: steam furnace + macerator fill first, compressor starved (8 s/item when fed). Leave steam furnace EMPTY when compressing; 2nd boiler would help.
- (ep4) Raw coal smelts to 2 coal each. Raw redstone 16 -> ~60 redstone. Macerating raw ore gives 2 crushed but takes 400 ticks (slow).
- (ep4) Actions ran out at 300 around 190 min active: ~55 min per episode. Budget accordingly.

- (ep5) DEEP underwater clay (9 deep) works like this: stand on a bridge block directly above the clay, break that bridge block, step forward to fall in, `move sneak 2.5s` (sinks ~9 blocks), break_block the clay under your feet (~5 s), `move jump 3.5s`. Drops get picked up. NEVER Baritone-goto underwater targets (it drowned me to 2 HP). `move jump` while looking down can sink you -> add forward.
- (ep5) `explore` from base went for x=200 (450 blocks away) -> useless. `mine clay` legit-wandered 175 blocks.
- (ep5) Inventory kept filling (craft fails "inventory full"): dump raw ores/logs into chest -250,63,251 at the start of an episode. The offhand slot (menu 45 in inventory) can hold one stack. Furnace output holding another item (e.g. redstone) blocks smelting -> empty outputs when refilling.
- (ep5) 300 actions went by in ~25 active min this episode (lots of small clicks). Plan about 8 actions per furnace/machine visit.

- (ep6) GT machine/controller FRONT = the direction you LOOK when placing (opposite of vanilla furnace). PBF controller: stand in the hollow center, use_block the floor block's up face north of you -> front north. Verified with `machine`.
- (ep6) LP steam furnace = 400 ticks (20 s) per item; vanilla furnace 10 s -> smelt firebrick in vanilla furnaces. LP boiler burns 1 coal per 19200 ticks (16 min!). Right-click (button 1) on a stack picks up half: fast way to split stacks.

- (ep7) CHEST screen map: chest 0-26, player inv n (9-35) -> menu n+18, hotbar k -> 54+k. (I mis-mapped and stored steel/diamonds.) Check `screen` before quick_move.
- (ep7) PBF did not form because Baritone left a scaffold plank in the hollow center. PBF has NO block recipes: ingot by ingot (wrought 800 t, iron 1800 t, 2 coal each).
- (ep7) Thrown items get re-picked even after `move back` 1.5 s. Store junk in chest -251,64,250 instead. Baritone throwaway now includes tuff/granite/diorite/cobbled_deepslate.
- (ep7) `mine gravel` at legitMine 45 ran 228 blocks (got 8 gravel + flint). Flint = mortar + gravel (2x2).

- (ep7) !!! Baritone uses the BEST pickaxe in the HOTBAR for all digging: it burned a steel pickaxe 511->0 in ~15 min of travel. Keep precious tools (steel pick) in MAIN inventory (Baritone allowInventory=false only uses hotbar) and use them only with manual break_block.
- (ep7) !!! Baritone empties a hotbar WATER BUCKET while descending, even with allowWaterBucketFall false. Keep the water bucket in main inventory; swap to hotbar (inventory click_slot mode swap) right before pouring.
- (ep7) Pouring water next to a y-55 lava pool (use_item aimed at floor top face next to the lava) made 20 obsidian instantly. `mine obsidian` then FAILED ("unable to find path", wandered 338 blocks) — obsidian under flowing water. Mine obsidian manually with break_block.

- (ep7 END) !!! 6 obsidian broken with the GT STEEL PICKAXE -> NOT ONE obsidian in inventory, even breaking right next to me. Most likely the steel pick CANNOT harvest obsidian in this pack (break_block did not refuse, but no drops). Verify first thing: check `state.lookingAt.harvest.heldCanHarvest` while holding steel pick aimed at obsidian. Fallback: DIAMOND pickaxe (have 2 diamonds; need 1 more: diamond vein -232,-42,640) or cast the portal in place (lava bucket into frame spots + water) with no mining at all.

- (ep8) !!! DIED TWICE IN LAVA at cave ~-234,25,574 (dark cave; scan did not show the lava because unlit). First death during a long Baritone goto (-90,-54,315 -> -232,-42,640), second while blindly `move`-ing to collect drops. NEVER use `move` sideways in dark caves; long gotos through caves are deadly. Respawn = world spawn 63,70,-45 (no bed!). CRAFT A BED / sleep at base to set spawn.
- (ep8) Steel pickaxe CONFIRMED: obsidian breaks with no drop. Need diamond pick.

- (ep8) !!! 3rd DEATH: the obsidian at -84..-90,-55,312..315 was a CRUST over LAVA. Breaking it exposed flowing lava; I `move forward`-ed into it. BEFORE any `move`, call use_item aim / state lookingAt / scan filter lava radius 4 in the direction. Never walk into holes left by broken obsidian.
- (ep8) Inventory FULL = obsidian drops vanish. The ep7 "steel pick doesn't drop obsidian" may actually have been a full inventory! (diamond pick drops worked after freeing slots). Keep 5+ free slots always.
- (ep8) Baritone moved the diamond pick from main inv into hotbar itself (it does use inventory tools). 
- (ep8) Baritone breaking by hand (no pick) is ~1 block/10 s AND the world only runs during tool calls; wait_idle returns early on "stuck" -> alternate `move sneak 10` + wait_idle.

- (ep8) Raw PYRITE smelts 1:1 to IRON INGOT (furnace). `mine` with pyrite ids (gtceu:deepslate_pyrite_ore, gtceu:pyrite_ore, gtceu:tuff_pyrite_ore) at legitMine -25 gave 52 in ~5 min. Store valuables in a chest before long trips.
- (ep8) Long Baritone trips (700 blocks) cost ~4-6 min each; set failureTimeoutMS 60000 made it think long when blocked (primaryTimeoutMS 2000 is fine).

- (ep9) !!! GT STEEL PICKAXE CAN HARVEST OBSIDIAN (lookingAt.harvest.heldCanHarvest=true). Old "no drop" = drops fell into LAVA under the obsidian crust. `mine 10 obsidian` with Baritone at -88,-55,313 worked (got 8-9) then wandered off 150 blocks.
- (ep9) CAST obsidian safely: empty bucket use_item on lava source -> lava bucket; pour lava on dry ground, pour water next to it -> obsidian; pick water back up; break with steel pick. Bucket use_item aimed AT a fluid passes; aim at a solid block top face.
- (ep9) `mine <diamond>` legit mining RUNS AWAY from the start point (GoalRunAwayFromMaintainY) even when standing in a known vein; burned a whole iron pick (250) + 160 steel-pick durability in ~10 min, 0 diamonds. Don't.
- (ep9) Plate = hammer + 2 ingots (verified). Bucket = 3 iron plates. Iron mortar = 2 iron + 5 stone. Flint = mortar + gravel.

- (ep10) SULFUR: legitMineYLevel 18 + mine netherrack_sulfur/pyrite/sphalerite ids -> found vein in 90 s (nether 44,20,-25 and 299,21,-43). Raw sulfur smelts to 1 sulfur dust.
- (ep10) GT IRON HAMMER harvests pickaxe blocks (speed 6) = emergency pickaxe when stuck underground without pick. Stone pick breaks in ~5 min of Baritone mining.
- (ep10) JUNK DISPOSAL that works: stand at portal -255,64,255, use_item (empty bucket) aimed at portal -254.5,65.5,257.5 to face it, open inventory, click_slot mode throw button 1 -> items fly into the portal (gone).
- (ep10) Steam macerator: 126 ticks per copper ingot -> dust. Machine slot 0 = input, 1-4 outputs.
- (ep10) mine iron at legitMine -25 from tin vein ran 640+ blocks, came back with 63 pyrite in ~15 min but burned iron+stone pick.

- (ep11) Baritone `mine 8 stone` never completes (stone drops cobble); and with cobblestone in acceptableThrowawayItems it places the cobble as scaffold -> 0 kept. Get cobble from chest -250,63,251 instead.
- (ep11) GT boiler found DRY (noWater) at 500 C: do NOT add water (explosion). Break it with pickaxe (drops itself + fuel), re-place, add water FIRST then coal.
- (ep11) Hand-crafted piston consumed a STEEL ingot (pack recipe) and gave 2 pistons.
- (ep11) Rubber forest: `mine 40 gtceu:rubber_log` from 80,-60 went to ~153..166,-230..-277 (many rubber trees): 51 logs + 42 resin in ~6 min.
- (ep11) Offhand slot (inventory menu 45) holds a stack - use it when inventory is full. Full inventory = sugar cane drop lost.
- (ep11) Empty mold = 4 steel plates (8 steel) + hammer + file; plate/ball casting mold = empty mold + hammer. Alloy smelter bronze: 3 Cu + 1 tin -> 4 bronze (400 t).

- (ep12) !!! LP BOILERS PUSH STEAM ONLY UPWARD (top face). Machines beside a boiler get NOTHING (earlier "full" tanks were leftovers). Put each steam machine ON TOP of a boiler. Now: alloy smelter on boiler#1 top (-246,64,251, front east, open north face from -245,63,249/250), extractor on boiler#2 top (-244,64,251, front north).
- (ep12) Boiler water drains fast when working (boiler#1 2000->60). Refill: 2 buckets in hotbar 4, use_item aim -244.5,62.8,247.5 from -245,63,249/250; boiler screen: hotbar k -> slot 27+k, click_slot bucket, click_tank 0.
- (ep12) Bronze without alloy smelter: 2x2 craft 3 Cu dust + 1 tin dust -> 3 bronze dust, smelt in vanilla furnace. Tin dust = mortar + tin ingot.
- (ep12) Paper needs gtceu:wood_mallet (6 planks + stick) + 3 paper dust + water bucket -> 2 paper. Wood plate = compressor on wood dust (macerator planks->wood dust).
- (ep12) Steam machine placed with sneak use_block: FRONT faces toward the player (like vanilla furnace), vent opposite.

- (ep13) GT pipes: placing a pipe connects only to the block clicked. Connect pipe-to-pipe: hold wrench, use_block on the pipe's face toward the neighbour (must stand on that side). Boilers push steam up into a connected pipe.
- (ep13) Steam machine stalled recipe: progress DECAYS when steam runs short (58->3). Full 16000 bank + 2 boilers runs 16 EU/t glass tubes fine.
- (ep13) Full inventory: a filled water bucket drops on the ground (lost one). Keep 2+ free slots. Macerator input slot works as junk bin.
- (ep13) Circuit crafted != M2. Try LV hull / LV machine next.
- (ep13) !!! Right-clicking the PBF controller while HOLDING THE WRENCH froze it (status "working", progress stuck at 469 for ages). Fix: break controller with pickaxe (drops controller+contents; pick up by walking to the hole), re-place it from OUTSIDE north of it (stand -253,64,244, use_block floor -254,64,245 face up) -> front north, formed, runs again. Never open machines with the wrench in hand; select an empty/ingot hotbar slot first.

- (ep14) GT hand tools lose 2 durability per craft (hammer 39 -> ~18 crafts). Iron wire cutter broke mid-batch. Plates/rods/bolts/screws need a 3x3 table. Bronze wire cutter = 3 bronze plates + 2 bronze rods + bronze screw + file/hammer/screwdriver.
- (ep14) Rubber-free LV machine: lv_battery_buffer_4x = hull + chest + 4 tin quadruple wires (quad = 4 single tin wires, 2x2). Raw cassiterite smelts to 2 tin ingots. Alloy smelter 3 Cu + 1 Sn ingot -> 4 bronze.
- (ep14) The episode can end on TIME well before 300 actions (ended at ~110 actions). Write notes early.

- (ep24) !!! Mining ore with the GT HAMMER (hotbar, Baritone `mine`) drops CRUSHED ORE; crushed ore smelts 1:1 into ingots. 3 min at the old mine -> 73 crushed chalcopyrite. The hammer loses durability fast (249 -> 34 over the trip). Bronze hammer = 6 bronze + stick.
- (ep24) An episode can end after only ~15 active min / ~90 actions. Write the plan early. Rubber ingot = alloy smelter 3 raw rubber dust + 1 sulfur dust. Magnetic iron rod = iron rod + 4 redstone. Iron rod = file + ingot. Tin ring = hammer + rod, screw = file + 2 bolts, bolt = saw + rod.
