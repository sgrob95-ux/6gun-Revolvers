package stonesarsenal.jetpack;

import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.entity.IGunOperator;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.api.item.gun.AbstractGunItem;
import com.tacz.guns.entity.EntityKineticBullet;
import com.tacz.guns.resource.modifier.AttachmentCacheProperty;
import com.tacz.guns.resource.pojo.data.gun.BulletData;
import com.tacz.guns.resource.pojo.data.gun.GunData;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.capabilities.ForgeCapabilities;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.LogicalSide;
import net.minecraftforge.fml.util.ObfuscationReflectionHelper;
import stonesarsenal.harness.HarnessCycle;
import stonesarsenal.harness.HarnessWeapons;
import stonesarsenal.m250.M250;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/** Server side: the bullets, the ammo, the reload and the falls. The movement itself happens in the player's own game, as all player movement does. */
public final class JetpackHandler {
    /** As long as the pair takes to reload in the hands. */
    public static final int RELOAD_TICKS = 85;
    private static final int TRIPLE_BARREL_POWER = 3;
    private static final float SPREAD = 3;
    private static final double GRAVITY = 0.08;
    private static final Map<UUID, Flight> FLIGHTS = new HashMap<>();

    private static final class Flight {
        boolean boosting;
        boolean left;
        double lastY;
        AttachmentCacheProperty stats;
    }

    private JetpackHandler() {
    }

    /**
     * May this player boost right now? Both sides ask this, so it only looks at things that both know.
     * A reload does not stop it: the rounds that are left keep firing until the fresh drums are in, or no reload in flight would be survivable without wings.
     */
    public static boolean canBoost(Player player, ItemStack pack) {
        return !player.getAbilities().flying && canBoostWhenNotFlying(player, pack);
    }

    /** The same, except that Minecraft's own creative flying may still be on. */
    public static boolean canBoostWhenNotFlying(Player player, ItemStack pack) {
        return JetpackItem.isJetpack(pack) && player.getMainHandItem().isEmpty() && player.isAlive() && !player.isSpectator() && !player.isPassenger()
                && !player.isSleeping() && JetpackItem.rounds(pack) > 0;
    }

    /**
     * How many times the normal thrust the guns give, which is also how many rounds they fire per tick. The triple barrel makes it three,
     * except while hovering: there is no speed to gain there, and at three rounds per tick a normal magazine would not last for a reload.
     */
    public static int power(Player player, ItemStack guns) {
        boolean hovering = player.isShiftKeyDown() && !player.isFallFlying();
        return M250.hasTripleBarrel(guns) && !hovering ? TRIPLE_BARREL_POWER : 1;
    }

    static void setBoosting(ServerPlayer player, boolean on) {
        Flight flight = FLIGHTS.computeIfAbsent(player.getUUID(), id -> new Flight());
        flight.boosting = on;
        flight.stats = null;
    }

    static void startReload(ServerPlayer player) {
        if (!player.isAlive() || player.isSpectator() || IGun.mainHandHoldGun(player)) {
            return;
        }
        // two weapons reload side by side, each as long as it takes
        boolean reloading = false;
        ItemStack missing = ItemStack.EMPTY;
        for (ItemStack pack : JetpackItem.mounts(JetpackItem.worn(player))) {
            ItemStack guns = JetpackItem.guns(pack);
            if (JetpackItem.reloadTicksLeft(pack, player.level()) > 0) {
                reloading = true;
            } else if (isFiring(player, pack) || JetpackItem.rounds(pack) >= JetpackItem.capacity(guns)) {
                continue;
            } else if (IGunOperator.fromLivingEntity(player).needCheckAmmo() && !((AbstractGunItem) guns.getItem()).canReload(player, guns)) {
                missing = missing.isEmpty() ? guns : missing;
            } else {
                pack.getOrCreateTag().putLong(JetpackItem.RELOAD_UNTIL, player.level().getGameTime() + JetpackItem.reloadTicks(guns));
                reloading = true;
            }
        }
        if (!reloading && !missing.isEmpty()) {
            player.displayClientMessage(Component.translatable("stonesarsenal.jetpack.no_ammo", JetpackItem.ammoName(missing)), true);
        }
    }

    private static boolean isFiring(ServerPlayer player, ItemStack pack) {
        HarnessCycle cycle = HarnessCycle.of(pack, HarnessWeapons.on(pack), player.level(), 0);
        return cycle != null && cycle.isBusy();
    }

    @SubscribeEvent
    public static void onPlayerTick(TickEvent.PlayerTickEvent event) {
        if (event.phase != TickEvent.Phase.END || event.side != LogicalSide.SERVER || !(event.player instanceof ServerPlayer player)) {
            return;
        }
        ItemStack pack = JetpackItem.worn(player);
        for (ItemStack mount : JetpackItem.mounts(pack)) {
            if (mount.getTag().contains(JetpackItem.RELOAD_UNTIL) && JetpackItem.reloadTicksLeft(mount, player.level()) == 0) {
                finishReload(player, mount);
            }
        }
        Flight flight = FLIGHTS.get(player.getUUID());
        if (flight == null) {
            return;
        }
        if (flight.boosting && canBoost(player, pack)) {
            fire(player, pack, flight);
            catchFall(player, flight);
        }
        flight.lastY = player.getY();
    }

    @SubscribeEvent
    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        FLIGHTS.remove(event.getEntity().getUUID());
    }

    private static void finishReload(ServerPlayer player, ItemStack pack) {
        ItemStack guns = JetpackItem.guns(pack);
        AbstractGunItem gun = (AbstractGunItem) guns.getItem();
        int room = Math.max(0, JetpackItem.capacity(guns) - gun.getCurrentAmmoCount(guns));
        int found = !IGunOperator.fromLivingEntity(player).needCheckAmmo() ? room
                : gun.useDummyAmmo(guns) ? gun.findAndExtractDummyAmmo(guns, room)
                : player.getCapability(ForgeCapabilities.ITEM_HANDLER, null).map(items -> gun.findAndExtractInventoryAmmo(items, guns, room)).orElse(0);
        gun.setCurrentAmmoCount(guns, gun.getCurrentAmmoCount(guns) + found);
        pack.removeTagKey(JetpackItem.RELOAD_UNTIL);
        JetpackItem.setGuns(pack, guns);
    }

    /** One round per tick, left and right in turn: 1200 a minute, the same as the pair in the hands. The triple barrel fires three. */
    private static void fire(ServerPlayer player, ItemStack pack, Flight flight) {
        ItemStack guns = JetpackItem.guns(pack);
        IGun gun = IGun.getIGunOrNull(guns);
        GunData data = TimelessAPI.getCommonGunIndex(gun.getGunId(guns)).map(index -> index.getGunData()).orElse(null);
        if (data == null) {
            return;
        }
        int rounds = Math.min(power(player, guns), gun.getCurrentAmmoCount(guns));
        gun.setCurrentAmmoCount(guns, gun.getCurrentAmmoCount(guns) - rounds);
        JetpackItem.setGuns(pack, guns);
        if (flight.stats == null) {
            flight.stats = new AttachmentCacheProperty();
            flight.stats.eval(guns, data);
        }
        flight.left = !flight.left;
        Vec3 exhaust = exhaust(player);
        BulletData round = data.getBulletData();
        // a bullet takes its damage from the gun in the shooter's hand, and that hand is empty
        IGunOperator operator = IGunOperator.fromLivingEntity(player);
        AttachmentCacheProperty held = operator.getCacheProperty();
        operator.updateCacheProperty(flight.stats);
        try {
            Vec3 muzzle = muzzle(player, flight.left);
            for (int i = 0; i < rounds; i++) {
                EntityKineticBullet bullet = new EntityKineticBullet(player.level(), player, guns, data.getAmmoId(), gun.getGunId(guns), gun.getGunDisplayId(guns),
                        round.hasTracerAmmo() && operator.nextBulletIsTracer(round.getTracerCountInterval()), data, round);
                bullet.moveTo(muzzle.x, muzzle.y, muzzle.z);
                bullet.shoot(exhaust.x, exhaust.y, exhaust.z, round.getSpeed() / 20, SPREAD);
                player.level().addFreshEntity(bullet);
            }
        } finally {
            operator.updateCacheProperty(held);
        }
    }

    /** The way the barrels point: at the feet, which is backwards while gliding. */
    public static Vec3 exhaust(Player player) {
        return player.isFallFlying() ? player.getLookAngle().scale(-1) : new Vec3(0, -1, 0);
    }

    /** Roughly where the muzzle of the left or right gun is in the world. */
    public static Vec3 muzzle(Player player, boolean left) {
        Vec3 side = Vec3.directionFromRotation(0, player.yBodyRot + 90).scale(left ? -0.19 : 0.19);
        Vec3 at = player.position().add(side);
        return player.isFallFlying() ? at.add(0, 0.7, 0) : at.add(Vec3.directionFromRotation(0, player.yBodyRot).scale(player.isCrouching() ? -0.75 : -0.33)).add(0, 0.3, 0);
    }

    /** The fall that counts is only as deep as the speed that is left, and the server must not take the flight for cheating. */
    private static void catchFall(ServerPlayer player, Flight flight) {
        double falling = Math.max(0, flight.lastY - player.getY());
        player.fallDistance = Math.min(player.fallDistance, (float) (falling * falling / (2 * GRAVITY)));
        // aboveGroundTickCount: a server that forbids flying kicks at 80
        ObfuscationReflectionHelper.setPrivateValue(ServerGamePacketListenerImpl.class, player.connection, 0, "f_9737_");
    }
}
