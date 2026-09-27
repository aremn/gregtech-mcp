package io.github.aremn.arena;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import dev.ftb.mods.ftbchunks.api.ChunkTeamData;
import dev.ftb.mods.ftbchunks.api.ClaimResult;
import dev.ftb.mods.ftbchunks.api.ClaimedChunk;
import dev.ftb.mods.ftbchunks.api.FTBChunksAPI;
import dev.ftb.mods.ftblibrary.math.ChunkDimPos;
import net.minecraft.client.Minecraft;
import net.minecraft.server.level.ServerPlayer;

import java.util.concurrent.TimeUnit;

/**
 * FTB Chunks' claim and force-load, which a player does on the chunk map: machines in a force-loaded chunk keep running
 * while the player is away. Limited by the world's FTB Chunks config (max_force_loaded_chunks, 25 in this pack).
 * Only loaded when FTB Chunks is present.
 */
final class ChunkLoads {
    private ChunkLoads() {
    }

    /** action: load | unload | list; radius 0-2 chunks around the player's chunk (0 = just that chunk). */
    static JsonObject apply(String action, int radius) {
        var server = Minecraft.getInstance().getSingleplayerServer();
        if (server == null) {
            throw new IllegalStateException("not in a world");
        }
        int r = Math.max(0, Math.min(radius, 2));
        try {
            return server.submit(() -> {
                ServerPlayer sp = server.getPlayerList().getPlayers().get(0);
                if (!FTBChunksAPI.api().isManagerLoaded()) {
                    throw new IllegalStateException("chunk claiming is not ready yet");
                }
                ChunkTeamData data = FTBChunksAPI.api().getManager().getOrCreateData(sp);
                var source = sp.createCommandSourceStack();
                JsonObject o = new JsonObject();
                o.addProperty("ok", true);
                if (!action.equals("list")) {
                    int cx = sp.chunkPosition().x, cz = sp.chunkPosition().z;
                    JsonArray changed = new JsonArray();
                    JsonArray refused = new JsonArray();
                    for (int dx = -r; dx <= r; dx++) {
                        for (int dz = -r; dz <= r; dz++) {
                            ChunkDimPos pos = new ChunkDimPos(sp.level().dimension(), cx + dx, cz + dz);
                            ClaimResult res;
                            if (action.equals("load")) {
                                // force-loading needs the chunk claimed by the player's team first
                                ClaimedChunk owned = FTBChunksAPI.api().getManager().getChunk(pos);
                                ClaimResult claim = owned != null && owned.getTeamData() == data
                                        ? ClaimResult.success() : data.claim(source, pos, false);
                                res = claim.isSuccess() ? data.forceLoad(source, pos, false) : claim;
                            } else if (action.equals("unload")) {
                                res = data.unForceLoad(source, pos, false);
                            } else {
                                throw new IllegalArgumentException("action must be load, unload or list");
                            }
                            String where = "chunk " + pos.x() + "," + pos.z() + " (blocks " + (pos.x() << 4) + ".."
                                    + ((pos.x() << 4) + 15) + ", " + (pos.z() << 4) + ".." + ((pos.z() << 4) + 15) + ")";
                            if (res.isSuccess()) {
                                changed.add(where);
                            } else {
                                refused.add(where + ": " + res.getMessage().getString());
                            }
                        }
                    }
                    o.add(action.equals("load") ? "loaded" : "unloaded", changed);
                    if (!refused.isEmpty()) {
                        o.add("refused", refused);
                    }
                }
                JsonArray all = new JsonArray();
                for (ClaimedChunk c : data.getForceLoadedChunks()) {
                    all.add(c.getPos().dimension().location() + " chunk " + c.getPos().x() + "," + c.getPos().z()
                            + " (block " + ((c.getPos().x() << 4) + 8) + " " + ((c.getPos().z() << 4) + 8) + ")");
                }
                o.add("forceLoaded", all);
                o.addProperty("limit", data.getMaxForceLoadChunks());
                return o;
            }).get(10, TimeUnit.SECONDS);
        } catch (java.util.concurrent.ExecutionException e) {
            throw new IllegalStateException(e.getCause().getMessage(), e.getCause());
        } catch (Exception e) {
            throw new IllegalStateException("chunk loading failed: " + e);
        }
    }
}
