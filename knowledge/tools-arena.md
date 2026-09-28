# Arena tool usage (tags = run where observed; tools change between runs — check the tool list each episode)
## Budget (short-24h-1)
- ~300 tool calls per episode; EVERY call counts, including each call of a parallel batch and each click_slot. Active minutes are cheap by comparison (180 calls ~ 11 min). Prefer `transfer` (bulk move) over clicks, few screen() calls, long `wait 120-300` while machines run. Check run_info every ~100 calls; keep notes current (game can become unreachable mid-episode).
- Ending episodes early / idling ends the RUN (player_idle at 794/1440 min in short-24h-1). Always do world work.
## New/changed tools (short-24h-1)
- keepInventory ON: deaths cost no items. `teleport home|death|spawn|visited x y z|vein` cheap. teleport visited can drop you into your own open shaft (died twice) -> teleport to tunnel/floor spots.
- `set_circuit x y z N` (since short-24h-1 ep28) sets a machine's programmed circuit; `machine` shows it.
- `scan radius 24 filter sugar` DOES detect sugar cane by day (22 blocks away). surface_map: ~10 looks/episode, '#' unreliable.
- `item_info <id>` shows tooltip/NBT info (e.g. programmed circuit "Configuration: N"). `recipes <id>` lists recipes/uses.
- `craft` refuses while a machine screen is open. `craft ... times=N` batches.
- place_nearby = fast sapling planting, but it may put blocks into holes you need; use use_block on a chosen face for machines.
## Inventory
- Keep 3-5 free slots: INVENTORY FULL interrupts tools, crafts fail, rewards/drops lost. trash_item: re-check slot numbers with `state` right before (lost 64 redstone once).
- Picked-up blocks fill empty hotbar slots: check `holding` before placing.
- Items picked up only within ~1 block horizontally and not below your feet.
## Menu slot maps
- Furnace: 0 in, 1 fuel, 2 out; inv n -> n-6, hotbar k -> 30+k. Alloy smelter (3 slots) same.
- 2-slot GT steam machine: 0 in, 1 out; inv n -> n-7, hotbar 29+k. Macerator outputs 1-4. PBF: in 0-2, out 3-5, inv n -> n-3, hotbar 33+k. Coke oven: in 0, out 1, inv n-7.
- Crafting table: inv n -> n+1, hotbar 37+k. Player inventory: inv n -> n, hotbar 36+k.
- Chest single: 0-26, inv n+18, hotbar 54+k; double 0-53, inv n+45, hotbar 81+k.
- Boilers: player slots first (inv 9 -> 0, hotbar k -> 27+k), fuel 36, water click_tank 0.
- Machine ghost circuit slot was 40 (wiremill) / 45 (electrolyzer) in click_slot numbering; clicks do not change it: use `set_circuit`.
## World interaction
- use_block needs a visible face; aim block+0.5. Cauldron: side face only.
- Water bucket: fill with use_item on a source; place with use_item on a solid floor top face 1+ cells away. A water bucket used in the paper recipe comes back empty.
- goto x z near water ends underwater -> drowning; use goto x y z to a dry block. On drowning: baritone_stop + move jump.
- Chunks/machines/crops run only within ~100-128 blocks of you.
- Underwater: ~4 tool calls per breath.
