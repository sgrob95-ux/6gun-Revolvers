package stonesarsenal.mixin.ssiar;

import net.minecraft.server.level.ChunkHolder;
import net.minecraft.server.level.ChunkMap;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Invoker;

/** All chunks that the server has, to find the ones a blast has got to. */
@Mixin(ChunkMap.class)
public interface ChunkMapAccessor {
    @Invoker(value = "m_140416_", remap = false)
    Iterable<ChunkHolder> ssiar$chunks();
}
