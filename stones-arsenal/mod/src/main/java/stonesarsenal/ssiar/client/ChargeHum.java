package stonesarsenal.ssiar.client;

import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.AbstractTickableSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.player.Player;
import stonesarsenal.ssiar.Ssiar;

import java.util.HashMap;
import java.util.Map;

/** The hum of an SSIAR that charges up. It keeps its pitch, gets louder while the orb grows and then stays as it is until the key is let go. */
public final class ChargeHum extends AbstractTickableSoundInstance {
    private static final float QUIET = 0.2F, READY = 0.45F, LOUD = 0.9F;
    /** What is left of the volume after every tick once it ends, as a sudden stop would click. */
    private static final float FADE = 0.4F;
    /** By the id of the player who charges. */
    private static final Map<Integer, ChargeHum> HUMS = new HashMap<>();

    private final Player player;
    private int ticks;
    private boolean ending;

    private ChargeHum(Player player) {
        super(Ssiar.CHARGE.get(), SoundSource.PLAYERS, SoundInstance.createUnseededRandom());
        this.player = player;
        this.looping = true;
        this.delay = 0;
        this.volume = QUIET;
        this.follow();
    }

    public static void set(int id, boolean on) {
        ChargeHum old = HUMS.remove(id);
        if (old != null) {
            old.ending = true;
        }
        Minecraft minecraft = Minecraft.getInstance();
        if (on && minecraft.level != null && minecraft.level.getEntity(id) instanceof Player player) {
            ChargeHum hum = new ChargeHum(player);
            HUMS.put(id, hum);
            minecraft.getSoundManager().play(hum);
        }
    }

    @Override
    public void tick() {
        if (this.player.isRemoved()) {
            HUMS.remove(this.player.getId(), this);
            this.stop();
            return;
        }
        this.follow();
        if (this.ending) {
            this.volume *= FADE;
            if (this.volume < 0.01F) {
                this.stop();
            }
            return;
        }
        this.ticks++;
        this.volume = this.ticks < Ssiar.CHARGE_TICKS ? Mth.lerp(this.ticks / (float) Ssiar.CHARGE_TICKS, QUIET, READY) : Mth.lerp(Ssiar.power(this.ticks), READY, LOUD);
    }

    private void follow() {
        this.x = this.player.getX();
        this.y = this.player.getEyeY();
        this.z = this.player.getZ();
    }
}
