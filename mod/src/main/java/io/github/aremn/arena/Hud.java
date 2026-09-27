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
    private static final int WIDTH = 280;
    private static final int MAX_INTENT_LINES = 8;  // the longest intents seen (~310 chars) take about 6 lines
    private static final Deque<String> ACTIONS = new ArrayDeque<>();
    private static volatile String intent = null;
    private static volatile String status = null;
    private static volatile String seed = null;
    private static volatile String run = null;
    private static volatile boolean active = false;

    private Hud() {
    }

    /** Orchestrator: set intent/status, or clear the panel when no run is going. */
    static JsonObject update(JsonObject body) {
        if (body.has("clear") && body.get("clear").getAsBoolean()) {
            active = false;
            intent = null;
            status = null;
            seed = null;
            run = null;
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
            if (body.has("seed")) {
                seed = body.get("seed").getAsString();
                infoSecond = -1;
            }
            if (body.has("run")) {
                run = body.get("run").getAsString();
                infoSecond = -1;
            }
        }
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        return o;
    }

    /** Called for every Player endpoint the mod handles; `tick` is the game time when the command arrived. */
    static void action(String path, JsonObject request, JsonObject response, int code, long tick) {
        if (!active) {
            return;
        }
        String line = HudLines.describe(path, request, response, code);
        if (line == null) {
            return;
        }
        add((tick >= 0 ? "[" + tick + "] " : "") + line);
    }

    /** A Player action that does not reach the game (notes, waits, reading its state), logged by the MCP server. */
    static JsonObject log(JsonObject body) {
        String line = body.has("line") ? body.get("line").getAsString() : null;
        if (active && line != null && !line.isBlank()) {
            var level = net.minecraft.client.Minecraft.getInstance().level;
            add((level != null ? "[" + level.getGameTime() + "] " : "") + line);
        }
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        return o;
    }

    private static void add(String line) {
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

    private static final java.time.format.DateTimeFormatter CLOCK =
            java.time.format.DateTimeFormatter.ofPattern("hh:mm a", java.util.Locale.US);
    private static long infoSecond = -1;
    private static List<String> info = List.of();

    /** Top-right corner: seed, game tick, real time, position, biome, run id; refreshed once a second. */
    private static void renderInfo(Minecraft mc, GuiGraphics g, Font font, int lineH) {
        var p = mc.player;
        if (p == null || mc.level == null) {
            return;
        }
        long second = System.currentTimeMillis() / 1000;
        if (second != infoSecond) {
            infoSecond = second;
            var pos = p.blockPosition();
            String biome = mc.level.getBiome(pos).unwrapKey()
                    .map(k -> Component.translatable("biome." + k.location().getNamespace() + "." + k.location().getPath()).getString())
                    .orElse("?");
            List<String> lines = new java.util.ArrayList<>();
            if (seed != null) {
                lines.add("Seed " + seed);
            }
            lines.add("Tick " + mc.level.getGameTime());
            lines.add(java.time.LocalTime.now().format(CLOCK) + " IRL");
            lines.add(pos.getX() + ", " + pos.getY() + ", " + pos.getZ());
            lines.add(biome);
            if (run != null) {
                lines.add("Run " + run);
            }
            info = lines;
        }
        int width = info.stream().mapToInt(font::width).max().orElse(0);
        int right = mc.getWindow().getGuiScaledWidth() - 4, y = 4;
        g.fill(right - width - 2, y - 2, right + 2, y + info.size() * lineH + 1, 0x90000000);
        for (String line : info) {
            g.drawString(font, line, right - font.width(line), y, 0xFFE0E0E0, false);
            y += lineH;
        }
    }

    /** The minimap mod's corner panel would sit under ours; it cannot be switched off in its config (reset on start). */
    @SubscribeEvent
    public static void onRenderOverlay(net.minecraftforge.client.event.RenderGuiOverlayEvent.Pre event) {
        if (event.getOverlay().id().getNamespace().startsWith("xaero")) {
            event.setCanceled(true);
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
        renderInfo(mc, g, font, lineH);

        List<FormattedCharSequence> intentLines = intent == null ? List.of()
                : font.split(Component.literal("> " + intent), WIDTH - 8);
        List<String> actions;
        synchronized (ACTIONS) {
            actions = List.copyOf(ACTIONS);
        }
        // The status (episode, time, last milestone) may take two lines.
        List<FormattedCharSequence> statusLines = status == null ? List.of()
                : font.split(Component.literal(status), WIDTH - 8);
        int statusCount = Math.min(statusLines.size(), 2);
        int intentCount = Math.min(intentLines.size(), MAX_INTENT_LINES);
        int lines = intentCount + actions.size() + statusCount;
        g.fill(x - 2, y - 2, x + WIDTH, y + lines * lineH + 2, 0x90000000);

        for (int i = 0; i < statusCount; i++) {
            g.drawString(font, statusLines.get(i), x, y, 0xFF9FD7FF, false);
            y += lineH;
        }
        for (int i = 0; i < intentCount; i++) {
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
