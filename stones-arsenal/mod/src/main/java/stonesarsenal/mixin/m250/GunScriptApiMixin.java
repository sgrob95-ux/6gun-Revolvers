package stonesarsenal.mixin.m250;

import com.tacz.guns.item.ModernKineticGunScriptAPI;
import stonesarsenal.m250.M250;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import org.spongepowered.asm.mixin.injection.Redirect;

/** Server side of the triple barrel: several real rounds per cycle, each heating the gun half as much. */
@Mixin(value = ModernKineticGunScriptAPI.class, remap = false)
public abstract class GunScriptApiMixin {
    private static final String ADD_TASK = "Lcom/tacz/guns/util/CycleTaskHelper;addCycleTask(Ljava/util/function/BooleanSupplier;JI)V";
    private static final float TRIPLE_BARREL_HEAT = 0.5F;

    @Shadow
    private ItemStack itemStack;
    @Shadow
    private LivingEntity shooter;

    @ModifyArg(method = "shootOnce", at = @At(value = "INVOKE", target = ADD_TASK), index = 1, remap = false)
    private long m250$spacing(long period) {
        int rounds = M250.roundsPerCycle(this.shooter, this.itemStack);
        return rounds > 1 ? M250.roundSpacing(rounds) : period;
    }

    @ModifyArg(method = "shootOnce", at = @At(value = "INVOKE", target = ADD_TASK), index = 2, remap = false)
    private int m250$rounds(int cycles) {
        return cycles * M250.roundsPerCycle(this.shooter, this.itemStack);
    }

    @Redirect(method = "handleShootHeat", at = @At(value = "INVOKE", target = "Lcom/tacz/guns/resource/pojo/data/gun/GunHeatData;getHeatPerShot()F"), remap = false)
    private float m250$heat(com.tacz.guns.resource.pojo.data.gun.GunHeatData heat) {
        return M250.hasTripleBarrel(this.itemStack) ? heat.getHeatPerShot() * TRIPLE_BARREL_HEAT : heat.getHeatPerShot();
    }
}
