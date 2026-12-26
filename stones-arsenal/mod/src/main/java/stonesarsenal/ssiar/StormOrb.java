package stonesarsenal.ssiar;

import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageType;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.OwnableEntity;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.network.NetworkHooks;
import org.joml.Vector3f;

import java.util.Comparator;
import java.util.List;

/**
 * The charged shot of the SSIAR: a slow ball of lightning. On its way it strikes monsters and players near it again and again,
 * and it bursts at the first thing it touches. It never hurts whoever fired it, their pets or their team, and it leaves blocks whole.
 */
public final class StormOrb extends Projectile {
    private static final ResourceKey<DamageType> DAMAGE = ResourceKey.create(Registries.DAMAGE_TYPE, new ResourceLocation(Ssiar.ID, "storm_orb"));
    private static final DustParticleOptions GLOW = new DustParticleOptions(new Vector3f(0.2F, 0.55F, 1), 1.4F);
    /** Blocks per tick, and ticks until it bursts by itself: 60 blocks. */
    private static final double SPEED = 0.75;
    private static final int LIFE = 80;
    /** Lightning: how far it reaches, how many targets at once, how often, and its damage. */
    public static final double REACH = 5;
    private static final int TARGETS = 4;
    private static final int ZAP_EVERY = 5;
    private static final float ZAP = 12;
    /** The burst does all of this to what the orb touches, and less to others the farther away they are. */
    private static final float BURST = 80;
    private static final double BURST_RADIUS = 5;
    /** Where it starts, seen from the eyes. */
    private static final double FORWARD = 1.4, RIGHT = 0.3, DOWN = 0.3;
    private static final double AIM_RANGE = 60;

    public StormOrb(EntityType<? extends StormOrb> type, Level level) {
        super(type, level);
        this.noPhysics = true;
        this.setNoGravity(true);
    }

    static void launch(Player shooter) {
        StormOrb orb = new StormOrb(Ssiar.ORB.get(), shooter.level());
        orb.setOwner(shooter);
        Vec3 eye = shooter.getEyePosition();
        Vec3 look = shooter.getLookAngle();
        Vec3 start = eye.add(look.scale(FORWARD)).add(Vec3.directionFromRotation(0, shooter.getYRot() + 90).scale(RIGHT)).subtract(0, DOWN, 0);
        // with a wall right in front of the shooter it starts at the eyes, or it would come out on the other side
        if (shooter.level().clip(new ClipContext(eye, start, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, shooter)).getType() != HitResult.Type.MISS) {
            start = eye;
        }
        Vec3 aim = shooter.level().clip(new ClipContext(eye, eye.add(look.scale(AIM_RANGE)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, shooter)).getLocation();
        Vec3 way = aim.distanceTo(eye) < 3 ? look : aim.subtract(start).normalize();
        orb.setPos(start.x, start.y - orb.getBbHeight() / 2, start.z);
        orb.setDeltaMovement(way.scale(SPEED));
        shooter.level().addFreshEntity(orb);
    }

    @Override
    protected void defineSynchedData() {
    }

    public Vec3 center() {
        return this.position().add(0, this.getBbHeight() / 2, 0);
    }

    @Override
    public void tick() {
        super.tick();
        Vec3 from = this.center();
        Vec3 step = this.getDeltaMovement();
        if (this.level() instanceof ServerLevel level) {
            HitResult hit = level.clip(new ClipContext(from, from.add(step), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
            Vec3 to = hit.getLocation();
            EntityHitResult touched = ProjectileUtil.getEntityHitResult(level, this, from, to, this.getBoundingBox().expandTowards(step).inflate(1), this::canTouch, 0.45F);
            if (touched != null) {
                this.burst(level, touched.getLocation(), touched.getEntity());
                return;
            }
            if (hit.getType() != HitResult.Type.MISS || this.tickCount >= LIFE) {
                // a little in front of the wall, which would shield everything otherwise
                this.burst(level, to.subtract(step.normalize().scale(0.1)), null);
                return;
            }
            if (this.tickCount % ZAP_EVERY == 0) {
                this.zap(level);
            }
        } else if (this.tickCount > 6 && this.tickCount % 2 == 0) {
            // behind the orb, and not while it is still close to the shooter's eyes
            Vec3 at = from.subtract(step).add((this.random.nextDouble() - 0.5) * 0.8, (this.random.nextDouble() - 0.5) * 0.8, (this.random.nextDouble() - 0.5) * 0.8);
            this.level().addParticle(ParticleTypes.ELECTRIC_SPARK, at.x, at.y, at.z, 0, 0, 0);
        }
        this.setPos(this.position().add(step));
    }

    private boolean canTouch(Entity entity) {
        return entity.isAlive() && !entity.isSpectator() && entity.isPickable() && !this.isFriend(entity);
    }

    private boolean isFriend(Entity entity) {
        Entity owner = this.getOwner();
        return owner != null && (entity == owner || entity.isPassengerOfSameVehicle(owner) || owner.isAlliedTo(entity)
                || entity instanceof OwnableEntity pet && owner.getUUID().equals(pet.getOwnerUUID())
                || entity instanceof Player other && owner instanceof Player player && !player.canHarmPlayer(other));
    }

    /** What the lightning goes for right now, the closest first. The renderer asks the same, so the bolts are seen where the damage is. */
    public List<LivingEntity> targets() {
        Vec3 center = this.center();
        return this.level().getEntitiesOfClass(LivingEntity.class, this.getBoundingBox().inflate(REACH), entity -> (entity instanceof Enemy || entity instanceof Player player && !player.isCreative())
                        && entity.isAlive() && !entity.isSpectator() && !(entity instanceof ArmorStand) && !this.isFriend(entity)
                        && entity.getBoundingBox().getCenter().distanceTo(center) < REACH + entity.getBbWidth() / 2 && this.sees(center, entity))
                .stream().sorted(Comparator.comparingDouble(entity -> entity.distanceToSqr(this))).limit(TARGETS).toList();
    }

    private boolean sees(Vec3 from, Entity entity) {
        return this.level().clip(new ClipContext(from, entity.getBoundingBox().getCenter(), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this)).getType() == HitResult.Type.MISS;
    }

    private void zap(ServerLevel level) {
        List<LivingEntity> targets = this.targets();
        for (LivingEntity target : targets) {
            this.strike(level, target, ZAP);
            Vec3 at = target.getBoundingBox().getCenter();
            level.sendParticles(ParticleTypes.ELECTRIC_SPARK, at.x, at.y, at.z, 6, 0.2, 0.3, 0.2, 0.3);
        }
        if (!targets.isEmpty()) {
            level.playSound(null, this.getX(), this.getY(), this.getZ(), Ssiar.ZAP.get(), SoundSource.PLAYERS, 1, 0.9F + 0.2F * this.random.nextFloat());
        }
    }

    private void burst(ServerLevel level, Vec3 at, Entity touched) {
        for (Entity entity : level.getEntities(this, this.getBoundingBox().inflate(BURST_RADIUS + 1), entity -> entity instanceof LivingEntity && this.canTouch(entity))) {
            double strength = entity == touched ? 1 : 1 - entity.getBoundingBox().getCenter().distanceTo(at) / (BURST_RADIUS + entity.getBbWidth() / 2);
            if (strength > 0 && (entity == touched || this.sees(at, entity))) {
                this.strike(level, entity, (float) (BURST * strength));
            }
        }
        if (touched != null && !(touched instanceof LivingEntity)) {
            this.strike(level, touched, BURST);
        }
        level.sendParticles(ParticleTypes.FLASH, at.x, at.y, at.z, 1, 0, 0, 0, 0);
        level.sendParticles(ParticleTypes.ELECTRIC_SPARK, at.x, at.y, at.z, 70, 0.4, 0.4, 0.4, 1.6);
        level.sendParticles(GLOW, at.x, at.y, at.z, 24, 1.1, 1.1, 1.1, 0.4);
        level.playSound(null, at.x, at.y, at.z, Ssiar.BURST.get(), SoundSource.PLAYERS, 1, 1);
        this.discard();
    }

    private void strike(ServerLevel level, Entity target, float damage) {
        DamageSource source = new DamageSource(level.registryAccess().registryOrThrow(Registries.DAMAGE_TYPE).getHolderOrThrow(DAMAGE), this, this.getOwner());
        // or the short protection after every hit would swallow most of it
        target.invulnerableTime = 0;
        target.hurt(source, damage);
    }

    @Override
    public boolean isPickable() {
        return false;
    }

    @Override
    public boolean shouldRenderAtSqrDistance(double distance) {
        return distance < 128 * 128;
    }

    @Override
    public Packet<ClientGamePacketListener> getAddEntityPacket() {
        return NetworkHooks.getEntitySpawningPacket(this);
    }
}
