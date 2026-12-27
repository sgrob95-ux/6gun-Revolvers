package stonesarsenal.bipod;

import com.tacz.guns.api.GunProperties;
import com.tacz.guns.api.entity.IGunOperator;
import com.tacz.guns.api.modifier.ParameterizedCachePair;
import com.tacz.guns.resource.modifier.AttachmentCacheProperty;
import com.tacz.guns.resource.modifier.AttachmentPropertyManager;
import com.tacz.guns.resource.pojo.data.attachment.Modifier;
import com.tacz.guns.resource.pojo.data.gun.GunRecoilPushData;
import com.tacz.guns.resource.pojo.data.gun.InaccuracyType;
import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.DistExecutor;
import stonesarsenal.bipod.client.BipodClient;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;
import java.util.function.Predicate;

/**
 * Decides when the bipod carries the gun: while crawling, or while standing or crouching still behind a block whose top
 * is within reach of the legs. A {@link GunRest} carries it as well. Both sides run the same test, so nothing has to be sent over the network.
 */
public final class BipodHandler {
    private static final int SETTLE_TICKS = 3;
    private static final double STILL = 0.045;
    private static final List<Bipod> BIPODS = new ArrayList<>();
    private static final Map<LivingEntity, State> SERVER = new WeakHashMap<>();
    private static final Map<LivingEntity, State> CLIENT = new WeakHashMap<>();

    private static final class State {
        private double x = Double.NaN;
        private double z;
        private int settled;
        private boolean mounted;
        private float spread = 1;
        private float kick = 1;
        private AttachmentCacheProperty cache;
    }

    /**
     * A gun with a bipod.
     *
     * @param namespace of the gun: names the animation inputs (namespace_bipod_down / _up) and the messages (namespace.bipod.down / .up)
     * @param fits      whether this stack is that gun
     * @param spread    what is left of the spread while the bipod carries the gun
     * @param kick      what is left of the recoil
     * @param legs      false for a gun without a bipod of its own, which only a {@link GunRest} can carry
     */
    public record Bipod(String namespace, Predicate<ItemStack> fits, float spread, float kick, boolean legs) {
        public Bipod(String namespace, Predicate<ItemStack> fits, float spread, float kick) {
            this(namespace, fits, spread, kick, true);
        }

        public static Bipod restOnly(String namespace, Predicate<ItemStack> fits) {
            return new Bipod(namespace, fits, 1, 1, false);
        }
    }

    private BipodHandler() {
    }

    /** Called once by every gun that has a bipod. */
    public static void add(Bipod bipod) {
        if (BIPODS.isEmpty()) {
            MinecraftForge.EVENT_BUS.register(BipodHandler.class);
            DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () -> MinecraftForge.EVENT_BUS.register(BipodClient.class));
        }
        BIPODS.add(bipod);
    }

    /** The bipod of the gun in this stack, or null. */
    public static Bipod of(ItemStack stack) {
        for (Bipod bipod : BIPODS) {
            if (bipod.fits.test(stack)) {
                return bipod;
            }
        }
        return null;
    }

    public static boolean isMounted(LivingEntity entity) {
        State state = (entity.level().isClientSide ? CLIENT : SERVER).get(entity);
        return state != null && state.mounted;
    }

    /** Does it stand on its own legs, and not on something the player rides? */
    public static boolean isOnLegs(LivingEntity entity) {
        return isMounted(entity) && GunRest.of(entity) == null;
    }

    @SubscribeEvent
    public static void onPlayerTick(TickEvent.PlayerTickEvent event) {
        if (event.phase != TickEvent.Phase.END) {
            return;
        }
        Player player = event.player;
        ItemStack stack = player.getMainHandItem();
        Bipod bipod = of(stack);
        Map<LivingEntity, State> states = player.level().isClientSide ? CLIENT : SERVER;
        if (bipod == null) {
            states.remove(player);
            return;
        }
        State state = states.computeIfAbsent(player, key -> new State());
        boolean still = !Double.isNaN(state.x) && Mth.square(player.getX() - state.x) + Mth.square(player.getZ() - state.z) < STILL * STILL;
        state.x = player.getX();
        state.z = player.getZ();
        boolean rest = bipod.legs && (isCrawling(player) || still && hasRest(player));
        state.settled = rest ? Math.min(state.settled + 1, SETTLE_TICKS) : 0;
        GunRest stand = GunRest.of(player);
        state.mounted = stand != null || state.settled == SETTLE_TICKS;
        if (!player.level().isClientSide || player.isLocalPlayer()) {
            float spread = stand != null ? stand.spread() : state.mounted ? bipod.spread : 1;
            float kick = stand != null ? stand.kick() : state.mounted ? bipod.kick : 1;
            steady(player, stack, spread, kick, state);
        }
    }

    private static boolean isCrawling(Player player) {
        return player.getPose() == Pose.SWIMMING && !player.isSwimming() && !player.isInWater() && player.onGround();
    }

    /** Is there something just in front of the player to stand the legs on, with a clear view over it? */
    private static boolean hasRest(Player player) {
        if (!player.onGround() || player.isPassenger() || player.isSprinting() || Math.abs(player.getXRot()) > 40F) {
            return false;
        }
        Level level = player.level();
        Vec3 eye = player.getEyePosition();
        Vec3 ahead = Vec3.directionFromRotation(0, player.getYRot());
        boolean found = false;
        for (double reach = 0.45; reach < 1.2 && !found; reach += 0.1) {
            double top = surface(level, eye.x + ahead.x * reach, eye.z + ahead.z * reach, eye.y);
            found = top <= eye.y - 0.08 && top >= eye.y - 1.0 && top > player.getY() + 0.3;
        }
        return found && level.clip(new ClipContext(eye, eye.add(ahead.scale(1.6)), ClipContext.Block.COLLIDER,
                ClipContext.Fluid.NONE, player)).getType() == HitResult.Type.MISS;
    }

    /** Height of the highest solid surface below eyeY in the block column at x, z. */
    private static double surface(Level level, double x, double z, double eyeY) {
        double top = Double.NEGATIVE_INFINITY;
        for (int y = Mth.floor(eyeY); y >= Mth.floor(eyeY - 1.6) && top == Double.NEGATIVE_INFINITY; y--) {
            BlockPos pos = BlockPos.containing(x, y, z);
            BlockState block = level.getBlockState(pos);
            double lx = x - pos.getX();
            double lz = z - pos.getZ();
            for (AABB box : block.getCollisionShape(level, pos).toAabbs()) {
                if (lx >= box.minX && lx <= box.maxX && lz >= box.minZ && lz <= box.maxZ && y + box.maxY < eyeY) {
                    top = Math.max(top, y + box.maxY);
                }
            }
        }
        return top;
    }

    /** Cuts recoil and spread to these parts of the normal ones, and the push to nothing, by editing TaCZ's property cache, and rebuilds it when the gun is lifted. */
    private static void steady(Player player, ItemStack stack, float spread, float kick, State state) {
        IGunOperator operator = IGunOperator.fromLivingEntity(player);
        if (operator.getCacheProperty() == null || spread == state.spread && kick == state.kick && operator.getCacheProperty() == state.cache) {
            return;
        }
        if (spread != 1 || kick != 1 || state.spread != 1 || state.kick != 1) {
            AttachmentPropertyManager.postChangeEvent(player, stack);
        }
        AttachmentCacheProperty cache = operator.getCacheProperty();
        if (spread != 1 || kick != 1) {
            Map<InaccuracyType, Float> cone = new EnumMap<>(InaccuracyType.class);
            cache.getCache(GunProperties.INACCURACY).forEach((type, value) -> cone.put(type, value * spread));
            cache.setCache(GunProperties.INACCURACY, cone);
            cache.setCache(GunProperties.RECOIL_PUSH, new GunRecoilPushData());
            ParameterizedCachePair<Float, Float> recoil = cache.getCache(GunProperties.RECOIL);
            float pitch = (float) recoil.left().eval(1);
            float yaw = (float) recoil.right().eval(1);
            cache.setCache(GunProperties.RECOIL, ParameterizedCachePair.of(List.of(times(kick * pitch)), List.of(times(kick * yaw)),
                    recoil.left().getDefaultValue(), recoil.right().getDefaultValue()));
        }
        state.cache = cache;
        state.spread = spread;
        state.kick = kick;
    }

    private static Modifier times(float factor) {
        Modifier modifier = new Modifier();
        modifier.setPercent(factor - 1);
        return modifier;
    }
}
