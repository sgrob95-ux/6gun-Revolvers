package stonesarsenal.m500;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.network.protocol.game.ClientboundSetCarriedItemPacket;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.network.NetworkHooks;
import stonesarsenal.bipod.GunRest;
import stonesarsenal.ssiar.Cell;

import javax.annotation.Nullable;

/**
 * The tripod on the floor. TaCZ can only fire a gun that is held, so whoever stands behind the tripod holds the rifle in the main hand,
 * and it is only drawn on the tripod. Stepping away with the sneak key puts it back onto the tripod.
 */
public final class MountEntity extends Entity implements GunRest {
    /** Height of the point the rifle turns around, in blocks. */
    public static final float PIVOT = 1.4F;
    private static final float SPREAD = 0.1F, SPREAD_PELLETS = 0.7F;
    private static final float KICK = 0.2F;
    /** Where the shooter stands: this far behind the pivot, and this far to its left, so that the stock is at the right shoulder. */
    private static final double BEHIND = 1.6;
    private static final double BEHIND_MIN = 0.7;
    private static final double LEFT = 0.3;
    private static final float TOUGHNESS = 12;
    private static final EntityDataAccessor<ItemStack> RIFLE = SynchedEntityData.defineId(MountEntity.class, EntityDataSerializers.ITEM_STACK);
    private static final EntityDataAccessor<Float> AIM_YAW = SynchedEntityData.defineId(MountEntity.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Float> AIM_PITCH = SynchedEntityData.defineId(MountEntity.class, EntityDataSerializers.FLOAT);
    private float damage;

    public MountEntity(EntityType<? extends MountEntity> type, Level level) {
        super(type, level);
    }

    @Override
    protected void defineSynchedData() {
        this.entityData.define(RIFLE, ItemStack.EMPTY);
        this.entityData.define(AIM_YAW, 0F);
        this.entityData.define(AIM_PITCH, 0F);
    }

    /** The rifle that stands on it while nobody is behind it. */
    public ItemStack rifle() {
        return this.entityData.get(RIFLE);
    }

    private void setRifle(ItemStack stack) {
        this.entityData.set(RIFLE, stack);
    }

    @Nullable
    public Player shooter() {
        return this.getFirstPassenger() instanceof Player player ? player : null;
    }

    public void aim(float yaw, float pitch) {
        this.entityData.set(AIM_YAW, yaw);
        this.entityData.set(AIM_PITCH, pitch);
    }

    public float aimYaw(float partialTick) {
        Player shooter = this.shooter();
        return shooter != null ? shooter.getViewYRot(partialTick) : this.entityData.get(AIM_YAW);
    }

    public float aimPitch(float partialTick) {
        Player shooter = this.shooter();
        return shooter != null ? shooter.getViewXRot(partialTick) : this.entityData.get(AIM_PITCH);
    }

    @Override
    public float spread() {
        Player shooter = this.shooter();
        // a shotgun has to stay one
        return shooter != null && Cell.of(shooter.getMainHandItem()) == Cell.SCATTER ? SPREAD_PELLETS : SPREAD;
    }

    @Override
    public float kick() {
        return KICK;
    }

    @Override
    public InteractionResult interact(Player player, InteractionHand hand) {
        if (hand != InteractionHand.MAIN_HAND || this.isVehicle() || player.isPassenger()) {
            return InteractionResult.PASS;
        }
        if (this.level().isClientSide) {
            return InteractionResult.SUCCESS;
        }
        if (player.isSecondaryUseActive()) {
            this.pickUp(player);
        } else {
            this.standBehind(player);
        }
        return InteractionResult.CONSUME;
    }

    private void standBehind(Player player) {
        ItemStack rifle = this.rifle();
        if (rifle.isEmpty()) {
            if (Mount.fits(player.getMainHandItem())) {
                player.startRiding(this);
            } else {
                player.displayClientMessage(Component.translatable("m500.tripod.empty"), true);
            }
            return;
        }
        if (!player.getMainHandItem().isEmpty()) {
            Inventory inventory = player.getInventory();
            int free = inventory.getFreeSlot();
            if (!Inventory.isHotbarSlot(free)) {
                player.displayClientMessage(Component.translatable("m500.tripod.hand"), true);
                return;
            }
            inventory.selected = free;
            ((ServerPlayer) player).connection.send(new ClientboundSetCarriedItemPacket(free));
        }
        float yaw = this.entityData.get(AIM_YAW);
        if (player.startRiding(this)) {
            this.setRifle(ItemStack.EMPTY);
            player.setItemInHand(InteractionHand.MAIN_HAND, rifle);
            ((ServerPlayer) player).connection.teleport(player.getX(), player.getY(), player.getZ(), yaw, this.entityData.get(AIM_PITCH));
        }
    }

    /** First the rifle comes off, then the tripod itself. */
    private void pickUp(Player player) {
        ItemStack rifle = this.rifle();
        if (!rifle.isEmpty()) {
            this.setRifle(ItemStack.EMPTY);
            this.give(player, rifle);
        } else {
            if (!player.getAbilities().instabuild || !player.getInventory().contains(new ItemStack(Mount.ITEM.get()))) {
                this.give(player, this.asItem());
            }
            this.discard();
        }
        this.playSound(SoundEvents.ARMOR_EQUIP_NETHERITE, 1F, 0.9F);
    }

    private void give(Player player, ItemStack stack) {
        if (player.getMainHandItem().isEmpty()) {
            player.setItemInHand(InteractionHand.MAIN_HAND, stack);
        } else if (!player.getInventory().add(stack)) {
            player.drop(stack, false);
        }
    }

    private ItemStack asItem() {
        ItemStack stack = new ItemStack(Mount.ITEM.get());
        if (this.hasCustomName()) {
            stack.setHoverName(this.getCustomName());
        }
        return stack;
    }

    @Override
    protected void addPassenger(Entity passenger) {
        super.addPassenger(passenger);
        if (!this.level().isClientSide) {
            this.playSound(SoundEvents.ARMOR_EQUIP_NETHERITE, 1F, 0.8F);
        }
    }

    /** Only stepping away leaves the rifle here. Whoever is teleported, killed or disconnected keeps it. */
    @Override
    protected void removePassenger(Entity passenger) {
        super.removePassenger(passenger);
        if (this.level().isClientSide || !(passenger instanceof Player player)) {
            return;
        }
        this.aim(player.getYRot(), player.getXRot());
        ItemStack held = player.getMainHandItem();
        if (!this.isRemoved() && player.isAlive() && !player.isRemoved() && player.isShiftKeyDown() && this.rifle().isEmpty() && Mount.fits(held)) {
            this.setRifle(held.copy());
            player.setItemInHand(InteractionHand.MAIN_HAND, ItemStack.EMPTY);
            this.playSound(SoundEvents.ARMOR_EQUIP_NETHERITE, 1F, 0.7F);
        }
    }

    @Override
    protected boolean canAddPassenger(Entity passenger) {
        return passenger instanceof Player && !this.isVehicle();
    }

    @Override
    public boolean shouldRiderSit() {
        return false;
    }

    /** The shooter walks around the tripod with the stock, and comes closer when it swings down or a wall is in the way. */
    @Override
    protected void positionRider(Entity rider, MoveFunction move) {
        Vec3 ahead = Vec3.directionFromRotation(0, rider.getYRot());
        double behind = Math.max(BEHIND_MIN, BEHIND * Mth.cos(rider.getXRot() * Mth.DEG_TO_RAD));
        // to the left of (x, z) is (z, -x)
        Vec3 offset = new Vec3(ahead.z * LEFT - ahead.x * behind, 0, -ahead.x * LEFT - ahead.z * behind);
        AABB body = rider.getDimensions(rider.getPose()).makeBoundingBox(this.position()).deflate(0.05);
        double part = 0;
        while (part < 1 && this.level().noCollision(rider, body.move(offset.scale(part + 0.125)))) {
            part += 0.125;
        }
        move.accept(rider, this.getX() + offset.x * part, this.getY(), this.getZ() + offset.z * part);
    }

    @Override
    public Vec3 getDismountLocationForPassenger(LivingEntity passenger) {
        return passenger.position();
    }

    @Override
    public void tick() {
        super.tick();
        if (!this.onGround() || this.getDeltaMovement().y != 0) {
            this.setDeltaMovement(0, this.getDeltaMovement().y - 0.06, 0);
            this.move(MoverType.SELF, this.getDeltaMovement());
            if (this.onGround()) {
                this.setDeltaMovement(Vec3.ZERO);
            }
        } else if (this.level().noCollision(this, this.getBoundingBox().move(0, -0.05, 0))) {
            this.setOnGround(false);
        }
        if (this.level().isClientSide) {
            return;
        }
        this.damage = Math.max(0, this.damage - 0.05F);
        Player shooter = this.shooter();
        if (shooter != null && !Mount.fits(shooter.getMainHandItem())) {
            shooter.stopRiding();
        }
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (this.level().isClientSide || this.isRemoved() || this.isInvulnerableTo(source)) {
            return false;
        }
        boolean creative = source.getEntity() instanceof Player player && player.getAbilities().instabuild;
        this.damage += amount;
        this.playSound(SoundEvents.ARMOR_STAND_HIT, 1F, 0.7F);
        if (creative || this.damage >= TOUGHNESS) {
            this.ejectPassengers();
            this.spawnAtLocation(this.rifle());
            if (!creative) {
                this.spawnAtLocation(this.asItem());
            }
            this.playSound(SoundEvents.ARMOR_STAND_BREAK, 1F, 0.7F);
            this.kill();
        }
        return true;
    }

    @Override
    public boolean isPickable() {
        return !this.isRemoved();
    }

    @Override
    public boolean isAttackable() {
        return true;
    }

    @Override
    public ItemStack getPickResult() {
        return new ItemStack(Mount.ITEM.get());
    }

    /** The rifle reaches far beyond the tripod itself. */
    @Override
    public AABB getBoundingBoxForCulling() {
        return this.getBoundingBox().inflate(2.5);
    }

    @Override
    protected void addAdditionalSaveData(CompoundTag tag) {
        if (!this.rifle().isEmpty()) {
            tag.put("Rifle", this.rifle().save(new CompoundTag()));
        }
        tag.putFloat("AimYaw", this.entityData.get(AIM_YAW));
        tag.putFloat("AimPitch", this.entityData.get(AIM_PITCH));
    }

    @Override
    protected void readAdditionalSaveData(CompoundTag tag) {
        this.setRifle(ItemStack.of(tag.getCompound("Rifle")));
        this.aim(tag.getFloat("AimYaw"), tag.getFloat("AimPitch"));
    }

    @Override
    public Packet<ClientGamePacketListener> getAddEntityPacket() {
        return NetworkHooks.getEntitySpawningPacket(this);
    }
}
