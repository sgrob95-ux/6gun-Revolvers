package stonesarsenal.harness.client;

import com.mojang.blaze3d.platform.InputConstants;
import com.mojang.blaze3d.vertex.PoseStack;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.client.input.ReloadKey;
import com.tacz.guns.client.sound.SoundPlayManager;
import com.tacz.guns.util.InputExtraCheck;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.ArmorStandRenderer;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.player.PlayerRenderer;
import net.minecraft.client.renderer.item.ItemProperties;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.client.event.InputEvent;
import net.minecraftforge.client.event.RegisterGuiOverlaysEvent;
import net.minecraftforge.client.event.RegisterKeyMappingsEvent;
import net.minecraftforge.client.settings.KeyConflictContext;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import org.lwjgl.glfw.GLFW;
import stonesarsenal.StonesArsenal;
import stonesarsenal.harness.Harness;
import stonesarsenal.harness.HarnessCycle;
import stonesarsenal.harness.HarnessItem;
import stonesarsenal.harness.HarnessNetwork;
import stonesarsenal.harness.HarnessWeapon;
import stonesarsenal.harness.HarnessWeapons;
import stonesarsenal.quartermaster.Quartermaster;
import stonesarsenal.quartermaster.QuartermasterFight;
import stonesarsenal.quartermaster.client.QuartermasterModel;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;

/** The keys of the harness, its looks, and the looks and sounds of the weapons on it. */
public final class HarnessClient {
    public static final KeyMapping FIRE_KEY = new KeyMapping("key.stonesarsenal.harness_fire", KeyConflictContext.IN_GAME, InputConstants.Type.KEYSYM, GLFW.GLFW_KEY_X, "key.categories.stonesarsenal");
    /** For the second weapon, when the harness carries two. */
    public static final KeyMapping SECOND_FIRE_KEY = new KeyMapping("key.stonesarsenal.harness_fire_second", KeyConflictContext.IN_GAME, InputConstants.Type.KEYSYM, GLFW.GLFW_KEY_Y, "key.categories.stonesarsenal");
    private static final KeyMapping[] KEYS = {FIRE_KEY, SECOND_FIRE_KEY};
    private static final Map<HarnessWeapon, HarnessModel> MODELS = new HashMap<>();
    private static final boolean[] FIRING = new boolean[KEYS.length];
    private static boolean rendering;
    /** The picture of a harness with two weapons, the same number as in guns/harness/build.py. */
    private static final int DOUBLE_ICON = 100;
    private static final Map<LivingEntity, Track[]> TRACKS = new WeakHashMap<>();

    /** What was last seen of the gun on one mount of a player's harness. Every round that disappears from it is a shot. */
    private static final class Track {
        int rounds = -1;
        boolean reloading;
        int reloadAge;
    }

    private HarnessClient() {
    }

    public static void setup() {
        IEventBus bus = FMLJavaModLoadingContext.get().getModEventBus();
        bus.addListener((RegisterKeyMappingsEvent event) -> {
            for (KeyMapping key : KEYS) {
                event.register(key);
            }
        });
        bus.addListener((FMLClientSetupEvent event) -> event.enqueueWork(() ->
                ItemProperties.register(Harness.HARNESS.get(), new ResourceLocation(StonesArsenal.ID, "guns"), (stack, level, entity, seed) -> icon(stack))));
        bus.addListener((RegisterGuiOverlaysEvent event) -> event.registerAboveAll("harness", HarnessHud::render));
        bus.addListener((EntityRenderersEvent.RegisterLayerDefinitions event) -> event.registerLayerDefinition(HarnessLayer.HARNESS, HarnessLayer::harness));
        bus.addListener(HarnessClient::onLayers);
        MinecraftForge.EVENT_BUS.register(HarnessClient.class);
    }

    private static float icon(ItemStack pack) {
        HarnessWeapon weapon = HarnessWeapons.on(pack);
        return HarnessItem.isDouble(pack) ? DOUBLE_ICON : weapon != null ? weapon.icon() : 0;
    }

    private static void onLayers(EntityRenderersEvent.AddLayers event) {
        for (String skin : event.getSkins()) {
            PlayerRenderer renderer = event.getSkin(skin);
            addLayers(renderer, event);
        }
        ArmorStandRenderer stand = event.getRenderer(EntityType.ARMOR_STAND);
        addLayers(stand, event);
        LivingEntityRenderer<Quartermaster, QuartermasterModel> boss = event.getRenderer(QuartermasterFight.ENTITY.get());
        addLayers(boss, event);
    }

    private static <T extends LivingEntity, M extends HumanoidModel<T>> void addLayers(LivingEntityRenderer<T, M> renderer, EntityRenderersEvent.AddLayers event) {
        if (renderer != null) {
            renderer.addLayer(new HarnessLayer<>(renderer, event.getEntityModels()));
        }
    }

    public static void add(HarnessWeapon weapon, HarnessModel model) {
        MODELS.put(weapon, model);
    }

    /** The fire key of weapon number mount on the harness, 0 or 1. */
    public static KeyMapping key(int mount) {
        return KEYS[mount];
    }

    public static HarnessModel model(HarnessWeapon weapon) {
        return MODELS.get(weapon);
    }

    /** Is a gun being drawn on a harness right now? Its model can leave out what only makes sense in the hands. */
    public static boolean isRendering() {
        return rendering;
    }

    /** Has the player's own harness just fired this gun, so that its rounds in the air come from there? */
    public static boolean isFiring(ResourceLocation gunId) {
        LocalPlayer player = Minecraft.getInstance().player;
        for (ItemStack pack : player == null ? List.<ItemStack>of() : HarnessItem.mounts(HarnessItem.worn(player))) {
            ItemStack gun = HarnessItem.guns(pack);
            HarnessWeapon weapon = HarnessWeapons.of(gun);
            if (weapon != null && gunId.equals(IGun.getIGunOrNull(gun).getGunId(gun)) && HarnessCycle.of(pack, weapon, player.level(), 0) != null) {
                return true;
            }
        }
        return false;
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
        if (player != null && InputExtraCheck.isInGame() && ReloadKey.RELOAD_KEY.isActiveAndMatches(key) && !IGun.mainHandHoldGun(player) && HarnessItem.hasGuns(HarnessItem.worn(player))) {
            HarnessNetwork.sendReload();
        }
    }

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        if (event.phase != TickEvent.Phase.END) {
            return;
        }
        LocalPlayer player = Minecraft.getInstance().player;
        List<ItemStack> mounts = player == null ? List.of() : HarnessItem.mounts(HarnessItem.worn(player));
        for (int i = 0; i < KEYS.length; i++) {
            boolean pressed = KEYS[i].isDown();
            while (KEYS[i].consumeClick()) {
                pressed = true;
            }
            boolean fire = pressed && i < mounts.size() && HarnessWeapons.on(mounts.get(i)) != null;
            if (fire != FIRING[i]) {
                FIRING[i] = fire;
                if (player != null) {
                    HarnessNetwork.sendFire(i, fire);
                }
            }
        }
        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.level != null && !minecraft.isPaused()) {
            for (Entity entity : minecraft.level.entitiesForRendering()) {
                if (entity instanceof Player || entity instanceof Quartermaster) {
                    watch((LivingEntity) entity);
                }
            }
        }
    }

    private static void watch(LivingEntity player) {
        ItemStack pack = HarnessItem.worn(player);
        if (!HarnessItem.hasGuns(pack)) {
            TRACKS.remove(player);
            return;
        }
        Track[] tracks = TRACKS.computeIfAbsent(player, key -> new Track[]{new Track(), new Track()});
        List<ItemStack> mounts = HarnessItem.mounts(pack);
        for (int i = 0; i < tracks.length; i++) {
            if (i < mounts.size()) {
                watch(player, mounts.get(i), tracks[i]);
            } else {
                tracks[i] = new Track();
            }
        }
    }

    private static void watch(LivingEntity player, ItemStack pack, Track track) {
        int rounds = HarnessItem.rounds(pack);
        HarnessWeapon weapon = HarnessWeapons.on(pack);
        HarnessModel model = weapon == null ? null : model(weapon);
        if (model == null) {
            return;
        }
        // a few rounds may go in one step when the connection stutters; a big step means other guns
        if (rounds < track.rounds && track.rounds - rounds <= 30) {
            HarnessCycle cycle = HarnessCycle.of(pack, weapon, player.level(), 0);
            int shot = cycle == null ? 0 : (int) (cycle.elapsed() - weapon.riseTicks()) / weapon.roundTicks();
            model.onShot(player, HarnessItem.guns(pack), weapon, Math.max(0, Math.min(shot, weapon.burst() - 1)));
        }
        track.rounds = rounds;
        boolean reloading = HarnessItem.reloadTicksLeft(pack, player.level()) > 0;
        track.reloadAge = reloading ? track.reloading ? track.reloadAge + 1 : 0 : -1;
        track.reloading = reloading;
        String sound = reloading ? model.reloadSound(track.reloadAge) : null;
        if (sound != null) {
            SoundPlayManager.playClientSound(player, new ResourceLocation("tacz", sound), 1, 1, 16);
        }
    }

    /** Draws one gun on the harness. pack is the one of HarnessItem.mounts it belongs to, shared tells if there are two. The pose is the one of the wearer's body. */
    public static void render(PoseStack pose, MultiBufferSource buffers, int light, LivingEntity wearer, ItemStack pack, ItemStack gun, HarnessWeapon weapon, boolean shared, float partialTick, float headYaw, float headPitch, float bodyPitch) {
        HarnessModel model = model(weapon);
        if (model == null) {
            return;
        }
        HarnessCycle cycle = HarnessCycle.of(pack, weapon, wearer.level(), partialTick);
        HarnessModel.State state = new HarnessModel.State(wearer, cycle == null ? 0 : cycle.raised(), headYaw, headPitch, bodyPitch, shared);
        model.drawHolder(pose, buffers, light, state);
        pose.pushPose();
        model.place(pose, state);
        rendering = true;
        try {
            Minecraft.getInstance().getItemRenderer().renderStatic(wearer, gun, ItemDisplayContext.NONE, false, pose, buffers, wearer.level(), light, OverlayTexture.NO_OVERLAY, wearer.getId());
        } finally {
            rendering = false;
        }
        pose.popPose();
    }
}
