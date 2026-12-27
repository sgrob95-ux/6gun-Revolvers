package stonesarsenal.ssiar.client;

import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.AbstractTickableSoundInstance;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import stonesarsenal.ssiar.Ssiar;
import stonesarsenal.ssiar.StormOrb;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

/** The hum of an SSIAR that charges up. It keeps its pitch, gets louder while the orb grows and then stays as it is until the key is let go. Overcharged, an alarm and the snaps of the arcs take its place.
 * A white charge has a louder buzz, an air raid siren and music of its own. */
public final class ChargeHum extends AbstractTickableSoundInstance {
    private static final float QUIET = 0.2F, READY = 0.45F, LOUD = 0.9F, ALARM = 1;
    /** More than 1 is not louder, but carries farther. */
    private static final float WHITE_ALARM = 2, SIREN = 2.5F, SYNTH = 1.5F;
    /** What is left of the volume after every tick once it ends, as a sudden stop would click. */
    private static final float FADE = 0.4F;
    /** By the id of the player who charges. */
    private static final Map<Integer, ChargeHum> HUMS = new HashMap<>();

    private final LivingEntity player;
    private final StormOrb.Heat heat;
    private final float speed, whiteAge;
    /** Age of the charge as in {@link Ssiar#advance}. */
    private float age;
    /** Ticks until the arcs that jump off the rifle snap again. */
    private int nextArc;
    private boolean ending;

    private ChargeHum(LivingEntity player, StormOrb.Heat heat, float age) {
        super((heat == StormOrb.Heat.WHITE ? Ssiar.WHITE_ALARM : heat == StormOrb.Heat.RED ? Ssiar.ALARM : Ssiar.CHARGE).get(), SoundSource.PLAYERS, SoundInstance.createUnseededRandom());
        this.player = player;
        // the Quartermaster takes his time with any grip
        this.speed = player instanceof Player ? Ssiar.chargeSpeed(player.getMainHandItem()) : 1;
        this.whiteAge = player instanceof Player ? Ssiar.whiteAge(player.getMainHandItem()) : Float.MAX_VALUE;
        this.age = age;
        this.looping = true;
        this.delay = 0;
        this.heat = heat;
        this.volume = heat == StormOrb.Heat.WHITE ? WHITE_ALARM : heat == StormOrb.Heat.RED ? ALARM : QUIET;
        this.follow();
    }

    public static void set(int id, boolean on) {
        ChargeHum old = HUMS.remove(id);
        if (old != null) {
            old.ending = true;
        }
        Minecraft minecraft = Minecraft.getInstance();
        if (on && minecraft.level != null && minecraft.level.getEntity(id) instanceof LivingEntity player) {
            start(player, StormOrb.Heat.BLUE, 0);
        }
    }

    private static void start(LivingEntity player, StormOrb.Heat heat, float age) {
        ChargeHum hum = new ChargeHum(player, heat, age);
        HUMS.put(player.getId(), hum);
        play(hum);
        if (heat == StormOrb.Heat.WHITE) {
            play(new Layer(hum, Ssiar.SIREN.get(), SIREN));
            play(new Layer(hum, Ssiar.SYNTH.get(), SYNTH));
        }
    }

    /** Whoever holds a white charge right now. */
    static List<LivingEntity> whites() {
        return HUMS.values().stream().filter(hum -> hum.heat == StormOrb.Heat.WHITE && !hum.ending && !hum.player.isRemoved()).map(hum -> hum.player).toList();
    }

    /** What is heard on top of the buzz, for as long as that. */
    private static final class Layer extends AbstractTickableSoundInstance {
        private final ChargeHum hum;

        private Layer(ChargeHum hum, SoundEvent sound, float volume) {
            super(sound, SoundSource.PLAYERS, SoundInstance.createUnseededRandom());
            this.hum = hum;
            this.looping = true;
            this.delay = 0;
            this.volume = volume;
            this.tick();
        }

        @Override
        public void tick() {
            this.x = this.hum.x;
            this.y = this.hum.y;
            this.z = this.hum.z;
            if (this.hum.ending || this.hum.isStopped()) {
                // from what can be heard, as anything above 1 sounds the same
                this.volume = Math.min(1, this.volume) * 0.7F;
                if (this.volume < 0.01F) {
                    this.stop();
                }
            }
        }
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
            this.volume = Math.min(1, this.volume) * FADE;
            if (this.volume < 0.01F) {
                this.stop();
            }
            return;
        }
        if (this.heat != StormOrb.Heat.BLUE) {
            this.age = Ssiar.advance(this.age, this.speed);
            if (this.heat == StormOrb.Heat.RED && this.age >= this.whiteAge) {
                this.ending = true;
                start(this.player, StormOrb.Heat.WHITE, this.age);
                return;
            }
            if (--this.nextArc <= 0) {
                this.nextArc = 1 + this.random.nextInt(this.heat == StormOrb.Heat.WHITE ? 2 : 5);
                play(new SimpleSoundInstance(Ssiar.ARC.get(), SoundSource.PLAYERS, 0.4F + 0.5F * this.random.nextFloat(), 0.8F + 0.6F * this.random.nextFloat(), SoundInstance.createUnseededRandom(), this.x, this.y, this.z));
            }
            return;
        }
        this.age = Ssiar.advance(this.age, this.speed);
        if (Ssiar.isRed(this.age)) {
            this.ending = true;
            start(this.player, StormOrb.Heat.RED, this.age);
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
