package stonesarsenal.mixin.ssiar;

import com.tacz.guns.resource.pojo.data.gun.GunData;
import com.tacz.guns.util.AttachmentDataUtils;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import stonesarsenal.ssiar.Ssiar;

/** TaCZ only knows three magazine sizes per gun, and the cells take all of them. A grip does not change any of them either. */
@Mixin(value = AttachmentDataUtils.class, remap = false)
public abstract class AttachmentDataUtilsMixin {
    @Inject(method = "getAmmoCountWithAttachment", at = @At("RETURN"), cancellable = true, remap = false)
    private static void ssiar$rounds(ItemStack gun, GunData data, CallbackInfoReturnable<Integer> info) {
        if (Ssiar.isSsiar(gun)) {
            info.setReturnValue(Ssiar.magazine(gun, info.getReturnValue()));
        }
    }
}
