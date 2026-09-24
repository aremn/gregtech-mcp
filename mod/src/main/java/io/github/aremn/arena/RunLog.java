package io.github.aremn.arena;

import com.google.gson.JsonObject;
import net.minecraft.client.Minecraft;
import net.minecraftforge.fml.loading.FMLPaths;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.time.LocalDate;
import java.time.OffsetDateTime;

/**
 * Append-only JSONL journal of every API call: the run's evidence trail.
 * Lives in <gameDir>/arena/logs/actions-YYYY-MM-DD.jsonl.
 */
final class RunLog {
    private static final Path DIR = FMLPaths.GAMEDIR.get().resolve("arena").resolve("logs");

    private RunLog() {
    }

    static synchronized void record(String method, String path, JsonObject request, JsonObject response,
                                    int code, long millis) {
        // Referee and health-check polling are not actions; they would bury the Player's trail.
        if (code == 200 && (path.equals("/ping") || path.equals("/referee/snapshot") || path.equals("/hud"))) {
            return;
        }
        JsonObject line = new JsonObject();
        line.addProperty("ts", OffsetDateTime.now().toString());
        Minecraft mc = Minecraft.getInstance();
        // Read off-thread on purpose: a stale tick is fine for a log line.
        line.addProperty("tick", mc.level == null ? null : mc.level.getGameTime());
        line.addProperty("method", method);
        line.addProperty("path", path);
        line.addProperty("code", code);
        line.addProperty("ms", millis);
        line.add("request", request);
        // GETs are observation polling; keep only their outcome to stop the log drowning in state dumps.
        line.add("response", method.equals("GET") && code == 200 ? null : response);
        try {
            Files.createDirectories(DIR);
            Files.writeString(DIR.resolve("actions-" + LocalDate.now() + ".jsonl"),
                    ArenaServer.GSON.toJson(line) + "\n", StandardCharsets.UTF_8,
                    StandardOpenOption.CREATE, StandardOpenOption.APPEND);
        } catch (IOException e) {
            ArenaMod.LOG.warn("Arena run log write failed", e);
        }
    }
}
