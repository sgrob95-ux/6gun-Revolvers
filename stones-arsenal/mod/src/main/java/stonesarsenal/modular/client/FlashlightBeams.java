package stonesarsenal.modular.client;

import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LightBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import stonesarsenal.modular.Modular;

import java.util.HashMap;
import java.util.Iterator;
import java.util.Map;

/**
 * Real light where the flashlights point. Minecraft's invisible light blocks are put into this client's copy of the world only:
 * the server never hears of them, nothing is saved, and they are taken out again as the beam moves on.
 */
final class FlashlightBeams {
    private static final double RANGE = 40;
    /** Flashlights of players further away than this are not worth the work. */
    private static final double SEEN = 64;
    /** Weaker lights along the way, so that the beam does not only light up its end. */
    private static final double SPACING = 6;
    private static final int UPDATE = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE;

    private static final Map<BlockPos, BlockState> REPLACED = new HashMap<>();
    private static ClientLevel world;

    private FlashlightBeams() {
    }

    static void tick() {
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.level != world) {
            REPLACED.clear();
            world = minecraft.level;
        }
        if (world == null || minecraft.player == null) {
            return;
        }
        Map<BlockPos, Integer> wanted = new HashMap<>();
        for (Player player : world.players()) {
            if (!player.isSpectator() && Modular.isLit(player.getMainHandItem()) && player.distanceToSqr(minecraft.player) < SEEN * SEEN) {
                beam(player, wanted);
            }
        }
        wanted.forEach(FlashlightBeams::light);
        for (Iterator<Map.Entry<BlockPos, BlockState>> i = REPLACED.entrySet().iterator(); i.hasNext(); ) {
            Map.Entry<BlockPos, BlockState> entry = i.next();
            if (!wanted.containsKey(entry.getKey())) {
                // somebody may have built there in the meantime
                if (world.getBlockState(entry.getKey()).is(Blocks.LIGHT)) {
                    world.setBlock(entry.getKey(), entry.getValue(), UPDATE);
                }
                i.remove();
            }
        }
    }

    private static void beam(Player player, Map<BlockPos, Integer> wanted) {
        Vec3 eye = player.getEyePosition();
        Vec3 look = player.getLookAngle();
        BlockHitResult hit = world.clip(new ClipContext(eye, eye.add(look.scale(RANGE)), ClipContext.Block.VISUAL, ClipContext.Fluid.NONE, player));
        double end = hit.getType() == HitResult.Type.MISS ? RANGE : hit.getLocation().distanceTo(eye);
        if (hit.getType() != HitResult.Type.MISS) {
            // in the block in front of the surface that was hit
            wanted.merge(hit.getBlockPos().relative(hit.getDirection()).immutable(), 15 - (int) (end / 10), Math::max);
        }
        for (double at = SPACING / 2; at < end - SPACING / 2; at += SPACING) {
            wanted.merge(BlockPos.containing(eye.add(look.scale(at))), 9 - (int) (at / 8), Math::max);
        }
    }

    private static void light(BlockPos pos, int level) {
        BlockState now = world.getBlockState(pos);
        BlockState original = REPLACED.get(pos);
        if (original == null || !now.is(Blocks.LIGHT)) {
            // real light blocks of a map stay as they are
            if (!now.isAir() && now != Blocks.WATER.defaultBlockState()) {
                REPLACED.remove(pos);
                return;
            }
            original = now;
        }
        BlockState light = Blocks.LIGHT.defaultBlockState().setValue(LightBlock.LEVEL, level).setValue(LightBlock.WATERLOGGED, !original.isAir());
        if (now != light) {
            world.setBlock(pos, light, UPDATE);
        }
        REPLACED.put(pos, original);
    }
}
