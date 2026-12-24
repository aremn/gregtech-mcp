package io.github.aremn.arena;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * What the player can see around them: blocks with at least one face open to air and a clear line
 * of sight from the eye. Nothing behind walls, nothing outside the radius.
 */
final class Surroundings {
    static final int MAX_RADIUS = 24;
    private static final int NEAREST_PER_TYPE = 3;
    private static final int MAX_TYPES = 40;
    private static final double NIGHT_VISION = 3.0;

    private Surroundings() {
    }

    private static final class Group {
        int count;
        final List<double[]> nearest = new ArrayList<>(); // x, y, z, distance
    }

    static JsonObject scan(int radius, String filter) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = ScreenControl.requirePlayer(mc);
        int r = Math.max(2, Math.min(radius, MAX_RADIUS));
        String f = filter == null || filter.isBlank() ? null : filter.toLowerCase();
        Vec3 eye = p.getEyePosition();
        BlockPos center = BlockPos.containing(eye);
        Map<String, Group> groups = new HashMap<>();
        BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
        int visibleTotal = 0;

        for (int dx = -r; dx <= r; dx++) {
            for (int dy = -r; dy <= r; dy++) {
                for (int dz = -r; dz <= r; dz++) {
                    if (dx * dx + dy * dy + dz * dz > r * r) {
                        continue;
                    }
                    pos.set(center.getX() + dx, center.getY() + dy, center.getZ() + dz);
                    BlockState state = mc.level.getBlockState(pos);
                    if (state.isAir()) {
                        continue;
                    }
                    String id = fluidName(state);
                    if (f != null && !id.contains(f)) {
                        continue;
                    }
                    double dist = Math.sqrt(dx * dx + dy * dy + dz * dz);
                    int light = exposedLight(mc, pos);
                    // Pitch-dark faces are invisible unless right next to you.
                    if (light < 0 || (light == 0 && dist > NIGHT_VISION) || !seen(mc, p, eye, pos.immutable())) {
                        continue;
                    }
                    visibleTotal++;
                    Group g = groups.computeIfAbsent(id, k -> new Group());
                    g.count++;
                    g.nearest.add(new double[]{pos.getX(), pos.getY(), pos.getZ(), dist});
                    if (g.nearest.size() > NEAREST_PER_TYPE) {
                        g.nearest.sort((a, b) -> Double.compare(a[3], b[3]));
                        g.nearest.remove(NEAREST_PER_TYPE);
                    }
                }
            }
        }

        List<Map.Entry<String, Group>> sorted = new ArrayList<>(groups.entrySet());
        sorted.sort((a, b) -> Double.compare(closest(a.getValue()), closest(b.getValue())));
        JsonArray list = new JsonArray();
        for (int i = 0; i < Math.min(MAX_TYPES, sorted.size()); i++) {
            Group g = sorted.get(i).getValue();
            g.nearest.sort((a, b) -> Double.compare(a[3], b[3]));
            JsonObject j = new JsonObject();
            j.addProperty("block", sorted.get(i).getKey());
            j.addProperty("visible", g.count);
            JsonArray near = new JsonArray();
            for (double[] n : g.nearest) {
                near.add((int) n[0] + " " + (int) n[1] + " " + (int) n[2]);
            }
            j.add("nearest", near);
            list.add(j);
        }
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        o.addProperty("radius", r);
        o.addProperty("from", center.getX() + " " + center.getY() + " " + center.getZ());
        o.addProperty("visibleBlocks", visibleTotal);
        if (sorted.size() > MAX_TYPES) {
            o.addProperty("note", (sorted.size() - MAX_TYPES) + " more block types not listed; use a filter");
        }
        o.add("blocks", list);
        return o;
    }

    /** Block id; water and lava say whether they are a source or flowing, which a player sees at a glance. */
    static String fluidName(BlockState state) {
        String id = BuiltInRegistries.BLOCK.getKey(state.getBlock()).toString();
        if (state.getBlock() instanceof net.minecraft.world.level.block.LiquidBlock) {
            return id + (state.getFluidState().isSource() ? " (source)" : " (flowing)");
        }
        return id;
    }

    private static double closest(Group g) {
        return g.nearest.stream().mapToDouble(n -> n[3]).min().orElse(Double.MAX_VALUE);
    }

    /** Brightest open face of the block (0-15), or -1 if every face is covered. */
    private static int exposedLight(Minecraft mc, BlockPos pos) {
        int best = -1;
        for (Direction d : Direction.values()) {
            BlockPos np = pos.relative(d);
            BlockState n = mc.level.getBlockState(np);
            if (n.isAir() || !n.canOcclude()) {
                best = Math.max(best, mc.level.getMaxLocalRawBrightness(np));
            }
        }
        return best;
    }

    /** Line of sight from the eye to the middle of the block's shape reaches this block first. */
    private static boolean seen(Minecraft mc, LocalPlayer p, Vec3 eye, BlockPos pos) {
        BlockState state = mc.level.getBlockState(pos);
        // Low blocks (surface rocks, carpets, young crops) lie below the centre of their cell.
        var shape = state.getShape(mc.level, pos);
        Vec3 target = shape.isEmpty() ? Vec3.atCenterOf(pos)
                : shape.bounds().getCenter().add(pos.getX(), pos.getY(), pos.getZ());
        // Water and lava are seen at their surface: the ray must be able to stop on fluids for them.
        boolean fluid = !state.getFluidState().isEmpty();
        // Plants (sugar cane, flowers, saplings, crops) have no collision, so the visual ray went through them and
        // they were never listed; for them the ray stops on their outline, as the eye does.
        boolean plant = !fluid && state.getCollisionShape(mc.level, pos).isEmpty();
        BlockHitResult hit = mc.level.clip(new ClipContext(eye, target,
                plant ? ClipContext.Block.OUTLINE : ClipContext.Block.VISUAL,
                fluid ? ClipContext.Fluid.ANY : ClipContext.Fluid.NONE, p));
        return hit.getType() == HitResult.Type.BLOCK && hit.getBlockPos().equals(pos);
    }
}
