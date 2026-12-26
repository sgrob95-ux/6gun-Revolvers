package stonesarsenal.m500;

import com.tacz.guns.api.event.common.GunFireEvent;
import com.tacz.guns.api.item.IGun;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.ModList;
import stonesarsenal.bipod.BipodHandler;

/** The 500 caliber rifle: its bipod, the tripod it can be set up on ({@link Mount}), the blast at its muzzle and, only with the tripod mod installed, what it does to tripods. */
public final class M500 {
    /** Namespace of its resources. Guns in existing worlds are saved under this name, so it must stay. */
    public static final String ID = "m500";
    public static final ResourceLocation RIFLE = new ResourceLocation(ID, "m500");
    /** "Ground Zero - Tripods Of Apocalypse". Optional: without it this is a normal gun. */
    private static final String TRIPOD_MOD = "tripode";
    private static final float BIPOD_SPREAD = 1F / 3F;
    private static final float BIPOD_KICK = 0.35F;
    /** Blocks from the eye to the muzzle. */
    private static final double MUZZLE = 3.2;

    private M500() {
    }

    public static void setup() {
        BipodHandler.add(new BipodHandler.Bipod(ID, M500::isM500, BIPOD_SPREAD, BIPOD_KICK));
        MinecraftForge.EVENT_BUS.register(M500.class);
        Mount.setup();
        if (ModList.get().isLoaded(TRIPOD_MOD)) {
            TripodCompat.setup();
        }
    }

    public static boolean isM500(ItemStack stack) {
        IGun gun = IGun.getIGunOrNull(stack);
        return gun != null && RIFLE.equals(gun.getGunId(stack));
    }

    /** A cannon's report under the rifle's own, and smoke thrown out sideways by the muzzle brake. */
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void onFire(GunFireEvent event) {
        LivingEntity shooter = event.getShooter();
        if (event.isCanceled() || !isM500(event.getGunItemStack()) || !(shooter.level() instanceof ServerLevel level)) {
            return;
        }
        Vec3 look = shooter.getLookAngle();
        Vec3 right = Vec3.directionFromRotation(0, shooter.getYRot() + 90);
        Vec3 muzzle = shooter.getEyePosition().add(look.scale(MUZZLE)).add(right.scale(0.3)).subtract(0, 0.3, 0);
        for (int side = -1; side <= 1; side += 2) {
            for (int i = 1; i <= 7; i++) {
                Vec3 out = right.scale(side * 0.07 * i).add(look.scale(0.03 * i));
                level.sendParticles(ParticleTypes.CLOUD, muzzle.x, muzzle.y, muzzle.z, 0, out.x, out.y + 0.01, out.z, 1);
            }
        }
        level.playSound(null, muzzle.x, muzzle.y, muzzle.z, SoundEvents.GENERIC_EXPLODE, SoundSource.PLAYERS, 6F, 0.65F);
    }
}
