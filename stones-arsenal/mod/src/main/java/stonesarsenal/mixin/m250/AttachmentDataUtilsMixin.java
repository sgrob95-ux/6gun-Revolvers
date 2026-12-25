package stonesarsenal.mixin.m250;

import com.tacz.guns.resource.pojo.data.gun.GunData;
import com.tacz.guns.util.AttachmentDataUtils;
import stonesarsenal.m250.M250;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** TaCZ only knows three magazine sizes per gun; the two oversized ones bring their own count. */
@Mixin(value = AttachmentDataUtils.class, remap = false)
public abstract class AttachmentDataUtilsMixin {
    @Inject(method = "getAmmoCountWithAttachment", at = @At("HEAD"), cancellable = true, remap = false)
    private static void m250$bigMagazines(ItemStack gun, GunData data, CallbackInfoReturnable<Integer> info) {
        int rounds = M250.isM250(gun) ? M250.bigMagazine(gun) : 0;
        if (rounds > 0) {
            info.setReturnValue(rounds);
        }
    }
}
