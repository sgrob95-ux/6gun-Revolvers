package stonesarsenal.mag2500;

import com.tacz.guns.entity.EntityKineticBullet;
import com.tacz.guns.util.block.BlockRayTrace;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.level.BlockEvent;

/** A 2.500 Magnum round breaks the blocks in its way and flies on. Only a player's round: the boss must not shoot houses to pieces. */
public final class Tunnel {
    private static final ResourceLocation GUN = new ResourceLocation("mag2500", "mag2500");

    private Tunnel() {
    }

    public static boolean digs(EntityKineticBullet bullet) {
        return !bullet.level().isClientSide && GUN.equals(bullet.getGunId()) && bullet.getOwner() instanceof ServerPlayer;
    }

    /** Clears what the round would hit in this tick, before it looks for hits, so that it also finds mobs behind the wall. Returns how many blocks it can still break. */
    public static int dig(EntityKineticBullet bullet, int left) {
        Level level = bullet.level();
        ServerPlayer player = (ServerPlayer) bullet.getOwner();
        Vec3 from = bullet.position(), to = from.add(bullet.getDeltaMovement());
        while (left > 0) {
            BlockHitResult hit = BlockRayTrace.rayTraceBlocks(level, new ClipContext(from, to, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, bullet));
            if (hit.getType() == HitResult.Type.MISS) {
                return left;
            }
            if (!breakBlock(level, hit.getBlockPos(), player)) {
                return 0;
            }
            left--;
        }
        return 0;
    }

    private static boolean breakBlock(Level level, BlockPos pos, ServerPlayer player) {
        BlockState state = level.getBlockState(pos);
        // Bedrock and the like, adventure mode, spawn protection, and claims of other mods, which listen to the event.
        return state.getDestroySpeed(level, pos) >= 0 && level.mayInteract(player, pos)
                && !player.blockActionRestricted(level, pos, player.gameMode.getGameModeForPlayer())
                && !MinecraftForge.EVENT_BUS.post(new BlockEvent.BreakEvent(level, pos, state, player))
                && level.destroyBlock(pos, !player.isCreative(), player);
    }
}
