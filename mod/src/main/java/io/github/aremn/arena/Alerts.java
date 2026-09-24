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
        }
        return a;
    }
}
