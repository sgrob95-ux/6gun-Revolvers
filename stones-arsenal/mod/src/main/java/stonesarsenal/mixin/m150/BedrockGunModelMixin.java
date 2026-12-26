package stonesarsenal.mixin.m150;

import com.tacz.guns.client.model.BedrockAnimatedModel;
import com.tacz.guns.client.model.BedrockGunModel;
import com.tacz.guns.client.resource.pojo.model.BedrockModelPOJO;
import com.tacz.guns.client.resource.pojo.model.BedrockVersion;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import stonesarsenal.bipod.client.BipodClient;

@Mixin(value = BedrockGunModel.class, remap = false)
public abstract class BedrockGunModelMixin extends BedrockAnimatedModel {
    private BedrockGunModelMixin(BedrockModelPOJO pojo, BedrockVersion version) {
        super(pojo, version);
    }

    @Inject(method = "<init>", at = @At("TAIL"), remap = false)
    private void m150$install(BedrockModelPOJO pojo, BedrockVersion version, CallbackInfo info) {
        // only the M150 and the M500 carry one of these bones, so other guns are left exactly as they are
        if (this.modelMap.containsKey("muzzle_brake_150") || this.modelMap.containsKey("muzzle_brake_500")) {
            BipodClient.install((BedrockGunModel) (Object) this);
        }
    }
}
