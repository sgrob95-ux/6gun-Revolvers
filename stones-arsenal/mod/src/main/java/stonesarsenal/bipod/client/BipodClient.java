package stonesarsenal.bipod.client;

import com.mojang.math.Axis;
import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.client.model.BedrockGunModel;
import com.tacz.guns.client.model.bedrock.BedrockPart;
import com.tacz.guns.client.model.functional.MuzzleFlashRender;
import com.tacz.guns.client.particle.ThirdPersonMuzzleParticleManager;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import stonesarsenal.bipod.BipodHandler;
import stonesarsenal.bipod.GunRest;

/** What the player sees and hears of a bipod: the pose of the gun, the legs, a message and a sound. */
public final class BipodClient {
    private static final float LEGS_DOWN = 84F;
    private static boolean wasMounted;

    private BipodClient() {
    }

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        Minecraft minecraft = Minecraft.getInstance();
        LocalPlayer player = minecraft.player;
        if (event.phase != TickEvent.Phase.END || player == null || minecraft.level == null || minecraft.isPaused()) {
            return;
        }
        ItemStack stack = player.getMainHandItem();
        BipodHandler.Bipod bipod = BipodHandler.of(stack);
        boolean mounted = bipod != null && BipodHandler.isOnLegs(player);
        boolean resting = bipod != null && GunRest.of(player) != null;
        if (bipod != null) {
            TimelessAPI.getGunDisplay(stack).ifPresent(display -> {
                var machine = display.getAnimationStateMachine();
                if (machine != null && machine.isInitialized()) {
                    machine.trigger(bipod.namespace() + (resting ? "_rest" : mounted ? "_bipod_down" : "_bipod_up"));
                }
            });
        }
        if (mounted != wasMounted) {
            wasMounted = mounted;
            if (bipod != null && !resting) {
                player.displayClientMessage(Component.translatable(bipod.namespace() + (mounted ? ".bipod.down" : ".bipod.up")), true);
                player.playSound(SoundEvents.ARMOR_EQUIP_CHAIN, 0.8F, mounted ? 0.8F : 1.1F);
            }
        }
    }

    /** For models with a bone "bipod" whose children are the legs, folded forward in the model. */
    public static void install(BedrockGunModel model) {
        install(model, LEGS_DOWN);
    }

    /** The same for legs that need another turn to stand, for example a negative one if they are folded backward. */
    public static void install(BedrockGunModel model, float legsDown) {
        model.setFunctionalRenderer("bipod", part -> {
            placeLegs(part, legsDown);
            return null;
        });
    }

    /** In first person the animation moves the legs; everywhere else they follow the state of whoever holds the gun. */
    private static void placeLegs(BedrockPart bipod, float legsDown) {
        LivingEntity holder = ThirdPersonMuzzleParticleManager.currentEntity;
        if (holder == null && MuzzleFlashRender.isSelf) {
            return;
        }
        float angle = holder != null && BipodHandler.isOnLegs(holder) ? legsDown : 0;
        for (BedrockPart leg : bipod.children) {
            leg.additionalQuaternion.set(Axis.XP.rotationDegrees(angle));
        }
    }
}
