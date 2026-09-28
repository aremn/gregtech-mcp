# LV (M2) — reached in short-24h-1 at ~398 min
## What counts
- An LV STEAM TURBINE placed on top of a working boiler, filling its 2048 EU buffer, counted as M2 (short-24h-1). Hulls/parts alone never counted.
- Turbine = 2 bronze NORMAL pipes + basic circuit + 2 tin rotors + LV hull + 2 LV motors + tin cable. So M2 costs 1 circuit + 1 hull + 2 motors.
## Paper (historic blocker)
- Paper = wood mallet + 3 paper dust + WATER BUCKET (table) -> 2 paper; bucket comes back EMPTY. Paper dust = 3 sugar cane + mortar -> 2; macerator: book 3, bookshelf 9, enchanted book 3.
- Worked: "Journey to the Nether" reward enchanted book -> 2 paper -> 1 circuit. Hold 4 paper -> "Greg has struck again" 76B70EF552B35779 -> 32 sugar cane. Wild cane: one 4-cane patch after ~1500 blocks.
- Cane farming: plant (use_block face up) on dirt at water level beside a RIVER; cane beside a dug hole vanished. Grows only while you are near.
## Recipes (verified)
- Basic circuit = 2 resistors + steel plate + 2 vacuum tubes + resin printed board + 3 red alloy cables.
  - Resistor x2 = 2 resin + 2 paper + 2 Cu wire + coal/charcoal dust.
  - Vacuum tube = 2 steel bolts + glass tube + 3 Cu wire. Glass tube = alloy smelter glass dust + ball mold.
  - Glass dust = hammer + glass block, or 8 quartz sand (sand + mortar) + 1 flint dust (table) -> 8, or macerate panes.
  - Printed board = resin board (wood plate + 2 resin) + 8 Cu wire. Wood plate = compressor(wood dust).
  - Red alloy = alloy smelter 1 Cu + 4 redstone.
- Rubber: rubber ingot = alloy smelter 3 raw rubber + 1 sulfur (200 t); rubber plate = 2 ingots + plate mold. Better: LV CHEMICAL REACTOR 9 raw rubber + 1 sulfur -> 1296 mB liquid rubber (16 EU/t x 600 t), then LV ASSEMBLER makes cables from wire + rubber fluid (assembler rubber tank = tank 0).
- Cable by hand = wire + rubber plate. Wire by hand: 2 ingots -> plate (hammer) -> wire (cutter). LV WIREMILL: 1 ingot -> 2 single wire (circuit 1) — far cheaper; 1 steel -> 8 fine wire (circuit 3); CuNi -> double wire (circuit 2). Double wire = 2 singles.
- LV hull = 2 WI plates + steel plate + 2 tin cables + LV casing (8 steel plates + wrench) -> ~18 steel.
- LV motor = 2 tin cables + 4 Cu wire + 2 iron rods + magnetic iron rod (iron rod + 4 redstone). Tin rotor = 4 tin plates + screw + ring + hammer + file + screwdriver.
- LV conveyor = 6 rubber plates + 2 motors + tin cable. LV piston, robot arm made for quests. LV wiremill = 4 motors + 2 tin cables + 2 circuits + hull. LV macerator = piston + motor + diamond + 3 tin cables + hull + 2 circuits. LV electric furnace = 2 circuits + 4 Cu double wire + hull + 2 tin cables.
## Electrical layout rules (verified short-24h-1)
- Turbine outputs EU only from its FRONT (sneak+wrench sets front). GT machines do NOT accept EU on their front face.
- Tin cable blocks connect ONLY on the face clicked when placing (cable placed against X connects to X; block placed against a cable face connects that face). Adjacent cables do NOT auto-connect. Placing a machine onto a cable's UP face was refused; use a cable SIDE face.
- Machine on top of turbine gets power if turbine front is up. HP boiler placed on top of turbine (turbine front not up) feeds steam down.
- CR stall fix: mallet-pause ~20 s (buffer fills to 2048), unpause -> buffer covers a small EU/t deficit.
## Quests on this path
- Electronics #1-#4 (#4 4B979482EF026BFF: HOLD 2 circuits + LV hull -> +1 circuit +1 hull; claim before placing).
- Steam Extractor 1436DB89E21264F3 -> +64 resin; Rubbering up 77EA56D16A9B3BFC -> 8 rubber sheets.
- First of Many Motors (hold 6 LV motors -> steel block). Piston quest -> 4 gears; Robot arm quest -> 1 circuit; Conveyor quest; Assembler quest -> 4 circuits + LV hull (great). Basic Electrolyzer -> +2 motors. Sapphire checkbox -> 12 green sapphire ore. "Basic Chemical Reactor" needs a rubber bucket (no reward).
## Schedule reality (short-24h-1)
- steel 206 -> coke oven 240 -> portal/sulfur 330 -> circuit+hull+turbine 398. Then LV machines: electrolyzer ~500, wiremill (lost, rebuilt ~1100), assembler ~930, CR ~1015. Sulfur, copper and rubber were the recurring bottlenecks.
