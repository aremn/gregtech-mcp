package io.github.aremn.arena;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.gregtechceu.gtceu.api.machine.MachineDefinition;
import com.gregtechceu.gtceu.api.machine.MultiblockMachineDefinition;
import com.gregtechceu.gtceu.api.pattern.MultiblockShapeInfo;
import com.gregtechceu.gtceu.api.registry.GTRegistries;
import com.lowdragmc.lowdraglib.utils.BlockInfo;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.Property;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * The recipe viewer's multiblock preview (EMI/JEI "Multiblock Info"): the structure a GT multiblock controller
 * needs, layer by layer, with a legend and the block count.
 */
final class Multiblocks {
    private static final String CHARS = "ABDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789";

    private Multiblocks() {
    }

    static JsonObject describe(String itemId, int variant) {
        MachineDefinition def = GTRegistries.MACHINES.get(new ResourceLocation(itemId));
        if (!(def instanceof MultiblockMachineDefinition mb)) {
            throw new IllegalArgumentException(itemId + " is not a multiblock controller");
        }
        List<MultiblockShapeInfo> shapes = mb.getMatchingShapes();
        if (shapes.isEmpty()) {
            throw new IllegalStateException("the recipe viewer has no preview for " + itemId);
        }
        int v = Math.max(0, Math.min(variant, shapes.size() - 1));
        BlockInfo[][][] blocks = shapes.get(v).getBlocks();

        Map<String, Character> legend = new LinkedHashMap<>();
        Map<String, Integer> counts = new LinkedHashMap<>();
        String controllerFacing = null;
        int sx = blocks.length, sy = blocks[0].length, sz = blocks[0][0].length;
        JsonArray layers = new JsonArray();
        for (int y = 0; y < sy; y++) {
            JsonArray rows = new JsonArray();
            for (int z = 0; z < sz; z++) {
                StringBuilder row = new StringBuilder();
                for (int x = 0; x < sx; x++) {
                    BlockState st = blocks[x][y][z] == null ? null : blocks[x][y][z].getBlockState();
                    if (st == null || st.isAir()) {
                        row.append('.');
                        continue;
                    }
                    String id = BuiltInRegistries.BLOCK.getKey(st.getBlock()).toString();
                    if (id.equals(itemId)) {
                        row.append('C');
                        controllerFacing = facing(st);
                    } else {
                        row.append(legend.computeIfAbsent(id, k -> CHARS.charAt(Math.min(legend.size(), CHARS.length() - 1))));
                    }
                    counts.merge(id, 1, Integer::sum);
                }
                rows.add(row.toString());
            }
            layers.add(rows);
        }

        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        o.addProperty("multiblock", itemId);
        o.addProperty("size", sx + " wide (x) x " + sy + " high x " + sz + " deep (z)");
        o.addProperty("reading", "layers bottom to top; in a layer, rows go north to south and characters west to east");
        JsonObject key = new JsonObject();
        key.addProperty("C", itemId + " (controller" + (controllerFacing != null ? ", front facing " + controllerFacing : "") + ")");
        key.addProperty(".", "air / anything");
        legend.forEach((id, c) -> key.addProperty(String.valueOf(c), id));
        o.add("legend", key);
        o.add("layers", layers);
        JsonObject need = new JsonObject();
        counts.forEach(need::addProperty);
        o.add("blocks", need);
        if (shapes.size() > 1) {
            o.addProperty("variants", shapes.size() + " (this is variant " + v + "; pass variant=<n> for others)");
        }
        return o;
    }

    private static String facing(BlockState st) {
        for (Property<?> p : st.getProperties()) {
            if (p.getName().equals("facing")) {
                return String.valueOf(st.getValue(p));
            }
        }
        return null;
    }
}
