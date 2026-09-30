package io.github.aremn.arena;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.gregtechceu.gtceu.api.capability.recipe.FluidRecipeCapability;
import com.gregtechceu.gtceu.api.capability.recipe.ItemRecipeCapability;
import com.gregtechceu.gtceu.api.data.chemical.ChemicalHelper;
import com.gregtechceu.gtceu.api.data.chemical.material.Material;
import com.gregtechceu.gtceu.api.data.chemical.material.stack.MaterialEntry;
import com.gregtechceu.gtceu.api.machine.MetaMachine;
import com.gregtechceu.gtceu.api.machine.steam.SteamBoilerMachine;
import com.gregtechceu.gtceu.api.machine.steam.SteamMachine;
import com.gregtechceu.gtceu.api.machine.trait.RecipeLogic;
import com.gregtechceu.gtceu.api.recipe.GTRecipe;
import com.gregtechceu.gtceu.api.recipe.content.Content;
import com.gregtechceu.gtceu.api.recipe.ingredient.EnergyStack;
import com.gregtechceu.gtceu.api.recipe.ingredient.FluidIngredient;
import com.gregtechceu.gtceu.common.machine.multiblock.primitive.CharcoalPileIgniterMachine;
import com.gregtechceu.gtceu.common.machine.multiblock.primitive.PrimitiveWorkableMachine;
import com.gregtechceu.gtceu.common.machine.multiblock.steam.LargeBoilerMachine;
import com.gregtechceu.gtceu.common.machine.multiblock.steam.SteamParallelMultiblockMachine;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraftforge.fluids.FluidStack;
import net.minecraftforge.registries.ForgeRegistries;

import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/**
 * The production ledger's GregTech part: a machine has just finished a recipe (called from the mixin into
 * RecipeLogic#onRecipeFinish, on the server thread, before the outputs are handed out). Only loaded with GTCEu.
 *
 * Energy in GTCEu 7 is a (voltage, amperage) stack among the recipe's per-tick inputs (a consumer) or outputs (a
 * generator). The ledger reports the EU/t of the recipe as the recipe viewer shows it (voltage x amperage), signed:
 * positive for a consumer, negative for a generator; taken from the original recipe, not the overclocked copy the
 * machine runs. The duration is the one the machine really ran (after overclocking).
 */
final class GtLedger {
    private GtLedger() {
    }

    static void finished(RecipeLogic logic) {
        GTRecipe run = logic.getLastRecipe();
        if (run == null) {
            return;
        }
        MetaMachine machine = logic.machine.self();
        if (!(machine.getLevel() instanceof ServerLevel level)) {
            return;
        }
        JsonObject o = new JsonObject();
        o.addProperty("type", "recipe");
        o.addProperty("gt", level.getServer().overworld().getGameTime());
        o.addProperty("machine", machine.getDefinition().getId().toString());
        o.addProperty("dim", level.dimension().location().toString());
        JsonArray pos = new JsonArray();
        pos.add(machine.getPos().getX());
        pos.add(machine.getPos().getY());
        pos.add(machine.getPos().getZ());
        o.add("pos", pos);
        o.addProperty("recipe", String.valueOf(run.id));
        o.addProperty("rtype", run.recipeType.registryName.toString());
        boolean steam = machine instanceof SteamMachine || machine instanceof SteamParallelMultiblockMachine;
        boolean primitive = machine instanceof PrimitiveWorkableMachine || machine instanceof CharcoalPileIgniterMachine;
        o.addProperty("kind", steam ? "steam" : primitive ? "primitive" : "electric");
        long actual = signedEUt(run);
        boolean boiler = machine instanceof SteamBoilerMachine || machine instanceof LargeBoilerMachine;
        o.addProperty("gen", boiler || actual < 0);

        // The original recipe: the one the machine matched, else the same id in the recipe manager, else worked
        // back from the copy (overclocks multiply EU/t by 4 each in the usual case, not in every one).
        GTRecipe origin = logic.getLastOriginRecipe();
        String source = "origin";
        if (origin == null && run.id != null) {
            origin = level.getServer().getRecipeManager().byKey(run.id)
                    .filter(r -> r instanceof GTRecipe).map(r -> (GTRecipe) r).orElse(null);
            source = "recipe_manager";
        }
        long eut;
        if (origin != null) {
            eut = signedEUt(origin) / Math.max(1, origin.parallels);
        } else {
            eut = (actual / Math.max(1, run.parallels)) >> (2 * Math.max(0, run.ocLevel));
            source = "derived";
        }
        o.addProperty("eut", eut);
        o.addProperty("eut_src", source);
        o.addProperty("eut_actual", actual);
        o.addProperty("duration", run.duration);
        o.addProperty("parallel", run.parallels);
        o.addProperty("oc", run.ocLevel);

        // Outputs of the copy (parallels included). Chanced ones are only named: what really dropped is not known here.
        Map<String, Long> items = new TreeMap<>();
        Map<String, Long> fluids = new TreeMap<>();
        JsonArray chanced = new JsonArray();
        for (Content c : run.getOutputContents(ItemRecipeCapability.CAP)) {
            if (!(c.content instanceof Ingredient ing) || ing.getItems().length == 0) {
                continue;
            }
            ItemStack s = ing.getItems()[0];
            String id = RefereeLedger.id(s);
            if (c.chance <= 0 || c.chance < c.maxChance) {
                chanced.add(id);
            } else {
                items.merge(id, (long) s.getCount(), Long::sum);
            }
        }
        for (Content c : run.getOutputContents(FluidRecipeCapability.CAP)) {
            if (!(c.content instanceof FluidIngredient fi) || fi.getStacks().length == 0) {
                continue;
            }
            FluidStack s = fi.getStacks()[0];
            String id = String.valueOf(ForgeRegistries.FLUIDS.getKey(s.getFluid()));
            if (c.chance <= 0 || c.chance < c.maxChance) {
                chanced.add(id);
            } else {
                fluids.merge(id, (long) fi.getAmount(), Long::sum);
            }
        }
        JsonObject out = new JsonObject();
        items.forEach(out::addProperty);
        JsonObject fout = new JsonObject();
        fluids.forEach(fout::addProperty);
        o.add("outputs", out);
        o.add("fluids", fout);
        o.add("chanced", chanced);
        RefereeLedger.add(o);
    }

    /** EU/t as the recipe viewer shows it (voltage x amperage): + consumed, - generated, 0 none. */
    private static long signedEUt(GTRecipe recipe) {
        EnergyStack in = recipe.getInputEUt();
        if (in != null && !in.isEmpty()) {
            return in.getTotalEU();
        }
        EnergyStack out = recipe.getOutputEUt();
        return out != null && !out.isEmpty() ? -out.getTotalEU() : 0;
    }

    /** A craft that only reshapes one material: the result and every input are forms of the same GregTech material. */
    static boolean remake(ItemStack result, List<ItemStack> inputs) {
        Material m = material(result);
        if (m == null || inputs.isEmpty()) {
            return false;
        }
        for (ItemStack s : inputs) {
            if (!m.equals(material(s))) {
                return false;
            }
        }
        return true;
    }

    private static Material material(ItemStack stack) {
        MaterialEntry e = ChemicalHelper.getMaterialEntry(stack.getItem());
        if (e == null || e.isEmpty() || e.material() == null || e.material().isNull()) {
            return null;
        }
        return e.material();
    }
}
