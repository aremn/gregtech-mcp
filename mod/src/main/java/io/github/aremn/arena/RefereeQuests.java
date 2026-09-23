package io.github.aremn.arena;

import com.google.gson.JsonArray;
import dev.ftb.mods.ftbquests.quest.Quest;
import dev.ftb.mods.ftbquests.quest.ServerQuestFile;
import dev.ftb.mods.ftbquests.quest.TeamData;
import net.minecraft.server.level.ServerPlayer;

/** Server-side quest progress for the Referee. Only loaded when FTB Quests is present. */
final class RefereeQuests {
    private RefereeQuests() {
    }

    static JsonArray completed(ServerPlayer player) {
        JsonArray done = new JsonArray();
        ServerQuestFile file = ServerQuestFile.INSTANCE;
        if (file == null) {
            return done;
        }
        TeamData team = file.getOrCreateTeamData(player);
        for (var chapter : file.getAllChapters()) {
            for (Quest q : chapter.getQuests()) {
                if (team.isCompleted(q)) {
                    done.add(q.getCodeString());
                }
            }
        }
        return done;
    }
}
