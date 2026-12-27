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
import net.minecraftforge.client.event.ScreenEvent;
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
    private static final String INPUT_CHARGE_SILENCER = "ssiar_charge_silencer";
    private static final String INPUT_CHARGE_GRIP = "ssiar_charge_fast";
    private static final String INPUT_CHARGE_BOTH = "ssiar_charge_fastest";
    private static final String INPUT_FULL = "ssiar_full";
    private static final String INPUT_RED = "ssiar_red";
    private static final String INPUT_RED_HOLD = "ssiar_red_hold";
    private static final String INPUT_RED_HOLD_GRIP = "ssiar_red_hold_grip";
    private static final String INPUT_WHITE = "ssiar_white";
    private static final String INPUT_WHITE_HOLD = "ssiar_white_hold";
    private static final String INPUT_LAUNCH_WHITE = "ssiar_launch_white";
    private static final String INPUT_LAUNCH = "ssiar_launch";
    private static final String INPUT_LAUNCH_RED = "ssiar_launch_red";
    /** For an orb that never got to the tips of the fork. */
    private static final String INPUT_LAUNCH_TAP = "ssiar_launch_tap";
    private static final String INPUT_CANCEL = "ssiar_cancel";
    /** Age of the charge as in {@link Ssiar#advance}, -1 when nothing is going on. */
    private static float age = -1;
    private static float speed, whiteAge;
    /** Ticks since the launch, 0 before it. */
    private static int launched;
    /** The key was let go, maybe before the orb was ready. */
    private static boolean released;
    private static int slot;

    private SsiarClient() {
    }

    public static void setup() {
        IEventBus bus = FMLJavaModLoadingContext.get().getModEventBus();
        bus.addListener((RegisterKeyMappingsEvent event) -> event.register(CHARGE_KEY));
        bus.addListener((EntityRenderersEvent.RegisterRenderers event) -> event.registerEntityRenderer(Ssiar.ORB.get(), StormOrbRenderer::new));
        MinecraftForge.EVENT_BUS.register(SsiarClient.class);
        StormScope.setup();
        MinecraftForge.EVENT_BUS.register(ShockwaveRenderer.class);
        MinecraftForge.EVENT_BUS.register(LightningRenderer.class);
        MinecraftForge.EVENT_BUS.register(WhiteArcsRenderer.class);
    }

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        if (event.phase != TickEvent.Phase.END || Minecraft.getInstance().isPaused()) {
            return;
        }
        LocalPlayer player = Minecraft.getInstance().player;
        if (player == null) {
            age = -1;
            return;
        }
        if (age >= 0) {
            tick(player);
        }
        while (CHARGE_KEY.consumeClick()) {
            if (age < 0 && Ssiar.isReady(player)) {
                start(player);
            }
        }
    }

    private static void tick(LocalPlayer player) {
        boolean sameGun = player.getInventory().selected == slot && Ssiar.isSsiar(player.getMainHandItem());
        if (launched > 0) {
            if (++launched > Ssiar.RECOVER_TICKS || !sameGun) {
                age = -1;
            }
            return;
        }
        float before = age;
        age = Ssiar.advance(before, speed);
        released |= !CHARGE_KEY.isDown();
        if (!sameGun || !Ssiar.isReady(player)) {
            cancel(player, sameGun);
        } else if (released && Ssiar.canLaunch(age, speed)) {
            launched = 1;
            trigger(player, age >= whiteAge ? INPUT_LAUNCH_WHITE : Ssiar.isRed(age) ? INPUT_LAUNCH_RED : age < Ssiar.CHARGE_TICKS ? INPUT_LAUNCH_TAP : INPUT_LAUNCH);
            SsiarNetwork.send(SsiarNetwork.Action.RELEASE);
        } else if (Ssiar.reached(before, age, Ssiar.CHARGE_TICKS + Ssiar.FULL_TICKS)) {
            trigger(player, INPUT_FULL);
        } else if (Ssiar.reached(before, age, Ssiar.RED_AGE)) {
            trigger(player, INPUT_RED);
        } else if (Ssiar.reached(before, age, Ssiar.RED_AGE + Ssiar.SURGE_TICKS)) {
            trigger(player, Ssiar.canLaunch(0, speed) ? INPUT_RED_HOLD_GRIP : INPUT_RED_HOLD);
        } else if (Ssiar.reached(before, age, whiteAge)) {
            trigger(player, INPUT_WHITE);
        } else if (Ssiar.reached(before, age, whiteAge + Ssiar.SURGE_TICKS)) {
            trigger(player, INPUT_WHITE_HOLD);
        }
    }

    private static void cancel(LocalPlayer player, boolean sameGun) {
        age = -1;
        if (sameGun) {
            trigger(player, INPUT_CANCEL);
        }
        SsiarNetwork.send(SsiarNetwork.Action.CANCEL);
    }

    /** A screen lets go of every key. That is no wish to launch the orb, so it calls the shot off, unless the key was let go before. */
    @SubscribeEvent
    public static void onScreen(ScreenEvent.Opening event) {
        LocalPlayer player = Minecraft.getInstance().player;
        if (player != null && age >= 0 && launched == 0 && !released) {
            cancel(player, true);
        }
    }

    private static void start(LocalPlayer player) {
        if (!Ssiar.hasRounds(player)) {
            player.displayClientMessage(Component.translatable(Ssiar.ID + ".charge.empty", Ssiar.cost(player.getMainHandItem())), true);
            TimelessAPI.getGunDisplay(player.getMainHandItem()).ifPresent(display -> {
                SoundPlayManager.resetDryFireSound();
                SoundPlayManager.playDryFireSound(player, display);
            });
            return;
        }
        age = 0;
        launched = 0;
        speed = Ssiar.chargeSpeed(player.getMainHandItem());
        whiteAge = Ssiar.whiteAge(player.getMainHandItem());
        released = false;
        slot = player.getInventory().selected;
        boolean grip = Ssiar.canLaunch(0, speed), silencer = Ssiar.hasSilencer(player.getMainHandItem());
        trigger(player, grip && silencer ? INPUT_CHARGE_BOTH : grip ? INPUT_CHARGE_GRIP : silencer ? INPUT_CHARGE_SILENCER : INPUT_CHARGE);
        SsiarNetwork.send(SsiarNetwork.Action.START);
    }

    static void trigger(LocalPlayer player, String input) {
        TimelessAPI.getGunDisplay(player.getMainHandItem()).ifPresent(display -> {
            var machine = display.getAnimationStateMachine();
            if (machine != null && machine.isInitialized()) {
                machine.trigger(input);
            }
        });
    }

    @SubscribeEvent
    public static void onShoot(GunShootEvent event) {
        if (event.getLogicalSide().isClient() && age >= 0 && event.getShooter() == Minecraft.getInstance().player) {
            event.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void onReload(GunReloadEvent event) {
        if (event.getLogicalSide().isClient() && age >= 0 && event.getEntity() == Minecraft.getInstance().player) {
            event.setCanceled(true);
        }
    }
}
