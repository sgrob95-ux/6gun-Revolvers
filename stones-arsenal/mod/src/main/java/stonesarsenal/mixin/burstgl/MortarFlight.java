package stonesarsenal.mixin.burstgl;

import com.tacz.guns.entity.EntityKineticBullet;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

/** A mortar grenade is the launcher's normal one on another path. TaCZ sends these three to the players with the grenade. */
@Mixin(value = EntityKineticBullet.class, remap = false)
public interface MortarFlight {
    @Accessor(value = "gravity", remap = false)
    void stonesarsenal$setGravity(float gravity);

    @Accessor(value = "friction", remap = false)
    void stonesarsenal$setFriction(float friction);

    @Accessor(value = "life", remap = false)
    void stonesarsenal$setLife(int ticks);
}
