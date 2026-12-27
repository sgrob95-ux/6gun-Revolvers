package stonesarsenal.swarm;

import com.tacz.guns.api.item.IGun;
import com.tacz.guns.api.item.attachment.AttachmentType;
import com.tacz.guns.api.item.builder.GunItemBuilder;
import com.tacz.guns.api.item.gun.FireMode;
import com.tacz.guns.entity.EntityKineticBullet;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.entity.EntityJoinLevelEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.DistExecutor;
import stonesarsenal.blast.Blast;
import stonesarsenal.harness.HarnessShot;
import stonesarsenal.harness.HarnessWeapon;
import stonesarsenal.harness.HarnessWeapons;

/** The Swarm-32: 32 missiles, eight in every burst, from the shoulder or over the head from the harness. */
public final class SwarmLauncher implements HarnessWeapon {
    /** Namespace of its resources. Guns in existing worlds are saved under this name, so it must stay. */
    public static final String ID = "swarm32";
    public static final ResourceLocation GUN = new ResourceLocation(ID, "swarm32");
    public static final ResourceLocation SEEKER = new ResourceLocation(ID, "seeker");
    public static final ResourceLocation BREACHING_WARHEADS = new ResourceLocation(ID, "breaching_warheads");
    public static final int MISSILES = 32;
    private static final int BURST = 8;
    /** Marks a missile from the harness, in its persistent data. */
    private static final String FROM_HARNESS = "stonesarsenal:from_harness";
    private static final double PUSH = 0.35;
    /** Columns in the order in which a burst empties them, the same as in guns/swarm32/guns.py. */
    private static final int[] COLUMNS = {0, 7, 2, 5, 1, 6, 3, 4};
    /** On the harness: the middle of the raised box above the eyes, the muzzles in front of it, and from one tube to the next, in blocks. */
    private static final double ABOVE_EYES = 0.62;
    private static final double MUZZLE = 0.5;
    private static final double PITCH = 0.046;
    /** Blocks per tick, the speed in the gun's data. */
    private static final float SPEED = 2.2F;
    private static final double RANGE = 160;
    /** Closer than this, missiles from above the head would have to turn down too steeply, so they fly along the line of sight. */
    private static final double NEAR = 3;

    private SwarmLauncher() {
    }

    public static void setup() {
        SwarmLauncher weapon = new SwarmLauncher();
        HarnessWeapons.add(weapon);
        Blast.add(GUN, PUSH);
        MinecraftForge.EVENT_BUS.register(SwarmLauncher.class);
        DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () -> stonesarsenal.swarm.client.SwarmModel.register(weapon));
    }

    public static boolean isSwarm(ItemStack stack) {
        IGun gun = IGun.getIGunOrNull(stack);
        return gun != null && GUN.equals(gun.getGunId(stack));
    }

    public static boolean hasSeeker(ItemStack stack) {
        return isSwarm(stack) && SEEKER.equals(IGun.getIGunOrNull(stack).getAttachmentId(stack, AttachmentType.LASER));
    }

    public static boolean hasBreachingWarheads(ItemStack stack) {
        return isSwarm(stack) && BREACHING_WARHEADS.equals(IGun.getIGunOrNull(stack).getAttachmentId(stack, AttachmentType.EXTENDED_MAG));
    }

    /** Missiles from the hands. The ones from the harness are not in the level yet when they are armed, and their gun is not in the hand. */
    @SubscribeEvent
    public static void onLaunch(EntityJoinLevelEvent event) {
        if (event.getLevel() instanceof ServerLevel level && event.getEntity() instanceof EntityKineticBullet missile && GUN.equals(missile.getGunId())
                && missile.getOwner() instanceof LivingEntity shooter && !missile.getPersistentData().getBoolean(FROM_HARNESS)) {
            if (hasSeeker(shooter.getMainHandItem())) {
                Homing.arm(missile, shooter);
            }
            Vec3 side = Vec3.directionFromRotation(0, shooter.getYRot() + 90).scale(0.4);
            backblast(level, shooter.getEyePosition().add(side).subtract(shooter.getLookAngle().scale(0.8)).subtract(0, 0.25, 0), shooter.getLookAngle());
        }
    }

    private static void backblast(ServerLevel level, Vec3 rear, Vec3 look) {
        level.sendParticles(ParticleTypes.CLOUD, rear.x, rear.y, rear.z, 0, -look.x, -look.y, -look.z, 0.25);
        level.sendParticles(ParticleTypes.FLAME, rear.x, rear.y, rear.z, 1, 0.05, 0.05, 0.05, 0.02);
    }

    @Override
    public String name() {
        return ID;
    }

    @Override
    public int icon() {
        return 2;
    }

    @Override
    public boolean fits(ItemStack gun) {
        return isSwarm(gun);
    }

    @Override
    public ItemStack sample() {
        return GunItemBuilder.create().setId(GUN).setAmmoCount(MISSILES).setFireMode(FireMode.BURST).build();
    }

    /** As long as in the hands. */
    @Override
    public int reloadTicks() {
        return 86;
    }

    @Override
    public int burst() {
        return BURST;
    }

    @Override
    public int roundTicks() {
        return 2;
    }

    @Override
    public int riseTicks() {
        return 16;
    }

    @Override
    public int lowerTicks() {
        return 12;
    }

    /** Two seconds down after every burst. */
    @Override
    public int restTicks() {
        return 40;
    }

    @Override
    public Vec3 muzzle(LivingEntity player, int shot) {
        Vec3 right = Vec3.directionFromRotation(0, player.getYRot() + 90);
        return player.getEyePosition().add(0, ABOVE_EYES * (player instanceof Player ? 1 : player.getBbHeight() / 1.8), 0).add(player.getLookAngle().scale(MUZZLE)).add(right.scale((COLUMNS[shot % BURST] - 3.5) * PITCH));
    }

    @Override
    public void fire(HarnessShot shot) {
        LivingEntity player = shot.shooter();
        EntityKineticBullet missile = shot.round();
        missile.getPersistentData().putBoolean(FROM_HARNESS, true);
        if (hasSeeker(shot.gun())) {
            Homing.arm(missile, player);
        }
        Vec3 look = player.getLookAngle();
        Vec3 muzzle = this.muzzle(player, shot.shot());
        Vec3 aim = HarnessShot.crosshair(player, RANGE);
        Vec3 way = aim.distanceTo(player.getEyePosition()) < NEAR ? look : aim.subtract(muzzle);
        missile.moveTo(muzzle.x, muzzle.y, muzzle.z);
        missile.shoot(way.x, way.y, way.z, SPEED, 0.8F);
        player.level().addFreshEntity(missile);
        backblast((ServerLevel) player.level(), muzzle.subtract(look.scale(2 * MUZZLE)), look);
    }
}
