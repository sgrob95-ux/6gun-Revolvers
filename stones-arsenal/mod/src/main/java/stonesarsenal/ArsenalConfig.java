package stonesarsenal;

import net.minecraftforge.common.ForgeConfigSpec;
import net.minecraftforge.fml.ModLoadingContext;
import net.minecraftforge.fml.config.ModConfig;

/** Settings of all guns, one section per gun. Forge allows a mod only one file of each type, so guns cannot bring their own. */
public final class ArsenalConfig {
    private static final ForgeConfigSpec.Builder COMMON = new ForgeConfigSpec.Builder();
    private static final ForgeConfigSpec.Builder CLIENT = new ForgeConfigSpec.Builder();

    /** config/stonesarsenal-common.toml */
    public static final ForgeConfigSpec.DoubleValue BLANK_CHANCE = COMMON.push("mossberg590")
            .comment("Chance that a shell is a blank. 0 = every shell is live, 1 = every shell is a blank. On a server, the server's value counts.")
            .defineInRange("blankChance", 0.5, 0.0, 1.0);
    public static final ForgeConfigSpec.DoubleValue SHIELD_LOSS = COMMON.pop().push("m500")
            .comment("Only with the mod \"Ground Zero - Tripods Of Apocalypse\": the part of its damage an M500 round loses when it bursts a tripod's shield.",
                    "0.5 = the first round bursts the shield and does half damage, the second one kills. 0 = one round does both. On a server, the server's value counts.")
            .defineInRange("shieldLoss", 0.5, 0.0, 1.0);

    public static final ForgeConfigSpec.IntValue TUNNEL = COMMON.pop().push("mag2500")
            .comment("How many blocks in a line one round of the 2.500 Magnum breaks. 0 = none. On a server, the server's value counts.")
            .defineInRange("blocksPerRound", 10, 0, 100);

    public static final ForgeConfigSpec.DoubleValue BOSS_DAMAGE = COMMON.pop().push("quartermaster")
            .comment("How hard the boss hits. 1 = normal, 0.5 = half as hard. On a server, the server's value counts.")
            .defineInRange("bossDamage", 1.0, 0.0, 10.0);
    public static final ForgeConfigSpec.DoubleValue BOSS_TOUGHNESS = COMMON
            .comment("How much the boss can take. 1 = normal, 2 = the fight takes twice as long. On a server, the server's value counts.")
            .defineInRange("bossToughness", 1.0, 0.1, 10.0);

    public static final ForgeConfigSpec.BooleanValue WHITE_CRATER = COMMON.pop().push("ssiar")
            .comment("Whether a white storm orb of the SSIAR leaves a crater 1000 blocks across. Craters that are there already stay. On a server, the server's value counts.")
            .define("whiteCrater", true);

    /** config/stonesarsenal-client.toml */
    public static final ForgeConfigSpec.DoubleValue BLOWBACK = CLIENT.push("m250")
            .comment("How hard firing the M250 without its bipod pushes you backwards. 1 = normal, 0 = off.")
            .defineInRange("blowback", 1.0, 0.0, 5.0);
    public static final ForgeConfigSpec.DoubleValue SCREEN_SHAKE = CLIENT.pop().push("ssiar")
            .comment("How hard the blast of an overcharged SSIAR orb shakes your screen. 1 = normal, 0 = off.")
            .defineInRange("screenShake", 1.0, 0.0, 3.0);

    private ArsenalConfig() {
    }

    static void register() {
        ModLoadingContext.get().registerConfig(ModConfig.Type.COMMON, COMMON.pop().build());
        ModLoadingContext.get().registerConfig(ModConfig.Type.CLIENT, CLIENT.pop().build());
    }
}
