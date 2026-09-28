# Costliest mistakes (most recent first) — read before playing
## short-24h-1 (M2 at ~398 min; then ~900 min without M3; ended "stalled" at 1315/1440)
- IDLING ENDS THE RUN. ep21-27 were ended early / idled (programmed circuit blocker) -> ~0 progress for ~400 min. The last episode "safe idle" with long waits -> run ended as STALLED at 1315 min. Never idle; always do world work (the run already ended once for player_idle at 794 before being resumed).
- Post-M2 work was unplanned: parts were built one blocker at a time (sulfur, copper, rubber, power, cables...). By 1250 min the EBF still lacked controller circuits, buses/hatches, invar casings, tin alloy fluid and power. Do the full BOM + power math for M3 right after M2 (see mv-path) and stock raw materials in bulk.
- Died 3x in the Nether sulfur lava sea (sel fill/cleararea tricks let lava back in). Get sulfur from pyrite/chalcopyrite (macerator byproduct, electrolyzer) instead.
- Boilers ran DRY + HOT ~8 times (HP boilers burn water even with a full steam tank). Each reset cost ~10-20 actions; one LP boiler drop was lost in water. Refill at every episode start and end; feed 1 charcoal at a time.
- Broke GT machines holding fluid (lost ~860 mB rubber) and next to water (lost an LP boiler and an LP extractor). Drain first; stand on dry ground.
- ~60 actions testing GUI clicks on programmed circuits before `set_circuit` existed. Once proven impossible, write it down and move on.
- Sugar cane search ~150 min for 4 canes; the quest route (enchanted book -> paper -> "Greg has struck again" 32 cane) was the fix.
- Died twice teleporting onto own open shaft; once opening a wall beside lava. Trashed 64 redstone (slot numbers shifted). Pickaxe outside hotbar -> Baritone mined nothing 9 min. Deleted a plate mold by mistake.
- Episodes hit the ~300-call limit unnoticed: parallel calls each count. Write notes by ~200 calls.
## pair-10h-2 (6 deaths; items then lost on death)
- Drowned in runaway tunnels; lava beside a casting pool; boiled in a steam vent; drowned pouring a bucket into own cell.
- BASE WITHOUT WATER -> PBF never finished. Base = surface + real water.
- Stale Baritone `sel` selections wrecked base/PBF. `sel clear` first.
- Clay ~150 min wandering; obsidian ~90 min; coal ~40 min; paper never found. Boilers fed logs/raw coal = idle.
## older
- Lava deaths on dark-cave gotos; ended episodes early "M2 unreachable"; placed hull before claiming Electronics #4; 22 blind tin probes; no diamonds -> no macerator; wrench right-click froze PBF.
