package stonesarsenal.mixin.m202;

import com.mojang.blaze3d.vertex.PoseStack;
import com.tacz.guns.client.renderer.entity.EntityBulletRenderer;
import com.tacz.guns.entity.EntityKineticBullet;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import org.joml.Vector3f;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import stonesarsenal.blast.Blast;
import stonesarsenal.harness.client.HarnessClient;

/** A bullet starts between the shooter's eyes, where a rocket would fill the whole screen. The shooter sees it leave the tubes instead. Rounds from the harness really start there. */
@Mixin(value = EntityBulletRenderer.class, remap = false)
public abstract class EntityBulletRendererMixin {
    /** Blocks from the eye to the muzzles, how far they lie to the right and below, and where the rocket is back on its real path. */
    private static final double MUZZLE = 2.5, RIGHT = 0.45, DOWN = 0.3, STRAIGHT = 30;

    @Inject(method = "render(Lcom/tacz/guns/entity/EntityKineticBullet;FFLcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/client/renderer/MultiBufferSource;I)V",
            at = @At("HEAD"), cancellable = true, remap = false)
    private void m202$fromTheTube(EntityKineticBullet bullet, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light, CallbackInfo info) {
        Minecraft minecraft = Minecraft.getInstance();
        if (!Blast.isOurs(bullet.getGunId()) || bullet.getOwner() != minecraft.player || !minecraft.options.getCameraType().isFirstPerson() || HarnessClient.isFiring(bullet.getGunId())) {
            return;
        }
        Camera camera = minecraft.gameRenderer.getMainCamera();
        double distance = bullet.getPosition(partialTick).distanceTo(camera.getPosition());
        if (distance < MUZZLE) {
            info.cancel();
            return;
        }
        float offset = (float) Math.max(0, 1 - distance / STRAIGHT);
        Vector3f shift = new Vector3f(camera.getLeftVector()).mul((float) -RIGHT * offset).add(new Vector3f(camera.getUpVector()).mul((float) -DOWN * offset));
        pose.translate(shift.x, shift.y, shift.z);
    }
}
