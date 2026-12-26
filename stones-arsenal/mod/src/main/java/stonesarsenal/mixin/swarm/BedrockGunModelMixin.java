package stonesarsenal.mixin.swarm;

import com.tacz.guns.client.model.BedrockAnimatedModel;
import com.tacz.guns.client.model.BedrockGunModel;
import com.tacz.guns.client.resource.pojo.model.BedrockModelPOJO;
import com.tacz.guns.client.resource.pojo.model.BedrockVersion;
import stonesarsenal.swarm.client.SwarmParts;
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
    private void swarm$install(BedrockModelPOJO pojo, BedrockVersion version, CallbackInfo info) {
        // only the Swarm-32 carries this bone, so other guns are left exactly as they are
        if (this.modelMap.containsKey("swarm_missile_32")) {
            SwarmParts.install((BedrockGunModel) (Object) this);
        }
    }
}
