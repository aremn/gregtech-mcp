package io.github.aremn.arena;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import net.minecraft.client.Minecraft;
import net.minecraft.client.server.IntegratedServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.storage.WorldData;
import net.minecraftforge.event.CommandEvent;
import net.minecraftforge.event.server.ServerStartingEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.TimeUnit;

/**
 * Authoritative, server-side view for the Referee. Read-only: it never changes the world.
 * Not exposed through MCP; the Player cannot see any of this.
 */
final class RefereeProbe {
    private static final List<String> COMMANDS = new ArrayList<>();

    private RefereeProbe() {
    }

    /** The commands of a world opened before in the same client are not of this one. */
    @SubscribeEvent
    public static void onServerStarting(ServerStartingEvent event) {
        synchronized (COMMANDS) {
            COMMANDS.clear();
        }
    }

    /** Every command executed on the integrated server, by anyone. A clean run has none. */
    @SubscribeEvent
    public static void onCommand(CommandEvent event) {
        String source = event.getParseResults().getContext().getSource().getTextName();
        String input = event.getParseResults().getReader().getString();
        synchronized (COMMANDS) {
            COMMANDS.add(source + ": " + input);
        }
    }

    static JsonObject snapshot() throws Exception {
        IntegratedServer server = Minecraft.getInstance().getSingleplayerServer();
        if (server == null) {
            JsonObject o = new JsonObject();
            o.addProperty("ok", true);
            o.addProperty("inWorld", false);
            return o;
        }
        return server.submit(() -> read(server)).get(10, TimeUnit.SECONDS);
    }

    private static JsonObject read(IntegratedServer server) {
        WorldData data = server.getWorldData();
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        o.addProperty("inWorld", true);
        o.addProperty("world", data.getLevelName());
        o.addProperty("difficulty", data.getDifficulty().getKey());
        o.addProperty("hardcore", data.isHardcore());
        o.addProperty("allowCommands", data.getAllowCommands());
        o.addProperty("keepInventory", server.getGameRules().getBoolean(net.minecraft.world.level.GameRules.RULE_KEEPINVENTORY));
        o.addProperty("gameTime", server.overworld().getGameTime());
        o.addProperty("paused", Minecraft.getInstance().isPaused());
        // Sanity check that the pack's datapacks loaded into this world.
        var recipes = server.getRecipeManager().getRecipes();
        o.addProperty("recipesTotal", recipes.size());
        o.addProperty("recipesGtceu", recipes.stream().filter(r -> r.getId().getNamespace().equals("gtceu")).count());

        JsonArray players = new JsonArray();
        for (ServerPlayer p : server.getPlayerList().getPlayers()) {
            JsonObject pj = new JsonObject();
            pj.addProperty("name", p.getGameProfile().getName());
            pj.addProperty("gameMode", p.gameMode.getGameModeForPlayer().getName());
            pj.addProperty("dimension", p.level().dimension().location().toString());
            pj.addProperty("x", Math.floor(p.getX()));
            pj.addProperty("y", Math.floor(p.getY()));
            pj.addProperty("z", Math.floor(p.getZ()));
            pj.addProperty("health", p.getHealth());
            pj.addProperty("dead", p.isDeadOrDying());
            pj.addProperty("deaths", p.getStats().getValue(net.minecraft.stats.Stats.CUSTOM.get(net.minecraft.stats.Stats.DEATHS)));
            JsonArray items = new JsonArray();
            Inventory inv = p.getInventory();
            for (int slot = 0; slot < inv.getContainerSize(); slot++) {
                ItemStack stack = inv.getItem(slot);
                if (!stack.isEmpty()) {
                    JsonObject item = StateReader.stack(stack);
                    item.addProperty("slot", slot);
                    items.add(item);
                }
            }
            pj.add("inventory", items);
            if (net.minecraftforge.fml.ModList.get().isLoaded("ftbquests")) {
                pj.add("questsCompleted", RefereeQuests.completed(p));
            }
            if (net.minecraftforge.fml.ModList.get().isLoaded("gtceu")) {
                pj.add("machinesWorking", RefereeMachines.working(p));
                pj.add("machineOutputs", RefereeMachines.outputs(p));
            }
            players.add(pj);
        }
        o.add("players", players);

        JsonArray commands = new JsonArray();
        synchronized (COMMANDS) {
            COMMANDS.forEach(commands::add);
        }
        o.add("commands", commands);
        o.add("teleports", Teleports.log());  // teleports and deletions, numbered (the file behind it is read on the client thread's lock)
        return o;
    }
}
