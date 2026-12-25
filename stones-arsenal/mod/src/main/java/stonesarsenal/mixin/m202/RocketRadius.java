package stonesarsenal.mixin.m202;

import com.tacz.guns.entity.EntityKineticBullet;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

/** TaCZ keeps the blast radius of a flying rocket to itself. */
@Mixin(value = EntityKineticBullet.class, remap = false)
public interface RocketRadius {
    @Accessor(value = "explosionRadius", remap = false)
    float stonesarsenal$explosionRadius();
}
