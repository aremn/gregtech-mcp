package io.github.aremn.arena;

import com.mojang.logging.LogUtils;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.loading.FMLEnvironment;
import org.slf4j.Logger;

@Mod(ArenaMod.MOD_ID)
public final class ArenaMod {
    public static final String MOD_ID = "arena";
    public static final Logger LOG = LogUtils.getLogger();

    public ArenaMod() {
        // The agent drives a real client; a dedicated server has nothing to offer here.
        if (FMLEnvironment.dist != Dist.CLIENT) {
            return;
        }
        MinecraftForge.EVENT_BUS.register(RefereeProbe.class);
        MinecraftForge.EVENT_BUS.register(RefereeLedger.class);
        MinecraftForge.EVENT_BUS.register(ActionControl.class);
        MinecraftForge.EVENT_BUS.register(ScreenControl.class);
        MinecraftForge.EVENT_BUS.register(Hud.class);
        MinecraftForge.EVENT_BUS.register(Movement.class);
        MinecraftForge.EVENT_BUS.register(Alerts.class);
        MinecraftForge.EVENT_BUS.register(Teleports.class);
        MinecraftForge.EVENT_BUS.register(SurfaceMap.class);
        MinecraftForge.EVENT_BUS.register(ParkedCursor.class);
        MinecraftForge.EVENT_BUS.register(Brightness.class);
        if (ArenaServer.gtLoaded()) {
            MinecraftForge.EVENT_BUS.register(MachineWatch.class);
        }
        if (ArenaServer.baritoneLoaded()) {
            MinecraftForge.EVENT_BUS.register(BaritoneWatch.class);
            MinecraftForge.EVENT_BUS.register(SmoothCamera.class);
        }
        ArenaServer.start();
    }
}
