package io.github.aremn.arena;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.gregtechceu.gtceu.api.data.chemical.material.Material;
import com.gregtechceu.gtceu.api.data.worldgen.ores.GeneratedVeinMetadata;
import com.gregtechceu.gtceu.integration.map.cache.client.GTClientCache;
import net.minecraft.client.Minecraft;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

/**
 * The ore vein markers a player sees on the world map: GregTech records the veins of a material around a surface
 * rock of it the player breaks or right-clicks (minimap.surfaceRockProspectRange) and around an ore block of it the
 * player right-clicks (minimap.oreBlockProspectRange; breaking an ore marks nothing), and draws them on Xaero's map with the ores in
 * their tooltip. The arena hides the map from the screen, so this lists the same client-side records.
 * Only loaded when GregTech is present.
 */
final class GtVeins {
    private GtVeins() {
    }

    static JsonObject near(int radius) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.level == null) {
            throw new IllegalStateException("not in a world");
        }
        var here = mc.player.blockPosition();
        List<GeneratedVeinMetadata> veins = new ArrayList<>(
                GTClientCache.instance.getNearbyVeins(mc.level.dimension(), here, radius));
        veins.sort(Comparator.comparingDouble(v -> v.center().distSqr(here)));
        JsonArray list = new JsonArray();
        for (GeneratedVeinMetadata v : veins) {
            JsonObject o = new JsonObject();
            o.addProperty("vein", v.id().getPath());
            Set<String> ores = new LinkedHashSet<>();
            try {
                for (Material m : v.definition().veinGenerator().getAllMaterials()) {
                    ores.add(m.getName());
                }
            } catch (RuntimeException e) {
                // a vein type the client cannot resolve: the map shows it without a tooltip either
            }
            JsonArray oreList = new JsonArray();
            ores.forEach(oreList::add);
            o.add("ores", oreList);
            var c = v.center();
            o.addProperty("center", c.getX() + " " + c.getY() + " " + c.getZ());
            int dx = c.getX() - here.getX(), dz = c.getZ() - here.getZ();
            o.addProperty("distance", (int) Math.round(Math.hypot(dx, dz)));
            o.addProperty("direction", direction(dx, dz));
            if (v.depleted()) {
                o.addProperty("depleted", true);
            }
            list.add(o);
        }
        JsonObject out = new JsonObject();
        out.addProperty("ok", true);
        out.addProperty("radius", radius);
        out.add("veins", list);
        if (veins.isEmpty()) {
            out.addProperty("note", "no vein on your map within " + radius + " blocks; " + howToMark());
        }
        return out;
    }

    /** Blocks around a right-clicked ore whose veins get marked. */
    static int oreRange() {
        return com.gregtechceu.gtceu.config.ConfigHolder.INSTANCE.compat.minimap.oreBlockProspectRange;
    }

    /** How veins get onto the map, with the pack's ranges (-1 turns a way off). */
    static String howToMark() {
        var minimap = com.gregtechceu.gtceu.config.ConfigHolder.INSTANCE.compat.minimap;
        java.util.List<String> ways = new java.util.ArrayList<>();
        if (minimap.oreBlockProspectRange >= 0) {
            ways.add("right-clicking an ore block (use_block) marks the veins of that ore within "
                    + minimap.oreBlockProspectRange + " blocks of it (breaking an ore does not)");
        }
        if (minimap.surfaceRockProspectRange >= 0) {
            ways.add("breaking or right-clicking a surface rock marks the veins of its ore within "
                    + minimap.surfaceRockProspectRange + " blocks of it");
        }
        return ways.isEmpty() ? "veins are not marked on the map in this pack" : String.join("; ", ways);
    }

    /** Centres (x, z) of the veins on the map within `radius` blocks, for the surface map. */
    static java.util.List<int[]> centres(int radius) {
        Minecraft mc = Minecraft.getInstance();
        return GTClientCache.instance.getNearbyVeins(mc.level.dimension(), mc.player.blockPosition(), radius).stream()
                .map(v -> new int[]{v.center().getX(), v.center().getZ()}).toList();
    }

    /** A vein on the map whose centre is within 8 blocks (horizontally) of x z. */
    static boolean known(int x, int z) {
        Minecraft mc = Minecraft.getInstance();
        var near = GTClientCache.instance.getNearbyVeins(mc.level.dimension(), new net.minecraft.core.BlockPos(x, 0, z), 32);
        return near.stream().anyMatch(v -> Math.hypot(v.center().getX() - x, v.center().getZ() - z) <= 8);
    }

    private static String direction(int dx, int dz) {
        if (dx == 0 && dz == 0) {
            return "here";
        }
        String[] names = {"east", "south-east", "south", "south-west", "west", "north-west", "north", "north-east"};
        double angle = Math.toDegrees(Math.atan2(dz, dx));  // 0 = east, 90 = south (z grows southwards)
        return names[(int) Math.round(((angle % 360) + 360) % 360 / 45) % 8];
    }
}
