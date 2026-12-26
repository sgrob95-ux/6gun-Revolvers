package stonesarsenal.mixin.swarm;

import com.tacz.guns.entity.EntityKineticBullet;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import stonesarsenal.swarm.Homing;

/** Homing missiles turn at the start of each tick, before TaCZ looks for what is in their way. */
@Mixin(value = EntityKineticBullet.class, remap = false)
public abstract class EntityKineticBulletMixin {
    @Inject(method = "onBulletTick", at = @At("HEAD"), remap = false)
    private void swarm$steer(CallbackInfo info) {
        Homing.steer((EntityKineticBullet) (Object) this);
    }
}
