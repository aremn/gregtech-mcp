package io.github.aremn.arena;

import com.google.gson.Gson;
import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.storage.LevelResource;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

/**
 * The travel the pack's author allows ("/sethome", "/back", "abuse minimap teleport"), limited to the player's own
 * marks so exploring still has to be done on foot: named marks (like map waypoints; "home" is one), the last death
 * point, the world spawn, any place the player
 * has stood on, and the ore veins on its map (landing on the surface above). Arbitrary coordinates are refused. Each
 * teleport is logged for the Referee, which accepts them only under the "pack" rules. Also the item deletion EMI
 * offers (a trash slot). The marks live in the world folder so they survive a client restart.
 */
final class Teleports {
    private Teleports() {
    }

    private static final Gson GSON = new Gson();
    private static final ExecutorService WRITER = Executors.newSingleThreadExecutor(r -> {
        Thread t = new Thread(r, "arena-marks");
        t.setDaemon(true);
        return t;
    });

    /** Persisted marks of the world that is open. */
    private static final class Marks {
        java.util.Map<String, NamedMark> named = new java.util.LinkedHashMap<>();  // waypoints the player set
        double[] death;
        String deathDim;
        Set<String> visited = new HashSet<>();   // "dim|x>>2|y>>2|z>>2" of places stood on
        List<JsonObject> log = new ArrayList<>(); // teleports and deletions, numbered
        int seq;
    }

    private static final class NamedMark {
        String dim;
        double x, y, z;
    }

    private static final int MAX_NAMED = 50;

    private static Marks marks;
    private static Path marksFor;
    private static long tick;
    private static boolean dirty;
    private static boolean wasDead;

    private static Path file() {
        var server = Minecraft.getInstance().getSingleplayerServer();
        return server == null ? null : server.getWorldPath(LevelResource.ROOT).resolve("arena_marks.json");
    }

    private static synchronized Marks marks() {
        var server = Minecraft.getInstance().getSingleplayerServer();
        if (server == null) {
            throw new IllegalStateException("not in a world");
        }
        Path world = server.getWorldPath(LevelResource.ROOT);  // two worlds may have the same name
        if (marks == null || !world.equals(marksFor)) {
            marks = new Marks();
            marksFor = world;
            try {
                Path f = file();
                if (f != null && Files.exists(f)) {
                    String text = Files.readString(f, StandardCharsets.UTF_8);
                    Marks m = GSON.fromJson(text, Marks.class);
                    if (m != null) {
                        if (m.named == null) {
                            m.named = new java.util.LinkedHashMap<>();
                        }
                        // Worlds from before named marks kept a single home.
                        JsonObject raw = GSON.fromJson(text, JsonObject.class);
                        if (raw.has("home") && raw.get("home").isJsonArray() && !m.named.containsKey("home")) {
                            var h = raw.getAsJsonArray("home");
                            NamedMark nm = new NamedMark();
                            nm.dim = raw.has("homeDim") ? raw.get("homeDim").getAsString() : "minecraft:overworld";
                            nm.x = h.get(0).getAsDouble();
                            nm.y = h.get(1).getAsDouble();
                            nm.z = h.get(2).getAsDouble();
                            m.named.put("home", nm);
                        }
                        if (m.visited == null) {
                            m.visited = new HashSet<>();
                        }
                        if (m.log == null) {
                            m.log = new ArrayList<>();
                        }
                        marks = m;
                    }
                }
            } catch (Exception e) {
                ArenaMod.LOG.warn("arena marks unreadable, starting empty", e);
            }
        }
        return marks;
    }

    private static synchronized void save() {
        Path f = file();
        if (f == null || marks == null || !f.getParent().equals(marksFor)) {  // the marks of the world left before
            return;
        }
        String json = GSON.toJson(marks);
        dirty = false;
        WRITER.execute(() -> {
            try {
                Path tmp = f.resolveSibling("arena_marks.json.tmp");
                Files.writeString(tmp, json, StandardCharsets.UTF_8);
                Files.move(tmp, f, java.nio.file.StandardCopyOption.REPLACE_EXISTING);
            } catch (Exception e) {
                ArenaMod.LOG.warn("could not save arena marks", e);
            }
        });
    }

    /** The free cell above what the player stands on: on a slab or a path the feet are inside the block's own cell. */
    private static double feetY(LocalPlayer p) {
        return p.onGround() ? Math.ceil(p.getY()) : Math.floor(p.getY());
    }

    private static String cell(String dim, double x, double y, double z) {
        return dim + "|" + (((int) Math.floor(x)) >> 2) + "|" + (((int) Math.floor(y)) >> 2) + "|"
                + (((int) Math.floor(z)) >> 2);
    }

    /**
     * Every second: the place the player stands on becomes a visited mark; a death becomes the death mark. Marks are
     * read and written under this class's lock, because HTTP threads save them too.
     */
    @SubscribeEvent
    public static synchronized void onClientTick(TickEvent.ClientTickEvent event) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = mc.player;
        if (event.phase != TickEvent.Phase.END || p == null || mc.level == null || mc.getSingleplayerServer() == null
                || mc.isPaused()) {
            return;
        }
        boolean dead = p.isDeadOrDying();
        String dim = mc.level.dimension().location().toString();
        if (dead && !wasDead) {
            Marks m = marks();
            m.death = new double[]{Math.floor(p.getX()), feetY(p), Math.floor(p.getZ())};
            m.deathDim = dim;
            dirty = true;
        }
        wasDead = dead;
        if (dead || tick++ % 20 != 0) {
            return;
        }
        if (p.onGround() && !p.isInWater() && !p.isInLava()) {
            if (marks().visited.add(cell(dim, p.getX(), p.getY(), p.getZ()))) {
                dirty = true;
            }
        }
        if (dirty && (tick - 1) % 1200 == 0) {  // tick was already advanced past the multiple of 20
            save();
        }
    }

    /** A named waypoint where the player stands (like /sethome for "home"), or removes one. */
    static JsonObject setMark(String name, boolean remove) {
        return onClient(() -> changeMark(name, remove));
    }

    private static synchronized JsonObject changeMark(String name, boolean remove) {
        LocalPlayer p = requirePlayer();
        String key = name == null ? "" : name.strip().toLowerCase(java.util.Locale.ROOT);
        if (key.isEmpty() || key.length() > 32 || java.util.Set.of("death", "spawn", "visited", "vein").contains(key)) {
            throw new IllegalArgumentException("a mark needs a name of up to 32 characters (not death, spawn, visited, vein)");
        }
        Marks m = marks();
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        if (remove) {
            if (m.named.remove(key) == null) {
                throw new IllegalArgumentException("no mark named " + key);
            }
            o.addProperty("removed", key);
        } else {
            if (!p.onGround()) {
                throw new IllegalStateException("stand on the ground to set a mark");
            }
            if (!m.named.containsKey(key) && m.named.size() >= MAX_NAMED) {
                throw new IllegalStateException("already " + MAX_NAMED + " marks: remove one first");
            }
            NamedMark nm = new NamedMark();
            nm.dim = p.level().dimension().location().toString();
            nm.x = Math.floor(p.getX());
            nm.y = feetY(p);
            nm.z = Math.floor(p.getZ());
            m.named.put(key, nm);
            o.addProperty("mark", key + ": " + (int) nm.x + " " + (int) nm.y + " " + (int) nm.z + " (" + nm.dim + ")");
        }
        save();
        return o;
    }

    /** Named marks in a dimension, as name -> {x, z}, for the map. */
    static synchronized java.util.Map<String, int[]> namedMarks(String dim) {
        java.util.Map<String, int[]> out = new java.util.LinkedHashMap<>();
        try {
            marks().named.forEach((k, v) -> {
                if (v.dim.equals(dim)) {
                    out.put(k, new int[]{(int) v.x, (int) v.z});
                }
            });
        } catch (IllegalStateException e) {
            // not in a world
        }
        return out;
    }

    static JsonObject listMarks() {
        return onClient(Teleports::describeMarks);
    }

    private static synchronized JsonObject describeMarks() {
        Marks m = marks();
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        JsonObject named = new JsonObject();
        m.named.forEach((k, v) -> named.addProperty(k, (int) v.x + " " + (int) v.y + " " + (int) v.z + " (" + v.dim + ")"));
        o.add("marks", named);
        if (m.death != null) {
            o.addProperty("death", (int) m.death[0] + " " + (int) m.death[1] + " " + (int) m.death[2] + " (" + m.deathDim + ")");
        }
        return o;
    }

    private record Target(String dim, double x, double y, double z, boolean surface, String what) {
    }

    /** to = a mark's name | death | spawn | visited (x y z) | vein (x z). Resolved on the client, run on the server. */
    /**
     * What would hurt at once on arriving: lava, fire or a damaging block in the spot or right under it, or a fall of
     * 10 blocks or more. A player looks before jumping; a teleport cannot, so it checks for them (short-24h-1-6 died
     * teleporting onto a mark that lava had flowed over, and twice onto an open shaft before the floor check).
     */
    static String landingDanger(ServerLevel level, BlockPos feet) {
        for (BlockPos p : new BlockPos[]{feet, feet.above(), feet.below()}) {
            if (level.getFluidState(p).is(net.minecraft.tags.FluidTags.LAVA)) {
                return "lava at " + p.getX() + " " + p.getY() + " " + p.getZ();
            }
            var st = level.getBlockState(p);
            boolean hurts = st.is(net.minecraft.tags.BlockTags.FIRE)
                    || st.is(net.minecraft.world.level.block.Blocks.MAGMA_BLOCK)
                    || st.is(net.minecraft.world.level.block.Blocks.CACTUS)
                    || st.is(net.minecraft.world.level.block.Blocks.SWEET_BERRY_BUSH)
                    || st.is(net.minecraft.world.level.block.Blocks.WITHER_ROSE)
                    || st.is(net.minecraft.world.level.block.Blocks.POWDER_SNOW)
                    || (st.is(net.minecraft.tags.BlockTags.CAMPFIRES)
                        && st.getValue(net.minecraft.world.level.block.CampfireBlock.LIT));
            if (hurts) {
                return st.getBlock().getName().getString().toLowerCase(java.util.Locale.ROOT) + " at "
                        + p.getX() + " " + p.getY() + " " + p.getZ();
            }
        }
        for (int d = 1; d <= 10; d++) {
            BlockPos below = feet.below(d);
            if (below.getY() < level.getMinBuildHeight()) {
                return "nothing below (the bottom of the world)";
            }
            if (level.getFluidState(below).is(net.minecraft.tags.FluidTags.LAVA)) {
                return "lava " + d + " blocks below";
            }
            if (!level.getBlockState(below).getCollisionShape(level, below).isEmpty() || !level.getFluidState(below).isEmpty()) {
                return null;
            }
        }
        return "a drop of 10 blocks or more below";
    }

    private static synchronized Target resolve(String to, Integer x, Integer y, Integer z) {
        LocalPlayer p = requirePlayer();
        if (p.isDeadOrDying()) {
            throw new IllegalStateException("you are dead: respawn first");
        }
        Marks m = marks();
        String dim = p.level().dimension().location().toString();
        switch (to == null ? "" : to.toLowerCase(java.util.Locale.ROOT)) {
            case "death" -> {
                if (m.death == null) {
                    throw new IllegalStateException("you have not died in this world");
                }
                return new Target(m.deathDim, m.death[0], m.death[1], m.death[2], false, "death point");
            }
            case "spawn" -> {
                return new Target(Level.OVERWORLD.location().toString(), 0, 0, 0, true, "world spawn");
            }
            case "visited" -> {
                if (x == null || y == null || z == null) {
                    throw new IllegalArgumentException("visited needs x, y and z");
                }
                for (int dx = -1; dx <= 1; dx++) {
                    for (int dy = -1; dy <= 1; dy++) {
                        for (int dz = -1; dz <= 1; dz++) {
                            if (m.visited.contains(cell(dim, x + dx * 4, y + dy * 4, z + dz * 4))) {
                                return new Target(dim, x, y, z, false, "visited place");
                            }
                        }
                    }
                }
                throw new IllegalArgumentException("you have never stood near " + x + " " + y + " " + z
                        + " in this dimension; only places you have been to are allowed");
            }
            case "vein" -> {
                if (x == null || z == null) {
                    throw new IllegalArgumentException("vein needs the x and z of a vein centre from ore_map");
                }
                if (p.level().dimensionType().hasCeiling()) {
                    throw new IllegalArgumentException("vein teleport lands on the surface; this dimension has a roof");
                }
                if (!ArenaServer.gtLoaded() || !GtVeins.known(x, z)) {
                    throw new IllegalArgumentException("no vein on your map is centred near " + x + " " + z);
                }
                return new Target(dim, x, 0, z, true, "vein marker");
            }
            default -> {
                NamedMark nm = m.named.get(to == null ? "" : to.strip().toLowerCase(java.util.Locale.ROOT));
                if (nm == null) {
                    throw new IllegalArgumentException("to must be one of your marks " + m.named.keySet()
                            + ", death, spawn, visited (with x y z) or vein (with x z)");
                }
                return new Target(nm.dim, nm.x, nm.y, nm.z, false, "mark " + to.strip().toLowerCase(java.util.Locale.ROOT));
            }
        }
    }

    static JsonObject teleport(String to, Integer x, Integer y, Integer z) {
        Target t = onClient(() -> resolve(to, x, y, z));

        var server = Minecraft.getInstance().getSingleplayerServer();
        JsonObject done = onServer(server, 20, "teleport", () -> {
            ServerPlayer sp = server.getPlayerList().getPlayers().get(0);
            ServerLevel level = server.getLevel(ResourceKey.create(Registries.DIMENSION, new ResourceLocation(t.dim())));
            if (level == null) {
                throw new IllegalStateException("dimension " + t.dim() + " is not available");
            }
            double tx = t.x(), ty = t.y(), tz = t.z();
            if (t.what().equals("world spawn")) {
                BlockPos s = level.getSharedSpawnPos();
                tx = s.getX();
                tz = s.getZ();
            }
            if (t.surface()) {
                level.getChunk(((int) tx) >> 4, ((int) tz) >> 4);  // load or generate it first
                ty = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, (int) tx, (int) tz);
            }
            if (!t.surface()) {
                // A mark remembers a place, not what happened to it since: short-24h-1 dug a shaft under a spot
                // it had stood on, teleported there twice and fell to its death both times.
                level.getChunk(((int) tx) >> 4, ((int) tz) >> 4);
                BlockPos feet = BlockPos.containing(tx, ty, tz);
                if (!level.getBlockState(feet).getCollisionShape(level, feet).isEmpty()
                        || !level.getBlockState(feet.above()).getCollisionShape(level, feet.above()).isEmpty()) {
                    throw new IllegalStateException("that spot is filled with blocks now: pick another mark");
                }
                boolean floor = false;
                for (int d = 1; d <= 3 && !floor; d++) {
                    BlockPos below = feet.below(d);
                    floor = !level.getBlockState(below).getCollisionShape(level, below).isEmpty()
                            || !level.getFluidState(below).isEmpty();
                }
                if (!floor) {
                    throw new IllegalStateException("no floor under " + feet.getX() + " " + feet.getY() + " "
                            + feet.getZ() + " any more (a hole or shaft below): pick another mark");
                }
            }
            String danger = landingDanger(level, BlockPos.containing(tx, ty, tz));
            if (danger != null) {
                throw new IllegalStateException("not safe to land at " + (int) tx + " " + (int) ty + " " + (int) tz
                        + ": " + danger + ". Pick another mark, or stand somewhere safe and set_mark the same "
                        + "name again to move it there");
            }
            String from = (int) Math.floor(sp.getX()) + " " + (int) Math.floor(sp.getY()) + " "
                    + (int) Math.floor(sp.getZ()) + " (" + sp.level().dimension().location() + ")";
            sp.teleportTo(level, tx + 0.5, ty, tz + 0.5, sp.getYRot(), sp.getXRot());
            sp.fallDistance = 0;
            JsonObject o = new JsonObject();
            o.addProperty("ok", true);
            o.addProperty("to", t.what());
            o.addProperty("pos", (int) tx + " " + (int) ty + " " + (int) tz + " (" + t.dim() + ")");
            o.addProperty("from", from);
            record("teleport", t.what() + ": " + from + " -> " + o.get("pos").getAsString());
            return o;
        });
        if (ArenaServer.baritoneLoaded()) {
            onClient(BaritoneBridge::stop);  // a path planned before the jump is meaningless after it
        }
        return done;
    }

    /** EMI's trash slot: deletes `count` items (all when null) from an inventory slot, as numbered by `state`. */
    static JsonObject trash(int slot, Integer count) {
        var server = Minecraft.getInstance().getSingleplayerServer();
        if (server == null) {
            throw new IllegalStateException("not in a world");
        }
        return onServer(server, 10, "delete", () -> {
            ServerPlayer sp = server.getPlayerList().getPlayers().get(0);
            var inv = sp.getInventory();
            if (slot < 0 || slot >= inv.getContainerSize()) {
                throw new IllegalArgumentException("slot must be 0-" + (inv.getContainerSize() - 1));
            }
            var stack = inv.getItem(slot);
            if (stack.isEmpty()) {
                throw new IllegalArgumentException("slot " + slot + " is empty");
            }
            if (count != null && count < 1) {
                throw new IllegalArgumentException("count must be at least 1");
            }
            int n = count == null ? stack.getCount() : Math.min(count, stack.getCount());
            String id = net.minecraft.core.registries.BuiltInRegistries.ITEM.getKey(stack.getItem()).toString();
            stack.shrink(n);
            inv.setChanged();
            JsonObject o = new JsonObject();
            o.addProperty("ok", true);
            o.addProperty("deleted", n + "x " + id);
            o.addProperty("left", stack.getCount());
            record("trash", o.get("deleted").getAsString());
            return o;
        });
    }

    /**
     * Runs a change on the server thread. The task records itself, so the Referee sees also one that ends after the
     * caller stopped waiting; one that has not started by then never runs, because the Player will send it again.
     */
    private static JsonObject onServer(net.minecraft.server.MinecraftServer server, int seconds, String what,
                                       java.util.function.Supplier<JsonObject> task) {
        var pending = server.submit(task);
        try {
            return pending.get(seconds, TimeUnit.SECONDS);
        } catch (java.util.concurrent.ExecutionException e) {
            throw new IllegalStateException(e.getCause().getMessage(), e.getCause());
        } catch (Exception e) {
            pending.cancel(false);
            throw new IllegalStateException(what + " failed: " + e);
        }
    }

    private static synchronized void record(String type, String detail) {
        Marks m = marks();
        JsonObject e = new JsonObject();
        e.addProperty("n", ++m.seq);
        e.addProperty("type", type);
        e.addProperty("detail", detail);
        m.log.add(e);
        save();
    }

    /** For the Referee snapshot: every teleport and deletion so far, numbered. */
    static synchronized JsonArray log() {
        JsonArray a = new JsonArray();
        try {
            marks().log.forEach(a::add);
        } catch (IllegalStateException e) {
            // not in a world
        }
        return a;
    }

    static boolean keepInventory() {
        var server = Minecraft.getInstance().getSingleplayerServer();
        return server != null && server.getGameRules().getBoolean(GameRules.RULE_KEEPINVENTORY);
    }

    private static LocalPlayer requirePlayer() {
        LocalPlayer p = Minecraft.getInstance().player;
        if (p == null) {
            throw new IllegalStateException("not in a world");
        }
        return p;
    }

    private static <T> T onClient(java.util.function.Supplier<T> task) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.isSameThread()) {
            return task.get();
        }
        try {
            return mc.submit(task::get).get(10, TimeUnit.SECONDS);
        } catch (java.util.concurrent.ExecutionException e) {
            Throwable c = e.getCause();
            if (c instanceof RuntimeException r) {
                throw r;
            }
            throw new IllegalStateException(c.getMessage(), c);
        } catch (Exception e) {
            throw new IllegalStateException("client did not answer: " + e);
        }
    }
}
