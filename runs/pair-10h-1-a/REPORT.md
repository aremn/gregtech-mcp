# Run pair-10h-1-a (parallel pair pair-10h-1, slot 1)

Result: partner_ended after 551 active minutes (of 600), milestones T0, M0, M0.5, M1 and **M1.5 (steel at ~220
active minutes)**, 18 quests, 3 deaths, no violations, official **no**. Settings: 300 game actions per episode,
reasoning effort high, planning episode, category with experience (knowledge base after pair-5h-1). Random seed
3011205895553949026 (forest). Played in parallel with pair-10h-1-b; both games held about 20 TPS.

## What happened
- Bronze and a steam furnace (M1) in about 70 minutes, then a steam macerator and compressor: the blast furnace
  chain via the macerator (1:1 clay and brick dust).
- Steel at ~220 minutes, 50 minutes earlier than trial-5h-3.
- Towards LV: Nether portal and sulfur (~380), steam alloy smelter and extractor (~440–490), two basic circuits
  (~505), an LV hull and battery buffer (~510), but no LV machine running (M2).
- Three deaths: one during a long `wait_idle` while Baritone crossed a dark cave, one walking into lava with `move`
  while recovering the items, one more in lava deep underground.
- From ~530 minutes the Player judged M2 out of reach and ended its episodes at once (ten near-empty episodes); the
  run ended when pair-10h-1-b stopped as idle.

## Tooling problems
Fixed during the run (effective from the Player's next episode):
- `wait_idle` kept waiting through alerts; it now returns on drowning, lava, fire, low health or death.
- The Player used 10-second `move sneak` calls to let time pass; queued behind them, the orchestrator's health check
  timed out and the client was restarted as unreachable twice (09:00 and 09:40). MCP now sends calls one at a time,
  `move` is capped at 4 s and a `wait` tool lets time pass.

Fixed after the run:
- The mod's API serves requests on four threads, and the orchestrator waits 5 minutes before restarting a client
  whose process is alive.
- Restarting the client blocked the run for 30 minutes while the previous 8-hour video segment got its sound; this
  now happens in the background.
- Lava within two blocks is reported as an alert (`LAVA NEARBY`, direction and height).
- An episode without any world action counts as near-empty for the idle rule (the old call/time thresholds missed
  ten notes-only episodes).
- The game's JVM held 10–12.5 GB of heap and nearly exhausted the machine's memory (both clients were shrunk live
  with jcmd); launches now use a 6 GB cap and return free heap.

## Not a tooling problem
Long trips while machines at base stood still, and giving up on M2 early. No hints were added.
