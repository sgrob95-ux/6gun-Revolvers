package stonesarsenal.ssiar;

import net.minecraft.world.phys.Vec3;

/**
 * Where a red or white storm orb went off.
 *
 * @param power  how many times as strong as one from a rifle without the surge grip
 * @param white  ten times as much of everything, and it leaves a {@link Crater}
 * @param deadly no mob within this many blocks lives on: as far as the blast goes, and with the surge grip as far as the shockwave
 */
public record Blast(Vec3 at, int power, boolean white, double deadly) {
    /** A white one is this many times as strong as a red one. */
    static final int WHITE_POWER = 10;

    public static Blast of(Vec3 at, int power, boolean white) {
        return new Blast(at, power, white, power > 1 ? reach(power, white) : radius(power, white));
    }

    static double radius(int power, boolean white) {
        return 700 * power * times(white);
    }

    private static double reach(int power, boolean white) {
        return (power > 1 ? 5000 : 1300) * times(white);
    }

    static int times(boolean white) {
        return white ? WHITE_POWER : 1;
    }

    /** It kills everything alive this far away, players too, and breaks the glass. */
    double radius() {
        return radius(this.power, this.white);
    }

    /** Its {@link Shockwave} ends here. */
    public double reach() {
        return reach(this.power, this.white);
    }

    /** Of the front of the shockwave, in blocks per tick. */
    public double speed() {
        return 8 * this.power * times(this.white);
    }

    /** How long nothing spawns afterwards. */
    int deadTicks() {
        return DeadZones.TICKS * times(this.white);
    }
}
