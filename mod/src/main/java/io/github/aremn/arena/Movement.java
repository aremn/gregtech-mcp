package io.github.aremn.arena;

import com.google.gson.JsonObject;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.registries.BuiltInRegistries;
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

    // ------------------------------------------------------------ walk_to: a short straight walk, no pathfinding

    static final double MAX_WALK = 16;
    private static Walk walking;

    private static final class Walk {
        final net.minecraft.world.phys.Vec3 target;
        final double within;
        final CompletableFuture<JsonObject> done = new CompletableFuture<>();
        final net.minecraft.world.phys.Vec3 start;
        int ticksLeft;
        int stillTicks;
        net.minecraft.world.phys.Vec3 lastPos;

        Walk(net.minecraft.world.phys.Vec3 target, double within, net.minecraft.world.phys.Vec3 start, int ticks) {
            this.target = target;
            this.within = within;
            this.start = start;
            this.ticksLeft = ticks;
            this.lastPos = start;
        }
    }

    /**
     * Turn towards x z and walk there in a straight line, jumping up single steps, like a player holding forward.
     * Up to 16 blocks. Stops at a drop deeper than 3 blocks, at lava or fire ahead, and when something blocks the way.
     */
    static CompletableFuture<JsonObject> walkTo(double x, double y, double z, double within) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = ScreenControl.requirePlayer(mc);
        if (mc.screen != null) {
            throw new IllegalStateException("close the open screen first");
        }
        if (holding != null || walking != null) {
            throw new IllegalStateException("already moving");
        }
        if (ArenaServer.baritoneLoaded() && BaritoneBridge.busy()) {
            throw new IllegalStateException("Baritone is moving you: baritone_stop first");
        }
        var target = new net.minecraft.world.phys.Vec3(x, y, z);
        double dist = Math.hypot(x - p.getX(), z - p.getZ());
        if (dist > MAX_WALK) {
            throw new IllegalArgumentException(String.format(Locale.ROOT, "%.0f blocks away; walk_to goes up to %.0f"
                    + " (use Baritone goto for longer ways)", dist, MAX_WALK));
        }
        walking = new Walk(target, Math.max(0.3, within), p.position(), (int) (dist * 8) + 60);
        return walking.done;
    }

    private static void stopWalk(LocalPlayer p, boolean ok, String why) {
        Minecraft mc = Minecraft.getInstance();
        mc.options.keyUp.setDown(false);
        mc.options.keyJump.setDown(false);
        Walk w = walking;
        walking = null;
        JsonObject o = new JsonObject();
        o.addProperty("ok", ok);
        o.addProperty("result", why);
        if (p != null) {
            var pos = p.position();
            o.addProperty("pos", String.format(Locale.ROOT, "%.1f %.1f %.1f", pos.x, pos.y, pos.z));
            o.addProperty("walked", Math.round(pos.distanceTo(w.start) * 10) / 10.0);
            o.addProperty("left", Math.round(Math.hypot(w.target.x - pos.x, w.target.z - pos.z) * 10) / 10.0);
        }
        w.done.complete(o);
    }

    private static void tickWalk(Minecraft mc, LocalPlayer p) {
        Walk w = walking;
        if (p == null || p.isDeadOrDying() || mc.screen != null) {
            stopWalk(p, false, "interrupted");
            return;
        }
        var pos = p.position();
        double dx = w.target.x - pos.x, dz = w.target.z - pos.z;
        double left = Math.hypot(dx, dz);
        if (left <= w.within) {
            stopWalk(p, true, "arrived");
            return;
        }
        if (--w.ticksLeft <= 0) {
            stopWalk(p, false, "took too long");
            return;
        }
        p.setYRot((float) (Math.toDegrees(Math.atan2(dz, dx)) - 90.0));
        p.setYHeadRot(p.getYRot());
        double sx = pos.x + dx / left * 0.9, sz = pos.z + dz / left * 0.9;
        var ahead = net.minecraft.core.BlockPos.containing(sx, pos.y, sz);
        var level = mc.level;
        // Lava or fire in the next cell or right beside it (lava flows in from the side: short-24h-1-6 walked into it).
        for (int ox = -1; ox <= 1; ox++) {
            for (int oz = -1; oz <= 1; oz++) {
                for (int dy = -1; dy <= 1; dy++) {
                    var at = ahead.offset(ox, dy, oz);
                    var st = level.getBlockState(at);
                    if (st.getFluidState().is(net.minecraft.tags.FluidTags.LAVA) || st.is(net.minecraft.tags.BlockTags.FIRE)) {
                        stopWalk(p, false, "lava or fire " + (ox == 0 && oz == 0 ? "ahead" : "beside the way")
                                + " at " + at.getX() + " " + at.getY() + " " + at.getZ());
                        return;
                    }
                }
            }
        }
        if (p.onGround()) {
            int drop = 0;
            while (drop <= 4 && level.getBlockState(ahead.below(drop + 1)).getCollisionShape(level, ahead.below(drop + 1)).isEmpty()
                    && level.getFluidState(ahead.below(drop + 1)).isEmpty()) {
                drop++;
            }
            var bottom = ahead.below(drop + 1);
            if (level.getFluidState(bottom).is(net.minecraft.tags.FluidTags.LAVA)) {  // lava is no floor
                stopWalk(p, false, "lava " + (drop + 1) + " blocks below the way at " + bottom.getX() + " "
                        + bottom.getY() + " " + bottom.getZ());
                return;
            }
            if (drop > 3) {
                stopWalk(p, false, "a drop of more than 3 blocks ahead at " + ahead.getX() + " " + ahead.getZ());
                return;
            }
        }
        if (Math.hypot(pos.x - w.lastPos.x, pos.z - w.lastPos.z) < 0.03) {  // jumping in place is not moving
            if (++w.stillTicks > 30) {
                var head = level.getBlockState(ahead.above());
                var feet = level.getBlockState(ahead);
                String what = !head.getCollisionShape(level, ahead.above()).isEmpty()
                        ? BuiltInRegistries.BLOCK.getKey(head.getBlock()) + " at head height"
                        : BuiltInRegistries.BLOCK.getKey(feet.getBlock()) + " (more than a step up)";
                stopWalk(p, false, "blocked by " + what + " at " + ahead.getX() + " " + ahead.getY() + " " + ahead.getZ());
                return;
            }
        } else {
            w.stillTicks = 0;
        }
        w.lastPos = pos;
        mc.options.keyUp.setDown(true);
        mc.options.keyJump.setDown(p.horizontalCollision && p.onGround());
    }

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        if (event.phase == TickEvent.Phase.END && walking != null) {
            tickWalk(Minecraft.getInstance(), Minecraft.getInstance().player);
            return;
        }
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
        return f.get(25, java.util.concurrent.TimeUnit.SECONDS);
    }
}
