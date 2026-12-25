package stonesarsenal.mixin.m150;

import com.tacz.guns.client.resource.pojo.display.attachment.ScopeLensConfig;
import com.tacz.guns.client.renderer.scope.ScopeVisionMode;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import stonesarsenal.m150.client.ScopeHandler;

/** A TaCZ scope is always thermal or never; the 1-48x scope can be switched. */
@Mixin(value = ScopeLensConfig.class, remap = false)
public abstract class ScopeLensConfigMixin {
    @Inject(method = "getVisionMode", at = @At("HEAD"), cancellable = true, remap = false)
    private void m150$switchThermal(CallbackInfoReturnable<ScopeVisionMode> info) {
        if (ScopeHandler.isThermalOff((ScopeLensConfig) (Object) this)) {
            info.setReturnValue(ScopeVisionMode.NORMAL);
        }
    }
}
