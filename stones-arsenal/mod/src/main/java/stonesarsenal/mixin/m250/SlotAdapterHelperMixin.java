package stonesarsenal.mixin.m250;

import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.util.SlotAdapterHelper;
import stonesarsenal.m250.M250;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** The M250 takes every attachment that exists, whichever pack it comes from. */
@Mixin(value = SlotAdapterHelper.class, remap = false)
public abstract class SlotAdapterHelperMixin {
    @Inject(method = "allowsDirectAttachment", at = @At("HEAD"), cancellable = true, remap = false)
    private static void m250$allowAll(ItemStack gun, ResourceLocation attachmentId, CallbackInfoReturnable<Boolean> info) {
        if (attachmentId != null && M250.isM250(gun) && TimelessAPI.getCommonAttachmentIndex(attachmentId).isPresent()) {
            info.setReturnValue(true);
        }
    }
}
