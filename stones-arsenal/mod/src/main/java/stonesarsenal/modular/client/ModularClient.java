package stonesarsenal.modular.client;

import com.mojang.blaze3d.platform.InputConstants;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraftforge.client.event.RegisterKeyMappingsEvent;
import net.minecraftforge.client.settings.KeyConflictContext;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import org.lwjgl.glfw.GLFW;
import stonesarsenal.modular.Modular;
import stonesarsenal.modular.ModularNetwork;

/** The keys of the modular rifle. */
public final class ModularClient {
    private static final KeyMapping SWITCH_KEY = key("underbarrel", GLFW.GLFW_KEY_B);
    private static final KeyMapping LIGHT_KEY = key("flashlight", GLFW.GLFW_KEY_J);

    private ModularClient() {
    }

    private static KeyMapping key(String name, int key) {
        return new KeyMapping("key." + Modular.ID + "." + name, KeyConflictContext.IN_GAME, InputConstants.Type.KEYSYM, key, "key.categories.stonesarsenal");
    }

    public static void setup() {
        FMLJavaModLoadingContext.get().getModEventBus().addListener((RegisterKeyMappingsEvent event) -> {
            event.register(SWITCH_KEY);
            event.register(LIGHT_KEY);
        });
        MinecraftForge.EVENT_BUS.register(ModularClient.class);
    }

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        if (event.phase != TickEvent.Phase.END) {
            return;
        }
        LocalPlayer player = Minecraft.getInstance().player;
        boolean held = player != null && Modular.isModular(player.getMainHandItem());
        while (SWITCH_KEY.consumeClick()) {
            if (held) {
                ModularNetwork.sendSwitchWeapon();
            }
        }
        while (LIGHT_KEY.consumeClick()) {
            if (held) {
                ModularNetwork.sendSwitchLight();
            }
        }
        FlashlightBeams.tick();
    }
}
