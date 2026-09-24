# Run trial-2h-2

Result: operator_stop after 18 active minutes (of 120), milestones T0 and M0, 2 quests, no deaths, no violations, official **no**.
First run recorded on video (720p, local only).

## Why it was stopped
The human watching the recording saw Baritone mine `gtceu:cassiterite_sand_ore` with a log in hand.
Cause, reproduced in a test world with the exact hotbar: the Player crafted a fresh stone pickaxe into the
main inventory (slot 34, the hotbar was full), and both pickaxes in the hotbar had 10/131 durability.
Baritone's `itemSaver` (enabled after trial-1h-1) skipped the worn ones and Baritone only takes tools
from the hotbar, so it fell back to slot 0 — a log.

## Fix
`itemSaver` off (tools are used until they break, as a player would), `allowInventory` on (Baritone moves the
best tool from the inventory into the hotbar). Verified: worn pickaxe in hotbar → used; no pickaxe in hotbar,
good one in the inventory → moved into the hotbar and used; ore drops.
