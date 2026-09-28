# Baritone behaviour
## mine (changed in short-24h-1)
- `mine N <ids>` only targets blocks IN SIGHT (~10 blocks); with none it stops "no target in sight". No more blind runaway searching; legitMineYLevel search is gone. Find veins by shaft probes (ores).
- It stops at "Have N valid items" (junk drops count) -> use big N. In dark tunnels re-issue after moving.
- Uses only HOTBAR tools: pickaxe in main inventory = mines nothing (lost 9 min, short-24h-1). Keep the pick in the hotbar.
- Picks: diamond ~2 dur per deepslate step; carry spares.
- Won't mine blocks touching fluid (underwater clay, natural obsidian). Gets stuck on tall rubber trees (can't pillar): stand at base and break_block, or GT axe.
- `mine 200 gtceu:rubber_leaves` works for saplings; `mine minecraft:sugar_cane` sees ~10 blocks only.
- While mining use `wait 120-240` (wait_idle returns early on alerts).
## goto
- Over/near water ends underwater -> use `goto x y z` of a dry block. Long gotos from a cluttered base get "stuck": step out first. Long gotos: hop 80-150 blocks; vertical ~15 y hops.
- Dark caves/lava: short hops, never blind.
- goto a block position breaks that block. A new goto overrides a running mine.
## sel (building)
- `sel clear` FIRST every time (stale selections wrecked bases in pair-10h-2). `sel 1`, `sel 2`, then `sel fill <block>` / `sel walls` / `sel shell` (hollow cube: coke oven 26 blocks in 7 s) / `sel cleararea`.
- It uses hotbar items, may swap items into the hotbar, empties hotbar water buckets.
## Settings
- `set acceptableThrowawayItems minecraft:cobbled_deepslate,minecraft:cobblestone,minecraft:dirt,...` (it fills holes/water with these). `set blockBreakAdditionalPenalty 6` reduces tunnelling.
- `goto <block name>`/`find`/`goto water` refused by the arena.
