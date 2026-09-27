# LESSONS (verified this run; KB has older ones)
## Verified in recipe viewer during planning (ep0)
- Wood plate ONLY from compressor(wood dust); wood dust only from macerator/lathe/cutter -> steam macerator (2 diamonds) is mandatory for circuit boards.
- Resin board: 1 wood plate + 2 resin (2x2). Resistor x2: 2 resin + 2 paper + 2 Cu wire + coal/charcoal/carbon dust (table).
- Vacuum tube: 2 steel bolts + glass tube + 3 Cu wire. Glass tube: alloy smelter glass dust + ball mold (16 EU/t).
- Glass dust: quartz sand dust (sand + mortar) + tiny flint dust (2x2); or hammer + glass block.
- Paper: mallet + 3 paper dust + water bucket -> 2 paper (table).
- Cu wire: Cu plate + wire cutter (1 wire per plate; plate = hammer + 2 ingots). Red alloy ingot: alloy smelter 1 Cu + 4 redstone (16 EU/t).
- Rubber ingot: alloy smelter 3 raw rubber dust + 1 sulfur dust. Rubber plate: 2 rubber ingots + plate mold. Raw rubber dust needs extractor (resin/logs/leaves).
- Magnetic iron rod: iron rod + 4 redstone (table). LV motor: 2 tin cable + 4 Cu wire + 2 iron rods + magnetic iron rod.
- Empty mold: 4 steel plates + hammer + file. Sulfur ore only in Nether veins (y10-30 there).
- "Early Investments" quest (64 redstone, 24 Ni/Pb/Ag, 8 diamonds held) -> 128 sand, 128 clay, 8 diamonds...: too expensive, skip.

## Verified ep1
- Plate = hammer + 2 ingots (verified by count). Small bronze pipe = 1 plate + wrench + hammer. Brick casing = 5 plates + 3 minecraft:bricks (blocks) + hammer. Boiler = 5 plates + 2 bricks blocks + furnace + wrench. Bucket = 3 iron plates + hammer. Iron mortar = 2 iron + 5 minecraft:stone, 255 dur, 2 dur/grind.
- Ores: gtceu:yellow_limonite_ore (not limonite). Vanilla minecraft:iron_ore etc. ids rejected in mine list? (error at arg). Raw iron drops as minecraft:raw_iron, Cu as minecraft:raw_copper + gtceu:raw_chalcopyrite.
- Breaking minecraft:ice (not packed_ice) gives a water source -> bucket. Frozen peaks surface has ice.
- Night: scan sees almost nothing on surface. `surface` cmd stops in caves ("already at surface").
- Episode action limit 300 calls: I hit it at ~75 active min. Write notes by ~call 250.
- use_item with water bucket from inside a room may place water at your own feet if the ray misses; stand clear and aim at pit bottom.
- Baritone `sel 1/2 + sel cleararea` cleared a 4x3x5 room in deepslate in ~2 min.

## Verified ep2
- LP boiler: 1 coal = 19200 t (16 min). From cold, steam furnace starves until ~400C (~8 min); remove input to stop starvation. At 500C water use ~100+ mB/min -> 1000 mB lasts ~10 min. Put 4+ buckets.
- Boiler went dry while hot: pickaxe-broke it (dropped itself when inv had room), re-placed via use_block on floor below (face up); front faces player.
- Surface ice: break_block ice -> water source -> bucket. 2 buckets -> 2x2 infinite pit works.
- Graphite vein at (0..5,-42..-51,148..159) right under base gave 22 raw diamonds + 28 raw coal in ~6 min (`mine deepslate_diamond_ore deepslate_coal_ore deepslate_graphite_ore`).
- Baritone `mine X` for unseen ores roams hundreds of blocks and fails ("Unable to find any path"); stuck targets near -18 -26 76 (sculk area). Don't use it blind.
- Iron picks burn fast (~250 blocks each). Keep 2+ spares; GT iron hammer mines stone as pickaxe (9 ticks/stone) as backup.
- Thrown items get re-picked instantly when standing still -> use a chest for junk.
- Episode action limit ~300: this ep I had ~190 at start of M1 work; write notes by ~250 calls.
- Crafting planks with iron saw in inventory gives 6 planks/log(?).

## ep3
- DIED at base (~130 min) by DROWNING: poured water bucket with a block (crafting table) between me and the pit -> water landed on my head; then panicked in 1-deep holes. Lost 54 coal, 32 clay dust, 51 logs, file. RULES: before pouring, check line of sight (lookingAt) to target; never pour while standing next to 1-deep holes; if head in water: `move jump` + step away immediately, don't do other calls.
- Surface-rock trick works: legitMine 72 + `mine 300 gtceu:redstone_indicator ... gtceu:rubber_log` walked ~300 blocks east and gave 60 tiny redstone, 75 rubber logs (69 resin) in ~10 min.
- Tiny dust -> dust needs 3x3 crafting table.
- craft minecraft:piston used iron ingot (vanilla recipe) when cobblestone present.
- Baritone bridges holes with cobble (it filled the water pit when it was empty).
- To aim/look for `move`: use_item with empty/unusable hand aimed at a point sets the facing.

## ep4
- Boiler accepts raw coal in slot but does NOT burn it. Smelt raw coal -> 2 coal first.
- legitMine `mine` with unseen targets = GoalRunAwayFromMaintainY: runs away from start at that Y, through caves, oceans (drowning!). `explore` tunnels underground too. Neither finds surface clay.
- Baritone goto across deep ocean works if you just `wait 20` through the first drowning alerts (it surfaces); goto 1000 blocks ~6 min.
- Long Baritone trips eat pickaxes (2 iron picks gone in one trip). Carry spares + a crafting table + logs.
- Terracotta (all colors) macerates to 4 clay dust; clay block -> 4 clay dust. Brick dust only from bricks.
- CLAY FINDER that worked: `set legitMineYLevel 63/64` + `mine 400 minecraft:clay` (repeat after "Unable to find any path"). Runs ~250-500 blocks per call at sea level; found a clay pond at -556 62 11 after ~5 calls. Only in DAYLIGHT. At y63 it swims and drowned me to air 0 once -> use 64.
- Underwater clay: Baritone won't mine it. Manual: stand on bank, break_block each clay (reach ~4.5), breaking reveals next ones (scan filter clay again), then `move forward` into the water + `move jump back` to collect floating balls. 1 block = 4 balls.
- Cobble flood: Baritone re-picks thrown cobble (esp. if items fall down a shaft after you). Throw junk only right before moving AWAY/UP.
- Early Investments quest (62212F2B51AC779E) tasks do NOT consume: 64 redstone, 24 Ni, 24 Pb, 24 Ag, 8 diamond -> 128 clay, 128 sand, doubles of all.
- Runaway mine from ~-971 145 dead-ends at -1070 64 169 ("Unable to find path") twice: from there `goto` somewhere else first (e.g. north/south 200 blocks) before re-running mine clay. Lava pool at -981 64 139.

## ep5
- Baritone long vertical goto (y-18 -> y72) stalls silently: do hops of ~12-14 y (`goto x y+13 z`) - works reliably.
- Full inventory = drops NOT picked up (lost logs). Keep 3+ free slots always; compact tiny dusts at a table.
- `mine clay` runaway found nothing in 5000 blocks. `mine clay lily_pad` led straight to a SWAMP (lily pads visible from afar) -> clay at pond bottoms. Wooded badlands = terracotta (4 clay dust each, macerator only).
- Underwater clay: iron SHOVEL + break_block from the surface + `move jump` after each break (air!). ~4 balls per block. Don't write notes while standing in water (drowned to 4 HP).
- Long trip home (6600 blocks) took ~30 min with Baritone goto XZ; burnt 2 iron picks + hammer. `set blockBreakAdditionalPenalty 6` reduces tunnelling.
- Hot dry GT boiler: break with pickaxe (drop may land on floor: walk over it), re-place -> temp 0, safe to refill.
- LP steam furnace: 400 ticks per smelt (20 s) and ~1150 mB steam per item: SLOWER than a vanilla furnace (10 s). Use vanilla furnaces for bulk smelting.
- Bronze plate craft sometimes fails on first batch ("grid filled but no result"): just call craft again.
- Planks (rubber/acacia) did not start an LP boiler; use coal.

## ep6
- DEATH items gone after the episode break -> always keep notes current; respawn = empty inventory.
- `mine` at legitMine 38 with tin+cassiterite ids from base found a vein 140 blocks away in 2.5 min (y 35-56, dripstone caves). Surface-rock trick found NOTHING in 5000 blocks (snowy peaks, ocean). Underground legitMine 20-40 `mine` is the best ore finder here.
- Inventory fills FAST with gtceu stone/deepslate dust -> Baritone "stuck". Put junk in a chest (thrown items get re-picked).
- Placing a chest on top of a floor-embedded furnace blocks its only open face.
- Vanilla piston needs redstone; GT has piston_bronze / piston_steel variants (check recipe; probably still redstone).
- GT screws: iron saw (needs plates) -> iron bolt -> file -> screw.
- Boiler with ~800 mB water and no bucket: took coal out + pickaxe-broke it (safe, item kept); macerator on top keeps its buffered steam.

## ep7
- IRON PICK on gtceu redstone ore -> gtceu:raw_redstone (smelt -> 5 redstone). HAMMER on ores -> crushed ore (needs washer/centrifuge; useless early). Never mine ores with the hammer.
- Blind legitMine `mine redstone` ping-pongs & fails. Known vein + manual break_block + scan (dark: only adjacent visible) works.
- Long Baritone goto (>200 blocks) often stops idle silently: re-issue in ~80-150 block hops. Baritone swaps hotbar items and may place hotbar blocks (it placed deepslate in my boiler spot): re-check hotbar before place.
- Furnace output slot holding another item blocks smelting (tin ingots blocked bronze). Empty output first.
- Episode action limit ~300 incl. every click: machine screens cost many clicks. Budget!
- PBF controller: hammer + 3 iron rods + 2 iron screws + iron plate + 1 firebricks + screwdriver. Screw = file + 2 bolts; bolt x2 = saw + iron rod. Total firebricks blocks 33 (=132 firebrick).
- Boiler screen: water tank = click_tank 0; menu slots 33/34 = hotbar 6/7, 31 = hotbar 4, 36 = fuel slot.

## ep8
- Baritone `sel` selections PERSIST across episodes: `sel cleararea` cleared an ep1 selection too and destroyed base machines/chest. Always `sel clear` first. cleararea digs from where you stand without moving (wait_idle says stuck but it is working).
- Picking up a source from a 2-source trench kills the infinite pool if you take both. Take only ONE source per few seconds from a 2x2/1x3 pool; never the last ones.
- LP compressor (fireclay) water use is high: 2000 mB water ~ 15 items incl. heating. Plan ~1 bucket per 10-15 items.
- Episode action budget: I had only ~300 actions; machine GUIs + manual digging eat them. Pre-plan.

- BIG LESSON (run end): build base next to water / make infinite water source early; plan PBF firebrick (needs fireclay compressions -> steam -> water) with water secured. Keep a spare pickaxe always.