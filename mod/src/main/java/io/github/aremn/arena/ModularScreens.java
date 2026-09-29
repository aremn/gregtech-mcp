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

    /** A button a player could press in the screen: where to click it, and what it says. */
    private record Button(String kind, String text, double x, double y) {
    }

    /**
     * Buttons of an LDLib screen, in screen order: text buttons inside text panels (GregTech's maintenance hatch
     * "fix" button is one: short-24h-1-4 ended stuck at an idle blast furnace because nothing could press it),
     * button widgets and switches. Their text is what the screen shows, or else their hover tooltip.
     */
    private static List<Button> buttons(ModularUIGuiContainer screen) {
        List<Button> out = new java.util.ArrayList<>();
        for (Widget w : screen.modularUI.mainGroup.getWidgetsByType(Widget.class)) {
            if (!w.isVisible() || !w.isActive()) {
                continue;
            }
            if (w instanceof com.lowdragmc.lowdraglib.gui.widget.ComponentPanelWidget panel) {
                textButtons(panel, out);
            } else if (w instanceof com.lowdragmc.lowdraglib.gui.widget.SwitchWidget sw) {
                out.add(new Button(sw.isPressed() ? "switch (on)" : "switch (off)", tooltip(w),
                        w.getPositionX() + w.getSizeWidth() / 2.0, w.getPositionY() + w.getSizeHeight() / 2.0));
            } else if (w instanceof com.lowdragmc.lowdraglib.gui.widget.ButtonWidget) {
                out.add(new Button("button", tooltip(w),
                        w.getPositionX() + w.getSizeWidth() / 2.0, w.getPositionY() + w.getSizeHeight() / 2.0));
            }
        }
        return out;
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

    static JsonArray describeButtons(Screen screen) {
        JsonArray list = new JsonArray();
        List<Button> buttons = buttons((ModularUIGuiContainer) screen);
        for (int i = 0; i < buttons.size(); i++) {
            JsonObject j = new JsonObject();
            j.addProperty("button", i);
            j.addProperty("kind", buttons.get(i).kind());
            j.addProperty("text", buttons.get(i).text());
            list.add(j);
        }
        return list;
    }

    static JsonObject clickButton(int index) {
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
        // A real left click at the button's place, through the screen's own mouse handling.
        boolean handled = screen.mouseClicked(b.x(), b.y(), 0);
        screen.mouseReleased(b.x(), b.y(), 0);
        JsonObject o = new JsonObject();
        o.addProperty("ok", handled);
        o.addProperty("clicked", b.text());
        o.addProperty("note", "the server applies the click; check `screen` or `machine` in a moment");
        return o;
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
