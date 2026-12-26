package stonesarsenal.m500.client;

import com.tacz.guns.api.client.gameplay.IClientPlayerGunOperator;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.client.input.AimKey;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.client.event.InputEvent;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import org.lwjgl.glfw.GLFW;
import stonesarsenal.m500.Mount;
import stonesarsenal.m500.MountEntity;

public final class MountClient {
    private MountClient() {
    }

    public static void setup() {
        FMLJavaModLoadingContext.get().getModEventBus().addListener((EntityRenderersEvent.RegisterRenderers event) -> event.registerEntityRenderer(Mount.ENTITY.get(), MountRenderer::new));
        MinecraftForge.EVENT_BUS.register(MountClient.class);
    }

    /** TaCZ aims with the right button and lets it do nothing else while a gun is held, so the click on a tripod has to be caught before. */
    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void onClick(InputEvent.MouseButton.Pre event) {
        Minecraft minecraft = Minecraft.getInstance();
        LocalPlayer player = minecraft.player;
        if (event.getAction() != GLFW.GLFW_PRESS || player == null || minecraft.screen != null || minecraft.getOverlay() != null || minecraft.gameMode == null || player.isSpectator()
                || !minecraft.options.keyUse.matchesMouse(event.getButton()) && !AimKey.AIM_KEY.matchesMouse(event.getButton())) {
            return;
        }
        if (IGun.mainHandHoldGun(player) && !IClientPlayerGunOperator.fromLocalPlayer(player).isAim()
                && minecraft.hitResult instanceof EntityHitResult hit && hit.getEntity() instanceof MountEntity mount && !mount.isVehicle()) {
            event.setCanceled(true);
            minecraft.gameMode.interact(player, mount, InteractionHand.MAIN_HAND);
        }
    }
}
