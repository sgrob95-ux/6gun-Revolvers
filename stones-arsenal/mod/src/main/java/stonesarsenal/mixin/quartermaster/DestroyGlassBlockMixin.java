package stonesarsenal.mixin.quartermaster;

import com.tacz.guns.api.event.server.AmmoHitBlockEvent;
import com.tacz.guns.event.ammo.DestroyGlassBlock;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import stonesarsenal.quartermaster.QuartermasterFight;

/** TaCZ lets bullets break glass. Those of the boss do not. */
@Mixin(value = DestroyGlassBlock.class, remap = false)
public abstract class DestroyGlassBlockMixin {
    @Inject(method = "onAmmoHitBlock", at = @At("HEAD"), cancellable = true, remap = false)
    private static void quartermaster$keepGlass(AmmoHitBlockEvent event, CallbackInfo info) {
        if (QuartermasterFight.isHis(event.getAmmo())) {
            info.cancel();
        }
    }
}
