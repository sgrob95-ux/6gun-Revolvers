package stonesarsenal.quartermaster;

import com.tacz.guns.api.DefaultAssets;
import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.api.item.attachment.AttachmentType;
import com.tacz.guns.api.item.builder.AttachmentItemBuilder;
import com.tacz.guns.api.item.builder.GunItemBuilder;
import com.tacz.guns.api.item.gun.FireMode;
import com.tacz.guns.resource.pojo.data.gun.Bolt;
import com.tacz.guns.util.AttachmentDataUtils;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.RandomSource;
import net.minecraft.world.item.ItemStack;
import org.jetbrains.annotations.Nullable;
import stonesarsenal.modular.Modular;
import stonesarsenal.modular.UnderBarrel;
import stonesarsenal.ssiar.Cell;
import stonesarsenal.ssiar.Ssiar;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * The guns of the {@link Quartermaster}, in the order in which he scrolls through them: the ones for close up first. Each keeps its attachments while he uses another.
 * A new gun of the mod only needs a line in GUNS to be used by him. The Swarm-32 and the BGL-3 are not here, as he fires those from his harness.
 */
final class GunRack {
    /**
     * How he uses a gun: from and to which distance, how many ticks he keeps firing and then pauses, how long he takes aim before a burst,
     * the part of the gun's damage that is left against his enemies, and how far he misses, in degrees.
     */
    record Gun(ResourceLocation id, FireMode mode, double min, double max, int burst, int pause, int windup, float damage, double error) {
        boolean reaches(double distance, double margin) {
            return distance >= this.min - margin && distance <= this.max + margin;
        }
    }

    private static final ResourceLocation RIFLE_LAUNCHER = UnderBarrel.LAUNCHER.gun;
    static final List<Gun> GUNS = List.of(
            gun("win1887:m1887_akimbo", FireMode.SEMI, 0, 13, 40, 24, 0, 0.26F, 2),
            gun("win1887:m1887", FireMode.SEMI, 0, 14, 50, 16, 0, 0.28F, 1.5),
            gun("mossberg590:mb590", FireMode.SEMI, 0, 15, 60, 16, 0, 0.21F, 1.5),
            gun("sixgun:peacemaker", FireMode.AUTO, 2, 18, 12, 14, 0, 0.32F, 3),
            gun("sixgun:peacemaker_akimbo", FireMode.AUTO, 3, 20, 24, 24, 0, 0.3F, 3),
            gun("sixgun:raging_bull_akimbo", FireMode.SEMI, 4, 24, 36, 26, 0, 0.26F, 2),
            gun("sixgun:raging_bull", FireMode.SEMI, 5, 28, 30, 16, 0, 0.3F, 1.4),
            gun("mag600:mag600", FireMode.SEMI, 6, 32, 34, 22, 0, 0.11F, 1.3),
            gun("mag600:mag600_akimbo", FireMode.SEMI, 4, 26, 40, 30, 0, 0.075F, 2),
            gun("mag2500:mag2500", FireMode.SEMI, 6, 34, 36, 34, 0, 0.02F, 1.3),
            gun("mag2500:mag2500_akimbo", FireMode.SEMI, 5, 28, 44, 44, 0, 0.02F, 2.2),
            gun("uspmatch:usp_match", FireMode.SEMI, 6, 30, 36, 14, 0, 0.133F, 1.6),
            gun("m250:m250_akimbo", FireMode.AUTO, 8, 34, 50, 40, 10, 0.24F, 3.2),
            gun("ssiar:ssiar", FireMode.AUTO, 0, 90, 24, 18, 0, 0.35F, 1.7),
            gun("modularrifle:rifle", FireMode.SEMI, 6, 80, 40, 18, 0, 0.38F, 1),
            gun("xm29:xm29", FireMode.AUTO, 6, 70, 24, 16, 0, 0.32F, 1.7),
            gun("xm29:xm29_launcher", FireMode.SEMI, 16, 70, 40, 40, 10, 0.12F, 1.4),
            gun("m250:m250", FireMode.AUTO, 14, 60, 40, 30, 8, 0.25F, 1.8),
            gun("mg3:mg3", FireMode.AUTO, 16, 65, 34, 34, 10, 0.24F, 2.1),
            gun("m202:m202", FireMode.SEMI, 22, 90, 28, 60, 24, 0.012F, 1),
            gun("m150:m150", FireMode.SEMI, 38, 160, 1, 24, 28, 0.06F, 0.25),
            gun("m500:m500", FireMode.SEMI, 50, 160, 1, 30, 36, 0.013F, 0.2));

    private static final ResourceLocation SCATTER = new ResourceLocation(Ssiar.ID, "scatter_cell"), LANCE = new ResourceLocation(Ssiar.ID, "lance_cell"), THROWER = new ResourceLocation(Ssiar.ID, "thrower_cell");
    /** Ticks he leaves at least between two shots. The heavy cells of the SSIAR would fire too fast for a fair fight otherwise. */
    static int pace(ItemStack stack) {
        Cell cell = Cell.of(stack);
        return cell == Cell.SCATTER ? 14 : cell == Cell.LANCE ? 25 : 0;
    }

    /** TaCZ takes the rounds for a reload from a number in the gun itself, if there is one. */
    private static final int DUMMY_AMMO = 9999;

    private final RandomSource random;
    private final ItemStack[] stacks = new ItemStack[GUNS.size()];
    /** What fits in each slot, by gun. */
    private final Map<ResourceLocation, Map<AttachmentType, List<ResourceLocation>>> fitting = new HashMap<>();

    GunRack(RandomSource random) {
        this.random = random;
        for (int i = 0; i < this.stacks.length; i++) {
            Gun gun = GUNS.get(i);
            ItemStack stack = GunItemBuilder.create().setId(gun.id).setFireMode(gun.mode).setHeatData(TimelessAPI.getCommonGunIndex(gun.id).map(index -> index.getGunData().hasHeatData()).orElse(false)).build();
            this.stacks[i] = stack;
            for (AttachmentType slot : this.fitting(stack).keySet()) {
                this.fit(stack, slot, this.any(stack, slot));
            }
            this.fill(i);
        }
    }

    private static Gun gun(String id, FireMode mode, double min, double max, int burst, int pause, int windup, float damage, double error) {
        return new Gun(new ResourceLocation(id), mode, min, max, burst, pause, windup, damage, error);
    }

    /** The part of its damage that a round of this gun keeps. */
    static float damage(ResourceLocation gun) {
        if (gun.equals(RIFLE_LAUNCHER) || gun.getNamespace().equals("burstgl")) {
            return 0.15F;
        }
        if (gun.getNamespace().equals("swarm32")) {
            return 0.016F;
        }
        for (Gun entry : GUNS) {
            // the modular rifle has a name of its own for every weapon under its barrel
            if (entry.id.equals(gun) || gun.getNamespace().equals(Modular.ID) && entry.id.getNamespace().equals(Modular.ID)) {
                return entry.damage;
            }
        }
        return 0.25F;
    }

    ItemStack stack(int i) {
        return this.stacks[i];
    }

    /** A gun for this distance, but not the one he has if there is another. */
    int choose(double distance, int current) {
        List<Integer> good = new ArrayList<>();
        for (int i = 0; i < this.stacks.length; i++) {
            if (i != current && GUNS.get(i).reaches(distance, 0) && TimelessAPI.getCommonGunIndex(GUNS.get(i).id).isPresent()) {
                good.add(i);
            }
        }
        if (!good.isEmpty()) {
            return good.get(this.random.nextInt(good.size()));
        }
        return GUNS.get(current).reaches(distance, 0) || distance < 100 ? current : this.stacks.length - 1;
    }

    /** Full, cold and with as many spare rounds as he likes. */
    void fill(int i) {
        ItemStack stack = this.stacks[i];
        IGun gun = IGun.getIGunOrNull(stack);
        TimelessAPI.getCommonGunIndex(gun.getGunId(stack)).ifPresent(index -> {
            gun.setCurrentAmmoCount(stack, AttachmentDataUtils.getAmmoCountWithAttachment(stack, index.getGunData()));
            gun.setBulletInBarrel(stack, index.getGunData().getBolt() != Bolt.OPEN_BOLT);
            if (index.getGunData().hasHeatData()) {
                gun.setHeatAmount(stack, 0);
                gun.setOverheatLocked(stack, false);
            }
        });
        gun.setDummyAmmoAmount(stack, DUMMY_AMMO);
    }

    /** What fits in each slot of a gun, attachments of other gun packs included. */
    private Map<AttachmentType, List<ResourceLocation>> fitting(ItemStack stack) {
        IGun gun = IGun.getIGunOrNull(stack);
        ResourceLocation id = Modular.isModular(stack) ? Modular.RIFLE : gun.getGunId(stack);
        return this.fitting.computeIfAbsent(id, key -> {
            Map<AttachmentType, List<ResourceLocation>> slots = new EnumMap<>(AttachmentType.class);
            for (var entry : TimelessAPI.getAllCommonAttachmentIndex()) {
                AttachmentType type = entry.getValue().getType();
                if (type != AttachmentType.NONE && !entry.getValue().getPojo().isHidden() && gun.allowAttachmentType(stack, type) && gun.allowAttachment(stack, AttachmentItemBuilder.create().setId(entry.getKey()).build())) {
                    slots.computeIfAbsent(type, slot -> new ArrayList<>()).add(entry.getKey());
                }
            }
            return slots;
        });
    }

    @Nullable
    private ResourceLocation any(ItemStack stack, AttachmentType slot) {
        List<ResourceLocation> all = this.fitting(stack).getOrDefault(slot, List.of());
        return all.isEmpty() || this.random.nextInt(6) == 0 ? null : all.get(this.random.nextInt(all.size()));
    }

    private boolean fit(ItemStack stack, AttachmentType slot, @Nullable ResourceLocation attachment) {
        IGun gun = IGun.getIGunOrNull(stack);
        ResourceLocation old = gun.getAttachmentId(stack, slot);
        if (attachment == null ? old.equals(DefaultAssets.EMPTY_ATTACHMENT_ID) : attachment.equals(old)) {
            return false;
        }
        gun.unloadAttachment(stack, slot);
        if (attachment != null) {
            gun.installAttachment(stack, AttachmentItemBuilder.create().setId(attachment).build());
        }
        return true;
    }

    /** Fits what suits the distance best, for the guns that an attachment turns into another weapon. Returns whether anything changed. */
    boolean adapt(int i, double distance) {
        ItemStack stack = this.stacks[i];
        if (Ssiar.isSsiar(stack)) {
            ResourceLocation cell = distance < 11 ? SCATTER : distance > 45 ? LANCE : distance < 34 && this.random.nextBoolean() ? THROWER : null;
            return this.fit(stack, AttachmentType.EXTENDED_MAG, cell);
        }
        if (Modular.isModular(stack)) {
            UnderBarrel weapon = distance < 15 ? UnderBarrel.SHOTGUN : distance < 45 && this.random.nextBoolean() ? UnderBarrel.LAUNCHER : null;
            // mounted or not, in use only if he wants it
            boolean changed = weapon != null && this.fit(stack, AttachmentType.GRIP, weapon.attachment);
            IGun gun = IGun.getIGunOrNull(stack);
            ResourceLocation id = weapon == null ? Modular.RIFLE : weapon.gun;
            if (!id.equals(gun.getGunId(stack))) {
                gun.setGunId(stack, id);
                changed = true;
            }
            return changed;
        }
        return false;
    }

    /** Changes one attachment that is not decided by the distance. Returns the new one, or null if nothing new was fitted. */
    @Nullable
    ResourceLocation swap(int i) {
        ItemStack stack = this.stacks[i];
        List<AttachmentType> slots = new ArrayList<>(this.fitting(stack).keySet());
        if (Ssiar.isSsiar(stack)) {
            slots.remove(AttachmentType.EXTENDED_MAG);
        } else if (Modular.isModular(stack)) {
            slots.remove(AttachmentType.GRIP);
        }
        if (slots.isEmpty()) {
            return null;
        }
        AttachmentType slot = slots.get(this.random.nextInt(slots.size()));
        List<ResourceLocation> all = this.fitting(stack).get(slot);
        ResourceLocation next = all.get(this.random.nextInt(all.size()));
        return this.fit(stack, slot, next) ? next : null;
    }

    /** What the distance has decided, for the boss bar. */
    @Nullable
    ResourceLocation special(int i) {
        ItemStack stack = this.stacks[i];
        ResourceLocation id = Ssiar.isSsiar(stack) ? IGun.getIGunOrNull(stack).getAttachmentId(stack, AttachmentType.EXTENDED_MAG)
                : Modular.isModular(stack) && Modular.inUse(stack) != null ? Modular.inUse(stack).attachment : null;
        return id == null || id.equals(DefaultAssets.EMPTY_ATTACHMENT_ID) ? null : id;
    }
}
