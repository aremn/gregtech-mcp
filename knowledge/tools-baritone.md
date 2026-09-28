# Baritone behaviour (short-24h-1 unless tagged)
## mine
- `mine N <ids>` only targets blocks IN SIGHT (~10 blocks, ~3 in dark tunnels); with none it stops "no target in sight". Re-issue after moving. Find veins by shaft probes (ores).
- Stops at "Have N valid items" (junk counts) -> use big N (400). While mining use `wait 180-240` (wait_idle returns early on alerts).
- Uses only HOTBAR tools: pickaxe in main inventory = mines nothing. Keep pick in hotbar; carry throwaway blocks for bridging.
- Won't mine blocks touching fluid (underwater clay, natural obsidian). Gets stuck on tall rubber trees: break_block the bottom log with a GT axe.
- `mine 200 gtceu:rubber_leaves` works for saplings; `mine 24 stone` for cobble.
## goto
- Near water ends underwater -> `goto x y z` of a dry block. Long gotos from a cluttered base get stuck: step out first; hop 80-150 blocks; vertical ~15 y hops. `goto` onto a block position breaks that block.
- Dark caves/lava: short hops, never blind. Baritone walked into lava during Nether lava work (death).
## sel (building)
- `sel clear` FIRST every time. `sel 1`, `sel 2`, then `sel fill <block>` / `sel walls` / `sel shell` (coke oven 26 blocks in 7 s) / `sel replace <from> <to>` / `sel cleararea`. Uses hotbar items, may empty hotbar water buckets.
- Using sel to fill/clear lava areas: worked once, killed the player twice. Avoid.
## Settings
- `set acceptableThrowawayItems ...`, `set blockBreakAdditionalPenalty 6`. `goto <block name>`/`find`/`goto water` refused by the arena.
