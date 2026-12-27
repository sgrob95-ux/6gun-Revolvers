package stonesarsenal.ssiar.client;

import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.AbstractTickableSoundInstance;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import stonesarsenal.ssiar.Ssiar;

import java.util.HashMap;
import java.util.Map;

/** The hum of an SSIAR that charges up. It keeps its pitch, gets louder while the orb grows and then stays as it is until the key is let go. Overcharged, an alarm and the snaps of the arcs take its place. */
public final class ChargeHum extends AbstractTickableSoundInstance {
    private static final float QUIET = 0.2F, READY = 0.45F, LOUD = 0.9F, ALARM = 1;
    /** What is left of the volume after every tick once it ends, as a sudden stop would click. */
    private static final float FADE = 0.4F;
    /** By the id of the player who charges. */
    private static final Map<Integer, ChargeHum> HUMS = new HashMap<>();

    private final LivingEntity player;
    private final boolean alarm;
    private final float speed;
    /** Age of the charge as in {@link Ssiar#advance}. */
    private float age;
    /** Ticks until the arcs that jump off the rifle snap again. */
    private int nextArc;
    private boolean ending;

    private ChargeHum(LivingEntity player, boolean alarm) {
        super((alarm ? Ssiar.ALARM : Ssiar.CHARGE).get(), SoundSource.PLAYERS, SoundInstance.createUnseededRandom());
        this.player = player;
        // the Quartermaster takes his time with any grip
        this.speed = player instanceof Player ? Ssiar.chargeSpeed(player.getMainHandItem()) : 1;
        this.looping = true;
        this.delay = 0;
        this.alarm = alarm;
        this.volume = alarm ? ALARM : QUIET;
        this.follow();
    }

    public static void set(int id, boolean on) {
        ChargeHum old = HUMS.remove(id);
        if (old != null) {
            old.ending = true;
        }
        Minecraft minecraft = Minecraft.getInstance();
        if (on && minecraft.level != null && minecraft.level.getEntity(id) instanceof LivingEntity player) {
            start(player, false);
        }
    }

    private static void start(LivingEntity player, boolean alarm) {
        ChargeHum hum = new ChargeHum(player, alarm);
        HUMS.put(player.getId(), hum);
        play(hum);
    }

    /** A moment later, because the game goes through its sounds while tick() runs, and a new one in between would crash it. */
    private static void play(SoundInstance sound) {
        Minecraft minecraft = Minecraft.getInstance();
        minecraft.tell(() -> minecraft.getSoundManager().play(sound));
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
        if (this.alarm) {
            if (--this.nextArc <= 0) {
                this.nextArc = 1 + this.random.nextInt(5);
                play(new SimpleSoundInstance(Ssiar.ARC.get(), SoundSource.PLAYERS, 0.4F + 0.5F * this.random.nextFloat(), 0.8F + 0.6F * this.random.nextFloat(), SoundInstance.createUnseededRandom(), this.x, this.y, this.z));
            }
            return;
        }
        this.age = Ssiar.advance(this.age, this.speed);
        if (Ssiar.isRed(this.age)) {
            this.ending = true;
            start(this.player, true);
            return;
        }
        this.volume = this.age < Ssiar.CHARGE_TICKS ? Mth.lerp(this.age / Ssiar.CHARGE_TICKS, QUIET, READY) : Mth.lerp(Ssiar.power(this.age), READY, LOUD);
    }

    private void follow() {
        this.x = this.player.getX();
        this.y = this.player.getEyeY();
        this.z = this.player.getZ();
    }
}
