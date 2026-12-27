package stonesarsenal.mixin.xm29;

import com.tacz.guns.entity.EntityKineticBullet;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import stonesarsenal.xm29.Airburst;

/** The XM29's grenades burst at the locked range, at the exact spot in the middle of a tick. */
@Mixin(value = EntityKineticBullet.class, remap = false)
public abstract class AirburstMixin {
    @Inject(method = "onBulletTick", at = @At("HEAD"), cancellable = true, remap = false)
    private void xm29$burst(CallbackInfo info) {
        if (Airburst.burst((EntityKineticBullet) (Object) this)) {
            info.cancel();
        }
    }
}
