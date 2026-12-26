package stonesarsenal.jetpack.client;

import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.client.input.ReloadKey;
import com.tacz.guns.client.sound.SoundPlayManager;
import com.tacz.guns.sound.SoundManager;
import com.tacz.guns.util.InputExtraCheck;
import com.mojang.blaze3d.platform.InputConstants;
import com.mojang.logging.LogUtils;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.entity.ArmorStandRenderer;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.player.PlayerRenderer;
import net.minecraft.client.renderer.item.ItemProperties;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.client.event.InputEvent;
import net.minecraftforge.client.event.RegisterGuiOverlaysEvent;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.LogicalSide;
import net.minecraftforge.fml.util.ObfuscationReflectionHelper;
import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import org.lwjgl.glfw.GLFW;
import org.slf4j.Logger;
import stonesarsenal.StonesArsenal;
import stonesarsenal.harness.HarnessCycle;
import stonesarsenal.harness.HarnessWeapon;
import stonesarsenal.harness.HarnessWeapons;
import stonesarsenal.harness.client.HarnessClient;
import stonesarsenal.harness.client.HarnessModel;
import stonesarsenal.jetpack.Jetpack;
import stonesarsenal.jetpack.JetpackHandler;
import stonesarsenal.jetpack.JetpackItem;
import stonesarsenal.jetpack.JetpackNetwork;

import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;

/** The player's side of the jetpack: the keys, the thrust, and what everybody nearby sees and hears of it. */
public final class JetpackClient {
    private static final Logger LOGGER = LogUtils.getLogger();
    /** Blocks per tick. Upwards this is 11 blocks a second. */
    private static final double CLIMB = 0.55;
    private static final double THRUST = 0.17;
    private static final double SIDEWAYS = 0.045;
    /** What Minecraft itself adds per tick for the movement keys in the air. */
    private static final double AIR_CONTROL = 0.02;
    /** Gliding: the speed it works up to, a little above a firework rocket, and how fast it gets there. */
    private static final double GLIDE_SPEED = 1.75;
    private static final double GLIDE_PULL = 0.18;
    /** Ticks the jump key has to be held, so that a plain jump or opening the wings does not waste rounds. */
    private static final int AFTER_JUMP = 3;
    private static final int BEFORE_GLIDE = 4;
    /** Ticks that a tap in the air boosts for at least. Shorter than this it is over before anybody sees it. */
    private static final int BURST = 5;
    /** How often in one game the player is told why a jump did not boost, and how often the log is. */
    private static final int MAX_HINTS = 5;
    private static final int MAX_LOG_LINES = 40;

    private static int held;
    private static boolean pressedOnGround;
    private static boolean pressedForWings;
    private static boolean wasOnGround;
    private static boolean wasGliding;
    private static boolean boosting;
    private static int burst;
    private static boolean pressBoosted;
    private static boolean everBoosted;
    private static int hints;
    private static int logLines;
    private static final Map<Player, Track[]> TRACKS = new WeakHashMap<>();

    /** What was last seen of the guns on one mount of a player's harness. Every round that disappears from them is a shot. */
    static final class Track {
        int rounds = -1;
        boolean left;
        boolean reloading;
        long shotAt;
        int reloadAge;
    }

    private JetpackClient() {
    }

    public static void setup() {
        IEventBus bus = FMLJavaModLoadingContext.get().getModEventBus();
        bus.addListener(JetpackClient::onSetup);
        bus.addListener(JetpackClient::onOverlays);
        bus.addListener((EntityRenderersEvent.RegisterLayerDefinitions event) -> {
            event.registerLayerDefinition(JetpackLayer.PLAIN, () -> JetpackLayer.harness(false));
            event.registerLayerDefinition(JetpackLayer.WINGED, () -> JetpackLayer.harness(true));
        });
        bus.addListener(JetpackClient::onLayers);
        MinecraftForge.EVENT_BUS.register(JetpackClient.class);
    }

    private static void onSetup(FMLClientSetupEvent event) {
        event.enqueueWork(() -> {
            for (JetpackItem item : new JetpackItem[]{Jetpack.HARNESS.get(), Jetpack.WINGED_HARNESS.get()}) {
                ItemProperties.register(item, new ResourceLocation(StonesArsenal.ID, "guns"), (stack, level, entity, seed) -> icon(stack));
            }
        });
    }

    /** The picture of a harness with two weapons, the same number as in guns/gun-jetpack/build.py. */
    private static final int DOUBLE_ICON = 100;

    private static float icon(ItemStack pack) {
        if (JetpackItem.isDouble(pack)) {
            return DOUBLE_ICON;
        }
        HarnessWeapon weapon = HarnessWeapons.on(pack);
        return weapon != null ? weapon.icon() : JetpackItem.hasGuns(pack) ? 1 : 0;
    }

    private static void onOverlays(RegisterGuiOverlaysEvent event) {
        event.registerAboveAll("jetpack", JetpackHud::render);
    }

    private static void onLayers(EntityRenderersEvent.AddLayers event) {
        for (String skin : event.getSkins()) {
            PlayerRenderer renderer = event.getSkin(skin);
            addLayers(renderer, event);
        }
        ArmorStandRenderer stand = event.getRenderer(EntityType.ARMOR_STAND);
        addLayers(stand, event);
    }

    private static <T extends LivingEntity, M extends HumanoidModel<T>> void addLayers(LivingEntityRenderer<T, M> renderer, EntityRenderersEvent.AddLayers event) {
        if (renderer != null) {
            renderer.addLayer(new JetpackLayer.Wings<>(renderer, event.getEntityModels()));
            renderer.addLayer(new JetpackLayer<>(renderer, event.getEntityModels()));
        }
    }

    static Track track(LivingEntity wearer) {
        return wearer instanceof Player player ? TRACKS.containsKey(player) ? TRACKS.get(player)[0] : null : null;
    }

    public static boolean isBoosting() {
        return boosting;
    }

    @SubscribeEvent
    public static void onKey(InputEvent.Key event) {
        if (event.getAction() == GLFW.GLFW_PRESS) {
            onPress(InputConstants.getKey(event.getKey(), event.getScanCode()));
        }
    }

    @SubscribeEvent
    public static void onMouse(InputEvent.MouseButton.Post event) {
        if (event.getAction() == GLFW.GLFW_PRESS) {
            onPress(InputConstants.Type.MOUSE.getOrCreate(event.getButton()));
        }
    }

    /** TaCZ's own reload key. TaCZ ignores it without a gun in the hand, and with one it is not ours. */
    private static void onPress(InputConstants.Key key) {
        LocalPlayer player = Minecraft.getInstance().player;
        if (player != null && InputExtraCheck.isInGame() && ReloadKey.RELOAD_KEY.isActiveAndMatches(key) && !IGun.mainHandHoldGun(player) && JetpackItem.hasGuns(JetpackItem.worn(player))) {
            JetpackNetwork.sendReload();
        }
    }

    @SubscribeEvent
    public static void onPlayerTick(TickEvent.PlayerTickEvent event) {
        if (event.phase != TickEvent.Phase.START || event.side != LogicalSide.CLIENT || !(event.player instanceof LocalPlayer player)) {
            return;
        }
        ItemStack pack = JetpackItem.worn(player);
        if (!player.input.jumping) {
            if (held > 0 && !pressBoosted && JetpackItem.isJetpack(pack)) {
                explain(player, pack);
            }
            held = 0;
        } else if (held++ == 0) {
            pressedOnGround = wasOnGround || player.onGround();
            pressedForWings = pack.getItem() instanceof JetpackItem item && item.isWinged() && !wasGliding;
            pressBoosted = false;
        }
        // the press that opens the wings is only seen here when they are open already
        wasGliding = player.isFallFlying();
        wasOnGround = player.onGround();
        if (JetpackHandler.canBoostWhenNotFlying(player, pack)) {
            boostInsteadOfFlying(player);
        } else if (held == 1 && !pressedOnGround && !player.getAbilities().mayfly && !player.getMainHandItem().isEmpty() && JetpackItem.isJetpack(pack)) {
            player.displayClientMessage(Component.translatable("stonesarsenal.jetpack.hud.hand"), true);
        }
        int wait = pressedOnGround ? AFTER_JUMP : pressedForWings ? BEFORE_GLIDE : 1;
        boolean pressed = held >= wait;
        if (pressed && !pressedOnGround && !pressBoosted) {
            burst = BURST;
        }
        boolean boost = (pressed || burst > 0) && !player.onGround() && JetpackHandler.canBoost(player, pack);
        burst = boost ? Math.max(0, burst - 1) : 0;
        if (boost && !pressBoosted) {
            pressBoosted = true;
            log(player, pack, everBoosted ? null : "first boost");
            everBoosted = true;
        }
        if (boost != boosting) {
            boosting = boost;
            JetpackNetwork.sendBoost(boost);
        }
        if (boost) {
            push(player, JetpackHandler.power(player, JetpackItem.guns(pack)));
        }
    }

    /** Jump was let go without a boost: say why, until the player has seen it often enough. */
    private static void explain(LocalPlayer player, ItemStack pack) {
        log(player, pack, "no boost");
        if (everBoosted || hints >= MAX_HINTS || player.getAbilities().flying) {
            return;
        }
        hints++;
        Component jump = Minecraft.getInstance().options.keyJump.getTranslatedKeyMessage();
        player.displayClientMessage(!player.getMainHandItem().isEmpty() ? Component.translatable("stonesarsenal.jetpack.hud.hand")
                : JetpackItem.rounds(pack) == 0 ? Component.translatable("stonesarsenal.jetpack.hud.reload", ReloadKey.RELOAD_KEY.getTranslatedKeyMessage())
                : Component.translatable("stonesarsenal.jetpack.hud.hold", jump), true);
    }

    /** What a boost depends on, for the log of somebody whose jetpack does not start. */
    private static void log(LocalPlayer player, ItemStack pack, String what) {
        if (what != null && logLines++ < MAX_LOG_LINES) {
            LOGGER.info("Gun-jetpack, {}: held={} fromGround={} ground={} hand={} rounds={} flying={} spectator={} passenger={}", what, held, pressedOnGround, player.onGround(),
                    player.getMainHandItem(), JetpackItem.rounds(pack), player.getAbilities().flying, player.isSpectator(), player.isPassenger());
        }
    }

    /**
     * In creative, pressing jump twice starts Minecraft's own flying, and that is just how the wings are opened and the boost is started in the air.
     * So as long as the guns can push, jump belongs to them. With something in the hand it flies as always.
     */
    private static void boostInsteadOfFlying(LocalPlayer player) {
        // jumpTriggerTime: a second press before it runs out would switch flying on or off
        ObfuscationReflectionHelper.setPrivateValue(Player.class, player, 0, "f_36098_");
        if (player.getAbilities().flying && held == 1) {
            player.getAbilities().flying = false;
            player.onUpdateAbilities();
        }
    }

    private static void push(LocalPlayer player, int power) {
        Vec3 speed = player.getDeltaMovement();
        if (player.isFallFlying()) {
            player.setDeltaMovement(speed.add(player.getLookAngle().scale(GLIDE_SPEED * power).subtract(speed).scale(GLIDE_PULL)));
            return;
        }
        double climb = player.input.shiftKeyDown ? 0 : CLIMB * power;
        double up = speed.y < climb ? Math.min(climb, speed.y + THRUST * power) : speed.y;
        Vec3 forward = Vec3.directionFromRotation(0, player.getYRot());
        Vec3 left = Vec3.directionFromRotation(0, player.getYRot() - 90);
        Vec3 steer = forward.scale(player.input.forwardImpulse).add(left.scale(player.input.leftImpulse));
        steer = steer.lengthSqr() > 1 ? steer.normalize() : steer;
        double sideways = SIDEWAYS * power + AIR_CONTROL * (power - 1);
        player.setDeltaMovement(speed.x + steer.x * sideways, up, speed.z + steer.z * sideways);
    }

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        Minecraft minecraft = Minecraft.getInstance();
        if (event.phase != TickEvent.Phase.END || minecraft.isPaused()) {
            return;
        }
        if (minecraft.level == null) {
            // a new world starts with the boost off on the server as well
            boosting = false;
            held = 0;
            burst = 0;
            return;
        }
        for (Player player : minecraft.level.players()) {
            watch(minecraft, player);
        }
    }

    private static void watch(Minecraft minecraft, Player player) {
        ItemStack pack = JetpackItem.worn(player);
        if (!JetpackItem.hasGuns(pack)) {
            TRACKS.remove(player);
            return;
        }
        Track[] tracks = TRACKS.computeIfAbsent(player, key -> new Track[]{new Track(), new Track()});
        List<ItemStack> mounts = JetpackItem.mounts(pack);
        for (int i = 0; i < tracks.length; i++) {
            if (i < mounts.size()) {
                watch(minecraft, player, mounts.get(i), tracks[i]);
            } else {
                tracks[i] = new Track();
            }
        }
    }

    private static void watch(Minecraft minecraft, Player player, ItemStack pack, Track track) {
        int rounds = JetpackItem.rounds(pack);
        HarnessWeapon weapon = HarnessWeapons.on(pack);
        HarnessModel model = weapon == null ? null : HarnessClient.model(weapon);
        // a few rounds may go in one step when the connection stutters; a big step means other guns
        if (rounds < track.rounds && track.rounds - rounds <= 30) {
            if (model != null) {
                HarnessCycle cycle = HarnessCycle.of(pack, weapon, player.level(), 0);
                int shot = cycle == null ? 0 : (int) (cycle.elapsed() - weapon.riseTicks()) / weapon.roundTicks();
                model.onShot(player, JetpackItem.guns(pack), weapon, Math.max(0, Math.min(shot, weapon.burst() - 1)));
            } else {
                shot(minecraft, player, pack, track);
            }
        }
        track.rounds = rounds;
        boolean reloading = JetpackItem.reloadTicksLeft(pack, player.level()) > 0;
        track.reloadAge = reloading ? track.reloading ? track.reloadAge + 1 : 0 : -1;
        track.reloading = reloading;
        String sound = model != null ? track.reloading ? model.reloadSound(track.reloadAge) : null : switch (track.reloadAge) {
            case 2 -> "m249/m249_reload_cover_open";
            case 16 -> "m249/m249_reload_magout";
            case 44 -> "m249/m249_reload_magin_load_belt";
            case 74 -> "m249/m249_reload_empty_cover_close";
            default -> null;
        };
        if (sound != null) {
            SoundPlayManager.playClientSound(player, new ResourceLocation("tacz", sound), 1, 1, 16);
        }
    }

    private static void shot(Minecraft minecraft, Player player, ItemStack pack, Track track) {
        track.left = !track.left;
        track.shotAt = System.currentTimeMillis();
        ItemStack guns = JetpackItem.guns(pack);
        IGun gun = IGun.getIGunOrNull(guns);
        TimelessAPI.getGunDisplay(guns).ifPresent(display -> {
            if (player == minecraft.player) {
                TimelessAPI.getCommonGunIndex(gun.getGunId(guns)).ifPresent(index -> SoundPlayManager.playShootSound(player, display, index.getGunData()));
            } else {
                SoundPlayManager.playClientSound(player, display.getSounds(SoundManager.SHOOT_3P_SOUND), 0.8F, 0.9F + player.getRandom().nextFloat() * 0.125F, 64, true);
            }
        });
        Vec3 muzzle = JetpackHandler.muzzle(player, track.left);
        Vec3 drift = JetpackHandler.exhaust(player).scale(0.25).add(player.getDeltaMovement().scale(0.3));
        minecraft.level.addParticle(ParticleTypes.SMOKE, muzzle.x, muzzle.y, muzzle.z, drift.x, drift.y, drift.z);
        if (track.left) {
            minecraft.level.addParticle(ParticleTypes.FLAME, muzzle.x, muzzle.y, muzzle.z, drift.x, drift.y, drift.z);
        }
    }
}
