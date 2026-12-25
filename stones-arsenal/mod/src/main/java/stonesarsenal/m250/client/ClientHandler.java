package stonesarsenal.m250.client;

import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.event.common.GunFirePostEvent;
import com.tacz.guns.api.item.IGun;
import stonesarsenal.ArsenalConfig;
import stonesarsenal.m250.BipodHandler;
import stonesarsenal.m250.M250;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;

/** Blowback, the bipod's animation and messages, and smoke from an overheated barrel. */
public final class ClientHandler {
    private static final double GROUND_PUSH = 0.17;
    private static final double AIR_PUSH = 0.045;
    /** Per round; three times as many rounds still add up to a much harder shove. */
    private static final double TRIPLE_BARREL_PUSH = 0.55;
    private static boolean wasMounted;

    private ClientHandler() {
    }

    /** One call for every round the local player fires. */
    @SubscribeEvent
    public static void onFired(GunFirePostEvent event) {
        LocalPlayer player = Minecraft.getInstance().player;
        if (!event.getLogicalSide().isClient() || player == null || event.getShooter() != player) {
            return;
        }
        String variant = M250.variant(event.getGunItemStack());
        if (variant == null || M250.isCreative(variant) || BipodHandler.isMounted(player) || player.isPassenger()) {
            return;
        }
        double push = (player.onGround() ? GROUND_PUSH : AIR_PUSH) * ArsenalConfig.BLOWBACK.get();
        if (M250.hasTripleBarrel(event.getGunItemStack())) {
            push *= TRIPLE_BARREL_PUSH;
        }
        if (player.isCrouching()) {
            push *= 0.6;
        }
        Vec3 look = player.getLookAngle();
        player.setDeltaMovement(player.getDeltaMovement().add(-look.x * push, 0, -look.z * push));
    }

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        Minecraft minecraft = Minecraft.getInstance();
        LocalPlayer player = minecraft.player;
        if (event.phase != TickEvent.Phase.END || player == null || minecraft.level == null || minecraft.isPaused()) {
            return;
        }
        ItemStack stack = player.getMainHandItem();
        boolean mounted = M250.isM250(stack) && BipodHandler.isMounted(player);
        if (M250.isM250(stack)) {
            TimelessAPI.getGunDisplay(stack).ifPresent(display -> {
                var machine = display.getAnimationStateMachine();
                if (machine != null && machine.isInitialized()) {
                    machine.trigger(mounted ? "m250_bipod_down" : "m250_bipod_up");
                }
            });
        }
        if (mounted != wasMounted) {
            wasMounted = mounted;
            if (M250.isM250(stack)) {
                player.displayClientMessage(Component.translatable(mounted ? "m250.bipod.down" : "m250.bipod.up"), true);
                player.playSound(SoundEvents.ARMOR_EQUIP_CHAIN, 0.8F, mounted ? 0.8F : 1.1F);
            }
        }
        for (Player other : minecraft.level.players()) {
            smoke(minecraft, other);
        }
    }

    private static void smoke(Minecraft minecraft, Player player) {
        ItemStack stack = player.getMainHandItem();
        String variant = M250.variant(stack);
        if (variant == null || !IGun.getIGunOrNull(stack).isOverheatLocked(stack) || player.tickCount % 2 != 0) {
            return;
        }
        Vec3 look = player.getLookAngle();
        Vec3 right = Vec3.directionFromRotation(0, player.getYRot() + 90);
        for (int side = M250.isAkimbo(variant) ? -1 : 1; side <= 1; side += 2) {
            Vec3 at = player.getEyePosition().add(look.scale(1.5 + 0.7 * player.getRandom().nextDouble())).add(right.scale(0.3 * side)).add(0, -0.3, 0);
            minecraft.level.addParticle(ParticleTypes.SMOKE, at.x, at.y, at.z, 0, 0.03, 0);
        }
    }
}
