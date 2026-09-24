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
    private static final int MAX_ACTIONS = 6;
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
    static void action(String path, JsonObject request, JsonObject response, int code) {
        if (!active) {
            return;
        }
        String line = HudLines.describe(path, request, response, code);
        if (line == null) {
            return;
        }
        synchronized (ACTIONS) {
            ACTIONS.addLast(line);
            while (ACTIONS.size() > MAX_ACTIONS) {
                ACTIONS.removeFirst();
            }
        }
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
        for (String a : actions) {
            int color = a.endsWith("✗") ? 0xFFFF8080 : 0xFFD0D0D0;
            g.drawString(font, font.plainSubstrByWidth(a, WIDTH - 8), x, y, color, false);
            y += lineH;
        }
    }
}
