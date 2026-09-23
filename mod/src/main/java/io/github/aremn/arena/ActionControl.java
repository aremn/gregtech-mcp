package io.github.aremn.arena;

import com.google.gson.JsonObject;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.protocol.game.ServerboundSetCarriedItemPacket;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;

import java.util.concurrent.CompletableFuture;
import java.util.concurrent.TimeUnit;

/**
 * Direct hands: hotbar selection, right-click on a block face, breaking a block.
 * Same rules as a player: within reach, and only faces the player can actually see.
 */
final class ActionControl {
    private static final int BREAK_TIMEOUT_TICKS = 20 * 30;
    private static BreakTask breaking;

    private ActionControl() {
    }

    private record BreakTask(BlockPos pos, Direction face, CompletableFuture<JsonObject> done, int[] ticks) {
    }

    static JsonObject selectSlot(int slot) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = ScreenControl.requirePlayer(mc);
        if (slot < 0 || slot > 8) {
            throw new IllegalArgumentException("hotbar slot must be 0-8");
        }
        p.getInventory().selected = slot;
        mc.getConnection().send(new ServerboundSetCarriedItemPacket(slot));
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        o.addProperty("selectedSlot", slot);
        o.add("holding", p.getMainHandItem().isEmpty() ? null : StateReader.stack(p.getMainHandItem()));
        return o;
    }

    /** Right-click a block face with the held item: opens machines/tables, places blocks against the face. */
    static JsonObject useBlock(int x, int y, int z, String faceName) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = ScreenControl.requirePlayer(mc);
        if (mc.screen != null) {
            throw new IllegalStateException("close the open screen first");
        }
        BlockPos pos = new BlockPos(x, y, z);
        Direction face = face(faceName);
        Vec3 hit = Vec3.atCenterOf(pos).add(Vec3.atLowerCornerOf(face.getNormal()).scale(0.5));
        requireReachable(mc, p, pos, face, hit);
        look(p, hit);
        InteractionResult r = mc.gameMode.useItemOn(p, InteractionHand.MAIN_HAND, new BlockHitResult(hit, face, pos, false));
        if (r.shouldSwing()) {
            p.swing(InteractionHand.MAIN_HAND);
        }
        JsonObject o = new JsonObject();
        o.addProperty("ok", r.consumesAction());
        o.addProperty("result", r.name().toLowerCase());
        o.addProperty("screen", mc.screen == null ? null : mc.screen.getClass().getSimpleName());
        return o;
    }

    /** Starts breaking a block; the returned future completes when it is gone or after a timeout. */
    static CompletableFuture<JsonObject> breakBlock(int x, int y, int z) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = ScreenControl.requirePlayer(mc);
        if (mc.screen != null) {
            throw new IllegalStateException("close the open screen first");
        }
        if (breaking != null) {
            throw new IllegalStateException("already breaking a block");
        }
        BlockPos pos = new BlockPos(x, y, z);
        if (mc.level.getBlockState(pos).isAir()) {
            throw new IllegalArgumentException("there is no block at " + x + " " + y + " " + z);
        }
        Direction face = visibleFace(mc, p, pos);
        if (face == null) {
            throw new IllegalArgumentException("block is out of reach or not visible from here");
        }
        breaking = new BreakTask(pos, face, new CompletableFuture<>(), new int[]{0});
        return breaking.done();
    }

    /** Drives the break task one tick at a time, exactly like holding the attack button. */
    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        if (event.phase != TickEvent.Phase.END || breaking == null) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        BreakTask t = breaking;
        LocalPlayer p = mc.player;
        if (p == null || mc.level == null || mc.screen != null) {
            finish(t, false, "interrupted (screen opened or world left)");
            return;
        }
        String id = BuiltInRegistries.BLOCK.getKey(mc.level.getBlockState(t.pos()).getBlock()).toString();
        if (mc.level.getBlockState(t.pos()).isAir()) {
            finish(t, true, "broken");
            return;
        }
        if (++t.ticks()[0] > BREAK_TIMEOUT_TICKS) {
            finish(t, false, "gave up after 30 s: " + id + " may need a better tool");
            return;
        }
        look(p, Vec3.atCenterOf(t.pos()));
        mc.gameMode.continueDestroyBlock(t.pos(), t.face());
        p.swing(InteractionHand.MAIN_HAND);
    }

    private static void finish(BreakTask t, boolean ok, String what) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.gameMode != null) {
            mc.gameMode.stopDestroyBlock();
        }
        breaking = null;
        JsonObject o = new JsonObject();
        o.addProperty("ok", ok);
        o.addProperty("result", what);
        o.addProperty("ticks", t.ticks()[0]);
        t.done().complete(o);
    }

    static JsonObject await(CompletableFuture<JsonObject> f) throws Exception {
        return f.get(35, TimeUnit.SECONDS);
    }

    // ------------------------------------------------------------ reach and sight

    private static void requireReachable(Minecraft mc, LocalPlayer p, BlockPos pos, Direction face, Vec3 hit) {
        Vec3 eye = p.getEyePosition();
        if (eye.distanceTo(hit) > p.getBlockReach()) {
            throw new IllegalArgumentException(String.format("out of reach: %.1f blocks, reach is %.1f", eye.distanceTo(hit), p.getBlockReach()));
        }
        BlockHitResult seen = mc.level.clip(new ClipContext(eye, hit.add(Vec3.atLowerCornerOf(face.getNormal()).scale(-0.01)),
                ClipContext.Block.OUTLINE, ClipContext.Fluid.NONE, p));
        if (seen.getType() != HitResult.Type.BLOCK || !seen.getBlockPos().equals(pos)) {
            throw new IllegalArgumentException("that face is not visible from here (something is in the way)");
        }
    }

    /** The first face of the block the player can see within reach, or null. */
    private static Direction visibleFace(Minecraft mc, LocalPlayer p, BlockPos pos) {
        Vec3 eye = p.getEyePosition();
        Direction best = null;
        double bestDist = Double.MAX_VALUE;
        for (Direction d : Direction.values()) {
            Vec3 hit = Vec3.atCenterOf(pos).add(Vec3.atLowerCornerOf(d.getNormal()).scale(0.5));
            double dist = eye.distanceTo(hit);
            if (dist > p.getBlockReach() || dist >= bestDist) {
                continue;
            }
            BlockHitResult seen = mc.level.clip(new ClipContext(eye, hit.add(Vec3.atLowerCornerOf(d.getNormal()).scale(-0.01)),
                    ClipContext.Block.OUTLINE, ClipContext.Fluid.NONE, p));
            if (seen.getType() == HitResult.Type.BLOCK && seen.getBlockPos().equals(pos)) {
                best = d;
                bestDist = dist;
            }
        }
        return best;
    }

    private static void look(LocalPlayer p, Vec3 target) {
        Vec3 d = target.subtract(p.getEyePosition());
        double horiz = Math.sqrt(d.x * d.x + d.z * d.z);
        p.setYRot((float) (Math.toDegrees(Math.atan2(d.z, d.x)) - 90.0));
        p.setXRot((float) -Math.toDegrees(Math.atan2(d.y, horiz)));
    }

    private static Direction face(String name) {
        Direction d = Direction.byName(name == null ? "" : name.toLowerCase());
        if (d == null) {
            throw new IllegalArgumentException("face must be one of up, down, north, south, east, west");
        }
        return d;
    }
}
