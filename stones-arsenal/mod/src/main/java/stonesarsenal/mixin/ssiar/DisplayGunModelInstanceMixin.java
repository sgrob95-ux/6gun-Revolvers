package stonesarsenal.mixin.ssiar;

import com.tacz.guns.api.item.IGun;
import com.tacz.guns.api.item.attachment.AttachmentType;
import com.tacz.guns.client.model.DisplayGunModelInstance;
import com.tacz.guns.client.resource.index.ClientAttachmentIndex;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import stonesarsenal.ssiar.Ssiar;
import stonesarsenal.ssiar.client.DrumModel;

import java.util.Map;

/** The drum of a rifle seen from outside, which TaCZ draws with a model of another kind. */
@Mixin(value = DisplayGunModelInstance.class, remap = false)
public abstract class DisplayGunModelInstanceMixin {
    @Inject(method = "configureGun", at = @At("TAIL"), remap = false)
    private void ssiar$configure(IGun gun, ItemStack stack, Map<AttachmentType, ClientAttachmentIndex> attachments, CallbackInfo info) {
        if (Ssiar.isSsiar(stack)) {
            DisplayGunModelInstance.setVisible(((DisplayGunModelInstance) (Object) this).getBone(DrumModel.DRUM), Ssiar.hasDrum(stack));
        }
    }
}
