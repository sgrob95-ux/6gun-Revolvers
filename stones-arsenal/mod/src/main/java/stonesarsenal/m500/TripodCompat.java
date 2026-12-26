package stonesarsenal.m500;

import com.mojang.logging.LogUtils;
import com.tacz.guns.api.event.common.EntityHurtByGunEvent;
import com.tacz.guns.entity.EntityKineticBullet;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.entity.PartEntity;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.EntityJoinLevelEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.registries.ForgeRegistries;
import org.slf4j.Logger;
import stonesarsenal.ArsenalConfig;

import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.List;

/**
 * Lets the M500 take down the great tripod of "Ground Zero - Tripods Of Apocalypse" (mod id tripode).
 * Its shield throws every bullet back; only that mod's own shell gets through. A round of the M500 does what that shell does,
 * and then flies on into the machine.
 * <p>
 * This mod does not depend on the other one: nothing here names its classes, they are looked up by name, and only when it is installed.
 * If a later version of it looks different, the rifle stays a normal rifle.
 */
final class TripodCompat {
    private static final Logger LOGGER = LogUtils.getLogger();
    private static final ResourceLocation TRIPOD = new ResourceLocation("tripode", "tripode");
    /** Persistent data of a round: it has burst a shield, and the tripod it has already hurt. */
    private static final String SLOWED = "stonesarsenal:burst_shield";
    private static final String HURT = "stonesarsenal:hurt_tripod";
    /** The shield reaches 75 blocks from the tripod. */
    private static final double SEARCH = 100;

    private static final List<EntityKineticBullet> FLYING = new ArrayList<>();
    private static Method hasShield;
    private static Method bringDown;
    private static Method frame;
    private static Method entry;
    private static EntityType<?> tripod;

    private TripodCompat() {
    }

    static void setup() {
        try {
            Class<?> shield = Class.forName("com.dadjo.tripode.entity.Shield");
            Class<?> machine = Class.forName("com.dadjo.tripode.entity.TripodEntity");
            hasShield = method(shield, "has", machine);
            bringDown = method(shield, "bringDown", ServerLevel.class, machine, Vec3.class, Entity.class);
            frame = method(shield, "frame", machine);
            entry = method(shield, "entry", frame.getReturnType(), Vec3.class, Vec3.class);
        } catch (ReflectiveOperationException | RuntimeException | LinkageError e) {
            LOGGER.warn("This version of the tripod mod is not known to Stone's Arsenal, so the M500 cannot break tripod shields", e);
            return;
        }
        MinecraftForge.EVENT_BUS.register(TripodCompat.class);
    }

    private static Method method(Class<?> owner, String name, Class<?>... parameters) throws ReflectiveOperationException {
        Method method = owner.getDeclaredMethod(name, parameters);
        method.setAccessible(true);
        return method;
    }

    /** A tripod looks one tick ahead for anything flying at its shield, so the round has to be there first: when it is fired... */
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void onJoin(EntityJoinLevelEvent event) {
        if (event.getLevel() instanceof ServerLevel level && event.getEntity() instanceof EntityKineticBullet round && M500.RIFLE.equals(round.getGunId())) {
            FLYING.add(round);
            // a new round has no last position yet, only 0 0 0, and the tripod would take the way from there for a way through its shield
            round.setOldPosAndRot();
            burstShieldAhead(level, round);
        }
    }

    /** ...and before anything moves in each tick after that. */
    @SubscribeEvent
    public static void onLevelTick(TickEvent.LevelTickEvent event) {
        if (event.phase != TickEvent.Phase.START || !(event.level instanceof ServerLevel level) || FLYING.isEmpty()) {
            return;
        }
        FLYING.removeIf(Entity::isRemoved);
        for (EntityKineticBullet round : List.copyOf(FLYING)) {
            if (round.level() == level) {
                burstShieldAhead(level, round);
            }
        }
    }

    // getEntities also gives the parts of a tripod, which have the same type
    private static void burstShieldAhead(ServerLevel level, EntityKineticBullet round) {
        Vec3 from = round.position();
        // the tripod adds this tick's movement to where the round is after its own move, so two steps are looked at
        Vec3 to = from.add(round.getDeltaMovement().scale(2));
        for (Entity machine : level.getEntities(tripodType(), round.getBoundingBox().expandTowards(to.subtract(from)).inflate(SEARCH),
                entity -> !(entity instanceof PartEntity) && entity.isAlive())) {
            try {
                if (!(boolean) hasShield.invoke(null, machine)) {
                    continue;
                }
                Vec3 at = (Vec3) entry.invoke(null, frame.invoke(null, machine), from, to);
                if (at != null && level.clip(new ClipContext(from, at, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, round)).getType() == HitResult.Type.MISS) {
                    burst(level, round, machine, at);
                }
            } catch (ReflectiveOperationException | RuntimeException e) {
                LOGGER.warn("Could not break the shield of a tripod", e);
            }
        }
    }

    private static void burst(ServerLevel level, EntityKineticBullet round, Entity machine, Vec3 at) throws ReflectiveOperationException {
        bringDown.invoke(null, level, machine, at, round.getOwner());
        round.getPersistentData().putBoolean(SLOWED, true);
    }

    /** The round goes through many boxes of one tripod but counts once. The legs count as well, although other weapons cannot hurt them. */
    @SubscribeEvent
    public static void onHit(EntityHurtByGunEvent.Pre event) {
        Entity hit = event.getHurtEntity();
        if (!event.getLogicalSide().isServer() || hit == null || !M500.RIFLE.equals(event.getGunId()) || !(event.getBullet() instanceof EntityKineticBullet round)) {
            return;
        }
        Entity machine = hit instanceof PartEntity<?> part ? part.getParent() : hit;
        if (machine.getType() != tripodType() || !(machine.level() instanceof ServerLevel level)) {
            return;
        }
        try {
            // fired from inside the shield
            if ((boolean) hasShield.invoke(null, machine)) {
                burst(level, round, machine, round.position());
            }
        } catch (ReflectiveOperationException | RuntimeException e) {
            LOGGER.warn("Could not break the shield of a tripod", e);
        }
        CompoundTag data = round.getPersistentData();
        // the boxes of the shield cannot be hit any more once it is down
        if (!hit.isPickable() || data.contains(HURT) && data.getInt(HURT) == machine.getId()) {
            event.setCanceled(true);
            return;
        }
        data.putInt(HURT, machine.getId());
        event.setHurtEntity(machine);
        event.setHeadshot(false);
        if (data.getBoolean(SLOWED)) {
            event.setBaseAmount(event.getBaseAmount() * (1 - ArsenalConfig.SHIELD_LOSS.get().floatValue()));
        }
    }

    private static EntityType<?> tripodType() {
        if (tripod == null) {
            tripod = ForgeRegistries.ENTITY_TYPES.getValue(TRIPOD);
        }
        return tripod;
    }
}
