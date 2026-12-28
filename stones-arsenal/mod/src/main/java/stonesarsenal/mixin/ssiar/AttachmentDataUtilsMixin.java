package stonesarsenal.mixin.ssiar;

import com.tacz.guns.resource.pojo.data.gun.GunData;
import com.tacz.guns.util.AttachmentDataUtils;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import stonesarsenal.ssiar.Ssiar;

/** TaCZ only knows three magazine sizes per gun, and the cells take all of them. */
@Mixin(value = AttachmentDataUtils.class, remap = false)
public abstract class AttachmentDataUtilsMixin {
    @Inject(method = "getAmmoCountWithAttachment", at = @At("HEAD"), cancellable = true, remap = false)
    private static void ssiar$drum(ItemStack gun, GunData data, CallbackInfoReturnable<Integer> info) {
        if (Ssiar.hasDrum(gun)) {
            info.setReturnValue(Ssiar.DRUM_ROUNDS);
        }
    }
}
