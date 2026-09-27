# Nether trip (pair-10h-1 a/b, pair-10h-2-a)
- Why: SULFUR for rubber ingots (3 raw rubber dust + 1 sulfur). Need ~20-40.
- Flint & steel = small steel gear (2 steel rods + steel plate + hammer + wire cutter) + flint + small steel spring (saw + file + steel rod + wire cutter). Flint = mortar + gravel.
## Obsidian (10 needed)
- Natural: `mine obsidian` at legitMine -54 worked once (pair-10h-1-b) but in pair-10h-2-a ALWAYS "Unable to find any path" (obsidian next to fluid). Don't count on it.
- CASTING THAT WORKS (a, 11 obsidian in ~15 min): stand on SOLID floor, dig a 1-deep pit next to you; empty bucket on a lava source -> lava bucket; use_item lava aimed at the pit floor's top face; water bucket aimed at the far wall face just above the pit (water flows onto the lava -> obsidian); pick the water back up immediately; break the obsidian (diamond pick ~194 ticks); step into the pit to collect. Keep 1+ FREE inventory slot. 3 buckets help.
- DON'T: break blocks beside a dark lava pool (lava flows in -> death); make obsidian on top of a lava pool (the drop falls into lava). Aim water at a floor top face at y = blockTop (e.g. -54.99); aiming at a wall can put the source in your own head cell. use_block with a bucket returns "pass"; use use_item.
## Portal
- Frame with Baritone (a): `sel clear`, then sel 1/2 for bottom (2), each side column (3), top (2), `sel fill minecraft:obsidian` each (sel clear between). Light: flint&steel use_block on the bottom obsidian's top face. Enter: goto an interior cell + `wait 6`.
- By hand: use_block needs a visible face; pillar up; check `holding` (Baritone reshuffles hotbar).
## Sulfur
- [OUTDATED since short-24h-1: `mine` no longer searches blindly; it only takes targets in sight (~10 blocks), so this Y-level search does not happen any more] Nether `set legitMineYLevel 18-20`, `mine 2000 gtceu:netherrack_sulfur_ore gtceu:blackstone_sulfur_ore gtceu:basalt_sulfur_ore` -> 64-88 raw sulfur in ~4 min (3 runs). Raw sulfur smelts to sulfur dust.
- Note portal coords both sides. Junk: throw into the portal to delete it.
