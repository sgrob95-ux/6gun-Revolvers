package stonesarsenal.mixin.m150;

import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import stonesarsenal.m150.client.ScopeHandler;

/** Minecraft stops drawing a mob at about 65 blocks, far too close for this scope. Looking through it, the limit grows with the zoom. */
@Mixin(value = Entity.class, remap = false)
public abstract class EntityMixin {
    /** shouldRenderAtSqrDistance, by the name it has in the released game. */
    @ModifyVariable(method = "m_6783_", at = @At("HEAD"), argsOnly = true, remap = false)
    private double m150$seeFar(double squaredDistance) {
        double reach = ScopeHandler.reach();
        return squaredDistance / (reach * reach);
    }
}
