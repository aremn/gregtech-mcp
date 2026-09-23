package io.github.aremn.arena;

import baritone.api.BaritoneAPI;
import baritone.api.IBaritone;
import baritone.api.Settings;
import baritone.api.pathing.goals.Goal;
import baritone.api.process.IBaritoneProcess;
import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import net.minecraft.network.chat.Component;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.List;
import java.util.function.Consumer;

/**
 * Baritone as the agent's legs. Only loaded when Baritone is present, so nothing else may
 * reference these types directly.
 */
final class BaritoneBridge {
    private static final int MAX_MESSAGES = 200;
    private static final Deque<JsonObject> MESSAGES = new ArrayDeque<>();
    private static long messageSeq = 0;
    private static boolean initialised = false;

    private BaritoneBridge() {
    }

    /** Arena rules applied to Baritone, plus capture of its chat output for the agent. */
    private static void init() {
        if (initialised) {
            return;
        }
        Settings s = BaritoneAPI.getSettings();
        // No x-ray: ores are only targeted once actually seen (docs/RULES.md).
        s.legitMine.value = true;

        Consumer<Component> chat = s.logger.value;
        s.logger.value = msg -> {
            remember(msg.getString());
            chat.accept(msg);
        };
        initialised = true;
    }

    private static IBaritone baritone() {
        init();
        return BaritoneAPI.getProvider().getPrimaryBaritone();
    }

    private static synchronized void remember(String text) {
        JsonObject m = new JsonObject();
        m.addProperty("seq", ++messageSeq);
        m.addProperty("text", text);
        MESSAGES.addLast(m);
        while (MESSAGES.size() > MAX_MESSAGES) {
            MESSAGES.removeFirst();
        }
    }

    private static synchronized JsonArray messagesSince(long since) {
        JsonArray out = new JsonArray();
        for (JsonObject m : MESSAGES) {
            if (m.get("seq").getAsLong() > since) {
                out.add(m);
            }
        }
        return out;
    }

    private static synchronized long lastSeq() {
        return messageSeq;
    }

    static JsonObject execute(String command) {
        IBaritone b = baritone();
        long before = lastSeq();
        String cmd = command.startsWith("#") ? command.substring(1) : command;
        boolean accepted = b.getCommandManager().execute(cmd);
        JsonObject o = status(before);
        o.addProperty("accepted", accepted);
        // Baritone prints on the next tick; callers re-read status with since=seqBefore to get the replies.
        o.addProperty("seqBefore", before);
        return o;
    }

    static JsonObject stop() {
        IBaritone b = baritone();
        long before = lastSeq();
        b.getPathingBehavior().cancelEverything();
        return status(before);
    }

    static JsonObject status(long since) {
        IBaritone b = baritone();
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);

        JsonArray active = new JsonArray();
        for (IBaritoneProcess p : List.of(
                b.getCustomGoalProcess(), b.getMineProcess(), b.getGetToBlockProcess(),
                b.getExploreProcess(), b.getFarmProcess(), b.getBuilderProcess(), b.getFollowProcess())) {
            if (p.isActive()) {
                active.add(p.displayName());
            }
        }
        boolean pathing = b.getPathingBehavior().isPathing();
        o.add("processes", active);
        o.addProperty("pathing", pathing);
        o.addProperty("idle", !pathing && active.isEmpty());

        Goal goal = b.getPathingBehavior().getGoal();
        o.addProperty("goal", goal == null ? null : goal.toString());
        o.add("messages", messagesSince(since));
        o.addProperty("lastSeq", lastSeq());
        return o;
    }
}
