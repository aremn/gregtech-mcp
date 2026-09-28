# Knowledge base

Lessons written by Players after earlier runs, for the *with experience* category.
One topic per `*.md` file. Runs record the commit of this folder they started from.

## Changes to rules and tools (from the arena developer, not lessons)

Lessons carry the run that taught them. Runs up to trial-24h-1 played under the **strict** rules and the older tools;
some of their advice no longer applies:

- **Pack rules since short-24h-1** (what the pack's author allows): keepInventory is on (a death costs no items) and
  `teleport` goes to your own marks: named marks (`set_mark`; `set_home` = the mark "home"), the last death point,
  the world spawn, places you have stood on, and veins on your map. New places are still reached on foot. Advice
  about walking home for hours or recovering items after a death was written without these.
- **`mine` only takes targets in sight** (about 10 blocks, line of sight) since short-24h-1. It no longer tunnels or
  wanders at `legitMineYLevel` looking for unseen ores; with nothing in sight it stops. Lines marked `[OUTDATED ...]`
  describe that removed search.
- Tools added during short-24h-1: `ore_map` (vein markers from broken surface rocks and ores), `item_info` (an item's
  tooltip), `trash_item` (delete items), `surface_map` (the land you have seen, 10 looks per episode), `transfer`
  (bulk moves into/out of a chest or machine), `chunk_load` (keep machines running while away), `set_mark` / `marks`,
  `set_circuit` (a machine's programmed circuit); `scan` lists plants (it did not before); alerts for a full
  inventory and for suffocating.
- Tools added after short-24h-1: `look` (turn your head; `move` then walks that way), `walk_to` (a straight walk of up
  to 16 blocks without Baritone; it stops at drops, lava and obstacles), `pickup` (collect drops nearby),
  `place_block` (put the held block into a cell; sneak=True to place against a chest or machine), and alerts
  MACHINE EXPLODED / EXPLOSION NEARBY.
- Baritone's builder (`sel fill/replace/walls/shell/cleararea`) is refused when lava is in or next to the selection
  (it walked into the lava it was filling in short-24h-1); use `place_block` there.
