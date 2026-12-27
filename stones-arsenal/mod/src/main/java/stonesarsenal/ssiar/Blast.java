package stonesarsenal.ssiar;

import net.minecraft.world.phys.Vec3;

/** Where a red storm orb went off, and how many times as strong as one from a rifle without the surge grip. */
public record Blast(Vec3 at, int power) {
    /** It kills everything alive this far away and breaks the glass. */
    double radius() {
        return 700 * this.power;
    }

    /** Its {@link Shockwave} ends here. */
    public double reach() {
        return 1300 * this.power;
    }

    /** Of the front of the shockwave, in blocks per tick. */
    public double speed() {
        return 8 * this.power;
    }
}
