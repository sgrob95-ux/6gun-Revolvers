package stonesarsenal.ssiar.client;

import net.minecraft.client.resources.sounds.AbstractTickableSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.LivingEntity;
import stonesarsenal.ssiar.Ssiar;

/** The roar of a lightning thrower for as long as it fires. */
final class StreamSound extends AbstractTickableSoundInstance {
    private static final float FADE = 0.45F;
    private final LivingEntity player;
    boolean ending;

    StreamSound(LivingEntity player) {
        super(Ssiar.STREAM.get(), SoundSource.PLAYERS, SoundInstance.createUnseededRandom());
        this.player = player;
        this.looping = true;
        this.delay = 0;
        this.volume = Ssiar.hasSilencer(player.getMainHandItem()) ? 0.25F : 0.9F;
        this.follow();
    }

    @Override
    public void tick() {
        this.follow();
        if (this.ending || this.player.isRemoved()) {
            this.volume *= FADE;
            if (this.volume < 0.01F) {
                this.stop();
            }
        }
    }

    private void follow() {
        this.x = this.player.getX();
        this.y = this.player.getEyeY();
        this.z = this.player.getZ();
    }
}
