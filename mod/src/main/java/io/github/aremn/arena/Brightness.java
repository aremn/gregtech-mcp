package io.github.aremn.arena;

import net.minecraft.client.Minecraft;
import net.minecraft.client.OptionInstance;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;

import java.lang.reflect.Field;

/**
 * For viewers: the picture's brightness beyond the options screen's maximum (gamma 1.0 still left caves unreadable on
 * the stream). Set with the JVM property -Darena.gamma=<value>, e.g. 1.6. The lightmap clamps at full brightness, so
 * lit scenes stay as they were and only the dark end is lifted. It changes pixels only: light levels in the world,
 * which the Player's sight (scan, mine) is based on, are untouched.
 */
final class Brightness {
    private static final Double TARGET = parse(System.getProperty("arena.gamma"));
    private static Field value;
    private static boolean unavailable;

    private Brightness() {
    }

    private static Double parse(String s) {
        try {
            return s == null ? null : Math.max(0.0, Math.min(Double.parseDouble(s), 5.0));
        } catch (NumberFormatException e) {
            return null;
        }
    }

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        if (TARGET == null || unavailable || event.phase != TickEvent.Phase.END) {
            return;
        }
        OptionInstance<Double> gamma = Minecraft.getInstance().options.gamma();
        if (gamma.get().equals(TARGET)) {
            return;
        }
        try {
            if (value == null) {
                // OptionInstance.set() clamps to the slider's range; the stored value itself is not checked.
                for (Field f : OptionInstance.class.getDeclaredFields()) {
                    if (f.getType() == Object.class && !java.lang.reflect.Modifier.isStatic(f.getModifiers())) {
                        f.setAccessible(true);
                        if (gamma.get().equals(f.get(gamma))) {
                            value = f;
                            break;
                        }
                    }
                }
                if (value == null) {
                    throw new NoSuchFieldException("OptionInstance value");
                }
            }
            value.set(gamma, TARGET);
        } catch (ReflectiveOperationException | RuntimeException e) {
            unavailable = true;
            ArenaMod.LOG.warn("arena: cannot set the broadcast brightness: {}", e.toString());
        }
    }
}
