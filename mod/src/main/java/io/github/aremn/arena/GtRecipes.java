package io.github.aremn.arena;

import com.gregtechceu.gtceu.api.capability.recipe.RecipeCapability;
import com.gregtechceu.gtceu.api.recipe.GTRecipe;
import com.gregtechceu.gtceu.api.recipe.RecipeHelper;
import com.gregtechceu.gtceu.api.recipe.content.Content;
import com.gregtechceu.gtceu.api.recipe.ingredient.EnergyStack;
import com.gregtechceu.gtceu.api.recipe.ingredient.FluidIngredient;
import com.gregtechceu.gtceu.api.recipe.ingredient.IntCircuitIngredient;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.item.crafting.Recipe;
import net.minecraftforge.fluids.FluidStack;
import net.minecraftforge.registries.ForgeRegistries;

import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/** GregTech machine recipes as the recipe viewer shows them. Only loaded when GTCEu is present. */
final class GtRecipes {
    private GtRecipes() {
    }

    static boolean is(Recipe<?> r) {
        return r instanceof GTRecipe;
    }

    static Set<Item> outputItems(Recipe<?> r) {
        return items(((GTRecipe) r).outputs);
    }

    static Set<Item> inputItems(Recipe<?> r) {
        return items(((GTRecipe) r).inputs);
    }

    private static Set<Item> items(Map<RecipeCapability<?>, List<Content>> contents) {
        Set<Item> out = new LinkedHashSet<>();
        for (List<Content> list : contents.values()) {
            for (Content c : list) {
                if (c.content instanceof Ingredient ing && !(ing instanceof IntCircuitIngredient)) {
                    for (ItemStack s : ing.getItems()) {
                        out.add(s.getItem());
                    }
                }
            }
        }
        return out;
    }

    /** Items and fluids of a GregTech recipe for the recipe tree: consumed inputs, or guaranteed outputs. */
    static List<RecipeTree.Part> parts(Recipe<?> recipe, boolean inputs) {
        GTRecipe r = (GTRecipe) recipe;
        List<RecipeTree.Part> out = new ArrayList<>();
        (inputs ? r.inputs : r.outputs).values().forEach(list -> list.forEach(c -> {
            boolean certain = c.chance >= c.maxChance;
            if (inputs ? c.chance == 0 : !certain) {
                return;  // catalysts and chance outputs do not count
            }
            if (c.content instanceof IntCircuitIngredient) {
                return;
            }
            if (c.content instanceof Ingredient ing) {
                ItemStack[] stacks = ing.getItems();
                if (stacks.length > 0) {
                    out.add(RecipeTree.Part.item(stacks[0].getItem(), stacks[0].getCount(), stacks.length));
                }
            } else if (c.content instanceof FluidIngredient fluid) {
                FluidStack[] stacks = fluid.getStacks();
                if (stacks.length > 0) {
                    out.add(RecipeTree.Part.fluid(String.valueOf(ForgeRegistries.FLUIDS.getKey(stacks[0].getFluid())),
                            stacks[0].getAmount()));
                }
            }
        }));
        return out;
    }

    static RecipeViewer.Described describe(Recipe<?> recipe) {
        GTRecipe r = (GTRecipe) recipe;
        List<String> in = new ArrayList<>();
        List<String> out = new ArrayList<>();
        List<String> notes = new ArrayList<>();
        r.inputs.values().forEach(list -> list.forEach(c -> add(in, c, true)));
        r.outputs.values().forEach(list -> list.forEach(c -> add(out, c, false)));
        // Per-tick inputs are energy (and sometimes fluids consumed every tick).
        r.tickInputs.values().forEach(list -> list.forEach(c -> {
            if (!(c.content instanceof EnergyStack) && !(c.content instanceof Number)) {
                add(in, c, true);
                in.set(in.size() - 1, in.get(in.size() - 1) + " per tick");
            }
        }));
        EnergyStack eu = RecipeHelper.getRealEUt(r);
        if (eu != null && !eu.isEmpty()) {
            notes.add(eu.voltage() * eu.amperage() + " EU/t" + (eu.amperage() > 1 ? " (" + eu.amperage() + " A)" : ""));
        }
        notes.add(r.duration + " ticks");
        if (!r.conditions.isEmpty()) {
            List<String> conds = new ArrayList<>();
            r.conditions.forEach(c -> conds.add(c.getClass().getSimpleName().replace("Condition", "")));
            notes.add("conditions: " + String.join(", ", conds));
        }
        String machine = r.recipeType.registryName.toString();
        return new RecipeViewer.Described(machine + " (machine)", in, out, notes);
    }

    private static void add(List<String> into, Content c, boolean input) {
        String text;
        if (c.content instanceof IntCircuitIngredient circuit) {
            ItemStack[] stacks = circuit.getItems();
            int config = stacks.length > 0 && stacks[0].getTag() != null ? stacks[0].getTag().getInt("Configuration") : -1;
            into.add("programmed circuit " + config + " (not consumed)");
            return;
        } else if (c.content instanceof Ingredient ing) {
            ItemStack[] stacks = ing.getItems();
            int count = stacks.length > 0 ? stacks[0].getCount() : 1;
            text = count + "x " + RecipeViewer.options(stacks);
        } else if (c.content instanceof FluidIngredient fluid) {
            FluidStack[] stacks = fluid.getStacks();
            if (stacks.length == 0) {
                return;
            }
            List<String> ids = new ArrayList<>();
            for (FluidStack s : stacks) {
                ids.add(String.valueOf(ForgeRegistries.FLUIDS.getKey(s.getFluid())));
            }
            text = stacks[0].getAmount() + "mB " + (ids.size() == 1 ? ids.get(0) : "one of " + ids);
        } else {
            text = String.valueOf(c.content);
        }
        if (c.chance == 0 && input) {
            text += " (not consumed)";
        } else if (c.chance < c.maxChance) {
            text += String.format(" (%.1f%% chance)", 100.0 * c.chance / c.maxChance);
        }
        into.add(text);
    }
}
