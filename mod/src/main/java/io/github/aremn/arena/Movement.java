package io.github.aremn.arena;

import com.google.gson.JsonObject;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.concurrent.CompletableFuture;

/**
 * Holding movement keys for a while, like a player does: swim up (jump), step out of a hole, back off.
 * For when Baritone cannot find a path, e.g. under water.
 */
final class Movement {
    private static final int MAX_TICKS = 20 * 10;
    private static Hold holding;

    private Movement() {
    }

    private record Hold(List<KeyMapping> keys, int[] ticksLeft, int total, CompletableFuture<JsonObject> done,
                        net.minecraft.world.phys.Vec3 start) {
    }

    /** keys: any of forward, back, left, right, jump, sneak, sprint; seconds up to 10. */
    static CompletableFuture<JsonObject> hold(String keysSpec, double seconds) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = ScreenControl.requirePlayer(mc);
        if (mc.screen != null) {
            throw new IllegalStateException("close the open screen first (" + mc.screen.getClass().getSimpleName() + " is open)");
        }
        if (holding != null) {
            throw new IllegalStateException("already moving");
        }
        List<KeyMapping> keys = new ArrayList<>();
        for (String k : keysSpec.toLowerCase(Locale.ROOT).split("[ ,+]+")) {
            keys.add(switch (k) {
                case "forward" -> mc.options.keyUp;
                case "back" -> mc.options.keyDown;
                case "left" -> mc.options.keyLeft;
                case "right" -> mc.options.keyRight;
                case "jump", "up", "swim" -> mc.options.keyJump;
                case "sneak", "down" -> mc.options.keyShift;
                case "sprint" -> mc.options.keySprint;
                default -> throw new IllegalArgumentException("unknown key '" + k + "': use forward, back, left, right, jump, sneak, sprint");
            });
        }
        int ticks = (int) Math.max(1, Math.min(MAX_TICKS, Math.round(seconds * 20)));
        holding = new Hold(keys, new int[]{ticks}, ticks, new CompletableFuture<>(), p.position());
        keys.forEach(key -> key.setDown(true));
        return holding.done();
    }

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        if (event.phase != TickEvent.Phase.END || holding == null) {
            return;
        }
        Hold h = holding;
        LocalPlayer p = Minecraft.getInstance().player;
        boolean done = p == null || p.isDeadOrDying() || --h.ticksLeft()[0] <= 0;
        if (!done) {
            h.keys().forEach(key -> key.setDown(true));  // the game polls the keys every tick
            return;
        }
        h.keys().forEach(key -> key.setDown(false));
        holding = null;
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        o.addProperty("ticks", h.total() - Math.max(0, h.ticksLeft()[0]));
        if (p != null) {
            var pos = p.position();
            o.addProperty("moved", Math.round(pos.distanceTo(h.start()) * 10) / 10.0);
            o.addProperty("y", Math.round(pos.y * 10) / 10.0);
            o.addProperty("headInWater", p.isUnderWater());
            o.addProperty("air", p.getAirSupply());
        }
        h.done().complete(o);
    }

    static JsonObject await(CompletableFuture<JsonObject> f) throws Exception {
        return f.get(15, java.util.concurrent.TimeUnit.SECONDS);
    }
}
