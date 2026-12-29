package stonesarsenal.mixin.mag2500;

import com.tacz.guns.entity.EntityKineticBullet;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import stonesarsenal.ArsenalConfig;
import stonesarsenal.mag2500.Tunnel;

/** The 2.500 Magnum's rounds break through a line of blocks. */
@Mixin(value = EntityKineticBullet.class, remap = false)
public abstract class TunnelMixin {
    /** Blocks this round can still break; -1 before its first tick. */
    @Unique
    private int mag2500$left = -1;

    @Inject(method = "onBulletTick", at = @At("HEAD"), remap = false)
    private void mag2500$dig(CallbackInfo info) {
        EntityKineticBullet bullet = (EntityKineticBullet) (Object) this;
        if (mag2500$left != 0 && Tunnel.digs(bullet)) {
            mag2500$left = Tunnel.dig(bullet, mag2500$left < 0 ? ArsenalConfig.TUNNEL.get() : mag2500$left);
        }
    }
}
