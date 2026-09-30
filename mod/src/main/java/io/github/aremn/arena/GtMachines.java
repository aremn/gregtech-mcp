package io.github.aremn.arena;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.gregtechceu.gtceu.api.machine.MetaMachine;
import com.gregtechceu.gtceu.api.machine.feature.IRecipeLogicMachine;
import com.gregtechceu.gtceu.api.machine.feature.multiblock.IMultiController;
import com.gregtechceu.gtceu.api.machine.steam.SimpleSteamMachine;
import com.gregtechceu.gtceu.api.machine.steam.SteamBoilerMachine;
import com.gregtechceu.gtceu.api.machine.steam.SteamWorkableMachine;
import com.gregtechceu.gtceu.api.machine.trait.MachineTrait;
import com.gregtechceu.gtceu.api.machine.trait.NotifiableEnergyContainer;
import com.gregtechceu.gtceu.api.machine.trait.NotifiableFluidTank;
import com.gregtechceu.gtceu.api.machine.trait.NotifiableItemStackHandler;
import com.gregtechceu.gtceu.api.machine.trait.RecipeLogic;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.fluids.FluidStack;
import net.minecraftforge.registries.ForgeRegistries;

/**
 * What a player learns about a GregTech machine by looking at it (Jade) and opening it:
 * status, progress, inventories, tanks, energy, boiler heat, venting, multiblock state.
 * Read on the server thread; callers must check reach and line of sight first.
 * Only loaded when GTCEu is present.
 */
final class GtMachines {
    private GtMachines() {
    }

    /**
     * The machine GUI's programmed circuit slot (a ghost slot: clicking it in the GUI picks the number, no item is
     * used). Recipes that list "programmed circuit N" need it set to N. 0 clears it.
     */
    static JsonObject setCircuit(ServerLevel level, BlockPos pos, int config) {
        MetaMachine m = MetaMachine.getMachine(level, pos);
        if (!(m instanceof com.gregtechceu.gtceu.api.machine.feature.IHasCircuitSlot cs) || !cs.isCircuitSlotEnabled()) {
            throw new IllegalArgumentException("no GregTech machine with a circuit slot at " + pos.getX() + " "
                    + pos.getY() + " " + pos.getZ());
        }
        int max = com.gregtechceu.gtceu.common.item.IntCircuitBehaviour.CIRCUIT_MAX;
        if (config < 0 || config > max) {
            throw new IllegalArgumentException("circuit number must be 0 (none) to " + max);
        }
        cs.getCircuitInventory().setStackInSlot(0, config == 0 ? net.minecraft.world.item.ItemStack.EMPTY
                : com.gregtechceu.gtceu.common.item.IntCircuitBehaviour.stack(config));
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        o.addProperty("machine", BuiltInRegistries.BLOCK.getKey(m.getBlockState().getBlock()).toString());
        o.addProperty("circuit", config == 0 ? "none" : String.valueOf(config));
        return o;
    }

    /** One tick's recipe state, for sampling: status, reason, progress. */
    static String[] logicNow(ServerLevel level, BlockPos pos) {
        MetaMachine m = MetaMachine.getMachine(level, pos);
        if (!(m instanceof IRecipeLogicMachine rlm)) {
            return null;
        }
        RecipeLogic logic = rlm.getRecipeLogic();
        var reason = logic.getFancyTooltip();
        return new String[]{logic.getStatus().name().toLowerCase(java.util.Locale.ROOT),
                reason.isEmpty() ? "" : reason.get(0).getString(), String.valueOf(rlm.getProgress())};
    }

    /**
     * The machine's energy buffer and what went through it in the last second. A full buffer survives cutting the
     * cable and breaking the machine, so "2048/2048 EU" misled the Player into thinking a machine was powered
     * (short-24h-1-7). The per-second sums are GTCEu's own: every rise and fall of the buffer, counted over the
     * machine's last full second (server side only). A full buffer takes nothing from a cable until it uses some.
     */
    private static void energy(JsonObject o, NotifiableEnergyContainer e) {
        long stored = e.getEnergyStored(), capacity = e.getEnergyCapacity();
        long in = e.getInputPerSec(), out = e.getOutputPerSec();
        JsonObject en = new JsonObject();
        en.addProperty("stored", stored + "/" + capacity + " EU (the machine's own buffer)");
        boolean generator = e.getInputVoltage() == 0 && e.getOutputVoltage() > 0;
        if (generator) {
            en.addProperty("gaveOutLastSecond", out + " EU");
            en.addProperty("outputVoltage", e.getOutputVoltage());
            o.addProperty("power", "gave out " + out + " EU in the last second");
        } else {
            en.addProperty("receivedLastSecond", in + " EU");
            en.addProperty("usedLastSecond", out + " EU");
            en.addProperty("inputVoltage", e.getInputVoltage());
            en.addProperty("inputAmperage", e.getInputAmperage());
            if (in > 0) {
                o.addProperty("power", "receiving " + in + " EU/s");
            } else if (capacity - stored < Math.max(1, e.getInputVoltage())) {
                o.addProperty("power", "nothing received in the last second: its buffer is full, it takes energy "
                        + "again once it uses some");
            } else {
                o.addProperty("power", "nothing received in the last second (not connected, or no supply)");
            }
        }
        o.add("energy", en);
    }

    static JsonObject inspect(ServerLevel level, BlockPos pos) {
        MetaMachine m = MetaMachine.getMachine(level, pos);
        if (m == null) {
            throw new IllegalArgumentException("no GregTech machine at " + pos.getX() + " " + pos.getY() + " " + pos.getZ());
        }
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        o.addProperty("machine", BuiltInRegistries.BLOCK.getKey(m.getBlockState().getBlock()).toString());
        o.add("harvest", Harvest.describe(m.getBlockState(), null));
        if (m.hasFrontFacing()) {
            o.addProperty("front", m.getFrontFacing().getName());
        }
        o.add("sides", GtTools.machineSides(m));
        if (m instanceof SteamWorkableMachine sw && sw.hasOutputFacing()) {
            o.addProperty("outputSide", sw.getOutputFacing().getName());
        }
        if (m instanceof IMultiController mc) {
            o.addProperty("formed", mc.isFormed());
        }
        if (m instanceof com.gregtechceu.gtceu.api.machine.feature.IHasCircuitSlot cs && cs.isCircuitSlotEnabled()) {
            var st = cs.getCircuitInventory().getStackInSlot(0);
            o.addProperty("circuit", st.isEmpty() ? "none"
                    : String.valueOf(com.gregtechceu.gtceu.common.item.IntCircuitBehaviour.getCircuitConfiguration(st)));
        }
        if (m instanceof IRecipeLogicMachine rlm) {
            RecipeLogic logic = rlm.getRecipeLogic();
            o.addProperty("status", logic.isWorking() ? "working" : logic.isWaiting() ? "waiting"
                    : logic.isSuspend() ? "suspended" : "idle");
            // The reason the GUI shows (e.g. "Insufficient Inputs: GTCEu Energy"); an idle machine can carry one too.
            var reason = logic.getFancyTooltip();
            if (!reason.isEmpty()) {
                o.addProperty("reason", reason.get(0).getString());
            }
            if (logic.isWorking() || logic.isWaiting()) {
                o.addProperty("progress", rlm.getProgress() + "/" + rlm.getMaxProgress() + " ticks");
            }
            o.addProperty("recipeType", rlm.getRecipeType().registryName.toString());
        }
        if (m instanceof SteamBoilerMachine boiler) {
            JsonObject b = new JsonObject();
            b.addProperty("temperature", boiler.getCurrentTemperature());
            b.addProperty("maxTemperature", boiler.getMaxTemperature());
            b.addProperty("noWater", boiler.isHasNoWater());
            b.addProperty("note", "steam is only produced above 100 degrees; a hot boiler uses water all the time and "
                    + "vents the steam it cannot store; running dry while hot can explode");
            o.add("boiler", b);
        }
        if (m instanceof SimpleSteamMachine steam) {
            o.addProperty("ventSide", steam.getVentingDirection().getName());
            o.addProperty("ventBlocked", steam.isNeedsVenting());
        }

        JsonArray items = new JsonArray();
        JsonArray fluids = new JsonArray();
        for (MachineTrait trait : m.getTraits()) {
            if (trait instanceof NotifiableItemStackHandler h) {
                JsonObject group = new JsonObject();
                group.addProperty("io", h.handlerIO.name().toLowerCase());
                group.addProperty("slots", h.getSlots());
                JsonArray content = new JsonArray();
                for (int i = 0; i < h.getSlots(); i++) {
                    ItemStack s = h.getStackInSlot(i);
                    content.add(s.isEmpty() ? "(empty)" : s.getCount() + "x " + BuiltInRegistries.ITEM.getKey(s.getItem()));
                }
                group.add("content", content);
                items.add(group);
            } else if (trait instanceof NotifiableFluidTank t) {
                JsonObject group = new JsonObject();
                group.addProperty("io", t.handlerIO.name().toLowerCase());
                JsonArray tanks = new JsonArray();
                for (int i = 0; i < t.getTanks(); i++) {
                    FluidStack f = t.getFluidInTank(i);
                    tanks.add((f.isEmpty() ? "empty" : f.getAmount() + "mB " + ForgeRegistries.FLUIDS.getKey(f.getFluid()))
                            + " / " + t.getTankCapacity(i) + "mB");
                }
                group.add("tanks", tanks);
                fluids.add(group);
            } else if (trait instanceof NotifiableEnergyContainer e && !o.has("energy")) {
                energy(o, e);
            }
        }
        if (!items.isEmpty()) {
            o.add("items", items);
            o.addProperty("screenSlots", "in this machine's screen the machine's own slots come in the order listed under items");
        }
        if (!fluids.isEmpty()) {
            o.add("fluids", fluids);
        }
        return o;
    }
}
