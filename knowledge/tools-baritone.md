# Baritone behaviour (run trial-5h-1)
- By default Baritone uses cobblestone as scaffold and wastes it. Run `set acceptableThrowawayItems minecraft:dirt,minecraft:granite,minecraft:diorite,minecraft:andesite,minecraft:netherrack` (probably needed again each episode).
- A GT hammer in the hotbar gets used as a pickaxe and wears out. Keep the hammer in the main inventory.
- `goto x y z` to a far or unloaded spot silently does nothing. Move in steps of about 15 blocks. `surface` works sometimes.
- `mine <id>` for ores you haven't seen: a long random branch mine that found nothing in 10+ min. With legitMineYLevel set, it wandered on the surface ("RunAwayFromMaintainY") and didn't dig. Only use `mine <ids>` once a vein has been seen or scanned.
- WORKED: `goto X 30 Z` (digs straight down) then `tunnel 3 3 300` (3x3 tunnel, slow but shows ores; scan filter "ore" every ~90 s).
