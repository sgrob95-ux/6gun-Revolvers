package stonesarsenal.xm29;

import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.entity.IGunOperator;
import com.tacz.guns.config.sync.SyncConfig;
import com.tacz.guns.entity.EntityKineticBullet;
import com.tacz.guns.resource.pojo.data.gun.BulletData;
import com.tacz.guns.resource.pojo.data.gun.ExplosionData;
import com.tacz.guns.util.EntityUtil;
import com.tacz.guns.util.ExplodeUtil;
import com.tacz.guns.util.block.BlockRayTrace;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.entity.EntityJoinLevelEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;

/** What the fire control computer of the XM29 does with its 20 mm grenades: it allows for their drop and lets them burst in the air at the locked range. */
public final class Airburst {
    static final int LEAST_RANGE = 8;
    static final int MOST_RANGE = 300;
    /** In a grenade's persistent data: where it was fired and how far from there it bursts. */
    private static final String FUZE = "stonesarsenal:airburst";
    /** Longest flight that is worked out, in ticks. */
    private static final int MOST_TICKS = 160;

    private Airburst() {
    }

    /** Distance to what the player looks at, or -1. */
    static double measure(ServerPlayer player) {
        Vec3 eye = player.getEyePosition();
        Vec3 look = player.getLookAngle();
        Vec3 end = eye.add(look.scale(MOST_RANGE));
        BlockHitResult block = BlockRayTrace.rayTraceBlocks(player.level(), new ClipContext(eye, end, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
        if (block.getType() != HitResult.Type.MISS) {
            end = block.getLocation();
        }
        EntityHitResult entity = ProjectileUtil.getEntityHitResult(player.level(), player, eye, end, new AABB(eye, end).inflate(1), e -> e.isPickable() && !e.isSpectator() && e.isAlive() && !e.isPassengerOfSameVehicle(player), 0.3F);
        if (entity != null) {
            return eye.distanceTo(entity.getLocation());
        }
        return block.getType() == HitResult.Type.MISS ? -1 : eye.distanceTo(end);
    }

    /** A grenade is fired. Its speed is only sent to the players after this. */
    @SubscribeEvent
    public static void onLaunch(EntityJoinLevelEvent event) {
        if (event.getLevel().isClientSide || event.loadedFromDisk() || !(event.getEntity() instanceof EntityKineticBullet grenade) || !Xm29.LAUNCHER.equals(grenade.getGunId())
                || !(grenade.getOwner() instanceof ServerPlayer player)) {
            return;
        }
        ItemStack stack = player.getMainHandItem();
        int locked = Xm29.usesLauncher(stack) ? Xm29.lockedRange(stack) : 0;
        if (locked > 0) {
            CompoundTag fuze = new CompoundTag();
            fuze.putDouble("x", grenade.getX());
            fuze.putDouble("y", grenade.getY());
            fuze.putDouble("z", grenade.getZ());
            fuze.putInt("range", locked);
            grenade.getPersistentData().put(FUZE, fuze);
        }
        double range = locked > 0 ? locked : IGunOperator.fromLivingEntity(player).getSynIsAiming() ? measure(player) : -1;
        if (range > 0) {
            Vec3 speed = grenade.getDeltaMovement();
            Vec3 look = player.getLookAngle();
            // the difference, so that the gun's spread stays
            grenade.setDeltaMovement(speed.add(aim(look, range, speed.length()).subtract(look).scale(speed.length())));
        }
    }

    /** The direction in which a grenade has to start to come through the point at this range in the line of sight. */
    private static Vec3 aim(Vec3 look, double range, double speed) {
        BulletData data = TimelessAPI.getCommonGunIndex(Xm29.LAUNCHER).map(index -> index.getBulletData()).orElse(null);
        if (data == null) {
            return look;
        }
        double keep = 1 - data.getFriction();
        double step = 1;
        double fall = 0;
        // after each tick: how far it has come for every unit of its first speed, and how far it has dropped
        double way = 0;
        double drop = 0;
        for (int tick = 0; tick < MOST_TICKS; tick++) {
            if (reaches(look, range, speed, way + step, drop + fall)) {
                double from = 0;
                double to = 1;
                for (int i = 0; i < 20; i++) {
                    double half = (from + to) / 2;
                    if (reaches(look, range, speed, way + step * half, drop + fall * half)) {
                        to = half;
                    } else {
                        from = half;
                    }
                }
                return look.scale(range).add(0, drop + fall * to, 0).normalize();
            }
            way += step;
            drop += fall;
            step *= keep;
            fall = fall * keep + data.getGravity();
        }
        return look;
    }

    private static boolean reaches(Vec3 look, double range, double speed, double way, double drop) {
        return look.scale(range).add(0, drop, 0).length() <= speed * way;
    }

    /** Called for every bullet of TaCZ at the start of every tick. Returns true if it was a grenade that has burst now. */
    public static boolean burst(EntityKineticBullet grenade) {
        if (grenade.level().isClientSide || !Xm29.LAUNCHER.equals(grenade.getGunId()) || !grenade.getPersistentData().contains(FUZE)) {
            return false;
        }
        CompoundTag fuze = grenade.getPersistentData().getCompound(FUZE);
        Vec3 start = new Vec3(fuze.getDouble("x"), fuze.getDouble("y"), fuze.getDouble("z"));
        int range = fuze.getInt("range");
        Vec3 at = grenade.position();
        Vec3 way = grenade.getDeltaMovement();
        if (at.add(way).distanceTo(start) < range) {
            return false;
        }
        double from = 0;
        double to = 1;
        for (int i = 0; i < 20; i++) {
            double half = (from + to) / 2;
            if (at.add(way.scale(half)).distanceTo(start) < range) {
                from = half;
            } else {
                to = half;
            }
        }
        Vec3 there = at.add(way.scale(to));
        if (BlockRayTrace.rayTraceBlocks(grenade.level(), new ClipContext(at, there, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, grenade)).getType() != HitResult.Type.MISS
                || EntityUtil.findEntityOnPath(grenade, at, there) != null) {
            // something is in the way, so it bursts on that as usual
            return false;
        }
        ExplosionData blast = TimelessAPI.getCommonGunIndex(Xm29.LAUNCHER).map(index -> index.getBulletData().getExplosionData()).orElse(null);
        if (blast == null) {
            return false;
        }
        Entity owner = grenade.getOwner();
        grenade.setPos(there);
        ExplodeUtil.createExplosion(owner, grenade, (float) (blast.getDamage() * SyncConfig.DAMAGE_BASE_MULTIPLIER.get()), blast.getRadius(), blast.isKnockback(), false, there);
        grenade.discard();
        return true;
    }
}
