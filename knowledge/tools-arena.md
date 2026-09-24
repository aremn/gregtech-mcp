# Arena tool usage (observed run trial-5h-1; tools may have changed since)
- Each episode had a limit of about 150 tool calls. Put several calls in one batch, don't poll again and again, and write notes early (the episode ends without warning).
- `craft` works from the inventory 2x2 grid or from an open crafting table.
- place_nearby FAILS in 1x1 shafts or enclosed spaces. Workaround: `use_block` with sneak=true on a face of an existing table/furnace places the held block against that face.
- Furnace menu slots: 0 input, 1 fuel, 2 output. Player main inv invSlot 9-35 -> menu 3-29; hotbar 0-8 -> menu 30-38. quick_move of logs goes to the FUEL slot, not the input slot.
- To open a furnace, stand next to it and target the block face (e.g. face up worked).
- `scan` is useless at NIGHT: it sees only about 3 blocks. Check dayTime first (0-12000 = day) before you scan the surface for trees or rocks.
- Underground, scan with filter "ore" to list GT ore blocks.
- Quest rewards can be claimed through the tools. "Iron, Iron, Iron!" gave 32 raw magnetite, which is worth claiming early.
- Quest IDs seen: Important Tools 2001CB4968D3E0A2, Onwards to Bronze 45969FFBF88F4FBB, Bronze 315DBB3B23F95E0D (may differ in other pack versions).
