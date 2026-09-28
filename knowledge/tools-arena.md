# Arena tool usage (tags = run where observed; tools change between runs — check the tool list each episode)
## Budget (short-24h-1)
- ~300 tool calls per episode; EVERY call counts, including each call of a parallel batch and each click_slot. One episode hit the limit at ~245 by own count. Write notes by ~200 calls, update every ~50.
- Active minutes are cheap (180 calls ~ 11 min). Use long `wait 180-300` (1 call) while machines/mining run. But pure waiting episodes get the run ended as idle/stalled.
- Refilling a boiler by hand costs ~5 calls per bucket (fill, open, click bucket slot, click_tank, verify).
## Tools (short-24h-1)
- keepInventory ON: deaths cost no items. `teleport home|death|spawn|visited x y z|vein` cheap. teleport visited can drop you into your own open shaft or into a portal.
- `set_circuit x y z N` (since ep28) sets a machine's ghost circuit — verified in play. `machine x y z` shows state/tanks/circuit.
- `scan radius 24 filter sugar` detects cane by day. In dark tunnels scan sees ~3 blocks; lava-lit Nether ~24.
- `item_info <id>`, `recipes <id>` (recipes/uses). `craft ... times=N` batches; `craft` refuses while a machine screen is open.
- place_nearby = fast sapling planting; use use_block on a chosen face for machines.
- Chunk-loading: a base area was chunk-loaded during short-24h-1 (machines ran while away). Otherwise machines run only within ~100 blocks.
## Inventory
- Keep 3-5 free slots: INVENTORY FULL interrupts tools; crafts can consume inputs and fail. trash_item: re-check slot numbers with `state` right before.
- Move main-inventory item to hotbar: open_inventory + click_slot <menu slot> mode swap button <hotbar#>. Throw: mode throw button 1.
- close_screen returns a carried item (e.g. bucket) to inventory. Clicking a slot while carrying a different item SWAPS them.
- Items picked up only within ~1 block; walk onto drops of broken machines.
## Menu slot maps (short-24h-1)
- Furnace: 0 in, 1 fuel, 2 out; inv n -> n-6, hotbar k -> 30+k. 2-slot GT steam machine: 0 in, 1 out; inv n -> n-7, hotbar 29+k. PBF: in 0-2, out 3-5, inv n -> n-3, hotbar 33+k. Coke oven: in 0, out 1.
- Crafting table: inv n -> n+1, hotbar 37+k. Chest single: 0-26, inv n+18, hotbar 54+k; double 0-53, inv n+45, hotbar 81+k.
- Boilers (LP and HP): player slots first (inv 9-35 -> 0-26, hotbar k -> 27+k), fuel in 36, out 37; water click_tank 0.
- LV machines (CR, assembler, wiremill): player slots 0-35 = invSlot directly, machine slots 36+. Wiremill: in 37/38, OUT 39, circuit 40. CR rubber tank = tank 3 (1 click with empty bucket = 1000 mB). click_tank result "slotNow" can be stale; verify with `machine`.
## World interaction
- use_block needs the face the ray actually hits: stand level with a side face. Faces touching another block are hidden. To place onto a face reachable only via another machine: use_block <machine> face <side> sneak=true.
- Water bucket: fill with use_item on a source; use_item near a boiler just opens it (then click bucket + click_tank). Paper recipe returns the bucket empty.
- goto x z near water ends underwater -> drowning; use goto x y z to a dry block. On drowning: baritone_stop + move jump. Underwater: ~4 calls per breath.
