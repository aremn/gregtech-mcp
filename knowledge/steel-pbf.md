# Steel via Primitive Blast Furnace (formed in trial-5h-3, pair-10h-1, pair-10h-2-a, short-24h-1)
## Materials chain
- Clay dust: macerator clay ball -> 1, clay BLOCK -> 4, terracotta -> 4. Brick dust: macerate bricks. brick dust + clay dust -> 2 fireclay dust -> compressor -> compressed fireclay -> furnace -> firebrick; 4 -> gtceu:firebricks. Need 32-33 blocks.
- Controller = hammer + 3 iron rods + 2 iron screws + iron plate + firebricks + screwdriver.
- Claim PBF quest 40DE888E6025C646 HOLDING 32 firebricks blocks before building -> 128 oak logs.
## Clay sources
- Lush caves (~680 balls from one, and 200 more later). River bottoms (underwater = drowning risk). Quests: Steam Age 32 balls, Steam Macerator 32 dust.
## Structure
- 3x3x4: floor 9 firebricks; layers 2-4 ring of 8; controller middle of one side in layer 2 facing OUTWARD; centre AIR. Build with `sel clear` then sel 1/2 + `sel fill`/`sel walls`.
## Operation
- iron + 2 charcoal -> steel 1800 t (90 s); WI + 2 charcoal 800 t; iron + 1 coke dust 1500 t. Screen: in 0-2, out 3-5. Runs only while chunk loaded AND (short-24h-1-4) only while the player is active.
- PBF can FREEZE ("working", progress stuck, mallet no help): pickaxe-break the controller, pick up items, re-place -> re-forms. Check progress every episode. Never right-click it holding a wrench. Throw tiny dark ash out of outputs. quick_move of charcoal doesn't enter: pick up stack + click slot 1.
- Session 4 steel use: ~10 steel/episode with loads of 30-60 iron; charcoal was the limiter, not iron.
## Charcoal (coke oven is the only early source; furnaces don't make it)
- Coke oven bricks by hand: compressed coke clay = 3 clay + 5 sand + brick form -> smelt. 3x3x3 hollow shell (26 bricks, `sel shell`) + controller in a side centre.
- Log -> 1 charcoal + 250-500 mB creosote, 45 s. 64 logs = 32000 mB = full tank -> oven STOPS. Drain every visit: click_tank with a STACK of empty buckets fills one per click (need free slots, else filled buckets drop). Creosote feeds HP liquid boilers (power).
- Reset if needed: break controller (fluid lost; logs drop inside the hollow — break a brick to get in), re-place.
- 1 coke oven = exactly 1 PBF's charcoal. For more steel build 2+ coke ovens; later LV PYROLYSE OVEN (16 logs -> 20 charcoal + 4000 creosote, 64 EU/t; needs maintenance, see mv-path).
- Logs: GT axe on birch forests ~65 logs per 4-min round; forests get exhausted (move on).
## Demand: ~70 steel to M2; M3 attempt used ~250 more (hulls, boilers, plates).
