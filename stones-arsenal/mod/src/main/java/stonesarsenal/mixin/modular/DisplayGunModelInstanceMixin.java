package stonesarsenal.mixin.modular;

import com.github.mcmodderanchor.simplebedrockmodel.v2.common.model.runtime.BoneState;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.api.item.attachment.AttachmentType;
import com.tacz.guns.client.model.DisplayGunModelInstance;
import com.tacz.guns.client.resource.index.ClientAttachmentIndex;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import stonesarsenal.modular.Modular;
import stonesarsenal.modular.UnderBarrel;
import stonesarsenal.modular.client.RifleParts;

import java.util.Map;

/** The same rifle on a pegboard or in a display case, which TaCZ draws with a model of another kind. */
@Mixin(value = DisplayGunModelInstance.class, remap = false)
public abstract class DisplayGunModelInstanceMixin {
    @Inject(method = "configureGun", at = @At("TAIL"), remap = false)
    private void modular$configure(IGun gun, ItemStack stack, Map<AttachmentType, ClientAttachmentIndex> attachments, CallbackInfo info) {
        if (!Modular.isModular(stack)) {
            return;
        }
        UnderBarrel mounted = Modular.mounted(stack);
        modular$show(RifleParts.MARK, mounted != null);
        modular$show("ub_shotgun", mounted == UnderBarrel.SHOTGUN);
        modular$show("ub_launcher", mounted == UnderBarrel.LAUNCHER);
        modular$show("flashlight", Modular.hasFlashlight(stack));
        modular$show("flashlight_illuminated", Modular.isLit(stack));
        for (String loose : new String[]{"ub_shell_1", "ub_shell_2", "ub_grenade"}) {
            modular$show(loose, false);
        }
        BoneState front = ((DisplayGunModelInstance) (Object) this).getBone("front");
        if (front != null) {
            front.reset();
            front.z -= mounted == null ? 0 : RifleParts.EXTENSION;
        }
    }

    private void modular$show(String name, boolean visible) {
        DisplayGunModelInstance.setVisible(((DisplayGunModelInstance) (Object) this).getBone(name), visible);
    }
}
