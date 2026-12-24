package io.github.aremn.arena;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.lowdragmc.lowdraglib.gui.modular.ModularUIGuiContainer;
import com.lowdragmc.lowdraglib.gui.widget.Widget;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.registries.ForgeRegistries;

import java.util.List;

/**
 * Fluid tanks in LDLib screens (GregTech machines). They are widgets, not slots: a player fills or
 * drains them by clicking the tank with a bucket or cell on the cursor. Clicks go through the screen's
 * own mouse handling, exactly like a real click. Only loaded when LDLib is present.
 */
final class ModularScreens {
    private static final boolean GT = ModList.get().isLoaded("gtceu");

    private ModularScreens() {
    }

    static boolean is(Screen screen) {
        return screen instanceof ModularUIGuiContainer;
    }

    /** Both LDLib's and GregTech's tank widgets, in screen order. */
    private static List<Widget> tanks(ModularUIGuiContainer screen) {
        return screen.modularUI.mainGroup.getWidgetsByType(Widget.class).stream()
                .filter(w -> w.isVisible() && w.isActive())
                .filter(w -> w instanceof com.lowdragmc.lowdraglib.gui.widget.TankWidget || (GT && GtTank.is(w)))
                .toList();
    }

    private static String fluid(Widget w) {
        if (w instanceof com.lowdragmc.lowdraglib.gui.widget.TankWidget t) {
            var f = t.getFluid();
            return f == null || f.isEmpty() ? "empty" : f.getAmount() + "mB " + BuiltInRegistries.FLUID.getKey(f.getFluid());
        }
        return GtTank.fluid(w);
    }

    static JsonArray describeTanks(Screen screen) {
        JsonArray list = new JsonArray();
        List<Widget> tanks = tanks((ModularUIGuiContainer) screen);
        for (int i = 0; i < tanks.size(); i++) {
            JsonObject j = new JsonObject();
            j.addProperty("tank", i);
            j.addProperty("fluid", fluid(tanks.get(i)));
            list.add(j);
        }
        return list;
    }

    static JsonObject clickTank(int index, int button) {
        Minecraft mc = Minecraft.getInstance();
        ScreenControl.requirePlayer(mc);
        if (!(mc.screen instanceof ModularUIGuiContainer screen)) {
            throw new IllegalStateException("no machine screen with tanks is open");
        }
        List<Widget> tanks = tanks(screen);
        if (tanks.isEmpty()) {
            throw new IllegalStateException("this screen has no fluid tanks");
        }
        if (index < 0 || index >= tanks.size()) {
            throw new IllegalArgumentException("tank must be 0-" + (tanks.size() - 1) + " (see `screen`)");
        }
        Widget t = tanks.get(index);
        double x = t.getPositionX() + t.getSizeWidth() / 2.0;
        double y = t.getPositionY() + t.getSizeHeight() / 2.0;
        boolean handled = screen.mouseClicked(x, y, button);
        JsonObject o = new JsonObject();
        o.addProperty("ok", handled);
        o.addProperty("note", "the server applies the click; check `screen` or `machine` in a moment");
        return o;
    }

    /** Something a player could operate in the screen: where to click it, what it says, its value if it has one. */
    private record Button(String kind, String text, double x, double y, Widget widget, String value, List<String> options) {
        Button(String kind, String text, double x, double y) {
            this(kind, text, x, y, null, null, null);
        }
    }

    /**
     * The controls of an LDLib screen, top to bottom and left to right: text buttons inside text panels (GregTech's
     * maintenance hatch "fix" button is one: short-24h-1-4 ended stuck because nothing could press it), buttons,
     * switches, cycling selectors (a cover's import/export, manual IO or filter mode: listed with their value and
     * choices), number and text fields (with their value; type into them with type_text). Labels come from what the
     * control shows (its text or icon), else its hover tooltip.
     */
    private static List<Button> buttons(ModularUIGuiContainer screen) {
        List<Button> out = new java.util.ArrayList<>();
        for (Widget w : screen.modularUI.getFlatWidgetCollection()) {
            if (!shown(w)) {
                continue;
            }
            double cx = w.getPositionX() + w.getSizeWidth() / 2.0, cy = w.getPositionY() + w.getSizeHeight() / 2.0;
            Widget parent = w.getParent();
            boolean inNumber = parent != null && GT && GtWidgets.isNumberInput(parent);
            if (w instanceof com.lowdragmc.lowdraglib.gui.widget.ComponentPanelWidget panel) {
                textButtons(panel, out);
            } else if (w instanceof com.lowdragmc.lowdraglib.gui.widget.SwitchWidget sw) {
                out.add(new Button(sw.isPressed() ? "switch (on)" : "switch (off)", label(w), cx, cy, w, null, null));
            } else if (w instanceof com.lowdragmc.lowdraglib.gui.widget.CycleButtonWidget) {
                if (parent != null && GT && GtWidgets.isEnumSelector(parent)) {
                    out.add(new Button("selector", GtWidgets.enumName(parent), cx, cy, w, GtWidgets.enumValue(parent),
                            GtWidgets.enumOptions(parent)));
                } else {
                    out.add(new Button("selector", label(w), cx, cy, w, null, null));
                }
            } else if (w instanceof com.lowdragmc.lowdraglib.gui.widget.TextFieldWidget tf) {
                out.add(new Button(inNumber ? "number field" : "text field", label(w), cx, cy, w, tf.getCurrentString(), null));
            } else if (w instanceof com.lowdragmc.lowdraglib.gui.widget.ButtonWidget) {
                String text = label(w);
                if (inNumber) {
                    // The +/- buttons around a number field look alike in their tooltips: tell them apart by place.
                    Widget field = ((com.lowdragmc.lowdraglib.gui.widget.WidgetGroup) parent).getWidgetsByType(
                            com.lowdragmc.lowdraglib.gui.widget.TextFieldWidget.class).stream().findFirst().orElse(null);
                    if (field != null) {
                        text = (w.getPositionX() < field.getPositionX() ? "decrease" : "increase") + " the number field";
                    }
                }
                out.add(new Button("button", text, cx, cy, w, null, null));
            }
        }
        out.sort(java.util.Comparator.comparingDouble((Button b) -> Math.round(b.y() / 4.0)).thenComparingDouble(Button::x));
        return out;
    }

    /** Visible and active, and so are all its parents (a hidden group keeps its children's own flags). */
    private static boolean shown(Widget w) {
        for (Widget p = w; p != null; p = p.getParent()) {
            if (!p.isVisible() || !p.isActive()) {
                return false;
            }
        }
        return true;
    }

    /** What the control shows: its text, else the name of its icon, else its tooltip. */
    private static String label(Widget w) {
        String tip = tooltip(w);
        if (!tip.equals("(no label)")) {
            return tip;
        }
        try {
            var f = Widget.class.getDeclaredField("backgroundTexture");
            f.setAccessible(true);
            String shown = textOf(f.get(w));
            if ((shown == null || shown.isBlank()) && w instanceof com.lowdragmc.lowdraglib.gui.widget.SwitchWidget) {
                var base = com.lowdragmc.lowdraglib.gui.widget.SwitchWidget.class.getDeclaredField("baseTexture");
                base.setAccessible(true);
                shown = textOf(base.get(w));
            }
            if (shown != null && !shown.isBlank()) {
                return shown;
            }
        } catch (ReflectiveOperationException ignored) {
            // no label
        }
        return tip;
    }

    private static String textOf(Object texture) {
        if (texture instanceof com.lowdragmc.lowdraglib.gui.texture.TextTexture t) {
            return net.minecraft.network.chat.Component.translatable(t.text).getString();
        }
        if (texture instanceof com.lowdragmc.lowdraglib.gui.texture.GuiTextureGroup g) {
            for (Object t : g.textures) {
                String s = textOf(t);
                if (s != null && !s.isBlank()) {
                    return s;
                }
            }
        }
        if (texture instanceof com.lowdragmc.lowdraglib.gui.texture.ResourceTexture r && r.imageLocation != null) {
            String path = r.imageLocation.getPath();
            return "icon " + path.substring(path.lastIndexOf('/') + 1).replace(".png", "");
        }
        return null;
    }

    private static String tooltip(Widget w) {
        return w.getTooltipTexts().isEmpty() ? "(no label)" : w.getTooltipTexts().get(0).getString();
    }

    /** Clickable text in a text panel: found where the panel's own hit test says the click event is. */
    private static void textButtons(com.lowdragmc.lowdraglib.gui.widget.ComponentPanelWidget panel, List<Button> out) {
        java.util.Map<String, String> labels = new java.util.LinkedHashMap<>();
        java.util.List<net.minecraft.network.chat.Component> text;
        try {
            var field = com.lowdragmc.lowdraglib.gui.widget.ComponentPanelWidget.class.getDeclaredField("lastText");
            field.setAccessible(true);
            @SuppressWarnings("unchecked")
            var value = (java.util.List<net.minecraft.network.chat.Component>) field.get(panel);
            text = value;
        } catch (ReflectiveOperationException e) {
            return;
        }
        if (text != null) {
            for (var line : text) {
                line.visit((style, piece) -> {
                    var click = style.getClickEvent();
                    if (click != null && click.getValue().startsWith("@!") && !piece.isBlank()) {
                        labels.merge(click.getValue(), piece.strip(), (a, b) -> a + b);
                    }
                    return java.util.Optional.empty();
                }, net.minecraft.network.chat.Style.EMPTY);
            }
        }
        if (labels.isEmpty()) {
            return;
        }
        java.lang.reflect.Method under;
        try {
            under = com.lowdragmc.lowdraglib.gui.widget.ComponentPanelWidget.class
                    .getDeclaredMethod("getStyleUnderMouse", double.class, double.class);
            under.setAccessible(true);
        } catch (ReflectiveOperationException e) {
            return;
        }
        java.util.Set<String> found = new java.util.HashSet<>();
        for (int y = 0; y < panel.getSizeHeight() && found.size() < labels.size(); y += 2) {
            for (int x = 0; x < panel.getSizeWidth(); x += 2) {
                double px = panel.getPositionX() + x + 0.5;
                double py = panel.getPositionY() + y + 0.5;
                try {
                    var style = (net.minecraft.network.chat.Style) under.invoke(panel, px, py);
                    var click = style == null ? null : style.getClickEvent();
                    if (click != null && labels.containsKey(click.getValue()) && found.add(click.getValue())) {
                        out.add(new Button("text button", labels.get(click.getValue()), px, py));
                    }
                } catch (ReflectiveOperationException e) {
                    return;
                }
            }
        }
    }

    static JsonArray describeButtons(Screen s0) {
        ModularUIGuiContainer screen = (ModularUIGuiContainer) s0;
        JsonArray list = new JsonArray();
        List<Button> buttons = buttons(screen);
        for (int i = 0; i < buttons.size(); i++) {
            JsonObject j = new JsonObject();
            j.addProperty("button", i);
            Button b = buttons.get(i);
            j.addProperty("kind", b.kind());
            j.addProperty("text", b.text());
            if (b.value() != null) {
                j.addProperty("value", b.value());
            }
            if (b.options() != null) {
                j.addProperty("choices", String.join(", ", b.options()));
            }
            j.addProperty("at", Math.round(b.x() - screen.getGuiLeft()) + "," + Math.round(b.y() - screen.getGuiTop()));
            list.add(j);
        }
        return list;
    }

    static JsonObject clickButton(int index, String wanted) {
        Minecraft mc = Minecraft.getInstance();
        ScreenControl.requirePlayer(mc);
        if (!(mc.screen instanceof ModularUIGuiContainer screen)) {
            throw new IllegalStateException("no machine screen is open");
        }
        List<Button> buttons = buttons(screen);
        if (buttons.isEmpty()) {
            throw new IllegalStateException("this screen has no buttons");
        }
        if (index < 0 || index >= buttons.size()) {
            throw new IllegalArgumentException("button must be 0-" + (buttons.size() - 1) + " (see `screen`)");
        }
        Button b = buttons.get(index);
        JsonObject o = new JsonObject();
        if (wanted != null && !wanted.isBlank()) {
            if (b.options() == null || b.widget() == null) {
                throw new IllegalArgumentException("only a selector with choices takes a value; this is a " + b.kind());
            }
            String want = b.options().stream().filter(v -> v.equalsIgnoreCase(wanted.strip())).findFirst()
                    .orElseThrow(() -> new IllegalArgumentException("choices: " + String.join(", ", b.options())));
            // Each click steps to the next choice, as a player clicks it round.
            for (int i = 0; i <= b.options().size() && !want.equals(GtWidgets.enumValue(b.widget().getParent())); i++) {
                screen.mouseClicked(b.x(), b.y(), 0);
                screen.mouseReleased(b.x(), b.y(), 0);
            }
            o.addProperty("ok", want.equals(GtWidgets.enumValue(b.widget().getParent())));
            o.addProperty("value", GtWidgets.enumValue(b.widget().getParent()));
            return o;
        }
        // A real left click at the button's place, through the screen's own mouse handling.
        boolean handled = screen.mouseClicked(b.x(), b.y(), 0);
        screen.mouseReleased(b.x(), b.y(), 0);
        o.addProperty("ok", handled);
        o.addProperty("clicked", b.text());
        o.addProperty("note", "the server applies the click; check `screen` or `machine` in a moment");
        return o;
    }

    /** Types into a number or text field as a player does: click it, erase what is there, type, press Enter. */
    static JsonObject typeText(int index, String text) {
        Minecraft mc = Minecraft.getInstance();
        ScreenControl.requirePlayer(mc);
        if (!(mc.screen instanceof ModularUIGuiContainer screen)) {
            throw new IllegalStateException("no machine screen is open");
        }
        List<Button> buttons = buttons(screen);
        if (index < 0 || index >= buttons.size()) {
            throw new IllegalArgumentException("button must be 0-" + (buttons.size() - 1) + " (see `screen`)");
        }
        Button b = buttons.get(index);
        if (!(b.widget() instanceof com.lowdragmc.lowdraglib.gui.widget.TextFieldWidget tf)) {
            throw new IllegalArgumentException("that is a " + b.kind() + ", not a number or text field");
        }
        screen.mouseClicked(b.x(), b.y(), 0);
        screen.mouseReleased(b.x(), b.y(), 0);
        screen.keyPressed(org.lwjgl.glfw.GLFW.GLFW_KEY_END, 0, 0);
        int clears = tf.getCurrentString().length() + 2;  // counted once: every backspace makes the text shorter
        for (int i = 0; i < clears; i++) {
            screen.keyPressed(org.lwjgl.glfw.GLFW.GLFW_KEY_BACKSPACE, 0, 0);
        }
        for (char c : text.toCharArray()) {
            screen.charTyped(c, 0);
        }
        screen.keyPressed(org.lwjgl.glfw.GLFW.GLFW_KEY_ENTER, 0, 0);
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        o.addProperty("value", tf.getCurrentString());
        o.addProperty("note", "the field keeps what it accepts (numbers are clamped to their range)");
        return o;
    }

    /** Menu slots that are ghost slots (filters): an item clicked in is only a copy, the cursor keeps it. */
    static java.util.Set<Integer> phantomSlots(Screen s0) {
        java.util.Set<Integer> out = new java.util.HashSet<>();
        if (!(s0 instanceof ModularUIGuiContainer screen)) {
            return out;
        }
        var slots = screen.getMenu().slots;
        var map = screen.modularUI.getSlotMap();  // each native slot and the widget that shows it
        for (int i = 0; i < slots.size(); i++) {
            var w = map.get(slots.get(i));
            // Filters make anonymous subclasses (SimpleItemFilter$1): look up the class chain.
            for (Class<?> c = w == null ? null : w.getClass(); c != null; c = c.getSuperclass()) {
                if (c.getSimpleName().contains("Phantom")) {
                    out.add(i);
                    break;
                }
            }
        }
        return out;
    }

    /** GregTech's own selector and number widgets; a separate class so nothing GT-specific loads without GTCEu. */
    private static final class GtWidgets {
        static boolean isEnumSelector(Widget w) {
            return w instanceof com.gregtechceu.gtceu.api.gui.widget.EnumSelectorWidget<?>;
        }

        static boolean isNumberInput(Widget w) {
            return w instanceof com.gregtechceu.gtceu.api.gui.widget.NumberInputWidget<?>;
        }

        static String enumValue(Widget w) {
            if (!(w instanceof com.gregtechceu.gtceu.api.gui.widget.EnumSelectorWidget<?> e) || e.getCurrentValue() == null) {
                return null;
            }
            return e.getCurrentValue().name();
        }

        static String enumName(Widget w) {
            var e = (com.gregtechceu.gtceu.api.gui.widget.EnumSelectorWidget<?>) w;
            return e.getCurrentValue() == null ? "selector" : e.getCurrentValue().getDeclaringClass().getSimpleName();
        }

        static List<String> enumOptions(Widget w) {
            var e = (com.gregtechceu.gtceu.api.gui.widget.EnumSelectorWidget<?>) w;
            if (e.getCurrentValue() == null) {
                return null;
            }
            return java.util.Arrays.stream(e.getCurrentValue().getDeclaringClass().getEnumConstants())
                    .map(Enum::name).toList();
        }
    }

    /** GregTech's own tank widget; a separate class so nothing GT-specific loads without GTCEu. */
    private static final class GtTank {
        static boolean is(Widget w) {
            return w instanceof com.gregtechceu.gtceu.api.gui.widget.TankWidget;
        }

        static String fluid(Widget w) {
            var f = ((com.gregtechceu.gtceu.api.gui.widget.TankWidget) w).getFluid();
            return f == null || f.isEmpty() ? "empty" : f.getAmount() + "mB " + ForgeRegistries.FLUIDS.getKey(f.getFluid());
        }
    }
}
