package stonesarsenal.quartermaster;

import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.entity.IGunOperator;
import com.tacz.guns.api.entity.ShootResult;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.api.item.attachment.AttachmentType;
import com.tacz.guns.api.item.builder.AttachmentItemBuilder;
import com.tacz.guns.config.common.AmmoConfig;
import com.tacz.guns.entity.EntityKineticBullet;
import com.tacz.guns.resource.modifier.AttachmentPropertyManager;
import com.tacz.guns.resource.pojo.data.gun.BulletData;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.tags.DamageTypeTags;
import net.minecraft.util.Mth;
import net.minecraft.world.BossEvent;
import net.minecraft.world.Difficulty;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LightningBolt;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.control.MoveControl;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;
import org.joml.Vector3f;
import stonesarsenal.ArsenalConfig;
import stonesarsenal.burstgl.BurstLauncher;
import stonesarsenal.harness.Harness;
import stonesarsenal.harness.HarnessHandler;
import stonesarsenal.harness.HarnessItem;
import stonesarsenal.harness.HarnessWeapon;
import stonesarsenal.harness.HarnessWeapons;
import stonesarsenal.ssiar.Cell;
import stonesarsenal.ssiar.Ssiar;
import stonesarsenal.ssiar.SsiarNetwork;
import stonesarsenal.ssiar.StormOrb;
import stonesarsenal.swarm.SwarmLauncher;

import java.util.Map;
import java.util.WeakHashMap;

/**
 * The boss. He carries every gun of the mod and scrolls to one that suits the distance to whom he fights, changes attachments all the time,
 * and wears a harness with the Swarm-32 and the BGL-3 as a mortar. TaCZ fires, reloads and animates his guns just like a player's.
 */
public final class Quartermaster extends Monster {
    private static final float HEALTH = 1000;
    /** What a player's gun does to him: this part of its damage, but never more than this at once, and no more than this in a second. The mod has guns from 8 to 1200 damage, and all should be worth using. */
    private static final float TAKEN = 0.25F, TAKEN_AT_ONCE = 45, TAKEN_A_SECOND = 45;
    /** An overcharged storm orb kills everything else, but takes only this much from him. All the hits of one blast count once. */
    private static final float TAKEN_FROM_RED = 250;
    private static final int RED_AGAIN_TICKS = 100;
    /** Nobody loses more than this to him within HALF_SECOND, by difficulty. So a player who is at full health always lives through the first hit. */
    private static final float MOST_EASY = 9, MOST_NORMAL = 13, MOST_HARD = 17;
    private static final int HALF_SECOND = 10;
    /** What is left of the damage of a storm orb and of the lightning thrower. */
    private static final float LIGHTNING = 0.13F;

    private static final int SUMMON_TICKS = 66, REFIT_TICKS = 46;
    /** Ticks for each gun while he scrolls. */
    private static final int SCROLL_TICKS = 2;
    /** He keeps a gun until the target is this much out of its range, or for this long. */
    private static final double MARGIN = 3;
    private static final int KEEP_LEAST = 70, KEEP_MOST = 170;
    /** A reload that takes longer than this has gone wrong. */
    private static final int STUCK_TICKS = 200;
    /** Before a shot that takes aim his aim stays where it is for this long, so it can be dodged. */
    private static final int LOCKED_TICKS = 9;
    private static final int ORB_CHARGE_TICKS = 34;
    private static final float ORB_POWER = 0.3F;
    /** How near he likes to be. He changes his mind every few seconds, which is what brings all the guns into use. */
    private static final double[] STANCES = {7, 16, 28, 50};
    /** With nobody left to fight he packs up and leaves the totem behind. */
    private static final int LEAVE_TICKS = 2 * 60 * 20;
    private static final double AUDIENCE = 192;
    private static final DustParticleOptions AIM_LINE = new DustParticleOptions(new Vector3f(1, 0.1F, 0.05F), 0.7F);
    private static final DustParticleOptions MARK = new DustParticleOptions(new Vector3f(1, 0.45F, 0.05F), 1.6F);

    private final ServerBossEvent bar = new ServerBossEvent(this.getDisplayName(), BossEvent.BossBarColor.YELLOW, BossEvent.BossBarOverlay.NOTCHED_6);
    /** Damage dealt to each victim in the current half second, and when that began. */
    private final Map<LivingEntity, float[]> dealt = new WeakHashMap<>();
    /** Made in the first tick, as TaCZ knows its guns only once the world runs. */
    @Nullable
    private GunRack rack;
    private int at;
    private int wanted;
    private int scrollTicks;
    private int gunTicks;
    private int summonTicks;
    private int refitTicks;
    private int phase;
    private float allowance = TAKEN_A_SECOND;
    private int lastRed = -RED_AGAIN_TICKS;

    private int burstLeft;
    private int nextShot;
    private int pauseLeft;
    private int windup;
    private int stuckTicks;
    private float aimYaw, aimPitch;
    private double errorYaw, errorPitch;
    private int swapIn = 60;
    @Nullable
    private ResourceLocation lastFitted;
    private int orbCharge;
    private int orbIn = 120;
    private int missilesIn = 140;
    private int mortarIn = 200;
    @Nullable
    private Vec3 mark;
    private int markTicks;

    private double stance = STANCES[1];
    private int stanceTicks;
    private float side = 1;
    private int leapIn = 100;
    private int unseenTicks;
    private int aloneTicks;

    public Quartermaster(EntityType<? extends Quartermaster> type, Level level) {
        super(type, level);
        this.xpReward = 500;
        this.setPersistenceRequired();
        this.setMaxUpStep(1.1F);
        this.moveControl = new Footwork(this);
        for (EquipmentSlot slot : EquipmentSlot.values()) {
            this.setDropChance(slot, 0);
        }
    }

    static AttributeSupplier.Builder attributes() {
        return Monster.createMonsterAttributes().add(Attributes.MAX_HEALTH, HEALTH).add(Attributes.MOVEMENT_SPEED, 0.34).add(Attributes.FOLLOW_RANGE, 160).add(Attributes.KNOCKBACK_RESISTANCE, 1);
    }

    /** He appears in a flash of lightning that burns nothing, goes through all of his guns and starts to fight. */
    static void summon(ServerLevel level, Vec3 at, @Nullable Player summoner) {
        Quartermaster boss = QuartermasterFight.ENTITY.get().create(level);
        boss.moveTo(at.x, at.y, at.z, summoner == null ? 0 : summoner.getYRot() + 180, 0);
        boss.setYHeadRot(boss.getYRot());
        boss.setYBodyRot(boss.getYRot());
        boss.aimYaw = boss.getYRot();
        boss.summonTicks = SUMMON_TICKS;
        level.addFreshEntity(boss);
        boss.flash(level);
        boss.sound(QuartermasterFight.SUMMON.get(), 4, 1);
    }

    private void flash(ServerLevel level) {
        LightningBolt bolt = EntityType.LIGHTNING_BOLT.create(level);
        bolt.moveTo(this.position());
        bolt.setVisualOnly(true);
        level.addFreshEntity(bolt);
    }

    @Override
    protected void registerGoals() {
        this.goalSelector.addGoal(0, new FloatGoal(this));
        this.targetSelector.addGoal(1, new HurtByTargetGoal(this));
        this.targetSelector.addGoal(2, new NearestAttackableTargetGoal<>(this, Player.class, 10, false, false, null));
    }

    /** Vanilla lets a mob strafe at a quarter of its speed. */
    private static final class Footwork extends MoveControl {
        private Footwork(Quartermaster boss) {
            super(boss);
        }

        @Override
        public void strafe(float forwards, float right) {
            super.strafe(forwards, right);
            this.speedModifier = 0.7;
        }
    }

    // ---- every tick

    @Override
    public void tick() {
        super.tick();
        if (this.level() instanceof ServerLevel level && this.isAlive() && !this.isRemoved()) {
            this.fight(level);
        }
    }

    private void fight(ServerLevel level) {
        if (this.rack == null) {
            this.rack = new GunRack(this.random);
            this.equipHarness();
            this.setItemSlot(EquipmentSlot.MAINHAND, this.rack.stack(this.at));
        }
        this.allowance = Math.min(TAKEN_A_SECOND, this.allowance + TAKEN_A_SECOND / 20);
        this.bar.setProgress(this.summonTicks > 0 ? 1 - this.summonTicks / (float) SUMMON_TICKS : this.getHealth() / this.getMaxHealth());
        if (this.leaveIfAlone(level)) {
            return;
        }
        if (this.summonTicks > 0 || this.refitTicks > 0) {
            this.showOff(level);
            return;
        }
        LivingEntity target = this.getTarget();
        this.showMark(level);
        if (target == null || !target.isAlive()) {
            this.burstLeft = 0;
            this.windup = 0;
            this.stopOrb();
            IGunOperator.fromLivingEntity(this).aim(false);
            HarnessHandler.tickMob(this, false, false);
            return;
        }
        double distance = this.distanceTo(target);
        boolean sees = this.getSensing().hasLineOfSight(target);
        this.unseenTicks = sees ? 0 : this.unseenTicks + 1;
        this.move(level, target, distance, sees);
        this.aim(target);
        this.pickGun(distance);
        this.fireHarness(target, distance, sees);
        if (this.scroll()) {
            return;
        }
        this.swapAttachments(distance);
        if (!this.fireOrb(level, distance, sees)) {
            this.shoot(level, distance, sees);
        }
    }

    /** While he arrives or refits he stands still, takes no damage and goes through all of his guns. */
    private void showOff(ServerLevel level) {
        this.getNavigation().stop();
        this.turn(this.aimYaw, 0);
        int left = Math.max(this.summonTicks, this.refitTicks);
        int guns = GunRack.GUNS.size();
        if (left % (this.summonTicks > 0 ? 4 : 3) == 0) {
            this.hold((this.at + 1) % guns);
            this.sound(QuartermasterFight.SCROLL.get(), 1, 0.9F + 0.3F * this.random.nextFloat());
        }
        double angle = left * 0.55;
        for (int i = 0; i < 3; i++) {
            double a = angle + i * Math.PI * 2 / 3;
            double height = this.getBbHeight() * (left % 24) / 24;
            level.sendParticles(MARK, this.getX() + Math.cos(a) * 1.2, this.getY() + height, this.getZ() + Math.sin(a) * 1.2, 1, 0, 0, 0, 0);
        }
        if (this.summonTicks > 0 && --this.summonTicks > 0 || this.refitTicks > 0 && --this.refitTicks > 0) {
            return;
        }
        this.wanted = this.at;
        this.gunTicks = KEEP_MOST;
        this.missilesIn = Math.min(this.missilesIn, this.phase == 0 ? 100 : 10);
        this.mortarIn = Math.min(this.mortarIn, this.phase == 0 ? 160 : 10);
    }

    /** Players in creative mode count as well, so he does not vanish while somebody looks at him. */
    private boolean leaveIfAlone(ServerLevel level) {
        boolean alone = level.players().stream().noneMatch(player -> player.isAlive() && !player.isSpectator() && player.closerThan(this, AUDIENCE));
        this.aloneTicks = alone ? this.aloneTicks + 1 : 0;
        if (this.aloneTicks < LEAVE_TICKS) {
            return false;
        }
        this.leave();
        return true;
    }

    private void leave() {
        this.spawnAtLocation(QuartermasterFight.TOTEM.get()).setUnlimitedLifetime();
        this.discard();
    }

    @Override
    public void checkDespawn() {
        if (this.level().getDifficulty() == Difficulty.PEACEFUL && !this.isRemoved()) {
            this.leave();
        }
    }

    // ---- movement

    private void move(ServerLevel level, LivingEntity target, double distance, boolean sees) {
        if (--this.stanceTicks <= 0) {
            this.stanceTicks = 120 + this.random.nextInt(140);
            this.stance = STANCES[this.random.nextInt(STANCES.length)];
            this.side = this.random.nextBoolean() ? 1 : -1;
        }
        this.leapIn--;
        boolean trapped = this.unseenTicks > 70;
        if (this.leapIn <= 0 && this.onGround() && this.orbCharge == 0 && this.windup == 0 && (distance < this.stance - 11 || distance > this.stance + 25 || trapped)) {
            this.leap(level, target, distance > this.stance || trapped);
        } else if (!sees || distance > this.stance + 5) {
            if (this.tickCount % 10 == 0 || this.getNavigation().isDone()) {
                this.getNavigation().moveTo(target, distance > 40 ? 1.3 : 1.05);
            }
        } else {
            this.getNavigation().stop();
            if (this.horizontalCollision) {
                this.side = -this.side;
            }
            if (this.windup == 0) {
                this.getMoveControl().strafe(distance < this.stance - 4 ? -0.8F : 0, this.side * 0.6F);
            }
        }
    }

    /** A jump of about 15 blocks, towards the target or away from it. */
    private void leap(ServerLevel level, LivingEntity target, boolean closer) {
        this.leapIn = 110 + this.random.nextInt(80) - 20 * this.phase;
        Vec3 way = target.position().subtract(this.position()).multiply(1, 0, 1).normalize().scale(closer ? 1.25 : -1.25);
        this.getNavigation().stop();
        this.setDeltaMovement(way.x, 0.8 + Mth.clamp((target.getY() - this.getY()) * 0.04, 0, 0.9), way.z);
        this.hasImpulse = true;
        level.sendParticles(ParticleTypes.CLOUD, this.getX(), this.getY() + 0.1, this.getZ(), 24, 0.4, 0.05, 0.4, 0.12);
        this.sound(QuartermasterFight.LEAP.get(), 1.5F, 1);
    }

    @Override
    public boolean causeFallDamage(float distance, float multiplier, DamageSource source) {
        return false;
    }

    // ---- aiming and shooting

    private void turn(float yaw, float pitch) {
        this.setYRot(yaw);
        this.setYHeadRot(yaw);
        this.setYBodyRot(yaw);
        this.setXRot(pitch);
    }

    private void aim(LivingEntity target) {
        GunRack.Gun gun = GunRack.GUNS.get(this.at);
        if (gun.windup() == 0 || this.windup < gun.windup() - LOCKED_TICKS) {
            Vec3 way = target.getBoundingBox().getCenter().subtract(this.getEyePosition());
            BulletData bullet = TimelessAPI.getCommonGunIndex(IGun.getIGunOrNull(this.getMainHandItem()).getGunId(this.getMainHandItem())).map(index -> index.getBulletData()).orElse(null);
            if (bullet != null && bullet.getSpeed() > 0) {
                // a slow round needs time to get there: aim up for its fall, and halfway to where the target will be
                double ticks = Math.min(40, way.length() / (bullet.getSpeed() * AmmoConfig.GLOBAL_BULLET_SPEED_MODIFIER.get() / 20));
                way = way.add((target.getX() - target.xOld) * ticks / 2, bullet.getGravity() * ticks * ticks / 2, (target.getZ() - target.zOld) * ticks / 2);
            }
            double flat = way.horizontalDistance();
            float yaw = (float) Math.toDegrees(Math.atan2(-way.x, way.z));
            float pitch = (float) -Math.toDegrees(Math.atan2(way.y, flat));
            this.aimYaw = Mth.approachDegrees(this.aimYaw, yaw, 24);
            this.aimPitch = Mth.approach(this.aimPitch, Mth.clamp(pitch, -89, 89), 18);
        }
        this.turn(this.aimYaw, this.aimPitch);
        IGunOperator.fromLivingEntity(this).aim(true);
    }

    /** Whoever keeps moving is harder to hit. */
    private void miss(GunRack.Gun gun) {
        LivingEntity target = this.getTarget();
        double speed = target == null ? 0 : Math.hypot(target.getX() - target.xOld, target.getZ() - target.zOld);
        double off = gun.error() * (0.7 + Math.min(0.4, speed) * 4);
        this.errorYaw = this.random.nextGaussian() * off;
        this.errorPitch = this.random.nextGaussian() * off * 0.6;
    }

    private void shoot(ServerLevel level, double distance, boolean sees) {
        GunRack.Gun gun = GunRack.GUNS.get(this.at);
        IGunOperator operator = IGunOperator.fromLivingEntity(this);
        if (operator.getSynReloadState().getStateType().isReloading()) {
            if (++this.stuckTicks > STUCK_TICKS) {
                this.freshGun();
            }
            return;
        }
        // does nothing if there is a round in the barrel, or if this gun has no bolt to work
        operator.bolt();
        if (this.pauseLeft > 0) {
            this.pauseLeft--;
            return;
        }
        if (!sees || operator.getSynDrawCoolDown() > 0) {
            this.burstLeft = 0;
            this.windup = 0;
            return;
        }
        if (this.windup < gun.windup()) {
            if (this.windup++ == 0) {
                this.sound(QuartermasterFight.LOCK.get(), gun.max() > 60 ? 8 : 3, 1);
            }
            this.showLine(level, distance);
            return;
        }
        if (this.burstLeft == 0) {
            this.burstLeft = gun.burst();
        }
        this.miss(gun);
        float pitch = this.aimPitch + (float) this.errorPitch, yaw = this.aimYaw + (float) this.errorYaw;
        ShootResult result = this.tickCount < this.nextShot ? ShootResult.COOL_DOWN : operator.shoot(() -> pitch, () -> yaw);
        switch (result) {
            case NO_AMMO -> {
                // now and then he just takes another gun
                if (this.random.nextInt(3) == 0 && this.gunTicks > KEEP_LEAST) {
                    this.gunTicks = KEEP_MOST;
                } else {
                    operator.reload();
                }
                this.burstLeft = 1;
            }
            case SUCCESS -> this.nextShot = this.tickCount + GunRack.pace(this.getMainHandItem());
            case OVERHEATED -> this.gunTicks = KEEP_MOST;
            case NOT_DRAW, NOT_GUN -> this.freshGun();
            default -> {
            }
        }
        if (result != ShootResult.COOL_DOWN && result != ShootResult.IS_BOLTING && result != ShootResult.NEED_BOLT || gun.burst() > 1) {
            this.burstLeft--;
        }
        if (this.burstLeft <= 0) {
            this.burstLeft = 0;
            this.windup = 0;
            this.pauseLeft = Math.round(gun.pause() * (1 - 0.25F * this.phase));
        }
    }

    /** The red line of a rifle that takes aim. It shows where the shot will go. */
    private void showLine(ServerLevel level, double distance) {
        Vec3 look = this.getLookAngle();
        Vec3 eye = this.getEyePosition().subtract(0, 0.15, 0);
        double step = Math.max(1, distance / 40);
        for (double along = 1.5 + (this.windup % 2) * step / 2; along < distance + 6; along += step) {
            this.show(level, AIM_LINE, eye.add(look.scale(along)), 1, 0, 0);
        }
    }

    private void show(ServerLevel level, ParticleOptions particle, Vec3 at, int count, double spread, double speed) {
        for (ServerPlayer player : level.players()) {
            level.sendParticles(player, particle, true, at.x, at.y, at.z, count, spread, spread, spread, speed);
        }
    }

    // ---- guns and attachments

    private void pickGun(double distance) {
        this.gunTicks++;
        if (this.at != this.wanted || this.orbCharge > 0) {
            return;
        }
        boolean fits = GunRack.GUNS.get(this.at).reaches(distance, MARGIN);
        if (this.gunTicks >= KEEP_MOST || !fits && this.gunTicks > KEEP_LEAST / 3) {
            this.wanted = this.rack.choose(distance, this.at);
            this.gunTicks = 0;
        }
    }

    /** One gun further every other tick, whichever way is shorter. True while he does. */
    private boolean scroll() {
        if (this.at == this.wanted) {
            return false;
        }
        this.windup = 0;
        this.burstLeft = 0;
        if (++this.scrollTicks < SCROLL_TICKS) {
            return true;
        }
        this.scrollTicks = 0;
        int guns = GunRack.GUNS.size();
        int ahead = Math.floorMod(this.wanted - this.at, guns);
        this.hold(Math.floorMod(this.at + (ahead <= guns / 2 ? 1 : -1), guns));
        this.sound(QuartermasterFight.SCROLL.get(), 1, 0.9F + 0.3F * this.random.nextFloat());
        if (this.at == this.wanted) {
            LivingEntity target = this.getTarget();
            this.rack.adapt(this.at, target == null ? this.stance : this.distanceTo(target));
            this.freshGun();
        }
        return true;
    }

    private void hold(int gun) {
        this.at = gun;
        this.lastFitted = null;
        this.setItemSlot(EquipmentSlot.MAINHAND, this.rack.stack(gun));
        this.showName();
    }

    /** Full and drawn, for TaCZ a gun that was just taken in hand. */
    private void freshGun() {
        this.rack.fill(this.at);
        this.stuckTicks = 0;
        this.pauseLeft = 0;
        IGunOperator.fromLivingEntity(this).draw(this::getMainHandItem);
        this.showName();
    }

    private void swapAttachments(double distance) {
        if (--this.swapIn > 0 || this.orbCharge > 0 || this.windup > 0) {
            return;
        }
        this.swapIn = 50 + this.random.nextInt(60) - 15 * this.phase;
        if (this.random.nextInt(3) == 0) {
            this.swapOnHarness();
        }
        if (this.rack.adapt(this.at, distance)) {
            this.lastFitted = null;
            this.freshGun();
        } else {
            ResourceLocation fitted = this.rack.swap(this.at);
            if (fitted == null) {
                return;
            }
            this.lastFitted = fitted;
            // a magazine may have changed how much fits in it
            if (!IGunOperator.fromLivingEntity(this).getSynReloadState().getStateType().isReloading()) {
                this.rack.fill(this.at);
            }
            AttachmentPropertyManager.postChangeEvent(this, this.getMainHandItem());
            this.showName();
        }
        this.sound(QuartermasterFight.SWAP.get(), 1.2F, 0.95F + 0.1F * this.random.nextFloat());
    }

    /** "The Quartermaster - SSIAR + Scatter Cell". The gun items only know their names on the players' side, so the names are looked up here. */
    private void showName() {
        ItemStack stack = this.getMainHandItem();
        IGun gun = IGun.getIGunOrNull(stack);
        if (gun == null) {
            return;
        }
        Component name = TimelessAPI.getCommonGunIndex(gun.getGunId(stack)).<Component>map(index -> Component.translatable(index.getPojo().getName())).orElse(Component.empty());
        ResourceLocation fitted = this.lastFitted != null ? this.lastFitted : this.rack.special(this.at);
        Component attachment = fitted == null ? null : TimelessAPI.getCommonAttachmentIndex(fitted).<Component>map(index -> Component.translatable(index.getPojo().getName())).orElse(null);
        this.bar.setName(attachment == null ? Component.translatable(QuartermasterFight.ID + ".bar", this.getDisplayName(), name)
                : Component.translatable(QuartermasterFight.ID + ".bar.attachment", this.getDisplayName(), name, attachment));
    }

    // ---- the harness and the storm orb

    private void equipHarness() {
        ItemStack pack = new ItemStack(Harness.HARNESS.get());
        for (HarnessWeapon weapon : HarnessWeapons.all()) {
            ItemStack gun = weapon.sample();
            if (SwarmLauncher.isSwarm(gun) || BurstLauncher.is(gun)) {
                HarnessItem.add(pack, gun);
            }
        }
        this.setItemSlot(EquipmentSlot.CHEST, pack);
    }

    /** The launchers on his back have attachments as well: the seeker comes and goes, and so does the drum. */
    private void swapOnHarness() {
        for (ItemStack mount : HarnessItem.mounts(HarnessItem.worn(this))) {
            ItemStack stack = HarnessItem.guns(mount);
            IGun gun = IGun.getIGunOrNull(stack);
            boolean swarm = SwarmLauncher.isSwarm(stack);
            AttachmentType slot = swarm ? AttachmentType.LASER : AttachmentType.EXTENDED_MAG;
            ResourceLocation attachment = swarm ? SwarmLauncher.SEEKER : new ResourceLocation(BurstLauncher.ID, "drum_24");
            if (attachment.equals(gun.getAttachmentId(stack, slot))) {
                gun.unloadAttachment(stack, slot);
            } else {
                gun.installAttachment(stack, AttachmentItemBuilder.create().setId(attachment).build());
            }
            gun.setCurrentAmmoCount(stack, HarnessItem.capacity(stack));
            HarnessItem.setGuns(mount, stack);
        }
    }

    private void fireHarness(LivingEntity target, double distance, boolean sees) {
        boolean missiles = --this.missilesIn <= 0 && sees && distance > 9;
        // the mortar also reaches those who hide
        boolean mortar = --this.mortarIn <= 0 && distance > 11 && (sees || this.unseenTicks > 30) && this.onGround();
        if (missiles) {
            this.missilesIn = 150 + this.random.nextInt(90) - 35 * this.phase;
        }
        if (mortar) {
            this.mortarIn = (sees ? 170 : 90) + this.random.nextInt(80) - 30 * this.phase;
            HarnessWeapon weapon = HarnessWeapons.on(HarnessItem.mounts(HarnessItem.worn(this)).get(1));
            if (weapon != null && weapon.refusal(this) == null) {
                this.mark = target.position();
                this.markTicks = 58;
            }
        }
        HarnessHandler.tickMob(this, missiles, mortar);
    }

    /** A ring on the ground where the mortar grenades will come down. */
    private void showMark(ServerLevel level) {
        if (this.markTicks <= 0 || this.mark == null) {
            return;
        }
        if (--this.markTicks % 4 == 0) {
            for (int i = 0; i < 20; i++) {
                double angle = i * Math.PI / 10;
                this.show(level, MARK, this.mark.add(Math.cos(angle) * 4, 0.15, Math.sin(angle) * 4), 1, 0, 0);
            }
        }
    }

    /** With the SSIAR he now and then launches a small blue storm orb. He never overcharges it. True while he is busy with it. */
    private boolean fireOrb(ServerLevel level, double distance, boolean sees) {
        this.orbIn--;
        if (this.orbCharge == 0) {
            if (this.orbIn > 0 || !sees || distance < 10 || distance > 80 || !Ssiar.isSsiar(this.getMainHandItem()) || Cell.of(this.getMainHandItem()) == Cell.THROWER
                    || IGunOperator.fromLivingEntity(this).getSynReloadState().getStateType().isReloading()) {
                return false;
            }
            SsiarNetwork.sendHum(this, true);
        }
        if (++this.orbCharge < ORB_CHARGE_TICKS) {
            Vec3 at = this.getEyePosition().add(this.getLookAngle().scale(1.5)).subtract(0, 0.2, 0);
            level.sendParticles(ParticleTypes.ELECTRIC_SPARK, at.x, at.y, at.z, 3, 0.15, 0.15, 0.15, 0.05);
            return true;
        }
        this.stopOrb();
        this.orbIn = 180 + this.random.nextInt(120);
        StormOrb.launch(this, ORB_POWER, StormOrb.Heat.BLUE, 1);
        this.sound(Ssiar.LAUNCH.get(), 1.4F, 0.9F);
        return true;
    }

    private void stopOrb() {
        if (this.orbCharge > 0) {
            this.orbCharge = 0;
            SsiarNetwork.sendHum(this, false);
        }
    }

    // ---- damage

    /** What is left of the damage of one of his hits, before armor. */
    float damageTo(LivingEntity victim, DamageSource source, float damage) {
        Difficulty difficulty = this.level().getDifficulty();
        float part = source.getDirectEntity() instanceof EntityKineticBullet bullet ? GunRack.damage(bullet.getGunId()) : LIGHTNING;
        // the game already does this for explosions
        if (!source.scalesWithDifficulty()) {
            part *= difficulty == Difficulty.HARD ? 1.4F : difficulty == Difficulty.EASY ? 0.7F : 1;
        }
        float strength = ArsenalConfig.BOSS_DAMAGE.get().floatValue();
        float most = strength * (difficulty == Difficulty.HARD ? MOST_HARD : difficulty == Difficulty.EASY ? MOST_EASY : MOST_NORMAL);
        float[] so = this.dealt.computeIfAbsent(victim, key -> new float[]{0, -HALF_SECOND});
        if (this.tickCount - so[1] >= HALF_SECOND) {
            so[0] = 0;
            so[1] = this.tickCount;
        }
        float dealt = Math.min(damage * part * strength, most - so[0]);
        so[0] += Math.max(0, dealt);
        return dealt;
    }

    @Override
    public boolean hurt(DamageSource source, float damage) {
        if (this.level().isClientSide || source.is(DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            return super.hurt(source, damage);
        }
        if (source.getEntity() == this || source.is(DamageTypeTags.IS_FALL) || this.summonTicks > 0 || this.refitTicks > 0) {
            return false;
        }
        float toughness = ArsenalConfig.BOSS_TOUGHNESS.get().floatValue();
        float taken;
        if (source.is(StormOrb.RED_BLAST)) {
            if (this.tickCount - this.lastRed < RED_AGAIN_TICKS) {
                return false;
            }
            this.lastRed = this.tickCount;
            taken = TAKEN_FROM_RED;
        } else {
            taken = Math.min(Math.min(damage * TAKEN, TAKEN_AT_ONCE), this.allowance);
        }
        float blow = taken;
        taken /= toughness;
        // at two thirds and at one third he stops the fight for a moment
        float next = this.getMaxHealth() * (2 - this.phase) / 3;
        boolean refit = this.phase < 2 && this.getHealth() - taken <= next;
        if (refit) {
            taken = this.getHealth() - next;
        }
        boolean hurt = taken > 0 && super.hurt(source, taken);
        if (hurt && !source.is(StormOrb.RED_BLAST)) {
            this.allowance -= blow;
        }
        if (refit && this.isAlive()) {
            this.refit();
        }
        return hurt;
    }

    private void refit() {
        this.phase++;
        this.refitTicks = REFIT_TICKS;
        this.burstLeft = 0;
        this.windup = 0;
        this.stopOrb();
        this.sound(QuartermasterFight.REFIT.get(), 2.5F, 1);
        if (this.level() instanceof ServerLevel level) {
            level.sendParticles(ParticleTypes.CLOUD, this.getX(), this.getY() + 1.2, this.getZ(), 50, 0.4, 0.7, 0.4, 0.15);
        }
        for (int i = 0; this.rack != null && i < GunRack.GUNS.size(); i++) {
            this.rack.swap(i);
        }
    }

    /** He leaves the gun he had in his hand, with all that is on it. */
    @Override
    public void die(DamageSource source) {
        if (this.level() instanceof ServerLevel level && !this.isRemoved() && !this.dead) {
            this.stopOrb();
            ItemStack gun = this.getMainHandItem().copy();
            if (IGun.getIGunOrNull(gun) != null) {
                gun.removeTagKey("DummyAmmo");
                this.spawnAtLocation(gun).setUnlimitedLifetime();
            }
            this.setItemSlot(EquipmentSlot.MAINHAND, ItemStack.EMPTY);
            this.show(level, ParticleTypes.EXPLOSION_EMITTER, this.position().add(0, 1, 0), 1, 0, 0);
            this.flash(level);
        }
        super.die(source);
    }

    // ---- the rest

    private void sound(SoundEvent sound, float volume, float pitch) {
        this.level().playSound(null, this.getX(), this.getEyeY(), this.getZ(), sound, this.getSoundSource(), volume, pitch);
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return QuartermasterFight.HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return QuartermasterFight.DEATH.get();
    }

    @Override
    protected float getStandingEyeHeight(net.minecraft.world.entity.Pose pose, net.minecraft.world.entity.EntityDimensions size) {
        return 1.95F;
    }

    @Override
    public void startSeenByPlayer(ServerPlayer player) {
        super.startSeenByPlayer(player);
        this.bar.addPlayer(player);
    }

    @Override
    public void stopSeenByPlayer(ServerPlayer player) {
        super.stopSeenByPlayer(player);
        this.bar.removePlayer(player);
    }

    @Override
    protected boolean canRide(Entity vehicle) {
        return false;
    }

    @Override
    public boolean canChangeDimensions() {
        return false;
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putInt("Phase", this.phase);
        tag.putInt("Summon", this.summonTicks);
        tag.putInt("Alone", this.aloneTicks);
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        this.phase = Mth.clamp(tag.getInt("Phase"), 0, 2);
        this.summonTicks = tag.getInt("Summon");
        this.aloneTicks = tag.getInt("Alone");
    }
}
