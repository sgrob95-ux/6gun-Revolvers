package stonesarsenal.mixin.ssiar;

import com.tacz.guns.client.model.BedrockAnimatedModel;
import com.tacz.guns.client.model.BedrockGunModel;
import com.tacz.guns.client.resource.pojo.model.BedrockModelPOJO;
import com.tacz.guns.client.resource.pojo.model.BedrockVersion;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import stonesarsenal.bipod.client.BipodClient;
import stonesarsenal.ssiar.Ssiar;
import stonesarsenal.ssiar.client.DrumModel;

@Mixin(value = BedrockGunModel.class, remap = false)
public abstract class BedrockGunModelMixin extends BedrockAnimatedModel {
    private BedrockGunModelMixin(BedrockModelPOJO pojo, BedrockVersion version) {
        super(pojo, version);
    }

    @Inject(method = "<init>", at = @At("TAIL"), remap = false)
    private void ssiar$install(BedrockModelPOJO pojo, BedrockVersion version, CallbackInfo info) {
        // only the SSIAR carries this bone, so other guns are left exactly as they are
        if (this.modelMap.containsKey(DrumModel.DRUM)) {
            BedrockGunModel model = (BedrockGunModel) (Object) this;
            DrumModel.install(model);
            BipodClient.install(model, Ssiar.LEGS);
        }
    }
}
