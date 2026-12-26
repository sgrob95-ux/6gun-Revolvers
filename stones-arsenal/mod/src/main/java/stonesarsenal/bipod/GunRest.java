package stonesarsenal.bipod;

import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;

import javax.annotation.Nullable;

/** Something that carries the gun of whoever rides it, better than a bipod does. The gun keeps its legs folded then. */
public interface GunRest {
    /** What is left of the spread. */
    float spread();

    /** What is left of the recoil. */
    float kick();

    @Nullable
    static GunRest of(LivingEntity entity) {
        Entity vehicle = entity.getVehicle();
        return vehicle instanceof GunRest rest ? rest : null;
    }
}
