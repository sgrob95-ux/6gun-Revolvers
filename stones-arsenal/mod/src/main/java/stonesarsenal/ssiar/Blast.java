package stonesarsenal.ssiar;

import net.minecraft.world.phys.Vec3;

/**
 * Where a red storm orb went off.
 *
 * @param power  how many times as strong as one from a rifle without the surge grip
 * @param deadly no mob within this many blocks lives on: as far as the blast goes, and with the surge grip as far as the shockwave
 */
public record Blast(Vec3 at, int power, double deadly) {
    static Blast of(Vec3 at, int power) {
        return new Blast(at, power, power > 1 ? reach(power) : radius(power));
    }

    static double radius(int power) {
        return 700 * power;
    }

    private static double reach(int power) {
        return power > 1 ? 5000 : 1300;
    }

    /** It kills everything alive this far away, players too, and breaks the glass. */
    double radius() {
        return radius(this.power);
    }

    /** Its {@link Shockwave} ends here. */
    public double reach() {
        return reach(this.power);
    }

    /** Of the front of the shockwave, in blocks per tick. */
    public double speed() {
        return 8 * this.power;
    }
}
