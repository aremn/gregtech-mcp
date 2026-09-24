package io.github.aremn.arena;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;

import java.util.Set;
import java.util.TreeSet;

/**
 * What Jade shows about harvesting a block: which tools mine it, whether it needs the right tool to
 * drop anything, and whether the item in hand qualifies.
 */
final class Harvest {
    private Harvest() {
    }

    /** Tool kinds from the block's mineable/* tags: pickaxe, axe, shovel, hoe, wrench, ... */
    static Set<String> tools(BlockState state) {
        Set<String> tools = new TreeSet<>();
        state.getTags().forEach(tag -> {
            String path = tag.location().getPath();
            if (path.startsWith("mineable/")) {
                tools.add(path.substring("mineable/".length()));
            }
        });
        return tools;
    }

    static JsonObject describe(BlockState state, Player player) {
        JsonObject o = new JsonObject();
        JsonArray tools = new JsonArray();
        tools(state).forEach(tools::add);
        o.add("mineableWith", tools);
        o.addProperty("needsCorrectTool", state.requiresCorrectToolForDrops());
        if (player != null) {
            ItemStack held = player.getMainHandItem();
            o.addProperty("heldCanHarvest", player.hasCorrectToolForDrops(state));
            o.addProperty("heldSpeed", Math.round(held.getDestroySpeed(state) * 10) / 10.0);
        }
        return o;
    }
}
