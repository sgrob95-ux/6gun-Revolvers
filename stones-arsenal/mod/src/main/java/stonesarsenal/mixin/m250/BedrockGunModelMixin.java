package stonesarsenal.mixin.m250;

import com.tacz.guns.client.model.BedrockAnimatedModel;
import com.tacz.guns.client.model.BedrockGunModel;
import com.tacz.guns.client.resource.pojo.model.BedrockModelPOJO;
import com.tacz.guns.client.resource.pojo.model.BedrockVersion;
import stonesarsenal.m250.client.ModelParts;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

@Mixin(value = BedrockGunModel.class, remap = false)
public abstract class BedrockGunModelMixin extends BedrockAnimatedModel {
    private BedrockGunModelMixin(BedrockModelPOJO pojo, BedrockVersion version) {
        super(pojo, version);
    }

    @Inject(method = "<init>", at = @At("TAIL"), remap = false)
    private void m250$install(BedrockModelPOJO pojo, BedrockVersion version, CallbackInfo info) {
        // only our own models carry this bone, so other guns are left exactly as they are
        if (this.modelMap.containsKey("heat5_illuminated") && this.modelMap.containsKey("feed_door")) {
            ModelParts.install((BedrockGunModel) (Object) this);
        }
    }
}
