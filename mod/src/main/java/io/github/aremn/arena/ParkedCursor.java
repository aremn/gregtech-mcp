package io.github.aremn.arena;

import net.minecraft.client.Minecraft;
import net.minecraft.client.MouseHandler;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;

import java.lang.reflect.Field;

/**
 * For viewers: while a screen is open, the game's idea of where the mouse is gets parked outside the window every
 * frame, so no slot counts as hovered. The Player clicks through the menu, not the mouse, and the invisible cursor in
 * the middle of the window kept a tooltip open on air. The system cursor is never moved (that is the host's own
 * pointer); only the position Minecraft read from it.
 */
final class ParkedCursor {
    private static final double AWAY = -10000;
    private static Field xpos;
    private static Field ypos;
    private static boolean unavailable;

    private ParkedCursor() {
    }

    @SubscribeEvent
    public static void onRenderTick(TickEvent.RenderTickEvent event) {
        if (event.phase != TickEvent.Phase.START || unavailable) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        if (mc.screen == null) {
            return;
        }
        try {
            if (xpos == null) {
                find(mc.mouseHandler);
            }
            xpos.setDouble(mc.mouseHandler, AWAY);
            ypos.setDouble(mc.mouseHandler, AWAY);
        } catch (ReflectiveOperationException | RuntimeException e) {
            unavailable = true;
            ArenaMod.LOG.warn("arena: cannot park the cursor in screens: {}", e.toString());
        }
    }

    /** The two fields behind xpos() and ypos(), whatever their runtime names: found by writing and reading back. */
    private static void find(MouseHandler mouse) throws ReflectiveOperationException {
        double x = mouse.xpos();
        double y = mouse.ypos();
        for (Field f : MouseHandler.class.getDeclaredFields()) {
            if (f.getType() != double.class || java.lang.reflect.Modifier.isStatic(f.getModifiers())) {
                continue;
            }
            f.setAccessible(true);
            double old = f.getDouble(mouse);
            f.setDouble(mouse, 12345.5);
            if (mouse.xpos() == 12345.5) {
                xpos = f;
            } else if (mouse.ypos() == 12345.5) {
                ypos = f;
            }
            f.setDouble(mouse, old);
        }
        if (xpos == null || ypos == null) {
            xpos = null;
            throw new NoSuchFieldException("MouseHandler position fields");
        }
        xpos.setDouble(mouse, x);
        ypos.setDouble(mouse, y);
    }
}
