package stonesarsenal.ssiar;

import com.tacz.guns.api.entity.IGunOperator;
import com.tacz.guns.entity.EntityKineticBullet;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.EntityJoinLevelEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;

import javax.annotation.Nullable;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/**
 * The computer in the storm scope. Its key locks on to somebody or, with nobody there, to a distance.
 * While the shooter aims near a locked target, bullets and storm orbs leave towards where it will be once they get there.
 * With a locked distance storm orbs burst that far away, in the air too.
 */
public final class FireControl {
    private static final double FARTHEST = 1000;
    private static final int LEAST_RANGE = 8;
    /** How far beside a target it still counts as looked at: a part of its distance. */
    private static final double AIM_HELP = 0.012;
    /** Shots are only led while the shooter looks this close to the target, in degrees, and not for more than this many ticks of flight. */
    private static final double CONE = Math.cos(Math.toRadians(5));
    private static final double MOST_TICKS = 200;

    /** By player, server side. */
    private static final Map<UUID, Lock> LOCKS = new HashMap<>();

    private static final class Lock {
        /** Null for a locked distance. */
        @Nullable
        private final LivingEntity target;
        private int range;
        private Vec3 last;
        /** Of the target in blocks per tick, evened out. A mob's own number for it leaves out how it walks. */
        private Vec3 speed = Vec3.ZERO;

        private Lock(@Nullable LivingEntity target, int range) {
            this.target = target;
            this.range = range;
            this.last = target == null ? Vec3.ZERO : target.position();
        }
    }

    private FireControl() {
    }

    /** The key: locks on to somebody else, and otherwise lets go of what is locked before it locks a distance. */
    static void toggle(ServerPlayer player) {
        if (!isAiming(player)) {
            return;
        }
        Lock lock = LOCKS.get(player.getUUID());
        Vec3 eye = player.getEyePosition();
        double farthest = farthest(player);
        HitResult seen = player.level().clip(new ClipContext(eye, eye.add(player.getLookAngle().scale(farthest)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, player));
        LivingEntity target = findTarget(player, farthest);
        if (target != null && (lock == null || lock.target != target)) {
            set(player, new Lock(target, 0));
        } else if (lock != null) {
            set(player, null);
        } else if (seen.getType() != HitResult.Type.MISS) {
            set(player, new Lock(null, Math.max(LEAST_RANGE, (int) Math.round(eye.distanceTo(seen.getLocation())))));
        } else {
            player.displayClientMessage(Component.translatable(Ssiar.ID + ".fire.nothing"), true);
        }
    }

    /** Moves a locked distance by a tenth. */
    static void adjust(ServerPlayer player, int way) {
        Lock lock = LOCKS.get(player.getUUID());
        if (lock != null && lock.target == null) {
            lock.range = Mth.clamp(lock.range + way * Math.max(1, lock.range / 10), LEAST_RANGE, (int) FARTHEST);
            SsiarNetwork.sendLock(player, -1, lock.range);
        }
    }

    private static void set(ServerPlayer player, @Nullable Lock lock) {
        if (lock == null) {
            LOCKS.remove(player.getUUID());
        } else {
            LOCKS.put(player.getUUID(), lock);
        }
        SsiarNetwork.sendLock(player, lock == null || lock.target == null ? -1 : lock.target.getId(), lock == null ? 0 : lock.range);
    }

    /** Only as far as the land is loaded for the player, or the game would stop to load the rest. */
    private static double farthest(ServerPlayer player) {
        return Math.min(FARTHEST, 16 * (player.server.getPlayerList().getViewDistance() - 1));
    }

    private static boolean isAiming(ServerPlayer player) {
        return Ssiar.hasStormScope(player.getMainHandItem()) && IGunOperator.fromLivingEntity(player).getSynIsAiming();
    }

    /** Whoever is closest to the line of sight and not behind something. */
    @Nullable
    private static LivingEntity findTarget(ServerPlayer player, double farthest) {
        Vec3 eye = player.getEyePosition();
        Vec3 look = player.getLookAngle();
        LivingEntity best = null;
        double least = Double.MAX_VALUE;
        for (LivingEntity entity : player.level().getEntitiesOfClass(LivingEntity.class, new AABB(eye, eye.add(look.scale(farthest))).inflate(2 + farthest * AIM_HELP),
                entity -> entity != player && entity.isAlive() && !entity.isSpectator() && !(entity instanceof ArmorStand) && !entity.isPassengerOfSameVehicle(player))) {
            double along = entity.getBoundingBox().getCenter().subtract(eye).dot(look);
            if (along <= 0 || along > farthest) {
                continue;
            }
            AABB box = entity.getBoundingBox().inflate(along * AIM_HELP);
            if (!box.contains(eye) && box.clip(eye, eye.add(look.scale(farthest))).isEmpty()) {
                continue;
            }
            double beside = entity.getBoundingBox().getCenter().distanceTo(eye.add(look.scale(along))) / along;
            if (beside < least && player.hasLineOfSight(entity)) {
                least = beside;
                best = entity;
            }
        }
        return best;
    }

    @SubscribeEvent
    public static void onPlayerTick(TickEvent.PlayerTickEvent event) {
        if (event.phase != TickEvent.Phase.END || !(event.player instanceof ServerPlayer player)) {
            return;
        }
        Lock lock = LOCKS.get(player.getUUID());
        if (lock == null) {
            return;
        }
        if (!Ssiar.hasStormScope(player.getMainHandItem()) || !player.isAlive()) {
            set(player, null);
        } else if (lock.target != null) {
            if (!lock.target.isAlive() || lock.target.isRemoved() || lock.target.level() != player.level() || lock.target.distanceTo(player) > FARTHEST) {
                set(player, null);
                return;
            }
            Vec3 now = lock.target.position();
            lock.speed = lock.speed.lerp(now.subtract(lock.last), 0.3);
            lock.last = now;
        }
    }

    /** Where to aim from this place at this speed to hit the locked target, or null if there is none or the shooter does not aim at it. */
    @Nullable
    static Vec3 lead(LivingEntity shooter, Vec3 from, double speed) {
        Lock lock = shooter instanceof ServerPlayer player && isAiming(player) ? LOCKS.get(player.getUUID()) : null;
        if (lock == null || lock.target == null || speed <= 0) {
            return null;
        }
        Vec3 at = lock.target.getBoundingBox().getCenter();
        if (at.subtract(shooter.getEyePosition()).normalize().dot(shooter.getLookAngle()) < CONE) {
            return null;
        }
        // a jump or a fall would be over long before a slow shot arrives
        Vec3 way = lock.target.isNoGravity() || lock.target.onGround() ? lock.speed : lock.speed.multiply(1, 0, 1);
        Vec3 aim = at;
        for (int i = 0; i < 8; i++) {
            aim = at.add(way.scale(Math.min(MOST_TICKS, aim.distanceTo(from) / speed)));
        }
        return aim;
    }

    /** After how many blocks an orb that is launched now bursts by itself, or 0 if no distance is locked. */
    static int fuze(LivingEntity shooter) {
        Lock lock = shooter instanceof ServerPlayer player && isAiming(player) ? LOCKS.get(player.getUUID()) : null;
        return lock == null || lock.target != null ? 0 : lock.range;
    }

    /** A bullet is fired. Its speed is only sent to the players after this. */
    @SubscribeEvent
    public static void onBullet(EntityJoinLevelEvent event) {
        if (event.getLevel().isClientSide || event.loadedFromDisk() || !(event.getEntity() instanceof EntityKineticBullet bullet) || !Ssiar.RIFLE.equals(bullet.getGunId())
                || !(bullet.getOwner() instanceof ServerPlayer player)) {
            return;
        }
        Vec3 speed = bullet.getDeltaMovement();
        Vec3 aim = lead(player, bullet.position(), speed.length());
        if (aim != null) {
            // the difference, so that the rifle's spread stays
            bullet.setDeltaMovement(speed.add(aim.subtract(bullet.position()).normalize().subtract(player.getLookAngle()).scale(speed.length())));
        }
    }

    @SubscribeEvent
    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        LOCKS.remove(event.getEntity().getUUID());
    }
}
