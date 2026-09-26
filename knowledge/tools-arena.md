# Arena tool usage (tags = run where observed; tools may have changed)
## Budget
- Per-episode tool-call limit: 150 in pair-5h-1, 300 in pair-10h-1 (`run_info` shows it). EVERY call counts (state, scan, machine, parallel calls, sneak waits). 300 calls = ~25-70 active min. Episodes can also end on time after only ~15-55 active min / 90-110 calls (pair-10h-1-a) -> update notes by ~call 150 and whenever something important happens.
- World time (furnaces, PBF, boilers) only advances while tools run; paused between episodes. To let time pass use `wait <seconds>` (up to 300 s in one call; since pair-10h-1); `move` holds keys at most 4 s. Better: run a useful Baritone trip nearby while things cook (but stay within chunk range).
- Plan ~8 calls per furnace/machine visit; do water refills and crafts in one parallel batch.
## Inventory
- Full inventory breaks everything: craft refuses (even if the result stacks), quick_move silently fails ("slotNow" not null), bucket fills / quest rewards / ore drops are lost, Baritone gets "stuck". Keep 5+ free slots; junk chest at base early; offhand (inv menu 45) holds a stack.
- Thrown items are re-picked instantly if you stand still or pass by later. click_slot mode "throw" button 1 in the inventory screen DOES drop (pair-10h-1, both). Real disposal: junk chest, throw into a Nether portal, or a furnace/macerator input slot as bin.
- Right-click (button 1) on a stack picks up half; on a slot puts 1. quick_move of a HOTBAR stack in a furnace screen goes to main inventory, not the furnace: pick up + click slot 0. quick_move coal/logs goes to the fuel slot.
- New crafted items go to the first free slot (hotbar first): select_hotbar deliberately before place_nearby/use_item.
## Menu slot maps (stable trial-5h-3 .. pair-10h-1)
- Furnace: 0 in, 1 fuel, 2 out; inv n -> n-6, hotbar k -> 30+k.
- Crafting table: inv n -> n+1, hotbar k -> 37+k. Player inventory: inv n -> n, hotbar k -> 36+k, offhand 45.
- Chest (single): 0-26; inv n -> n+18, hotbar k -> 54+k (a mis-mapped once and stored valuables — check `screen` if unsure).
- LP boiler (modular UI): inv 9-35 -> 0-26, hotbar k -> 27+k, fuel 36, out 37, water = click_tank 0.
- LP steam furnace / compressor: 0 in, 1 out; inv n -> n-7, hotbar k -> 29+k. Macerator: 0 in, 1-4 out. Alloy smelter: 0,1 in, 2 out; inv n -> n-6, hotbar 30+k. PBF output slot 3.
## World interaction
- use_block needs a VISIBLE face (east face only from x greater than the block; up face only from above). use_block may "pass" right after sneak: retry. Holding a block while use_block on a furnace PLACES it.
- Block = floor(coord); aim at block+0.5 (x -245 block center is -244.5).
- Water: bucket use_item on a SOURCE face; "success" taken, "fail" flowing, "pass" nothing hit. Infinite water = proper 2x2. River sources deplete.
- place_nearby fails in 1-wide tunnels/shafts: break a wall block and place into the hole.
- Chunks unload ~50-100 blocks from base: machines, furnaces, PBF pause. Long trips = zero processing.
- `scan` in dark caves misses unlit lava, but since pair-10h-1 every tool result warns `LAVA NEARBY` for lava within 2 blocks; `scan filter <x> radius N` is cheap for logs/clay/indicators on the surface.
- `craft ... times=N` = N crafts in one call. Hand crafts of plates/rods/bolts need a 3x3 table.
- Respawn is world spawn unless you slept in a bed: craft a bed and sleep at base once (a respawned 1000+ blocks away).
