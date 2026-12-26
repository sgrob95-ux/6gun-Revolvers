package stonesarsenal.harness;

import com.tacz.guns.api.entity.IGunOperator;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.entity.EntityKineticBullet;
import com.tacz.guns.resource.modifier.AttachmentCacheProperty;
import com.tacz.guns.resource.pojo.data.gun.GunData;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/** One round that leaves a weapon on the harness: number shot (from 0) of its burst, out of this gun. */
public record HarnessShot(ServerPlayer player, ItemStack gun, GunData data, int shot) {
    /** A round of this gun with all its attachments counted in. Place it, give it a speed and add it to the world. */
    public EntityKineticBullet round() {
        IGun item = IGun.getIGunOrNull(this.gun);
        AttachmentCacheProperty stats = new AttachmentCacheProperty();
        stats.eval(this.gun, this.data);
        // a round takes its values from the gun in the shooter's hand, and this one is on the back
        IGunOperator operator = IGunOperator.fromLivingEntity(this.player);
        AttachmentCacheProperty held = operator.getCacheProperty();
        operator.updateCacheProperty(stats);
        try {
            return new EntityKineticBullet(this.player.level(), this.player, this.gun, this.data.getAmmoId(), item.getGunId(this.gun), item.getGunDisplayId(this.gun), false, this.data, this.data.getBulletData());
        } finally {
            operator.updateCacheProperty(held);
        }
    }

    /** The point under the player's crosshair, or range blocks ahead when there is nothing. */
    public static Vec3 crosshair(Player player, double range) {
        Vec3 eye = player.getEyePosition();
        Vec3 look = player.getLookAngle();
        HitResult block = player.pick(range, 1, false);
        Vec3 end = block.getType() == HitResult.Type.MISS ? eye.add(look.scale(range)) : block.getLocation();
        AABB path = player.getBoundingBox().expandTowards(end.subtract(eye)).inflate(1);
        EntityHitResult entity = ProjectileUtil.getEntityHitResult(player.level(), player, eye, end, path, (Entity e) -> !e.isSpectator() && e.isPickable() && !e.isPassengerOfSameVehicle(player), 0.3F);
        return entity == null ? end : entity.getLocation();
    }
}
