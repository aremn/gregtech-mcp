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

import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CompletableFuture;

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

    /** How many more of these items the inventory takes. The off hand only adds to a stack it already holds. */
    private static int room(Inventory inv, ItemStack items) {
        int room = 0;
        for (ItemStack there : inv.items) {
            room += there.isEmpty() ? items.getMaxStackSize() : spaceOn(there, items);
        }
        return room + spaceOn(inv.offhand.get(0), items);
    }

    private static int spaceOn(ItemStack there, ItemStack items) {
        return ItemStack.isSameItemSameTags(there, items) ? Math.max(0, there.getMaxStackSize() - there.getCount()) : 0;
    }

    /**
     * Closing drops what cannot go back into the inventory (crafting grid, carried item), as in the game.
     * Unless forced, refuse and say what would be dropped.
     */
    static JsonObject close(boolean force) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = requirePlayer(mc);
        JsonArray dropped = new JsonArray();
        if (mc.screen instanceof AbstractContainerScreen<?> s) {
            AbstractContainerMenu menu = s.getMenu();
            int cells = menu instanceof CraftingMenu ? 9 : menu instanceof InventoryMenu ? 4 : 0;
            clearGrid(mc, p, menu, 1, cells);
            for (int i = 1; i <= cells; i++) {
                ItemStack st = menu.getSlot(i).getItem();
                if (!st.isEmpty()) {
                    dropped.add(st.getCount() + "x " + BuiltInRegistries.ITEM.getKey(st.getItem()));
                }
            }
            ItemStack carried = menu.getCarried();
            int over = carried.getCount() - room(p.getInventory(), carried);
            if (over > 0) {
                dropped.add(over + "x " + BuiltInRegistries.ITEM.getKey(carried.getItem()) + " (carried)");
            }
            if (!dropped.isEmpty() && !force) {
                throw new IllegalStateException("inventory full: closing would drop " + dropped
                        + " on the ground; free a slot first, or close with force to drop them");
            }
        }
        if (mc.screen != null) {
            p.closeContainer();
            mc.setScreen(null);
        }
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        if (!dropped.isEmpty()) {
            o.add("dropped", dropped);
        }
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
        // Compact lines, not an object per slot: a screen listing every (mostly empty) slot of the player's own
        // inventory as JSON was a quarter of all the text the Player read (short-24h-1-6).
        JsonArray slots = new JsonArray();
        JsonArray yours = new JsonArray();
        int yoursEmpty = 0;
        java.util.Set<Integer> phantom = phantomSlots(mc);
        String lastOwner = null;
        int emptyFrom = -1, emptyTo = -1;  // a run of empty slots of one owner, shown as one line
        for (Slot slot : menu.slots) {
            ItemStack stack = slot.getItem();
            String owner = owner(slot, p);
            if (owner.equals("player")) {
                if (stack.isEmpty()) {
                    yoursEmpty++;
                } else {
                    yours.add(slot.index + " (inv " + slot.getContainerSlot() + "): " + StateReader.brief(stack));
                }
                continue;
            }
            boolean newGroup = !owner.equals(lastOwner);
            boolean plainEmpty = stack.isEmpty() && !phantom.contains(slot.index);
            if (emptyFrom >= 0 && (!plainEmpty || newGroup || slot.index != emptyTo + 1)) {
                slots.add(emptyFrom == emptyTo ? emptyFrom + ": empty" : emptyFrom + "-" + emptyTo + ": empty");
                emptyFrom = -1;
            }
            String groupMark = newGroup ? "   <- " + owner : "";
            lastOwner = owner;
            if (plainEmpty) {
                if (!groupMark.isEmpty()) {
                    slots.add(slot.index + ": empty" + groupMark);
                } else if (emptyFrom < 0) {
                    emptyFrom = emptyTo = slot.index;
                } else {
                    emptyTo = slot.index;
                }
                continue;
            }
            String line = slot.index + ": " + (stack.isEmpty() ? "empty" : StateReader.brief(stack));
            if (phantom.contains(slot.index)) {
                line += " [ghost slot]";
            }
            slots.add(line + groupMark);
        }
        if (emptyFrom >= 0) {
            slots.add(emptyFrom == emptyTo ? emptyFrom + ": empty" : emptyFrom + "-" + emptyTo + ": empty");
        }
        o.add("slots", slots);
        o.add("yours", yours);
        o.addProperty("yoursEmpty", yoursEmpty);
        if (net.minecraftforge.fml.ModList.get().isLoaded("ldlib") && ModularScreens.is(mc.screen)) {
            o.add("tanks", ModularScreens.describeTanks(mc.screen));
            o.add("buttons", ModularScreens.describeButtons(mc.screen));
        }
        o.addProperty("note", "numbers are the menu slots for click_slot. slots: this screen's own (\"<- owner\" where a "
                + "group starts); yours: your non-empty inventory slots (inv = inventory slot, 0-8 hotbar). A ghost slot "
                + "(filters) takes a copy: the item you click in stays on your cursor");
        return o;
    }

    /** One mouse click on a menu slot. mode: pickup (left/right via button), quick_move (shift), swap (button = hotbar 0-8), throw. */
    /**
     * Drag the carried stack across slots, as a player drags with a mouse button held: split evenly (left) or one item
     * into each (right). What is left stays on the cursor.
     */
    static JsonObject spread(java.util.List<Integer> slots, boolean oneEach) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = requirePlayer(mc);
        AbstractContainerMenu menu = menu(mc);
        if (menu.getCarried().isEmpty()) {
            throw new IllegalStateException("pick up a stack first (click_slot), then spread it");
        }
        if (slots.size() < 2) {
            throw new IllegalArgumentException("give at least two slots (for one, use click_slot)");
        }
        for (int s : slots) {  // before the drag starts: an unfinished one would swallow the next click
            if (s < 0 || s >= menu.slots.size()) {
                throw new IllegalArgumentException("slot out of range 0-" + (menu.slots.size() - 1));
            }
        }
        int type = oneEach ? 1 : 0;
        mc.gameMode.handleInventoryMouseClick(menu.containerId, -999, AbstractContainerMenu.getQuickcraftMask(0, type), ClickType.QUICK_CRAFT, p);
        for (int s : slots) {
            mc.gameMode.handleInventoryMouseClick(menu.containerId, s, AbstractContainerMenu.getQuickcraftMask(1, type), ClickType.QUICK_CRAFT, p);
        }
        mc.gameMode.handleInventoryMouseClick(menu.containerId, -999, AbstractContainerMenu.getQuickcraftMask(2, type), ClickType.QUICK_CRAFT, p);
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        ItemStack carried = menu.getCarried();
        o.add("carried", carried.isEmpty() ? null : StateReader.stack(carried));
        JsonArray now = new JsonArray();
        for (int s : slots) {
            ItemStack st = menu.slots.get(s).getItem();
            JsonObject j = new JsonObject();
            j.addProperty("slot", s);
            j.add("item", st.isEmpty() ? null : StateReader.stack(st));
            now.add(j);
        }
        o.add("slots", now);
        return o;
    }

    private static java.util.Set<Integer> phantomSlots(Minecraft mc) {
        return net.minecraftforge.fml.ModList.get().isLoaded("ldlib") && ModularScreens.is(mc.screen)
                ? ModularScreens.phantomSlots(mc.screen) : java.util.Set.of();
    }

    static JsonObject click(int slot, int button, String mode) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = requirePlayer(mc);
        AbstractContainerMenu menu = menu(mc);
        boolean outside = slot == AbstractContainerMenu.SLOT_CLICKED_OUTSIDE;
        if ((slot < 0 && !outside) || slot >= menu.slots.size()) {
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
        if (outside && type != ClickType.PICKUP) {
            throw new IllegalArgumentException("only pickup works outside the window");
        }
        mc.gameMode.handleInventoryMouseClick(menu.containerId, slot, button, type, p);
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        ItemStack carried = menu.getCarried();
        o.add("carried", carried.isEmpty() ? null : StateReader.stack(carried));
        o.add("slotNow", slot >= 0 && !menu.getSlot(slot).getItem().isEmpty() ? StateReader.stack(menu.getSlot(slot).getItem()) : null);
        return o;
    }

    /**
     * Inventory Essentials' bulk move, which this pack has: shift-clicks every stack of `item` (or everything, for "" or
     * "*") from the player's inventory into the open container ("in") or back out of it ("out"). The hotbar is left
     * alone going in unless includeHotbar. Moves only what the container's own shift-click rules accept.
     *
     * This is the first half: which menu slots to shift-click, and the inventory before. `paced` is set for GregTech
     * (LDLib) screens, which take at most one stack by shift-click per tick: all clicks in one tick moved only the first
     * stack, while a player shift-clicking stack after stack moves them all. The caller then clicks them one by one
     * (`quickMove`) and reports with `transferResult`.
     */
    static JsonObject transferPlan(String item, String direction, boolean includeHotbar) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = requirePlayer(mc);
        AbstractContainerMenu menu = menu(mc);
        if (menu == p.inventoryMenu) {
            throw new IllegalStateException("open a chest or machine first; transfer moves between it and your inventory");
        }
        boolean in = switch (direction) {
            case "in" -> true;
            case "out" -> false;
            default -> throw new IllegalArgumentException("direction: in (inventory -> container) | out");
        };
        boolean all = item == null || item.isBlank() || item.equals("*");
        JsonArray slots = new JsonArray();
        // A shift-click on a ghost slot moves nothing and clears it (a machine's circuit, a filter).
        java.util.Set<Integer> phantom = phantomSlots(mc);
        for (net.minecraft.world.inventory.Slot slot : menu.slots) {
            boolean playerSlot = slot.container == p.getInventory();
            if (playerSlot != in || !slot.hasItem() || phantom.contains(slot.index)) {
                continue;
            }
            if (in && !includeHotbar && slot.getContainerSlot() < 9) {
                continue;
            }
            if (playerSlot && slot.getContainerSlot() >= 36) {
                continue;  // armour and offhand stay where they are
            }
            String id = net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(slot.getItem().getItem()).toString();
            if (!all && !id.equals(item)) {
                continue;
            }
            slots.add(slot.index);
        }
        JsonObject before = new JsonObject();
        inventoryCounts(p).forEach(before::addProperty);
        JsonObject plan = new JsonObject();
        plan.add("slots", slots);
        plan.add("before", before);
        plan.addProperty("in", in);
        plan.addProperty("all", all);
        plan.addProperty("item", all ? "" : item);
        plan.addProperty("includeHotbar", includeHotbar);
        plan.addProperty("paced", menu.getClass().getName().startsWith("com.lowdragmc."));
        plan.addProperty("containerId", menu.containerId);
        return plan;
    }

    /** One shift-click of a bulk move, if the same screen is still open. */
    static JsonObject quickMove(int containerId, int slot) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = requirePlayer(mc);
        AbstractContainerMenu menu = menu(mc);
        if (menu.containerId != containerId) {
            throw new IllegalStateException("the screen closed during the transfer");
        }
        mc.gameMode.handleInventoryMouseClick(menu.containerId, slot, 0, ClickType.QUICK_MOVE, p);
        return new JsonObject();
    }

    /** What a bulk move moved, from the inventory before and now. */
    static JsonObject transferResult(JsonObject plan) {
        LocalPlayer p = requirePlayer(Minecraft.getInstance());
        boolean in = plan.get("in").getAsBoolean(), all = plan.get("all").getAsBoolean();
        String item = plan.get("item").getAsString();
        int clicks = plan.getAsJsonArray("slots").size();
        java.util.Map<String, Integer> before = new java.util.HashMap<>();
        plan.getAsJsonObject("before").entrySet().forEach(e -> before.put(e.getKey(), e.getValue().getAsInt()));
        java.util.Map<String, Integer> after = inventoryCounts(p);
        JsonObject moved = new JsonObject();
        java.util.Set<String> ids = new java.util.TreeSet<>(before.keySet());
        ids.addAll(after.keySet());
        for (String id : ids) {
            int d = after.getOrDefault(id, 0) - before.getOrDefault(id, 0);
            if (d != 0) {
                moved.addProperty(id, in ? -d : d);
            }
        }
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        o.addProperty("stacksClicked", clicks);
        o.add("moved", moved);
        if (clicks > 0 && moved.size() == 0) {
            o.addProperty("note", "nothing moved: the container is full or does not accept these items");
        } else if (clicks == 0 && in && !plan.get("includeHotbar").getAsBoolean()) {
            long inHotbar = java.util.stream.IntStream.range(0, 9).mapToObj(i -> p.getInventory().items.get(i))
                    .filter(st -> !st.isEmpty() && (all || net.minecraft.core.registries.BuiltInRegistries.ITEM
                            .getKey(st.getItem()).toString().equals(item))).count();
            if (inHotbar > 0) {
                o.addProperty("note", inHotbar + " matching stack(s) are in your hotbar: pass include_hotbar to move them");
            }
        }
        return o;
    }

    private static java.util.Map<String, Integer> inventoryCounts(LocalPlayer p) {
        java.util.Map<String, Integer> m = new java.util.HashMap<>();
        for (ItemStack s : p.getInventory().items) {
            if (!s.isEmpty()) {
                m.merge(net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(s.getItem()).toString(), s.getCount(),
                        Integer::sum);
            }
        }
        return m;
    }

    private static final int RESULT_WAIT_TICKS = 20;
    private static CraftTask crafting;

    /** Crafting runs over several ticks: the server decides the result, the client only sees it a tick later. */
    private static final class CraftTask {
        final AbstractContainerMenu menu;
        final List<Ingredient> layout;
        final int firstGrid;
        final Item target;
        final int times;
        final CompletableFuture<JsonObject> done = new CompletableFuture<>();
        int made;
        int waited;
        boolean filled;

        CraftTask(AbstractContainerMenu menu, List<Ingredient> layout, int firstGrid, Item target, int times) {
            this.menu = menu;
            this.layout = layout;
            this.firstGrid = firstGrid;
            this.target = target;
            this.times = times;
        }
    }

    /**
     * Crafts `times` batches of a recipe that makes `itemId`, in the open inventory (2x2) or crafting table (3x3).
     * Like JEI's transfer button: only uses what is in the player's inventory, and picks a recipe it can afford.
     */
    static CompletableFuture<JsonObject> craft(String itemId, int times, String recipeId) {
        Minecraft mc = Minecraft.getInstance();
        requirePlayer(mc);
        AbstractContainerMenu menu = menu(mc);
        int gridSize;
        if (menu instanceof CraftingMenu) {
            gridSize = 3;
        } else if (menu instanceof InventoryMenu) {
            gridSize = 2;
        } else {
            throw new IllegalStateException("open the inventory (2x2) or a crafting table (3x3) first");
        }
        if (!menu.getCarried().isEmpty()) {
            throw new IllegalStateException("put down the carried item first");
        }
        if (crafting != null) {
            throw new IllegalStateException("already crafting");
        }
        if (mc.player.getInventory().getFreeSlot() < 0) {
            // The result and tools that stay in the grid need somewhere to go.
            throw new IllegalStateException("inventory full: free a slot first (the result and the tools you craft with need room)");
        }
        Item target = BuiltInRegistries.ITEM.getOptional(new ResourceLocation(itemId))
                .orElseThrow(() -> new IllegalArgumentException("unknown item " + itemId));

        JsonArray problems = new JsonArray();
        List<Ingredient> chosen = null;
        boolean anyRecipe = false;
        for (CraftingRecipe r : mc.level.getRecipeManager().getAllRecipesFor(RecipeType.CRAFTING)) {
            if (!r.getResultItem(mc.level.registryAccess()).is(target)) {
                continue;
            }
            // A player picks the recipe in the viewer (or lays out the grid): the first matching one is not always it.
            if (recipeId != null && !recipeId.isBlank() && !r.getId().toString().equals(recipeId)) {
                continue;
            }
            if (!fits(r, gridSize)) {
                problems.add(r.getId() + ": needs a 3x3 crafting table");
                continue;
            }
            anyRecipe = true;
            List<Ingredient> layout = layout(r, gridSize);
            String missing = missing(menu, layout);
            if (missing == null) {
                chosen = layout;
                break;
            }
            problems.add(r.getId() + ": " + missing);
        }
        if (chosen == null) {
            JsonObject o = new JsonObject();
            o.addProperty("ok", false);
            o.addProperty("item", itemId);
            o.addProperty("error", anyRecipe ? "no recipe you can afford right now" : "no crafting recipe for this item fits here");
            o.add("problems", problems);
            return CompletableFuture.completedFuture(o);
        }
        crafting = new CraftTask(menu, chosen, 1, target, times);
        return crafting.done;
    }

    /** One step per tick: fill the grid, wait for the server's result, take it, repeat. */
    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        if (event.phase != TickEvent.Phase.END || crafting == null) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        CraftTask t = crafting;
        if (mc.player == null || !(mc.screen instanceof AbstractContainerScreen<?> s) || s.getMenu() != t.menu) {
            finishCraft(t, "interrupted: the screen was closed");
            return;
        }
        if (!t.filled) {
            String missing = fillGrid(mc, mc.player, t.menu, t.layout, t.firstGrid);
            if (missing != null) {
                finishCraft(t, t.made > 0 ? "ran out: " + missing : missing);
                return;
            }
            t.filled = true;
            t.waited = 0;
            return;
        }
        ItemStack result = t.menu.getSlot(0).getItem();
        if (!result.isEmpty() && result.is(t.target)) {
            int before = mc.player.getInventory().countItem(t.target);
            mc.gameMode.handleInventoryMouseClick(t.menu.containerId, 0, 0, ClickType.QUICK_MOVE, mc.player);
            if (mc.player.getInventory().countItem(t.target) <= before) {
                finishCraft(t, "no room in your inventory for the result; free a slot first");
                return;
            }
            t.made++;
            t.filled = false;
            if (t.made >= t.times) {
                finishCraft(t, null);
            }
            return;
        }
        if (++t.waited > RESULT_WAIT_TICKS) {
            finishCraft(t, "the grid is filled but no result appeared; the recipe needs something else");
        }
    }

    private static void finishCraft(CraftTask t, String problem) {
        Minecraft mc = Minecraft.getInstance();
        crafting = null;
        if (mc.player != null && mc.screen instanceof AbstractContainerScreen<?> s && s.getMenu() == t.menu) {
            clearGrid(mc, mc.player, t.menu, t.firstGrid, t.layout.size());
        }
        JsonArray left = new JsonArray();
        for (int i = 0; i < t.layout.size(); i++) {
            ItemStack st = t.menu.getSlot(t.firstGrid + i).getItem();
            if (!st.isEmpty()) {
                left.add(st.getCount() + "x " + BuiltInRegistries.ITEM.getKey(st.getItem()));
            }
        }
        JsonObject o = new JsonObject();
        if (!left.isEmpty()) {
            // No room to take them back: they stay in the grid until a slot is free.
            o.add("leftInGrid", left);
        }
        o.addProperty("ok", t.made > 0);
        o.addProperty("item", BuiltInRegistries.ITEM.getKey(t.target).toString());
        o.addProperty("batches", t.made);
        o.addProperty("requested", t.times);
        if (problem != null) {
            o.addProperty("problem", problem);
        }
        t.done.complete(o);
    }

    /** Whether the inventory holds one matching item per cell (each item counted once). */
    private static String missing(AbstractContainerMenu menu, List<Ingredient> layout) {
        java.util.Map<Integer, Integer> used = new java.util.HashMap<>();
        for (Ingredient ing : layout) {
            if (ing.isEmpty()) {
                continue;
            }
            boolean found = false;
            for (Slot s : menu.slots) {
                if (isStorage(s) && s.hasItem() && ing.test(s.getItem())
                        && used.getOrDefault(s.index, 0) < s.getItem().getCount()) {
                    used.merge(s.index, 1, Integer::sum);
                    found = true;
                    break;
                }
            }
            if (!found) {
                ItemStack[] options = ing.getItems();
                return "missing " + (options.length > 0 ? BuiltInRegistries.ITEM.getKey(options[0].getItem())
                        + (options.length > 1 ? " (or " + (options.length - 1) + " alternatives)" : "") : "an ingredient");
            }
        }
        return null;
    }

    /** The 36 slots a player keeps things in. Worn armour and the offhand are not ingredients. */
    private static boolean isStorage(Slot s) {
        return s.container instanceof Inventory && s.getContainerSlot() < 36;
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
        // The last batch can leave something else in a cell: an empty bucket where the milk was.
        for (int cell = 0; cell < layout.size(); cell++) {
            Slot s = menu.getSlot(firstGrid + cell);
            if (s.hasItem() && !layout.get(cell).test(s.getItem())) {
                mc.gameMode.handleInventoryMouseClick(menu.containerId, s.index, 0, ClickType.QUICK_MOVE, p);
                if (s.hasItem()) {
                    return "room in your inventory for " + BuiltInRegistries.ITEM.getKey(s.getItem().getItem())
                            + ", which is in the grid";
                }
            }
        }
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
                if (isStorage(s) && s.hasItem() && ing.test(s.getItem())) {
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
