# Baritone behaviour (trial-5h-*, pair-5h-1, pair-10h-1, pair-10h-2)
## Settings each episode (may reset)
- `set acceptableThrowawayItems minecraft:cobbled_deepslate,minecraft:tuff,minecraft:cobblestone,minecraft:andesite,minecraft:granite,minecraft:diorite,minecraft:dirt`. It bridges/fills holes with these (b: it filled the base water pit).
- [OUTDATED since short-24h-1: `mine` no longer searches blindly; it only takes targets in sight (~10 blocks), so legitMineYLevel no longer steers a search] `set legitMineYLevel <y>`: 72 surface (logs, indicator rocks), 64 swamps/clay/lily pads, -20..30 lush caves, -25 Cu/iron, -30 redstone, -38..-42 diamond/graphite, 38 tin (b), 18-20 Nether sulfur. Wrong level = long useless runs.
- `set blockBreakAdditionalPenalty 6` reduces tunnelling on long gotos (b).
## mine
- `mine N <ids>`: N counts held matching items incl. junk drops -> it may stop at once (a: counted 128 deepslate dust). Use N 2000 and stop with baritone_stop.
- [OUTDATED since short-24h-1: `mine` no longer searches blindly; it only takes targets in sight (~10 blocks), with nothing in sight it now stops with "mine stopped: no target in sight"] Unseen targets -> GoalRunAwayFromMaintainY: runs 300-5000 blocks at that Y, through caves and UNDER OCEANS (a drowned; aquifers flood tunnels). Start far from oceans; watch alerts.
- Cached unreachable ores: walks toward them then "Unable to find any path". Move 300+ blocks away.
- Won't mine blocks touching fluid (natural obsidian, underwater clay/mud). Refuses machines.
- Legit `mine` burns picks fast: diamond pick ~100 dur per 2 min in deepslate; iron ~250 blocks; stone ~130. Carry spares + table + logs; it silently idles with no pick (and uses the GT hammer, which yields crushed ore).
- Logs: in jungle canopy/vines it gets stuck; use open forest or break_block trunks.
## goto
- Long gotos (>200 blocks) sometimes stop idle silently: re-issue in ~80-150 block hops. Long vertical gotos stall: hop ~12-14 y at a time (b). `surface` fails in caves/under water.
- Over water: `goto x y z` (GoalBlock) DIVES to the seabed -> drowning. Use `goto x z` (GoalXZ) which mostly swims at the surface, but it still dips: on each drowning alert baritone_stop + `move jump`. b crossed an ocean by waiting through alerts; risky.
- Escaping flooded tunnels: short diagonal-up GoalBlocks (x+6 y+7 z+6) worked; straight-up goto failed (a).
- Dark caves: long gotos through them led to lava (a HP 20->13; older run 3 deaths). b fell to death 3x on gotos near a deep shaft (cause unknown). Prefer surface routes.
- goto a block position breaks that block. A new goto overrides a running mine.
## sel (building/clearing)
- Selections accumulate until cleared and `sel fill/walls/cleararea` apply to ALL stored selections: both pair-10h-2 runs wrecked base/PBF with a selection left from episode 1. Since then the arena clears selections at each episode start; within an episode still `sel clear` before `sel 1`.
- `sel 1 x y z`, `sel 2 x y z`, `sel fill <block>` / `sel walls <block>` / `sel cleararea`: PBF layer in seconds; cleared a 4x3x5 room in 2 min; cleararea digs from where you stand (wait_idle says stuck but it works).
- It uses the best pickaxe in the HOTBAR, may swap items into the hotbar and place hotbar blocks; it empties hotbar water buckets. Keep valuables/buckets in main inventory.
- `goto <block name>` / `find` / `goto water` refused by the arena.
