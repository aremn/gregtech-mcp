# Changes to the Player's tools

Told to the Player once, at the start of a session (its planning episode and first episode), and only the entries
added since its previous session (huygens/changes.py). A brand-new run is told nothing.

How to add an entry, after changing tools: a heading `## <id>` with ids in order (e.g. `## 2026-09-30a`), then one
bullet per change, in the Player's terms: a tool added or removed, or something that now behaves differently.
Nothing about how the arena works inside. This text above the first entry is never shown.

## 2026-10-01a

- Quests no longer keep the session going: there is no quest rule and no countdown. Quests are the pack authors' hints and rewards.
- Milestones now mark what the base really produces, from the first tools, bronze and steel to sustained production at each voltage tier, and have new names: Stone tools, Bronze, Steam processing, Steel, LV processing, MV processing, HV processing, EV processing. They are awarded from what your machines, crafting and furnaces really produce.
- `run_info` shows the session, the episode, active time and budget, the milestones reached and the actions left in the episode; nothing else.

## 2026-10-01b

- `machine`: `energy.stored` is marked as the machine's own buffer (it stays full when the power is cut); new `receivedLastSecond`, `usedLastSecond` and a `power` line say whether energy arrives. `observe` also shows the EU received and used each second.
- `use_tool`: the reply also shows the sides of the GregTech block on the other side of that face (`neighbourNow`). A screwdriver on a side with a cover opens the cover's screen, and the reply includes its contents.
- `use_block`, `place_block` and `break_block` aim at a block's real shape: faces of thin cables and pipes that were refused as not visible from anywhere now work.
- `move` without sneak and `walk_to` stop before lava or fire next to the way and before a drop of 4+ blocks (water below is fine); `risky=True` goes on anyway. `move` with sneak keeps sneaking until you stand still, and `atEdge` says when part of you is over a drop.
- `baritone mine` stops after a few seconds when its targets are in sight but it cannot reach them ("mine stopped: targets in sight but no way to reach them"), so `wait_idle` returns at once. A `mine` command says right away in a `hint` when you have no axe for wood or no pickaxe for stone and ores.
- LAVA NEARBY names up to three lava cells. `break_block` refuses a block right next to lava such an alert named in this episode; `risky=True` breaks it anyway.
- `state` works while a danger is pending, like the other ways of getting safe.
- `ore_map`: veins of an ore are marked when you right-click a block of that ore (`use_block`) or break or right-click its surface rock; breaking an ore marks nothing. `use_block` on an ore now answers that the veins of that ore around it are marked.
- A boiler's note says a hot boiler uses water all the time and vents the steam it cannot store.
- `transfer` into a GregTech machine moves every matching stack; it used to move only the first one.
