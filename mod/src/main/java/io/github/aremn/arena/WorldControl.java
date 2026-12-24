package io.github.aremn.arena;

import com.google.gson.JsonObject;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.PauseScreen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.gui.screens.worldselection.SelectWorldScreen;
import net.minecraft.world.Difficulty;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.LevelSettings;
import net.minecraft.world.level.WorldDataConfiguration;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPresets;

/**
 * Orchestrator-only controls: create or open a world, pause and resume the game.
 * Not exposed through MCP, so the Player can never choose its own world settings.
 */
final class WorldControl {
    private WorldControl() {
    }

    /** Creates a fresh survival world with commands disabled. Only from the title screen. */
    static JsonObject create(String levelId, String seedText, String difficultyName, boolean devCheats,
                             boolean keepInventory) {
        Minecraft mc = Minecraft.getInstance();
        requireTitleScreen(mc);
        Difficulty difficulty = Difficulty.byName(difficultyName);
        if (difficulty == null) {
            throw new IllegalArgumentException("unknown difficulty '" + difficultyName + "'");
        }
        if (mc.getLevelSource().levelExists(levelId)) {
            throw new IllegalArgumentException("world '" + levelId + "' already exists");
        }
        long seed = parseSeed(seedText);

        // devCheats only for developer test worlds; the Referee flags any world with cheats.
        // keepInventory: the pack's author allows it ("pack" rules); set at creation, so no command is needed.
        GameRules rules = new GameRules();
        rules.getRule(GameRules.RULE_KEEPINVENTORY).set(keepInventory, null);
        LevelSettings settings = new LevelSettings(levelId, GameType.SURVIVAL, false, difficulty,
                devCheats, rules, WorldDataConfiguration.DEFAULT);
        WorldOptions options = new WorldOptions(seed, true, false);
        // Generation blocks the client thread for a long time; answer first, create on the next frame.
        mc.tell(() -> mc.createWorldOpenFlows().createFreshLevel(levelId, settings, options,
                WorldPresets::createNormalWorldDimensions));

        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        o.addProperty("world", levelId);
        o.addProperty("seed", seed);
        o.addProperty("difficulty", difficulty.getKey());
        o.addProperty("keepInventory", keepInventory);
        return o;
    }

    /** Opens an existing world, e.g. after a client crash. Only from the title screen. */
    static JsonObject load(String levelId) {
        Minecraft mc = Minecraft.getInstance();
        requireTitleScreen(mc);
        if (!mc.getLevelSource().levelExists(levelId)) {
            throw new IllegalArgumentException("world '" + levelId + "' does not exist");
        }
        mc.tell(() -> mc.createWorldOpenFlows().loadLevel(new SelectWorldScreen(new TitleScreen()), levelId));
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        o.addProperty("world", levelId);
        return o;
    }

    /**
     * Developer test worlds only: runs a chat command as the player. Refused unless the world was
     * created with cheats, which the Referee reports as a violation, so it can never serve a run.
     */
    static JsonObject devCommand(String command) {
        Minecraft mc = Minecraft.getInstance();
        requireWorld(mc);
        if (!mc.getSingleplayerServer().getWorldData().getAllowCommands()) {
            throw new IllegalStateException("dev commands only work in a test world created with cheats");
        }
        mc.player.connection.sendCommand(command.startsWith("/") ? command.substring(1) : command);
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        return o;
    }

    /** Opens the pause menu; in singleplayer this stops the integrated server from ticking. */
    static JsonObject pause() {
        Minecraft mc = Minecraft.getInstance();
        requireWorld(mc);
        // Over any other screen, unlike Minecraft.pauseGame: a furnace the Player left open, or the death screen,
        // which comes back at once when it is closed.
        if (mc.screen == null || !mc.screen.isPauseScreen()) {
            if (mc.screen != null) {
                mc.player.closeContainer();
            }
            mc.setScreen(new PauseScreen(true));
            mc.getSoundManager().pause();
        }
        return paused(true);
    }

    static JsonObject resume() {
        Minecraft mc = Minecraft.getInstance();
        requireWorld(mc);
        mc.setScreen(null);
        return paused(false);
    }

    // mc.isPaused() only flips on the next frame, so report the requested state.
    private static JsonObject paused(boolean paused) {
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        o.addProperty("paused", paused);
        return o;
    }

    private static void requireTitleScreen(Minecraft mc) {
        if (mc.level != null || !(mc.screen instanceof TitleScreen)) {
            throw new IllegalStateException("only possible from the title screen");
        }
    }

    private static void requireWorld(Minecraft mc) {
        if (mc.level == null || mc.getSingleplayerServer() == null) {
            throw new IllegalStateException("not in a singleplayer world");
        }
    }

    /** Same rule as the vanilla create-world screen: numbers are used as-is, text is hashed. */
    private static long parseSeed(String text) {
        if (text == null || text.isBlank()) {
            return WorldOptions.randomSeed();
        }
        try {
            return Long.parseLong(text.trim());
        } catch (NumberFormatException e) {
            return text.trim().hashCode();
        }
    }
}
