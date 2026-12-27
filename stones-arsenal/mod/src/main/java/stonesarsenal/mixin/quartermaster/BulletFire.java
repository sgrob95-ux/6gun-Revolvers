package stonesarsenal.mixin.quartermaster;

import com.tacz.guns.entity.EntityKineticBullet;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

/** Whether a round sets the block it hits on fire. */
@Mixin(value = EntityKineticBullet.class, remap = false)
public interface BulletFire {
    @Accessor(value = "igniteBlock", remap = false)
    void stonesarsenal$setIgniteBlock(boolean ignite);
}
