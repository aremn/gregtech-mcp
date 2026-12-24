package io.github.aremn.arena;

import com.google.gson.JsonObject;
import com.gregtechceu.gtceu.api.blockentity.PipeBlockEntity;
import com.gregtechceu.gtceu.api.machine.MetaMachine;
import com.gregtechceu.gtceu.api.machine.feature.IRecipeLogicMachine;
import com.gregtechceu.gtceu.api.machine.steam.SteamBoilerMachine;
import com.gregtechceu.gtceu.api.machine.trait.NotifiableEnergyContainer;
import com.gregtechceu.gtceu.api.machine.trait.NotifiableFluidTank;
import com.gregtechceu.gtceu.common.blockentity.CableBlockEntity;
import com.gregtechceu.gtceu.common.blockentity.FluidPipeBlockEntity;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerLevel;

import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.Map;
import java.util.Set;

/**
 * Watching a machine, cable or pipe for a while, as a player keeps looking at it (Jade, its screen) and sees the
 * numbers move: the same readings sampled over seconds, summed up as first, last, min, max, average and change per
 * second. One snapshot cannot tell whether a battery fills or drains, or whether a weakly powered machine gets on.
 */
final class GtObserve {
    private GtObserve() {
    }

    /** Server thread: this tick's readings of the block, by name. */
    static Map<String, Double> sample(ServerLevel level, BlockPos pos) {
        Map<String, Double> m = new LinkedHashMap<>();
        var be = level.getBlockEntity(pos);
        if (be instanceof CableBlockEntity cable) {
            m.put("amperage (average)", cable.getAverageAmperage());
            m.put("EU/t (average)", cable.getAverageVoltage());
            m.put("temperature K", (double) cable.getTemperature());
            return m;
        }
        if (be instanceof FluidPipeBlockEntity pipe) {
            for (var fs : pipe.getContainedFluids()) {
                if (fs != null && !fs.isEmpty()) {
                    m.merge("mB " + BuiltInRegistries.FLUID.getKey(fs.getFluid()), (double) fs.getAmount(), Double::sum);
                }
            }
            return m;
        }
        if (be instanceof PipeBlockEntity<?, ?>) {
            return m;
        }
        MetaMachine machine = MetaMachine.getMachine(level, pos);
        if (machine == null) {
            throw new IllegalArgumentException("nothing to watch at " + pos.getX() + " " + pos.getY() + " " + pos.getZ()
                    + ": no GregTech machine, cable or pipe");
        }
        int tankIndex = 0;
        for (var trait : machine.getTraits()) {
            if (trait instanceof NotifiableEnergyContainer e && !m.containsKey("EU stored")) {
                m.put("EU stored", (double) e.getEnergyStored());
                // GTCEu's sums over the machine's last full second: what came in, what went out (recipes, charging).
                if (e.getInputVoltage() == 0 && e.getOutputVoltage() > 0) {
                    m.put("EU given out in the last second", (double) e.getOutputPerSec());
                } else {
                    m.put("EU received in the last second", (double) e.getInputPerSec());
                    m.put("EU used in the last second", (double) e.getOutputPerSec());
                }
            } else if (trait instanceof NotifiableFluidTank t) {
                for (int i = 0; i < t.getTanks(); i++, tankIndex++) {
                    var fs = t.getFluidInTank(i);
                    String name = fs.isEmpty() ? "empty" : BuiltInRegistries.FLUID.getKey(fs.getFluid()).toString();
                    m.put("tank " + tankIndex + " mB (" + name + ")", (double) fs.getAmount());
                }
            }
        }
        if (machine instanceof IRecipeLogicMachine rlm) {
            m.put("working (1 = yes)", rlm.getRecipeLogic().isWorking() ? 1.0 : 0.0);
            m.put("recipe progress ticks", (double) rlm.getProgress());
        }
        if (machine instanceof SteamBoilerMachine boiler) {
            m.put("temperature", (double) boiler.getCurrentTemperature());
        }
        return m;
    }

    /**
     * Readings over the whole watch, per name: first, last, min, max, average and change per second. A name missing
     * from a sample counts as 0: a fluid that was not there yet, or had drained.
     */
    static JsonObject summarise(java.util.List<Map<String, Double>> samples, double seconds) {
        JsonObject out = new JsonObject();
        Set<String> names = new LinkedHashSet<>();
        samples.forEach(s -> names.addAll(s.keySet()));
        Map<String, double[]> acc = new LinkedHashMap<>();  // first, last, min, max, sum
        for (var s : samples) {
            for (String name : names) {
                double v = s.getOrDefault(name, 0.0);
                double[] a = acc.computeIfAbsent(name, k -> new double[]{v, v, v, v, 0});
                a[1] = v;
                a[2] = Math.min(a[2], v);
                a[3] = Math.max(a[3], v);
                a[4] += v;
            }
        }
        for (var e : acc.entrySet()) {
            double[] a = e.getValue();
            JsonObject j = new JsonObject();
            j.addProperty("first", round(a[0]));
            j.addProperty("last", round(a[1]));
            if (a[2] != a[3]) {
                j.addProperty("min", round(a[2]));
                j.addProperty("max", round(a[3]));
            }
            j.addProperty("average", round(a[4] / samples.size()));
            if (seconds > 0 && a[1] != a[0]) {
                j.addProperty("changePerSecond", round((a[1] - a[0]) / seconds));
            }
            out.add(e.getKey(), j);
        }
        return out;
    }

    private static double round(double v) {
        return Math.round(v * 100) / 100.0;
    }
}
