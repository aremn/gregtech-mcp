package io.github.aremn.arena;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import net.minecraft.client.Minecraft;
import net.minecraftforge.fml.ModList;

import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;
import java.util.function.Supplier;

/**
 * Local HTTP API the MCP server talks to. Bound to loopback only.
 *
 * Every handler that touches the game runs on the client thread via {@link #onClient};
 * the HTTP thread only parses, waits and serialises.
 */
final class ArenaServer {
    static final Gson GSON = new GsonBuilder().disableHtmlEscaping().serializeNulls().create();
    private static final int DEFAULT_PORT = 25590;
    private static final long CLIENT_TIMEOUT_MS = 10_000;

    interface Handler {
        JsonObject handle(JsonObject body) throws Exception;
    }

    private ArenaServer() {
    }

    static void start() {
        int port = Integer.getInteger("arena.port", DEFAULT_PORT);
        try {
            // Explicit IPv4: the pack's launch profile sets preferIPv6Addresses, which turns
            // getLoopbackAddress() into ::1 and leaves 127.0.0.1 unreachable.
            HttpServer http = HttpServer.create(new InetSocketAddress(InetAddress.getByName("127.0.0.1"), port), 0);
            // Several threads: a long Player request (a 10 s move, a 35 s break) must not hold up the orchestrator's
            // and the referee's checks (pair-10h-1-a was restarted as "unreachable" behind queued moves). Game
            // work itself still runs on the client thread.
            http.setExecutor(Executors.newFixedThreadPool(4, r -> {
                Thread t = new Thread(r, "arena-http");
                t.setDaemon(true);
                return t;
            }));

            route(http, "/ping", false, body -> onClient(ArenaServer::ping));
            route(http, "/state", false, body -> onClient(StateReader::read));
            route(http, "/baritone", true, body -> {
                String command = str(body, "command");
                return onClient(requireBaritone(() -> BaritoneBridge.execute(command)));
            });
            route(http, "/baritone/status", false, body -> {
                long since = num(body, "since", 0);
                return onClient(requireBaritone(() -> BaritoneBridge.status(since)));
            });
            route(http, "/baritone/stop", true, body -> onClient(requireBaritone(BaritoneBridge::stop)));

            route(http, "/screen", false, body -> onClient(ScreenControl::describe));
            route(http, "/screen/open_inventory", true, body -> onClient(ScreenControl::openInventory));
            route(http, "/screen/close", true, body -> {
                boolean force = body.has("force") && body.get("force").getAsBoolean();
                return onClient(() -> ScreenControl.close(force));
            });
            route(http, "/screen/click", true, body -> {
                if (!body.has("slot")) {
                    throw new IllegalArgumentException("slot is required");
                }
                int slot = body.get("slot").getAsInt();
                int button = (int) num(body, "button", 0);
                String mode = body.has("mode") ? body.get("mode").getAsString() : "pickup";
                return onClient(() -> ScreenControl.click(slot, button, mode));
            });
            route(http, "/screen/spread", true, body -> {
                java.util.List<Integer> slots = new java.util.ArrayList<>();
                body.getAsJsonArray("slots").forEach(e -> slots.add(e.getAsInt()));
                boolean oneEach = body.has("oneEach") && body.get("oneEach").getAsBoolean();
                return onClient(() -> ScreenControl.spread(slots, oneEach));
            });
            route(http, "/screen/transfer", true, body -> {
                String item = body.has("item") ? body.get("item").getAsString() : "";
                String direction = body.has("direction") ? body.get("direction").getAsString() : "in";
                boolean hotbar = body.has("includeHotbar") && body.get("includeHotbar").getAsBoolean();
                JsonObject plan = onClient(() -> ScreenControl.transferPlan(item, direction, hotbar));
                boolean paced = plan.get("paced").getAsBoolean();
                int menu = plan.get("containerId").getAsInt();
                for (var slot : plan.getAsJsonArray("slots")) {
                    onClient(() -> ScreenControl.quickMove(menu, slot.getAsInt()));
                    if (paced) {
                        Thread.sleep(110);  // a GregTech screen takes one shift-clicked stack per tick
                    }
                }
                if (paced && !plan.getAsJsonArray("slots").isEmpty()) {
                    Thread.sleep(250);  // the server's answer to the last click
                }
                return onClient(() -> ScreenControl.transferResult(plan));
            });
            route(http, "/screen/click_tank", true, body -> {
                int tank = (int) num(body, "tank", 0);
                int button = (int) num(body, "button", 0);
                JsonObject o = onClient(requireMod("ldlib", () -> ModularScreens.clickTank(tank, button)));
                Thread.sleep(300);  // the server applies the click and syncs the tank back
                JsonObject now = onClient(() -> {
                    JsonObject t = new JsonObject();
                    var sc = Minecraft.getInstance().screen;
                    if (sc != null && ModularScreens.is(sc)) {
                        t.add("tanks", ModularScreens.describeTanks(sc));
                        var c = Minecraft.getInstance().player.containerMenu.getCarried();
                        t.add("carried", c.isEmpty() ? null : StateReader.stack(c));
                    }
                    return t;
                });
                o.add("tanksNow", now.get("tanks"));
                o.add("carriedNow", now.get("carried"));
                o.remove("note");
                return o;
            });
            route(http, "/screen/click_button", true, body -> {
                int button = (int) num(body, "button", 0);
                String value = body.has("value") ? body.get("value").getAsString() : null;
                return onClient(requireMod("ldlib", () -> ModularScreens.clickButton(button, value)));
            });
            route(http, "/screen/type", true, body -> {
                int field = (int) num(body, "button", 0);
                String text = str(body, "text");
                return onClient(requireMod("ldlib", () -> ModularScreens.typeText(field, text)));
            });
            route(http, "/craft", true, body -> {
                String item = str(body, "item");
                int times = (int) num(body, "times", 1);
                String recipe = body.has("recipe") ? body.get("recipe").getAsString() : null;
                var future = Minecraft.getInstance().submit(() -> ScreenControl.craft(item, Math.max(1, Math.min(times, 64)), recipe))
                        .get(CLIENT_TIMEOUT_MS, TimeUnit.MILLISECONDS);
                return ActionControl.await(future);
            });
            route(http, "/hotbar", true, body -> {
                int slot = (int) num(body, "slot", -1);
                return onClient(() -> ActionControl.selectSlot(slot));
            });
            route(http, "/use", true, body -> {
                int x = (int) num(body, "x", 0), y = (int) num(body, "y", 0), z = (int) num(body, "z", 0);
                String face = str(body, "face");
                boolean sneak = body.has("sneak") && body.get("sneak").getAsBoolean();
                JsonObject result = onClient(() -> ActionControl.useBlock(x, y, z, face, sneak));
                // A container screen opens only when the server answers, a few ticks later.
                for (int i = 0; i < 10 && result.get("screen").isJsonNull(); i++) {
                    Thread.sleep(50);
                    String screen = onClient(() -> {
                        JsonObject s = new JsonObject();
                        var mc = Minecraft.getInstance();
                        s.addProperty("screen", mc.screen == null ? null : mc.screen.getClass().getSimpleName());
                        return s;
                    }).get("screen") instanceof com.google.gson.JsonPrimitive prim ? prim.getAsString() : null;
                    if (screen != null) {
                        result.addProperty("screen", screen);
                    }
                }
                return result;
            });
            route(http, "/place_nearby", true, body -> onClient(ActionControl::placeNearby));
            route(http, "/use_item", true, body -> {
                Double x = body.has("x") ? body.get("x").getAsDouble() : null;
                Double y = body.has("y") ? body.get("y").getAsDouble() : null;
                Double z = body.has("z") ? body.get("z").getAsDouble() : null;
                return onClient(() -> ActionControl.useItem(x, y, z));
            });
            route(http, "/respawn", true, body -> onClient(ActionControl::respawn));
            // Travel the pack allows (/sethome, /back, minimap waypoint teleport), limited to the player's own marks.
            route(http, "/home", true, body -> Teleports.setMark("home", false));
            route(http, "/mark", true, body -> Teleports.setMark(str(body, "name"),
                    body.has("remove") && body.get("remove").getAsBoolean()));
            route(http, "/marks", false, body -> Teleports.listMarks());
            route(http, "/teleport", true, body -> {
                String to = str(body, "to");
                Integer x = body.has("x") ? (int) num(body, "x", 0) : null;
                Integer y = body.has("y") ? (int) num(body, "y", 0) : null;
                Integer z = body.has("z") ? (int) num(body, "z", 0) : null;
                return Teleports.teleport(to, x, y, z);
            });
            route(http, "/chunks", true, body -> {
                String action = body.has("action") ? body.get("action").getAsString() : "list";
                int radius = (int) num(body, "radius", 0);
                requireMod("ftbchunks", () -> null);
                return ChunkLoads.apply(action, radius);
            });
            route(http, "/trash", true, body -> {
                int slot = (int) num(body, "slot", -1);
                Integer count = body.has("count") ? (int) num(body, "count", 1) : null;
                return Teleports.trash(slot, count);
            });
            route(http, "/move", true, body -> {
                String keys = str(body, "keys");
                double seconds = body.has("seconds") ? body.get("seconds").getAsDouble() : 1.0;
                boolean risky = body.has("risky") && body.get("risky").getAsBoolean();
                var future = Minecraft.getInstance().submit(() -> Movement.hold(keys, seconds, risky))
                        .get(CLIENT_TIMEOUT_MS, TimeUnit.MILLISECONDS);
                return Movement.await(future);
            });
            route(http, "/walk", true, body -> {
                double x = body.get("x").getAsDouble(), z = body.get("z").getAsDouble();
                double y = body.has("y") ? body.get("y").getAsDouble() : 0;
                double within = body.has("within") ? body.get("within").getAsDouble() : 0.5;
                boolean risky = body.has("risky") && body.get("risky").getAsBoolean();
                var future = Minecraft.getInstance().submit(() -> Movement.walkTo(x, y, z, within, risky))
                        .get(CLIENT_TIMEOUT_MS, TimeUnit.MILLISECONDS);
                return Movement.await(future);
            });
            route(http, "/look", true, body -> {
                Double x = body.has("x") ? body.get("x").getAsDouble() : null;
                Double y = body.has("y") ? body.get("y").getAsDouble() : null;
                Double z = body.has("z") ? body.get("z").getAsDouble() : null;
                String dir = body.has("direction") ? body.get("direction").getAsString() : null;
                return onClient(() -> ActionControl.lookAt(x, y, z, dir));
            });
            route(http, "/place_block", true, body -> {
                int x = (int) num(body, "x", 0), y = (int) num(body, "y", 0), z = (int) num(body, "z", 0);
                boolean sneak = body.has("sneak") && body.get("sneak").getAsBoolean();
                JsonObject result = onClient(() -> ActionControl.placeBlock(x, y, z, sneak));
                // A window opens a few ticks after the click, when the server answers: then nothing was placed.
                for (int i = 0; i < 10; i++) {
                    Thread.sleep(50);
                    JsonObject seen = onClient(() -> {
                        JsonObject s = new JsonObject();
                        var mc = Minecraft.getInstance();
                        // The orchestrator may pause the game meanwhile.
                        if (mc.screen != null && !(mc.screen instanceof net.minecraft.client.gui.screens.PauseScreen)) {
                            s.addProperty("screen", mc.screen.getClass().getSimpleName());
                            mc.player.closeContainer();
                            mc.setScreen(null);
                        }
                        return s;
                    });
                    if (seen.has("screen")) {
                        JsonObject o = new JsonObject();
                        o.addProperty("ok", false);
                        o.addProperty("error", "the click opened " + seen.get("screen").getAsString()
                                + " instead of placing (closed it); try sneak=true");
                        return o;
                    }
                }
                JsonObject check = onClient(() -> {
                    JsonObject s = new JsonObject();
                    s.addProperty("placed", !Minecraft.getInstance().level.getBlockState(
                            new net.minecraft.core.BlockPos(x, y, z)).canBeReplaced());
                    return s;
                });
                boolean placed = check.get("placed").getAsBoolean();
                result.addProperty("ok", placed);
                if (!placed) {
                    result.addProperty("error", "nothing was placed at " + x + " " + y + " " + z);
                }
                return result;
            });
            route(http, "/items_nearby", false, body -> {
                int radius = (int) Math.max(1, Math.min(num(body, "radius", 8), 16));
                return onClient(() -> {
                    var mc = Minecraft.getInstance();
                    var p = ScreenControl.requirePlayer(mc);
                    var items = new java.util.ArrayList<>(mc.level.getEntitiesOfClass(
                            net.minecraft.world.entity.item.ItemEntity.class, p.getBoundingBox().inflate(radius)));
                    items.sort(java.util.Comparator.comparingDouble(e -> e.distanceTo(p)));
                    com.google.gson.JsonArray a = new com.google.gson.JsonArray();
                    for (var it : items) {
                        JsonObject o = new JsonObject();
                        o.addProperty("item", net.minecraft.core.registries.BuiltInRegistries.ITEM
                                .getKey(it.getItem().getItem()).toString());
                        o.addProperty("count", it.getItem().getCount());
                        o.addProperty("x", Math.round(it.getX() * 10) / 10.0);
                        o.addProperty("y", Math.round(it.getY() * 10) / 10.0);
                        o.addProperty("z", Math.round(it.getZ() * 10) / 10.0);
                        a.add(o);
                    }
                    JsonObject out = new JsonObject();
                    out.addProperty("ok", true);
                    out.add("items", a);
                    return out;
                });
            });
            route(http, "/break", true, body -> {
                int x = (int) num(body, "x", 0), y = (int) num(body, "y", 0), z = (int) num(body, "z", 0);
                // Started on the client thread, awaited here: breaking takes many ticks.
                boolean force = body.has("force") && body.get("force").getAsBoolean();
                var future = Minecraft.getInstance().submit(() -> ActionControl.breakBlock(x, y, z, force))
                        .get(CLIENT_TIMEOUT_MS, TimeUnit.MILLISECONDS);
                return ActionControl.await(future);
            });

            // Perception and knowledge a player has: sight, the recipe viewer, the quest book.
            route(http, "/scan", false, body -> {
                int radius = (int) num(body, "radius", 12);
                String filter = body.has("filter") ? body.get("filter").getAsString() : null;
                return onClient(() -> Surroundings.scan(radius, filter));
            });
            route(http, "/recipes", false, body -> {
                String item = str(body, "item");
                int offset = (int) num(body, "offset", 0), limit = (int) num(body, "limit", 6);
                String type = body.has("type") && !body.get("type").isJsonNull() ? body.get("type").getAsString() : null;
                return onClient(() -> RecipeViewer.recipesFor(item, type, offset, Math.min(limit, 20)));
            });
            route(http, "/uses", false, body -> {
                String item = str(body, "item");
                int offset = (int) num(body, "offset", 0), limit = (int) num(body, "limit", 6);
                String type = body.has("type") && !body.get("type").isJsonNull() ? body.get("type").getAsString() : null;
                return onClient(() -> RecipeViewer.usesOf(item, type, offset, Math.min(limit, 20)));
            });
            route(http, "/multiblock", false, body -> {
                String item = str(body, "item");
                int variant = (int) num(body, "variant", 0);
                return onClient(requireMod("gtceu", () -> Multiblocks.describe(item, variant)));
            });
            route(http, "/veins", false, body -> {
                int radius = (int) Math.max(16, Math.min(num(body, "radius", 512), 10000));
                return onClient(requireMod("gtceu", () -> GtVeins.near(radius)));
            });
            route(http, "/map", false, body -> {
                int radius = (int) num(body, "radius", 128);
                return onClient(() -> SurfaceMap.render(radius));
            });
            route(http, "/item", false, body -> {
                String id = str(body, "item");
                return onClient(() -> RecipeViewer.itemInfo(id));
            });
            route(http, "/search", false, body -> {
                String q = str(body, "q");
                int limit = (int) num(body, "limit", 25);
                return onClient(() -> RecipeViewer.search(q, Math.min(limit, 60)));
            });
            route(http, "/quests", false, body -> onClient(requireMod("ftbquests", QuestBook::chapters)));
            route(http, "/quests/chapter", false, body -> {
                String id = str(body, "id");
                return onClient(requireMod("ftbquests", () -> QuestBook.chapter(id)));
            });
            route(http, "/quests/submit", true, body -> {
                String id = str(body, "id");
                Integer choice = body.has("choice") && !body.get("choice").isJsonNull() ? body.get("choice").getAsInt() : null;
                return onClient(requireMod("ftbquests", () -> QuestBook.submit(id, choice)));
            });
            route(http, "/quests/quest", false, body -> {
                String id = str(body, "id");
                return onClient(requireMod("ftbquests", () -> QuestBook.quest(id)));
            });

            route(http, "/machine", false, body -> {
                int x = (int) num(body, "x", 0), y = (int) num(body, "y", 0), z = (int) num(body, "z", 0);
                if (!ModList.get().isLoaded("gtceu")) {
                    throw new IllegalStateException("gtceu is not installed");
                }
                onClient(() -> {
                    // A player reads a machine by looking at it, not from inside another screen (a crafting screen
                    // open let the Player read the machines around it, short-24h-1-4); the camera turns to it too.
                    if (Minecraft.getInstance().screen != null) {
                        throw new IllegalStateException("close the open screen first (close_screen): you look at a "
                                + "machine to read it");
                    }
                    ActionControl.requireInSight(x, y, z);
                    ActionControl.lookAt(x + 0.5, y + 0.5, z + 0.5, null);
                    return new JsonObject();
                });
                var server = Minecraft.getInstance().getSingleplayerServer();
                if (server == null) {
                    throw new IllegalStateException("not in a singleplayer world");
                }
                var pos = new net.minecraft.core.BlockPos(x, y, z);
                var level = server.getLevel(Minecraft.getInstance().level.dimension());
                if (server.submit(() -> GtTools.isPipe(level, pos)).get(CLIENT_TIMEOUT_MS, TimeUnit.MILLISECONDS)) {
                    return server.submit(() -> GtTools.pipe(level, pos)).get(CLIENT_TIMEOUT_MS, TimeUnit.MILLISECONDS);
                }
                JsonObject o = server.submit(() -> GtMachines.inspect(level, pos)).get(CLIENT_TIMEOUT_MS, TimeUnit.MILLISECONDS);
                if (o.has("status")) {
                    // Status and reason are decided every tick and flicker with weak power: watch it for a second.
                    int working = 0, waiting = 0;
                    java.util.Set<String> reasons = new java.util.LinkedHashSet<>();
                    String first = null, last = null;
                    for (int i = 0; i < 20; i++) {
                        String[] s = server.submit(() -> GtMachines.logicNow(level, pos)).get(CLIENT_TIMEOUT_MS, TimeUnit.MILLISECONDS);
                        if (s == null) {
                            break;
                        }
                        working += s[0].equals("working") ? 1 : 0;
                        waiting += s[0].equals("waiting") ? 1 : 0;
                        if (!s[1].isEmpty()) {
                            reasons.add(s[1]);
                        }
                        first = first == null ? s[2] : first;
                        last = s[2];
                        Thread.sleep(50);
                    }
                    JsonObject sec = new JsonObject();
                    sec.addProperty("workingTicks", working);
                    sec.addProperty("waitingTicks", waiting);
                    if (!reasons.isEmpty()) {
                        sec.addProperty("reasons", String.join("; ", reasons));
                    }
                    sec.addProperty("progress", first + " -> " + last);
                    o.add("lastSecond", sec);
                }
                return o;
            });

            route(http, "/tool", true, body -> {
                int x = (int) num(body, "x", 0), y = (int) num(body, "y", 0), z = (int) num(body, "z", 0);
                String side = str(body, "side");
                String tool = body.has("tool") ? body.get("tool").getAsString() : null;
                boolean sneak = body.has("sneak") && body.get("sneak").getAsBoolean();
                if (tool == null) {
                    // A cover is placed where the server's copy of the player looks: turn first, click a moment later.
                    onClient(requireMod("gtceu", () -> GtTools.aimAtSide(x, y, z, side)));
                    Thread.sleep(150);
                }
                JsonObject o = onClient(requireMod("gtceu", () -> GtTools.useOnSide(x, y, z, side, tool, sneak)));
                Thread.sleep(300);  // the server applies the click and syncs it back
                var server = Minecraft.getInstance().getSingleplayerServer();
                var pos = new net.minecraft.core.BlockPos(x, y, z);
                var level = server.getLevel(Minecraft.getInstance().level.dimension());
                JsonObject after = server.submit(() -> {
                    if (GtTools.isPipe(level, pos)) {
                        return GtTools.pipe(level, pos).getAsJsonObject("sides");
                    }
                    var m = GtTools.machine(level, pos);
                    return m == null ? new JsonObject() : GtTools.machineSides(m);
                }).get(CLIENT_TIMEOUT_MS, TimeUnit.MILLISECONDS);
                o.add("now", after);
                // The block on the other side of that face: a cable or pipe there follows the click (or not).
                JsonObject neighbour = server.submit(() -> GtTools.neighbourSides(level, pos, side))
                        .get(CLIENT_TIMEOUT_MS, TimeUnit.MILLISECONDS);
                if (neighbour != null) {
                    o.add("neighbourNow", neighbour);
                }
                o.add("held", onClient(GtTools::heldWrenchMode));
                // A screen the click opened (a cover's, with the screwdriver) arrives from the server by now.
                JsonObject screen = onClient(() -> {
                    JsonObject s = new JsonObject();
                    var sc = Minecraft.getInstance().screen;
                    if (sc != null) {
                        s.addProperty("screen", sc.getClass().getSimpleName());
                    }
                    return s;
                });
                if (screen.has("screen")) {
                    o.add("screen", screen.get("screen"));
                }
                return o;
            });
            route(http, "/tool/wrench_mode", true, body -> {
                onClient(requireMod("gtceu", GtTools::cycleWrench));
                Thread.sleep(300);
                JsonObject o = onClient(GtTools::heldWrenchMode);
                o.addProperty("ok", o.has("wrenchMode"));
                return o;
            });
            route(http, "/observe", true, body -> {
                int x = (int) num(body, "x", 0), y = (int) num(body, "y", 0), z = (int) num(body, "z", 0);
                double seconds = Math.max(1, Math.min(num(body, "seconds", 10), 30));
                if (!ModList.get().isLoaded("gtceu")) {
                    throw new IllegalStateException("gtceu is not installed");
                }
                onClient(() -> {
                    if (Minecraft.getInstance().screen != null) {
                        throw new IllegalStateException("close the open screen first (close_screen)");
                    }
                    ActionControl.requireInSight(x, y, z);
                    ActionControl.lookAt(x + 0.5, y + 0.5, z + 0.5, null);
                    return new JsonObject();
                });
                var server = Minecraft.getInstance().getSingleplayerServer();
                var pos = new net.minecraft.core.BlockPos(x, y, z);
                var level = server.getLevel(Minecraft.getInstance().level.dimension());
                java.util.List<java.util.Map<String, Double>> samples = new java.util.ArrayList<>();
                long start = System.currentTimeMillis();
                long first = 0, last = 0;
                while (System.currentTimeMillis() - start < seconds * 1000) {
                    samples.add(server.submit(() -> GtObserve.sample(level, pos)).get(CLIENT_TIMEOUT_MS, TimeUnit.MILLISECONDS));
                    last = System.nanoTime();
                    first = samples.size() == 1 ? last : first;
                    Thread.sleep(250);
                }
                JsonObject o = new JsonObject();
                o.addProperty("ok", true);
                o.addProperty("watchedSeconds", Math.round((System.currentTimeMillis() - start) / 100.0) / 10.0);
                o.addProperty("samples", samples.size());
                o.add("readings", GtObserve.summarise(samples, (last - first) / 1e9));
                return o;
            });
            route(http, "/machine/circuit", true, body -> {
                int x = (int) num(body, "x", 0), y = (int) num(body, "y", 0), z = (int) num(body, "z", 0);
                int config = (int) num(body, "circuit", 0);
                if (!ModList.get().isLoaded("gtceu")) {
                    throw new IllegalStateException("gtceu is not installed");
                }
                onClient(() -> {
                    ActionControl.requireInSight(x, y, z);  // within reach, as with opening its GUI
                    return new JsonObject();
                });
                var server = Minecraft.getInstance().getSingleplayerServer();
                var pos = new net.minecraft.core.BlockPos(x, y, z);
                return server.submit(() -> GtMachines.setCircuit(server.getLevel(Minecraft.getInstance().level.dimension()),
                        pos, config)).get(CLIENT_TIMEOUT_MS, TimeUnit.MILLISECONDS);
            });

            // Orchestrator and Referee only. The MCP server never forwards these.
            route(http, "/world/create", true, body -> {
                String world = str(body, "world");
                String seed = body.has("seed") ? body.get("seed").getAsString() : "";
                String difficulty = body.has("difficulty") ? body.get("difficulty").getAsString() : "peaceful";
                boolean devCheats = body.has("devCheats") && body.get("devCheats").getAsBoolean();
                boolean keepInventory = body.has("keepInventory") && body.get("keepInventory").getAsBoolean();
                return onClient(() -> WorldControl.create(world, seed, difficulty, devCheats, keepInventory));
            });
            route(http, "/dev/command", true, body -> {
                String command = str(body, "command");
                return onClient(() -> WorldControl.devCommand(command));
            });
            route(http, "/world/load", true, body -> {
                String world = str(body, "world");
                return onClient(() -> WorldControl.load(world));
            });
            route(http, "/hud", true, Hud::update);
            route(http, "/hud/log", true, Hud::log);
            route(http, "/game/pause", true, body -> onClient(WorldControl::pause));
            route(http, "/game/resume", true, body -> onClient(WorldControl::resume));
            // Waits on the server thread, so it must not run on the client thread.
            route(http, "/referee/snapshot", false, body -> RefereeProbe.snapshot());
            // What the base produced since the Referee's last read (RefereeLedger). Waits on the server thread too.
            route(http, "/referee/ledger", false, body -> RefereeLedger.read(num(body, "since", 0)));

            http.start();
            ArenaMod.LOG.info("Arena API listening on 127.0.0.1:{}", port);
        } catch (IOException e) {
            ArenaMod.LOG.error("Arena API failed to start on port {}", port, e);
        }
    }

    private static JsonObject ping() {
        Minecraft mc = Minecraft.getInstance();
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        o.addProperty("inWorld", mc.player != null);
        o.addProperty("baritone", baritoneLoaded());
        return o;
    }

    static boolean gtLoaded() {
        return ModList.get().isLoaded("gtceu");
    }

    static boolean baritoneLoaded() {
        return ModList.get().isLoaded("baritoe");
    }

    private static Supplier<JsonObject> requireMod(String modId, Supplier<JsonObject> task) {
        if (!ModList.get().isLoaded(modId)) {
            throw new IllegalStateException(modId + " is not installed");
        }
        return task;
    }

    /** Checked before BaritoneBridge is touched, so a missing Baritone is an error, not a class-loading crash. */
    private static Supplier<JsonObject> requireBaritone(Supplier<JsonObject> task) {
        if (!baritoneLoaded()) {
            throw new IllegalStateException("Baritone is not installed");
        }
        if (Minecraft.getInstance().player == null) {
            throw new IllegalStateException("not in a world");
        }
        return task;
    }

    /** Runs on the client thread and waits for the result. */
    static JsonObject onClient(Supplier<JsonObject> task) throws Exception {
        try {
            return Minecraft.getInstance().submit(task).get(CLIENT_TIMEOUT_MS, TimeUnit.MILLISECONDS);
        } catch (TimeoutException e) {
            throw new IllegalStateException("client thread did not answer in " + CLIENT_TIMEOUT_MS + " ms");
        } catch (java.util.concurrent.ExecutionException e) {
            throw e.getCause() instanceof Exception ex ? ex : e;
        }
    }

    private static void route(HttpServer http, String path, boolean post, Handler handler) {
        http.createContext(path, exchange -> {
            // createContext matches by prefix; keep routes exact.
            if (!exchange.getRequestURI().getPath().equals(path)) {
                send(exchange, 404, error("no such endpoint"));
                return;
            }
            String method = exchange.getRequestMethod();
            if (post != method.equals("POST") || !(method.equals("GET") || method.equals("POST"))) {
                send(exchange, 405, error((post ? "POST" : "GET") + " expected"));
                return;
            }
            long started = System.nanoTime();
            // Game time when the command arrived (read off-thread; exact to a tick is fine for display).
            var level = Minecraft.getInstance().level;
            long arrivedTick = level == null ? -1 : level.getGameTime();
            JsonObject body = new JsonObject();
            JsonObject result;
            int code = 200;
            try {
                body = post ? readBody(exchange) : readQuery(exchange);
                body.entrySet().removeIf(e -> e.getValue().isJsonNull());  // null is the same as not given
                try {
                    result = handler.handle(body);
                } catch (java.util.concurrent.ExecutionException e) {
                    // Handlers that submit to the client thread themselves get their errors wrapped.
                    throw e.getCause() instanceof Exception cause ? cause : e;
                }
            } catch (IllegalArgumentException | IllegalStateException e) {
                code = 400;
                result = error(e.getMessage());
            } catch (Exception e) {
                code = 500;
                result = error(e.getClass().getSimpleName() + ": " + e.getMessage());
                ArenaMod.LOG.warn("Arena API {} failed", path, e);
            }
            if (isPlayerEndpoint(path) && !path.equals("/respawn")) {
                try {
                    JsonObject seen = onClient(Alerts::current);
                    if (seen.has("alerts")) {
                        result.add("alerts", seen.get("alerts"));
                    }
                } catch (Exception e) {
                    result.addProperty("alertsError", String.valueOf(e.getMessage()));
                    ArenaMod.LOG.warn("alerts not read for {}", path, e);
                }
            }
            send(exchange, code, result);
            RunLog.record(method, path, body, result, code, (System.nanoTime() - started) / 1_000_000);
            if (!body.has("quiet")) {  // steps of a larger tool that shows itself as one line (pickup)
                Hud.action(path, body, result, code, arrivedTick);
            }
        });
    }

    /** Everything except orchestrator, referee, developer and health-check endpoints. */
    private static boolean isPlayerEndpoint(String path) {
        return !(path.equals("/ping") || path.startsWith("/world") || path.startsWith("/game")
                || path.startsWith("/referee") || path.startsWith("/dev") || path.startsWith("/hud"));
    }

    private static JsonObject readBody(HttpExchange exchange) throws IOException {
        try (InputStream in = exchange.getRequestBody()) {
            String text = new String(in.readAllBytes(), StandardCharsets.UTF_8).trim();
            if (text.isEmpty()) {
                return new JsonObject();
            }
            JsonElement parsed = JsonParser.parseString(text);
            if (!parsed.isJsonObject()) {
                throw new IllegalArgumentException("body must be a JSON object");
            }
            return parsed.getAsJsonObject();
        }
    }

    private static JsonObject readQuery(HttpExchange exchange) {
        JsonObject o = new JsonObject();
        String query = exchange.getRequestURI().getRawQuery();
        if (query == null) {
            return o;
        }
        for (String pair : query.split("&")) {
            int eq = pair.indexOf('=');
            if (eq > 0) {
                o.addProperty(URLDecoder.decode(pair.substring(0, eq), StandardCharsets.UTF_8),
                        URLDecoder.decode(pair.substring(eq + 1), StandardCharsets.UTF_8));
            }
        }
        return o;
    }

    private static void send(HttpExchange exchange, int code, JsonObject payload) throws IOException {
        byte[] bytes = GSON.toJson(payload).getBytes(StandardCharsets.UTF_8);
        exchange.getResponseHeaders().set("Content-Type", "application/json; charset=utf-8");
        exchange.sendResponseHeaders(code, bytes.length);
        try (OutputStream out = exchange.getResponseBody()) {
            out.write(bytes);
        }
    }

    static JsonObject error(String message) {
        JsonObject o = new JsonObject();
        o.addProperty("ok", false);
        o.addProperty("error", message);
        return o;
    }

    static String str(JsonObject body, String key) {
        if (!body.has(key) || body.get(key).isJsonNull()) {
            throw new IllegalArgumentException("missing '" + key + "'");
        }
        return body.get(key).getAsString();
    }

    static long num(JsonObject body, String key, long fallback) {
        if (!body.has(key)) {
            return fallback;
        }
        try {
            return body.get(key).getAsLong();
        } catch (NumberFormatException e) {
            throw new IllegalArgumentException("'" + key + "' must be a number");
        }
    }
}
