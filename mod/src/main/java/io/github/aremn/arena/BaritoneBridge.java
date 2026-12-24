package io.github.aremn.arena;

import baritone.api.BaritoneAPI;
import baritone.api.IBaritone;
import baritone.api.Settings;
import baritone.api.pathing.goals.Goal;
import baritone.api.process.IBaritoneProcess;
import com.google.gson.JsonArray;
import com.google.gson.JsonObject;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.List;

/**
 * Baritone as the agent's legs. Only loaded when Baritone is present, so nothing else may
 * reference these types directly.
 */
final class BaritoneBridge {
    private static final int MAX_MESSAGES = 200;
    private static final Deque<JsonObject> MESSAGES = new ArrayDeque<>();
    private static long messageSeq = 0;
    private static boolean initialised = false;
    // Movement watch for stuck detection: where the player was when it last moved, and when.
    private static net.minecraft.world.phys.Vec3 lastPos;
    private static long lastMoveMs;

    private BaritoneBridge() {
    }

    /** Arena rules applied to Baritone, plus capture of its chat output for the agent. */
    private static void init() {
        if (initialised) {
            return;
        }
        Settings s = BaritoneAPI.getSettings();
        enforce(s);

        // Baritone's messages reach the Player through the API (baritone_status); on screen they only cluttered the
        // chat for viewers.
        s.logger.value = msg -> remember(msg.getString());
        initialised = true;
    }

    /** Settings the arena fixes; re-applied after every command, so `set` or `reset` cannot undo them. */
    private static void enforce(Settings s) {
        // No x-ray: ores are only targeted once actually seen (docs/RULES.md).
        s.legitMine.value = true;
        // Pull the best tool from the main inventory into the hotbar, as a player would. Tools are used
        // until they break (no itemSaver): skipping worn tools made Baritone mine ore with a log in trial-2h-2.
        s.allowInventory.value = true;
        s.itemSaver.value = false;
        // Pathing must not dig through the player's furnaces, chests, machines and pipes (it did in trial-5h-3);
        // break_block still can.
        s.blocksToDisallowBreaking.value = new java.util.ArrayList<>(machinery());
        // For viewers: the camera faces where Baritone walks and digs (SmoothCamera eases it on screen), without its
        // random look jitter. Its path, goal and selection overlays are hidden: a player has none.
        s.freeLook.value = false;
        s.blockFreeLook.value = false;
        s.smoothLook.value = false;
        s.randomLooking.value = 0.0;
        s.randomLooking113.value = 0.0;
        s.renderPath.value = false;
        s.renderGoal.value = false;
        s.renderSelection.value = false;
        s.renderSelectionBoxes.value = false;
        s.renderSelectionCorners.value = false;
        s.renderCachedChunks.value = false;
    }

    private static java.util.List<net.minecraft.world.level.block.Block> machinery;

    private static java.util.List<net.minecraft.world.level.block.Block> machinery() {
        if (machinery == null) {
            machinery = new java.util.ArrayList<>();
            for (net.minecraft.world.level.block.Block b : net.minecraft.core.registries.BuiltInRegistries.BLOCK) {
                var id = net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(b);
                // Multiblock parts are plain blocks: casings, (fire)bricks, coils (pair-5h-1-a lost a firebrick
                // block of its blast furnace to a goto).
                boolean structure = id.getNamespace().equals("gtceu") && !id.getPath().contains("ore")
                        && id.getPath().matches(".*(casing|bricks|coil|firebrick|frame|hatch|bus).*");
                if (structure || b instanceof net.minecraft.world.level.block.EntityBlock
                        || b instanceof net.minecraft.world.level.block.CraftingTableBlock) {
                    machinery.add(b);
                }
            }
        }
        return machinery;
    }

    /**
     * Commands that search the loaded chunks for a block, seen or not, are x-ray: `find`, and `goto` with a block
     * name (in trial-5h-2 it led to clay under water and to a water pocket underground). Coordinates are fine.
     */
    private static String refusal(String cmd) {
        String[] w = cmd.trim().toLowerCase(java.util.Locale.ROOT).split("\\s+");
        if (w.length == 0) {
            return null;
        }
        if (w[0].equals("find")) {
            return "'find' searches blocks you have not seen; use scan instead";
        }
        if (w[0].equals("goto") && w.length > 1 && !w[1].matches("[~^]?-?[0-9.]*")) {
            return "'goto <block>' would search blocks you have not seen; scan for it and goto its coordinates";
        }
        if (w[0].equals("set") && cmd.toLowerCase(java.util.Locale.ROOT).contains("legitmine ")
                && !cmd.toLowerCase(java.util.Locale.ROOT).contains("legitmineylevel")) {
            return "legitMine is fixed by the arena rules (no x-ray)";
        }
        if ((w[0].equals("sel") || w[0].equals("s")) && w.length > 1 && BUILDS.contains(w[1])) {
            String lava = lavaAtSelections();
            if (lava != null) {
                return "the selection has lava in or next to it (" + lava + "): Baritone's builder walks into it "
                        + "(short-24h-1 died so); fill lava cells yourself with place_block";
            }
        }
        return null;
    }

    /** sel subcommands that make Baritone's builder walk around the selection placing or breaking blocks. */
    private static final java.util.Set<String> BUILDS = java.util.Set.of("fill", "f", "replace", "r", "walls", "w",
            "shell", "sh", "hollow", "cleararea", "ca", "set", "s");

    /** The first lava block inside any stored selection or one block around it, or null. */
    private static String lavaAtSelections() {
        var level = net.minecraft.client.Minecraft.getInstance().level;
        if (level == null || !initialised) {
            return null;
        }
        for (var sel : BaritoneAPI.getProvider().getPrimaryBaritone().getSelectionManager().getSelections()) {
            var min = sel.min();
            var max = sel.max();
            long volume = (long) (max.x - min.x + 3) * (max.y - min.y + 3) * (max.z - min.z + 3);
            if (volume > 200_000) {
                continue;  // too big to check; the builder is a tool for small areas anyway
            }
            for (int x = min.x - 1; x <= max.x + 1; x++) {
                for (int y = min.y - 1; y <= max.y + 1; y++) {
                    for (int z = min.z - 1; z <= max.z + 1; z++) {
                        var pos = new net.minecraft.core.BlockPos(x, y, z);
                        if (level.getFluidState(pos).is(net.minecraft.tags.FluidTags.LAVA)) {
                            return x + " " + y + " " + z;
                        }
                    }
                }
            }
        }
        return null;
    }

    private static IBaritone baritone() {
        init();
        return BaritoneAPI.getProvider().getPrimaryBaritone();
    }

    /** Whether Baritone is moving the player (pathing or running a process). */
    static boolean busy() {
        if (!initialised) {
            return false;
        }
        IBaritone b = BaritoneAPI.getProvider().getPrimaryBaritone();
        return b.getPathingBehavior().isPathing() || b.getPathingControlManager().mostRecentInControl().isPresent();
    }

    private static long runAwaySince;

    /**
     * Called every client tick while Baritone is loaded. `mine` goes only for ores in sight (legitMine: within about
     * 10 blocks and reachable by a line of sight). With nothing in sight Baritone would tunnel away on its own for
     * hundreds of blocks (GoalRunAway), which drowned pair-10h-2-a under the sea; the human decided that searching is
     * the Player's job, so that exploration is cancelled after a 2 s grace for the first scan.
     */
    static void watchMine() {
        if (!initialised) {
            return;
        }
        if (net.minecraft.client.Minecraft.getInstance().isPaused()) {
            // Nothing can move now: every clock starts again when the game goes on.
            runAwaySince = 0;
            unreachableSince = 0;
            lastMoveMs = System.currentTimeMillis();
            return;
        }
        IBaritone b = BaritoneAPI.getProvider().getPrimaryBaritone();
        Goal goal = b.getPathingBehavior().getGoal();
        boolean mining = b.getMineProcess().isActive();
        if (!mining || !(goal instanceof baritone.api.pathing.goals.GoalRunAway)) {
            runAwaySince = 0;
            watchUnreachable(b, mining, goal);
            return;
        }
        unreachableSince = 0;
        long now = System.currentTimeMillis();
        if (runAwaySince == 0) {
            runAwaySince = now;
        } else if (now - runAwaySince > 2000) {
            runAwaySince = 0;
            b.getMineProcess().cancel();
            b.getPathingBehavior().cancelEverything();
            remember("[Arena] mine stopped: no target in sight (about 10 blocks, line of sight). Baritone does not "
                    + "search blindly here; go where the target may be, then mine again.");
        }
    }

    private static final long UNREACHABLE_MS = 6000;
    private static long unreachableSince;
    private static net.minecraft.world.phys.Vec3 unreachablePos;

    /**
     * `mine` with targets in sight that it has no way to reach (logs up in the leaves): Baritone stands there with no
     * path, neither walking nor digging, and says nothing; the Player waited on it for up to a minute (short-24h-1-7).
     * After 6 s of that it is cancelled with a message, so wait_idle returns at once. Digging a block in reach also
     * stands still without a path, so it restarts the clock, as does any step.
     */
    private static void watchUnreachable(IBaritone b, boolean mining, Goal goal) {
        var mc = net.minecraft.client.Minecraft.getInstance();
        var p = mc.player;
        long now = System.currentTimeMillis();
        boolean going = !mining || goal == null || p == null || b.getPathingBehavior().isPathing()
                || (mc.gameMode != null && mc.gameMode.isDestroying());
        if (going || unreachablePos == null || unreachableSince == 0
                || Math.hypot(p.getX() - unreachablePos.x, p.getZ() - unreachablePos.z) > 1.0
                || Math.abs(p.getY() - unreachablePos.y) > 1.0) {
            unreachablePos = p == null ? null : p.position();
            unreachableSince = now;
            return;
        }
        if (now - unreachableSince >= UNREACHABLE_MS) {
            unreachableSince = 0;
            b.getMineProcess().cancel();
            b.getPathingBehavior().cancelEverything();
            remember("[Arena] mine stopped: targets in sight but no way to reach them (e.g. logs up in the leaves); "
                    + "get closer another way, or pick other targets.");
        }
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

    /** "Mine BlockOptionalMetaLookup{[BlockOptionalMeta{block=Block{minecraft:oak_log}...]}" -> "Mine minecraft:oak_log". */
    private static String shortName(String name) {
        int brace = name.indexOf('{');
        if (brace < 0) {
            return name;
        }
        String head = name.substring(0, brace).replace("BlockOptionalMetaLookup", "").trim();
        java.util.regex.Matcher m = java.util.regex.Pattern.compile("Block\\{([a-z0-9_.:-]+)}").matcher(name);
        java.util.List<String> blocks = new java.util.ArrayList<>();
        while (m.find()) {
            blocks.add(m.group(1));
        }
        return blocks.isEmpty() ? head : head + " " + String.join(" ", blocks);
    }

    static JsonObject execute(String command) {
        IBaritone b = baritone();
        long before = lastSeq();
        String cmd = command.startsWith("#") ? command.substring(1) : command;
        String refused = refusal(cmd);
        if (refused != null) {
            throw new IllegalArgumentException(refused);
        }
        boolean accepted = b.getCommandManager().execute(cmd);
        enforce(BaritoneAPI.getSettings());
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
                active.add(shortName(p.displayName()));
            }
        }
        boolean pathing = b.getPathingBehavior().isPathing();
        o.add("processes", active);
        o.addProperty("pathing", pathing);
        boolean idle = !pathing && active.isEmpty();
        o.addProperty("idle", idle);

        // A human sees Baritone standing still; report it (distance moved < 0.5 blocks counts as still).
        var player = net.minecraft.client.Minecraft.getInstance().player;
        long now = System.currentTimeMillis();
        if (player != null) {
            var pos = player.position();
            // Moving means leaving the spot: bobbing in water or jumping in place (pair-5h-1-a) is not moving.
            double horizontal = lastPos == null ? 0 : Math.hypot(pos.x - lastPos.x, pos.z - lastPos.z);
            if (lastPos == null || idle || horizontal > 1.5 || Math.abs(pos.y - lastPos.y) > 2.0) {
                lastPos = pos;
                lastMoveMs = now;
            }
            if (!idle) {
                o.addProperty("secondsWithoutMoving", (now - lastMoveMs) / 1000);
            }
        }

        Goal goal = b.getPathingBehavior().getGoal();
        o.addProperty("goal", goal == null ? null : goal.toString());
        o.add("messages", messagesSince(since));
        o.addProperty("lastSeq", lastSeq());
        return o;
    }
}
