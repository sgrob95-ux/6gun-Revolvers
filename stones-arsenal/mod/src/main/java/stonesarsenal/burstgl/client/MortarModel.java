package stonesarsenal.burstgl.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import stonesarsenal.harness.client.HarnessModel;

/** The launcher on the harness: upright behind the right shoulder, muzzle above the head, magazine to the rear. */
public final class MortarModel implements HarnessModel {
    private static final float SCALE = 0.5F;
    /** In the gun model: height of the bore, and the point of the barrel that is held level with the shoulders. */
    private static final float BORE = 10;
    private static final float SHOULDER = -1.5F;
    /** In pixels of the player model: how far from the spine and from the back the bore is. */
    private static final float SIDE = 3.1F;
    /** The same with another weapon on the back. Mortar.muzzle has to fit. */
    private static final float SHARED_SIDE = 5.6F;
    private static final float DEPTH = 5.8F;

    @Override
    public void place(PoseStack pose, State state) {
        pose.translate(-(state.shared() ? SHARED_SIDE : SIDE) / 16, 0, DEPTH / 16);
        pose.mulPose(Axis.ZP.rotationDegrees(180));
        pose.mulPose(Axis.XP.rotationDegrees(90));
        // the sights face the back, so that the magazine has room
        pose.mulPose(Axis.ZP.rotationDegrees(180));
        pose.scale(SCALE, SCALE, SCALE);
        pose.translate(0, -BORE / 16, -SHOULDER / 16);
    }

    @Override
    public String reloadSound(int tick) {
        return switch (tick) {
            case 2 -> "m249/m249_reload_raise";
            case 11 -> "m249/m249_reload_magout";
            case 37 -> "m249/m249_reload_empty_magin";
            case 52 -> "rpk/rpk_reload_empty_charge";
            default -> null;
        };
    }
}
