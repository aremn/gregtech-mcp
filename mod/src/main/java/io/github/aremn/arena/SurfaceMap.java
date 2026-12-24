package io.github.aremn.arena;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import it.unimi.dsi.fastutil.longs.Long2ByteOpenHashMap;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.BlockPos;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.chunk.ChunkStatus;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.storage.LevelResource;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.level.LevelEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;

import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.Map;

/**
 * The surface view of the world map (Xaero's map in its normal mode, not the cave mode): only chunks the client has
 * loaded around the player, i.e. land it has been close enough to see. Each 4x4-block cell keeps the kind of its top
 * block. Rendered as a text grid, north up.
 */
final class SurfaceMap {
    private SurfaceMap() {
    }

    // cell kinds
    private static final byte WATER = 1, LAVA = 2, SAND = 3, GRASS = 4, TREES = 5, SNOW = 6, STONE = 7, HIGH = 8,
            OTHER = 9;
    private static final char[] GLYPH = {' ', '~', '!', '.', ',', 'T', '*', 'o', '^', '#'};

    private static final Map<String, Long2ByteOpenHashMap> CELLS = new HashMap<>();
    private static final Map<String, it.unimi.dsi.fastutil.longs.LongOpenHashSet> DONE_CHUNKS = new HashMap<>();
    private static Path world;
    private static long tick;
    private static volatile boolean dirty;

    private static long key(int a, int b) {
        return ((long) a << 32) | (b & 0xffffffffL);
    }

    private static Path file(net.minecraft.server.MinecraftServer server) {
        return server.getWorldPath(LevelResource.ROOT).resolve("arena_surface_map.bin");
    }

    private static synchronized void ensureWorld() {
        var server = Minecraft.getInstance().getSingleplayerServer();
        if (server == null) {
            return;
        }
        Path current = server.getWorldPath(LevelResource.ROOT);  // two worlds may have the same name
        if (current.equals(world)) {
            return;
        }
        world = current;
        CELLS.clear();
        DONE_CHUNKS.clear();
        Path f = file(server);
        if (!Files.exists(f)) {
            return;
        }
        try (DataInputStream in = new DataInputStream(new java.io.BufferedInputStream(Files.newInputStream(f)))) {
            int dims = in.readInt();
            for (int d = 0; d < dims; d++) {
                String dim = in.readUTF();
                int n = in.readInt();
                Long2ByteOpenHashMap m = CELLS.computeIfAbsent(dim, k -> new Long2ByteOpenHashMap());
                for (int i = 0; i < n; i++) {
                    m.put(in.readLong(), in.readByte());
                }
            }
        } catch (Exception e) {
            ArenaMod.LOG.warn("surface map unreadable, starting empty", e);
        }
    }

    private static synchronized void save(net.minecraft.server.MinecraftServer server) {
        if (!server.getWorldPath(LevelResource.ROOT).equals(world)) {
            return;  // nothing was recorded in this world yet, the cells are those of the last one
        }
        Path f = file(server);
        try (DataOutputStream out = new DataOutputStream(new java.io.BufferedOutputStream(
                Files.newOutputStream(f.resolveSibling("arena_surface_map.bin.tmp"))))) {
            out.writeInt(CELLS.size());
            for (var e : CELLS.entrySet()) {
                out.writeUTF(e.getKey());
                out.writeInt(e.getValue().size());
                for (var c : e.getValue().long2ByteEntrySet()) {
                    out.writeLong(c.getLongKey());
                    out.writeByte(c.getByteValue());
                }
            }
        } catch (Exception e) {
            ArenaMod.LOG.warn("could not save the surface map", e);
            return;
        }
        try {
            Files.move(f.resolveSibling("arena_surface_map.bin.tmp"), f, java.nio.file.StandardCopyOption.REPLACE_EXISTING);
            dirty = false;
        } catch (Exception e) {
            ArenaMod.LOG.warn("could not save the surface map", e);
        }
    }

    /** The game saves its world every 5 minutes and when it is left; the map is saved with it. */
    @SubscribeEvent
    public static void onWorldSave(LevelEvent.Save event) {
        if (dirty && event.getLevel() instanceof net.minecraft.server.level.ServerLevel level
                && level.dimension() == net.minecraft.world.level.Level.OVERWORLD) {
            save(level.getServer());
        }
    }

    /** Twice a second: record up to 16 newly loaded chunks around the player. */
    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = mc.player;
        if (event.phase != TickEvent.Phase.END || p == null || mc.level == null || mc.isPaused() || tick++ % 10 != 0) {
            return;
        }
        if (mc.level.dimensionType().hasCeiling()) {
            return;  // the Nether has no surface to map
        }
        ensureWorld();
        String dim = mc.level.dimension().location().toString();
        var done = DONE_CHUNKS.computeIfAbsent(dim, k -> new it.unimi.dsi.fastutil.longs.LongOpenHashSet());
        int view = Math.min(mc.options.getEffectiveRenderDistance(), 12);
        int pcx = p.chunkPosition().x, pcz = p.chunkPosition().z, recorded = 0;
        for (int r = 0; r <= view && recorded < 16; r++) {
            for (int dx = -r; dx <= r && recorded < 16; dx++) {
                for (int dz = -r; dz <= r && recorded < 16; dz++) {
                    if (Math.max(Math.abs(dx), Math.abs(dz)) != r || done.contains(key(pcx + dx, pcz + dz))) {
                        continue;
                    }
                    var chunk = mc.level.getChunkSource().getChunk(pcx + dx, pcz + dz, ChunkStatus.FULL, false);
                    if (chunk != null && !chunk.isEmpty()) {
                        LevelChunk lc = chunk;
                        record(dim, lc);
                        done.add(key(pcx + dx, pcz + dz));
                        recorded++;
                    }
                }
            }
        }
        if (recorded > 0) {
            dirty = true;
        }
    }

    private static synchronized void record(String dim, LevelChunk chunk) {
        Long2ByteOpenHashMap m = CELLS.computeIfAbsent(dim, k -> new Long2ByteOpenHashMap());
        int bx = chunk.getPos().getMinBlockX(), bz = chunk.getPos().getMinBlockZ();
        for (int cx = 0; cx < 4; cx++) {
            for (int cz = 0; cz < 4; cz++) {
                int x = bx + cx * 4 + 2, z = bz + cz * 4 + 2;
                // a chunk gives the y of the top block itself, unlike Level.getHeight, which is one higher
                int top = chunk.getHeight(Heightmap.Types.MOTION_BLOCKING, x & 15, z & 15);
                BlockPos pos = new BlockPos(x, top, z);
                m.put(key(x >> 2, z >> 2), kind(chunk, pos, top));
            }
        }
    }

    private static byte kind(LevelChunk chunk, BlockPos pos, int top) {
        BlockState s = chunk.getBlockState(pos);
        if (s.getFluidState().is(FluidTags.WATER)) {
            return WATER;
        }
        if (s.getFluidState().is(FluidTags.LAVA)) {
            return LAVA;
        }
        if (s.is(BlockTags.LEAVES) || s.is(BlockTags.LOGS)) {
            return TREES;
        }
        if (s.is(BlockTags.SAND) || s.is(Blocks.GRAVEL) || s.is(Blocks.CLAY)) {
            return SAND;
        }
        if (s.is(BlockTags.SNOW) || s.is(BlockTags.ICE) || s.is(Blocks.SNOW_BLOCK) || s.is(Blocks.POWDER_SNOW)) {
            return SNOW;
        }
        if (s.is(BlockTags.DIRT) || s.is(Blocks.GRASS_BLOCK) || s.is(Blocks.MUD)) {
            return GRASS;
        }
        if (s.is(BlockTags.BASE_STONE_OVERWORLD) || s.is(BlockTags.TERRACOTTA)) {
            return top >= 100 ? HIGH : STONE;
        }
        return OTHER;
    }

    /** radius in blocks (32-256); the grid is at most 64x64 cells. */
    static JsonObject render(int radius) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = mc.player;
        if (p == null || mc.level == null) {
            throw new IllegalStateException("not in a world");
        }
        if (mc.level.dimensionType().hasCeiling()) {
            throw new IllegalStateException("this dimension has a roof: the map has no surface view here");
        }
        ensureWorld();
        int r = Math.max(32, Math.min(radius, 256));
        int cellBlocks = Math.max(4, (int) Math.ceil(r * 2 / 64.0 / 4) * 4);  // multiple of 4 blocks
        int n = r * 2 / cellBlocks;
        int px = p.getBlockX(), pz = p.getBlockZ();
        int x0 = px - r, z0 = pz - r;
        String dim = mc.level.dimension().location().toString();
        Long2ByteOpenHashMap m;
        synchronized (SurfaceMap.class) {
            m = CELLS.getOrDefault(dim, new Long2ByteOpenHashMap());
        }
        char[][] grid = new char[n][n];
        for (int row = 0; row < n; row++) {
            for (int col = 0; col < n; col++) {
                // the most common kind among the 4x4-block samples in this cell
                int[] counts = new int[GLYPH.length];
                for (int sx = 0; sx < cellBlocks; sx += 4) {
                    for (int sz = 0; sz < cellBlocks; sz += 4) {
                        int wx = x0 + col * cellBlocks + sx, wz = z0 + row * cellBlocks + sz;
                        counts[m.getOrDefault(key(wx >> 2, wz >> 2), (byte) 0)]++;
                    }
                }
                int best = 0;
                for (int k = 1; k < counts.length; k++) {
                    if (counts[k] > 0 && (best == 0 || counts[k] > counts[best])) {
                        best = k;
                    }
                }
                grid[row][col] = GLYPH[best];
            }
        }
        // marks on top
        JsonArray legendMarks = new JsonArray();
        put(grid, n, x0, z0, cellBlocks, px, pz, '@');
        for (var e : Teleports.namedMarks(dim).entrySet()) {
            char c = Character.toUpperCase(e.getKey().charAt(0));
            if (put(grid, n, x0, z0, cellBlocks, e.getValue()[0], e.getValue()[1], c)) {
                legendMarks.add(c + " = mark " + e.getKey());
            }
        }
        if (ArenaServer.gtLoaded()) {
            for (int[] v : GtVeins.centres(radius)) {
                put(grid, n, x0, z0, cellBlocks, v[0], v[1], 'V');
            }
        }
        JsonArray rows = new JsonArray();
        for (char[] row : grid) {
            rows.add(new String(row));
        }
        JsonObject o = new JsonObject();
        o.addProperty("ok", true);
        o.addProperty("view", "surface, north up");
        o.addProperty("topLeft", x0 + " " + z0);
        o.addProperty("cellBlocks", cellBlocks);
        o.add("rows", rows);
        o.addProperty("legend", "@ you, ~ water, ! lava, . sand/gravel/clay, , grass/dirt, T trees, * snow/ice,"
                + " o stone, ^ stone above y100, # other (buildings, plants...), V ore vein on your map, blank = not seen");
        if (!legendMarks.isEmpty()) {
            o.add("marks", legendMarks);
        }
        return o;
    }

    private static boolean put(char[][] grid, int n, int x0, int z0, int cell, int x, int z, char c) {
        int col = Math.floorDiv(x - x0, cell), row = Math.floorDiv(z - z0, cell);
        if (row < 0 || col < 0 || row >= n || col >= n) {
            return false;
        }
        grid[row][col] = c;
        return true;
    }
}
