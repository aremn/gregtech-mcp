package io.github.aremn.arena;

import com.google.gson.JsonArray;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;

/**
 * What a player notices without looking for it: the death screen, air bubbles running out, hearts
 * running low, being on fire. Attached to every Player tool result so danger is never missed.
 */
final class Alerts {
    private Alerts() {
    }

    /**
     * Lava within 2 blocks, which a player sees glowing next to them: the nearest one as "1 block east, level
     * with your feet". pair-10h-1-a walked into lava it had no way to notice.
     */
    private static String lavaNearby(LocalPlayer p) {
        var level = Minecraft.getInstance().level;
        if (level == null) {
            return null;
        }
        var feet = p.blockPosition();
        net.minecraft.core.BlockPos best = null;
        double bestDist = Double.MAX_VALUE;
        for (int dx = -2; dx <= 2; dx++) {
            for (int dy = -2; dy <= 2; dy++) {
                for (int dz = -2; dz <= 2; dz++) {
                    var pos = feet.offset(dx, dy, dz);
                    if (level.getFluidState(pos).is(net.minecraft.tags.FluidTags.LAVA)) {
                        double d = dx * dx + dy * dy + dz * dz;
                        if (d < bestDist) {
                            bestDist = d;
                            best = pos;
                        }
                    }
                }
            }
        }
        if (best == null) {
            return null;
        }
        int dx = best.getX() - feet.getX(), dy = best.getY() - feet.getY(), dz = best.getZ() - feet.getZ();
        StringBuilder where = new StringBuilder();
        if (dz != 0) {
            where.append(Math.abs(dz)).append(dz < 0 ? " north" : " south");
        }
        if (dx != 0) {
            where.append(where.isEmpty() ? "" : ", ").append(Math.abs(dx)).append(dx < 0 ? " west" : " east");
        }
        String vertical = dy == 0 ? "level with your feet" : dy < 0 ? Math.abs(dy) + " below your feet" : dy + " above your feet";
        return (where.isEmpty() ? "right here" : where) + " (" + best.getX() + " " + best.getY() + " " + best.getZ()
                + "), " + vertical;
    }

    static JsonArray current() {
        JsonArray a = new JsonArray();
        LocalPlayer p = Minecraft.getInstance().player;
        if (p == null) {
            return a;
        }
        if (p.isDeadOrDying()) {
            a.add("YOU ARE DEAD: call respawn");
            return a;
        }
        if (p.getAirSupply() < p.getMaxAirSupply() && p.isUnderWater()) {
            a.add("DROWNING: air " + Math.max(0, p.getAirSupply()) + "/" + p.getMaxAirSupply()
                    + " (about " + Math.max(0, p.getAirSupply()) / 20 + " s left) - get your head above water now");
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
