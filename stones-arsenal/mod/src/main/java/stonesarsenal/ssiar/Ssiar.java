package stonesarsenal.ssiar;

import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.entity.IGunOperator;
import com.tacz.guns.api.event.common.GunReloadEvent;
import com.tacz.guns.api.event.common.GunShootEvent;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.api.item.attachment.AttachmentType;
import com.tacz.guns.api.item.builder.AmmoItemBuilder;
import com.tacz.guns.api.item.gun.AbstractGunItem;
import com.tacz.guns.api.item.gun.FireMode;
import com.tacz.guns.resource.index.CommonAmmoIndex;
import com.tacz.guns.util.AttachmentDataUtils;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.OwnableEntity;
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
import net.minecraftforge.items.ItemHandlerHelper;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;
import stonesarsenal.bipod.BipodHandler;
import stonesarsenal.ssiar.client.SsiarClient;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;

/** The SSIAR, Stone's Standard Issue Automatic Rifle. TaCZ does the automatic fire; here is the charged shot, which launches a {@link StormOrb}. */
public final class Ssiar {
    /** Namespace of its resources. Guns in existing worlds are saved under this name, so it must stay. */
    public static final String ID = "ssiar";
    public static final ResourceLocation RIFLE = new ResourceLocation(ID, "ssiar");
    private static final ResourceLocation GUIDANCE_LASER = new ResourceLocation(ID, "guidance_laser");
    private static final ResourceLocation SURGE_GRIP = new ResourceLocation(ID, "surge_grip");
    private static final ResourceLocation SILENCER = new ResourceLocation(ID, "quiet_storm");
    private static final ResourceLocation DRUM = new ResourceLocation(ID, "pulse_drum");
    /** Also in the texts of guns/ssiar/build.py. */
    private static final int DRUM_ROUNDS = 360;
    /** The surge grip makes every magazine this many times as big. */
    private static final int GRIP_ROUNDS = 5;
    public static final ResourceLocation SCOPE = new ResourceLocation(ID, "storm_scope");
    /** What a rifle needs to have on it for a white charge. Also in the texts of guns/ssiar/build.py. */
    private static final Map<AttachmentType, ResourceLocation> WHITE_KIT = Map.of(AttachmentType.SCOPE, SCOPE, AttachmentType.MUZZLE, SILENCER, AttachmentType.STOCK, new ResourceLocation(ID, "precision_stock"),
            AttachmentType.LASER, GUIDANCE_LASER, AttachmentType.GRIP, SURGE_GRIP, AttachmentType.EXTENDED_MAG, new ResourceLocation(ID, "thrower_cell"));
    private static final float BIPOD_SPREAD = 1F / 3F, BIPOD_KICK = 0.35F;
    /** Turns the legs of the bipod down. They are folded forward under the fork, FOLD in guns/ssiar/guns.py. */
    public static final float LEGS = 89;
    /** Rounds per charged shot, also in the texts of guns/ssiar/build.py. */
    private static final int COST = 10, GRIP_COST = 1;
    /** The orbs of a rifle with the surge grip hurt, reach, fly and throw this many times as much. */
    static final int GRIP_POWER = 2;
    /** How many times as fast an orb grows and overcharges with the surge grip: FAST in guns/ssiar/anims.py. */
    private static final float GRIP_SPEED = 5.6F;
    /** The same for the silencer. Together with the grip it is both times each other: MUZZLE in guns/ssiar/anims.py. */
    private static final float SILENCER_SPEED = 2;
    /** Until the orb can be launched, unless the rifle has the surge grip, and how much longer it grows while the key is held: RELEASE and FULL in guns/ssiar/anims.py. */
    public static final int CHARGE_TICKS = 16;
    public static final int FULL_TICKS = 60;
    /** Held for this much longer it is overcharged and turns red. That takes SURGE_TICKS to show, the length of surge() in anims.py. */
    public static final int RED_TICKS = 80;
    public static final int SURGE_TICKS = 10;
    /** With {@link #WHITE_KIT} a red charge that is held for this much longer turns white. The silencer and the grip in it make that a lot shorter. */
    private static final int WHITE_TICKS = 400;
    /** Age at which a charge turns red. */
    public static final int RED_AGE = CHARGE_TICKS + FULL_TICKS + RED_TICKS;
    /** After the launch, until the rifle can do something else again. */
    public static final int RECOVER_TICKS = 14;
    /** Packets do not always arrive in the tick they were sent for, so a launch may come this much early. */
    private static final int EARLY_TICKS = 5;
    private static final int RED_EARLY_TICKS = 2;

    private static final DeferredRegister<EntityType<?>> ENTITIES = DeferredRegister.create(ForgeRegistries.ENTITY_TYPES, ID);
    private static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(ForgeRegistries.SOUND_EVENTS, ID);
    public static final RegistryObject<EntityType<StormOrb>> ORB = ENTITIES.register("storm_orb", () -> EntityType.Builder.<StormOrb>of(StormOrb::new, MobCategory.MISC)
            .sized(0.9F, 0.9F).fireImmune().noSave().clientTrackingRange(20).updateInterval(5).build(ID + ":storm_orb"));
    /** Goes round while somebody charges, see client/ChargeHum. */
    public static final RegistryObject<SoundEvent> CHARGE = sound("charge");
    public static final RegistryObject<SoundEvent> ALARM = sound("alarm");
    public static final RegistryObject<SoundEvent> ARC = sound("arc");
    public static final RegistryObject<SoundEvent> RED_BURST = sound("red_burst");
    private static final RegistryObject<SoundEvent> SURGE = sound("surge");
    /** All of these belong to the white charge. The first three go round while it is held. */
    public static final RegistryObject<SoundEvent> WHITE_ALARM = sound("white_alarm");
    public static final RegistryObject<SoundEvent> SIREN = sound("siren");
    public static final RegistryObject<SoundEvent> SYNTH = sound("synth");
    public static final RegistryObject<SoundEvent> WHITE_BURST = sound("white_burst");
    private static final RegistryObject<SoundEvent> WHITE_SURGE = sound("white_surge");
    private static final RegistryObject<SoundEvent> CHARGE_FULL = sound("charge_full");
    /** Goes round while the lightning thrower fires, see client/StreamSound. */
    public static final RegistryObject<SoundEvent> STREAM = sound("stream");
    public static final RegistryObject<SoundEvent> LAUNCH = sound("orb_launch");
    static final RegistryObject<SoundEvent> ZAP = sound("orb_zap");
    static final RegistryObject<SoundEvent> BURST = sound("orb_burst");

    /** Server side: who is charging, with which rifle, and for how many ticks. */
    private static final Map<UUID, Charge> CHARGES = new HashMap<>();

    private static final class Charge {
        private final ItemStack rifle;
        private final float speed;
        private final float whiteAge;
        /** See {@link #advance}. */
        private float age;
        /** Ticks since the launch, 0 before it. */
        private int launched;
        private boolean released;

        private Charge(ItemStack rifle) {
            this.rifle = rifle;
            this.speed = chargeSpeed(rifle);
            this.whiteAge = whiteAge(rifle);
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
        BipodHandler.add(new BipodHandler.Bipod(ID, Ssiar::isSsiar, BIPOD_SPREAD, BIPOD_KICK));
        MinecraftForge.EVENT_BUS.register(Cell.class);
        MinecraftForge.EVENT_BUS.register(LightningThrower.class);
        MinecraftForge.EVENT_BUS.register(Shockwave.class);
        MinecraftForge.EVENT_BUS.register(DeadZones.class);
        MinecraftForge.EVENT_BUS.register(SoftLanding.class);
        MinecraftForge.EVENT_BUS.register(Aftermath.class);
        Crater.setup(bus);
        MinecraftForge.EVENT_BUS.register(FireControl.class);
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

    /** With the guidance laser in the laser slot a storm orb flies to where its shooter points. */
    static boolean hasGuidance(ItemStack stack) {
        return isSsiar(stack) && GUIDANCE_LASER.equals(IGun.getIGunOrNull(stack).getAttachmentId(stack, AttachmentType.LASER));
    }

    public static boolean hasStormScope(ItemStack stack) {
        return isSsiar(stack) && SCOPE.equals(IGun.getIGunOrNull(stack).getAttachmentId(stack, AttachmentType.SCOPE));
    }

    private static boolean hasSurgeGrip(ItemStack stack) {
        return isSsiar(stack) && SURGE_GRIP.equals(IGun.getIGunOrNull(stack).getAttachmentId(stack, AttachmentType.GRIP));
    }

    public static float chargeSpeed(ItemStack stack) {
        return (hasSurgeGrip(stack) ? GRIP_SPEED : 1) * (hasSilencer(stack) ? SILENCER_SPEED : 1);
    }

    /** The silencer makes the shots quiet and charges faster. */
    public static boolean hasSilencer(ItemStack stack) {
        return isSsiar(stack) && SILENCER.equals(IGun.getIGunOrNull(stack).getAttachmentId(stack, AttachmentType.MUZZLE));
    }

    /** The drum is only a bigger magazine, so it is not one of the {@link Cell}s. */
    public static boolean hasDrum(ItemStack stack) {
        return isSsiar(stack) && DRUM.equals(IGun.getIGunOrNull(stack).getAttachmentId(stack, AttachmentType.EXTENDED_MAG));
    }

    /** How many rounds fit in, where TaCZ counts this many for the cell in the ammo slot. */
    public static int magazine(ItemStack stack, int rounds) {
        return (hasDrum(stack) ? DRUM_ROUNDS : rounds) * (hasSurgeGrip(stack) ? GRIP_ROUNDS : 1);
    }

    /** What does not fit in any more after the grip has been taken off goes back to the player. */
    public static void giveBackExtraRounds(ServerPlayer player, ItemStack stack) {
        TimelessAPI.getCommonGunIndex(RIFLE).ifPresent(index -> {
            AbstractGunItem gun = (AbstractGunItem) stack.getItem();
            int most = AttachmentDataUtils.getAmmoCountWithAttachment(stack, index.getGunData()), extra = gun.getCurrentAmmoCount(stack) - most;
            if (extra <= 0) {
                return;
            }
            gun.setCurrentAmmoCount(stack, most);
            if (player.isCreative()) {
                return;
            }
            if (gun.useDummyAmmo(stack)) {
                gun.addDummyAmmoAmount(stack, extra);
                return;
            }
            ResourceLocation ammo = index.getGunData().getAmmoId();
            int stackSize = TimelessAPI.getCommonAmmoIndex(ammo).map(CommonAmmoIndex::getStackSize).orElse(1);
            for (int left = extra; left > 0; left -= stackSize) {
                ItemHandlerHelper.giveItemToPlayer(player, AmmoItemBuilder.create().setId(ammo).setCount(Math.min(left, stackSize)).build());
            }
        });
    }

    /** Only a rifle with every one of its own attachments on it can do that. */
    private static boolean canTurnWhite(ItemStack stack) {
        IGun gun = isSsiar(stack) ? IGun.getIGunOrNull(stack) : null;
        return gun != null && WHITE_KIT.entrySet().stream().allMatch(part -> part.getValue().equals(gun.getAttachmentId(stack, part.getKey())));
    }

    /** Age at which a charge of this rifle turns white, more than it ever gets to without {@link #WHITE_KIT}. */
    public static float whiteAge(ItemStack stack) {
        return canTurnWhite(stack) ? RED_AGE + WHITE_TICKS / chargeSpeed(stack) : Float.MAX_VALUE;
    }

    /** Lets a charge grow for one tick. Its age counts in ticks of a rifle without the grip. Once it is red it counts real ticks, as what the rifle shows then takes the same time with every grip. */
    public static float advance(float age, float speed) {
        return age + (isRed(age) ? 1 : speed);
    }

    /** With the surge grip a tap goes off at once. */
    public static boolean canLaunch(float age, float speed) {
        return speed >= GRIP_SPEED || age >= CHARGE_TICKS;
    }

    /** Nobody whom the shooter's lightning should hurt: the shooter, their mount, team and pets, and players they may not fight. */
    static boolean isFriend(Entity shooter, Entity entity) {
        return entity == shooter || entity.isPassengerOfSameVehicle(shooter) || shooter.isAlliedTo(entity)
                || entity instanceof OwnableEntity pet && shooter.getUUID().equals(pet.getOwnerUUID())
                || entity instanceof Player other && shooter instanceof Player player && !player.canHarmPlayer(other);
    }

    public static boolean hasRounds(Player player) {
        ItemStack stack = player.getMainHandItem();
        return !IGunOperator.fromLivingEntity(player).consumesAmmoOrNot() || IGun.getIGunOrNull(stack).getCurrentAmmoCount(stack) >= cost(stack);
    }

    /** Rounds that a charged shot of this rifle takes. */
    public static int cost(ItemStack stack) {
        return hasSurgeGrip(stack) ? GRIP_COST : COST;
    }

    static void start(ServerPlayer player) {
        if (CHARGES.containsKey(player.getUUID()) || !isReady(player) || !hasRounds(player)) {
            return;
        }
        CHARGES.put(player.getUUID(), new Charge(player.getMainHandItem()));
        SsiarNetwork.sendHum(player, true);
    }

    /** Bursts are only for the rifle itself. With a cell the fire mode key goes on to the next mode, which is automatic. */
    private static void skipBurst(ItemStack stack) {
        if (Cell.of(stack) != null) {
            IGun gun = IGun.getIGunOrNull(stack);
            if (gun.getFireMode(stack) == FireMode.BURST) {
                gun.setFireMode(stack, FireMode.AUTO);
            }
        }
    }

    /** The key was let go, and the shooter's game has shown the launch. */
    static void release(ServerPlayer player) {
        Charge charge = CHARGES.get(player.getUUID());
        if (charge != null) {
            charge.released = true;
        }
    }

    static void cancel(ServerPlayer player) {
        Charge charge = CHARGES.get(player.getUUID());
        if (charge != null && charge.launched == 0) {
            callOff(player);
        }
    }

    private static void callOff(ServerPlayer player) {
        CHARGES.remove(player.getUUID());
        SsiarNetwork.sendHum(player, false);
    }

    /** Did a charge get to this age in the last tick? */
    public static boolean reached(float before, float now, float age) {
        return before < age && now >= age;
    }

    /** From 0 for a tap to 1 when the key was held long enough. */
    public static float power(float age) {
        return Mth.clamp((age - CHARGE_TICKS) / FULL_TICKS, 0, 1);
    }

    /** Held for so long that it turned red? */
    public static boolean isRed(float age) {
        return age >= RED_AGE;
    }

    @SubscribeEvent
    public static void onPlayerTick(TickEvent.PlayerTickEvent event) {
        if (event.phase != TickEvent.Phase.END || !(event.player instanceof ServerPlayer player)) {
            return;
        }
        skipBurst(player.getMainHandItem());
        Charge charge = CHARGES.get(player.getUUID());
        if (charge == null) {
            return;
        }
        if (charge.launched > 0) {
            if (++charge.launched > RECOVER_TICKS) {
                CHARGES.remove(player.getUUID());
            }
            return;
        }
        float before = charge.age;
        charge.age = advance(before, charge.speed);
        if (player.getMainHandItem() != charge.rifle || !isReady(player)) {
            callOff(player);
        } else if (charge.released && canLaunch(charge.age + EARLY_TICKS, charge.speed)) {
            charge.launched = 1;
            SsiarNetwork.sendHum(player, false);
            StormOrb.Heat heat = charge.age + RED_EARLY_TICKS >= charge.whiteAge ? StormOrb.Heat.WHITE : isRed(charge.age + RED_EARLY_TICKS * charge.speed) ? StormOrb.Heat.RED : StormOrb.Heat.BLUE;
            launch(player, charge.rifle, power(charge.age), heat);
        } else if (reached(before, charge.age, CHARGE_TICKS + FULL_TICKS)) {
            player.level().playSound(null, player, CHARGE_FULL.get(), SoundSource.PLAYERS, 1, 1);
        } else if (reached(before, charge.age, RED_AGE)) {
            player.level().playSound(null, player, SURGE.get(), SoundSource.PLAYERS, 2, 1);
        } else if (reached(before, charge.age, charge.whiteAge)) {
            player.level().playSound(null, player, WHITE_SURGE.get(), SoundSource.PLAYERS, 3, 1);
        }
        if (charge.launched == 0 && charge.age >= charge.whiteAge && CHARGES.get(player.getUUID()) == charge) {
            WhiteArcs.tick(player);
        }
    }

    private static void launch(ServerPlayer player, ItemStack stack, float power, StormOrb.Heat heat) {
        if (!hasRounds(player)) {
            return;
        }
        if (IGunOperator.fromLivingEntity(player).consumesAmmoOrNot()) {
            IGun gun = IGun.getIGunOrNull(stack);
            gun.setCurrentAmmoCount(stack, gun.getCurrentAmmoCount(stack) - cost(stack));
        }
        StormOrb.launch(player, power, heat, hasSurgeGrip(stack) ? GRIP_POWER : 1);
        boolean red = heat != StormOrb.Heat.BLUE;
        // deeper for a bigger one
        player.level().playSound(null, player, LAUNCH.get(), SoundSource.PLAYERS, red ? 4 : 1 + power, heat == StormOrb.Heat.WHITE ? 0.5F : red ? 0.6F : 1 - 0.25F * power);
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
