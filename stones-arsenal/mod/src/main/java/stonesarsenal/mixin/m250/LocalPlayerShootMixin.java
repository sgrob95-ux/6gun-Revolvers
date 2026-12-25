package stonesarsenal.mixin.m250;

import com.tacz.guns.client.gameplay.LocalPlayerShoot;
import stonesarsenal.m250.M250;
import net.minecraft.client.player.LocalPlayer;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

/** Client side of the triple barrel: one sound, flash and kick for every round of the cycle. */
@Mixin(value = LocalPlayerShoot.class, remap = false)
public abstract class LocalPlayerShootMixin {
    @Shadow
    @Final
    private LocalPlayer player;

    /** doShoot limits itself to min(rounds left, rounds per trigger pull). */
    @ModifyArg(method = "doShoot", at = @At(value = "INVOKE", target = "Ljava/lang/Math;min(II)I"), index = 1, remap = false)
    private int m250$rounds(int rounds) {
        return rounds * M250.roundsPerCycle(this.player, this.player.getMainHandItem());
    }

    @ModifyArg(method = "doShoot", at = @At(value = "INVOKE",
            target = "Ljava/util/concurrent/ScheduledExecutorService;scheduleAtFixedRate(Ljava/lang/Runnable;JJLjava/util/concurrent/TimeUnit;)Ljava/util/concurrent/ScheduledFuture;"), index = 2, remap = false)
    private long m250$spacing(long period) {
        int rounds = M250.roundsPerCycle(this.player, this.player.getMainHandItem());
        return rounds > 1 ? M250.roundSpacing(rounds) : period;
    }
}
