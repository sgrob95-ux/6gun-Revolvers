package stonesarsenal.m250.client;

import com.mojang.math.Axis;
import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.item.IAttachment;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.api.item.attachment.AttachmentType;
import com.tacz.guns.client.model.BedrockGunModel;
import com.tacz.guns.client.model.bedrock.BedrockPart;
import com.tacz.guns.client.model.functional.AttachmentRender;
import com.tacz.guns.client.model.functional.MuzzleFlashRender;
import com.tacz.guns.client.particle.ThirdPersonMuzzleParticleManager;
import com.tacz.guns.resource.pojo.data.gun.GunHeatData;
import stonesarsenal.m250.BipodHandler;
import stonesarsenal.m250.M250;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;

import java.util.Locale;

/** Render hooks for bones that TaCZ does not know: the glowing barrel, the bipod and the left gun of a pair. */
public final class ModelParts {
    private static final int GLOW_STEPS = 5;
    private static final float GLOW_START = 0.22F;
    private static final float LEGS_DOWN = 84F;

    private ModelParts() {
    }

    public static void install(BedrockGunModel model) {
        for (String side : new String[]{"", "_l"}) {
            for (int i = 1; i <= GLOW_STEPS; i++) {
                int step = i;
                show(model, "heat" + i + side + "_illuminated", stack -> glow(stack) == step);
            }
            show(model, "extended_mag_default" + side, stack -> attachment(model, AttachmentType.EXTENDED_MAG).isEmpty()
                    || magazineLevel(model) == 0 && M250.bigMagazine(stack) == 0);
        }
        model.setFunctionalRenderer("bipod", part -> {
            placeLegs(part);
            return null;
        });
        // the left gun of a pair repeats whatever is fitted to the right one, except for the optic
        for (AttachmentType type : AttachmentType.values()) {
            if (type == AttachmentType.NONE || type == AttachmentType.SCOPE) {
                continue;
            }
            model.setFunctionalRenderer(type.name().toLowerCase(Locale.ROOT) + "_pos_l", part -> {
                part.visible = false;
                return new AttachmentRender(model, type);
            });
        }
        show(model, "stock_default_l", stack -> attachment(model, AttachmentType.STOCK).isEmpty());
        show(model, "muzzle_default_l", stack -> showsMuzzle(attachment(model, AttachmentType.MUZZLE)));
        show(model, "sight_folded_l", stack -> false);
        show(model, "bullet_chain_l", stack -> IGun.getIGunOrNull(stack).getCurrentAmmoCount(stack) > 0);
        for (int i = 1; i <= 3; i++) {
            int level = i;
            show(model, "mag_extended_" + i + "_l", stack -> magazineLevel(model) == level);
        }
    }

    private static void show(BedrockGunModel model, String bone, java.util.function.Predicate<ItemStack> test) {
        model.setFunctionalRenderer(bone, part -> {
            ItemStack stack = model.getCurrentGunItem();
            part.visible = stack != null && IGun.getIGunOrNull(stack) != null && test.test(stack);
            return null;
        });
    }

    private static ItemStack attachment(BedrockGunModel model, AttachmentType type) {
        return model.getCurrentAttachmentItem().getOrDefault(type, ItemStack.EMPTY);
    }

    private static int magazineLevel(BedrockGunModel model) {
        ItemStack magazine = attachment(model, AttachmentType.EXTENDED_MAG);
        IAttachment item = IAttachment.getIAttachmentOrNull(magazine);
        return item == null ? 0 : TimelessAPI.getClientAttachmentIndex(item.getAttachmentId(magazine))
                .map(index -> index.getData().getExtendedMagLevel()).orElse(0);
    }

    private static boolean showsMuzzle(ItemStack muzzle) {
        IAttachment item = IAttachment.getIAttachmentOrNull(muzzle);
        return item == null || TimelessAPI.getClientAttachmentIndex(item.getAttachmentId(muzzle)).map(index -> index.isShowMuzzle()).orElse(true);
    }

    /** 0 for a cold barrel, up to GLOW_STEPS just before it locks. */
    private static int glow(ItemStack stack) {
        IGun gun = IGun.getIGunOrNull(stack);
        GunHeatData heat = TimelessAPI.getCommonGunIndex(gun.getGunId(stack)).map(index -> index.getGunData().getHeatData()).orElse(null);
        if (heat == null) {
            return 0;
        }
        float level = (gun.getHeatAmount(stack) / heat.getHeatMax() - GLOW_START) / (1 - GLOW_START);
        return level <= 0 ? 0 : Math.min(GLOW_STEPS, 1 + (int) (level * GLOW_STEPS));
    }

    /** In first person the animation moves the legs; everywhere else they follow the state of whoever holds the gun. */
    private static void placeLegs(BedrockPart bipod) {
        LivingEntity holder = ThirdPersonMuzzleParticleManager.currentEntity;
        if (holder == null && MuzzleFlashRender.isSelf) {
            return;
        }
        float angle = holder != null && BipodHandler.isMounted(holder) ? LEGS_DOWN : 0;
        for (BedrockPart leg : bipod.children) {
            leg.additionalQuaternion.set(Axis.XP.rotationDegrees(angle));
        }
    }
}
