package stonesarsenal.ssiar;

import com.tacz.guns.api.entity.IGunOperator;
import com.tacz.guns.api.event.common.GunReloadEvent;
import com.tacz.guns.api.event.common.GunShootEvent;
import com.tacz.guns.api.item.IGun;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;
import stonesarsenal.ssiar.client.SsiarClient;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/** The SSIAR, Stone's Standard Issue Automatic Rifle. TaCZ does the automatic fire; here is the charged shot, which launches a {@link StormOrb}. */
public final class Ssiar {
    /** Namespace of its resources. Guns in existing worlds are saved under this name, so it must stay. */
    public static final String ID = "ssiar";
    public static final ResourceLocation RIFLE = new ResourceLocation(ID, "ssiar");
    /** Rounds per charged shot, also in the texts of guns/ssiar/build.py. */
    public static final int COST = 10;
    /** From the key to the launch, the same as RELEASE in guns/ssiar/anims.py, and until the rifle can do something else again. */
    public static final int CHARGE_TICKS = 16;
    public static final int TOTAL_TICKS = 30;

    private static final DeferredRegister<EntityType<?>> ENTITIES = DeferredRegister.create(ForgeRegistries.ENTITY_TYPES, ID);
    private static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(ForgeRegistries.SOUND_EVENTS, ID);
    public static final RegistryObject<EntityType<StormOrb>> ORB = ENTITIES.register("storm_orb", () -> EntityType.Builder.<StormOrb>of(StormOrb::new, MobCategory.MISC)
            .sized(0.9F, 0.9F).fireImmune().noSave().clientTrackingRange(20).updateInterval(5).build(ID + ":storm_orb"));
    static final RegistryObject<SoundEvent> CHARGE = sound("charge");
    static final RegistryObject<SoundEvent> LAUNCH = sound("orb_launch");
    static final RegistryObject<SoundEvent> ZAP = sound("orb_zap");
    static final RegistryObject<SoundEvent> BURST = sound("orb_burst");

    /** Server side: who is charging, with which rifle, and for how many ticks. */
    private static final Map<UUID, Charge> CHARGES = new HashMap<>();

    private static final class Charge {
        private final ItemStack rifle;
        private int ticks;

        private Charge(ItemStack rifle) {
            this.rifle = rifle;
        }
    }

    private Ssiar() {
    }

    private static RegistryObject<SoundEvent> sound(String name) {
        return SOUNDS.register(name, () -> SoundEvent.createVariableRangeEvent(new ResourceLocation(ID, name)));
    }

    public static void setup() {
        IEventBus bus = FMLJavaModLoadingContext.get().getModEventBus();
        ENTITIES.register(bus);
        SOUNDS.register(bus);
        SsiarNetwork.register();
        MinecraftForge.EVENT_BUS.register(Ssiar.class);
        DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> SsiarClient::setup);
    }

    public static boolean isSsiar(ItemStack stack) {
        IGun gun = IGun.getIGunOrNull(stack);
        return gun != null && RIFLE.equals(gun.getGunId(stack));
    }

    /** Is the rifle in the player's hand drawn and not busy? Both sides ask this. */
    public static boolean isReady(Player player) {
        IGunOperator operator = IGunOperator.fromLivingEntity(player);
        return isSsiar(player.getMainHandItem()) && player.isAlive() && !player.isSpectator() && !operator.getSynReloadState().getStateType().isReloading()
                && operator.getSynDrawCoolDown() == 0 && operator.getSynMeleeCoolDown() == 0;
    }

    public static boolean hasRounds(Player player) {
        ItemStack stack = player.getMainHandItem();
        return !IGunOperator.fromLivingEntity(player).consumesAmmoOrNot() || IGun.getIGunOrNull(stack).getCurrentAmmoCount(stack) >= COST;
    }

    static void start(ServerPlayer player) {
        if (CHARGES.containsKey(player.getUUID()) || !isReady(player) || !hasRounds(player)) {
            return;
        }
        CHARGES.put(player.getUUID(), new Charge(player.getMainHandItem()));
        player.level().playSound(null, player, CHARGE.get(), SoundSource.PLAYERS, 1, 1);
    }

    @SubscribeEvent
    public static void onPlayerTick(TickEvent.PlayerTickEvent event) {
        if (event.phase != TickEvent.Phase.END || !(event.player instanceof ServerPlayer player)) {
            return;
        }
        Charge charge = CHARGES.get(player.getUUID());
        if (charge == null) {
            return;
        }
        charge.ticks++;
        if (charge.ticks <= CHARGE_TICKS && (player.getMainHandItem() != charge.rifle || !isReady(player))) {
            CHARGES.remove(player.getUUID());
        } else if (charge.ticks == CHARGE_TICKS) {
            launch(player, charge.rifle);
        } else if (charge.ticks >= TOTAL_TICKS) {
            CHARGES.remove(player.getUUID());
        }
    }

    private static void launch(ServerPlayer player, ItemStack stack) {
        if (!hasRounds(player)) {
            return;
        }
        if (IGunOperator.fromLivingEntity(player).consumesAmmoOrNot()) {
            IGun gun = IGun.getIGunOrNull(stack);
            gun.setCurrentAmmoCount(stack, gun.getCurrentAmmoCount(stack) - COST);
        }
        StormOrb.launch(player);
        player.level().playSound(null, player, LAUNCH.get(), SoundSource.PLAYERS, 1, 1);
    }

    /** No normal shots and no reload while the orb grows. The shooter's own game has its own timer for that, see SsiarClient. */
    @SubscribeEvent
    public static void onShoot(GunShootEvent event) {
        if (event.getLogicalSide().isServer() && isCharging(event.getShooter())) {
            event.setCanceled(true);
        }
    }

    @SubscribeEvent
    public static void onReload(GunReloadEvent event) {
        if (event.getLogicalSide().isServer() && isCharging(event.getEntity())) {
            event.setCanceled(true);
        }
    }

    private static boolean isCharging(LivingEntity shooter) {
        return CHARGES.containsKey(shooter.getUUID());
    }

    @SubscribeEvent
    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent event) {
        CHARGES.remove(event.getEntity().getUUID());
    }
}
