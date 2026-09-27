package io.github.aremn.arena;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import net.minecraft.client.Minecraft;
import net.minecraft.core.RegistryAccess;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.item.crafting.Recipe;
import net.minecraftforge.fml.ModList;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * EMI's recipe tree (bill of materials), which the player has in this pack: pick an item and an amount, get the whole
 * breakdown into raw materials. Built from the same recipes the viewer shows. Like EMI, an item is expanded on its
 * own when exactly one recipe makes it (not counting ones that loop back into the tree), or when exactly one of its
 * recipes is hand crafting (else smelting); otherwise the tree stops there and lists it under `choose` until the
 * player picks one (`prefer`). The item asked for always uses the viewer's first recipe unless `prefer` says otherwise. `stop` treats an item as already
 * available. Tools used in crafting (hammer, file ...) count once; fluids and items with no recipe are raw.
 */
final class RecipeTree {
    private RecipeTree() {
    }

    private static final boolean GT = ModList.get().isLoaded("gtceu");
    private static final int MAX_DEPTH = 10;
    private static final int MAX_STEPS = 60;

    /** An item or fluid amount; `options` > 1 when the recipe accepts several items (the first is used). */
    record Part(Item item, String fluid, long amount, int options) {
        static Part item(Item item, long amount, int options) {
            return new Part(item, null, amount, options);
        }

        static Part fluid(String fluid, long amountMb) {
            return new Part(null, fluid, amountMb, 1);
        }

        String id() {
            return item != null ? BuiltInRegistries.ITEM.getKey(item).toString() : fluid;
        }
    }

    private static final class Plan {
        final Map<String, String> prefer;
        final Set<String> stop;
        final Map<String, Long> raw = new LinkedHashMap<>();
        final Map<String, Long> have = new LinkedHashMap<>();   // surplus from earlier batches
        final Set<String> tools = new java.util.TreeSet<>();
        final Map<String, Recipe<?>> chosen = new LinkedHashMap<>();
        final List<String> steps = new ArrayList<>();
        final Set<String> multiOption = new java.util.TreeSet<>();
        final Map<String, Integer> choose = new java.util.TreeMap<>();
        boolean truncated;

        Plan(Map<String, String> prefer, Set<String> stop) {
            this.prefer = prefer;
            this.stop = stop;
        }
    }

    static JsonObject build(String itemId, long count, Map<String, String> prefer, Set<String> stop) {
        Item target = RecipeViewer.itemById(itemId);
        Plan plan = new Plan(prefer, stop);
        RegistryAccess ra = Minecraft.getInstance().level.registryAccess();
        need(plan, target, Math.max(1, count), new ArrayList<>(), ra);

        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        o.addProperty("item", itemId);
        o.addProperty("count", count);
        JsonObject raw = new JsonObject();
        plan.raw.forEach((k, v) -> raw.addProperty(k, k.contains(":") && BuiltInRegistries.ITEM.containsKey(
                new net.minecraft.resources.ResourceLocation(k)) ? String.valueOf(v) : v + " mB"));
        o.add("raw", raw);
        JsonArray tools = new JsonArray();
        plan.tools.forEach(tools::add);
        o.add("tools", tools);
        JsonArray steps = new JsonArray();
        // Deepest first: the order in which things are made.
        for (int i = plan.steps.size() - 1; i >= 0; i--) {
            steps.add(plan.steps.get(i));
        }
        o.add("steps", steps);
        JsonObject recipes = new JsonObject();
        plan.chosen.forEach((k, r) -> recipes.addProperty(k, r.getId().toString()));
        o.add("recipesUsed", recipes);
        if (!plan.multiOption.isEmpty()) {
            JsonArray a = new JsonArray();
            plan.multiOption.forEach(a::add);
            o.add("anyOf", a);
            o.addProperty("anyOfNote", "these inputs accept several items; the first option was counted");
        }
        if (!plan.choose.isEmpty()) {
            JsonObject c = new JsonObject();
            plan.choose.forEach(c::addProperty);
            o.add("choose", c);
            o.addProperty("chooseNote", "these items have several recipes (count given) and were left as raw; pick one"
                    + " with prefer {item: recipe id} (see `recipes`) to expand them");
        }
        if (plan.truncated) {
            o.addProperty("note", "the tree is very deep; it was cut at " + MAX_DEPTH + " levels or " + MAX_STEPS
                    + " steps (use stop for intermediates you make separately)");
        }
        o.addProperty("howTo", "prefer {item: recipe id} picks or changes an item's recipe; stop [item] treats an"
                + " item as already available");
        return o;
    }

    private static void need(Plan plan, Item item, long amount, List<String> path, RegistryAccess ra) {
        String id = BuiltInRegistries.ITEM.getKey(item).toString();
        long surplus = plan.have.getOrDefault(id, 0L);
        if (surplus > 0) {
            long used = Math.min(surplus, amount);
            plan.have.put(id, surplus - used);
            amount -= used;
            if (amount == 0) {
                return;
            }
        }
        Recipe<?> recipe = path.size() >= MAX_DEPTH || plan.steps.size() >= MAX_STEPS || plan.stop.contains(id)
                ? null : choose(plan, item, id, path, ra);
        if (path.size() >= MAX_DEPTH || plan.steps.size() >= MAX_STEPS) {
            plan.truncated = true;
        }
        if (recipe == null) {
            plan.raw.merge(id, amount, Long::sum);
            return;
        }
        List<Part> outs = parts(recipe, false, ra);
        long per = outs.stream().filter(p -> item.equals(p.item())).mapToLong(Part::amount).sum();
        if (per <= 0) {
            throw new IllegalArgumentException(recipe.getId() + " does not surely make " + id);
        }
        long batches = (amount + per - 1) / per;
        long made = batches * per;
        if (made > amount) {
            plan.have.merge(id, made - amount, Long::sum);
        }
        for (Part out : outs) {  // by-products are available to the rest of the tree
            if (out.item() != null && !item.equals(out.item())) {
                plan.have.merge(out.id(), out.amount() * batches, Long::sum);
            }
        }
        plan.chosen.putIfAbsent(id, recipe);
        plan.steps.add(batches + "x " + RecipeViewer.typeId(recipe) + " -> " + made + "x " + id);
        List<String> deeper = new ArrayList<>(path);
        deeper.add(id);
        for (Part in : parts(recipe, true, ra)) {
            if (in.item() == null) {
                plan.raw.merge(in.fluid(), in.amount() * batches, Long::sum);
                continue;
            }
            if (in.options() > 1) {
                plan.multiOption.add(in.id());
            }
            if (isTool(in.item())) {
                plan.tools.add(in.id());
                continue;
            }
            need(plan, in.item(), in.amount() * batches, deeper, ra);
        }
    }

    private static Recipe<?> choose(Plan plan, Item item, String id, List<String> path, RegistryAccess ra) {
        String preferred = plan.prefer.get(id);
        if (preferred != null) {
            Recipe<?> r = RecipeViewer.byId(preferred);
            if (r == null) {
                throw new IllegalArgumentException("no recipe " + preferred + " (prefer for " + id + ")");
            }
            return r;
        }
        List<Recipe<?>> usable = new ArrayList<>();
        for (Recipe<?> r : RecipeViewer.producersOf(item)) {
            List<Part> outs = parts(r, false, ra);
            if (outs.stream().noneMatch(p -> item.equals(p.item()))) {
                continue;  // only as a chance output
            }
            boolean loops = parts(r, true, ra).stream().anyMatch(p -> p.item() != null
                    && (item.equals(p.item()) || path.contains(p.id())));
            if (!loops) {
                usable.add(r);
            }
        }
        if (usable.size() == 1 || (path.isEmpty() && !usable.isEmpty())) {
            return usable.get(0);  // the only recipe, or the item asked for (the viewer's first recipe)
        }
        // With several, the one a player would use by hand in the steam age: a single crafting-table recipe, else a
        // single furnace recipe. Otherwise the player picks.
        for (String type : List.of("minecraft:crafting", "minecraft:smelting")) {
            List<Recipe<?>> ofType = usable.stream().filter(r -> RecipeViewer.typeId(r).equals(type)).toList();
            if (ofType.size() == 1) {
                return ofType.get(0);
            }
        }
        if (usable.size() > 1) {
            plan.choose.put(id, usable.size());
        }
        return null;
    }

    private static List<Part> parts(Recipe<?> r, boolean inputs, RegistryAccess ra) {
        if (GT && GtRecipes.is(r)) {
            return GtRecipes.parts(r, inputs);
        }
        List<Part> out = new ArrayList<>();
        if (!inputs) {
            ItemStack res = r.getResultItem(ra);
            if (!res.isEmpty()) {
                out.add(Part.item(res.getItem(), res.getCount(), 1));
            }
            return out;
        }
        Map<String, Part> merged = new LinkedHashMap<>();
        for (Ingredient ing : r.getIngredients()) {
            ItemStack[] stacks = ing.getItems();
            if (stacks.length == 0) {
                continue;
            }
            Part p = Part.item(stacks[0].getItem(), 1, new HashSet<>(java.util.Arrays.stream(stacks)
                    .map(ItemStack::getItem).toList()).size());
            merged.merge(p.id(), p, (a, b) -> Part.item(a.item(), a.amount() + 1, a.options()));
        }
        out.addAll(merged.values());
        return out;
    }

    /** Crafting tools (GregTech hammers, files, saws ... and anything else that takes damage) are not used up. */
    private static boolean isTool(Item item) {
        return new ItemStack(item).isDamageableItem();
    }
}
