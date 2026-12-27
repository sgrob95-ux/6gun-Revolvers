package stonesarsenal.ssiar;

import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageType;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import stonesarsenal.quartermaster.Quartermaster;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * What the SSIAR does with {@link Cell#THROWER}: a stream of lightning that goes through everything alive in front of the shooter. The floor does not end it.
 * There it goes on in waves: arcs jump off the floor, come down farther on and jump off again, over steps and up walls. TaCZ calls it a shot, ten times a second.
 */
public final class LightningThrower {
    private static final ResourceKey<DamageType> DAMAGE = ResourceKey.create(Registries.DAMAGE_TYPE, new ResourceLocation(Ssiar.ID, "thrower"));
    public static final double RANGE = 42;
    /** Radius of the stream at the muzzle, and how much wider it gets with every block. */
    private static final double WIDTH = 0.5, WIDENING = 0.07;
    /** Of every pulse to everything in the stream, and of every wave to everything it passes. */
    private static final float STREAM_DAMAGE = 8, WAVE_DAMAGE = 10;
    /** Every pulse of a player starts a wave when it hits a surface. Of the Quartermaster it is only every so many, as he never lets go of the trigger. */
    private static final int BOSS_WAVE_EVERY = 3;
    /** Jumps of a wave, their length, and the ticks until the next one. The renderer uses the same. */
    public static final int HOPS = 10;
    private static final double HOP = 4.4;
    public static final int HOP_TICKS = 3;
    /** How far from an arc it still strikes. */
    private static final double ARC_REACH = 1.2;
    /** Lanes of a wave: they fan out ahead when the stream comes in flat, and go all around when it points straight at the surface. */
    private static final int LANES = 9, LANES_AROUND = 18;
    private static final double FAN = Math.toRadians(28);
    /** What is left of the speed of whatever is struck. */
    private static final double STUN = 0.5;

    /** Where an arc touches a surface, and which way that faces. */
    public record Landing(Vec3 at, Direction face) {
        private Vec3 up() {
            return Vec3.atLowerCornerOf(this.face.getNormal());
        }
    }

    private static final List<Wave> WAVES = new ArrayList<>();

    private static final class Wave {
        private final LivingEntity shooter;
        private final List<List<Landing>> lanes;
        private final Set<Entity> struck = new HashSet<>();
        private int ticks;

        private Wave(LivingEntity shooter, List<List<Landing>> lanes) {
            this.shooter = shooter;
            this.lanes = lanes;
        }
    }

    private LightningThrower() {
    }

    static void pulse(LivingEntity shooter) {
        ServerLevel level = (ServerLevel) shooter.level();
        SsiarNetwork.sendStream(shooter);
        Vec3 look = shooter.getLookAngle();
        HitResult end = end(shooter, look);
        for (LivingEntity target : targets(shooter, look, end.getLocation())) {
            strike(level, shooter, target, STREAM_DAMAGE);
        }
        if (end instanceof BlockHitResult hit && hit.getType() == HitResult.Type.BLOCK && (!(shooter instanceof Quartermaster) || shooter.getRandom().nextInt(BOSS_WAVE_EVERY) == 0)) {
            List<List<Landing>> lanes = lanes(level, shooter, look, new Landing(hit.getLocation(), hit.getDirection()));
            if (!lanes.isEmpty()) {
                WAVES.add(new Wave(shooter, lanes));
                SsiarNetwork.sendArcs(shooter, lanes);
            }
        }
    }

    /** Where the stream itself ends. */
    public static HitResult end(LivingEntity shooter, Vec3 look) {
        Vec3 eye = shooter.getEyePosition();
        return clip(shooter.level(), shooter, eye, eye.add(look.scale(RANGE)));
    }

    private static BlockHitResult clip(Level level, Entity shooter, Vec3 from, Vec3 to) {
        return level.clip(new ClipContext(from, to, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, shooter));
    }

    /** What the stream goes through. The renderer asks the same, so the lightning is seen where the damage is. */
    public static List<LivingEntity> targets(LivingEntity shooter, Vec3 look, Vec3 end) {
        Vec3 eye = shooter.getEyePosition();
        double length = end.distanceTo(eye);
        return shooter.level().getEntitiesOfClass(LivingEntity.class, new AABB(eye, end).inflate(WIDTH + WIDENING * RANGE), entity -> {
            if (!canStrike(shooter, entity)) {
                return false;
            }
            Vec3 center = entity.getBoundingBox().getCenter();
            double along = Mth.clamp(center.subtract(eye).dot(look), 0, length);
            return distance(entity.getBoundingBox(), eye.add(look.scale(along))) < WIDTH + WIDENING * along
                    && clip(shooter.level(), shooter, eye, center).getType() == HitResult.Type.MISS;
        });
    }

    private static boolean canStrike(LivingEntity shooter, LivingEntity entity) {
        return entity.isAlive() && !entity.isSpectator() && !(entity instanceof ArmorStand) && !(entity instanceof Player player && player.isCreative()) && !Ssiar.isFriend(shooter, entity);
    }

    private static double distance(AABB box, Vec3 point) {
        return point.distanceTo(new Vec3(Mth.clamp(point.x, box.minX, box.maxX), Mth.clamp(point.y, box.minY, box.maxY), Mth.clamp(point.z, box.minZ, box.maxZ)));
    }

    private static List<List<Landing>> lanes(Level level, LivingEntity shooter, Vec3 look, Landing start) {
        RandomSource random = shooter.getRandom();
        Vec3 up = start.up();
        Vec3 along = look.subtract(up.scale(look.dot(up)));
        double flat = along.length();
        Vec3 ahead = flat > 0.05 ? along.normalize() : up.cross(Math.abs(up.y) > 0.5 ? new Vec3(1, 0, 0) : new Vec3(0, 1, 0)).normalize();
        Vec3 aside = up.cross(ahead);
        double steep = (1 - flat) * (1 - flat);
        int count = (int) Math.round(Mth.lerp(steep, LANES, LANES_AROUND));
        double fan = Mth.lerp(steep, FAN, Math.PI * (count - 1) / count);
        List<List<Landing>> lanes = new ArrayList<>();
        for (int i = 0; i < count; i++) {
            double angle = fan * (2.0 * i / (count - 1) - 1) + (random.nextDouble() - 0.5) * 0.3;
            List<Landing> lane = lane(level, shooter, start, ahead.scale(Math.cos(angle)).add(aside.scale(Math.sin(angle))), random);
            if (lane.size() > 1) {
                lanes.add(lane);
            }
        }
        return lanes;
    }

    private static List<Landing> lane(Level level, LivingEntity shooter, Landing start, Vec3 way, RandomSource random) {
        List<Landing> lane = new ArrayList<>(List.of(start));
        Landing from = start;
        for (int i = 0; i < HOPS; i++) {
            Vec3 up = from.up();
            Vec3 foot = from.at.add(up.scale(0.05));
            Vec3 top = clip(level, shooter, foot, foot.add(up.scale(1.1))).getLocation().subtract(up.scale(0.05));
            Vec3 over = top.add(way.scale(HOP * (0.8 + 0.4 * random.nextDouble())));
            BlockHitResult hit = clip(level, shooter, top, over);
            if (hit.getType() == HitResult.Type.MISS) {
                hit = clip(level, shooter, over, over.subtract(up.scale(4)));
            }
            if (hit.getType() == HitResult.Type.MISS || hit.isInside()) {
                break;
            }
            Landing next = new Landing(hit.getLocation(), hit.getDirection());
            Vec3 on = way.subtract(next.up().scale(way.dot(next.up())));
            // straight into a wall: up along it
            way = on.length() > 0.2 ? on.normalize() : up;
            lane.add(next);
            from = next;
        }
        return lane;
    }

    /** The way of an arc, from 0 at one landing to 1 at the next. */
    public static Vec3 point(Landing from, Landing to, double part) {
        double height = 0.3 + 0.3 * from.at.distanceTo(to.at);
        Vec3 up = from.up().add(to.up()).normalize();
        return from.at.lerp(to.at, part).add(up.scale(4 * height * part * (1 - part)));
    }

    @SubscribeEvent
    public static void onServerTick(TickEvent.ServerTickEvent event) {
        if (event.phase == TickEvent.Phase.END) {
            WAVES.removeIf(LightningThrower::advance);
        }
    }

    /** Returns true when the wave is over. */
    private static boolean advance(Wave wave) {
        int hop = wave.ticks / HOP_TICKS;
        if (hop >= HOPS || wave.shooter.isRemoved()) {
            return true;
        }
        if (wave.ticks++ % HOP_TICKS != 0) {
            return false;
        }
        ServerLevel level = (ServerLevel) wave.shooter.level();
        for (List<Landing> lane : wave.lanes) {
            if (hop + 1 >= lane.size()) {
                continue;
            }
            for (double part = 0; part <= 1; part += 0.25) {
                Vec3 at = point(lane.get(hop), lane.get(hop + 1), part);
                for (LivingEntity target : level.getEntitiesOfClass(LivingEntity.class, new AABB(at, at).inflate(ARC_REACH), entity -> canStrike(wave.shooter, entity))) {
                    if (wave.struck.add(target)) {
                        strike(level, wave.shooter, target, WAVE_DAMAGE);
                    }
                }
            }
        }
        return false;
    }

    private static void strike(ServerLevel level, LivingEntity shooter, LivingEntity target, float damage) {
        DamageSource source = new DamageSource(level.registryAccess().registryOrThrow(Registries.DAMAGE_TYPE).getHolderOrThrow(DAMAGE), shooter);
        Vec3 motion = target.getDeltaMovement();
        // or the short protection after every hit would swallow most of it
        target.invulnerableTime = 0;
        target.hurt(source, damage);
        // a push with every pulse would throw it out of the stream, so instead it is held back
        target.setDeltaMovement(motion.multiply(STUN, 1, STUN));
    }

    @SubscribeEvent
    public static void onStopped(ServerStoppedEvent event) {
        WAVES.clear();
    }
}
