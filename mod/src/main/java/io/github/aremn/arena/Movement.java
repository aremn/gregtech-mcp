package io.github.aremn.arena;

import com.google.gson.JsonObject;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.concurrent.CompletableFuture;

/**
 * Holding movement keys for a while, like a player does: swim up (jump), step out of a hole, back off.
 * For when Baritone cannot find a path, e.g. under water.
 *
 * Neither this nor walk_to walks into certain death unless told to (`risky`): both stop before lava or fire next to
 * the way and before a drop of 4+ blocks (short-24h-1-7 died walking into lava with `move`). Sneaking keeps a player
 * on an edge only while the key is down, so a sneaking move lets go of the movement keys first and of sneak only once
 * the body stands still (short-24h-1-7 slid off a ledge into lava when all keys were released on the same tick).
 */
final class Movement {
    private static final int MAX_TICKS = 20 * 10;
    private static final int SETTLE_MAX_TICKS = 20;
    private static final double LOOK_AHEAD = 0.9;
    private static Hold holding;

    private Movement() {
    }

    private static final class Hold {
        final List<KeyMapping> keys;
        final int total;
        final CompletableFuture<JsonObject> done = new CompletableFuture<>();
        final Vec3 start;
        final boolean risky;
        final boolean sneak;
        final int forward;  // +1 forward, -1 back
        final int strafe;   // +1 left, -1 right
        int ticksLeft;
        int settling = -1;  // -1: keys held; otherwise ticks spent sneaking until the body stands still
        int stillTicks;
        String stopped;
        boolean interrupted;

        Hold(List<KeyMapping> keys, int ticks, Vec3 start, boolean risky, boolean sneak, int forward, int strafe) {
            this.keys = keys;
            this.total = ticks;
            this.ticksLeft = ticks;
            this.start = start;
            this.risky = risky;
            this.sneak = sneak;
            this.forward = forward;
            this.strafe = strafe;
        }

        boolean moves() {
            return forward != 0 || strafe != 0;
        }
    }

    /** keys: any of forward, back, left, right, jump, sneak, sprint; seconds up to 10. */
    static CompletableFuture<JsonObject> hold(String keysSpec, double seconds, boolean risky) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = ScreenControl.requirePlayer(mc);
        if (mc.screen != null) {
            throw new IllegalStateException("close the open screen first (" + mc.screen.getClass().getSimpleName() + " is open)");
        }
        requireFree();
        List<KeyMapping> keys = new ArrayList<>();
        int forward = 0, strafe = 0;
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
            switch (k) {
                case "forward" -> forward++;
                case "back" -> forward--;
                case "left" -> strafe++;
                case "right" -> strafe--;
                default -> {
                }
            }
        }
        int ticks = (int) Math.max(1, Math.min(MAX_TICKS, Math.round(seconds * 20)));
        dropAnswered(mc);
        holding = new Hold(keys, ticks, p.position(), risky, keys.contains(mc.options.keyShift),
                Integer.signum(forward), Integer.signum(strafe));
        holding.stopped = danger(mc, p, holding);
        if (holding.stopped != null) {
            settle(mc, holding);
        } else {
            keys.forEach(key -> key.setDown(true));
        }
        return holding.done;
    }

    /** A move that a pause cut short is answered at once and comes to rest after the pause: the next move may start. */
    private static void requireFree() {
        if (walking != null || (holding != null && !holding.done.isDone())) {
            throw new IllegalStateException("already moving");
        }
    }

    private static void dropAnswered(Minecraft mc) {
        if (holding != null) {
            mc.options.keyShift.setDown(false);
            holding = null;
        }
    }

    private static String danger(Minecraft mc, LocalPlayer p, Hold h) {
        Vec3 dir = h.sneak || h.risky ? null : direction(p, h);
        return dir == null ? null : dangerAhead(mc.level, p, dir);
    }

    /** The horizontal way the held keys move the body, as the game turns key input into motion (unit, or null). */
    private static Vec3 direction(LocalPlayer p, Hold h) {
        if (!h.moves()) {
            return null;
        }
        double yaw = Math.toRadians(p.getYRot());
        double sin = Math.sin(yaw), cos = Math.cos(yaw);
        double x = h.strafe * cos - h.forward * sin;
        double z = h.forward * cos + h.strafe * sin;
        double len = Math.hypot(x, z);
        return new Vec3(x / len, 0, z / len);
    }

    // ------------------------------------------------------------ what a player sees before stepping on

    private static boolean burns(Level level, BlockPos at) {
        var st = level.getBlockState(at);
        return st.getFluidState().is(net.minecraft.tags.FluidTags.LAVA) || st.is(net.minecraft.tags.BlockTags.FIRE);
    }

    /**
     * Why stepping on this way is deadly, or null: lava or fire in or right next to the cell the body enters (lava
     * flows in from the side: short-24h-1-6 walked into it), but only when the step brings the body closer to it, so
     * backing away from lava is never stopped; on the ground, a drop of 4+ blocks or lava at the bottom of a drop.
     * Water at the bottom of a drop breaks the fall and counts as floor.
     */
    static String dangerAhead(Level level, LocalPlayer p, Vec3 dir) {
        Vec3 pos = p.position();
        Vec3 next = pos.add(dir.scale(LOOK_AHEAD));
        BlockPos ahead = BlockPos.containing(next);
        for (int ox = -1; ox <= 1; ox++) {
            for (int oz = -1; oz <= 1; oz++) {
                for (int dy = -1; dy <= 1; dy++) {
                    BlockPos at = ahead.offset(ox, dy, oz);
                    if (!burns(level, at)) {
                        continue;
                    }
                    Vec3 c = Vec3.atCenterOf(at);
                    if (c.distanceTo(next) >= c.distanceTo(pos)) {
                        continue;  // not getting closer to it
                    }
                    String what = level.getFluidState(at).is(net.minecraft.tags.FluidTags.LAVA) ? "lava" : "fire";
                    return what + " " + (ox == 0 && oz == 0 ? "ahead" : "beside the way") + " at " + at.getX() + " "
                            + at.getY() + " " + at.getZ();
                }
            }
        }
        if (!p.onGround()) {
            return null;
        }
        // At an edge the body's middle is already over a hole that is one block wide, and `next` is behind it.
        // While a part of the body still stands on something after the step, it does not fall: it may step back.
        Vec3 step = dir.scale(LOOK_AHEAD / 3);
        String fall = deadlyFall(level, BlockPos.containing(pos.add(step)));
        return fall != null && !stands(level, p.getBoundingBox().move(step)) ? fall : deadlyFall(level, ahead);
    }

    /** A corner of the body is over a floor. The top of a wall that the body touches is no floor. */
    private static boolean stands(Level level, AABB body) {
        var box = body.deflate(0.05, 0, 0.05);
        for (double x : new double[]{box.minX, box.maxX}) {
            for (double z : new double[]{box.minZ, box.maxZ}) {
                BlockPos c = BlockPos.containing(x, box.minY, z);
                var inside = level.getBlockState(c).getCollisionShape(level, c);
                boolean wall = !inside.isEmpty() && c.getY() + inside.max(Direction.Axis.Y) > box.minY + 0.01;
                BlockPos under = BlockPos.containing(x, box.minY - 0.1, z);
                if (!wall && !level.getBlockState(under).getCollisionShape(level, under).isEmpty()) {
                    return true;
                }
            }
        }
        return false;
    }

    private static String deadlyFall(Level level, BlockPos from) {
        int drop = 0;
        while (drop <= 4 && level.getBlockState(from.below(drop + 1)).getCollisionShape(level, from.below(drop + 1)).isEmpty()
                && level.getFluidState(from.below(drop + 1)).isEmpty()) {
            drop++;
        }
        BlockPos bottom = from.below(drop + 1);
        if (level.getFluidState(bottom).is(net.minecraft.tags.FluidTags.LAVA)) {  // lava is no floor
            return "lava " + (drop + 1) + " blocks below the way at " + bottom.getX() + " " + bottom.getY() + " "
                    + bottom.getZ();
        }
        return drop > 3 ? "a drop of more than 3 blocks ahead at " + from.getX() + " " + from.getZ() : null;
    }

    /** Part of the body's footprint is over a drop of more than a block: what a player sees looking down. */
    static boolean atEdge(Level level, LocalPlayer p) {
        if (!p.onGround()) {
            return false;
        }
        var box = p.getBoundingBox().deflate(0.05, 0, 0.05);
        double y = box.minY - 0.1;
        for (double x : new double[]{box.minX, box.maxX}) {
            for (double z : new double[]{box.minZ, box.maxZ}) {
                BlockPos c = BlockPos.containing(x, y, z);
                if (level.getBlockState(c).getCollisionShape(level, c).isEmpty()
                        && level.getBlockState(c.below()).getCollisionShape(level, c.below()).isEmpty()) {
                    return true;
                }
            }
        }
        return false;
    }

    // ------------------------------------------------------------ walk_to: a short straight walk, no pathfinding

    static final double MAX_WALK = 16;
    private static Walk walking;

    private static final class Walk {
        final Vec3 target;
        final double within;
        final boolean risky;
        final CompletableFuture<JsonObject> done = new CompletableFuture<>();
        final Vec3 start;
        int ticksLeft;
        int stillTicks;
        Vec3 lastPos;

        Walk(Vec3 target, double within, boolean risky, Vec3 start, int ticks) {
            this.target = target;
            this.within = within;
            this.risky = risky;
            this.start = start;
            this.ticksLeft = ticks;
            this.lastPos = start;
        }
    }

    /**
     * Turn towards x z and walk there in a straight line, jumping up single steps, like a player holding forward.
     * Up to 16 blocks. Stops before lava or fire next to the way and at a drop deeper than 3 blocks (not with
     * `risky`), and when something blocks the way.
     */
    static CompletableFuture<JsonObject> walkTo(double x, double y, double z, double within, boolean risky) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = ScreenControl.requirePlayer(mc);
        if (mc.screen != null) {
            throw new IllegalStateException("close the open screen first");
        }
        requireFree();
        if (ArenaServer.baritoneLoaded() && BaritoneBridge.busy()) {
            throw new IllegalStateException("Baritone is moving you: baritone_stop first");
        }
        var target = new Vec3(x, y, z);
        double dist = Math.hypot(x - p.getX(), z - p.getZ());
        if (dist > MAX_WALK) {
            throw new IllegalArgumentException(String.format(Locale.ROOT, "%.0f blocks away; walk_to goes up to %.0f"
                    + " (use Baritone goto for longer ways)", dist, MAX_WALK));
        }
        dropAnswered(mc);
        walking = new Walk(target, Math.max(0.3, within), risky, p.position(), (int) (dist * 8) + 60);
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
        var level = mc.level;
        if (!w.risky) {
            String danger = dangerAhead(level, p, new Vec3(dx / left, 0, dz / left));
            if (danger != null) {
                stopWalk(p, false, "stopped: " + danger + "; walk again with risky=True if you mean to go there");
                return;
            }
        }
        var ahead = BlockPos.containing(pos.x + dx / left * LOOK_AHEAD, pos.y, pos.z + dz / left * LOOK_AHEAD);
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

    // ------------------------------------------------------------ the hold, tick by tick

    /** Lets go of every key but sneak, and keeps sneaking until the body stands still. */
    private static void settle(Minecraft mc, Hold h) {
        h.keys.forEach(key -> key.setDown(false));
        mc.options.keyShift.setDown(true);
        h.settling = 0;
    }

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        if (event.phase != TickEvent.Phase.END) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        if (walking != null) {
            tickWalk(mc, mc.player);
            return;
        }
        if (holding == null) {
            return;
        }
        Hold h = holding;
        LocalPlayer p = mc.player;
        if (p == null || p.isDeadOrDying()) {
            finish(mc, h, p);
            return;
        }
        if (h.settling >= 0) {
            if (mc.isPaused()) {
                answer(mc, h, p);  // nobody waits for the end of a pause
                return;  // sneak stays down: the body has not come to rest, it is frozen
            }
            mc.options.keyShift.setDown(true);  // the game polls the keys every tick
            Vec3 v = p.getDeltaMovement();
            h.stillTicks = Math.hypot(v.x, v.z) < 0.01 ? h.stillTicks + 1 : 0;
            if (h.stillTicks >= 3 || ++h.settling > SETTLE_MAX_TICKS) {
                finish(mc, h, p);
            }
            return;
        }
        if (mc.screen != null) {  // a pause too: the keys no longer reach the game
            h.interrupted = true;
            settle(mc, h);
            return;
        }
        h.stopped = danger(mc, p, h);
        if (h.stopped != null) {
            settle(mc, h);  // sneaking stops the slide at an edge
            return;
        }
        if (--h.ticksLeft > 0) {
            h.keys.forEach(key -> key.setDown(true));
            return;
        }
        if (h.sneak && h.moves()) {
            settle(mc, h);
            return;
        }
        finish(mc, h, p);
    }

    private static void finish(Minecraft mc, Hold h, LocalPlayer p) {
        h.keys.forEach(key -> key.setDown(false));
        mc.options.keyShift.setDown(false);
        holding = null;
        answer(mc, h, p);
    }

    /** The first answer counts, later ones are ignored. */
    private static void answer(Minecraft mc, Hold h, LocalPlayer p) {
        JsonObject o = new JsonObject();
        o.addProperty("ok", h.stopped == null && !h.interrupted);
        if (h.interrupted) {
            o.addProperty("result", "interrupted (screen opened or game paused)");
        }
        if (h.stopped != null) {
            o.addProperty("result", "stopped: " + h.stopped + "; move again with risky=True if you mean to go there");
        }
        o.addProperty("ticks", h.total - Math.max(0, h.ticksLeft));
        if (p != null) {
            var pos = p.position();
            o.addProperty("moved", Math.round(pos.distanceTo(h.start) * 10) / 10.0);
            o.addProperty("y", Math.round(pos.y * 10) / 10.0);
            o.addProperty("headInWater", p.isUnderWater());
            o.addProperty("air", p.getAirSupply());
            if (!p.isDeadOrDying() && atEdge(mc.level, p)) {
                o.addProperty("atEdge", true);
            }
        }
        h.done.complete(o);
    }

    static JsonObject await(CompletableFuture<JsonObject> f) throws Exception {
        return f.get(25, java.util.concurrent.TimeUnit.SECONDS);
    }
}
