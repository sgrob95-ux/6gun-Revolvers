package stonesarsenal.mixin.ssiar;

import com.tacz.guns.client.resource.GunDisplayInstance;
import com.tacz.guns.client.resource.pojo.display.SoundData;
import com.tacz.guns.client.sound.SoundPlayManager;
import com.tacz.guns.network.message.ServerMessageSound;
import com.tacz.guns.resource.pojo.data.gun.GunData;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;
import stonesarsenal.ssiar.Cell;

/** The SSIAR sounds different with another cell in it, to the shooter and to everybody else. */
@Mixin(value = SoundPlayManager.class, remap = false)
public abstract class SoundPlayManagerMixin {
    private static final String GET_SOUNDS = "Lcom/tacz/guns/client/resource/GunDisplayInstance;getSounds(Ljava/lang/String;)Lcom/tacz/guns/client/resource/pojo/display/SoundData;";

    @Redirect(method = {"playShootSound", "playSilenceSound"}, at = @At(value = "INVOKE", target = GET_SOUNDS), remap = false)
    private static SoundData ssiar$own(GunDisplayInstance display, String name, LivingEntity shooter, GunDisplayInstance same, GunData data) {
        return display.getSounds(Cell.soundOf(shooter.getMainHandItem(), name));
    }

    @Redirect(method = "lambda$playMessageSound$2", at = @At(value = "INVOKE", target = GET_SOUNDS), remap = false)
    private static SoundData ssiar$others(GunDisplayInstance display, String name, ServerMessageSound message, LivingEntity shooter, GunDisplayInstance same) {
        return display.getSounds(Cell.soundOf(shooter.getMainHandItem(), name));
    }
}
