package stonesarsenal.ssiar;

import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.protocol.game.ClientboundAddEntityPacket;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.level.TicketType;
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
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import java.util.Comparator;
import java.util.List;

/**
 * The charged shot of the SSIAR: a slow ball of lightning. On its way it strikes monsters and players near it again and again,
 * and it bursts at the first thing it touches. It never hurts whoever fired it, their pets or their team, and it leaves blocks whole.
 */
public final class StormOrb extends Projectile {
    private static final ResourceKey<DamageType> DAMAGE = ResourceKey.create(Registries.DAMAGE_TYPE, new ResourceLocation(Ssiar.ID, "storm_orb"));
    private static final DustParticleOptions GLOW = new DustParticleOptions(new Vector3f(0.2F, 0.55F, 1), 3);
    /** Blocks per tick, and ticks until it bursts by itself: 300 blocks. */
    private static final double SPEED = 0.75;
    private static final int LIFE = 400;
    /** Lightning: how far it reaches, how many targets at once, how often, and its damage. */
    public static final double REACH = 20;
    private static final int TARGETS = 40;
    private static final int ZAP_EVERY = 5;
    private static final float ZAP = 12;
    /** The burst does all of this to what the orb touches, and less to others the farther away they are. */
    private static final float BURST = 80;
    private static final double BURST_RADIUS = 17.5;
    /** Where it starts, seen from the eyes. */
    private static final double FORWARD = 1.4, RIGHT = 0.3, DOWN = 0.3;
    /** Keeps the land around the orb loaded, as it flies farther than the game runs around a player. It lapses by itself after 5 seconds. */
    private static final TicketType<ChunkPos> TICKET = TicketType.create(Ssiar.ID + ":storm_orb", Comparator.comparingLong(ChunkPos::toLong), 100);
    /** 3 has the orb's own chunk and those next to it running, and two more around them loaded. */
    private static final int TICKET_DISTANCE = 3;
    private static final int TICKET_EVERY = 10;

    private List<LivingEntity> targets = List.of();
    private int targetsTick = -1;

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
        // only as far as the land is loaded for the shooter, or the game would stop to load the rest
        double range = Math.min(SPEED * LIFE, 16 * (shooter.getServer().getPlayerList().getViewDistance() - 1));
        HitResult seen = shooter.level().clip(new ClipContext(eye, eye.add(look.scale(range)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, shooter));
        Vec3 aim = seen.getType() == HitResult.Type.MISS ? eye.add(look.scale(SPEED * LIFE)) : seen.getLocation();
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
            if (this.getOwner() == null) {
                // the shooter left, and without them it can't tell friends from enemies
                this.discard();
                return;
            }
            if (this.tickCount % TICKET_EVERY == 1) {
                level.getChunkSource().addRegionTicket(TICKET, this.chunkPosition(), TICKET_DISTANCE, this.chunkPosition());
            }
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
        // once a tick is enough, as looking for a line of sight to a whole crowd in every frame would be slow
        if (this.targetsTick != this.tickCount) {
            this.targetsTick = this.tickCount;
            this.targets = this.findTargets();
        }
        return this.targets;
    }

    private List<LivingEntity> findTargets() {
        Vec3 center = this.center();
        return this.level().getEntitiesOfClass(LivingEntity.class, this.getBoundingBox().inflate(REACH), entity -> (entity instanceof Enemy || entity instanceof Player player && !player.isCreative())
                        && entity.isAlive() && !entity.isSpectator() && !(entity instanceof ArmorStand) && !this.isFriend(entity)
                        && entity.getBoundingBox().getCenter().distanceTo(center) < REACH + entity.getBbWidth() / 2)
                .stream().sorted(Comparator.comparingDouble(entity -> entity.distanceToSqr(this))).filter(entity -> this.sees(center, entity)).limit(TARGETS).toList();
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
        // most of a normal spread falls within two and a half times its size, so this fills the radius
        double spread = BURST_RADIUS / 2.5;
        for (ServerPlayer player : level.players()) {
            show(level, player, ParticleTypes.FLASH, at, 1, 0, 0);
            show(level, player, ParticleTypes.ELECTRIC_SPARK, at, 120, 0.4, 3);
            show(level, player, ParticleTypes.ELECTRIC_SPARK, at, 200, spread, 0.6);
            show(level, player, GLOW, at, 160, spread, 0);
        }
        level.playSound(null, at.x, at.y, at.z, Ssiar.BURST.get(), SoundSource.PLAYERS, 1, 1);
        this.discard();
    }

    /** Seen from afar too, where the game leaves particles out otherwise. */
    private static void show(ServerLevel level, ServerPlayer player, ParticleOptions particle, Vec3 at, int count, double spread, double speed) {
        level.sendParticles(player, particle, true, at.x, at.y, at.z, count, spread, spread, spread, speed);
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
        return distance < 320 * 320;
    }

    /** With the lightning, which can be in view while the orb itself is not. */
    @Override
    public AABB getBoundingBoxForCulling() {
        return this.getBoundingBox().inflate(REACH);
    }

    /** The game's own packet names the owner. Without it the players' games would draw lightning to the shooter and their friends. */
    @Override
    public void recreateFromPacket(ClientboundAddEntityPacket packet) {
        super.recreateFromPacket(packet);
        this.setDeltaMovement(packet.getXa(), packet.getYa(), packet.getZa());
    }
}
