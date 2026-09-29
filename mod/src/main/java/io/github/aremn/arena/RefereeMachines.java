package io.github.aremn.arena;

import com.google.gson.JsonArray;
import com.gregtechceu.gtceu.api.machine.MetaMachine;
import com.gregtechceu.gtceu.api.machine.feature.IRecipeLogicMachine;
import com.gregtechceu.gtceu.api.machine.steam.SteamBoilerMachine;
import com.gregtechceu.gtceu.api.machine.IMachineBlockEntity;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.chunk.LevelChunk;

import java.util.Set;
import java.util.TreeSet;

/**
 * For the Referee: GregTech machines near the player that are running a recipe right now.
 * Milestones like "a steam machine did work" or "an LV machine did work" are checked against this.
 * Only loaded when GTCEu is present.
 */
final class RefereeMachines {
    private static final int CHUNK_RADIUS = 4;

    private RefereeMachines() {
    }

    /**
     * Item types lying in the output slots of GregTech machines near the player (a multiblock's output bus
     * included). Progress that stays in a machine (short-24h-1-5: aluminium ingots in the blast furnace's output
     * bus) is progress too; the stall rule did not see it.
     */
    static JsonArray outputs(ServerPlayer player) {
        ServerLevel level = player.serverLevel();
        Set<String> ids = new TreeSet<>();
        int cx = player.chunkPosition().x, cz = player.chunkPosition().z;
        for (int dx = -CHUNK_RADIUS; dx <= CHUNK_RADIUS; dx++) {
            for (int dz = -CHUNK_RADIUS; dz <= CHUNK_RADIUS; dz++) {
                LevelChunk chunk = level.getChunkSource().getChunkNow(cx + dx, cz + dz);
                if (chunk == null) {
                    continue;
                }
                for (BlockEntity be : chunk.getBlockEntities().values()) {
                    if (!(be instanceof IMachineBlockEntity holder)) {
                        continue;
                    }
                    for (var trait : holder.getMetaMachine().getTraits()) {
                        if (trait instanceof com.gregtechceu.gtceu.api.machine.trait.NotifiableItemStackHandler h
                                && h.getHandlerIO() == com.gregtechceu.gtceu.api.capability.recipe.IO.OUT) {
                            for (int i = 0; i < h.getSlots(); i++) {
                                var stack = h.getStackInSlot(i);
                                if (!stack.isEmpty()) {
                                    ids.add(net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(stack.getItem())
                                            .toString());
                                }
                            }
                        }
                    }
                }
            }
        }
        JsonArray out = new JsonArray();
        ids.forEach(out::add);
        return out;
    }

    static JsonArray working(ServerPlayer player) {
        ServerLevel level = player.serverLevel();
        Set<String> ids = new TreeSet<>();
        int cx = player.chunkPosition().x, cz = player.chunkPosition().z;
        for (int dx = -CHUNK_RADIUS; dx <= CHUNK_RADIUS; dx++) {
            for (int dz = -CHUNK_RADIUS; dz <= CHUNK_RADIUS; dz++) {
                // Only chunks that are already loaded: the referee must never cause generation.
                LevelChunk chunk = level.getChunkSource().getChunkNow(cx + dx, cz + dz);
                if (chunk == null) {
                    continue;
                }
                for (BlockEntity be : chunk.getBlockEntities().values()) {
                    if (!(be instanceof IMachineBlockEntity holder)) {
                        continue;
                    }
                    MetaMachine m = holder.getMetaMachine();
                    boolean working = m instanceof IRecipeLogicMachine rlm && rlm.getRecipeLogic().isWorking();
                    // A burning boiler is "working" too, but it is not a processing machine.
                    if (working) {
                        ids.add(m.getDefinition().getId() + (m instanceof SteamBoilerMachine ? " (boiler)" : ""));
                    }
                }
            }
        }
        JsonArray out = new JsonArray();
        ids.forEach(out::add);
        return out;
    }
}
