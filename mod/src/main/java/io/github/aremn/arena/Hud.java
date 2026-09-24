package io.github.aremn.arena;

import com.google.gson.JsonObject;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;
import net.minecraftforge.client.event.RenderGuiEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.List;

/**
 * On-screen panel for people watching a run (and for recordings): what the Player intends, its last
 * actions with their outcome, and the run status. Display only; the Player never sees it.
 */
final class Hud {
    private static final int MAX_ACTIONS = 10;
    private static final int WIDTH = 230;
    private static final Deque<String> ACTIONS = new ArrayDeque<>();
    private static volatile String intent = null;
    private static volatile String status = null;
    private static volatile boolean active = false;

    private Hud() {
    }

    /** Orchestrator: set intent/status, or clear the panel when no run is going. */
    static JsonObject update(JsonObject body) {
        if (body.has("clear") && body.get("clear").getAsBoolean()) {
            active = false;
            intent = null;
            status = null;
            synchronized (ACTIONS) {
                ACTIONS.clear();
            }
        } else {
            active = true;
            if (body.has("intent")) {
                intent = body.get("intent").getAsString();
            }
            if (body.has("status")) {
                status = body.get("status").getAsString();
            }
        }
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        return o;
    }

    /** Called for every Player endpoint the mod handles. */
    /** `tick` is the game time when the command arrived, before it ran. */
    static void action(String path, JsonObject request, JsonObject response, int code, long tick) {
        if (!active) {
            return;
        }
        String line = HudLines.describe(path, request, response, code);
        if (line == null) {
            return;
        }
        line = (tick >= 0 ? "[" + tick + "] " : "") + line;
        synchronized (ACTIONS) {
            ACTIONS.addLast(line);
            while (ACTIONS.size() > MAX_ACTIONS) {
                ACTIONS.removeFirst();
            }
        }
    }

    private static int dim(int rgb, double factor) {
        int r = (int) (((rgb >> 16) & 0xFF) * factor);
        int gr = (int) (((rgb >> 8) & 0xFF) * factor);
        int b = (int) ((rgb & 0xFF) * factor);
        return 0xFF000000 | (r << 16) | (gr << 8) | b;
    }

    @SubscribeEvent
    public static void onRenderGui(RenderGuiEvent.Post event) {
        if (!active) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        Font font = mc.font;
        GuiGraphics g = event.getGuiGraphics();
        int x = 4, y = 4, lineH = font.lineHeight + 1;

        List<FormattedCharSequence> intentLines = intent == null ? List.of()
                : font.split(Component.literal("> " + intent), WIDTH - 8);
        List<String> actions;
        synchronized (ACTIONS) {
            actions = List.copyOf(ACTIONS);
        }
        int lines = Math.min(intentLines.size(), 3) + actions.size() + (status == null ? 0 : 1);
        g.fill(x - 2, y - 2, x + WIDTH, y + lines * lineH + 2, 0x90000000);

        if (status != null) {
            g.drawString(font, status, x, y, 0xFF9FD7FF, false);
            y += lineH;
        }
        for (int i = 0; i < Math.min(intentLines.size(), 3); i++) {
            g.drawString(font, intentLines.get(i), x, y, 0xFFFFE08A, false);
            y += lineH;
        }
        // Newest first; each older line dimmer, down to 20% brightness for the oldest slot.
        for (int i = 0; i < actions.size(); i++) {
            String a = actions.get(actions.size() - 1 - i);
            double brightness = 1.0 - 0.8 * i / (MAX_ACTIONS - 1);
            int color = dim(a.endsWith("✗") ? 0xFF8080 : 0xD0D0D0, brightness);
            g.drawString(font, font.plainSubstrByWidth(a, WIDTH - 8), x, y, color, false);
            y += lineH;
        }
    }
}
