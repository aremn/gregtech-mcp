# STRATEGY (written in planning ep0, run pair-10h-1-a, budget 600 active min, 300 actions/episode)
Target: M1.5 steel for sure (~170 min), stretch M2 = LV electric furnace powered by LV steam turbine (~450-520 min). M3+ unrealistic.
Knowledge base (knowledge_read: early-game, steam-age, steel-pbf, ores, quests, mistakes, tools-arena, tools-baritone) = verified recipes/slot maps/quest ids. READ steam-age + tools-arena at start of any episode where you do that phase.

## Phase A (0-20 min): logs -> M0
- Quests: Welcome 25289F9E8AE01C29 (checkmark), Beginning 0EAF2C5B5EB755C5. Surface dense forest, `set legitMineYLevel 70`, `mine 250 <log ids>` until HOLD 48 logs -> quest "Charcoal?" 36DD94945D5B4A80 = 16 coal. Note rubber trees (gtceu:rubber_log) coords!
- table, wood pick, stone pick (M0), 2-3 furnaces, chest.
## Phase B (20-60): iron, Cu, Sn, coal, redstone -> bronze M0.5
- First raw iron -> "Iron, Iron, Iron!" 1ECBA1CBFFB9F625 = 32 raw magnetite.
- Tools: hammer(6 iron+stick, keep OUT of hotbar), file, wrench, saw, screwdriver, 2 mortars, bucket x2, iron picks x3. "STOP! Hammer time!" 7DEB73FD649BDFB6, "Important Tools" 2001CB4968D3E0A2.
- `set legitMineYLevel -25`, mine gtceu chalcopyrite/cassiterite/redstone/coal/iron ids (include deepslate_/tuff_ variants; NO graphite). 32 Cu or Sn ingots -> "Onwards to Bronze" 45969FFBF88F4FBB choice 0=32Cu / 1=32Sn.
- Bronze by mortar (3 Cu dust + 1 Sn dust -> 3 bronze dust, smelt). Need ~60 bronze total for steam stuff.
## Phase C (60-90): Steam -> M1
- 2 LP solid boilers beside a proper infinite 2x2 water pool; LP steam furnace (cheapest M1) or compressor (9 redstone->redstone block counted as M1). 
- Build compressor (needed for fireclay) -> quest "Steam Compressor" 07415D6305C3B1D2 (compressor in inventory) = BLOCK OF WROUGHT IRON (keep! 9 wrought ingots = LV hull plates + fast steel).
- 24 bronze held -> 315DBB3B23F95E0D = 32 clay balls. Steam Machine Behaviour 03DBF1961AE21C76 -> bronze dust.
## Phase D (80-170): Clay -> PBF -> steel M1.5
- Clay: `set legitMineYLevel 30` + `mine 600 minecraft:clay` (lush cave). Timebox 15 min, then move area. Need ~528 balls (mortar route) for 33 firebricks. See steel-pbf note for chain + structure (controller on north side middle of layer 2 in viewer; place looking OUTWARD; check `machine` formed after building).
- 6+ furnaces for bricks/firebrick. PBF quest -> 128 oak logs.
- PBF: 1 iron + 2 coal -> steel 90s; IRON BLOCK + 2 COAL BLOCKS -> steel block (13.5 min, no babysitting). Wrought iron block + 2 coal blocks -> 9 steel in 6 min.
## Phase E (170-300): stockpile while PBF runs (stay <50 blocks from base so chunk stays loaded)
Needs for M2 (with quest rewards counted):
- STEEL ~50: LV casing 8 plates(16), hull plate 2, circuits 2 plates(4), 4 vacuum tubes = 8 steel bolts (4 rods), EMPTY MOLD x2 (4 plates each = 16) -> plate_casting_mold + ball_casting_mold (hammer + empty mold), flint&steel (small steel gear 2 rods+plate + small spring rod; needs wire cutter) ~5, steel pickaxe 4 (mines obsidian: steel = diamond level). => ~55 iron + ~110 coal. Plates = hammer + 2 ingots.
- COPPER ~120 ingots: ~48 copper single wires (plate + wire cutter; boards 8 each, vac tubes 3 each, resistors, motors 4 each, furnace 4 double wires=8 singles) + 12 for red alloy.
- REDSTONE ~60: red alloy (alloy smelter: 1 Cu ingot + 4 redstone -> 1 red alloy; need 12 ingots -> 6 plates -> 6 wires), magnetic iron rod (iron rod + 4 redstone) x2. Sticky Resin quest (32 resin held) gives 24 redstone.
- TIN ~40: 2 tin rotors (4 plates+screw+ring each), tin wires for ~9 cables.
- STICKY RESIN ~32: rubber logs (Baritone mining rubber log drops resin) or slimeballs. 14 -> steam extractor -> 42 raw rubber dust; rest for boards/resistors. Also sugar cane ~15 (paper: mortar 3 cane->2 paper dust; wood mallet + 3 paper dust + water bucket -> 2 paper), glass (sand smelt; hammer+glass -> glass dust), coal dust (mortar).
- Machines: LP steam alloy smelter (6 pipes+2 furnaces+bronze_brick_casing), LP steam extractor (6 pipes+piston+bronze machine casing+glass). Optional LP forge hammer (3 ingots->2 plates).
## Phase F (~250-330): NETHER for SULFUR (only source!)
- Sulfur vein (sulfur+pyrite+sphalerite) Nether y10-30; netherrack sulfur ore smelts to 2 sulfur dust; magma cubes/blazes drop sulfur dust. Need >=16 held (quest "S is for Sulfur" 236C886D50A99785, needs "Journey to the Nether" 7CAD6FF241A827F7 done first) + 14 consumed -> gather 30+.
- Portal: 10 obsidian: pour water on lava pool, mine obsidian with STEEL pickaxe (or cast in place with lava+water buckets). Light with flint&steel. Fire resistance: quest says direct crafting recipe exists (water bottle). Mark portal coords; don't drown/burn; Baritone in nether: `mine` sulfur ore ids (search_items "sulfur_ore" for exact id first).
## Phase G (330-480): LV assembly -> M2
- Rubber ingot = alloy smelter 3 raw rubber dust + 1 sulfur. Rubber plate = 2 rubber ingots + plate mold (alloy smelter). "Rubbering up" 77EA56D16A9B3BFC (ingot+plate held) -> 8 RUBBER SHEETS. Need 15 plates total -> craft 7 + reward 8.
- Tin cable = tin wire + rubber plate. Red alloy cable = red alloy wire + rubber plate.
- Vacuum tube = 2 steel bolts + glass tube (alloy smelter glass dust + ball mold) + 3 Cu wire. Resistor x2 = 2 resin+2 paper+2 Cu wire+coal dust. Resin board = wood plate(compressor wood dust)+2 resin; printed = board + 8 Cu wire.
- Basic circuit = 2 resistors+steel plate+2 vac tubes+printed board+3 red alloy cables. Make 2.
- LV casing = 8 steel plates + wrench. LV hull = 2 wrought iron plates + steel plate + 2 tin cables + casing. Make 1.
- QUEST "Electronics #4" 4B979482EF026BFF: hold 2 circuits + 1 hull -> +1 CIRCUIT +1 HULL (needs Electronics #1 391E853DCE86BFD0, #2 4ED5A9AEF7B928BA, #3 3CF550B81716B8B9, Red Alloy 54AF8696674766B4, Rubbering up done -> do them in order).
- LV motor = 2 tin cables + 4 Cu wire + 2 iron rods + magnetic iron rod. Make 2.
- LV steam turbine = 2 bronze NORMAL pipes(3 plates each)+circuit+2 tin rotors+hull+2 motors+tin cable.
- LV electric furnace = 2 circuits + 4 copper double wire (2 singles each) + hull + 2 tin cables.
- Place boiler -> turbine (steam in) ; turbine FRONT (energy out) touching the electric furnace. Put iron/sand in the furnace -> M2. 2 steam = 1 EU.
## Time checkpoints (active min)
M0 <=20, M0.5 <=60, M1 <=90, PBF formed <=160, steel <=175, Nether portal <=300, sulfur home <=340, M2 <=500. If behind by >60 min at a checkpoint: drop optional work (forge hammer, extra quests), keep PBF running always.
## Risks / fallbacks
- No lush cave: move 300+ blocks & retry; mud->clay via compressor (unverified); quest clay 32. Don't grind swamps.
- PBF not forming: check each of 32 positions + hollow center air; controller facing outward; re-place.
- Stall rule: need a new item/quest/machine every <45 min. Claim quests along the way.
- Full inventory kills actions: junk chest, >=3 free slots.
- Nether: lava. Fire resistance potions (quest reward of "S is for Sulfur" gives 2 AFTER; craft one before). Keep portal coords in `world`.
- Actions: 300/episode; batch crafts (times=N), write notes by ~action 200.
## First actions of the run
1. run_info, state, scan (logs/water). Welcome quest checkmark. 2. set acceptableThrowawayItems + failureTimeoutMS 15000 + legitMineYLevel 70. 3. mine logs (hold 48) -> claim quests. 4. write `world` with spawn/base coords.

## Extra facts (verified in recipe viewer, ep0)
- Nether sulfur ore id: gtceu:netherrack_sulfur_ore (also blackstone_/basalt_ variants). `mine 64 gtceu:netherrack_sulfur_ore gtceu:blackstone_sulfur_ore gtceu:basalt_sulfur_ore`.
- Fire resistance potion (kjs recipe, 2x2): potion(water bottle?) + sugar + gtceu:stone_dust + gtceu:lead_dust (lead from galena). Optional.
- Flint&steel = small steel gear + flint + small steel spring. Wire cutter = 3 iron plates+file+hammer+screwdriver+2 iron rods+iron screw.
- Copper plate: hand = hammer + 2 ingots; steam forge hammer 3 ingots -> 2 plates. Copper single wire = plate + wire cutter.
- Paper: no vanilla recipe shown; wood mallet + 3 paper dust + water bucket -> 2 paper. Wood plate only via compressor (wood dust).
- LP steam extractor = 6 small bronze pipes + piston + bronze machine casing + glass.
- "The First of Many Motors" (6 LV motors -> steel block) — skip, too expensive.
