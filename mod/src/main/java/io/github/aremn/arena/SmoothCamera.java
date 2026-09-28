package io.github.aremn.arena;

import net.minecraft.client.Minecraft;
import net.minecraft.util.Mth;
import net.minecraftforge.client.event.ViewportEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;

/**
 * For viewers: while Baritone moves the player, the rendered camera eases towards where the player looks instead of
 * jumping with every rotation Baritone sets. Only the picture changes; the player's real view direction (what it
 * aims and clicks at) stays Baritone's. Baritone's own smoothLook averages the yaw once per tick and leaves the pitch
 * alone, which still looked jerky. Other tools turn the camera at once, as before.
 */
final class SmoothCamera {
    /** Time constant of the easing: after this long the camera has covered about 63% of a turn. */
    private static final double TAU_S = 0.45;

    private static boolean active;
    private static double yaw;
    private static double pitch;
    private static long lastNanos;

    private SmoothCamera() {
    }

    @SubscribeEvent
    public static void onCameraAngles(ViewportEvent.ComputeCameraAngles event) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || !mc.options.getCameraType().isFirstPerson()) {
            active = false;
            return;
        }
        boolean wanted = BaritoneBridge.busy();
        long now = System.nanoTime();
        if (!active) {
            if (!wanted) {
                return;
            }
            active = true;
            yaw = event.getYaw();
            pitch = event.getPitch();
            lastNanos = now;
            return;
        }
        double dt = Math.min(0.1, (now - lastNanos) / 1e9);
        lastNanos = now;
        double k = 1 - Math.exp(-dt / TAU_S);
        double dYaw = Mth.wrapDegrees(event.getYaw() - yaw);
        double dPitch = event.getPitch() - pitch;
        if (!wanted && Math.abs(dYaw) < 0.5 && Math.abs(dPitch) < 0.5) {
            active = false;  // Baritone is done and the camera has caught up: back to the plain view
            return;
        }
        yaw += dYaw * k;
        pitch += dPitch * k;
        event.setYaw((float) yaw);
        event.setPitch((float) pitch);
    }
}
