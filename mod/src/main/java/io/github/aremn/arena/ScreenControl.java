package io.github.aremn.arena;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.Container;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ClickType;
import net.minecraft.world.inventory.CraftingMenu;
import net.minecraft.world.inventory.InventoryMenu;
import net.minecraft.world.inventory.Slot;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.CraftingRecipe;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.item.crafting.ShapedRecipe;

import java.util.ArrayList;
import java.util.List;

/**
 * Container screens: what is in them, clicking slots, and crafting the way JEI's "+" button does it
 * (moving ingredients from the inventory into the grid, then taking the result).
 */
final class ScreenControl {
    private ScreenControl() {
    }

    static JsonObject openInventory() {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = requirePlayer(mc);
        if (!(mc.screen instanceof AbstractContainerScreen<?>)) {
            mc.setScreen(new InventoryScreen(p));
        }
        return describe();
    }

    static JsonObject close() {
        Minecraft mc = Minecraft.getInstance();
        requirePlayer(mc);
        if (mc.screen != null) {
            mc.player.closeContainer();
            mc.setScreen(null);
        }
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        return o;
    }

    /** The open container: every slot with its menu index, owner and contents. */
    static JsonObject describe() {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = requirePlayer(mc);
        AbstractContainerMenu menu = menu(mc);
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        o.addProperty("screen", mc.screen.getClass().getSimpleName());
        o.addProperty("title", mc.screen.getTitle().getString());
        o.addProperty("menu", menu.getClass().getSimpleName());
        ItemStack carried = menu.getCarried();
        o.add("carried", carried.isEmpty() ? null : StateReader.stack(carried));
        JsonArray slots = new JsonArray();
        for (Slot slot : menu.slots) {
            JsonObject s = new JsonObject();
            s.addProperty("slot", slot.index);
            s.addProperty("owner", owner(slot, p));
            if (slot.container instanceof Inventory) {
                s.addProperty("invSlot", slot.getContainerSlot());
            }
            ItemStack stack = slot.getItem();
            if (!stack.isEmpty()) {
                s.add("item", StateReader.stack(stack));
            }
            slots.add(s);
        }
        o.add("slots", slots);
        o.addProperty("note", "'slot' is the menu index used by click_slot; player slots are listed too");
        return o;
    }

    /** One mouse click on a menu slot. mode: pickup (left/right via button), quick_move (shift), swap (button = hotbar 0-8), throw. */
    static JsonObject click(int slot, int button, String mode) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = requirePlayer(mc);
        AbstractContainerMenu menu = menu(mc);
        if (slot < -999 || slot >= menu.slots.size()) {
            throw new IllegalArgumentException("slot out of range 0-" + (menu.slots.size() - 1));
        }
        ClickType type = switch (mode) {
            case "pickup" -> ClickType.PICKUP;
            case "quick_move" -> ClickType.QUICK_MOVE;
            case "swap" -> ClickType.SWAP;
            case "throw" -> ClickType.THROW;
            case "pickup_all" -> ClickType.PICKUP_ALL;
            default -> throw new IllegalArgumentException("mode: pickup | quick_move | swap | throw | pickup_all");
        };
        mc.gameMode.handleInventoryMouseClick(menu.containerId, slot, button, type, p);
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        ItemStack carried = menu.getCarried();
        o.add("carried", carried.isEmpty() ? null : StateReader.stack(carried));
        o.add("slotNow", slot >= 0 && !menu.getSlot(slot).getItem().isEmpty() ? StateReader.stack(menu.getSlot(slot).getItem()) : null);
        return o;
    }

    /**
     * Crafts `times` batches of the recipe that makes `itemId`, in the open inventory (2x2) or crafting table (3x3).
     * Like JEI's transfer button: only uses what is in the player's inventory.
     */
    static JsonObject craft(String itemId, int times) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = requirePlayer(mc);
        AbstractContainerMenu menu = menu(mc);
        int gridSize;
        int firstGrid;
        if (menu instanceof CraftingMenu) {
            gridSize = 3;
            firstGrid = 1;
        } else if (menu instanceof InventoryMenu) {
            gridSize = 2;
            firstGrid = 1;
        } else {
            throw new IllegalStateException("open the inventory (2x2) or a crafting table (3x3) first");
        }
        if (!menu.getCarried().isEmpty()) {
            throw new IllegalStateException("put down the carried item first");
        }
        Item target = BuiltInRegistries.ITEM.getOptional(new ResourceLocation(itemId))
                .orElseThrow(() -> new IllegalArgumentException("unknown item " + itemId));

        List<CraftingRecipe> candidates = new ArrayList<>();
        for (CraftingRecipe r : mc.level.getRecipeManager().getAllRecipesFor(RecipeType.CRAFTING)) {
            if (r.getResultItem(mc.level.registryAccess()).is(target) && fits(r, gridSize)) {
                candidates.add(r);
            }
        }
        if (candidates.isEmpty()) {
            throw new IllegalArgumentException("no crafting recipe for " + itemId + " fits a " + gridSize + "x" + gridSize + " grid");
        }

        JsonArray tried = new JsonArray();
        int made = 0;
        for (CraftingRecipe recipe : candidates) {
            List<Ingredient> layout = layout(recipe, gridSize);
            String missing = null;
            while (made < times) {
                missing = fillGrid(mc, p, menu, layout, firstGrid);
                if (missing != null) {
                    break;
                }
                ItemStack result = menu.getSlot(0).getItem();
                if (result.isEmpty() || !result.is(target)) {
                    missing = "grid filled but no result appeared (recipe may need something else)";
                    break;
                }
                mc.gameMode.handleInventoryMouseClick(menu.containerId, 0, 0, ClickType.QUICK_MOVE, p);
                made++;
            }
            clearGrid(mc, p, menu, firstGrid, gridSize * gridSize);
            if (made >= times) {
                break;
            }
            tried.add(recipe.getId() + ": " + missing);
            if (made > 0) {
                break;
            }
        }

        JsonObject o = new JsonObject();
        o.addProperty("ok", made > 0);
        o.addProperty("item", itemId);
        o.addProperty("batches", made);
        o.addProperty("requested", times);
        if (made < times) {
            o.add("problems", tried);
        }
        return o;
    }

    private static boolean fits(CraftingRecipe r, int grid) {
        if (r instanceof ShapedRecipe s) {
            return s.getWidth() <= grid && s.getHeight() <= grid;
        }
        return r.getIngredients().size() <= grid * grid;
    }

    /** Ingredient per grid cell (row-major), Ingredient.EMPTY for empty cells. */
    private static List<Ingredient> layout(CraftingRecipe r, int grid) {
        List<Ingredient> cells = new ArrayList<>();
        for (int i = 0; i < grid * grid; i++) {
            cells.add(Ingredient.EMPTY);
        }
        List<Ingredient> ings = r.getIngredients();
        if (r instanceof ShapedRecipe s) {
            for (int y = 0; y < s.getHeight(); y++) {
                for (int x = 0; x < s.getWidth(); x++) {
                    cells.set(y * grid + x, ings.get(y * s.getWidth() + x));
                }
            }
        } else {
            for (int i = 0; i < ings.size(); i++) {
                cells.set(i, ings.get(i));
            }
        }
        return cells;
    }

    /** Puts one matching item into each grid cell from the player's inventory. Returns what is missing, or null. */
    private static String fillGrid(Minecraft mc, LocalPlayer p, AbstractContainerMenu menu, List<Ingredient> layout, int firstGrid) {
        for (int cell = 0; cell < layout.size(); cell++) {
            Ingredient ing = layout.get(cell);
            if (ing.isEmpty()) {
                continue;
            }
            int gridSlot = firstGrid + cell;
            if (!menu.getSlot(gridSlot).getItem().isEmpty()) {
                continue;
            }
            int source = -1;
            for (Slot s : menu.slots) {
                if (s.container instanceof Inventory && s.hasItem() && ing.test(s.getItem())) {
                    source = s.index;
                    break;
                }
            }
            if (source < 0) {
                ItemStack[] options = ing.getItems();
                return "missing ingredient for cell " + cell + ": "
                        + (options.length > 0 ? BuiltInRegistries.ITEM.getKey(options[0].getItem()) + (options.length > 1 ? " (or " + (options.length - 1) + " alternatives)" : "") : "?");
            }
            // Pick the stack up, drop exactly one into the cell with a right click, put the rest back.
            mc.gameMode.handleInventoryMouseClick(menu.containerId, source, 0, ClickType.PICKUP, p);
            mc.gameMode.handleInventoryMouseClick(menu.containerId, gridSlot, 1, ClickType.PICKUP, p);
            mc.gameMode.handleInventoryMouseClick(menu.containerId, source, 0, ClickType.PICKUP, p);
        }
        return null;
    }

    /** Moves anything left in the grid (e.g. damaged tools, spare ingredients) back to the inventory. */
    private static void clearGrid(Minecraft mc, LocalPlayer p, AbstractContainerMenu menu, int firstGrid, int cells) {
        for (int i = 0; i < cells; i++) {
            if (menu.getSlot(firstGrid + i).hasItem()) {
                mc.gameMode.handleInventoryMouseClick(menu.containerId, firstGrid + i, 0, ClickType.QUICK_MOVE, p);
            }
        }
    }

    private static String owner(Slot slot, LocalPlayer p) {
        Container c = slot.container;
        if (c instanceof Inventory) {
            return "player";
        }
        return c.getClass().getSimpleName();
    }

    private static AbstractContainerMenu menu(Minecraft mc) {
        if (!(mc.screen instanceof AbstractContainerScreen<?> screen)) {
            throw new IllegalStateException("no container screen is open (use open_inventory, or use a block)");
        }
        return screen.getMenu();
    }

    static LocalPlayer requirePlayer(Minecraft mc) {
        if (mc.player == null || mc.level == null) {
            throw new IllegalStateException("not in a world");
        }
        return mc.player;
    }
}
