# Baritone behaviour (tool observations; trial-5h-*, pair-5h-1, pair-10h-1)
## Settings each episode (may reset)
- `set acceptableThrowawayItems minecraft:cobbled_deepslate,minecraft:tuff,minecraft:cobblestone,minecraft:andesite,minecraft:granite,minecraft:diorite,minecraft:dirt` (+ sandstone/planks when relevant). Without enough throwaway it gets stuck digging up/bridging. Don't list cobble if you need to keep it (it gets placed).
- `set legitMineYLevel <y>` controls where `mine` searches: 70-72 surface (logs, indicator rocks, sugar cane, mud 63), 30 lush caves, -25 Cu/iron/redstone, 14-18 tin, -54 diamond/obsidian, 18-20 Nether sulfur. Wrong level = disaster (logs at -25 dug down and ran 520 blocks).
- failureTimeoutMS 15000 helped long gotos (b, pair-5h-1); 60000 made it think forever when blocked (a).
## mine
- `mine N <ids>`: N counts all matching held items incl. junk drops -> use N 200-300 and stop by wait_idle/cancel. It stops cleanly with "Have N valid items" when N = held + visible.
- Unseen targets -> GoalRunAwayFromMaintainY: tunnels/walks 300-1000+ blocks (wear ~1-2 pick dur per block), even when started IN a known vein. Good for discovery of common ores at the right Y; useless for visible surface targets from base.
- Cached unreachable ores: `mine` walks toward a remembered ore, then "Unable to find any path" and cancels (b, repeatedly from the same base). Move >300 blocks to fresh area or use the surface-rock trick (ores).
- `baritone_status` goal GoalBlock = it saw a target; GoalRunAwayFromMaintainY = nothing seen.
- Won't mine underwater blocks (clay/mud in water). Refuses protected blocks (furnace, machines) and runs away if asked.
- `mine stone` never completes (stone drops cobble). Logs: goto next to trees, `scan filter log radius 24`, then `mine <held+visible> <log id>`; blind `mine logs` ran 680 blocks.
## Tools it uses
- It uses the best pickaxe in the HOTBAR (sometimes swaps one in from inventory by itself) and burns it: a steel pick 511 -> 0 in ~15 min of travel. Keep valuable picks in main inventory and give it stone picks (cobble + sticks, ~130 blocks each, carry 3-5). No pickaxe -> it stands idle silently.
- GT hammer in hotbar is used as a pickaxe (drops crushed ore — useful, see ores).
- It empties a hotbar WATER BUCKET while descending (even with allowWaterBucketFall false): keep buckets in main inventory.
## goto
- Long gotos from underground may do nothing (0 moved): do a short hop first, then `goto X Z` (GoalXZ) — 930-1400 blocks in ~8 min worked. Climb out of deep mines in 30-50 block steps; `surface` fails under water.
- goto into/through water: it dives and you drown. Never goto underwater targets; after any water trouble `move jump 2-3s` (+forward).
- Long gotos through dark caves killed a 3x in lava. Prefer surface routes; watch HP.
- Mangrove swamps trap it (roots/leaves in water): break leaves at head, repeat `move <dir> jump` (4 s per call) to land.
- goto to a BLOCK position breaks that block; target air. It leaves scaffold blocks in structures (broke PBF formation).
- A new `goto` overrides a running `mine`.
## sel (building/clearing)
- `sel 1 x y z`, `sel 2 x y z`, then `sel fill <block>` / `sel walls <block>` / `sel cleararea`. Placed a PBF ring layer in 4 s; fill+cleararea turns clay blocks into balls. 1-wide areas are reliable; 2-wide got stuck.
- `goto <block>` / `find` / `goto water` are refused by the arena.
