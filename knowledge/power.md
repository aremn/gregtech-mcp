# Steam -> EU power (verified short-24h-1 sessions 1-4; built a 3-turbine plant in session 4)
## Numbers
- LP solid boiler 6 mB/t steam; HP solid 15 mB/t; HP LIQUID boiler 30 mB/t. LV steam turbine eats up to 64 mB/t -> 32 EU/t (2 mB steam = 1 EU). Turbine idles below ~640 mB stored steam.
- GT recipe progress: +1 per powered tick, -2 per unpowered tick -> a machine needs supply > 2/3 of its EU/t or it never finishes (progress decays; inputs may be LOST on stall).
- Several machines on one small grid: all starve, none completes. Mallet-pause all but one (pause still fills its buffer). Stall trick: pause ~20 s until the buffer is full, unpause -> buffer covers a small deficit.
- LV machine buffer 2048 EU; LV energy hatch buffer 1024 EU, 2A in. A multiblock with >=2 energy hatches of its top tier gets tier+1 voltage (2 LV hatches -> 128 V, MV recipes like EBF Al 120 EU/t allowed).
- 1 HP solid boiler -> turbine ~7.5 EU/t; 2 liquid boilers on 1 turbine ~30 EU/t (enough for ONE 30 EU/t machine). 5 liquid boilers + 3 turbines measured ~45 EU/t delivered at the EBF — below the 80 EU/t the Al recipe needs (unverified whether more boilers would fix it).
## Fuel
- Solid boilers: charcoal/coal ONLY (reject logs, creosote). HP: 1 charcoal ~8 min; LP ~16 min. Lava bucket = 12.5x charcoal (recipe viewer).
- HP LIQUID boiler (id steam_boiler_lava_steel) = 7 steel plates + GLASS BLOCK + steel brick casing (5 WI plates + 3 brick blocks + hammer). Burns CREOSOTE (250 mB per 3600 t, ~75-100 mB/min EVEN WHEN IDLE). Coke oven makes 250-500 mB creosote per log, so creosote is free: charcoal goes to the PBF, creosote to the boilers. Best power route found.
- Large bronze boiler burns a charcoal in 20 t / creosote bucket in 80 t: useless.
- Liquid boiler screen: tank 0 = water, tank 2 = fuel.
## Water automation (the fix for endless bucket refills)
- PRIMITIVE PUMP multiblock (4x3x3: controller, pump hatch, 10 pump decks, 10 treated wood frames; treated planks = creosote bucket + 8 planks). In plains it refills ~16000 mB/min. Pump hatch auto-outputs to its FRONT (sneak+wrench the wanted face).
- Small wood fluid pipe = 1 plank + saw + mallet (30 mB/t, max 340 K: never touching a boiler's steam side). Pipe chain hatch -> boiler worked.
- Pipes and cables: a new pipe/cable links to the block clicked AND to neighbours whose side toward it is already open; open sides persist after the neighbour is broken. Wrench right-click on a pipe side opens it (1 dur). Placing a pipe by use_block on another thin pipe often fails: place_block sneak against the solid block below instead.
## Boiler safety
- Water BEFORE fuel. HP boilers keep boiling water while hot even unfueled and with full steam. A hot DRY boiler EXPLODES when watered (lost one) -> `machine` it right before every pour; hot+dry -> pickaxe-break and re-place cold. Keep water > fuel.
- Solid boilers at the old base ran dry between episodes and LV machines lost inputs mid-recipe. Automatic water + liquid fuel removes this.
## Layout rules
- Boilers push steam out of non-front faces into adjacent machines/turbines sideways and UP; an HP boiler placed ON TOP of a turbine did NOT feed it. Put boilers beside or below turbines. A liquid boiler with front up sent steam sideways into the turbine.
- Steam machines beside a turbine's boiler steal its steam; a new machine placed beside a boiler soaks up to 32000 mB into its tank first.
- Turbine outputs EU only from its FRONT. LV machines accepted power even on the face toward the cable (inputVoltage 32 seen with front toward cable).
- Tin cable = 1A; use double cables where turbines share a segment.
- CABLE LINKING that works: use_block ON an existing cable's face with a cable in hand (face must be visible) or place a cable by clicking a machine face -> links. Thin cable faces touching blocks are often "not visible": pre-open a side with the WIRE CUTTER while the neighbour cell is still air, then place the next piece. Separate turbine networks never merge by placement alone.
- A machine broken and re-placed in the same cell usually kept its cable link (once it did not).
## GT placement facing (s4 ep21)
- Placed machine FRONT = opposite of your current facing (yaw from last walk/look; place_block does not re-aim). Recipe: `look <opposite of wanted front>` then place_block. Eye far above -> front up/down. Fix any time with sneak+wrench on a visible face.
