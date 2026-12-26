package stonesarsenal.harness.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.client.sound.SoundPlayManager;
import com.tacz.guns.sound.SoundManager;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import stonesarsenal.harness.HarnessWeapon;

/** How a weapon on the harness looks and sounds. */
public interface HarnessModel {
    /** What the wearer is doing. raised is 0 when the weapon is down and 1 when it is up, headYaw is relative to the body, and bodyPitch is how far the body leans, all in degrees. shared means that there is another weapon next to it. */
    record State(LivingEntity wearer, float raised, float headYaw, float headPitch, float bodyPitch, boolean shared) {
    }

    /**
     * Moves the gun to its place. It starts in the space of the wearer's body: one unit is a block, 1/16 a pixel of the player model, the origin is between the shoulders,
     * +y is down and +z is behind the back. It has to end in the space of the gun's own model, with +y up and the barrel towards -z.
     * rotationDegrees(180) around ZP gives a gun that is level and points ahead, and another 90 around XP turns its barrel up.
     */
    void place(PoseStack pose, State state);

    /** Anything that holds the gun, drawn in the space of the wearer's body. */
    default void drawHolder(PoseStack pose, MultiBufferSource buffers, int light, State state) {
    }

    /** Sound at this tick of a reload, without the namespace tacz, or null. */
    default String reloadSound(int tick) {
        return null;
    }

    /** A round has left. shot counts from 0 in each burst. */
    default void onShot(Player player, ItemStack gun, HarnessWeapon weapon, int shot) {
        Minecraft minecraft = Minecraft.getInstance();
        TimelessAPI.getGunDisplay(gun).ifPresent(display -> {
            if (player == minecraft.player) {
                TimelessAPI.getCommonGunIndex(IGun.getIGunOrNull(gun).getGunId(gun)).ifPresent(index -> SoundPlayManager.playShootSound(player, display, index.getGunData()));
            } else {
                SoundPlayManager.playClientSound(player, display.getSounds(SoundManager.SHOOT_3P_SOUND), 0.8F, 0.9F + player.getRandom().nextFloat() * 0.125F, 64, true);
            }
        });
        Vec3 at = weapon.muzzle(player, shot);
        for (int i = 0; i < 3; i++) {
            minecraft.level.addParticle(ParticleTypes.SMOKE, at.x, at.y, at.z, player.getRandom().nextGaussian() * 0.03, 0.03, player.getRandom().nextGaussian() * 0.03);
        }
    }
}
