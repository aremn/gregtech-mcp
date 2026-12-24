package io.github.aremn.arena;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Container;
import net.minecraft.world.inventory.AbstractFurnaceMenu;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.server.ServerStartingEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.List;
import java.util.UUID;

/**
 * For the Referee: what the Player's base really produced, as server-side events. A GregTech machine finishing a
 * recipe (GtLedger, called from a mixin into GregTech's RecipeLogic), an item crafted, an item taken out of a
 * furnace. The Referee reads them with GET /referee/ledger?since=<seq> and keeps only aggregates.
 * Read-only: nothing here changes the world. Not exposed through MCP.
 *
 * The buffer is a ring: when the Referee does not read for a long time, the oldest events are dropped and counted.
 * Each world load starts a new buffer with a new boot id, so the Referee can tell a restarted client from a quiet one.
 */
final class RefereeLedger {
    static final int CAPACITY = 50_000;
    static final int MAX_PER_READ = 5_000;
    private static final Deque<JsonObject> EVENTS = new ArrayDeque<>();
    private static long seq;
    private static long dropped;
    private static String boot = UUID.randomUUID().toString();

    private RefereeLedger() {
    }

    static synchronized void add(JsonObject event) {
        event.addProperty("seq", ++seq);
        EVENTS.addLast(event);
        while (EVENTS.size() > CAPACITY) {
            EVENTS.removeFirst();
            dropped++;
        }
    }

    /** Lowers the count of the newest event: these items were not taken after all. */
    private static synchronized void takeBack(int count) {
        JsonObject last = EVENTS.getLast();
        last.addProperty("count", last.get("count").getAsInt() - count);
    }

    /** On the server thread, between two ticks: `takeBack` may still correct an event of the current one. */
    static JsonObject read(long since) throws Exception {
        var server = net.minecraft.client.Minecraft.getInstance().getSingleplayerServer();
        return server == null ? since(since)
                : server.submit(() -> since(since)).get(10, java.util.concurrent.TimeUnit.SECONDS);
    }

    /** Events after `since`, oldest first, at most MAX_PER_READ; `seq` is the newest the Player's world has made. */
    private static synchronized JsonObject since(long since) {
        JsonArray out = new JsonArray();
        for (JsonObject e : EVENTS) {
            if (e.get("seq").getAsLong() > since) {
                out.add(e);
                if (out.size() >= MAX_PER_READ) {
                    break;
                }
            }
        }
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        o.addProperty("boot", boot);
        o.addProperty("seq", seq);
        o.addProperty("dropped", dropped);
        o.add("events", out);
        return o;
    }

    /** A world is loading: a new record (the old one belonged to another world, or to this one before a restart). */
    @SubscribeEvent
    public static void onServerStarting(ServerStartingEvent event) {
        synchronized (RefereeLedger.class) {
            EVENTS.clear();
            seq = 0;
            dropped = 0;
            boot = UUID.randomUUID().toString();
        }
    }

    static JsonObject event(String type, ServerPlayer player) {
        JsonObject o = new JsonObject();
        o.addProperty("type", type);
        o.addProperty("gt", player.server.overworld().getGameTime());
        return o;
    }

    static String id(ItemStack stack) {
        return BuiltInRegistries.ITEM.getKey(stack.getItem()).toString();
    }

    /** Fired on both sides (the slots run on the client too); only the server's copy of the player counts. */
    @SubscribeEvent
    public static void onCrafted(PlayerEvent.ItemCraftedEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || event.getCrafting().isEmpty()) {
            return;
        }
        try {
            ItemStack result = event.getCrafting();
            List<ItemStack> inputs = new ArrayList<>();
            Container grid = event.getInventory();
            JsonArray ids = new JsonArray();
            for (int i = 0; i < grid.getContainerSize(); i++) {
                ItemStack s = grid.getItem(i);
                if (!s.isEmpty()) {
                    inputs.add(s);
                    ids.add(id(s));
                }
            }
            JsonObject o = event("craft", player);
            o.addProperty("item", id(result));
            o.addProperty("count", result.getCount());
            o.add("inputs", ids);
            // Reshaping one material (nuggets into an ingot, a block into ingots) makes nothing new.
            o.addProperty("remake", ArenaServer.gtLoaded() && GtLedger.remake(result, inputs));
            add(o);
        } catch (Throwable t) {
            ArenaMod.LOG.warn("ledger: craft event not recorded", t);
        }
    }

    /**
     * Taking items out of a furnace. On a shift-click the game fires this twice: with the whole stack, then with
     * what did not fit into the inventory and stayed in the furnace. The second one corrects the first.
     */
    @SubscribeEvent
    public static void onSmelted(PlayerEvent.ItemSmeltedEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || event.getSmelting().isEmpty()) {
            return;
        }
        if (player.containerMenu instanceof AbstractFurnaceMenu menu
                && menu.getSlot(AbstractFurnaceMenu.RESULT_SLOT).getItem() == event.getSmelting()) {
            takeBack(event.getSmelting().getCount());
            return;
        }
        JsonObject o = event("smelt", player);
        o.addProperty("item", id(event.getSmelting()));
        o.addProperty("count", event.getSmelting().getCount());
        add(o);
    }
}
