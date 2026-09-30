package io.github.aremn.arena;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.gregtechceu.gtceu.api.blockentity.PipeBlockEntity;
import com.gregtechceu.gtceu.api.item.IGTTool;
import com.gregtechceu.gtceu.api.item.tool.GTToolType;
import com.gregtechceu.gtceu.api.machine.IMachineBlockEntity;
import com.gregtechceu.gtceu.api.machine.MetaMachine;
import com.gregtechceu.gtceu.api.machine.SimpleTieredMachine;
import com.gregtechceu.gtceu.common.blockentity.CableBlockEntity;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.protocol.game.ServerboundMovePlayerPacket;
import net.minecraft.network.protocol.game.ServerboundPlayerCommandPacket;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.inventory.ClickType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

import java.util.Locale;
import java.util.Map;

/**
 * GregTech's side mechanics, as a player uses them with tools. A right-click with a wrench, wire cutter, screwdriver,
 * crowbar or soft mallet on a face of a machine, pipe or cable acts on a SIDE chosen by where on the face the click
 * lands (GTUtil.determineWrenchingSide): the centre of the face is that face's own side, an edge strip the
 * neighbouring side on that edge, a corner the opposite side. So every side can be reached from any visible face.
 * The Player names the side; this finds a visible face, turns to the right spot and clicks there. With a tool in
 * hand a pipe's outline is a full block, which is the face this clicks on. Only loaded with GTCEu.
 */
final class GtTools {
    private static final Map<String, GTToolType> TOOLS = Map.of(
            "wrench", GTToolType.WRENCH, "wire_cutter", GTToolType.WIRE_CUTTER, "screwdriver", GTToolType.SCREWDRIVER,
            "crowbar", GTToolType.CROWBAR, "soft_mallet", GTToolType.SOFT_MALLET, "hammer", GTToolType.HARD_HAMMER);

    private GtTools() {
    }

    /** Client thread: the click. `tool` null uses whatever is held (e.g. a cover item). */
    static JsonObject useOnSide(int x, int y, int z, String sideName, String tool, boolean sneak) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = ScreenControl.requirePlayer(mc);
        if (mc.screen != null) {
            throw new IllegalStateException("close the open screen first");
        }
        BlockPos pos = new BlockPos(x, y, z);
        if (mc.level.getBlockState(pos).isAir()) {
            throw new IllegalArgumentException("there is no block at " + x + " " + y + " " + z);
        }
        Direction side = Direction.byName(sideName == null ? "" : sideName.toLowerCase(Locale.ROOT));
        if (side == null) {
            throw new IllegalArgumentException("side: north, south, east, west, up or down");
        }
        String held = null;
        if (tool != null && !tool.isBlank()) {
            GTToolType type = TOOLS.get(tool.toLowerCase(Locale.ROOT));
            if (type == null) {
                throw new IllegalArgumentException("tool: " + String.join(", ", TOOLS.keySet()) + " (or none: the held item)");
            }
            held = takeInHand(mc, p, type, tool);
        }
        Direction face = null;
        Vec3 hit = null;
        double best = Double.MAX_VALUE;
        for (Direction d : Direction.values()) {
            Vec3 h = zoneHit(pos, d, side);
            double dist = p.getEyePosition().distanceTo(h);
            if (dist <= p.getBlockReach() && dist < best && visible(mc, p, pos, d, h)) {
                face = d;
                hit = h;
                best = dist;
            }
        }
        if (face == null) {
            throw new IllegalArgumentException("no face of that block is in reach and in sight; get closer");
        }
        ActionControl.lookAt(hit.x, hit.y, hit.z, null);
        // Covers are placed where the SERVER's copy of the player looks: send the new rotation before the click.
        mc.getConnection().send(new ServerboundMovePlayerPacket.Rot(p.getYRot(), p.getXRot(), p.onGround()));
        if (sneak) {
            p.setShiftKeyDown(true);
            mc.getConnection().send(new ServerboundPlayerCommandPacket(p, ServerboundPlayerCommandPacket.Action.PRESS_SHIFT_KEY));
        }
        InteractionResult r;
        try {
            r = mc.gameMode.useItemOn(p, InteractionHand.MAIN_HAND, new BlockHitResult(hit, face, pos, false));
        } finally {
            if (sneak) {
                p.setShiftKeyDown(false);
                mc.getConnection().send(new ServerboundPlayerCommandPacket(p, ServerboundPlayerCommandPacket.Action.RELEASE_SHIFT_KEY));
            }
        }
        if (r.shouldSwing()) {
            p.swing(InteractionHand.MAIN_HAND);
        }
        JsonObject o = new JsonObject();
        o.addProperty("ok", r.consumesAction());
        o.addProperty("result", r.name().toLowerCase(Locale.ROOT));
        o.addProperty("clicked", face.getName() + " face, " + zoneName(face, side) + " (side " + side.getName() + ")");
        if (held != null) {
            o.addProperty("tool", held);
        }
        if (mc.screen != null) {
            o.addProperty("screen", mc.screen.getClass().getSimpleName());
        }
        return o;
    }

    /** Client thread: only turn to the spot for that side (and tell the server), without clicking. */
    static JsonObject aimAtSide(int x, int y, int z, String sideName) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = ScreenControl.requirePlayer(mc);
        BlockPos pos = new BlockPos(x, y, z);
        Direction side = Direction.byName(sideName == null ? "" : sideName.toLowerCase(Locale.ROOT));
        if (side == null) {
            throw new IllegalArgumentException("side: north, south, east, west, up or down");
        }
        Vec3 h = nearestSpot(mc, p, pos, side);
        if (h != null) {
            ActionControl.lookAt(h.x, h.y, h.z, null);
            mc.getConnection().send(new ServerboundMovePlayerPacket.Rot(p.getYRot(), p.getXRot(), p.onGround()));
        }
        return new JsonObject();
    }

    /** The spot for `side` on the nearest face in reach and in sight, or null. */
    private static Vec3 nearestSpot(Minecraft mc, LocalPlayer p, BlockPos pos, Direction side) {
        Vec3 best = null;
        double bestDist = Double.MAX_VALUE;
        for (Direction d : Direction.values()) {
            Vec3 h = zoneHit(pos, d, side);
            double dist = p.getEyePosition().distanceTo(h);
            if (dist <= p.getBlockReach() && dist < bestDist && visible(mc, p, pos, d, h)) {
                best = h;
                bestDist = dist;
            }
        }
        return best;
    }

    /** Client thread: sneak + right-click in the air with the wrench cycles its mode (items / fluids / both). */
    static JsonObject cycleWrench() {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = ScreenControl.requirePlayer(mc);
        if (mc.screen != null) {
            throw new IllegalStateException("close the open screen first");
        }
        String held = takeInHand(mc, p, GTToolType.WRENCH, "wrench");
        p.setShiftKeyDown(true);
        mc.getConnection().send(new ServerboundPlayerCommandPacket(p, ServerboundPlayerCommandPacket.Action.PRESS_SHIFT_KEY));
        try {
            mc.gameMode.useItem(p, InteractionHand.MAIN_HAND);
        } finally {
            p.setShiftKeyDown(false);
            mc.getConnection().send(new ServerboundPlayerCommandPacket(p, ServerboundPlayerCommandPacket.Action.RELEASE_SHIFT_KEY));
        }
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        o.addProperty("tool", held);
        return o;
    }

    /** The wrench's mode as its item says (a new wrench is BOTH; no tag reads as ITEM). */
    static String wrenchMode(ItemStack stack) {
        var tag = stack.getTag();
        int mode = tag != null && tag.contains("GT.Behaviours") ? tag.getCompound("GT.Behaviours").getByte("Mode") : 0;
        return switch (mode) {
            case 1 -> "fluids";
            case 2 -> "items and fluids";
            default -> "items";
        };
    }

    static JsonObject heldWrenchMode() {
        LocalPlayer p = ScreenControl.requirePlayer(Minecraft.getInstance());
        ItemStack s = p.getMainHandItem();
        JsonObject o = new JsonObject();
        if (s.getItem() instanceof IGTTool t && t.getToolType() == GTToolType.WRENCH) {
            o.addProperty("wrenchMode", wrenchMode(s));
        }
        return o;
    }

    /** Puts a tool of that type into the hand: selects it in the hotbar, or swaps it there from the inventory. */
    private static String takeInHand(Minecraft mc, LocalPlayer p, GTToolType type, String name) {
        var inv = p.getInventory();
        int found = -1;
        for (int i = 0; i < 36 && found < 0; i++) {
            ItemStack s = inv.getItem(i);
            if (s.getItem() instanceof IGTTool t && (t.getToolType() == type || t.getToolClasses(s).contains(type))) {
                found = i;
            }
        }
        if (found < 0) {
            throw new IllegalStateException("you have no " + name.replace('_', ' ') + " in your inventory");
        }
        if (found < 9) {
            inv.selected = found;
        } else {
            // Inventory slot i (9..35) is menu slot i in the player's own inventory menu; swap it into the held slot.
            mc.gameMode.handleInventoryMouseClick(p.inventoryMenu.containerId, found, inv.selected, ClickType.SWAP, p);
        }
        return BuiltInRegistries.ITEM.getKey(p.getMainHandItem().getItem()).toString();
    }

    /** The point on `face` of the full block whose grid zone means `side`. */
    static Vec3 zoneHit(BlockPos pos, Direction face, Direction side) {
        double[] c = {0.5, 0.5, 0.5};
        int axis = face.getAxis().ordinal();  // X=0, Y=1, Z=2
        c[axis] = face.getAxisDirection() == Direction.AxisDirection.POSITIVE ? 1.0 : 0.0;
        if (side == face) {
            // centre
        } else if (side == face.getOpposite()) {
            for (int a = 0; a < 3; a++) {
                if (a != axis) {
                    c[a] = 0.1;  // a corner
                }
            }
        } else {
            int a = side.getAxis().ordinal();
            c[a] = side.getAxisDirection() == Direction.AxisDirection.POSITIVE ? 0.9 : 0.1;  // the edge strip
        }
        return new Vec3(pos.getX() + c[0], pos.getY() + c[1], pos.getZ() + c[2]);
    }

    private static String zoneName(Direction face, Direction side) {
        return side == face ? "centre" : side == face.getOpposite() ? "corner" : side.getName() + " edge";
    }

    /** The face looks toward the eye and nothing else is between the eye and the point just in front of it. */
    private static boolean visible(Minecraft mc, LocalPlayer p, BlockPos pos, Direction face, Vec3 hit) {
        Vec3 eye = p.getEyePosition();
        Vec3 normal = Vec3.atLowerCornerOf(face.getNormal());
        if (eye.subtract(hit).dot(normal) <= 0) {
            return false;
        }
        Vec3 front = hit.add(normal.scale(0.02));
        BlockHitResult r = mc.level.clip(new ClipContext(eye, front, ClipContext.Block.OUTLINE, ClipContext.Fluid.NONE, p));
        return r.getType() == HitResult.Type.MISS || r.getBlockPos().equals(pos);
    }

    // ---------------------------------------------------------------- reading sides (server thread)

    /** What a pipe or cable is connected to and carries, per side: what a player sees on the model and in Jade. */
    static JsonObject pipe(ServerLevel level, BlockPos pos) {
        if (!(level.getBlockEntity(pos) instanceof PipeBlockEntity<?, ?> pipe)) {
            throw new IllegalArgumentException("no pipe or cable at " + pos.getX() + " " + pos.getY() + " " + pos.getZ());
        }
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        o.addProperty("block", BuiltInRegistries.BLOCK.getKey(level.getBlockState(pos).getBlock()).toString());
        JsonObject sides = new JsonObject();
        int conn = pipe.getConnections(), blocked = pipe.getBlockedConnections();
        for (Direction d : Direction.values()) {
            JsonObject s = new JsonObject();
            boolean c = (conn & (1 << d.ordinal())) != 0;
            s.addProperty("connected", c);
            if ((blocked & (1 << d.ordinal())) != 0) {
                s.addProperty("oneWay", "nothing enters here (output only)");
            }
            var cover = pipe.getCoverContainer().getCoverAtSide(d);
            if (cover != null) {
                s.addProperty("cover", cover.coverDefinition.getId().toString());
            }
            s.addProperty("neighbour", BuiltInRegistries.BLOCK.getKey(level.getBlockState(pos.relative(d)).getBlock()).toString());
            sides.add(d.getName(), s);
        }
        o.add("sides", sides);
        if (pipe instanceof CableBlockEntity cable) {
            o.addProperty("maxVoltage", cable.getMaxVoltage());
            o.addProperty("maxAmperage", cable.getMaxAmperage());
            o.addProperty("averageAmperage", Math.round(cable.getAverageAmperage() * 100) / 100.0);
            o.addProperty("averageEUt", Math.round(cable.getAverageVoltage()));
            o.addProperty("temperatureK", cable.getTemperature());
            if (cable.getTemperature() > 293) {
                o.addProperty("warning", "overheating: too much current or voltage for this cable; insulation melts at "
                        + "1500 K, the cable burns at 3000 K");
            }
        }
        var data = pipe.getNodeData();
        if (data instanceof com.gregtechceu.gtceu.api.data.chemical.material.properties.FluidPipeProperties f) {
            o.addProperty("throughputPerTick", f.getThroughput());
            o.addProperty("channels", f.getChannels());
            o.addProperty("maxFluidTemperatureK", f.getMaxFluidTemperature());
            o.addProperty("gasProof", f.isGasProof());
            o.addProperty("acidProof", f.isAcidProof());
        }
        if (pipe instanceof com.gregtechceu.gtceu.common.blockentity.FluidPipeBlockEntity fp) {
            JsonArray tanks = new JsonArray();
            for (var fs : fp.getContainedFluids()) {
                if (fs != null && !fs.isEmpty()) {
                    tanks.add(fs.getAmount() + " mB " + BuiltInRegistries.FLUID.getKey(fs.getFluid()));
                }
            }
            o.add("contents", tanks);
        }
        if (data instanceof com.gregtechceu.gtceu.api.data.chemical.material.properties.ItemPipeProperties ip) {
            o.addProperty("transferRate", ip.getTransferRate());
            o.addProperty("priority", ip.getPriority());
        }
        return o;
    }

    /** A machine's sides: front, item and fluid output sides, auto-output, and which faces take or give energy. */
    static JsonObject machineSides(MetaMachine m) {
        JsonObject o = new JsonObject();
        o.addProperty("front", m.getFrontFacing().getName());
        if (m instanceof SimpleTieredMachine t) {
            if (t.getOutputFacingItems() != null) {
                o.addProperty("itemOutputSide", t.getOutputFacingItems().getName());
                o.addProperty("autoOutputItems", t.isAutoOutputItems());
                o.addProperty("inputFromItemOutputSide", t.isAllowInputFromOutputSideItems());
            }
            if (t.getOutputFacingFluids() != null) {
                o.addProperty("fluidOutputSide", t.getOutputFacingFluids().getName());
                o.addProperty("autoOutputFluids", t.isAutoOutputFluids());
                o.addProperty("inputFromFluidOutputSide", t.isAllowInputFromOutputSideFluids());
            }
        }
        for (var trait : m.getTraits()) {
            if (trait instanceof com.gregtechceu.gtceu.api.machine.trait.NotifiableEnergyContainer e) {
                JsonArray in = new JsonArray(), out = new JsonArray();
                for (Direction d : Direction.values()) {
                    if (e.inputsEnergy(d)) {
                        in.add(d.getName());
                    }
                    if (e.outputsEnergy(d)) {
                        out.add(d.getName());
                    }
                }
                if (!in.isEmpty()) {
                    o.add("energyInSides", in);
                }
                if (!out.isEmpty()) {
                    o.add("energyOutSides", out);
                }
                break;
            }
        }
        JsonObject covers = new JsonObject();
        for (Direction d : Direction.values()) {
            var c = m.getCoverContainer().getCoverAtSide(d);
            if (c != null) {
                covers.addProperty(d.getName(), c.coverDefinition.getId().toString());
            }
        }
        if (covers.size() > 0) {
            o.add("covers", covers);
        }
        return o;
    }

    static boolean isPipe(ServerLevel level, BlockPos pos) {
        return level.getBlockEntity(pos) instanceof PipeBlockEntity<?, ?>;
    }

    static MetaMachine machine(ServerLevel level, BlockPos pos) {
        return level.getBlockEntity(pos) instanceof IMachineBlockEntity h ? h.getMetaMachine() : null;
    }

    /**
     * Server thread: the sides of the GregTech pipe, cable or machine next to `pos` on `sideName`, or null when there is
     * none. A player sees both blocks after a click on the face between them (a pipe of the same kind follows it).
     */
    static JsonObject neighbourSides(ServerLevel level, BlockPos pos, String sideName) {
        Direction side = Direction.byName(sideName == null ? "" : sideName.toLowerCase(Locale.ROOT));
        if (side == null) {
            return null;
        }
        BlockPos n = pos.relative(side);
        JsonObject sides;
        if (isPipe(level, n)) {
            sides = pipe(level, n).getAsJsonObject("sides");
        } else if (machine(level, n) != null) {
            sides = machineSides(machine(level, n));
        } else {
            return null;
        }
        JsonObject o = new JsonObject();
        o.addProperty("at", n.getX() + " " + n.getY() + " " + n.getZ());
        o.addProperty("block", BuiltInRegistries.BLOCK.getKey(level.getBlockState(n).getBlock()).toString());
        o.add("sides", sides);
        return o;
    }
}
