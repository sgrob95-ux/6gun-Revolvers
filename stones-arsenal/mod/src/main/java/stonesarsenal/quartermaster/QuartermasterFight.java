package stonesarsenal.quartermaster;

import com.tacz.guns.entity.EntityKineticBullet;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.Explosion;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.BuildCreativeModeTabContentsEvent;
import net.minecraftforge.event.entity.EntityAttributeCreationEvent;
import net.minecraftforge.event.entity.EntityJoinLevelEvent;
import net.minecraftforge.event.entity.living.LivingHurtEvent;
import net.minecraftforge.event.entity.living.LivingKnockBackEvent;
import net.minecraftforge.event.level.ExplosionEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.DistExecutor;
import net.minecraftforge.fml.javafmlmod.FMLJavaModLoadingContext;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;
import stonesarsenal.ArsenalTab;
import stonesarsenal.mixin.quartermaster.BulletFire;
import stonesarsenal.quartermaster.client.QuartermasterClient;

import java.util.Map;
import java.util.WeakHashMap;

/** The boss fight: the {@link Quartermaster}, the totem that calls him, and the rules for his shots. They hurt players far less than in a player's hands and leave all blocks whole. */
public final class QuartermasterFight {
    /** Namespace of the resources, the boss and the totem. Worlds are saved with it, so it must stay. */
    public static final String ID = "quartermaster";
    private static final DeferredRegister<Item> ITEMS = DeferredRegister.create(ForgeRegistries.ITEMS, ID);
    private static final DeferredRegister<EntityType<?>> ENTITIES = DeferredRegister.create(ForgeRegistries.ENTITY_TYPES, ID);
    private static final DeferredRegister<SoundEvent> SOUNDS = DeferredRegister.create(ForgeRegistries.SOUND_EVENTS, ID);

    public static final RegistryObject<Item> TOTEM = ITEMS.register("netherite_totem", TotemItem::new);
    public static final RegistryObject<EntityType<Quartermaster>> ENTITY = ENTITIES.register(ID, () -> EntityType.Builder.of(Quartermaster::new, MobCategory.MONSTER)
            .sized(0.8F, 2.25F).fireImmune().clientTrackingRange(12).updateInterval(2).build(ID + ":" + ID));
    static final RegistryObject<SoundEvent> SUMMON = sound("summon");
    static final RegistryObject<SoundEvent> SCROLL = sound("scroll");
    static final RegistryObject<SoundEvent> SWAP = sound("swap");
    static final RegistryObject<SoundEvent> HURT = sound("hurt");
    static final RegistryObject<SoundEvent> REFIT = sound("refit");
    static final RegistryObject<SoundEvent> LEAP = sound("leap");
    static final RegistryObject<SoundEvent> LOCK = sound("lock");
    static final RegistryObject<SoundEvent> DEATH = sound("death");

    private QuartermasterFight() {
    }

    private static RegistryObject<SoundEvent> sound(String name) {
        return SOUNDS.register(name, () -> SoundEvent.createVariableRangeEvent(new ResourceLocation(ID, name)));
    }

    public static void setup() {
        IEventBus bus = FMLJavaModLoadingContext.get().getModEventBus();
        ITEMS.register(bus);
        ENTITIES.register(bus);
        SOUNDS.register(bus);
        bus.addListener((EntityAttributeCreationEvent event) -> event.put(ENTITY.get(), Quartermaster.attributes().build()));
        bus.addListener((BuildCreativeModeTabContentsEvent event) -> {
            if (event.getTabKey() == CreativeModeTabs.SPAWN_EGGS || event.getTabKey().equals(ArsenalTab.TAB.getKey())) {
                event.accept(TOTEM);
            }
        });
        MinecraftForge.EVENT_BUS.register(QuartermasterFight.class);
        DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> QuartermasterClient::setup);
    }

    /** What is left of the push of his hits. */
    private static final float KNOCK_BACK = 0.2F;
    /** The tick, by its own count, in which he last hit somebody. */
    private static final Map<LivingEntity, Integer> HIT_AT = new WeakHashMap<>();

    /** Is this one of his rounds? */
    public static boolean isHis(EntityKineticBullet bullet) {
        return bullet.getOwner() instanceof Quartermaster;
    }

    /** Before armor and everything else that makes damage smaller. */
    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void onHurt(LivingHurtEvent event) {
        if (event.getSource().getEntity() instanceof Quartermaster boss && event.getEntity() != boss) {
            float damage = boss.damageTo(event.getEntity(), event.getSource(), event.getAmount());
            event.setAmount(damage);
            event.setCanceled(damage <= 0);
            HIT_AT.put(event.getEntity(), event.getEntity().tickCount);
        }
    }

    /** He hits so often that whoever fights him would be pushed around all the time. */
    @SubscribeEvent
    public static void onKnockBack(LivingKnockBackEvent event) {
        Integer hitAt = HIT_AT.get(event.getEntity());
        if (hitAt != null && hitAt == event.getEntity().tickCount) {
            event.setStrength(event.getStrength() * KNOCK_BACK);
        }
    }

    /** Some of his rounds would set the ground on fire. */
    @SubscribeEvent
    public static void onShot(EntityJoinLevelEvent event) {
        if (!event.getLevel().isClientSide && event.getEntity() instanceof EntityKineticBullet bullet && isHis(bullet)) {
            ((BulletFire) bullet).stonesarsenal$setIgniteBlock(false);
        }
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void onExplode(ExplosionEvent.Detonate event) {
        Explosion explosion = event.getExplosion();
        if (explosion.getDirectSourceEntity() instanceof EntityKineticBullet bullet && isHis(bullet)) {
            event.getAffectedBlocks().clear();
        }
    }
}
