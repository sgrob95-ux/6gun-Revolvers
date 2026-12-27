package stonesarsenal.xm29;

import com.tacz.guns.api.entity.IGunOperator;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.api.item.gun.FireMode;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.fml.DistExecutor;
import stonesarsenal.blast.Blast;
import stonesarsenal.xm29.client.Xm29Client;

/**
 * The XM29 OICW: a rifle and a 20 mm launcher in one gun. TaCZ knows it as two guns, and the item changes from one to the other.
 * How the grenades are aimed and burst is in {@link Airburst}.
 */
public final class Xm29 {
    /** Namespace of its resources. Guns in existing worlds are saved under this name, so it must stay. */
    public static final String ID = "xm29";
    public static final ResourceLocation RIFLE = new ResourceLocation(ID, "xm29");
    public static final ResourceLocation LAUNCHER = new ResourceLocation(ID, "xm29_launcher");
    /** The built-in sight, once for each weapon because the two show different things in it. */
    public static final ResourceLocation RIFLE_SIGHT = new ResourceLocation(ID, "fcs");
    public static final ResourceLocation LAUNCHER_SIGHT = new ResourceLocation(ID, "fcs_he");
    public static final float ZOOM = 3;
    /** What is loaded in the weapon that is not in use, and the rifle's fire mode meanwhile, saved in the item. */
    private static final String OTHER_ROUNDS = "Xm29OtherRounds";
    private static final String RIFLE_MODE = "Xm29RifleMode";
    /** The locked range in blocks. Without it the grenades burst on impact. */
    private static final String RANGE = "Xm29Range";
    private static final double PUSH = 0.35;

    private Xm29() {
    }

    public static void setup() {
        Xm29Network.register();
        Blast.add(LAUNCHER, PUSH);
        MinecraftForge.EVENT_BUS.register(Airburst.class);
        DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> Xm29Client::setup);
    }

    public static boolean is(ItemStack stack) {
        IGun gun = IGun.getIGunOrNull(stack);
        return gun != null && ID.equals(gun.getGunId(stack).getNamespace());
    }

    public static boolean usesLauncher(ItemStack stack) {
        IGun gun = IGun.getIGunOrNull(stack);
        return gun != null && LAUNCHER.equals(gun.getGunId(stack));
    }

    /** 0 if no range is locked. */
    public static int lockedRange(ItemStack stack) {
        return stack.getTag() == null ? 0 : stack.getTag().getInt(RANGE);
    }

    /** The client notices that it holds another gun and draws it, which also ends a reload and brings the new gun's stats. */
    static void switchModule(ServerPlayer player) {
        ItemStack stack = player.getMainHandItem();
        if (!is(stack) || player.isSpectator()) {
            return;
        }
        IGun gun = IGun.getIGunOrNull(stack);
        CompoundTag tag = stack.getOrCreateTag();
        boolean toLauncher = !usesLauncher(stack);
        int rounds = tag.getInt(OTHER_ROUNDS);
        tag.putInt(OTHER_ROUNDS, gun.getCurrentAmmoCount(stack));
        if (toLauncher) {
            tag.putString(RIFLE_MODE, gun.getFireMode(stack).name());
        }
        gun.setGunId(stack, toLauncher ? LAUNCHER : RIFLE);
        gun.setCurrentAmmoCount(stack, rounds);
        gun.setFireMode(stack, toLauncher ? FireMode.SEMI : rifleMode(tag));
        player.displayClientMessage(Component.translatable(ID + ".use." + (toLauncher ? LAUNCHER : RIFLE).getPath()), true);
    }

    private static FireMode rifleMode(CompoundTag tag) {
        String name = tag.getString(RIFLE_MODE);
        for (FireMode mode : new FireMode[]{FireMode.SEMI, FireMode.BURST}) {
            if (mode.name().equals(name)) {
                return mode;
            }
        }
        return FireMode.AUTO;
    }

    /** Measures the distance to what the player looks at and keeps it, or forgets the one that is locked. */
    static void lockRange(ServerPlayer player) {
        ItemStack stack = player.getMainHandItem();
        if (!is(stack) || player.isSpectator()) {
            return;
        }
        if (!usesLauncher(stack)) {
            player.displayClientMessage(Component.translatable(ID + ".lock.rifle"), true);
        } else if (lockedRange(stack) > 0) {
            stack.getTag().remove(RANGE);
            click(player, 1.4F);
            tellRange(player, Component.translatable(ID + ".lock.off"));
        } else {
            double range = Airburst.measure(player);
            if (range < 0) {
                player.displayClientMessage(Component.translatable(ID + ".lock.none"), true);
            } else if (range < Airburst.LEAST_RANGE) {
                player.displayClientMessage(Component.translatable(ID + ".lock.near"), true);
            } else {
                setRange(player, stack, (int) Math.round(range));
            }
        }
    }

    static void adjustRange(ServerPlayer player, int by) {
        ItemStack stack = player.getMainHandItem();
        if (usesLauncher(stack) && lockedRange(stack) > 0 && !player.isSpectator()) {
            setRange(player, stack, Math.max(Airburst.LEAST_RANGE, Math.min(Airburst.MOST_RANGE, lockedRange(stack) + by)));
        }
    }

    private static void setRange(ServerPlayer player, ItemStack stack, int range) {
        stack.getOrCreateTag().putInt(RANGE, range);
        click(player, 1.9F);
        tellRange(player, Component.translatable(ID + ".lock.on", range));
    }

    /** While aiming the sight shows the range, and this line would lie across the sight's own text. */
    private static void tellRange(ServerPlayer player, Component text) {
        if (!IGunOperator.fromLivingEntity(player).getSynIsAiming()) {
            player.displayClientMessage(text, true);
        }
    }

    private static void click(ServerPlayer player, float pitch) {
        player.level().playSound(null, player.blockPosition(), SoundEvents.LEVER_CLICK, SoundSource.PLAYERS, 0.3F, pitch);
    }
}
