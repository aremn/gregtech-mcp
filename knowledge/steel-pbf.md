# Steel via Primitive Blast Furnace (verified in run trial-5h-3)
## Materials chain
- Brick dust: brick item + mortar -> gtceu:small_brick_dust; 4 small -> brick_dust. (Brick BLOCK + mortar -> only 1 brick dust = same 4 bricks.) So 1 brick dust = 4 bricks.
- Clay dust: 4 clay balls -> clay block (2x2), + mortar -> clay dust.
- brick_dust + clay_dust -> 2 fireclay dust (crafting).
- LP steam compressor: fireclay dust -> compressed fireclay, 160 ticks. Furnace: compressed fireclay -> firebrick. 4 firebrick (2x2, no tool) -> firebricks block.
- PBF needs 32 firebricks blocks = 128 firebrick = 128 fireclay = 64 brick dust + 64 clay dust = ~256 bricks + ~256 clay balls (~512 clay balls). A lush cave clay pool gave 536 balls in 3 min.
- Mortar: 2 durability per grind; an iron mortar died after ~130 grinds. Budget 3+ mortars (2 iron + 5 smelted stone each).
- PBF controller: crafted from iron rods, screws, plate, with saw/screwdriver/hammer/file (check `recipe`).
## Structure
- 3x3 footprint, 4 high, firebricks blocks. Center column hollow in layers 2-4 (top open). Controller replaces the middle block of one side in layer 2, facing outward. Total 32 firebricks + controller.
- Clear the site with Baritone `sel 1` / `sel 2` / `sel cleararea`.
- Placing: build far side first, near side last; place top layers from outside standing 1 block higher. Placing the outer row first blocks line of sight to the inner tops. Remove Baritone's cobble scaffold from the site.
## Operation
- Open the controller with a pickaxe held (not the wrench). Steel = 1 iron ingot + 2 coal -> 1 steel, 1800 ticks (90 s). Output = menu slot 3 (quick_move). Coal from smelted raw coal worked; charcoal unverified.
- The PBF needs no steam and no fuel beyond the coal in the recipe.
## Timing
- In trial-5h-3 the chain from M1 to steel took ~200 min. The compressor was the bottleneck (one LP boiler: ~30 s per item; two boilers: full speed ~8 s). Start the chain right after M1 and run 2 boilers from the start.
