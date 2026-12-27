package stonesarsenal.mixin.ssiar;

import com.tacz.guns.item.ModernKineticGunScriptAPI;
import com.tacz.guns.resource.pojo.data.gun.BulletData;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;
import stonesarsenal.ssiar.Cell;

/** An attachment can't change how many bullets a shot has. The scatter cell does. */
@Mixin(value = ModernKineticGunScriptAPI.class, remap = false)
public abstract class GunScriptApiMixin {
    @Shadow
    private ItemStack itemStack;

    @Redirect(method = "shootOnce", at = @At(value = "INVOKE", target = "Lcom/tacz/guns/resource/pojo/data/gun/BulletData;getBulletAmount()I"), remap = false)
    private int ssiar$pellets(BulletData bullet) {
        Cell cell = Cell.of(this.itemStack);
        return cell == null ? bullet.getBulletAmount() : cell.pellets;
    }
}
