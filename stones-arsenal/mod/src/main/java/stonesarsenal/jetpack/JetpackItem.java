package stonesarsenal.jetpack;

import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.api.item.builder.AmmoItemBuilder;
import com.tacz.guns.util.AttachmentDataUtils;
import net.minecraft.ChatFormatting;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ElytraItem;
import net.minecraft.world.item.Equipable;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import org.jetbrains.annotations.Nullable;
import stonesarsenal.harness.HarnessCycle;
import stonesarsenal.harness.HarnessWeapon;
import stonesarsenal.harness.HarnessWeapons;
import stonesarsenal.m250.M250;

import java.util.List;

/**
 * Worn like a chestplate. The attached guns are kept whole inside its NBT, with their attachments and ammo, so taking them off
 * gives the very same guns back. The winged one wears out, is repaired and is enchanted like the elytra it was made with.
 */
public final class JetpackItem extends Item implements Equipable {
    static final String GUNS = "Guns";
    static final String RELOAD_UNTIL = "ReloadUntil";
    /** A second weapon beside the first, with everything about it: the same keys as a harness that carries only that one. */
    private static final String SECOND = "Second";
    private final boolean winged;

    JetpackItem(boolean winged) {
        super(winged ? new Properties().durability(432) : new Properties().stacksTo(1));
        this.winged = winged;
    }

    public boolean isWinged() {
        return this.winged;
    }

    /** The harness on somebody's back, or an empty stack. */
    public static ItemStack worn(LivingEntity entity) {
        ItemStack chest = entity.getItemBySlot(EquipmentSlot.CHEST);
        return chest.getItem() instanceof JetpackItem ? chest : ItemStack.EMPTY;
    }

    public static boolean hasGuns(ItemStack pack) {
        return pack.getItem() instanceof JetpackItem && pack.getTag() != null && pack.getTag().contains(GUNS, Tag.TAG_COMPOUND);
    }

    /** Does it fly, or does it carry a weapon from stonesarsenal.harness? */
    public static boolean isJetpack(ItemStack pack) {
        return hasGuns(pack) && Jetpack.fits(guns(pack));
    }

    /** A copy of the attached guns. Changes to it only count after {@link #setGuns}. */
    public static ItemStack guns(ItemStack pack) {
        return hasGuns(pack) ? ItemStack.of(pack.getTag().getCompound(GUNS)) : ItemStack.EMPTY;
    }

    public static void setGuns(ItemStack pack, ItemStack guns) {
        if (guns.isEmpty()) {
            pack.removeTagKey(GUNS);
            pack.removeTagKey(RELOAD_UNTIL);
            pack.removeTagKey(SECOND);
            HarnessCycle.clear(pack);
        } else {
            pack.getOrCreateTag().put(GUNS, guns.save(new CompoundTag()));
        }
    }

    /** Does it carry two weapons from stonesarsenal.harness? */
    public static boolean isDouble(ItemStack pack) {
        return hasGuns(pack) && pack.getTag().contains(SECOND, Tag.TAG_COMPOUND);
    }

    /**
     * The harness once for each gun on it, in the order of the fire keys. Everything that takes a harness works on these too, and what is changed
     * in one of them is changed in the harness: the second shares the part of the harness's NBT that belongs to the second weapon.
     */
    public static List<ItemStack> mounts(ItemStack pack) {
        if (!hasGuns(pack)) {
            return List.of();
        }
        if (!isDouble(pack)) {
            return List.of(pack);
        }
        ItemStack second = new ItemStack(Jetpack.HARNESS.get());
        second.setTag(pack.getTag().getCompound(SECOND));
        return List.of(pack, second);
    }

    /** Can this gun go on this harness as it is? Two different weapons can share one, but nobody flies with a weapon. */
    static boolean canAdd(ItemStack pack, ItemStack gun) {
        if (!hasGuns(pack)) {
            return true;
        }
        HarnessWeapon first = HarnessWeapons.on(pack);
        HarnessWeapon other = HarnessWeapons.of(gun);
        return first != null && other != null && first != other && !isDouble(pack);
    }

    /** Puts the gun on, next to the one that may be there. The weapon with the lower number is always the first, however they were put on. */
    static void add(ItemStack pack, ItemStack gun) {
        if (!hasGuns(pack)) {
            setGuns(pack, gun);
            return;
        }
        ItemStack there = guns(pack);
        boolean before = HarnessWeapons.of(gun).icon() < HarnessWeapons.of(there).icon();
        setGuns(pack, ItemStack.EMPTY);
        setGuns(pack, before ? gun : there);
        CompoundTag second = new CompoundTag();
        second.put(GUNS, (before ? there : gun).save(new CompoundTag()));
        pack.getOrCreateTag().put(SECOND, second);
    }

    /** Takes off the gun that detaching gives back: the second if there is one. */
    static void removeLast(ItemStack pack) {
        if (isDouble(pack)) {
            pack.removeTagKey(SECOND);
        } else {
            setGuns(pack, ItemStack.EMPTY);
        }
    }

    public static int rounds(ItemStack pack) {
        ItemStack guns = guns(pack);
        IGun gun = IGun.getIGunOrNull(guns);
        return gun == null ? 0 : gun.getCurrentAmmoCount(guns);
    }

    public static int capacity(ItemStack guns) {
        return TimelessAPI.getCommonGunIndex(IGun.getIGunOrNull(guns).getGunId(guns))
                .map(index -> AttachmentDataUtils.getAmmoCountWithAttachment(guns, index.getGunData())).orElse(0);
    }

    /** How long the attached guns take to reload. */
    public static int reloadTicks(ItemStack guns) {
        HarnessWeapon weapon = HarnessWeapons.of(guns);
        return weapon == null ? JetpackHandler.RELOAD_TICKS : weapon.reloadTicks();
    }

    static Component ammoName(ItemStack guns) {
        return TimelessAPI.getCommonGunIndex(IGun.getIGunOrNull(guns).getGunId(guns))
                .map(index -> AmmoItemBuilder.create().setId(index.getGunData().getAmmoId()).build().getHoverName()).orElse(Component.empty());
    }

    /** Ticks until the running reload is done, 0 when there is none. */
    public static int reloadTicksLeft(ItemStack pack, Level level) {
        if (pack.getTag() == null || !pack.getTag().contains(RELOAD_UNTIL)) {
            return 0;
        }
        long left = pack.getTag().getLong(RELOAD_UNTIL) - level.getGameTime();
        return left > 0 && left <= reloadTicks(guns(pack)) ? (int) left : 0;
    }

    @Override
    public Component getName(ItemStack stack) {
        HarnessWeapon weapon = HarnessWeapons.on(stack);
        return Component.translatable(this.getDescriptionId() + (isDouble(stack) ? ".double" : weapon != null ? "." + weapon.name() : hasGuns(stack) ? ".loaded" : ""));
    }

    @Override
    public void appendHoverText(ItemStack stack, @Nullable Level level, List<Component> lines, TooltipFlag flag) {
        ItemStack guns = guns(stack);
        if (guns.isEmpty()) {
            lines.add(Component.translatable("stonesarsenal.jetpack.tip.attach").withStyle(ChatFormatting.GRAY));
        } else if (HarnessWeapons.of(guns) != null) {
            String key = "key.stonesarsenal.harness_fire";
            for (ItemStack mount : mounts(stack)) {
                ItemStack gun = guns(mount);
                lines.add(Component.translatable("stonesarsenal.jetpack.tip.rounds", gun.getHoverName(), rounds(mount), capacity(gun)).withStyle(ChatFormatting.GOLD));
                lines.add(Component.translatable("stonesarsenal.harness.tip.fire", Component.keybind(key)).withStyle(ChatFormatting.GRAY));
                key = "key.stonesarsenal.harness_fire_second";
            }
            lines.add(Component.translatable("stonesarsenal.harness.tip.reload", Component.keybind("key.tacz.reload.desc")).withStyle(ChatFormatting.GRAY));
            if (!isDouble(stack)) {
                lines.add(Component.translatable("stonesarsenal.harness.tip.second").withStyle(ChatFormatting.GRAY));
            }
        } else {
            String variant = M250.variant(guns);
            lines.add(Component.translatable("stonesarsenal.jetpack.tip.rounds", Component.translatable("m250.gun." + variant + ".name"), rounds(stack), capacity(guns))
                    .withStyle(ChatFormatting.GOLD));
            lines.add(Component.translatable("stonesarsenal.jetpack.tip.boost", Component.keybind("key.jump"), Component.keybind("key.sneak")).withStyle(ChatFormatting.GRAY));
            lines.add(Component.translatable("stonesarsenal.jetpack.tip.reload", Component.keybind("key.tacz.reload.desc")).withStyle(ChatFormatting.GRAY));
        }
        if (!this.winged && HarnessWeapons.of(guns) == null) {
            lines.add(Component.translatable("stonesarsenal.jetpack.tip.elytra").withStyle(ChatFormatting.GRAY));
        }
        if (this.winged || !guns.isEmpty()) {
            lines.add(Component.translatable("stonesarsenal.jetpack.tip.detach").withStyle(ChatFormatting.DARK_GRAY));
        }
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        return this.swapWithEquipmentSlot(this, level, player, hand);
    }

    @Override
    public EquipmentSlot getEquipmentSlot() {
        return EquipmentSlot.CHEST;
    }

    @Override
    public SoundEvent getEquipSound() {
        return this.winged ? SoundEvents.ARMOR_EQUIP_ELYTRA : SoundEvents.ARMOR_EQUIP_LEATHER;
    }

    @Override
    public boolean isValidRepairItem(ItemStack stack, ItemStack material) {
        return this.winged && material.is(Items.PHANTOM_MEMBRANE);
    }

    @Override
    public boolean canElytraFly(ItemStack stack, LivingEntity entity) {
        return this.winged && ElytraItem.isFlyEnabled(stack);
    }

    @Override
    public boolean elytraFlightTick(ItemStack stack, LivingEntity entity, int flightTicks) {
        return Items.ELYTRA.elytraFlightTick(stack, entity, flightTicks);
    }
}
