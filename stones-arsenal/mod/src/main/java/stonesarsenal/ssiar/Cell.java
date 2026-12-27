package stonesarsenal.ssiar;

import com.tacz.guns.api.GunProperties;
import com.tacz.guns.api.entity.IGunOperator;
import com.tacz.guns.api.event.common.AttachmentPropertyEvent;
import com.tacz.guns.api.event.common.GunFireEvent;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.api.item.attachment.AttachmentType;
import com.tacz.guns.resource.CommonAssetsManager;
import com.tacz.guns.resource.pojo.data.gun.InaccuracyType;
import com.tacz.guns.resource.pojo.data.gun.MoveSpeed;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.eventbus.api.SubscribeEvent;

import javax.annotation.Nullable;
import java.util.EnumMap;
import java.util.Map;

/**
 * The cells for the ammo slot of the SSIAR, which turn it into another weapon. Damage, rate of fire and the like are in guns/ssiar/build.py,
 * here is what TaCZ does not let an attachment change. The charged shot is the same with every cell.
 */
public enum Cell {
    /** A shotgun. */
    SCATTER("scatter_cell", "scatter", 10, 4),
    /** A sniper rifle. */
    LANCE("lance_cell", "lance", 1, 6),
    /** Does not fire bullets at all, see {@link LightningThrower}. */
    THROWER("thrower_cell", null, 1, 1);

    /** The pellets keep at least this much spread in degrees, so that aiming or the precision stock makes the pattern tighter but not a slug. */
    private static final float SCATTER_MIN = 3, SCATTER_MIN_STOCK = 1.4F;
    private static final ResourceLocation STOCK = new ResourceLocation(Ssiar.ID, "precision_stock");
    /** TaCZ lets an attachment only make the shooter faster, so what the stock costs is set here. The same numbers are in guns/ssiar/build.py for its tooltip. */
    private static final MoveSpeed STOCK_SPEED = CommonAssetsManager.GSON.fromJson("{\"base\": -0.3, \"aim\": -0.3, \"reload\": -0.3}", MoveSpeed.class);
    private static final String SHOOT = "shoot", SILENCE = "silence";

    private final ResourceLocation attachment;
    /** Its shots are the sounds shoot_NAME and shoot_NAME_3p, and silence_NAME and silence_NAME_3p with the silencer, of the gun's display. */
    @Nullable
    private final String sound;
    public final int pellets;
    /** Rounds per shot, also in the texts of guns/ssiar/build.py. */
    private final int cost;

    Cell(String attachment, @Nullable String sound, int pellets, int cost) {
        this.attachment = new ResourceLocation(Ssiar.ID, attachment);
        this.sound = sound;
        this.pellets = pellets;
        this.cost = cost;
    }

    /** Null for other guns and for the SSIAR's own cell. */
    @Nullable
    public static Cell of(ItemStack stack) {
        if (!Ssiar.isSsiar(stack)) {
            return null;
        }
        ResourceLocation id = IGun.getIGunOrNull(stack).getAttachmentId(stack, AttachmentType.EXTENDED_MAG);
        for (Cell cell : values()) {
            if (cell.attachment.equals(id)) {
                return cell;
            }
        }
        return null;
    }

    /** The sound that this gun makes instead of one of TaCZ's: shoot, silence, shoot_3p or silence_3p. */
    public static String soundOf(ItemStack stack, String name) {
        String kind = name.startsWith(SHOOT) ? SHOOT : name.startsWith(SILENCE) ? SILENCE : null;
        Cell cell = kind == null ? null : of(stack);
        return cell == null || cell.sound == null ? name : kind + "_" + cell.sound + name.substring(kind.length());
    }

    /** TaCZ takes one round by itself. The last shot may be a weaker charge but still goes off. */
    @SubscribeEvent
    public static void onFire(GunFireEvent event) {
        LivingEntity shooter = event.getShooter();
        ItemStack stack = event.getGunItemStack();
        Cell cell = of(stack);
        if (cell == null) {
            return;
        }
        if (cell == THROWER) {
            event.setCanceled(true);
        }
        if (event.getLogicalSide().isClient()) {
            return;
        }
        if (IGunOperator.fromLivingEntity(shooter).consumesAmmoOrNot()) {
            IGun gun = IGun.getIGunOrNull(stack);
            int left = gun.getCurrentAmmoCount(stack);
            gun.setCurrentAmmoCount(stack, cell == THROWER ? Math.max(0, left - cell.cost) : Math.max(1, left - cell.cost + 1));
        }
        if (cell == THROWER) {
            LightningThrower.pulse(shooter);
        }
    }

    @SubscribeEvent
    public static void onProperties(AttachmentPropertyEvent event) {
        ItemStack stack = event.getGunItem();
        if (!Ssiar.isSsiar(stack)) {
            return;
        }
        boolean stock = STOCK.equals(IGun.getIGunOrNull(stack).getAttachmentId(stack, AttachmentType.STOCK));
        if (stock) {
            event.getCacheProperty().setCache(GunProperties.MOVE_SPEED, STOCK_SPEED);
        }
        if (of(stack) != SCATTER) {
            return;
        }
        float least = stock ? SCATTER_MIN_STOCK : SCATTER_MIN;
        Map<InaccuracyType, Float> cone = new EnumMap<>(InaccuracyType.class);
        event.getCacheProperty().getCache(GunProperties.INACCURACY).forEach((type, value) -> cone.put(type, Math.max(value, least)));
        event.getCacheProperty().setCache(GunProperties.INACCURACY, cone);
    }
}
