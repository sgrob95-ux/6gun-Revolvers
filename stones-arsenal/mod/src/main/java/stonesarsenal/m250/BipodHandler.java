package stonesarsenal.m250;

import com.tacz.guns.api.GunProperties;
import com.tacz.guns.api.entity.IGunOperator;
import com.tacz.guns.api.modifier.ParameterizedCachePair;
import com.tacz.guns.resource.modifier.AttachmentCacheProperty;
import com.tacz.guns.resource.modifier.AttachmentPropertyManager;
import com.tacz.guns.resource.pojo.data.attachment.Modifier;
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
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;

import java.util.EnumMap;
import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;

/**
 * Decides when the bipod carries the gun: while crawling, or while standing or crouching still behind a block whose top
 * is within reach of the legs. Both sides run the same test, so nothing has to be sent over the network.
 */
public final class BipodHandler {
    private static final int SETTLE_TICKS = 3;
    private static final double STILL = 0.045;
    private static final float SPREAD = 0.25F;
    private static final float KICK = 0.2F;
    private static final Map<LivingEntity, State> SERVER = new WeakHashMap<>();
    private static final Map<LivingEntity, State> CLIENT = new WeakHashMap<>();

    private static final class State {
        private double x = Double.NaN;
        private double z;
        private int settled;
        private boolean mounted;
        private boolean patched;
        private AttachmentCacheProperty cache;
    }

    private BipodHandler() {
    }

    public static boolean isMounted(LivingEntity entity) {
        State state = (entity.level().isClientSide ? CLIENT : SERVER).get(entity);
        return state != null && state.mounted;
    }

    @SubscribeEvent
    public static void onPlayerTick(TickEvent.PlayerTickEvent event) {
        if (event.phase != TickEvent.Phase.END) {
            return;
        }
        Player player = event.player;
        ItemStack stack = player.getMainHandItem();
        String variant = M250.variant(stack);
        Map<LivingEntity, State> states = player.level().isClientSide ? CLIENT : SERVER;
        if (variant == null) {
            states.remove(player);
            return;
        }
        State state = states.computeIfAbsent(player, key -> new State());
        boolean still = !Double.isNaN(state.x) && Mth.square(player.getX() - state.x) + Mth.square(player.getZ() - state.z) < STILL * STILL;
        state.x = player.getX();
        state.z = player.getZ();
        boolean rest = !M250.isAkimbo(variant) && (isCrawling(player) || still && hasRest(player));
        state.settled = rest ? Math.min(state.settled + 1, SETTLE_TICKS) : 0;
        state.mounted = state.settled == SETTLE_TICKS;
        if (!player.level().isClientSide || player.isLocalPlayer()) {
            steady(player, stack, state);
        }
    }

    private static boolean isCrawling(Player player) {
        return player.getPose() == Pose.SWIMMING && !player.isSwimming() && !player.isInWater() && player.onGround();
    }

    /** Is there something just in front of the player to stand the legs on, with a clear view over it? */
    static boolean hasRest(Player player) {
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

    /** Cuts recoil and spread while mounted by editing TaCZ's property cache, and rebuilds it when the gun is lifted. */
    private static void steady(Player player, ItemStack stack, State state) {
        IGunOperator operator = IGunOperator.fromLivingEntity(player);
        if (operator.getCacheProperty() == null || state.mounted == state.patched && operator.getCacheProperty() == state.cache) {
            return;
        }
        if (state.mounted || state.patched) {
            AttachmentPropertyManager.postChangeEvent(player, stack);
        }
        AttachmentCacheProperty cache = operator.getCacheProperty();
        if (state.mounted) {
            Map<InaccuracyType, Float> spread = new EnumMap<>(InaccuracyType.class);
            cache.getCache(GunProperties.INACCURACY).forEach((type, value) -> spread.put(type, value * SPREAD));
            cache.setCache(GunProperties.INACCURACY, spread);
            ParameterizedCachePair<Float, Float> recoil = cache.getCache(GunProperties.RECOIL);
            float pitch = (float) recoil.left().eval(1);
            float yaw = (float) recoil.right().eval(1);
            cache.setCache(GunProperties.RECOIL, ParameterizedCachePair.of(List.of(times(KICK * pitch)), List.of(times(KICK * yaw)),
                    recoil.left().getDefaultValue(), recoil.right().getDefaultValue()));
        }
        state.cache = cache;
        state.patched = state.mounted;
    }

    private static Modifier times(float factor) {
        Modifier modifier = new Modifier();
        modifier.setPercent(factor - 1);
        return modifier;
    }
}
