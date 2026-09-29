# Arena tool usage (tags = run where observed; tools change between runs — check the tool list each episode)
## Budget
- ~300 tool calls per episode (some had ~200-270); EVERY call counts incl. each parallel call and click_slot. Check run_info (episode_actions_left) every ~40-50 calls; write notes with >=30 left. (short-24h-1, -1-4)
- An episode = ~12-40 active minutes. Active time is NOT the constraint, actions are. Use long `wait 180-300` (1 call) while machines/mining run. (short-24h-1-4)
- Episodes with almost no actions / pure waiting get the run ENDED (player_idle, stalled). Happened 3 times. (short-24h-1, -1-4)
- The world advances only while the player is active: furnaces/PBF made little between episodes. (short-24h-1-4)
## Tools
- keepInventory ON: deaths cost no items. `teleport home|death|spawn|visited x y z|vein` cheap. teleport visited can drop you into a shaft, water or a portal.
- `set_circuit x y z N` sets a machine's ghost circuit (since short-24h-1 ep28). `machine x y z` shows state/tanks/circuit/EU (not for pipes; not for pump hatch).
- `click_button` presses buttons in machine screens (`screen` lists them), e.g. the maintenance hatch fix; added after short-24h-1-4, where its absence blocked the EBF.
- `scan radius 24 filter <x>`; dark tunnels see ~3 blocks — place torches (place_nearby) and scan/mine see 10-16.
- `item_info`, `recipes <id>` (recipe viewer; fluids not indexed). `craft ... times=N` batches; refuses while a machine screen is open.
- Chunk-loading: a base area was chunk-loaded in short-24h-1 session 1.
## Inventory / screens
- Keep 3-5 free slots: INVENTORY FULL interrupts tools, crafts fail, mine drops and broken-machine drops are LOST.
- Hotbar swap: open_inventory + click_slot <menu slot> mode swap button <hotbar#>. Throw: mode throw button 1. trash_item: re-check slot numbers first.
- Clicking a slot while carrying a different item SWAPS them. close_screen returns the carried item.
- click_tank: with a filled bucket on cursor pours; with an EMPTY bucket DRAINS 1000 mB; with a stack of empty buckets fills one per click into inventory. Result "slotNow" lags: verify before the next click. GT steel fluid cells do nothing. Can't drain boiler water.
- Slot maps: Furnace 0 in/1 fuel/2 out, inv n -> n-6, hotbar k -> 30+k. PBF in 0-2, out 3-5. Coke oven in 0, out 1. Crafting table inv n -> n+1, hotbar 37+k. Chest 0-26, inv n+18, hotbar 54+k. Boilers: inv 9-35 -> 0-26, hotbar k -> 27+k, fuel 36. LV machines: player 0-35 = invSlot, inputs from 37, out 39, circuit 40. LP alloy smelter: 0,1 in, 2 out.
## World interaction
- use_block needs the face the ray hits; faces touching another block are hidden; thin cables/pipes are often "not visible". Shift a few tenths (walk_to) or stand on an adjacent machine. place_block <cell> sneak=true works where use_block says "far side".
- Place onto a machine face without opening it: sneak=true. A wandering trader/dropped item in a cell blocks placement.
- goto x z near water ends underwater -> use goto x y z of a dry block; on drowning baritone_stop + move jump.
- Pickup radius ~1-5 blocks: walk onto drops (may walk you into an emptied cell: teleport out).
