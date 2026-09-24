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
