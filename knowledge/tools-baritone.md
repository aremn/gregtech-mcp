# Baritone behaviour (short-24h-1 sessions unless tagged)
## mine
- `mine N <full ids>` (minecraft:birch_log, gtceu:rubber_log) only targets blocks IN SIGHT (~10 blocks; ~3 in DARK tunnels -> place torches, then 10-16). Stops "no target in sight" -> re-issue after moving.
- Stops at "Have N valid items" (inventory total) -> use big N (400). While mining use `wait 180-240`.
- Uses only HOTBAR tools and can itself move the pickaxe into main inventory (then mines nothing). `set allowInventory false` (re-set each session) + tool in hotbar 0; re-check hotbar after mining.
- Log trips: saplings/sticks fill the inventory every ~60 logs -> free 4+ slots first.
- Won't mine blocks touching fluid. Gets stuck on tall trees: break_block the bottom log with a GT axe.
- `sel cleararea` through a vein: ~1 pick dur per block; only worth it in dense cores.
## goto
- Near water ends underwater -> `goto x y z` of a dry block; Baritone swims into deep rivers. Long gotos from a cluttered base get stuck: step out / teleport. `goto` onto a block position breaks it.
- Dark caves/lava: short hops, never blind.
## sel (building)
- `sel clear` FIRST every time. `sel 1`, `sel 2`, then `sel fill`/`walls`/`shell` (coke oven in 7 s)/`replace`/`cleararea`. Uses hotbar items.
- Using sel to fill/clear lava: killed the player repeatedly. Avoid.
## Settings
- `set acceptableThrowawayItems ...`, `set blockBreakAdditionalPenalty 6`. `goto <block name>`/`find`/`goto water` refused by the arena.
