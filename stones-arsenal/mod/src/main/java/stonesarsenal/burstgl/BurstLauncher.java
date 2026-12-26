package stonesarsenal.burstgl;

import com.tacz.guns.api.item.IGun;
import com.tacz.guns.entity.EntityKineticBullet;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.level.ExplosionEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.DistExecutor;
import stonesarsenal.burstgl.client.MortarModel;
import stonesarsenal.harness.HarnessWeapons;
import stonesarsenal.harness.client.HarnessClient;

/** The burst grenade launcher. In the hands TaCZ does all of it, on the harness it is a {@link Mortar}. */
public final class BurstLauncher {
    /** Namespace of its resources. Guns in existing worlds are saved under this name, so it must stay. */
    public static final String ID = "burstgl";
    public static final ResourceLocation LAUNCHER = new ResourceLocation(ID, "burstgl");

    private BurstLauncher() {
    }

    public static void setup() {
        MinecraftForge.EVENT_BUS.register(BurstLauncher.class);
        Mortar mortar = new Mortar();
        HarnessWeapons.add(mortar);
        DistExecutor.unsafeRunWhenOn(Dist.CLIENT, () -> () -> HarnessClient.add(mortar, new MortarModel()));
    }

    public static boolean is(ItemStack stack) {
        IGun gun = IGun.getIGunOrNull(stack);
        return gun != null && LAUNCHER.equals(gun.getGunId(stack));
    }

    /**
     * The grenades of a burst land within a fraction of a second. Without this a target would be protected from the second and third by the
     * short invulnerability after the first, and the first one's blast would throw the other two off their course.
     */
    @SubscribeEvent(priority = EventPriority.LOW)
    public static void onExplode(ExplosionEvent.Detonate event) {
        if (event.getExplosion().getDirectSourceEntity() instanceof EntityKineticBullet grenade && LAUNCHER.equals(grenade.getGunId())) {
            event.getAffectedEntities().removeIf(entity -> entity instanceof EntityKineticBullet);
            event.getAffectedEntities().forEach(entity -> entity.invulnerableTime = 0);
        }
    }
}
