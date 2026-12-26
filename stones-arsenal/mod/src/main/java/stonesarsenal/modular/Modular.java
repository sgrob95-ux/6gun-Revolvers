package stonesarsenal.modular;

import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.api.item.attachment.AttachmentType;
import com.tacz.guns.api.item.builder.AmmoItemBuilder;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.items.ItemHandlerHelper;
import stonesarsenal.modular.client.ModularClient;

import javax.annotation.Nullable;

/** The modular rifle: changing between the rifle and the weapon under its barrel, and its flashlight. */
public final class Modular {
    /** Namespace of its resources. Guns in existing worlds are saved under this name, so it must stay. */
    public static final String ID = "modularrifle";
    public static final ResourceLocation RIFLE = new ResourceLocation(ID, "rifle");
    public static final ResourceLocation FLASHLIGHT = new ResourceLocation(ID, "flashlight");
    /** What is loaded in the part that is not in use, saved in the item. */
    private static final String RIFLE_ROUNDS = "ModularRifleRounds";
    private static final String UNDER_ROUNDS = "ModularUnderBarrelRounds";
    private static final String UNDER_KIND = "ModularUnderBarrel";
    private static final String LIGHT = "ModularLight";

    private Modular() {
    }

    public static void setup() {
        ModularNetwork.register();
        MinecraftForge.EVENT_BUS.register(Modular.class);
        DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> ModularClient::setup);
    }

    public static boolean isModular(ItemStack stack) {
        IGun gun = IGun.getIGunOrNull(stack);
        return gun != null && ID.equals(gun.getGunId(stack).getNamespace());
    }

    /** The weapon that is mounted under the barrel, in use or not. */
    @Nullable
    public static UnderBarrel mounted(ItemStack stack) {
        ResourceLocation id = IGun.getIGunOrNull(stack).getAttachmentId(stack, AttachmentType.GRIP);
        for (UnderBarrel weapon : UnderBarrel.values()) {
            if (weapon.attachment.equals(id)) {
                return weapon;
            }
        }
        return null;
    }

    /** The under-barrel weapon that fires when the trigger is pulled, null for the rifle itself. */
    @Nullable
    public static UnderBarrel inUse(ItemStack stack) {
        ResourceLocation id = IGun.getIGunOrNull(stack).getGunId(stack);
        for (UnderBarrel weapon : UnderBarrel.values()) {
            if (weapon.gun.equals(id)) {
                return weapon;
            }
        }
        return null;
    }

    /** TaCZ has no slot for flashlights. This gun has no stock to change, so the flashlight uses that one. */
    public static boolean hasFlashlight(ItemStack stack) {
        return FLASHLIGHT.equals(IGun.getIGunOrNull(stack).getAttachmentId(stack, AttachmentType.STOCK));
    }

    public static boolean isLit(ItemStack stack) {
        return isModular(stack) && stack.getTag().getBoolean(LIGHT) && hasFlashlight(stack);
    }

    static void switchWeapon(ServerPlayer player) {
        ItemStack stack = player.getMainHandItem();
        if (!isModular(stack) || player.isSpectator()) {
            return;
        }
        UnderBarrel mounted = mounted(stack);
        if (inUse(stack) != null) {
            useRifle(stack);
            player.displayClientMessage(Component.translatable(ID + ".use.rifle"), true);
        } else if (mounted != null) {
            useUnderBarrel(stack, mounted);
            player.displayClientMessage(Component.translatable(ID + ".use." + mounted.gun.getPath()), true);
        } else {
            player.displayClientMessage(Component.translatable(ID + ".use.none"), true);
        }
    }

    static void switchLight(ServerPlayer player) {
        ItemStack stack = player.getMainHandItem();
        if (!isModular(stack) || player.isSpectator()) {
            return;
        }
        if (!hasFlashlight(stack)) {
            player.displayClientMessage(Component.translatable(ID + ".light.none"), true);
            return;
        }
        boolean on = !isLit(stack);
        stack.getTag().putBoolean(LIGHT, on);
        player.level().playSound(null, player.blockPosition(), SoundEvents.LEVER_CLICK, SoundSource.PLAYERS, 0.4F, on ? 1.9F : 1.6F);
    }

    /** The client notices that it holds another gun and draws it, which also ends a reload and brings the new gun's stats. */
    private static void useUnderBarrel(ItemStack stack, UnderBarrel weapon) {
        IGun gun = IGun.getIGunOrNull(stack);
        CompoundTag tag = stack.getOrCreateTag();
        tag.putInt(RIFLE_ROUNDS, gun.getCurrentAmmoCount(stack));
        int rounds = weapon.name().equals(tag.getString(UNDER_KIND)) ? tag.getInt(UNDER_ROUNDS) : 0;
        tag.remove(UNDER_KIND);
        tag.remove(UNDER_ROUNDS);
        gun.setGunId(stack, weapon.gun);
        gun.setCurrentAmmoCount(stack, rounds);
    }

    private static void useRifle(ItemStack stack) {
        IGun gun = IGun.getIGunOrNull(stack);
        CompoundTag tag = stack.getOrCreateTag();
        tag.putString(UNDER_KIND, inUse(stack).name());
        tag.putInt(UNDER_ROUNDS, gun.getCurrentAmmoCount(stack));
        gun.setGunId(stack, RIFLE);
        gun.setCurrentAmmoCount(stack, tag.getInt(RIFLE_ROUNDS));
        tag.remove(RIFLE_ROUNDS);
    }

    /** Taking the under-barrel weapon off brings the rifle back, and what was loaded in it goes back to the player. */
    @SubscribeEvent
    public static void onPlayerTick(TickEvent.PlayerTickEvent event) {
        if (event.phase != TickEvent.Phase.END || !(event.player instanceof ServerPlayer player)) {
            return;
        }
        ItemStack stack = player.getMainHandItem();
        if (!isModular(stack)) {
            return;
        }
        UnderBarrel inUse = inUse(stack);
        UnderBarrel mounted = mounted(stack);
        if (inUse != null && inUse != mounted) {
            useRifle(stack);
        }
        CompoundTag tag = stack.getOrCreateTag();
        if (tag.contains(UNDER_KIND) && (mounted == null || !mounted.name().equals(tag.getString(UNDER_KIND)))) {
            giveBack(player, tag);
            tag.remove(UNDER_KIND);
            tag.remove(UNDER_ROUNDS);
        }
    }

    private static void giveBack(ServerPlayer player, CompoundTag tag) {
        int rounds = tag.getInt(UNDER_ROUNDS);
        if (rounds <= 0 || player.isCreative()) {
            return;
        }
        for (UnderBarrel weapon : UnderBarrel.values()) {
            if (weapon.name().equals(tag.getString(UNDER_KIND))) {
                TimelessAPI.getCommonGunIndex(weapon.gun).ifPresent(index -> ItemHandlerHelper.giveItemToPlayer(player,
                        AmmoItemBuilder.create().setId(index.getGunData().getAmmoId()).setCount(rounds).build()));
            }
        }
    }
}
