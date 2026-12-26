package stonesarsenal.ssiar.client;

import com.mojang.blaze3d.platform.InputConstants;
import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.event.common.GunReloadEvent;
import com.tacz.guns.api.event.common.GunShootEvent;
import com.tacz.guns.client.sound.SoundPlayManager;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.network.chat.Component;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.client.event.RegisterKeyMappingsEvent;
import net.minecraftforge.client.settings.KeyConflictContext;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import org.lwjgl.glfw.GLFW;
import stonesarsenal.ssiar.Ssiar;
import stonesarsenal.ssiar.SsiarNetwork;

/** The key for the charged shot and the shooter's own view of it. */
public final class SsiarClient {
    /** Shared with the under-barrel key of the modular rifle: each only does something with its own gun in the hand. */
    private static final KeyMapping CHARGE_KEY = new KeyMapping("key." + Ssiar.ID + ".charge", KeyConflictContext.IN_GAME, InputConstants.Type.KEYSYM, GLFW.GLFW_KEY_B, "key.categories.stonesarsenal");
    /** Handled by ssiar_state_machine.lua. */
    private static final String INPUT_CHARGE = "ssiar_charge";
    private static final String INPUT_CANCEL = "ssiar_cancel";
    /** Ticks since the key was pressed, -1 when nothing is going on. */
    private static int ticks = -1;
    private static int slot;

    private SsiarClient() {
    }

    public static void setup() {
        IEventBus bus = FMLJavaModLoadingContext.get().getModEventBus();
        bus.addListener((RegisterKeyMappingsEvent event) -> event.register(CHARGE_KEY));
        bus.addListener((EntityRenderersEvent.RegisterRenderers event) -> event.registerEntityRenderer(Ssiar.ORB.get(), StormOrbRenderer::new));
        MinecraftForge.EVENT_BUS.register(SsiarClient.class);
    }

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        if (event.phase != TickEvent.Phase.END || Minecraft.getInstance().isPaused()) {
            return;
        }
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null) {
            ticks = -1;
            return;
        }
        if (ticks >= 0) {
            ticks++;
            boolean sameGun = player.getInventory().selected == slot && Ssiar.isSsiar(player.getMainHandItem());
            if (ticks >= Ssiar.TOTAL_TICKS || !sameGun) {
                ticks = -1;
            } else if (ticks < Ssiar.CHARGE_TICKS && !Ssiar.isReady(player)) {
                trigger(player, INPUT_CANCEL);
                ticks = -1;
            }
        }
        while (CHARGE_KEY.consumeClick()) {
            if (ticks < 0 && Ssiar.isReady(player)) {
                start(player);
            }
        }
    }

    private static void start(LocalPlayer player) {
        if (!Ssiar.hasRounds(player)) {
            player.displayClientMessage(Component.translatable(Ssiar.ID + ".charge.empty"), true);
            TimelessAPI.getGunDisplay(player.getMainHandItem()).ifPresent(display -> {
                SoundPlayManager.resetDryFireSound();
                SoundPlayManager.playDryFireSound(player, display);
            });
            return;
        }
        ticks = 0;
        slot = player.getInventory().selected;
        trigger(player, INPUT_CHARGE);
        SsiarNetwork.sendCharge();
    }

    private static void trigger(LocalPlayer player, String input) {
        TimelessAPI.getGunDisplay(player.getMainHandItem()).ifPresent(display -> {
            var machine = display.getAnimationStateMachine();
            if (machine != null && machine.isInitialized()) {
                machine.trigger(input);
            }
        });
    }

    @SubscribeEvent
    public static void onShoot(GunShootEvent event) {
        if (event.getLogicalSide().isClient() && ticks >= 0 && event.getShooter() == Minecraft.getInstance().player) {
            event.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void onReload(GunReloadEvent event) {
        if (event.getLogicalSide().isClient() && ticks >= 0 && event.getEntity() == Minecraft.getInstance().player) {
            event.setCanceled(true);
        }
    }
}
