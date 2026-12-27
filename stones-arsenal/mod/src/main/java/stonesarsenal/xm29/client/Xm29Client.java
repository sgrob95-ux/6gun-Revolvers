package stonesarsenal.xm29.client;

import com.mojang.blaze3d.platform.InputConstants;
import com.tacz.guns.api.client.gameplay.IClientPlayerGunOperator;
import com.tacz.guns.client.model.papi.PapiManager;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.client.event.InputEvent;
import net.minecraftforge.client.event.RegisterKeyMappingsEvent;
import net.minecraftforge.client.settings.KeyConflictContext;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import org.lwjgl.glfw.GLFW;
import stonesarsenal.m150.client.ScopeHandler;
import stonesarsenal.xm29.Xm29;
import stonesarsenal.xm29.Xm29Network;

/** The keys of the XM29 and what its sight shows. Thermal is in {@link ScopeHandler}, together with that of the 1-48x scope. */
public final class Xm29Client {
    private static final KeyMapping MODULE_KEY = key("module", GLFW.GLFW_KEY_B);
    private static final KeyMapping RANGE_KEY = key("range", GLFW.GLFW_KEY_J);

    private Xm29Client() {
    }

    private static KeyMapping key(String name, int key) {
        return new KeyMapping("key." + Xm29.ID + "." + name, KeyConflictContext.IN_GAME, InputConstants.Type.KEYSYM, key, "key.categories.stonesarsenal");
    }

    public static void setup() {
        FMLJavaModLoadingContext.get().getModEventBus().addListener((RegisterKeyMappingsEvent event) -> {
            event.register(MODULE_KEY);
            event.register(RANGE_KEY);
        });
        MinecraftForge.EVENT_BUS.register(Xm29Client.class);
        PapiManager.addPapi("xm29_module", stack -> ScopeHandler.inLens(I18n.get(Xm29.ID + ".module." + (Xm29.usesLauncher(stack) ? Xm29.LAUNCHER : Xm29.RIFLE).getPath())));
        PapiManager.addPapi("xm29_fuze", stack -> ScopeHandler.inLens(fuze(Xm29.lockedRange(stack))));
    }

    private static String fuze(int range) {
        return range > 0 ? I18n.get(Xm29.ID + ".fuze.air", range) : I18n.get(Xm29.ID + ".fuze.impact");
    }

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        if (event.phase != TickEvent.Phase.END) {
            return;
        }
        LocalPlayer player = Minecraft.getInstance().player;
        boolean held = player != null && Xm29.is(player.getMainHandItem());
        while (MODULE_KEY.consumeClick()) {
            if (held) {
                Xm29Network.send(Xm29Network.Action.SWITCH_MODULE);
            }
        }
        while (RANGE_KEY.consumeClick()) {
            if (held) {
                Xm29Network.send(Xm29Network.Action.LOCK_RANGE);
            }
        }
    }

    /** While aiming with a locked range, the mouse wheel moves the burst nearer or farther instead of changing the item. */
    @SubscribeEvent
    public static void onScroll(InputEvent.MouseScrollingEvent event) {
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null || event.getScrollDelta() == 0 || !IClientPlayerGunOperator.fromLocalPlayer(player).isAim()) {
            return;
        }
        ItemStack stack = player.getMainHandItem();
        if (Xm29.usesLauncher(stack) && Xm29.lockedRange(stack) > 0) {
            event.setCanceled(true);
            Xm29Network.send(event.getScrollDelta() > 0 ? Xm29Network.Action.FARTHER : Xm29Network.Action.NEARER);
        }
    }
}
