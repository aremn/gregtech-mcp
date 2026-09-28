package io.github.aremn.arena;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;

/** One short human-readable line per Player action, for the on-screen panel. */
final class HudLines {
    private HudLines() {
    }

    static String describe(String path, JsonObject req, JsonObject res, int code) {
        String what = switch (path) {
            case "/baritone" -> "baritone " + s(req, "command");
            case "/baritone/stop" -> "baritone stop";
            case "/craft" -> "craft " + s(req, "item") + " x" + s(res, "batches");
            case "/screen/open_inventory" -> "open inventory";
            case "/screen/close" -> "close screen";
            case "/screen/click" -> "click slot " + s(req, "slot") + (req.has("mode") ? " " + s(req, "mode") : "");
            case "/screen/click_tank" -> "click tank " + s(req, "tank");
            case "/hotbar" -> "hold " + (res.has("holding") && res.get("holding").isJsonObject()
                    ? s(res.getAsJsonObject("holding"), "id") : "slot " + s(req, "slot"));
            case "/use" -> "use " + xyz(req) + " " + s(req, "face") + (res.has("screen") && !res.get("screen").isJsonNull()
                    ? " -> opened" : "");
            case "/place_nearby" -> "place " + s(res, "placed") + " at " + xyz(res);
            case "/break" -> "break " + xyz(req);
            case "/scan" -> "look around" + (req.has("filter") ? " for " + s(req, "filter") : "");
            case "/recipes" -> "recipes for " + s(req, "item");
            case "/uses" -> "uses of " + s(req, "item");
            case "/search" -> "search " + s(req, "q");
            case "/quests" -> "read quest book";
            // Titles from the response when there is one; codes mean nothing to viewers.
            case "/quests/chapter" -> "read chapter " + (res.has("chapter") ? s(res, "chapter") : s(req, "id"));
            case "/quests/quest" -> "read quest \"" + (res.has("title") ? s(res, "title") : s(req, "id")) + "\"";
            case "/quests/submit" -> "submit quest \"" + (res.has("title") ? s(res, "title") : s(req, "id")) + "\"";
            case "/machine" -> "inspect machine " + xyz(req);
            case "/machine/circuit" -> "set circuit " + s(req, "circuit") + " on machine " + xyz(req);
            case "/use_item" -> "use held item" + (req.has("x") ? " at " + xyz(req) : "");
            case "/respawn" -> "respawn";
            case "/move" -> "hold " + s(req, "keys") + " " + s(req, "seconds") + "s";
            case "/walk" -> "walk to " + s(req, "x") + " " + s(req, "z") + (res.has("result") ? " (" + s(res, "result") + ")" : "");
            case "/look" -> "look " + (req.has("direction") ? s(req, "direction") : "at " + xyz(req));
            case "/place_block" -> "place block at " + xyz(req) + (req.has("sneak") && req.get("sneak").getAsBoolean() ? " (sneaking)" : "");
            case "/teleport" -> "teleport to " + s(req, "to") + (req.has("x") ? " " + s(req, "x")
                    + (req.has("y") ? " " + s(req, "y") : "") + " " + s(req, "z") : "")
                    + (res.has("pos") ? " -> " + s(res, "pos") : "");
            case "/home" -> "set home" + (res.has("mark") ? " at " + s(res, "mark") : "");
            case "/mark" -> (req.has("remove") && req.get("remove").getAsBoolean() ? "remove mark " : "set mark ")
                    + s(req, "name");
            case "/marks" -> "look at marks";
            case "/chunks" -> "chunk loading: " + s(req, "action") + (req.has("radius") ? " radius " + s(req, "radius") : "");
            case "/screen/transfer" -> "move " + (req.has("item") && !s(req, "item").isBlank() ? s(req, "item") : "everything")
                    + (s(req, "direction").equals("out") ? " out of the container" : " into the container");
            case "/map" -> "look at map";
            case "/trash" -> "trash " + (res.has("deleted") ? s(res, "deleted") : "slot " + s(req, "slot"));
            case "/veins" -> "look at map: ore veins"
                    + (res.has("veins") && res.get("veins").isJsonArray() ? " (" + res.getAsJsonArray("veins").size() + ")" : "");
            case "/item" -> "item info " + s(req, "item");
            case "/multiblock" -> "multiblock preview " + s(req, "item");
            case "/screen" -> "look at screen";
            default -> null; // /state, polling and orchestrator endpoints are not actions
        };
        if (what == null) {
            return null;
        }
        boolean failed = code != 200 || (res.has("ok") && !res.get("ok").getAsBoolean());
        return what + (failed ? "  ✗" : "");
    }

    private static String s(JsonObject o, String key) {
        JsonElement e = o == null ? null : o.get(key);
        return e == null || e.isJsonNull() ? "?" : e.isJsonPrimitive() ? e.getAsString() : e.toString();
    }

    private static String xyz(JsonObject o) {
        return s(o, "x") + " " + s(o, "y") + " " + s(o, "z");
    }
}
