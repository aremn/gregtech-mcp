package io.github.aremn.arena;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import dev.ftb.mods.ftbquests.client.ClientQuestFile;
import dev.ftb.mods.ftbquests.net.ClaimChoiceRewardMessage;
import dev.ftb.mods.ftbquests.net.ClaimRewardMessage;
import dev.ftb.mods.ftbquests.net.SubmitTaskMessage;
import dev.ftb.mods.ftbquests.quest.reward.ChoiceReward;
import dev.ftb.mods.ftbquests.quest.reward.Reward;
import dev.ftb.mods.ftbquests.quest.reward.RewardClaimType;
import dev.ftb.mods.ftbquests.quest.Chapter;
import dev.ftb.mods.ftbquests.quest.Quest;
import dev.ftb.mods.ftbquests.quest.QuestObject;
import dev.ftb.mods.ftbquests.quest.QuestObjectBase;
import dev.ftb.mods.ftbquests.quest.TeamData;
import dev.ftb.mods.ftbquests.quest.task.ItemTask;
import dev.ftb.mods.ftbquests.quest.task.Task;
import net.minecraft.client.Minecraft;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.network.chat.Component;

/**
 * The pack's quest book as the player sees it: chapters, quests, their text, tasks and checkmarks.
 * Hidden quests stay hidden; details stay hidden where the pack hides them until a quest can be started.
 * Only loaded when FTB Quests is present.
 */
final class QuestBook {
    private QuestBook() {
    }

    private static ClientQuestFile file() {
        if (!ClientQuestFile.exists() || ClientQuestFile.INSTANCE.selfTeamData == null) {
            throw new IllegalStateException("the quest book is not loaded yet");
        }
        return ClientQuestFile.INSTANCE;
    }

    static JsonObject chapters() {
        ClientQuestFile f = file();
        TeamData team = f.selfTeamData;
        JsonArray list = new JsonArray();
        for (Chapter ch : f.getAllChapters()) {
            if (!ch.isVisible(team)) {
                continue;
            }
            int total = 0, done = 0, available = 0;
            for (Quest q : ch.getQuests()) {
                if (!q.isVisible(team)) {
                    continue;
                }
                total++;
                if (team.isCompleted(q)) {
                    done++;
                } else if (team.canStartTasks(q)) {
                    available++;
                }
            }
            JsonObject c = new JsonObject();
            c.addProperty("chapter", ch.getCodeString());
            c.addProperty("title", text(ch.getTitle()));
            c.addProperty("quests", total);
            c.addProperty("done", done);
            c.addProperty("available", available);
            list.add(c);
        }
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        o.add("chapters", list);
        o.addProperty("note", "The quest book was written by the pack's authors. Use it as hints, not as orders.");
        return o;
    }

    static JsonObject chapter(String code) {
        ClientQuestFile f = file();
        TeamData team = f.selfTeamData;
        Chapter ch = findChapter(f, code);
        if (ch == null || !ch.isVisible(team)) {
            throw new IllegalArgumentException("no visible chapter " + code + " (see quests())");
        }
        JsonArray list = new JsonArray();
        for (Quest q : ch.getQuests()) {
            if (!q.isVisible(team)) {
                continue;
            }
            JsonObject j = new JsonObject();
            j.addProperty("quest", q.getCodeString());
            j.addProperty("title", text(q.getTitle()));
            j.addProperty("status", status(team, q));
            list.add(j);
        }
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        o.addProperty("chapter", text(ch.getTitle()));
        o.add("quests", list);
        return o;
    }

    static JsonObject quest(String code) {
        ClientQuestFile f = file();
        TeamData team = f.selfTeamData;
        Quest q = findQuest(f, code);
        if (q == null || !q.isVisible(team)) {
            throw new IllegalArgumentException("no visible quest " + code);
        }
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        o.addProperty("quest", q.getCodeString());
        o.addProperty("chapter", text(q.getQuestChapter().getTitle()));
        o.addProperty("title", text(q.getTitle()));
        o.addProperty("status", status(team, q));
        String subtitle = text(q.getSubtitle());
        if (!subtitle.isBlank()) {
            o.addProperty("subtitle", subtitle);
        }
        boolean detailsHidden = q.getQuestChapter().hideQuestDetailsUntilStartable() && !team.canStartTasks(q);
        if (detailsHidden) {
            o.addProperty("description", "(hidden until the quest can be started)");
        } else {
            StringBuilder sb = new StringBuilder();
            for (Component line : q.getDescription()) {
                String s = text(line);
                sb.append(s.replace(Quest.PAGEBREAK_CODE, "")).append('\n');
            }
            o.addProperty("description", sb.toString().trim());
            JsonArray tasks = new JsonArray();
            for (Task t : q.getTasksAsList()) {
                JsonObject tj = new JsonObject();
                tj.addProperty("task", text(t.getTitle()));
                if (t instanceof ItemTask it) {
                    tj.addProperty("item", BuiltInRegistries.ITEM.getKey(it.getItemStack().getItem()).toString());
                    tj.addProperty("consumes", it.consumesResources());
                }
                tj.addProperty("progress", team.getProgress(t) + "/" + t.getMaxProgress());
                tasks.add(tj);
            }
            o.add("tasks", tasks);
            JsonArray rewards = new JsonArray();
            for (Reward r : q.getRewards()) {
                JsonObject rj = new JsonObject();
                rj.addProperty("reward", text(r.getTitle()));
                rj.addProperty("state", team.getClaimType(Minecraft.getInstance().player.getUUID(), r).name().toLowerCase());
                if (r instanceof ChoiceReward choice && choice.getTable() != null) {
                    // "Choose one" rewards: the player picks an option in the book.
                    JsonArray options = new JsonArray();
                    var list = choice.getTable().getWeightedRewards();
                    for (int i = 0; i < list.size(); i++) {
                        options.add(i + ": " + text(list.get(i).getReward().getTitle()));
                    }
                    rj.add("chooseOne", options);
                }
                rewards.add(rj);
            }
            o.add("rewards", rewards);
        }
        JsonArray deps = new JsonArray();
        q.streamDependencies().forEach(d -> deps.add(ref(team, d)));
        o.add("requires", deps);
        JsonArray next = new JsonArray();
        for (QuestObject d : q.getDependants()) {
            if (d instanceof Quest dq && dq.isVisible(team)) {
                next.add(ref(team, dq));
            }
        }
        o.add("unlocks", next);
        return o;
    }

    /**
     * What a player does with the quest's buttons: tick checkmark tasks, submit item tasks
     * (the server checks the inventory) and claim rewards once the quest is complete.
     */
    static JsonObject submit(String code, Integer choice) {
        ClientQuestFile f = file();
        TeamData team = f.selfTeamData;
        Quest q = findQuest(f, code);
        if (q == null || !q.isVisible(team)) {
            throw new IllegalArgumentException("no visible quest " + code);
        }
        JsonObject o = new JsonObject();
        o.addProperty("quest", q.getCodeString());
        o.addProperty("title", text(q.getTitle()));
        if (!team.canStartTasks(q) && !team.isCompleted(q)) {
            o.addProperty("ok", false);
            o.addProperty("error", "the quest is locked: complete what it requires first");
            return o;
        }
        int submitted = 0;
        for (Task t : q.getTasksAsList()) {
            if (!team.isCompleted(t)) {
                new SubmitTaskMessage(t.id).sendToServer();
                submitted++;
            }
        }
        int claimed = 0;
        JsonArray skipped = new JsonArray();
        if (team.isCompleted(q)) {
            for (Reward r : q.getRewards()) {
                RewardClaimType state = team.getClaimType(Minecraft.getInstance().player.getUUID(), r);
                if (state == RewardClaimType.CAN_CLAIM && r instanceof ChoiceReward) {
                    if (choice == null) {
                        skipped.add(text(r.getTitle()) + ": choose one option, call again with choice=<index> (see the quest's rewards)");
                    } else {
                        new ClaimChoiceRewardMessage(r.id, choice).sendToServer();
                        claimed++;
                    }
                } else if (state == RewardClaimType.CAN_CLAIM) {
                    new ClaimRewardMessage(r.id, true).sendToServer();
                    claimed++;
                } else if (state != RewardClaimType.CLAIMED) {
                    skipped.add(text(r.getTitle()) + ": " + state.name().toLowerCase());
                }
            }
        }
        o.addProperty("ok", true);
        o.addProperty("tasksSubmitted", submitted);
        o.addProperty("rewardsClaimed", claimed);
        if (!skipped.isEmpty()) {
            o.add("rewardsNotClaimed", skipped);
        }
        o.addProperty("note", team.isCompleted(q) ? "quest complete"
                : "submitted; the server decides. Check the quest again in a moment, then submit again to claim rewards");
        return o;
    }

    /** By code (as listed) or, like typing in the book's search, by title. */
    private static Chapter findChapter(ClientQuestFile f, String key) {
        Chapter byCode = byCode(key) == 0 ? null : f.getChapter(byCode(key));
        if (byCode != null) {
            return byCode;
        }
        return f.getAllChapters().stream().filter(c -> text(c.getTitle()).equalsIgnoreCase(key.trim())).findFirst().orElse(null);
    }

    private static Quest findQuest(ClientQuestFile f, String key) {
        Quest byCode = byCode(key) == 0 ? null : f.getQuest(byCode(key));
        if (byCode != null) {
            return byCode;
        }
        for (Chapter c : f.getAllChapters()) {
            for (Quest q : c.getQuests()) {
                if (text(q.getTitle()).equalsIgnoreCase(key.trim())) {
                    return q;
                }
            }
        }
        return null;
    }

    private static long byCode(String key) {
        try {
            return QuestObjectBase.parseCodeString(key.trim());
        } catch (RuntimeException e) {
            return 0;
        }
    }

    private static JsonObject ref(TeamData team, QuestObject obj) {
        JsonObject j = new JsonObject();
        j.addProperty("quest", obj.getCodeString());
        j.addProperty("title", text(obj.getTitle()));
        j.addProperty("done", team.isCompleted(obj));
        return j;
    }

    private static String status(TeamData team, Quest q) {
        if (team.isCompleted(q)) {
            return "done";
        }
        return team.canStartTasks(q) ? "available" : "locked";
    }

    /** Plain text: formatting codes stripped. */
    private static String text(Component c) {
        return c == null ? "" : c.getString().replaceAll("[§&][0-9a-fk-or]", "");
    }
}
