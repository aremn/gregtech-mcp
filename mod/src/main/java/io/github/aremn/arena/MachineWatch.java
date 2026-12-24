package io.github.aremn.arena;

import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.chunk.ChunkStatus;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.level.ExplosionEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * What a player sees and hears when something blows up: an explosion nearby, and whether it took one of its
 * GregTech machines with it (machines and boilers explode when overloaded, e.g. a higher voltage than they take,
 * whatever the pack's weather settings). Reported as a short-lived alert. Only registered when GregTech is present.
 */
final class MachineWatch {
    private MachineWatch() {
    }

    private static final int SCAN_CHUNKS = 6;
    private static final double HEAR_BLOCKS = 16;
    private static final long ALERT_MS = 120_000;
    private static final Map<Long, String> MACHINES = new HashMap<>();   // pos -> block id, loaded area only
    private static final Map<Long, String> CABLES = new HashMap<>();     // pos -> block id of cables and wires
    private static final Map<Long, Long> HOT_SAID = new HashMap<>();     // pos -> when "overheating" was last said
    private static final Map<Long, Integer> HEAT = new HashMap<>();      // pos -> cable temperature at the last scan
    private static final Deque<Object[]> RECENT = new ArrayDeque<>();     // {text, time}
    private static long tick;

    /** Every 5 s: which GregTech machines stand in the loaded chunks around the player. */
    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        Minecraft mc = Minecraft.getInstance();
        if (event.phase != TickEvent.Phase.END || mc.player == null || mc.level == null || tick++ % 100 != 0) {
            return;
        }
        Map<Long, String> seen = new HashMap<>();
        Map<Long, String> cables = new HashMap<>();
        Map<Long, Integer> heat = new HashMap<>();
        int pcx = mc.player.chunkPosition().x, pcz = mc.player.chunkPosition().z;
        for (int dx = -SCAN_CHUNKS; dx <= SCAN_CHUNKS; dx++) {
            for (int dz = -SCAN_CHUNKS; dz <= SCAN_CHUNKS; dz++) {
                var chunk = mc.level.getChunkSource().getChunk(pcx + dx, pcz + dz, ChunkStatus.FULL, false);
                if (chunk == null) {
                    continue;
                }
                for (BlockEntity be : chunk.getBlockEntities().values()) {
                    var id = BuiltInRegistries.BLOCK.getKey(be.getBlockState().getBlock());
                    if (id.getNamespace().equals("gtceu")) {
                        seen.put(be.getBlockPos().asLong(), id.toString());
                    }
                    if (be instanceof com.gregtechceu.gtceu.common.blockentity.CableBlockEntity cable) {
                        cables.put(be.getBlockPos().asLong(), id.toString());
                        heat.put(be.getBlockPos().asLong(), cable.getTemperature());
                        if (cable.getTemperature() >= 800) {
                            long now = System.currentTimeMillis();
                            Long said = HOT_SAID.get(be.getBlockPos().asLong());
                            if (said == null || now - said > 30_000) {
                                HOT_SAID.put(be.getBlockPos().asLong(), now);
                                add("CABLE OVERHEATING: " + id + " at " + where(be.getBlockPos()) + " is at "
                                        + cable.getTemperature() + " K (too much current or voltage for it; it burns at 3000 K)");
                            }
                        }
                    }
                }
            }
        }
        synchronized (MACHINES) {
            MACHINES.clear();
            MACHINES.putAll(seen);
        }
        // A cable that burned is fire or air now; one whose insulation melted is a bare wire (no event for either).
        for (var e : CABLES.entrySet()) {
            BlockPos at = BlockPos.of(e.getKey());
            String wire = cables.get(e.getKey());  // a bare wire is a CableBlockEntity too
            if (wire != null) {
                if (e.getValue().endsWith("_cable") && wire.endsWith("_wire")) {
                    add("CABLE INSULATION MELTED: " + e.getValue() + " at " + where(at) + " is a bare wire now (overheated)");
                }
                continue;
            }
            if (!mc.level.isLoaded(at)) {
                continue;
            }
            var now = mc.level.getBlockState(at);
            // Air alone is also a cable the player broke: only a cable that was hot counts as burned then.
            if (now.is(net.minecraft.tags.BlockTags.FIRE) || (now.isAir() && HEAT.getOrDefault(e.getKey(), 293) >= 1000)) {
                add("CABLE BURNED: " + e.getValue() + " at " + where(at) + " (too much current or voltage for it)");
            }
        }
        CABLES.clear();
        CABLES.putAll(cables);
        HEAT.clear();
        HEAT.putAll(heat);
    }

    private static String where(BlockPos p) {
        return p.getX() + " " + p.getY() + " " + p.getZ();
    }

    private static void add(String text) {
        synchronized (RECENT) {
            RECENT.addLast(new Object[]{text, System.currentTimeMillis()});
        }
        ArenaMod.LOG.info("alert: {}", text);
    }

    /** Server side: an explosion starts. Machines have already removed themselves by then, hence the cache. */
    @SubscribeEvent
    public static void onExplosion(ExplosionEvent.Start event) {
        var player = Minecraft.getInstance().player;
        if (player == null || event.getLevel().isClientSide()) {
            return;
        }
        var c = event.getExplosion().getPosition();
        BlockPos at = BlockPos.containing(c);
        String machine = null;
        synchronized (MACHINES) {
            for (int dx = -1; dx <= 1 && machine == null; dx++) {
                for (int dy = -1; dy <= 1 && machine == null; dy++) {
                    for (int dz = -1; dz <= 1 && machine == null; dz++) {
                        machine = MACHINES.remove(at.offset(dx, dy, dz).asLong());
                    }
                }
            }
        }
        String where = at.getX() + " " + at.getY() + " " + at.getZ();
        String text;
        if (machine != null) {
            text = "MACHINE EXPLODED: " + machine + " at " + where;
        } else if (player.position().distanceTo(c) <= HEAR_BLOCKS) {
            text = "EXPLOSION NEARBY at " + where;
        } else {
            return;
        }
        synchronized (RECENT) {
            RECENT.addLast(new Object[]{text, System.currentTimeMillis()});
        }
        ArenaMod.LOG.info("alert: {}", text);
    }

    /** Alerts still fresh (two minutes), oldest first. */
    static List<String> recent() {
        long now = System.currentTimeMillis();
        synchronized (RECENT) {
            RECENT.removeIf(e -> now - (long) e[1] > ALERT_MS);
            return RECENT.stream().map(e -> (String) e[0]).toList();
        }
    }
}
