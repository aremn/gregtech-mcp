# Arena tool usage (tags = run where observed; tools may change)
## Budget
- 300 tool calls per episode (pair-10h-1, pair-10h-2); every call counts. Crafting-heavy phases hit it (b ep1 at ~75 min; a ep8/ep10 on Nether+casting). Crafting/clicking costs almost no active time; waits and walking do. Batch clicks; prefer `wait 240-300` over many status checks. Write notes by ~call 250 and after every important event.
- World time only advances while tools run. `wait` up to 300 s. `wait_idle` may return at once with stuck=true while Baritone slowly mines deepslate (a, pair-10h-2): use `wait 240` then check.
## Inventory
- Full inventory: crafts refuse (craft also needs a free slot for the result), drops/bucket fills/quest rewards lost, Baritone stuck. Keep 5+ free slots; junk chest early.
- Thrown items are re-picked within seconds if you stand still. Throw only right before a craft call or before walking away. Full-inventory disposal: pick wanted item onto cursor, click junk slot (swap), click -999 (drops junk; can't be re-picked while full).
- quick_move of hotbar stacks in a furnace screen went INTO the furnace in pair-10h-2-a (coal/logs/planks -> fuel slot, ore -> input); an older run saw it go to main inventory. Check `screen`. quick_move into chests sometimes silently skips slots: check `screen`.
- New crafted items go to the first free slot (hotbar first): select_hotbar before place/use.
## Menu slot maps (stable since trial-5h-3)
- Furnace: 0 in, 1 fuel, 2 out; inv n -> n-6, hotbar k -> 30+k.
- Crafting table: inv n -> n+1, hotbar k -> 37+k. Player inventory: inv n -> n, hotbar k -> 36+k, offhand 45.
- Chest single: 0-26; inv n -> n+18, hotbar k -> 54+k. DOUBLE chest: 0-53; inv n -> n+45, hotbar k -> 81+k.
- LP boiler: inv 9-35 -> 0-26, hotbar k -> 27+k, fuel 36, water click_tank 0 (tank 1 steam).
- Steam furnace/compressor: 0 in, 1 out; inv n -> n-7, hotbar 29+k. Macerator: 0 in, 1-4 out. Alloy smelter: 0,1 in, 2 out; hotbar = last 9. PBF output 3.
## World interaction
- use_block needs a visible face. Block = floor(coord); aim at block+0.5.
- Water bucket: fill with use_item aimed at a source ("success"). Place with use_item aimed at the TOP face of a solid floor block (y = blockY+0.99), 1+ cells away and in clear line of sight (else it lands in your head cell -> drowning, b died). use_block with a bucket = "pass".
- place_nearby fails in 1-wide tunnels.
- Chunks/machines run only within ~100 blocks of you (a: compressor stopped while mining 250 blocks away).
- Every tool result warns LAVA NEARBY within 2 blocks; `scan` in dark sees ~3 blocks only; at night the surface scan sees little.
- Underwater each tool call costs ~2-3 s of air: ~4 calls per breath. `move jump 3s` restores air.
- `item_info <id>` (since after pair-10h-2) shows the item's tooltip: for GregTech tools what they do (e.g. crushing, area mining, tree felling).
- `craft ... times=N` = N crafts in one call. Tiny dust -> dust needs the 3x3 table. A resin+stick recipe gives 3 torches (coal recipe preferred if coal held).
- [pack rules since short-24h-1: keepInventory is on, nothing is dropped at death; `teleport` to "death" returns there] Respawn = world spawn unless you slept in a bed. Items dropped on death vanish after 5 minutes of game time.
