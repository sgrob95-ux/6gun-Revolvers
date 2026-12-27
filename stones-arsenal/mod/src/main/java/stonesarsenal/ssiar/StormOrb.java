package stonesarsenal.ssiar;

import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.protocol.game.ClientboundAddEntityPacket;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.level.TicketType;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageType;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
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
 * and it bursts at the first thing it touches. It never hurts whoever fired it, their pets or their team, and of all blocks it breaks only glass.
 * The longer it was charged, the larger it is, the farther its burst reaches and the harder and faster its lightning strikes.
 * With the guidance laser on the rifle it keeps turning towards the point that the shooter looks at.
 * From a rifle with the surge grip everything about it is several times as strong, see {@link #strength}.
 * Overcharged it is red, goes for everything alive but whoever fired it, friends and pets too, and ends in a {@link Shockwave}.
 * A white one does the same ten times as strong, and digs a {@link Crater}.
 */
public final class StormOrb extends Projectile {
    /** What a charge has grown to when it is launched. */
    public enum Heat {
        BLUE, RED, WHITE
    }

    static final ResourceKey<DamageType> DAMAGE = ResourceKey.create(Registries.DAMAGE_TYPE, new ResourceLocation(Ssiar.ID, "storm_orb"));
    public static final ResourceKey<DamageType> RED_BLAST = ResourceKey.create(Registries.DAMAGE_TYPE, new ResourceLocation(Ssiar.ID, "red_blast"));
    private static final DustParticleOptions GLOW = new DustParticleOptions(new Vector3f(0.2F, 0.55F, 1), 3);
    private static final DustParticleOptions RED_GLOW = new DustParticleOptions(new Vector3f(1, 0.12F, 0.08F), 4);
    private static final DustParticleOptions WHITE_GLOW = new DustParticleOptions(new Vector3f(0.92F, 0.97F, 1), 4);
    /** Blocks per tick, and blocks until it bursts by itself. */
    private static final double SPEED = 0.4875, SPEED_RED = SPEED * 6;
    private static final double RANGE = 300, RANGE_STRONG = RANGE * 10;
    /** How far the guidance laser can turn it, in radians per tick. A red one is so fast that this still makes for wide turns. */
    private static final double TURN = Math.toRadians(9), TURN_RED = Math.toRadians(8);
    /** From 0 for a quick shot to 1 for a full charge. Synced, as the renderer needs it too. */
    private static final EntityDataAccessor<Float> POWER = SynchedEntityData.defineId(StormOrb.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Integer> HEAT = SynchedEntityData.defineId(StormOrb.class, EntityDataSerializers.INT);
    /** How many times as strong as one from a rifle without the surge grip. */
    private static final EntityDataAccessor<Integer> STRENGTH = SynchedEntityData.defineId(StormOrb.class, EntityDataSerializers.INT);
    /** Its speed, as the game's own packets can't tell more than 3.9 blocks per tick. */
    private static final EntityDataAccessor<Vector3f> MOTION = SynchedEntityData.defineId(StormOrb.class, EntityDataSerializers.VECTOR3);
    /** Lightning: how far it reaches, how many targets at once, how many strikes a tick and their damage, both without and with a full charge. */
    private static final double REACH = 20;
    private static final int TARGETS = 40, TARGETS_WHITE = 400;
    private static final double ZAP_RATE = 4 / 20.0, ZAP_RATE_FULL = 8 / 20.0, ZAP_RATE_RED = 24 / 20.0;
    private static final float ZAP = 12, ZAP_FULL = 40;
    /** The sound is about this long, so more of them would only pile up. */
    private static final int ZAP_SOUND_EVERY = 5;
    /** The burst does all of this to what the orb touches, and less to others the farther away they are. */
    private static final float BURST = 80;
    private static final double BURST_RADIUS = 17.5, BURST_RADIUS_FULL = BURST_RADIUS * 1.6;
    /** Where it starts, seen from the eyes. */
    private static final double FORWARD = 1.4, RIGHT = 0.3, DOWN = 0.3;
    /** Keeps the land around the orb loaded, as it flies farther than the game runs around a player. It lapses by itself after 5 seconds. */
    private static final TicketType<ChunkPos> TICKET = TicketType.create(Ssiar.ID + ":storm_orb", Comparator.comparingLong(ChunkPos::toLong), 100);
    /** 3 has the orb's own chunk and those next to it running, and two more around them loaded. */
    private static final int TICKET_DISTANCE = 3;
    private static final int TICKET_EVERY = 10;
    /** The same with more land around it, for the shockwave to find something. */
    private static final int TICKET_DISTANCE_RED = 8;
    /** A strong red one goes through 7 chunks a second and may come to land that has to be made first, so it takes less of it along. Where that is not ready yet, the orb waits. */
    private static final int TICKET_DISTANCE_STRONG_RED = 5;

    private List<LivingEntity> targets = List.of();
    private int targetsTick = -1;
    /** Goes up by the rate every tick, and every whole one is a strike. So 8 a second come out right, which are 2.5 ticks apart. */
    private double strikes;
    private ChunkPos lastTicket;
    private double flown;
    /** Bursts after this many blocks, 0 if only at the end of its range. Set by the fire control of the storm scope. */
    private int fuze;
    private int zapSoundTick = -ZAP_SOUND_EVERY;

    public StormOrb(EntityType<? extends StormOrb> type, Level level) {
        super(type, level);
        this.noPhysics = true;
        this.setNoGravity(true);
    }

    public static void launch(LivingEntity shooter, float power, Heat heat, int strength) {
        StormOrb orb = new StormOrb(Ssiar.ORB.get(), shooter.level());
        orb.setOwner(shooter);
        orb.entityData.set(POWER, power);
        orb.entityData.set(HEAT, heat.ordinal());
        orb.entityData.set(STRENGTH, strength);
        Vec3 eye = shooter.getEyePosition();
        Vec3 look = shooter.getLookAngle();
        Vec3 start = eye.add(look.scale(FORWARD)).add(Vec3.directionFromRotation(0, shooter.getYRot() + 90).scale(RIGHT)).subtract(0, DOWN, 0);
        // with a wall right in front of the shooter it starts at the eyes, or it would come out on the other side
        if (shooter.level().clip(new ClipContext(eye, start, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, shooter)).getType() != HitResult.Type.MISS) {
            start = eye;
        }
        double speed = (orb.isRed() ? SPEED_RED : SPEED) * strength * orb.times();
        Vec3 lead = FireControl.lead(shooter, start, speed);
        Vec3 aim = lead == null ? aim(shooter, orb.range()) : lead;
        orb.fuze = FireControl.fuze(shooter);
        Vec3 way = aim.distanceTo(eye) < 3 ? look : aim.subtract(start).normalize();
        orb.setPos(start.x, start.y - orb.getBbHeight() / 2, start.z);
        orb.head(way.scale(speed));
        shooter.level().addFreshEntity(orb);
    }

    private void head(Vec3 motion) {
        this.setDeltaMovement(motion);
        this.entityData.set(MOTION, motion.toVector3f());
    }

    /** The block that the shooter looks at, or a point far away. */
    private static Vec3 aim(LivingEntity shooter, double farthest) {
        Vec3 eye = shooter.getEyePosition();
        Vec3 look = shooter.getLookAngle();
        // only as far as the land is loaded for the shooter, or the game would stop to load the rest
        double range = Math.min(farthest, 16 * (shooter.getServer().getPlayerList().getViewDistance() - 1));
        HitResult seen = shooter.level().clip(new ClipContext(eye, eye.add(look.scale(range)), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, shooter));
        return seen.getType() == HitResult.Type.MISS ? eye.add(look.scale(farthest)) : seen.getLocation();
    }

    /** Turns towards what the shooter looks at right now, be it a block or somebody in front of it. */
    private void steer(Player shooter) {
        Vec3 eye = shooter.getEyePosition();
        Vec3 aim = aim(shooter, this.range());
        EntityHitResult seen = ProjectileUtil.getEntityHitResult(this.level(), shooter, eye, aim, new AABB(eye, aim).inflate(1), this::canTouch, 0.3F);
        Vec3 wanted = (seen == null ? aim : seen.getEntity().getBoundingBox().getCenter()).subtract(this.center());
        Vec3 motion = this.getDeltaMovement();
        if (wanted.lengthSqr() < 1.0E-4) {
            return;
        }
        Vec3 way = motion.normalize();
        Vec3 to = wanted.normalize();
        double angle = Math.acos(Mth.clamp(way.dot(to), -1, 1));
        if (angle < 1.0E-3) {
            return;
        }
        Vec3 side = to.subtract(way.scale(way.dot(to)));
        // straight behind it: any way around will do
        side = side.lengthSqr() < 1.0E-6 ? way.cross(Math.abs(way.y) < 0.9 ? new Vec3(0, 1, 0) : new Vec3(1, 0, 0)).normalize() : side.normalize();
        double turn = Math.min(angle, (this.isRed() ? TURN_RED : TURN) * this.strength() * this.times());
        this.head(way.scale(Math.cos(turn)).add(side.scale(Math.sin(turn))).scale(motion.length()));
    }

    @Override
    protected void defineSynchedData() {
        this.entityData.define(POWER, 0F);
        this.entityData.define(HEAT, 0);
        this.entityData.define(STRENGTH, 1);
        this.entityData.define(MOTION, new Vector3f());
    }

    public float power() {
        return this.entityData.get(POWER);
    }

    /** Overcharged, so a white one is too. */
    public boolean isRed() {
        return this.entityData.get(HEAT) >= Heat.RED.ordinal();
    }

    public boolean isWhite() {
        return this.entityData.get(HEAT) == Heat.WHITE.ordinal();
    }

    /** How many times as strong as a red one. */
    private int times() {
        return Blast.times(this.isWhite());
    }

    public int strength() {
        return this.entityData.get(STRENGTH);
    }

    private double range() {
        return this.strength() > 1 || this.isWhite() ? RANGE_STRONG : RANGE;
    }

    private double reach() {
        return REACH * this.strength() * this.times();
    }

    /** How much larger than one without a charge. */
    public float size() {
        return (1 + 2.08F * this.power()) * (this.isWhite() ? 5 : this.isRed() ? 2 : 1);
    }

    public Vec3 center() {
        return this.position().add(0, this.getBbHeight() / 2, 0);
    }

    @Override
    public void tick() {
        super.tick();
        if (this.level().isClientSide) {
            this.setDeltaMovement(new Vec3(this.entityData.get(MOTION)));
        }
        if (!this.level().isClientSide && this.getOwner() instanceof Player shooter && shooter.level() == this.level() && Ssiar.hasGuidance(shooter.getMainHandItem())) {
            this.steer(shooter);
        }
        Vec3 from = this.center();
        Vec3 step = this.getDeltaMovement();
        if (this.level() instanceof ServerLevel level) {
            if (this.getOwner() == null) {
                // the shooter left, and without them it can't tell friends from enemies
                this.discard();
                return;
            }
            if (this.tickCount % TICKET_EVERY == 1 || !this.chunkPosition().equals(this.lastTicket)) {
                this.lastTicket = this.chunkPosition();
                level.getChunkSource().addRegionTicket(TICKET, this.lastTicket, !this.isRed() ? TICKET_DISTANCE : this.strength() > 1 && !this.isWhite() ? TICKET_DISTANCE_STRONG_RED : TICKET_DISTANCE_RED, this.lastTicket);
            }
            // or it would stop there for good, as nothing keeps the land under it once it is not ticked any more
            if (!level.isPositionEntityTicking(BlockPos.containing(this.position().add(step)))) {
                return;
            }
            double end = this.fuze > 0 ? Math.min(this.fuze, this.range()) : this.range();
            if (this.flown + step.length() > end) {
                step = step.normalize().scale(end - this.flown);
            }
            this.flown += step.length();
            HitResult hit = level.clip(new ClipContext(from, from.add(step), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this));
            Vec3 to = hit.getLocation();
            EntityHitResult touched = ProjectileUtil.getEntityHitResult(level, this, from, to, this.getBoundingBox().expandTowards(step).inflate(this.size()), this::canTouch, 0.45F * this.size());
            if (touched != null) {
                this.burst(level, touched.getLocation(), touched.getEntity());
                return;
            }
            if (hit.getType() != HitResult.Type.MISS || this.flown >= end - 1.0E-6) {
                // a little in front of the wall, which would shield everything otherwise
                this.burst(level, to.subtract(step.normalize().scale(0.1)), null);
                return;
            }
            this.strikes += this.isRed() ? ZAP_RATE_RED : Mth.lerp(this.power(), ZAP_RATE, ZAP_RATE_FULL);
            // the fractions do not add up to exactly 1
            while (this.strikes > 0.999) {
                this.strikes--;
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
        if (this.isRed()) {
            return owner != null && (entity == owner || entity.isPassengerOfSameVehicle(owner));
        }
        return owner != null && Ssiar.isFriend(owner, entity);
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
        return this.level().getEntitiesOfClass(LivingEntity.class, this.getBoundingBox().inflate(this.reach()), entity -> (this.isRed() && !(entity instanceof Player) || entity instanceof Enemy || entity instanceof Player player && !player.isCreative())
                        && entity.isAlive() && !entity.isSpectator() && !(entity instanceof ArmorStand) && !this.isFriend(entity)
                        && entity.getBoundingBox().getCenter().distanceTo(center) < this.reach() + entity.getBbWidth() / 2)
                .stream().sorted(Comparator.comparingDouble(entity -> entity.distanceToSqr(this))).filter(entity -> this.sees(center, entity)).limit(this.isWhite() ? TARGETS_WHITE : TARGETS).toList();
    }

    private boolean sees(Vec3 from, Entity entity) {
        return this.level().clip(new ClipContext(from, entity.getBoundingBox().getCenter(), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, this)).getType() == HitResult.Type.MISS;
    }

    private void zap(ServerLevel level) {
        List<LivingEntity> targets = this.targets();
        for (LivingEntity target : targets) {
            this.strike(level, target, this.strength() * this.times() * Mth.lerp(this.power(), ZAP, ZAP_FULL));
            Vec3 at = target.getBoundingBox().getCenter();
            if (!this.isRed() || this.random.nextInt(4) == 0) {
                level.sendParticles(ParticleTypes.ELECTRIC_SPARK, at.x, at.y, at.z, 6, 0.2, 0.3, 0.2, 0.3);
            }
        }
        if (!targets.isEmpty() && this.tickCount - this.zapSoundTick >= ZAP_SOUND_EVERY) {
            this.zapSoundTick = this.tickCount;
            level.playSound(null, this.getX(), this.getY(), this.getZ(), Ssiar.ZAP.get(), SoundSource.PLAYERS, 1, 0.9F + 0.2F * this.random.nextFloat());
        }
    }

    private void burst(ServerLevel level, Vec3 at, Entity touched) {
        if (this.isRed()) {
            if (touched != null && !(touched instanceof LivingEntity)) {
                this.strike(level, touched, BURST * this.strength() * this.times());
            }
            Shockwave.start(level, this, Blast.of(at, this.strength(), this.isWhite()));
            for (ServerPlayer player : level.players()) {
                show(level, player, ParticleTypes.EXPLOSION_EMITTER, at, 12, 8 * this.strength(), 0);
                show(level, player, ParticleTypes.ELECTRIC_SPARK, at, 400, 4, 5 * this.strength());
                show(level, player, this.isWhite() ? WHITE_GLOW : RED_GLOW, at, 500 * this.strength(), 18 * this.strength(), 0);
            }
            this.discard();
            return;
        }
        double radius = this.strength() * Mth.lerp(this.power(), BURST_RADIUS, BURST_RADIUS_FULL);
        for (Entity entity : level.getEntities(this, this.getBoundingBox().inflate(radius + 1), entity -> entity instanceof LivingEntity && this.canTouch(entity))) {
            double strength = entity == touched ? 1 : 1 - entity.getBoundingBox().getCenter().distanceTo(at) / (radius + entity.getBbWidth() / 2);
            if (strength > 0 && (entity == touched || this.sees(at, entity))) {
                this.strike(level, entity, (float) (BURST * this.strength() * strength));
            }
        }
        if (touched != null && !(touched instanceof LivingEntity)) {
            this.strike(level, touched, BURST * this.strength());
        }
        // what a player shoots at is their choice, but no mob breaks anything
        if (this.getOwner() instanceof Player) {
            Aftermath.breakGlass(level, at, radius);
        }
        // most of a normal spread falls within two and a half times its size, so this fills the radius
        double spread = radius / 2.5;
        float more = (1 + this.power()) * this.strength();
        for (ServerPlayer player : level.players()) {
            show(level, player, ParticleTypes.FLASH, at, 1, 0, 0);
            show(level, player, ParticleTypes.ELECTRIC_SPARK, at, (int) (120 * more), 0.4, 3);
            show(level, player, ParticleTypes.ELECTRIC_SPARK, at, (int) (200 * more), spread, 0.6);
            show(level, player, GLOW, at, (int) (160 * more), spread, 0);
        }
        level.playSound(null, at.x, at.y, at.z, Ssiar.BURST.get(), SoundSource.PLAYERS, more, (1 - 0.25F * this.power()) * (this.strength() > 1 ? 0.8F : 1));
        this.discard();
    }

    /** Seen from afar too, where the game leaves particles out otherwise. */
    private static void show(ServerLevel level, ServerPlayer player, ParticleOptions particle, Vec3 at, int count, double spread, double speed) {
        level.sendParticles(player, particle, true, at.x, at.y, at.z, count, spread, spread, spread, speed);
    }

    private void strike(ServerLevel level, Entity target, float damage) {
        this.hurt(level, target, damage, DAMAGE);
    }

    /** The blast of an overcharged orb, which armor and effects do not help against. */
    void blast(ServerLevel level, Entity target, float damage) {
        this.hurt(level, target, damage, RED_BLAST);
    }

    private void hurt(ServerLevel level, Entity target, float damage, ResourceKey<DamageType> type) {
        DamageSource source = new DamageSource(level.registryAccess().registryOrThrow(Registries.DAMAGE_TYPE).getHolderOrThrow(type), this, this.getOwner());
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
        return distance < 640 * 640;
    }

    /** With the lightning, which can be in view while the orb itself is not. */
    @Override
    public AABB getBoundingBoxForCulling() {
        return this.getBoundingBox().inflate(this.reach());
    }

    /** The game's own packet names the owner. Without it the players' games would draw lightning to the shooter and their friends. */
    @Override
    public void recreateFromPacket(ClientboundAddEntityPacket packet) {
        super.recreateFromPacket(packet);
        this.setDeltaMovement(packet.getXa(), packet.getYa(), packet.getZa());
    }
}
