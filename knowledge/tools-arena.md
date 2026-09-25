# Arena tool usage (tags = run where observed; tools may have changed)
## Budget
- Hard limit on tool calls per episode (150 in pair-5h-1; `run_info` shows what is left; parallel calls count too). It, not active time, is the real constraint: 100 actions cost only ~6 active min (b). Active/world time only advance while tools run; thinking is free; world time is paused between episodes (furnaces don't progress).
- An episode can also end early (a ep10 ended after ~50 calls) — keep notes current, write them by ~call 100.
- Tool fact: the arena ends a run as "stalled" after a stretch with no new item, quest, machine type running for the first time, or milestone (45 active min in pair-5h-1, 90 min since).
- Avoid `screen` polling; slot maps below are stable.
## Inventory
- Full inventory breaks everything: craft refuses (even if result would stack), quick_move silently fails, bucket fills drop, quest rewards drop, Baritone mine/goto gets "stuck". Keep >=3 free slots; build a junk chest at base early.
- Thrown items (pickup + click_slot -999) come back within ~2 s when standing still or walking over them. Throw and craft in the SAME parallel batch, or throw right before leaving. click_slot mode "throw" did not drop (a). Offhand (inv menu 45) can hold junk.
- Right-click (button 1) on a stack picks up half; right-click on a slot puts 1.
## Menu slot maps (stable across trial-5h-3, pair-5h-1)
- Furnace: 0 in, 1 fuel, 2 out. Inv 9-35 -> 3-29, hotbar k -> 30+k.
- Crafting table: inv n -> n+1, hotbar k -> 37+k. Player inventory: inv n -> n, hotbar k -> 36+k, offhand 45.
- LP boiler: player slots first (inv 9-35 -> 0-26, hotbar k -> 27+k), fuel 36, out 37, water = tank 0.
- Alloy smelter: 0,1 in, 2 out; inv n -> n-6, hotbar k -> 30+k. Compressor: inv n -> n-7, hotbar k -> 29+k.
- Chest (single): inv n -> n+18, hotbar k -> 54+k. PBF output slot 3.
## World interaction
- use_block needs a VISIBLE face (e.g. north when below the top). Holding a block while use_block on a furnace PLACES it: select a pickaxe first. Baritone changes the selected slot: select_hotbar right before use_item/use_block.
- Coordinates: block = floor(coord); x -771.5 is inside block -772.
- Water: use_item bucket aim at a visible face of a SOURCE block; "success" = taken, "fail" = flowing, "pass" = nothing hit. Infinite water = full 2x2 hole on solid floor, 2 sources on DIAGONAL corners (a's pool stopped being infinite when not a proper 2x2). Breaking ice leaves a source.
- Boiler refill = 6 actions/bucket (fill, open, pick bucket, click_tank 0, put back, close). Place boilers where water is at hand.
- place_nearby fails in 1-wide tunnels.
- Chunks unload ~>50-90 blocks from base: machines/furnaces pause. Stay close while they work.
- `scan` underground/at night sees only ~3 blocks.
- `craft` with times=N does N crafts in one call (mortar grinds, clay blocks).
