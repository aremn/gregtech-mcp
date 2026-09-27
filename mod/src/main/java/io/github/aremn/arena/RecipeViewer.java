package io.github.aremn.arena;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import net.minecraft.client.Minecraft;
import net.minecraft.core.RegistryAccess;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.AbstractCookingRecipe;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.item.crafting.Recipe;
import net.minecraftforge.fml.ModList;

import java.util.ArrayList;
import java.util.Collection;
import java.util.Comparator;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * The recipe viewer a player has (JEI/EMI): what makes an item, what an item is used in, item search.
 * Reads the client's recipe list, which is exactly what the viewer shows. No crafting-tree solver.
 */
final class RecipeViewer {
    private static final boolean GT = ModList.get().isLoaded("gtceu");
    private static final Map<Item, List<Recipe<?>>> PRODUCERS = new HashMap<>();
    private static final Map<Item, List<Recipe<?>>> CONSUMERS = new HashMap<>();
    private static Object indexedFor;

    private RecipeViewer() {
    }

    /** Line-per-part description used in results: inputs, outputs, machine, energy, time. */
    record Described(String type, List<String> in, List<String> out, List<String> notes) {
    }

    static JsonObject recipesFor(String itemId, String type, int offset, int limit) {
        return page("recipes producing " + itemId, index().producers(item(itemId)), type, offset, limit);
    }

    static JsonObject usesOf(String itemId, String type, int offset, int limit) {
        return page("recipes using " + itemId, index().consumers(item(itemId)), type, offset, limit);
    }

    /** Like typing into the viewer's search bar: matches ids and display names. */
    static JsonObject search(String query, int limit) {
        String q = query.toLowerCase().trim();
        if (q.length() < 2) {
            throw new IllegalArgumentException("query must be at least 2 characters");
        }
        JsonArray hits = new JsonArray();
        int total = 0;
        for (Item item : BuiltInRegistries.ITEM) {
            ResourceLocation id = BuiltInRegistries.ITEM.getKey(item);
            String name = item.getDescription().getString();
            if (id.toString().contains(q) || name.toLowerCase().contains(q)) {
                if (total++ < limit) {
                    hits.add(id + " — " + name);
                }
            }
        }
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        o.addProperty("total", total);
        o.add("items", hits);
        return o;
    }

    // ------------------------------------------------------------ index

    private record Index(Map<Item, List<Recipe<?>>> p, Map<Item, List<Recipe<?>>> c) {
        List<Recipe<?>> producers(Item i) {
            return p.getOrDefault(i, List.of());
        }

        List<Recipe<?>> consumers(Item i) {
            return c.getOrDefault(i, List.of());
        }
    }

    private static synchronized Index index() {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            throw new IllegalStateException("not in a world");
        }
        Object manager = mc.level.getRecipeManager();
        Collection<Recipe<?>> all = mc.level.getRecipeManager().getRecipes();
        if (indexedFor != manager) {
            PRODUCERS.clear();
            CONSUMERS.clear();
            RegistryAccess ra = mc.level.registryAccess();
            for (Recipe<?> r : all) {
                for (Item out : outputs(r, ra)) {
                    PRODUCERS.computeIfAbsent(out, k -> new ArrayList<>()).add(r);
                }
                for (Item in : inputs(r)) {
                    CONSUMERS.computeIfAbsent(in, k -> new ArrayList<>()).add(r);
                }
            }
            Comparator<Recipe<?>> order = Comparator.comparingInt(RecipeViewer::rank)
                    .thenComparing(r -> r.getId().toString());
            PRODUCERS.values().forEach(l -> l.sort(order));
            CONSUMERS.values().forEach(l -> l.sort(order));
            indexedFor = manager;
        }
        return new Index(PRODUCERS, CONSUMERS);
    }

    /** The viewer's recipes producing `item`, in the viewer's order (for the recipe tree). */
    static List<Recipe<?>> producersOf(Item item) {
        return index().producers(item);
    }

    static Recipe<?> byId(String id) {
        Minecraft mc = Minecraft.getInstance();
        return mc.level.getRecipeManager().byKey(new ResourceLocation(id)).orElse(null);
    }

    static Item itemById(String id) {
        return item(id);
    }

    /** Handcrafting first, then furnaces, then machines. */
    private static int rank(Recipe<?> r) {
        String type = typeId(r);
        if (type.equals("minecraft:crafting")) {
            return 0;
        }
        if (type.startsWith("minecraft:")) {
            return 1;
        }
        return 2;
    }

    private static Set<Item> outputs(Recipe<?> r, RegistryAccess ra) {
        if (GT && GtRecipes.is(r)) {
            return GtRecipes.outputItems(r);
        }
        ItemStack out = r.getResultItem(ra);
        return out.isEmpty() ? Set.of() : Set.of(out.getItem());
    }

    private static Set<Item> inputs(Recipe<?> r) {
        if (GT && GtRecipes.is(r)) {
            return GtRecipes.inputItems(r);
        }
        Set<Item> items = new LinkedHashSet<>();
        for (Ingredient ing : r.getIngredients()) {
            for (ItemStack s : ing.getItems()) {
                items.add(s.getItem());
            }
        }
        return items;
    }

    // ------------------------------------------------------------ describing

    /** The viewer's category tabs: recipe type -> count, plus an optional filter on the type name. */
    private static JsonObject page(String what, List<Recipe<?>> all, String type, int offset, int limit) {
        RegistryAccess ra = Minecraft.getInstance().level.registryAccess();
        Map<String, Integer> tabs = new LinkedHashMap<>();
        List<Recipe<?>> recipes = new ArrayList<>();
        String f = type == null || type.isBlank() ? null : type.toLowerCase();
        for (Recipe<?> r : all) {
            String t = typeName(r);
            tabs.merge(t, 1, Integer::sum);
            if (f == null || t.toLowerCase().contains(f)) {
                recipes.add(r);
            }
        }
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        o.addProperty("query", what + (f != null ? " (type " + type + ")" : ""));
        if (tabs.size() > 1) {
            JsonObject t = new JsonObject();
            tabs.forEach(t::addProperty);
            o.add("types", t);
        }
        o.addProperty("total", recipes.size());
        o.addProperty("offset", offset);
        JsonArray list = new JsonArray();
        for (int i = offset; i < Math.min(recipes.size(), offset + limit); i++) {
            list.add(toJson(recipes.get(i), ra));
        }
        o.add("recipes", list);
        if (offset + limit < recipes.size()) {
            o.addProperty("more", "call again with offset " + (offset + limit));
        }
        return o;
    }

    private static String typeName(Recipe<?> r) {
        return GT && GtRecipes.is(r) ? GtRecipes.describe(r).type() : typeId(r);
    }

    private static JsonObject toJson(Recipe<?> r, RegistryAccess ra) {
        Described d = GT && GtRecipes.is(r) ? GtRecipes.describe(r) : vanilla(r, ra);
        JsonObject o = new JsonObject();
        o.addProperty("type", d.type());
        o.add("in", strings(d.in()));
        o.add("out", strings(d.out()));
        if (!d.notes().isEmpty()) {
            o.add("notes", strings(d.notes()));
        }
        o.addProperty("id", r.getId().toString());
        return o;
    }

    private static Described vanilla(Recipe<?> r, RegistryAccess ra) {
        Map<String, Integer> counts = new LinkedHashMap<>();
        for (Ingredient ing : r.getIngredients()) {
            if (!ing.isEmpty()) {
                counts.merge(options(ing.getItems()), 1, Integer::sum);
            }
        }
        List<String> in = new ArrayList<>();
        counts.forEach((k, v) -> in.add(v + "x " + k));
        ItemStack out = r.getResultItem(ra);
        List<String> notes = new ArrayList<>();
        if (r instanceof AbstractCookingRecipe c) {
            notes.add(c.getCookingTime() + " ticks");
        }
        if (typeId(r).equals("minecraft:crafting") && r.canCraftInDimensions(2, 2)) {
            notes.add("fits the 2x2 inventory grid");
        } else if (typeId(r).equals("minecraft:crafting")) {
            notes.add("needs a crafting table");
        }
        return new Described(typeId(r), in, List.of(out.getCount() + "x " + BuiltInRegistries.ITEM.getKey(out.getItem())), notes);
    }

    /** "minecraft:oak_planks" or "one of [a, b, c +12 more]". */
    static String options(ItemStack[] stacks) {
        List<String> ids = new ArrayList<>();
        for (ItemStack s : stacks) {
            String id = BuiltInRegistries.ITEM.getKey(s.getItem()).toString();
            if (!ids.contains(id)) {
                ids.add(id);
            }
        }
        if (ids.size() == 1) {
            return ids.get(0);
        }
        if (ids.isEmpty()) {
            return "(nothing)";
        }
        List<String> shown = ids.subList(0, Math.min(3, ids.size()));
        return "one of [" + String.join(", ", shown) + (ids.size() > 3 ? " +" + (ids.size() - 3) + " more" : "") + "]";
    }

    static String typeId(Recipe<?> r) {
        ResourceLocation key = BuiltInRegistries.RECIPE_TYPE.getKey(r.getType());
        return key == null ? r.getType().toString() : key.toString();
    }

    /**
     * The tooltip a player sees when hovering the item: GregTech tools list their mining level, speed, durability and
     * abilities (3x3 mining, tree felling) there. Uses the stack in the inventory if there is one (its real
     * durability), else a fresh stack.
     */
    static JsonObject itemInfo(String itemId) {
        Minecraft mc = Minecraft.getInstance();
        Item it = item(itemId);
        ItemStack stack = null;
        if (mc.player != null) {
            for (ItemStack s : mc.player.getInventory().items) {
                if (s.is(it)) {
                    stack = s;
                    break;
                }
            }
        }
        boolean held = stack != null;
        if (stack == null) {
            stack = new ItemStack(it);
        }
        // GregTech writes colour codes into the text and repeats some lines; the player reads each once.
        Set<String> seen = new LinkedHashSet<>();
        for (var line : stack.getTooltipLines(mc.player, net.minecraft.world.item.TooltipFlag.NORMAL)) {
            String text = net.minecraft.ChatFormatting.stripFormatting(line.getString());
            if (text != null && !text.isBlank()) {
                seen.add(text.strip());
            }
        }
        JsonArray lines = new JsonArray();
        seen.forEach(lines::add);
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        o.addProperty("item", itemId);
        o.addProperty("fromInventory", held);
        o.add("tooltip", lines);
        return o;
    }

    private static Item item(String id) {
        return BuiltInRegistries.ITEM.getOptional(new ResourceLocation(id))
                .orElseThrow(() -> new IllegalArgumentException("unknown item " + id + " (use search_items)"));
    }

    private static JsonArray strings(List<String> list) {
        JsonArray a = new JsonArray();
        list.forEach(a::add);
        return a;
    }
}
