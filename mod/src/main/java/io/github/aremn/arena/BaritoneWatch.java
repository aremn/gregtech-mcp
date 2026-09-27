package io.github.aremn.arena;

import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;

/** Tick hook for rules Baritone has no setting for; registered only when Baritone is loaded. */
final class BaritoneWatch {
    private BaritoneWatch() {
    }

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        if (event.phase == TickEvent.Phase.END && net.minecraft.client.Minecraft.getInstance().player != null) {
            BaritoneBridge.watchMine();
        }
    }
}
