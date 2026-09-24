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
