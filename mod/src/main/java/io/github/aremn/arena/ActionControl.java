package io.github.aremn.arena;

import com.google.gson.JsonObject;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.protocol.game.ServerboundMovePlayerPacket;
import net.minecraft.network.protocol.game.ServerboundPlayerCommandPacket;
import net.minecraft.network.protocol.game.ServerboundSetCarriedItemPacket;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.phys.AABB;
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
    private static final long BREAK_TIMEOUT_MS = 30_000;  // of real time, like the wait in `await`
    private static BreakTask breaking;

    private ActionControl() {
    }

    private record BreakTask(BlockPos pos, Block block, Direction face, CompletableFuture<JsonObject> done, int[] ticks,
                             long startedMs) {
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
    static JsonObject useBlock(int x, int y, int z, String faceName, boolean sneak) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = ScreenControl.requirePlayer(mc);
        if (mc.screen != null) {
            throw new IllegalStateException("close the open screen first");
        }
        BlockPos pos = new BlockPos(x, y, z);
        Direction face = face(faceName);
        Vec3 hit = aim(mc, p, pos, face);
        requireReachable(mc, p, pos, face, hit);
        lookAndTell(mc, p, hit);
        // Sneaking makes a right-click place the held block on a machine instead of opening it. The client's own
        // player sneaks by its input, the server's by the packet.
        if (sneak) {
            p.input.shiftKeyDown = true;
            mc.getConnection().send(new ServerboundPlayerCommandPacket(p, ServerboundPlayerCommandPacket.Action.PRESS_SHIFT_KEY));
        }
        InteractionResult r;
        try {
            r = mc.gameMode.useItemOn(p, InteractionHand.MAIN_HAND, new BlockHitResult(hit, face, pos, false));
        } finally {
            if (sneak) {
                p.input.shiftKeyDown = false;
                mc.getConnection().send(new ServerboundPlayerCommandPacket(p, ServerboundPlayerCommandPacket.Action.RELEASE_SHIFT_KEY));
            }
        }
        if (r.shouldSwing()) {
            p.swing(InteractionHand.MAIN_HAND);
        }
        JsonObject o = new JsonObject();
        o.addProperty("ok", r.consumesAction());
        o.addProperty("result", r.name().toLowerCase());
        o.addProperty("screen", mc.screen == null ? null : mc.screen.getClass().getSimpleName());
        if (!r.consumesAction() && ArenaServer.gtLoaded() && isGtOre(mc.level.getBlockState(pos).getBlock())
                && GtVeins.oreRange() >= 0) {
            // GregTech's ore answers a right-click by marking the veins of its material around it on the map (and
            // nothing else): what a player sees is the marks appearing, not a failed click.
            o.addProperty("ok", true);
            o.addProperty("result", "ore");
            o.addProperty("note", "veins of this ore within " + GtVeins.oreRange() + " blocks of it, if any, are now "
                    + "marked on your map: see ore_map");
        }
        return o;
    }

    private static boolean isGtOre(net.minecraft.world.level.block.Block b) {
        for (Class<?> c = b.getClass(); c != null; c = c.getSuperclass()) {
            if (c.getName().equals("com.gregtechceu.gtceu.api.block.OreBlock")) {
                return true;
            }
        }
        return false;
    }

    /**
     * Right-click with the held item, optionally aiming at a point first: fill or empty a bucket on a
     * fluid, throw, place something that aims by itself. Aim must be within reach.
     */
    static JsonObject useItem(Double x, Double y, Double z) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = ScreenControl.requirePlayer(mc);
        if (mc.screen != null) {
            throw new IllegalStateException("close the open screen first (" + mc.screen.getClass().getSimpleName() + " is open)");
        }
        if (x != null && y != null && z != null) {
            Vec3 target = new Vec3(x, y, z);
            if (p.getEyePosition().distanceTo(target) > p.getBlockReach() + 0.5) {
                throw new IllegalArgumentException(String.format("out of reach: %.1f blocks", p.getEyePosition().distanceTo(target)));
            }
            look(p, target);
        }
        String before = BuiltInRegistries.ITEM.getKey(p.getMainHandItem().getItem()).toString();
        InteractionResult r = mc.gameMode.useItem(p, InteractionHand.MAIN_HAND);
        if (r.shouldSwing()) {
            p.swing(InteractionHand.MAIN_HAND);
        }
        JsonObject o = new JsonObject();
        o.addProperty("ok", r.consumesAction());
        o.addProperty("result", r.name().toLowerCase());
        o.addProperty("heldBefore", before);
        o.add("heldAfter", p.getMainHandItem().isEmpty() ? null : StateReader.stack(p.getMainHandItem()));
        if (!r.consumesAction()) {
            // What the crosshair is on, fluids included, as the player would see it.
            Vec3 eye = p.getEyePosition();
            BlockHitResult hit = mc.level.clip(new ClipContext(eye, eye.add(p.getViewVector(1f).scale(p.getBlockReach())),
                    ClipContext.Block.OUTLINE, ClipContext.Fluid.ANY, p));
            if (hit.getType() == HitResult.Type.BLOCK) {
                BlockPos at = hit.getBlockPos();
                o.addProperty("lookingAt", Surroundings.fluidName(mc.level.getBlockState(at)) + " at "
                        + at.getX() + " " + at.getY() + " " + at.getZ());
            } else {
                o.addProperty("lookingAt", "nothing within reach");
            }
        }
        return o;
    }

    /** The "Respawn" button of the death screen. */
    static JsonObject respawn() {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = ScreenControl.requirePlayer(mc);
        if (!p.isDeadOrDying()) {
            throw new IllegalStateException("you are not dead");
        }
        p.respawn();
        mc.setScreen(null);
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        o.addProperty("note", Teleports.keepInventory()
                ? "respawned at your spawn point; you kept your items (keepInventory)"
                : "respawned at your spawn point; your items stayed where you died and vanish after 5 minutes");
        return o;
    }

    /** Starts breaking a block; the returned future completes when it is gone or after a timeout. */
    static CompletableFuture<JsonObject> breakBlock(int x, int y, int z, boolean force) {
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
        var state = mc.level.getBlockState(pos);
        if (!force && state.requiresCorrectToolForDrops() && !p.hasCorrectToolForDrops(state)) {
            throw new IllegalArgumentException("the item in your hand cannot harvest "
                    + BuiltInRegistries.BLOCK.getKey(state.getBlock()) + ": it would break without dropping anything. "
                    + "Mineable with: " + String.join(", ", Harvest.tools(state))
                    + ". Select the right tool, or pass force=true to destroy it anyway.");
        }
        breaking = new BreakTask(pos, state.getBlock(), face, new CompletableFuture<>(), new int[]{0},
                System.currentTimeMillis());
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
        if (!mc.level.getBlockState(t.pos()).is(t.block())) {  // air, or the water or gravel that took its place
            finish(t, true, "broken");
            return;
        }
        t.ticks()[0]++;
        if (System.currentTimeMillis() - t.startedMs() > BREAK_TIMEOUT_MS) {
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
        if (mc.level.getBlockState(pos).isAir()) {
            throw new IllegalArgumentException("there is no block at " + pos.getX() + " " + pos.getY() + " " + pos.getZ() + " (air)");
        }
        BlockPos blocker = blocker(mc, p, pos, face, hit);
        if (pos.equals(blocker)) {
            Direction seen = visibleFace(mc, p, pos);
            throw new IllegalArgumentException("the " + face.getName() + " face is on the far side of the block from here"
                    + (seen != null ? "; you can see its " + seen.getName() + " face" : "; walk around to it"));
        }
        if (blocker != null) {
            throw new IllegalArgumentException("that face is not visible from here: "
                    + BuiltInRegistries.BLOCK.getKey(mc.level.getBlockState(blocker).getBlock()) + " at "
                    + blocker.getX() + " " + blocker.getY() + " " + blocker.getZ() + " is in the way");
        }
    }

    /**
     * Points to aim at on a face of the block's actual outline, best first: the centre of that face of each box of
     * the shape. A chest or a slab is lower than a full block (aiming at the full block's face made the chest "in the
     * way" of itself, trial-5h-2), and a thin cable is several boxes: the centre of its overall bounds can lie outside
     * all of them, so an L-shaped cable's up face was "not visible" from anywhere. Boxes whose face lies on the
     * outline's outer side come first, then the one nearest the middle of the face (a pipe clicked with a pipe puts
     * the new one in the cell that the spot on the face points to).
     */
    private static java.util.List<Vec3> faceHits(Minecraft mc, BlockPos pos, Direction face) {
        var shape = mc.level.getBlockState(pos).getShape(mc.level, pos);
        java.util.List<AABB> boxes = shape.isEmpty() ? java.util.List.of(new AABB(0, 0, 0, 1, 1, 1)) : shape.toAabbs();
        double outer = side(shape.isEmpty() ? boxes.get(0) : shape.bounds(), face);
        int axis = face.getAxis().ordinal();  // X=0, Y=1, Z=2
        java.util.List<double[]> ranked = new java.util.ArrayList<>();  // x, y, z, not on the outer side, off centre
        for (AABB b : boxes) {
            double[] c = {(b.minX + b.maxX) / 2, (b.minY + b.maxY) / 2, (b.minZ + b.maxZ) / 2};
            c[axis] = side(b, face);
            double off = 0;
            for (int a = 0; a < 3; a++) {
                off += a == axis ? 0 : (c[a] - 0.5) * (c[a] - 0.5);
            }
            ranked.add(new double[]{c[0], c[1], c[2], Math.abs(c[axis] - outer) < 1e-6 ? 0 : 1, off});
        }
        ranked.sort(java.util.Comparator.<double[]>comparingDouble(r -> r[3]).thenComparingDouble(r -> r[4]));
        return ranked.stream().map(r -> new Vec3(pos.getX() + r[0], pos.getY() + r[1], pos.getZ() + r[2])).toList();
    }

    private static double side(AABB b, Direction face) {
        return switch (face) {
            case UP -> b.maxY;
            case DOWN -> b.minY;
            case EAST -> b.maxX;
            case WEST -> b.minX;
            case SOUTH -> b.maxZ;
            case NORTH -> b.minZ;
        };
    }

    /** The first spot on the face that is in reach and in sight; if there is none, the best one (to say why). */
    private static Vec3 aim(Minecraft mc, LocalPlayer p, BlockPos pos, Direction face) {
        java.util.List<Vec3> hits = faceHits(mc, pos, face);
        for (Vec3 h : hits) {
            if (p.getEyePosition().distanceTo(h) <= p.getBlockReach() && blocker(mc, p, pos, face, h) == null) {
                return h;
            }
        }
        return hits.get(0);
    }

    /** Null if the player's eye can see `hit` on `pos`; otherwise the block in the way. */
    private static BlockPos blocker(Minecraft mc, LocalPlayer p, BlockPos pos, Direction face, Vec3 hit) {
        Vec3 eye = p.getEyePosition();
        Vec3 end = hit.add(Vec3.atLowerCornerOf(face.getNormal()).scale(-0.01));
        BlockHitResult outline = mc.level.clip(new ClipContext(eye, end, ClipContext.Block.OUTLINE, ClipContext.Fluid.NONE, p));
        if (outline.getType() == HitResult.Type.BLOCK && outline.getBlockPos().equals(pos)) {
            // The block itself is in the way when the face is on its far side.
            return outline.getDirection() == face ? null : pos;
        }
        BlockHitResult collider = mc.level.clip(new ClipContext(eye, end, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, p));
        if (collider.getType() == HitResult.Type.BLOCK && collider.getBlockPos().equals(pos)) {
            return collider.getDirection() == face ? null : pos;
        }
        return collider.getType() == HitResult.Type.BLOCK ? collider.getBlockPos() : outline.getBlockPos();
    }

    /** The nearest face of the block the player can see within reach, or null. */
    private static Direction visibleFace(Minecraft mc, LocalPlayer p, BlockPos pos) {
        Vec3 eye = p.getEyePosition();
        Direction best = null;
        double bestDist = Double.MAX_VALUE;
        for (Direction d : Direction.values()) {
            for (Vec3 hit : faceHits(mc, pos, d)) {
                double dist = eye.distanceTo(hit);
                if (dist <= p.getBlockReach() && dist < bestDist && blocker(mc, p, pos, d, hit) == null) {
                    best = d;
                    bestDist = dist;
                }
            }
        }
        return best;
    }

    /**
     * Puts the held block down on the nearest free, visible spot within reach — what a player does
     * without thinking when they "just place it here". Never inside the player.
     */
    static JsonObject placeNearby() {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = ScreenControl.requirePlayer(mc);
        if (mc.screen != null) {
            throw new IllegalStateException("close the open screen first (" + mc.screen.getClass().getSimpleName() + " is open)");
        }
        if (!(p.getMainHandItem().getItem() instanceof net.minecraft.world.item.BlockItem)) {
            throw new IllegalStateException("hold a placeable block first (select_hotbar)");
        }
        BlockPos feet = p.blockPosition();
        java.util.List<BlockPos> spots = new java.util.ArrayList<>();
        for (int dx = -3; dx <= 3; dx++) {
            for (int dz = -3; dz <= 3; dz++) {
                for (int dy = -2; dy <= 1; dy++) {
                    spots.add(feet.offset(dx, dy, dz));
                }
            }
        }
        spots.sort(java.util.Comparator.comparingDouble(b -> b.distSqr(feet)));
        for (BlockPos ground : spots) {
            BlockPos target = ground.above();
            var groundState = mc.level.getBlockState(ground);
            var targetState = mc.level.getBlockState(target);
            boolean solidGround = !groundState.isAir() && !groundState.canBeReplaced() && groundState.isFaceSturdy(mc.level, ground, Direction.UP)
                    // Right-clicking a table, furnace or machine opens it instead of placing on it.
                    && groundState.getMenuProvider(mc.level, ground) == null && mc.level.getBlockEntity(ground) == null;
            boolean freeTarget = targetState.isAir() || targetState.canBeReplaced();
            boolean clearOfPlayer = !p.getBoundingBox().intersects(new net.minecraft.world.phys.AABB(target));
            if (!solidGround || !freeTarget || !clearOfPlayer) {
                continue;
            }
            Vec3 hit = Vec3.atCenterOf(ground).add(0, 0.5, 0);
            if (p.getEyePosition().distanceTo(hit) > p.getBlockReach() || blocker(mc, p, ground, Direction.UP, hit) != null) {
                continue;
            }
            String item = BuiltInRegistries.ITEM.getKey(p.getMainHandItem().getItem()).toString();
            lookAndTell(mc, p, hit);
            InteractionResult r = mc.gameMode.useItemOn(p, InteractionHand.MAIN_HAND, new BlockHitResult(hit, Direction.UP, ground, false));
            if (r.shouldSwing()) {
                p.swing(InteractionHand.MAIN_HAND);
            }
            JsonObject o = new JsonObject();
            boolean placed = !mc.level.getBlockState(target).isAir() && !mc.level.getBlockState(target).canBeReplaced();
            o.addProperty("ok", r.consumesAction() && placed);
            if (!placed) {
                o.addProperty("error", "the block was not placed there");
            }
            o.addProperty("placed", item);
            o.addProperty("x", target.getX());
            o.addProperty("y", target.getY());
            o.addProperty("z", target.getZ());
            return o;
        }
        throw new IllegalStateException("no free spot within reach to place a block; move somewhere more open");
    }

    /** For inspection tools: the block must be within reach and in sight, like looking at it. */
    static void requireInSight(int x, int y, int z) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = ScreenControl.requirePlayer(mc);
        BlockPos pos = new BlockPos(x, y, z);
        if (mc.level.getBlockState(pos).isAir()) {
            throw new IllegalArgumentException("there is no block at " + x + " " + y + " " + z);
        }
        if (visibleFace(mc, p, pos) == null) {
            throw new IllegalArgumentException("that block is out of reach or not in sight; walk up to it first");
        }
    }

    /** Turn the head: at a point, or to a compass direction / up / down / ahead (level). */
    static JsonObject lookAt(Double x, Double y, Double z, String direction) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = ScreenControl.requirePlayer(mc);
        if (x != null && y != null && z != null) {
            look(p, new Vec3(x, y, z));
        } else if (direction != null) {
            switch (direction.toLowerCase(java.util.Locale.ROOT)) {
                case "south" -> p.setYRot(0);
                case "west" -> p.setYRot(90);
                case "north" -> p.setYRot(180);
                case "east" -> p.setYRot(-90);
                case "up" -> p.setXRot(-90);
                case "down" -> p.setXRot(90);
                case "ahead", "level" -> p.setXRot(0);
                default -> throw new IllegalArgumentException("direction: north, south, east, west, up, down or ahead");
            }
            if (!direction.equalsIgnoreCase("up") && !direction.equalsIgnoreCase("down")
                    && !direction.equalsIgnoreCase("ahead") && !direction.equalsIgnoreCase("level")) {
                p.setXRot(0);
            }
        } else {
            throw new IllegalArgumentException("give x y z to look at, or a direction");
        }
        p.setYHeadRot(p.getYRot());
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        o.addProperty("yaw", Math.round(p.getYRot() * 10) / 10.0);
        o.addProperty("pitch", Math.round(p.getXRot() * 10) / 10.0);
        o.addProperty("facing", p.getDirection().getName());
        return o;
    }

    /** Blocks whose right-click does something (a window, a door, a bed) instead of letting a block be placed. */
    static boolean interactive(BlockPos pos) {
        var level = Minecraft.getInstance().level;
        var state = level.getBlockState(pos);
        var b = state.getBlock();
        // GregTech cables and pipes have block entities but no screen: a player just places blocks against them.
        for (Class<?> c = b.getClass(); c != null; c = c.getSuperclass()) {
            if (c.getName().equals("com.gregtechceu.gtceu.api.block.PipeBlock")) {
                return false;
            }
        }
        return level.getBlockEntity(pos) != null || state.getMenuProvider(level, pos) != null
                || b instanceof net.minecraft.world.level.block.CraftingTableBlock
                || b instanceof net.minecraft.world.level.block.DoorBlock
                || b instanceof net.minecraft.world.level.block.TrapDoorBlock
                || b instanceof net.minecraft.world.level.block.ButtonBlock
                || b instanceof net.minecraft.world.level.block.LeverBlock
                || b instanceof net.minecraft.world.level.block.FenceGateBlock
                || b instanceof net.minecraft.world.level.block.BedBlock
                || b instanceof net.minecraft.world.level.block.NoteBlock
                || b instanceof net.minecraft.world.level.block.RepeaterBlock
                || b instanceof net.minecraft.world.level.block.ComparatorBlock
                || b instanceof net.minecraft.world.level.block.CakeBlock;
    }

    /**
     * Put the held block into the cell x y z: picks a visible face of a solid neighbour within reach (like
     * use_block on that face). A neighbour that reacts to a right-click (chest, furnace, machine, door...) is only
     * used with sneak, as a player sneaks to place against it; otherwise this stops and says so.
     */
    static JsonObject placeBlock(int x, int y, int z, boolean sneak) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = ScreenControl.requirePlayer(mc);
        if (mc.screen != null) {
            throw new IllegalStateException("close the open screen first");
        }
        if (!(p.getMainHandItem().getItem() instanceof net.minecraft.world.item.BlockItem)) {
            throw new IllegalStateException("hold a block first (select_hotbar)");
        }
        BlockPos target = new BlockPos(x, y, z);
        var here = mc.level.getBlockState(target);
        if (!here.canBeReplaced()) {
            throw new IllegalArgumentException(x + " " + y + " " + z + " is taken by "
                    + BuiltInRegistries.BLOCK.getKey(here.getBlock()));
        }
        if (p.getBoundingBox().intersects(new net.minecraft.world.phys.AABB(target))) {
            throw new IllegalArgumentException("you are standing in " + x + " " + y + " " + z);
        }
        BlockPos best = null;
        Direction bestFace = null;
        double bestDist = Double.MAX_VALUE;
        java.util.List<String> interactiveOnly = new java.util.ArrayList<>();
        for (Direction d : Direction.values()) {
            BlockPos n = target.relative(d);
            var ns = mc.level.getBlockState(n);
            if (ns.isAir() || ns.canBeReplaced()) {
                continue;
            }
            Direction face = d.getOpposite();
            Vec3 hit = aim(mc, p, n, face);
            double dist = p.getEyePosition().distanceTo(hit);
            if (dist > p.getBlockReach() || blocker(mc, p, n, face, hit) != null) {
                continue;
            }
            if (interactive(n) && !sneak) {
                interactiveOnly.add(BuiltInRegistries.BLOCK.getKey(ns.getBlock()) + " (" + face.getName() + " face)");
                continue;
            }
            if (dist < bestDist) {
                best = n;
                bestFace = face;
                bestDist = dist;
            }
        }
        if (best == null) {
            if (!interactiveOnly.isEmpty()) {
                throw new IllegalStateException("the only neighbours to place against are " + interactiveOnly
                        + ": a right-click would use them; pass sneak=true to place against them");
            }
            throw new IllegalArgumentException("no solid neighbour of " + x + " " + y + " " + z
                    + " has a face in reach and in sight");
        }
        JsonObject o = useBlock(best.getX(), best.getY(), best.getZ(), bestFace.getName(), sneak);
        o.addProperty("against", BuiltInRegistries.BLOCK.getKey(mc.level.getBlockState(best).getBlock()) + " at "
                + best.getX() + " " + best.getY() + " " + best.getZ() + " (" + bestFace.getName() + " face)");
        return o;
    }

    private static void look(LocalPlayer p, Vec3 target) {
        Vec3 d = target.subtract(p.getEyePosition());
        double horiz = Math.sqrt(d.x * d.x + d.z * d.z);
        p.setYRot((float) (Math.toDegrees(Math.atan2(d.z, d.x)) - 90.0));
        p.setXRot((float) -Math.toDegrees(Math.atan2(d.y, horiz)));
    }

    /** The server learns of a turn only on the next tick, but a machine or furnace is placed facing the player. */
    private static void lookAndTell(Minecraft mc, LocalPlayer p, Vec3 target) {
        look(p, target);
        mc.getConnection().send(new ServerboundMovePlayerPacket.Rot(p.getYRot(), p.getXRot(), p.onGround()));
    }

    private static Direction face(String name) {
        Direction d = Direction.byName(name == null ? "" : name.toLowerCase());
        if (d == null) {
            throw new IllegalArgumentException("face must be one of up, down, north, south, east, west");
        }
        return d;
    }
}
