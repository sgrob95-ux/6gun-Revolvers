package stonesarsenal.harness;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/**
 * Where a weapon on the harness is in its cycle. Only the start and the number of rounds are saved, in the harness itself, and the rest follows from
 * the world's clock. So everybody who sees the harness sees the same movement without any extra messages.
 */
public record HarnessCycle(HarnessWeapon weapon, int shots, float elapsed) {
    private static final String START = "CycleStart";
    private static final String SHOTS = "CycleShots";

    /** The cycle that is running, or null when the weapon is ready. */
    public static HarnessCycle of(ItemStack pack, HarnessWeapon weapon, Level level, float partialTick) {
        CompoundTag tag = pack.getTag();
        if (weapon == null || tag == null || !tag.contains(START)) {
            return null;
        }
        // subtract first: a float cannot hold the clock of an old world exactly
        HarnessCycle cycle = new HarnessCycle(weapon, tag.getInt(SHOTS), level.getGameTime() - tag.getLong(START) + partialTick);
        return cycle.elapsed < 0 || cycle.elapsed >= cycle.length() ? null : cycle;
    }

    static void start(ItemStack pack, Level level, int shots) {
        pack.getOrCreateTag().putLong(START, level.getGameTime());
        pack.getOrCreateTag().putInt(SHOTS, shots);
    }

    /** Ends the burst after this many rounds. */
    static void cut(ItemStack pack, int shots) {
        pack.getOrCreateTag().putInt(SHOTS, shots);
    }

    /** Has to go when the gun is taken off, or the next one would start in the middle. */
    public static void clear(ItemStack pack) {
        pack.removeTagKey(START);
        pack.removeTagKey(SHOTS);
    }

    /** When it starts to go down. */
    private int fired() {
        return this.weapon.riseTicks() + this.shots * this.weapon.roundTicks();
    }

    private int length() {
        return this.fired() + this.weapon.lowerTicks() + this.weapon.restTicks();
    }

    /** 0 = down, 1 = up and ready to fire. */
    public float raised() {
        if (this.elapsed < this.weapon.riseTicks()) {
            return this.elapsed / this.weapon.riseTicks();
        }
        float down = this.elapsed - this.fired();
        return down <= 0 ? 1 : down >= this.weapon.lowerTicks() ? 0 : 1 - down / this.weapon.lowerTicks();
    }

    /** Coming up or firing. */
    public boolean isBusy() {
        return this.elapsed < this.fired();
    }

    public boolean isLowering() {
        return this.elapsed == this.fired();
    }

    /** The round that is due in exactly this tick, counted from 0, or -1. The first is one tick late, because nobody looks again in the tick in which the cycle starts. */
    int due() {
        int since = (int) this.elapsed - this.weapon.riseTicks() - 1;
        return since >= 0 && this.isBusy() && since % this.weapon.roundTicks() == 0 ? since / this.weapon.roundTicks() : -1;
    }

    /** How much of the wait after a burst is over, 0 to 1. */
    public float recovered() {
        return this.isBusy() ? 0 : Math.min(1, (this.elapsed - this.fired()) / (this.length() - this.fired()));
    }
}
