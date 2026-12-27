package stonesarsenal.harness;

import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.entity.IGunOperator;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.api.item.gun.AbstractGunItem;
import com.tacz.guns.resource.pojo.data.gun.GunData;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.common.capabilities.ForgeCapabilities;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.LogicalSide;

import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;

/** Server side: runs the cycles and the reloads of the weapons on the harness. */
public final class HarnessHandler {
    /** Players who hold the fire key of the first and of the second weapon. */
    private static final List<Set<UUID>> FIRING = List.of(new HashSet<>(), new HashSet<>());

    private HarnessHandler() {
    }

    public static void setFiring(ServerPlayer player, int mount, boolean on) {
        if (!on) {
            FIRING.get(mount).remove(player.getUUID());
            return;
        }
        FIRING.get(mount).add(player.getUUID());
        // now and not in the next tick, or a short tap could be over before anybody looks
        List<ItemStack> mounts = HarnessItem.mounts(HarnessItem.worn(player));
        HarnessWeapon weapon = mount < mounts.size() ? HarnessWeapons.on(mounts.get(mount)) : null;
        if (weapon != null) {
            start(player, mounts.get(mount), weapon, true);
        }
    }

    @SubscribeEvent
    public static void onPlayerTick(TickEvent.PlayerTickEvent event) {
        if (event.phase != TickEvent.Phase.END || event.side != LogicalSide.SERVER || !(event.player instanceof ServerPlayer player)) {
            return;
        }
        List<ItemStack> mounts = HarnessItem.mounts(HarnessItem.worn(player));
        for (int i = 0; i < mounts.size(); i++) {
            HarnessWeapon weapon = HarnessWeapons.on(mounts.get(i));
            if (weapon != null) {
                finishReload(player, mounts.get(i));
                run(player, mounts.get(i), weapon, FIRING.get(i).contains(player.getUUID()));
            }
        }
    }

    /** The same for a mob with a harness, called in every tick. It fires weapon number i as long as firing[i] is set, and never has to reload. Returns whether any of them is busy with a burst. */
    public static boolean tickMob(LivingEntity mob, boolean... firing) {
        boolean busy = false;
        List<ItemStack> mounts = HarnessItem.mounts(HarnessItem.worn(mob));
        for (int i = 0; i < mounts.size(); i++) {
            ItemStack pack = mounts.get(i);
            HarnessWeapon weapon = HarnessWeapons.on(pack);
            if (weapon == null) {
                continue;
            }
            run(mob, pack, weapon, firing[i]);
            HarnessCycle cycle = HarnessCycle.of(pack, weapon, mob.level(), 0);
            if (cycle != null && cycle.isBusy()) {
                busy = true;
            } else if (HarnessItem.rounds(pack) < weapon.burst()) {
                ItemStack gun = HarnessItem.guns(pack);
                IGun.getIGunOrNull(gun).setCurrentAmmoCount(gun, HarnessItem.capacity(gun));
                HarnessItem.setGuns(pack, gun);
            }
        }
        return busy;
    }

    private static void run(LivingEntity player, ItemStack pack, HarnessWeapon weapon, boolean firing) {
        HarnessCycle cycle = HarnessCycle.of(pack, weapon, player.level(), 0);
        if (cycle == null) {
            if (firing) {
                start(player, pack, weapon, false);
            }
            return;
        }
        if (weapon.lowerTicks() > 0 && cycle.isLowering()) {
            sound(player, SoundEvents.PISTON_CONTRACT);
        }
        int shot = cycle.due();
        if (shot >= 0) {
            if (canFire(player) && weapon.refusal(player) == null) {
                fire(player, pack, weapon, shot);
            } else {
                HarnessCycle.cut(pack, shot);
            }
        }
    }

    @SubscribeEvent
    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        FIRING.forEach(players -> players.remove(event.getEntity().getUUID()));
    }

    static void startReload(ServerPlayer player) {
        if (!player.isAlive() || player.isSpectator() || IGun.mainHandHoldGun(player)) {
            return;
        }
        // two weapons reload side by side, each as long as it takes
        boolean reloading = false;
        ItemStack missing = ItemStack.EMPTY;
        for (ItemStack pack : HarnessItem.mounts(HarnessItem.worn(player))) {
            ItemStack gun = HarnessItem.guns(pack);
            HarnessWeapon weapon = HarnessWeapons.of(gun);
            if (weapon == null) {
                continue;
            }
            HarnessCycle cycle = HarnessCycle.of(pack, weapon, player.level(), 0);
            if (HarnessItem.reloadTicksLeft(pack, player.level()) > 0) {
                reloading = true;
            } else if (cycle != null && cycle.isBusy() || HarnessItem.rounds(pack) >= HarnessItem.capacity(gun)) {
                continue;
            } else if (IGunOperator.fromLivingEntity(player).needCheckAmmo() && !((AbstractGunItem) gun.getItem()).canReload(player, gun)) {
                missing = missing.isEmpty() ? gun : missing;
            } else {
                pack.getOrCreateTag().putLong(HarnessItem.RELOAD_UNTIL, player.level().getGameTime() + weapon.reloadTicks());
                reloading = true;
            }
        }
        if (!reloading && !missing.isEmpty()) {
            player.displayClientMessage(Component.translatable("stonesarsenal.harness.no_ammo", HarnessItem.ammoName(missing)), true);
        }
    }

    private static void finishReload(ServerPlayer player, ItemStack pack) {
        if (!pack.getTag().contains(HarnessItem.RELOAD_UNTIL) || HarnessItem.reloadTicksLeft(pack, player.level()) > 0) {
            return;
        }
        ItemStack stack = HarnessItem.guns(pack);
        AbstractGunItem gun = (AbstractGunItem) stack.getItem();
        int room = Math.max(0, HarnessItem.capacity(stack) - gun.getCurrentAmmoCount(stack));
        int found = !IGunOperator.fromLivingEntity(player).needCheckAmmo() ? room
                : gun.useDummyAmmo(stack) ? gun.findAndExtractDummyAmmo(stack, room)
                : player.getCapability(ForgeCapabilities.ITEM_HANDLER, null).map(items -> gun.findAndExtractInventoryAmmo(items, stack, room)).orElse(0);
        gun.setCurrentAmmoCount(stack, gun.getCurrentAmmoCount(stack) + found);
        pack.removeTagKey(HarnessItem.RELOAD_UNTIL);
        HarnessItem.setGuns(pack, stack);
    }

    private static boolean canFire(LivingEntity player) {
        return player.isAlive() && !player.isSpectator() && !player.isSleeping();
    }

    private static void start(LivingEntity player, ItemStack pack, HarnessWeapon weapon, boolean tell) {
        if (!canFire(player) || HarnessCycle.of(pack, weapon, player.level(), 0) != null || HarnessItem.reloadTicksLeft(pack, player.level()) > 0) {
            return;
        }
        int rounds = HarnessItem.rounds(pack);
        if (rounds == 0) {
            if (tell) {
                sound(player, SoundEvents.DISPENSER_FAIL);
            }
            return;
        }
        Component refusal = weapon.refusal(player);
        if (refusal != null) {
            if (tell && player instanceof ServerPlayer reader) {
                reader.displayClientMessage(refusal, true);
            }
            return;
        }
        HarnessCycle.start(pack, player.level(), Math.min(rounds, weapon.burst()));
        if (weapon.riseTicks() > 0) {
            sound(player, SoundEvents.PISTON_EXTEND);
        }
    }

    private static void sound(LivingEntity player, SoundEvent sound) {
        player.level().playSound(null, player.getX(), player.getY() + 1.5, player.getZ(), sound, player.getSoundSource(), 0.35F, 1.5F);
    }

    private static void fire(LivingEntity player, ItemStack pack, HarnessWeapon weapon, int shot) {
        ItemStack gun = HarnessItem.guns(pack);
        IGun item = IGun.getIGunOrNull(gun);
        GunData data = TimelessAPI.getCommonGunIndex(item.getGunId(gun)).map(index -> index.getGunData()).orElse(null);
        int rounds = item.getCurrentAmmoCount(gun);
        if (data == null || rounds <= 0) {
            HarnessCycle.cut(pack, shot);
            return;
        }
        item.setCurrentAmmoCount(gun, rounds - 1);
        HarnessItem.setGuns(pack, gun);
        weapon.fire(new HarnessShot(player, gun, data, shot));
    }
}
