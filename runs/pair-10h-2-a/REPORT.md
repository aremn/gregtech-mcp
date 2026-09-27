# Run pair-10h-2-a (parallel pair pair-10h-2, slot 1)

Result: partner_ended after 584 active minutes (of 600), milestones T0, M0, M0.5, M1 and **M1.5 (steel at ~258
active minutes)**, 16 quests, 3 deaths, no violations, official **no**. Settings: 300 game actions per episode,
reasoning effort high, planning episode, category with experience (knowledge base b44f285, after pair-10h-1).
Random seed -2560932917234418802 (jungle). Played in parallel with pair-10h-2-b; both games held about 20 TPS.

## What happened
- Bronze at ~56 minutes, a steam alloy smelter running (M1) at ~89, base moved to the jungle at spawn.
- Steam macerator and compressor, primitive blast furnace built and **steel at ~258 minutes** (about 40 minutes later
  than pair-10h-1-a).
- After steel: coal found with a surface search, coke oven bricks, a long obsidian hunt (Baritone cannot path to
  natural obsidian, which always touches a fluid) solved by casting obsidian in a pit; Nether trip for sulfur.
- Rubber chain via the steam extractor (~490 minutes), tin cable and glass tubes by hand. M2 blocked on paper: no
  sugar cane found in the surface searches around the base.
- Three deaths, all gameplay: at ~159 minutes "boiled alive" (game log) standing in front of its steam
  macerator's vent, at ~262 minutes drowned when a Baritone `mine` tunnel broke into the sea floor, at ~347
  minutes in lava after breaking a block that held a lava pool back. Each cost the carried tools and ore.
- The run was stopped at 584 minutes because pair-10h-2-b ended as idle (see Tooling problems).

## Tooling problems
- **A pair run that ended on its own stopped its partner.** pair-10h-2-b quit with 19 minutes left and this run lost
  its last 16 minutes (the same happened in pair-10h-1). Fixed after the run: only an operator stop or a crash ends
  both runs.
- **Baritone selections persisted across episodes.** A `sel cleararea` in a later episode also cleared a selection
  left from episode 1 and wrecked the top of the blast furnace. Fixed after the run: the orchestrator runs
  `sel clear` at the start of every episode.
- **No cause in the death alert.** The Player had to guess why it died. Fixed after the run: the alert names the
  cause from the death message ("YOU ARE DEAD (fell from a high place)").
- **GregTech tool abilities were invisible.** The Player crafted hammer, file, saw, wrench and mortar for recipes,
  but had no tooltip to learn that a GT axe fells trees or a mining hammer mines 3x3. Added after the run:
  `item_info` returns the item's tooltip.

## Not a tooling problem
Deaths from tunnelling under the sea and breaking into lava, the obsidian detour and the missing sugar cane.
No hints were added.
