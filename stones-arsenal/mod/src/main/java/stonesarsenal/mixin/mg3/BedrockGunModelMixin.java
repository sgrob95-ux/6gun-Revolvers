package stonesarsenal.mixin.mg3;

import com.tacz.guns.api.item.IGun;
import com.tacz.guns.client.model.BedrockAnimatedModel;
import com.tacz.guns.client.model.BedrockGunModel;
import com.tacz.guns.client.resource.pojo.model.BedrockModelPOJO;
import com.tacz.guns.client.resource.pojo.model.BedrockVersion;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import stonesarsenal.bipod.client.BipodClient;
import stonesarsenal.m250.client.ModelParts;
import stonesarsenal.mg3.Mg3;

@Mixin(value = BedrockGunModel.class, remap = false)
public abstract class BedrockGunModelMixin extends BedrockAnimatedModel {
    private BedrockGunModelMixin(BedrockModelPOJO pojo, BedrockVersion version) {
        super(pojo, version);
    }

    @Inject(method = "<init>", at = @At("TAIL"), remap = false)
    private void mg3$install(BedrockModelPOJO pojo, BedrockVersion version, CallbackInfo info) {
        // only the MG3 carries this bone, so other guns are left exactly as they are
        if (this.modelMap.containsKey("barrel_new_mg3")) {
            BedrockGunModel model = (BedrockGunModel) (Object) this;
            ModelParts.installGlow(model, "");
            BipodClient.install(model, Mg3.LEGS);
            // the belt one sees through the wall of the drum
            for (String coil : new String[]{"coil", "coil_1"}) {
                model.setFunctionalRenderer(coil, part -> {
                    ItemStack stack = model.getCurrentGunItem();
                    IGun gun = IGun.getIGunOrNull(stack);
                    part.visible = gun == null || gun.getCurrentAmmoCount(stack) > 0;
                    return null;
                });
            }
        }
    }
}
