# Run pair-10h-2-b (parallel pair pair-10h-2, slot 2)

Result: player_idle after 582 active minutes (of 600), milestones T0, M0, M0.5 and M1 (a steam furnace at ~53
active minutes), 15 quests, 4 deaths, no violations, official **no**. Same settings and knowledge base as
pair-10h-2-a. Random seed 3312800059158802892 (frozen peaks; the first base was underground at y -12).

## What happened
- The fastest start so far: bronze at ~37 minutes and a steam furnace (M1) at ~53.
- Then no milestone for 530 minutes. The blast furnace needs clay; none was near the base. Two long expeditions
  (a frozen ocean, a badlands, a swamp about 6600 blocks away) with blind Baritone `mine` searches that wandered or
  failed, and a walk home that wore out two pickaxes.
- Water was the recurring blocker: the base's water trench was lost three times (emptied by the Player, bridged over
  with cobblestone by Baritone once the pit was empty, and scooped dry), and each loss stalled the boiler and the
  compressor.
- Four deaths. At ~132 minutes it drowned at the base after pouring a bucket onto itself. At ~363–365 minutes it
  died three times in two minutes, each "fell from a high place" (game log): once right after a Baritone `goto`
  up a 178-block shaft, twice on Baritone's route from the world spawn back to the items. Everything it carried
  (clay, terracotta, diamonds, tools) was lost.
- A stale Baritone selection from episode 1 wrecked the base (chest, crafting table, macerator, both boilers) in
  episode 8.
- Compressor and blast furnace controller were in place by ~550 minutes, 22 firebrick blocks short. With 19 minutes
  left the Player judged steel out of reach and ended its episodes at once; the idle rule ended the run.

## Tooling problems
- **Baritone selections persisted across episodes** and wrecked the base (see above). Fixed after the run: the
  orchestrator runs `sel clear` at the start of every episode.
- **This run's end stopped its partner** 16 minutes early. Fixed after the run: only an operator stop or a crash
  ends both runs.
- **No cause in the death alert.** Fixed after the run: the alert names the cause.
- **The three falls are not explained.** Replaying the route from the world spawn to the death point (three times
  on a fresh world with the same seed with and without items, twice in a copy of this run's world) never hurt the
  player; TPS was normal. Open: the next such death will carry its cause in the alert.

## Not a tooling problem
The missing clay and water near an underground base, the drowning with the bucket, the long expeditions.
No hints were added.
