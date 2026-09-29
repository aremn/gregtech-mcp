# Costliest mistakes (most recent first) — read before playing
## short-24h-1-4 (continuation session; ended player_idle at 613/1440 min)
- ENDED EPISODES EARLY AGAIN (ep27-31: 1-9 actions each "to save active time" while blocked) -> the run was KILLED as player_idle. Third time this campaign (794 idle, 1315 stalled, 613 idle). An episode must do real world work (mining, steel, boilers, building extra machines/power, exploring) even when the main goal is blocked. Never end an episode with a handful of actions.
- Invested ~400 min into the EBF before testing the maintenance hatch; no tool could press the hatch's fix button then (now `click_button`) -> the EBF sat idle. TEST THE RISKIEST UNKNOWN FIRST (maintenance screen, cable linking, power delivery) with a cheap prototype.
- Power plant underestimated: 5 liquid boilers/3 turbines ~45 EU/t vs 80 needed.
- Poured water into a hot boiler that had silently run dry -> EXPLODED (boiler lost). `machine` it right before pouring.
- Broke a machine with a FULL inventory -> the Chemical Reactor drop vanished. Free 2+ slots first. Also lost ~40% of pyrite running two 30 EU/t machines together (inputs lost on stall).
- Baritone moved the pickaxe out of the hotbar -> mined nothing for 200 s; dark tunnels made `mine` see nothing until torches were placed.
- PBF silently froze for many minutes; coke oven stopped at full creosote several times. Check both every episode.
## short-24h-1 session 1 (M2 at ~398 min; ended "stalled" at 1315/1440)
- Idle/early-ended episodes (circuit blocker before set_circuit existed) -> ~400 min lost, run killed twice.
- Post-M2 work had no BOM; built one blocker at a time. Do the full M3 BOM + power math right after M2 (mv-path, power).
- Died 3x in a Nether lava sea digging sulfur with sel tricks. Overworld sulfur routes exist (lv-path).
- Boilers ran dry+hot ~8 times; broke fluid-holding machines (lost rubber) and machines next to water (drops lost).
- Sugar cane search ~150 min; quest route (enchanted book -> paper -> 32 cane) fixed it.
- Died teleporting onto own open shaft; trashed 64 redstone (slot numbers shifted); deleted a plate mold.
- Episodes hit the ~300-call limit unnoticed (parallel calls each count).
## pair-10h-2 (6 deaths)
- Drowned in tunnels, lava beside a casting pool, steam vent, bucket into own cell. Base without water -> PBF never finished. Stale `sel` selections wrecked the base (`sel clear` first). Clay/obsidian/coal searches 40-150 min each.
## older
- Lava deaths on dark-cave gotos; ended episodes early "M2 unreachable"; placed hull before claiming Electronics #4; 22 blind tin probes; wrench right-click froze PBF.
