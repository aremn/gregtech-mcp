# Steel via Primitive Blast Furnace (formed in trial-5h-3, pair-10h-1, pair-10h-2-a, short-24h-1)
## Materials chain
- Clay dust: macerator clay ball -> 1, clay BLOCK -> 4 (use blocks!), terracotta -> 4. Mortar: clay block -> 1. Brick dust: macerate bricks.
- brick dust + clay dust -> 2 fireclay dust. Compressor -> compressed fireclay (160 t). Furnace -> firebrick. 4 firebrick -> gtceu:firebricks. Need 32-33 blocks (~132 fireclay).
- Controller = hammer + 3 iron rods + 2 iron screws + iron plate + firebricks + screwdriver.
- Claim PBF quest 40DE888E6025C646 by HOLDING 32 firebricks blocks before building -> 128 oak logs.
## Clay sources
- Lush caves (short-24h-1: ~680 clay balls from one lush cave via a shaft). River bottoms (break from the bank). Quests: Steam Age 32 balls, Steam Macerator 32 dust. Badlands terracotta. Swamps.
## Structure
- 3x3x4: floor 9 firebricks; layers 2-4 ring of 8; controller middle of one side in layer 2 facing OUTWARD; center AIR.
- Build: `sel clear`, then sel 1/2 + `sel fill`/`sel walls gtceu:firebricks`. Controller: use_block on the block below its spot (face up).
## Operation
- 1 iron + 2 charcoal -> steel 90 s; WI faster; WI block + 2 charcoal blocks -> 9 steel / 360 s. Screen: in 0-2, out 3-5. Runs only while chunk loaded.
- short-24h-1: ~70 steel by ~620 min; steel was never the bottleneck later with loads of 15-45 iron + 2x charcoal each episode.
- Never right-click holding a wrench. Throw tiny dark ash out of outputs.
## Coke oven (charcoal supply; the ONLY charcoal source — furnaces don't make it)
- Coke oven bricks by HAND: compressed coke clay = 3 clay + 5 sand + brick form -> smelt -> coke oven brick.
- 3x3x3 hollow shell (26 bricks, `sel shell` ~7 s) + controller in a side center (placed on a neighbour brick's side face).
- Log -> 1 charcoal + creosote per 45 s; 64 logs ~48 min. Screen: in 0, out 1.
- Full creosote tank (32000 mB) STOPS it: pickaxe-break the controller (creosote lost, logs drop) and re-place it -> re-forms empty. Happens every few loads.
- Demand later is high (3-4 HP boilers + PBF + furnaces): build 2 coke ovens; fell birch forests with the GT axe (128 logs per trip).
## Demand to M2: ~70 steel. Iron: pyrite/magnetite/raw iron smelt 1:1; magnetite quest 32.
