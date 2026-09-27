# LESSONS (verified this run; KB has older ones)
- Planning (viewer): hand plate = hammer + 2 ingots. Forge hammer 3 ingots -> 2 plates (steam forge hammer needs an anvil; not worth it).
- Rubbering up quest requires "Steam Extractor" quest = HP steam extractor (LP extractor + 5 tin alloy small pipes + steel plate + 2 WI plates) and "S is for Sulfur" (16 sulfur, needs Journey to the Nether = actually go there).
- Malding quest (plate/ball/block molds) requires PBF quest; Glass, at last! requires Malding + Steam Alloy Smelter quests.
- Macerator raw pyrite -> 2 crushed + 14% sulfur; crushed pyrite -> impure dust + 14% sulfur (unverified in steam macerator).
- Glass: no furnace recipe. Glass dust = quartz sand dust (sand + mortar) + tiny flint dust; alloy smelter + block mold -> glass, + ball mold -> glass tube.
- ep1: `mine` with legitMineYLevel 72 (surface rocks) ran 940 blocks in 5 min (-733,732 -> 204,1115). legitMine 20 then dug under a cold ocean at ~220-380, 850-940: flooded aquifer tunnels, nearly drowned 5x (HP 20->6). NEVER mine/goto under oceans. Escape that worked: short diagonal-up GoalBlocks (goto x+6 y+7 z+6 repeatedly); straight-up goto / `surface` fail.
- Furnace screen: quick_move of hotbar stacks DOES go into furnace (coal to fuel, ore to input) in this run.
- Iron mortar has 255 durability here (2 per grind). Mortar: 3 Cu dust + 1 Sn dust -> 3 bronze dust? (6 crafts gave 18 dust from 18 Cu + 6 Sn).
- Thrown items get re-picked if you stand still.
- wait_idle returns at once with stuck=true when Baritone mines slow deepslate; use `wait 240` instead then check state.
- ep2: surface-rock `mine` with indicators silently broke a DIAMOND rock (12 tiny diamond dust) on a 900-block leg and I don't know where. CHECK INVENTORY every wait_idle (~2-3 min) for tiny_<mat>_dust and note position!
- ep2: coal also generates in GRAPHITE veins (quest: graphite vein = raw graphite + raw diamond + coal). Deep y-31..-44.
- Boiler screen: tank 0 = water (click_tank 0 with water bucket), tank 1 = steam. Fuel slot = menu 36.
- LP alloy smelter screen: machine slots 0,1 in, 2 out; player slots after (hotbar = last 9).
- Swimming at ocean edge = drowning alerts; fill bucket from shallow edge with use_item aimed at the water block, then goto land.

- ep3: DIED at base at night (~160 min) standing next to machines: likely skeleton arrows or macerator steam vent (vent north at head height). Lost saw, file, 32 clay dust, 15 tin, 16 Cu. Keep vents pointed UP (wrench, non-sneak click on top face sets vent/output side; SNEAK+wrench on a face sets FRONT). At night: stay in enclosed spot / check health each action.
- LP boiler feeds steam ONLY to the block on top (not sides). One machine per boiler; swap machines as needed (pickaxe-break drops machine with contents? take items out first).
- LP alloy smelter on 1 LP boiler never finishes bronze (stuck 1/400): needs mallet pause to fill 16000 steam, then resume.
- Macerator: raw chalcopyrite -> 2 crushed, 800 ticks (40 s!) on LP steam. Clay ball/brick -> dust 15 ticks (fast).
- Raw redstone smelts to 5 redstone.
- Lush cave under base: -620 -16 207 .. -664 -9 240 (legitMine -20 + `mine minecraft:clay ...`): 256 clay balls in ~5 min.

- ep4: `mine N ...` stops at once if Baritone counts N "valid items" already held (it counted 128 deepslate dust!). Use big N (2000).
- ep4: surface-rock run (legitMine 72) with tin/cassiterite indicator + ore ids found CASSITERITE SAND vein at -905 57 1195 in ~8 min; raw_cassiterite_sand smelts 1 -> 2 tin.
- Thrown items (click_slot throw / -999) get re-picked within seconds when standing still. To free slots: place blocks (place_nearby) or store in chest; throw only right before a craft call.
- Craft tool needs a free inventory slot for the result even if ingredients would free one.
- Pickaxe-broken GT machine drops as item (can fall off the boiler; walk around to pick it up).
- Machines open from any face (front doesn't matter for use_block). Sneak+use_block on boiler top face places machine on top; front faces the player.
- Saw in inventory is used by planks crafting (log -> 4 planks? uses saw durability).
- Iron plate by hand = 2 ingots + hammer. Rod = file + ingot. Bolt = saw + rod (2). Screw = file + 2 bolts. Screwdriver = file + 2 rods + hammer + stick.
- Compressor: fireclay 160 ticks (8 s) each on LP steam.

- ep5: episode has only ~300 ACTIONS: batch clicks, prefer wait(300) over many checks.
- ep5: legitMine `mine` for ores burns diamond pick FAST (~100 durability/2 min at deepslate). legitMine 16 coal hunt: Baritone wandered 300 blocks (GoalRunAwayFromMaintainY) under ocean, found nothing.
- ep5: inventory full -> items can't be re-picked. To drop junk permanently: pick up wanted item on cursor, click junk slot (swap), click -999 to drop junk while inventory is full.
- ep5: saw in inventory makes 1 log -> 6 planks (saw stays in grid; needs free slot to close).
- ep5: furnace quick_move puts logs/planks into FUEL slot, ores into input.
- ep5: Machines/furnaces only run while chunk loaded (I am within ~100 blocks). Compressor progress stopped while I mined 250 blocks away.

- ep5: LP SOLID BOILER does NOT burn jungle logs (sat idle 20 min, compressor starved). Use COAL: 1 coal burns ~19200 ticks (~16 min) -> cheap. Keep 2 coal in boiler (fuel slot menu 36).

- ep6 DIED (~263 min): legitMine 20 coal hunt from base -> Baritone runaway tunnel went 280 blocks SW in 98 s straight under the LUKEWARM OCEAN (~-682 9 46) and broke into water -> drowned in 30 s. LOST: 85 iron, 17 coal, 2 steel, 2 new diamond picks, shovel, sword, all GT tools, 69 logs. NEVER run `mine` with legitMine from base: the ocean lies S/SW (z<250). If tunnel mining, first goto a spot far from oceans (north/east), and stop at once on first drowning alert, then `move jump` / goto BACK along the tunnel (not forward).
- Baritone `sel 1 / sel 2 / sel fill <block> / sel walls <block> / sel cleararea` builds multiblocks in seconds.

- ep6: SURFACE-ROCK run (legitMine 72 + <mat>_indicator + surface ore ids) is the SAFE way to find veins (walked 920 blocks N on the surface, found coal). Never tunnel-mine (legitMine < 60) from base.
- ep6: LP boiler water went 5900 -> 24 mB in ~45 min of running. Check water every ~20 min; always keep a bucket.
- ep6: Boiler fuel: coal / charcoal (19200 t each). Logs and planks are NOT fuel.
- ep6: Alloy smelter on 1 LP boiler: sand+clay coke brick takes ~45 s (steam-starved). Its vent was blocked by a block -> check ventBlocked in `machine`.
- ep6: quick_move from inventory into a chest sometimes silently does nothing for some slots: check `screen` afterwards.

- ep7: Baritone `mine obsidian` says "Unable to find any path" (it refuses blocks next to lava/water) -> obsidian must be broken manually (break_block) or cast. Water bucket use_item aimed into a lava pool returned "pass" (no effect) at -994 -55 591.
- ep7: chest -560 69 300 + chest1 -560 69 301 form a DOUBLE chest (54 slots): player slots start at menu 54 (invSlot n -> n+45, hotbar k -> 81+k).
- ep7: iron mortar = 2 iron + 5 STONE (smelted cobble). Flint = mortar + gravel. Flint&steel = small steel gear + flint + small steel spring. Tools made: file, saw, screwdriver, wire cutter (3 plates+file+hammer+screwdriver+2 rods+screw), bucket (3 plates+hammer).
- ep7: rubber log mining at legitMine 72 got stuck in jungle vines after 19 logs/15 resin.
- ep7: PBF: iron 90 s/steel; WI ingot 40 s/steel.

- ep7 DEATH #3: NEVER break blocks next to lava in the dark to reach a pool. Obsidian casting underground is deadly. Dark caves: scan sees ~3 blocks only. If you must: only pour water from ABOVE onto a lava lake surface you can SEE (lit surface lake), never dig toward lava.
- Water bucket placement that worked: use_item aimed at the TOP FACE of a solid floor block with y = blockY+0.99 (e.g. -54.99). use_block with bucket returns "pass".
- Respawn point = world spawn -540 73 304 (no bed).

- ep9 OBSIDIAN FAILURE (~60 min, 0 obsidian): Baritone `mine obsidian` never works (natural obsidian always touches fluid -> "Unable to find any path"). Casting in the dark lava pool -996 -56 588 area: lava pool is 1 layer (-56) under a -55 crust; every obsidian made on top of lava drops its item INTO lava when mined (3 lost). Placing water with use_item aimed at a wall face can put the source in YOUR OWN head cell (drowning) - aim at the TOP face of a floor block (y = blockTop exactly) 1 cell away. Obsidian with flowing water above is "not visible" for break_block. Cast only on a SOLID non-lava floor, in daylight on the surface ideally, with 3+ buckets (bucket = 3 iron plates + hammer at a table).
- Sugar cane is the only paper-dust source (books/bookshelves need paper). None found in 9 episodes.
- ep9: glass in LP alloy smelter on 1 LP boiler stays at 1/300 with ~9 mB steam even with hot boiler -> needs a SOFT MALLET pause (craft one: recipe viewer gtceu:soft_mallet / wood mallet) to buffer 16000 mB, or a 2nd boiler feeding it. Resin + stick -> 3 torches (2x2).

- ep10: OBSIDIAN CASTING THAT WORKS: dig 1-deep pit in solid floor next to where you stand; lava bucket aimed at pit floor top face; water bucket aimed at the far wall face above the pit (water source lands above pit, flows onto lava -> obsidian); immediately pick water back up; break obsidian (diamond pick 194 ticks); step into pit to collect. Obsidian crust over lava pool: mining it drops item that I DID pick up when standing adjacent. 11 obsidian in ~15 min.
- ep10: NEED A FREE INVENTORY SLOT for drops (lost first obsidian wait). Keep inventory lean.
- ep10: Baritone `sel fill` applies to ALL stored selections, including ones from earlier episodes -> destroyed PBF top. Run `sel clear` first ALWAYS.
- ep10: Portal with Baritone: sel clear; sel 1/2 for bottom (2), each side column (3), top (2), `sel fill minecraft:obsidian` each (sel clear between), then flint&steel use_block on bottom obsidian top face. Walk in: goto interior cell + wait 6.
- ep10: Nether sulfur: legitMine 20 + `mine 2000 gtceu:netherrack_sulfur_ore ...` -> 64 raw sulfur in ~4 min from portal at -68 105 34.
- ep10: alloy smelter "waiting" can be a BLOCKED OUTPUT (leftover different item), not steam.
- ep10: quest chain: Glass, at last! 249374557D095913 is LOCKED (needs Malding 22997534983F6812 -> needs PBF quest + 3 molds) -> Steam Extractor quest 1436DB89E21264F3 (HP extractor, 16-64 resin) -> Rubbering up. Not worth chasing now; just use LP extractor.

## RETROSPECTIVE (ep11, ~522/600 min) — why M2 was missed; do this next run
- PAPER is the hidden M2 blocker: resistors need 2 paper; paper = soft mallet + 3 paper dust + water bucket; paper dust = 3 sugar cane + mortar, or macerate book/bookshelf/paper. Chemical bath (LV) can do wood dust -> paper but needs LV first. In this world NO sugar cane was seen in ~4000+ blocks of surface runs (legitMine 72/64 runs tunnel through hills, never see riverbanks). NEXT RUN: in the first 15 min, while chopping logs, actively look for sugar cane / villages (bookshelves) along rivers/beaches at y62-64 (walk the coast with goto, scan filter sugar). Grab 20+ cane and PLANT a few next to base water.
- `mine minecraft:sugar_cane` with legitMine 64 dove into a flooded cave (y49) -> drowning alerts; legit 72 just tunnels through mountains. Neither finds cane.
- Biggest time sinks this run: coal search (~40 min: coal only found 920 blocks N), obsidian (~90 min over 3 eps: 1 death), 3 deaths (ocean tunnel, lava, night), single LP boiler starving every machine. Build 2-3 boilers early and keep them on coal+water.
- Boiler left dry + hot between episodes (twice). Before ending an episode: fill boiler water to 16000 and remove/limit fuel.
- Realistic M2 needs ~150 min AFTER steel with all raws in hand (rubber 20 resin+20 sulfur -> 10 rubber plates; ~100 Cu; 2 glass tubes; paper). Start rubber/sulfur/paper prep in parallel with PBF, not after.
- ep11 VERIFIED: rubber chain works on 1 LP boiler once hot: extractor resin -> 3 raw rubber dust (300 t); alloy smelter 3 raw rubber + 1 sulfur -> rubber ingot (200 t on LP, ~6/min with full steam); 2 rubber ingot + plate casting mold -> rubber plate. Plate mold = empty mold (hammer+file+4 steel plates) + hammer. Stuck at 1/N with hot boiler -> mallet right-click (pause) ~3 min until 16000 mB, click again -> runs fast. CAREFUL: holding the mallet when right-clicking to open a machine toggles pause instead.
- ep11: hand chain verified: tin plate (hammer + 2 tin) -> tin single wire (plate + wire cutter, 1:1) -> tin single cable (wire + rubber plate). Crafting/clicking barely uses active time (553.3 min before and after ~15 crafts); waits and walking cost the time. The ACTION budget (300/episode) is the real limit for crafting-heavy phases.
- Throw-junk trick in crafting screens: throw 2-3 junk stacks, then call craft IMMEDIATELY (junk gets re-picked within seconds).

- ep12: underwater looting (shipwreck chests) is NOT feasible with these tools: each tool call costs ~2-3 s of air; 15 s air = ~4 calls; scan underwater sees ~3 blocks. Would need a sealed air shaft (sel fill a column of blocks around, then drain) - not tried.
- ep12: Baritone goto x y z (GoalBlock) across ocean DIVES to the seabed -> drowning (air 44/300). Across water use `goto x z` (GoalXZ) which swims at the surface; break long water legs into XZ waypoints. `move jump 3s` restores air.
- ep12 FINAL: run ended at M1.5 (steel). For the next run the M2 blocker was PAPER; scout for sugar cane in the first 15 min (rivers/swamps inland, not open ocean coasts).
- ep13 FINAL: night scout W (-700..-1250, z250..420): jungle, a river at -1000 350 (sand/clay/bamboo, no cane seen in the dark), ocean at -1250 250 with a surface oil spill at -1262 63 268. No sugar cane found. Even with GoalXZ, Baritone dives while swimming -> drowning alerts every ~30 s; call baritone_stop + move jump at once. Run ended at M1.5.