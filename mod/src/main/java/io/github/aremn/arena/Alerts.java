package io.github.aremn.arena;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;

/**
 * What a player notices without looking for it: the death screen, air bubbles running out, hearts
 * running low, being on fire. Attached to every Player tool result so danger is never missed.
 */
final class Alerts {
    private Alerts() {
    }

    /** The death screen names the cause ("fell from a high place"); it arrives as a chat message at death. */
    private static volatile String deathCause;
    private static volatile long deathCauseAt;

    @net.minecraftforge.eventbus.api.SubscribeEvent
    public static void onChat(net.minecraftforge.client.event.ClientChatReceivedEvent event) {
        LocalPlayer p = Minecraft.getInstance().player;
        if (p != null && event.isSystem()) {
            String text = event.getMessage().getString();
            String name = p.getGameProfile().getName();
            if (text.startsWith(name + " ")) {
                deathCause = text.substring(name.length() + 1);
                deathCauseAt = System.currentTimeMillis();
            }
        }
    }

    /**
     * For the developer, not the Player: the last 15 s of movement, written to the game log at death. pair-10h-2-b
     * died three times "fell from a high place" on Baritone routes that never killed anyone on replay.
     */
    private static final java.util.ArrayDeque<String> TRAIL = new java.util.ArrayDeque<>();
    private static boolean wasDead;
    private static long tick;

    @net.minecraftforge.eventbus.api.SubscribeEvent
    public static void onClientTick(net.minecraftforge.event.TickEvent.ClientTickEvent event) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer p = mc.player;
        if (event.phase != net.minecraftforge.event.TickEvent.Phase.END || p == null || mc.level == null
                || mc.isPaused()) {
            return;
        }
        boolean dead = p.isDeadOrDying();
        if (dead && !wasDead) {
            ArenaMod.LOG.info("death trail (last 15 s, every 5 ticks; x y z onGround fallDistance health below):\n{}",
                    String.join("\n", TRAIL));
            TRAIL.clear();
        }
        wasDead = dead;
        if (dead || tick++ % 5 != 0) {
            return;
        }
        var below = p.blockPosition().below();
        TRAIL.addLast(String.format(java.util.Locale.ROOT, "%.2f %.2f %.2f %s %.1f %.0f %s", p.getX(), p.getY(),
                p.getZ(), p.onGround(), p.fallDistance, p.getHealth(),
                net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(mc.level.getBlockState(below).getBlock())));
        if (TRAIL.size() > 60) {
            TRAIL.removeFirst();
        }
    }

    /**
     * Lava within 2 blocks, which a player sees glowing next to them: the nearest cells (up to 3), each as "1 east
     * (x y z), level with your feet". pair-10h-1-a walked into lava it had no way to notice; short-24h-1-7 opened a
     * block next to a lava source that the alert, naming only the nearest cell, had not mentioned.
     */
    private static String lavaNearby(LocalPlayer p) {
        var level = Minecraft.getInstance().level;
        if (level == null) {
            return null;
        }
        var feet = p.blockPosition();
        java.util.List<net.minecraft.core.BlockPos> lava = new java.util.ArrayList<>();
        for (int dx = -2; dx <= 2; dx++) {
            for (int dy = -2; dy <= 2; dy++) {
                for (int dz = -2; dz <= 2; dz++) {
                    var pos = feet.offset(dx, dy, dz);
                    if (level.getFluidState(pos).is(net.minecraft.tags.FluidTags.LAVA)) {
                        lava.add(pos);
                    }
                }
            }
        }
        if (lava.isEmpty()) {
            return null;
        }
        lava.sort(java.util.Comparator.comparingDouble(pos -> pos.distSqr(feet)));
        java.util.List<String> cells = new java.util.ArrayList<>();
        for (var pos : lava.subList(0, Math.min(3, lava.size()))) {
            int dx = pos.getX() - feet.getX(), dy = pos.getY() - feet.getY(), dz = pos.getZ() - feet.getZ();
            StringBuilder where = new StringBuilder();
            if (dz != 0) {
                where.append(Math.abs(dz)).append(dz < 0 ? " north" : " south");
            }
            if (dx != 0) {
                where.append(where.isEmpty() ? "" : ", ").append(Math.abs(dx)).append(dx < 0 ? " west" : " east");
            }
            String vertical = dy == 0 ? "level with your feet" : dy < 0 ? Math.abs(dy) + " below your feet" : dy + " above your feet";
            cells.add((where.isEmpty() ? "right here" : where) + " (" + pos.getX() + " " + pos.getY() + " " + pos.getZ()
                    + "), " + vertical);
        }
        return String.join("; ", cells);
    }

    /** Client thread: {"alerts": [...]}, or an empty object if there is nothing to say. */
    static JsonObject current() {
        JsonObject o = new JsonObject();
        JsonArray alerts = list();
        if (!alerts.isEmpty()) {
            o.add("alerts", alerts);
        }
        return o;
    }

    private static JsonArray list() {
        JsonArray a = new JsonArray();
        LocalPlayer p = Minecraft.getInstance().player;
        if (p == null) {
            return a;
        }
        if (p.isDeadOrDying()) {
            String cause = deathCause;
            a.add("YOU ARE DEAD" + (cause != null ? " (" + cause + ")" : "") + ": call respawn");
            return a;
        }
        if (System.currentTimeMillis() - deathCauseAt > 5000) {
            deathCause = null;  // alive again, or it was some other message about the player
        }
        if (p.getAirSupply() < p.getMaxAirSupply() && p.isUnderWater()) {
            a.add("DROWNING: air " + Math.max(0, p.getAirSupply()) + "/" + p.getMaxAirSupply()
                    + " (about " + Math.max(0, p.getAirSupply()) / 20 + " s left) - get your head above water now");
        }
        if (ArenaServer.gtLoaded()) {
            MachineWatch.recent().forEach(a::add);
        }
        if (p.isInWall()) {
            // A player sees the block's texture fill the screen; trial-24h-1 saw only LOW HEALTH and died under gravel.
            var head = net.minecraft.core.BlockPos.containing(p.getEyePosition());
            a.add("SUFFOCATING: " + net.minecraft.core.registries.BuiltInRegistries.BLOCK.getKey(
                    p.level().getBlockState(head).getBlock()) + " fills your head space at " + head.getX() + " "
                    + head.getY() + " " + head.getZ() + " - break it or get out now");
        }
        if (p.getInventory().items.stream().noneMatch(net.minecraft.world.item.ItemStack::isEmpty)) {
            // A player sees the full hotbar and inventory and new items no longer popping in; the Player kept
            // mining for minutes with every drop left on the ground.
            a.add("INVENTORY FULL: all 36 slots used - mined blocks and drops stay on the ground; store, trash or "
                    + "craft things down");
        }
        if (p.getHealth() <= 8) {
            a.add("LOW HEALTH: " + Math.round(p.getHealth()) + "/" + Math.round(p.getMaxHealth()));
        }
        if (p.isOnFire()) {
            a.add("ON FIRE");
        }
        if (p.isInLava()) {
            a.add("IN LAVA");
        } else {
            String lava = lavaNearby(p);
            if (lava != null) {
                a.add("LAVA NEARBY: " + lava + " - do not step there");
            }
        }
        return a;
    }
}
