package arsenaltest;

import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.client.gameplay.IClientPlayerGunOperator;
import com.tacz.guns.api.entity.IGunOperator;
import com.tacz.guns.api.event.common.GunFirePostEvent;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.api.item.attachment.AttachmentType;
import com.tacz.guns.api.item.builder.*;
import com.tacz.guns.api.item.gun.FireMode;
import stonesarsenal.bipod.BipodHandler;
import net.minecraft.client.*;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Difficulty;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.*;
import net.minecraft.world.level.levelgen.*;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.fml.common.Mod;
import java.nio.file.*;
import java.util.*;

@Mod("arsenaltest")
public class Driver {
    static volatile double[] cam;
    static volatile boolean watch, track; static volatile double[] near; static String held = ""; static float health;
    static volatile long ticks; static volatile boolean fire, aim; static int cShots, sShots; static long firstShot, lastShot;
    static List<Double> spread; static volatile int booms, boomBlocks;
    static final Path CMD = Paths.get("cmd.txt"), LOG = Paths.get("cmd.log");
    public Driver() {
        MinecraftForge.EVENT_BUS.addListener((TickEvent.ClientTickEvent e) -> {
            if (e.phase != TickEvent.Phase.END) return; ticks++;
            LocalPlayer p = Minecraft.getInstance().player; if (p == null) return;
            if (track) for (var m : Minecraft.getInstance().level.entitiesForRendering()) if (m instanceof stonesarsenal.quartermaster.Quartermaster q) p.lookAt(net.minecraft.commands.arguments.EntityAnchorArgument.Anchor.EYES, q.getEyePosition().subtract(0, .4, 0));
            double[] n = near; if (n != null) for (var m : Minecraft.getInstance().level.entitiesForRendering()) if (m instanceof stonesarsenal.quartermaster.Quartermaster q) { double w = Math.toRadians(q.getYRot() + n[0]); cam = new double[]{q.getX() - Math.sin(w) * n[1], q.getY() + n[2], q.getZ() + Math.cos(w) * n[1], q.getYRot() + n[0] + 180 + (n.length > 4 ? n[4] : 0), n[3]}; }
            if (fire) IClientPlayerGunOperator.fromLocalPlayer(p).shoot();
        });
        MinecraftForge.EVENT_BUS.addListener((GunFirePostEvent e) -> { if (e.getLogicalSide().isClient()) { cShots++; lastShot = System.currentTimeMillis(); if (firstShot == 0) firstShot = lastShot; } else sShots++; });
        MinecraftForge.EVENT_BUS.addListener((net.minecraftforge.event.entity.EntityJoinLevelEvent e) -> { if (!e.getLevel().isClientSide && e.getEntity() instanceof com.tacz.guns.entity.EntityKineticBullet b && b.getOwner() != null && spread != null) synchronized (spread) { spread.add(Math.toDegrees(Math.acos(Math.min(1, b.getDeltaMovement().normalize().dot(b.getOwner().getLookAngle()))))); } });
        MinecraftForge.EVENT_BUS.addListener((net.minecraftforge.event.entity.living.LivingDamageEvent e) -> log("damage " + e.getEntity().getType().toShortString() + " " + e.getAmount() + " at " + (e.getSource().getEntity() == null ? "?" : String.format("%.0f", e.getSource().getEntity().distanceTo(e.getEntity())))));
        MinecraftForge.EVENT_BUS.addListener(net.minecraftforge.eventbus.api.EventPriority.HIGHEST, true, com.tacz.guns.api.event.common.EntityHurtByGunEvent.Pre.class, e -> { if (e.getLogicalSide().isServer()) log("bullet meets " + e.getHurtEntity().getClass().getSimpleName() + " " + e.getHurtEntity().getBoundingBox() + " t=" + e.getBullet().tickCount); });
        MinecraftForge.EVENT_BUS.addListener((net.minecraftforge.client.event.ViewportEvent.ComputeCameraAngles e) -> { double[] c = cam; if (c != null) try {
            net.minecraftforge.fml.util.ObfuscationReflectionHelper.findMethod(net.minecraft.client.Camera.class, "m_90584_", double.class, double.class, double.class).invoke(e.getCamera(), c[0], c[1], c[2]); e.setYaw((float) c[3]); e.setPitch((float) c[4]); } catch (ReflectiveOperationException x) { log("FAIL " + x); } });
        MinecraftForge.EVENT_BUS.addListener((com.tacz.guns.api.event.server.AmmoHitBlockEvent e) -> log("bullet hits block " + e.getHitResult().getLocation()));
        MinecraftForge.EVENT_BUS.addListener((net.minecraftforge.event.entity.EntityLeaveLevelEvent e) -> { if (!e.getLevel().isClientSide && e.getEntity() instanceof com.tacz.guns.entity.EntityKineticBullet b) log("bullet gone at " + b.position() + " t=" + b.tickCount); });
        MinecraftForge.EVENT_BUS.addListener((net.minecraftforge.event.level.ExplosionEvent.Detonate e) -> { if (!e.getLevel().isClientSide) { booms++; boomBlocks += e.getExplosion().getToBlow().size(); var v = e.getExplosion().getPosition(); log(String.format("boom %.1f,%.1f,%.1f blocks=%d t=%d", v.x, v.y, v.z, e.getExplosion().getToBlow().size(), e.getLevel().getGameTime())); } });
        MinecraftForge.EVENT_BUS.addListener((net.minecraftforge.event.entity.EntityJoinLevelEvent e) -> { if (!e.getLevel().isClientSide && e.getEntity() instanceof com.tacz.guns.entity.EntityKineticBullet b) log(String.format("launch %.2f,%.2f,%.2f t=%d", b.getX(), b.getY(), b.getZ(), e.getLevel().getGameTime())); });
        MinecraftForge.EVENT_BUS.addListener((TickEvent.ServerTickEvent e) -> { if (!watch || e.phase != TickEvent.Phase.END) return;
            for (var m : e.getServer().overworld().getAllEntities()) if (m instanceof stonesarsenal.quartermaster.Quartermaster q) { ItemStack g = q.getMainHandItem(); IGun ig = IGun.getIGunOrNull(g); if (ig == null) continue; StringBuilder b = new StringBuilder(ig.getGunId(g).toString());
                for (var type : AttachmentType.values()) if (type != AttachmentType.NONE) { var id = ig.getAttachmentId(g, type); if (!com.tacz.guns.api.DefaultAssets.isEmptyAttachmentId(id)) b.append(" ").append(id.getPath()); }
                if (!b.toString().equals(held) || q.getHealth() != health) log(String.format("BOSS t=%d dist=%.0f hp=%.0f y=%.1f %s", q.tickCount, sp().distanceTo(q), q.getHealth(), q.getY(), held = b.toString())); health = q.getHealth(); } });
        Thread t = new Thread(this::loop, "driver"); t.setDaemon(true); t.start();
    }
    static void log(String s) { try { Files.writeString(LOG, s + "\n", StandardOpenOption.CREATE, StandardOpenOption.APPEND); } catch (Exception e) { } }
    static void sleep(long n) throws Exception { long end = ticks + n; while (ticks < end) Thread.sleep(5); }
    void loop() {
        while (true) try {
            Thread.sleep(100); if (!Files.exists(CMD)) continue; Thread.sleep(50); List<String> L = Files.readAllLines(CMD); Files.delete(CMD);
            for (String l : L) if (!l.isBlank() && !l.startsWith("#")) try { exec(l.trim().split("\\s+"), l.trim()); } catch (Throwable x) { log("FAIL " + l + " : " + x); }
            log("DONE");
        } catch (Throwable x) { log("LOOP " + x); }
    }
    static ServerPlayer sp() { return Minecraft.getInstance().getSingleplayerServer().getPlayerList().getPlayers().get(0); }
    void exec(String[] a, String line) throws Exception {
        Minecraft mc = Minecraft.getInstance(); var srv = mc.getSingleplayerServer();
        switch (a[0]) {
            case "world" -> { for (int i = 0; !(mc.screen instanceof TitleScreen) || mc.getOverlay() != null; i++) { Thread.sleep(100); if (i > 20 && mc.getOverlay() == null) { log("screen " + mc.screen); mc.submit(() -> mc.setScreen(new TitleScreen())).join(); } } mc.submit(() -> mc.createWorldOpenFlows().createFreshLevel(a.length > 1 ? a[1] : "t" + System.currentTimeMillis() % 100000, new LevelSettings("t", GameType.CREATIVE, false, Difficulty.PEACEFUL, true, new GameRules(), WorldDataConfiguration.DEFAULT),
                    new WorldOptions(1, false, false), r -> r.registryOrThrow(Registries.WORLD_PRESET).getHolderOrThrow(WorldPresets.FLAT).value().createWorldDimensions())).join(); while (mc.player == null) Thread.sleep(100); sleep(60); }
            case "open" -> { while (!(mc.screen instanceof TitleScreen) || mc.getOverlay() != null) Thread.sleep(100); mc.execute(() -> mc.createWorldOpenFlows().loadLevel(new TitleScreen(), a[1])); while (mc.player == null) Thread.sleep(100); sleep(60); }
            case "slot" -> { mc.submit(() -> { mc.player.getInventory().selected = Integer.parseInt(a[1]); }).join(); sleep(40); }
            case "mode" -> srv.submit(() -> IGun.getIGunOrNull(sp().getMainHandItem()).setFireMode(sp().getMainHandItem(), FireMode.valueOf(a[1]))).join();
            case "leave" -> { mc.submit(() -> { mc.level.disconnect(); mc.clearLevel(); mc.setScreen(new TitleScreen()); }).join(); while (mc.getSingleplayerServer() != null) Thread.sleep(100); }
            case "inv" -> srv.submit(() -> { for (int i = 0; i < 36; i++) { ItemStack g = sp().getInventory().getItem(i); if (!g.isEmpty()) log("inv " + i + " " + g.getCount() + " " + g.getHoverName().getString() + " " + g.getTag()); } }).join();
            case "all" -> srv.submit(() -> { for (String ns : new String[]{"sixgun", "mag600", "mag2500", "win1887", "mossberg590", "uspmatch", "m250", "m150", "m202", "swarm32", "burstgl", "m500", "modularrifle", "ssiar", "xm29", "mg3"}) {
                    for (var e : TimelessAPI.getAllCommonGunIndex()) if (e.getKey().getNamespace().equals(ns)) log("gun " + e.getKey() + " display=" + TimelessAPI.getClientGunIndex(e.getKey()).isPresent());
                    for (var e : TimelessAPI.getAllCommonAmmoIndex()) if (e.getKey().getNamespace().equals(ns)) log("ammo " + e.getKey() + " display=" + TimelessAPI.getClientAmmoIndex(e.getKey()).isPresent());
                    for (var e : TimelessAPI.getAllCommonAttachmentIndex()) if (e.getKey().getNamespace().equals(ns)) log("attachment " + e.getKey() + " display=" + TimelessAPI.getClientAttachmentIndex(e.getKey()).isPresent());
                    for (var r : srv.getRecipeManager().getRecipes()) if (r.getId().getNamespace().equals(ns)) log("recipe " + r.getId() + " -> " + r.getResultItem(srv.registryAccess()).getHoverName().getString()); } }).join();
            case "table" -> { srv.submit(() -> { var pos = sp().blockPosition().offset(0, 0, 3); var at = new net.minecraft.world.phys.BlockHitResult(pos.getCenter(), net.minecraft.core.Direction.UP, pos, false); srv.overworld().getBlockState(pos).use(srv.overworld(), sp(), InteractionHand.MAIN_HAND, at); }).join(); sleep(30); }
            case "click" -> mc.submit(() -> mc.screen.mouseClicked(Double.parseDouble(a[1]), Double.parseDouble(a[2]), 0)).join();
            case "wait" -> sleep(Integer.parseInt(a[1]));
            case "cmd" -> { srv.submit(() -> srv.getCommands().performPrefixedCommand(srv.createCommandSourceStack().withEntity(sp()).withPosition(sp().position()).withRotation(sp().getRotationVector()).withPermission(4), line.substring(4))).join(); sleep(2); }
            case "gun" -> { srv.submit(() -> { ItemStack g = GunItemBuilder.create().setId(new ResourceLocation(a[1])).setAmmoCount(Integer.parseInt(a[2])).setFireMode(FireMode.AUTO).build(); IGun ig = IGun.getIGunOrNull(g); var modes = TimelessAPI.getCommonGunIndex(ig.getGunId(g)).get().getGunData().getFireModeSet(); if (!modes.contains(FireMode.AUTO)) ig.setFireMode(g, modes.get(0));
                    for (int i = 3; i < a.length; i++) { ItemStack at = AttachmentItemBuilder.create().setId(new ResourceLocation(a[i])).build(); boolean ok = ig.allowAttachment(g, at); if (ok) ig.installAttachment(g, at); else log("REFUSED " + a[i]); }
                    if (Integer.parseInt(a[2]) < 0) ig.setCurrentAmmoCount(g, com.tacz.guns.util.AttachmentDataUtils.getAmmoCountWithAttachment(g, TimelessAPI.getCommonGunIndex(ig.getGunId(g)).get().getGunData()));
                    sp().setItemInHand(InteractionHand.MAIN_HAND, g); return null; }).join(); sleep(40); }
            case "allatt" -> srv.submit(() -> { ItemStack g = sp().getMainHandItem(); IGun ig = IGun.getIGunOrNull(g); int ok = 0, no = 0, stuck = 0; Map<String, Integer> per = new TreeMap<>();
                    for (var e : TimelessAPI.getAllCommonAttachmentIndex()) { ItemStack at = AttachmentItemBuilder.create().setId(e.getKey()).build(); if (!ig.allowAttachment(g, at)) { no++; log("  refused " + e.getKey()); continue; }
                        ItemStack c = g.copy(); ig.installAttachment(c, at); if (!ig.getAttachmentId(c, e.getValue().getType()).equals(e.getKey())) { stuck++; log("  not installed " + e.getKey()); } else { ok++; per.merge(e.getValue().getType().name(), 1, Integer::sum); } }
                    log("allatt ok=" + ok + " refused=" + no + " notinstalled=" + stuck + " " + per); return null; }).join();
            case "look" -> { mc.submit(() -> { mc.player.setYRot(Float.parseFloat(a[1])); mc.player.setXRot(Float.parseFloat(a[2])); mc.player.yRotO = mc.player.getYRot(); mc.player.xRotO = mc.player.getXRot(); }).join(); sleep(2); }
            case "fire" -> { if (a[1].equals("on")) { cShots = sShots = 0; firstShot = 0; } fire = a[1].equals("on"); }
            case "aim" -> { aim = a[1].equals("on"); if (!aim) mc.submit(() -> IClientPlayerGunOperator.fromLocalPlayer(mc.player).aim(false)).join(); }
            case "reload" -> mc.submit(() -> IClientPlayerGunOperator.fromLocalPlayer(mc.player).reload()).join();
            case "inspect" -> mc.submit(() -> IClientPlayerGunOperator.fromLocalPlayer(mc.player).inspect()).join();
            case "melee" -> mc.submit(() -> IClientPlayerGunOperator.fromLocalPlayer(mc.player).melee()).join();
            case "crawl" -> mc.submit(() -> IClientPlayerGunOperator.fromLocalPlayer(mc.player).crawl(a[1].equals("on"))).join();
            case "key" -> mc.submit(() -> { var o = mc.options; (switch (a[1]) { case "sneak" -> o.keyShift; case "w" -> o.keyUp; case "a" -> o.keyLeft; case "s" -> o.keyDown; case "sprint" -> o.keySprint; case "aim" -> com.tacz.guns.client.input.AimKey.AIM_KEY; case "crawl" -> com.tacz.guns.client.input.CrawlKey.CRAWL_KEY; default -> o.keyJump; }).setDown(a[2].equals("on")); }).join();
            case "view" -> mc.submit(() -> mc.options.setCameraType(CameraType.values()[Integer.parseInt(a[1])])).join();
            case "fov" -> mc.submit(() -> mc.options.fov().set(Integer.parseInt(a[1]))).join();
            case "hud" -> mc.submit(() -> { mc.options.hideGui = a[1].equals("off"); }).join();
            case "screen" -> mc.submit(() -> mc.setScreen(a[1].equals("none") ? null : new com.tacz.guns.client.gui.GunRefitScreen())).join();
            case "shot" -> mc.submit(() -> Screenshot.grab(mc.gameDirectory, a[1] + ".png", mc.getMainRenderTarget(), c -> { })).join();
            case "burst" -> { int n = Integer.parseInt(a[2]), ms = Integer.parseInt(a[3]); for (int i = 0; i < n; i++) { int k = i; long t0 = System.currentTimeMillis(); mc.submit(() -> Screenshot.grab(mc.gameDirectory, a[1] + "_" + k + ".png", mc.getMainRenderTarget(), c -> { })).join(); long left = ms - (System.currentTimeMillis() - t0); if (left > 0) Thread.sleep(left); } }
            case "state" -> { String s = mc.submit(() -> { LocalPlayer p = mc.player; ItemStack g = p.getMainHandItem(); IGun ig = IGun.getIGunOrNull(g); var c = IGunOperator.fromLivingEntity(p).getCacheProperty();
                    return String.format("%s fps=%d pos=%.2f,%.2f,%.2f pose=%s ground=%s bipodC=%s heat=%.0f lock=%s ammo=%d shotsC=%d S=%d ms=%d inacc=%s recoil=%.2f", a.length > 1 ? a[1] : "", mc.getFps(), p.getX(), p.getY(), p.getZ(), p.getPose(), p.onGround(), BipodHandler.isMounted(p), ig == null ? -1 : ig.getHeatAmount(g), ig != null && ig.isOverheatLocked(g), ig == null ? -1 : ig.getCurrentAmmoCount(g), cShots, sShots, lastShot - firstShot,
                            c == null ? null : c.getCache(com.tacz.guns.api.GunProperties.INACCURACY).get(com.tacz.guns.resource.pojo.data.gun.InaccuracyType.STAND), c == null ? -1 : c.getCache(com.tacz.guns.api.GunProperties.RECOIL).left().eval(1)); }).join();
                String t = srv.submit(() -> " | srv bipod=" + BipodHandler.isMounted(sp()) + " inacc=" + IGunOperator.fromLivingEntity(sp()).getCacheProperty().getCache(com.tacz.guns.api.GunProperties.INACCURACY) + " push=" + (IGunOperator.fromLivingEntity(sp()).getCacheProperty().getCache(com.tacz.guns.api.GunProperties.RECOIL_PUSH) == null ? "none" : IGunOperator.fromLivingEntity(sp()).getCacheProperty().getCache(com.tacz.guns.api.GunProperties.RECOIL_PUSH).getGroundStrength()) + " ammo=" + IGun.getIGunOrNull(sp().getMainHandItem()).getCurrentAmmoCount(sp().getMainHandItem()) + " heat=" + IGun.getIGunOrNull(sp().getMainHandItem()).getHeatAmount(sp().getMainHandItem()) + String.format(" pos=%.2f,%.2f", sp().getX(), sp().getZ())).join(); log(s + t); }
            case "scroll" -> { int n = Integer.parseInt(a[1]); for (int i = 0; i < Math.abs(n); i++) mc.submit(() -> MinecraftForge.EVENT_BUS.post(new net.minecraftforge.client.event.InputEvent.MouseScrollingEvent(Integer.signum(n), false, false, false, 0, 0))).join(); sleep(10); }
            case "close" -> { mc.submit(() -> mc.player.closeContainer()).join(); sleep(5); }
            case "craft" -> { srv.submit(() -> { log("menu " + sp().containerMenu.getClass().getSimpleName()); ((com.tacz.guns.inventory.GunSmithTableMenu) sp().containerMenu).doCraft(new ResourceLocation(a[1]), sp()); }).join(); sleep(10); }
            case "keys" -> { for (var m : mc.options.keyMappings) log("key " + m.getDefaultKey().getName() + " " + m.getName()); }
            case "aiming" -> log("aiming " + mc.submit(() -> IClientPlayerGunOperator.fromLocalPlayer(mc.player).isAim()).join() + " screen=" + mc.screen + " camera=" + mc.options.getCameraType());
            case "mouse" -> { mc.submit(() -> { try { var m = net.minecraftforge.fml.util.ObfuscationReflectionHelper.findMethod(net.minecraft.client.MouseHandler.class, "m_91530_", long.class, int.class, int.class, int.class); mc.mouseHandler.grabMouse(); m.invoke(mc.mouseHandler, mc.getWindow().getWindow(), Integer.parseInt(a[1]), a[2].equals("on") ? 1 : 0, 0); } catch (ReflectiveOperationException e) { log("FAIL " + e); } }).join(); sleep(3); }
            case "rack" -> srv.submit(() -> { for (var m : srv.overworld().getAllEntities()) if (m instanceof stonesarsenal.quartermaster.Quartermaster q) try { for (int i = 1; i + 1 < a.length; i += 2) { var f = stonesarsenal.quartermaster.Quartermaster.class.getDeclaredField(a[i]); f.setAccessible(true); if (f.getType() == double.class) f.setDouble(q, Double.parseDouble(a[i + 1])); else f.setInt(q, Integer.parseInt(a[i + 1])); } } catch (ReflectiveOperationException e) { log("FAIL " + e); } }).join();
            case "launchers" -> srv.submit(() -> { ItemStack h = new ItemStack(stonesarsenal.harness.Harness.HARNESS.get()); for (var w : stonesarsenal.harness.HarnessWeapons.all()) { ItemStack g = w.sample(); if (stonesarsenal.swarm.SwarmLauncher.isSwarm(g) || stonesarsenal.burstgl.BurstLauncher.is(g)) stonesarsenal.harness.HarnessItem.add(h, g); } sp().setItemSlot(net.minecraft.world.entity.EquipmentSlot.CHEST, h); }).join();
            case "launch" -> { var k = a[1].equals("1") ? stonesarsenal.harness.client.HarnessClient.FIRE_KEY : stonesarsenal.harness.client.HarnessClient.SECOND_FIRE_KEY; mc.submit(() -> { k.setDown(true); net.minecraft.client.KeyMapping.click(k.getKey()); }).join(); sleep(3); mc.submit(() -> k.setDown(false)).join(); }
            case "near" -> near = a.length < 5 ? null : java.util.Arrays.stream(a).skip(1).mapToDouble(Double::parseDouble).toArray();
            case "orb" -> srv.submit(() -> stonesarsenal.ssiar.StormOrb.launch(sp(), Float.parseFloat(a[1]), a.length > 2 && a[2].equals("red") ? stonesarsenal.ssiar.StormOrb.Heat.RED : stonesarsenal.ssiar.StormOrb.Heat.BLUE, a.length > 3 ? Integer.parseInt(a[3]) : 1)).join();
            case "eye" -> track = a[1].equals("on");
            case "watch" -> watch = a[1].equals("on");
            case "cam" -> cam = a.length < 6 ? null : java.util.Arrays.stream(a).skip(1).mapToDouble(Double::parseDouble).toArray();
            case "recipe" -> srv.submit(() -> { var c = new net.minecraft.world.inventory.TransientCraftingContainer(new net.minecraft.world.inventory.AbstractContainerMenu(null, -1) { public ItemStack quickMoveStack(net.minecraft.world.entity.player.Player p, int i) { return ItemStack.EMPTY; } public boolean stillValid(net.minecraft.world.entity.player.Player p) { return true; } }, 3, 3);
                c.setItem(1, new ItemStack(net.minecraft.world.item.Items.IRON_BLOCK)); for (int i : new int[]{3, 4, 5, 6, 8}) c.setItem(i, new ItemStack(net.minecraft.world.item.Items.IRON_INGOT));
                log("recipe " + srv.getRecipeManager().getRecipesFor(net.minecraft.world.item.crafting.RecipeType.CRAFTING, c, srv.overworld()).stream().map(r -> r.getId() + "=" + r.assemble(c, srv.registryAccess())).toList()); }).join();
            case "tripod" -> { srv.submit(() -> { for (var e : srv.overworld().getAllEntities()) if (e instanceof stonesarsenal.m500.MountEntity m) log(String.format("mount server %.2f,%.2f,%.2f rifle=%s ammo=%s shooter=%s", m.getX(), m.getY(), m.getZ(), m.rifle(), m.rifle().getTag() == null ? "" : m.rifle().getTag().get("GunCurrentAmmoCount"), m.shooter() == null ? "" : m.shooter().getName().getString())); }).join();
                log(mc.submit(() -> { var p = mc.player; return String.format("mount client hit=%s pos=%.2f,%.2f,%.2f yaw=%.1f pitch=%.1f riding=%s hand=%s free=%d", mc.hitResult instanceof net.minecraft.world.phys.EntityHitResult h ? h.getEntity().getType() : mc.hitResult == null ? null : mc.hitResult.getType(), p.getX(), p.getY(), p.getZ(), p.getYRot(), p.getXRot(), p.getVehicle() == null ? null : p.getVehicle().getType(), p.getMainHandItem(), p.getInventory().selected); }).join()); }
            case "press" -> { mc.submit(() -> KeyMapping.click(com.mojang.blaze3d.platform.InputConstants.getKey(Integer.parseInt(a[1]), 0))).join(); sleep(3); }
            // the great tripods of the optional tripod mod: health, shield, state
            case "tripods" -> srv.submit(() -> { for (var e : srv.overworld().getAllEntities()) if (net.minecraftforge.registries.ForgeRegistries.ENTITY_TYPES.getKey(e.getType()).toString().equals("tripode:tripode")) try { Class<?> c = e.getClass(); var h = (net.minecraft.world.phys.Vec3) c.getMethod("hullCenter").invoke(e);
                    log(String.format("tripod %s id=%d hp=%.0f shieldDown=%s dying=%s hull=%.1f,%.1f,%.1f dist=%.0f", a.length > 1 ? a[1] : "", e.getId(), ((net.minecraft.world.entity.LivingEntity) e).getHealth(), c.getMethod("shieldDown").invoke(e), c.getMethod("dying").invoke(e), h.x, h.y, h.z, h.distanceTo(sp().getEyePosition()))); if (a.length > 2) { var to = h.subtract(sp().getEyePosition()); float up = (float) -Math.toDegrees(Math.atan2(to.y + Double.parseDouble(a[2]), to.horizontalDistance())), turn = (float) Math.toDegrees(Math.atan2(-to.x, to.z)); mc.execute(() -> { mc.player.setYRot(turn); mc.player.setXRot(up); mc.player.yRotO = turn; mc.player.xRotO = up; }); } } catch (Exception x) { log("FAIL tripods " + x); } }).join();
            case "zoom" -> { var scope = IGun.getIGunOrNull(mc.player.getMainHandItem()); log("zoom " + scope.getAimingZoom(mc.player.getMainHandItem())); }
            // bullets of one round spread over the same angle as many rounds do, so the magazine is refilled in between
            case "spread" -> { spread = new ArrayList<>(); int n = Integer.parseInt(a[1]); for (int i = 0; i < n; i++) srv.submit(() -> { ItemStack g = sp().getMainHandItem(); IGun ig = IGun.getIGunOrNull(g); ig.setCurrentAmmoCount(g, 1); sp().setDeltaMovement(0, -0.0784, 0); var op = IGunOperator.fromLivingEntity(sp()); op.getDataHolder().shootTimestamp = -1; com.tacz.guns.api.item.gun.AbstractGunItem it = (com.tacz.guns.api.item.gun.AbstractGunItem) g.getItem(); it.shoot(op.getDataHolder(), g, () -> sp().getXRot(), () -> sp().getYRot(), sp()); sp().setDeltaMovement(0, -0.0784, 0); }).join(); sleep(5); synchronized (spread) { log(String.format("spread %s n=%d rms=%.4f max=%.4f degrees", a.length > 2 ? a[2] : "", spread.size(), Math.sqrt(spread.stream().mapToDouble(x -> x * x).average().orElse(-1)), spread.stream().mapToDouble(x -> x).max().orElse(-1))); } spread = null; }
            case "connect" -> { while (!(mc.screen instanceof TitleScreen) || mc.getOverlay() != null) Thread.sleep(100); mc.execute(() -> net.minecraft.client.gui.screens.ConnectScreen.startConnecting(mc.screen, mc, net.minecraft.client.multiplayer.resolver.ServerAddress.parseString(a[1]), new net.minecraft.client.multiplayer.ServerData("t", a[1], false), false)); while (mc.player == null) Thread.sleep(100); sleep(40); }
            case "cjet" -> log(mc.submit(() -> { if (mc.player == null) return "cjet " + line + " NOT CONNECTED " + mc.screen; StringBuilder b = new StringBuilder("cjet " + line); for (var p : mc.level.players()) { ItemStack k = stonesarsenal.harness.HarnessItem.worn(p); b.append(String.format(" | %s y=%.1f z=%.1f glide=%s ammo=%d reload=%d hp=%.0f", p.getName().getString(), p.getY(), p.getZ(), p.isFallFlying(), stonesarsenal.harness.HarnessItem.rounds(k), stonesarsenal.harness.HarnessItem.reloadTicksLeft(k, p.level()), p.getHealth())); } return b.toString(); }).join());
            // put a harness on that carries a pair of M250s, as the gun-jetpack of older versions did
            case "pack" -> { srv.submit(() -> { ItemStack guns = GunItemBuilder.create().setId(new ResourceLocation("m250", a[2])).setAmmoCount(Integer.parseInt(a[3])).setFireMode(FireMode.AUTO).build();
                    for (int i = 4; i < a.length; i++) IGun.getIGunOrNull(guns).installAttachment(guns, AttachmentItemBuilder.create().setId(new ResourceLocation(a[i])).build());
                    ItemStack h = new ItemStack(net.minecraftforge.registries.ForgeRegistries.ITEMS.getValue(new ResourceLocation("stonesarsenal", a[1]))); if (Integer.parseInt(a[3]) >= 0) stonesarsenal.harness.HarnessItem.setGuns(h, guns);
                    sp().setItemSlot(net.minecraft.world.entity.EquipmentSlot.CHEST, h); sp().setItemInHand(InteractionHand.MAIN_HAND, ItemStack.EMPTY); return null; }).join(); sleep(10); }
            case "bullets" -> srv.submit(() -> { for (var e : srv.overworld().getAllEntities()) if (e instanceof com.tacz.guns.entity.EntityKineticBullet b) log(String.format("bullet at %.1f,%.1f,%.1f v=%.1f,%.1f,%.1f gun=%s", b.getX(), b.getY(), b.getZ(), b.getDeltaMovement().x, b.getDeltaMovement().y, b.getDeltaMovement().z, b.getGunId())); }).join();
            // a real key press or release, with everything Forge and other mods hang on it: rkey <GLFW code> on|off
            case "rkey" -> mc.submit(() -> mc.keyboardHandler.keyPress(mc.getWindow().getWindow(), Integer.parseInt(a[1]), 0, a[2].equals("on") ? 1 : 0, 0)).join();
            case "keyR" -> mc.submit(() -> { mc.mouseHandler.grabMouse(); log("ingame=" + com.tacz.guns.util.InputExtraCheck.isInGame()); mc.keyboardHandler.keyPress(mc.getWindow().getWindow(), 82, 19, 1, 0); mc.keyboardHandler.keyPress(mc.getWindow().getWindow(), 82, 19, 0, 0); }).join();
            // grid: item[@damage] or gun:id:ammo or loaded (the harness worn) ...
            case "grid" -> srv.submit(() -> { var menu = new net.minecraft.world.inventory.CraftingMenu(0, sp().getInventory(), net.minecraft.world.inventory.ContainerLevelAccess.create(srv.overworld(), sp().blockPosition()));
                    var g = net.minecraft.core.NonNullList.withSize(9, ItemStack.EMPTY);
                    for (int i = 1; i < a.length; i++) { ItemStack it; if (a[i].equals("-")) continue; if (a[i].equals("worn")) it = stonesarsenal.harness.HarnessItem.worn(sp()).copy(); else if (a[i].startsWith("gun:")) { String[] q = a[i].split(":"); it = GunItemBuilder.create().setId(new ResourceLocation(q[1], q[2])).setAmmoCount(Integer.parseInt(q[3])).setFireMode(FireMode.AUTO).build(); IGun.getIGunOrNull(it).installAttachment(it, AttachmentItemBuilder.create().setId(new ResourceLocation("m250:mag_5000")).build()); }
                        else { String[] q = a[i].split("@"); it = new ItemStack(net.minecraftforge.registries.ForgeRegistries.ITEMS.getValue(new ResourceLocation(q[0]))); if (q.length > 1) { it.setDamageValue(Integer.parseInt(q[1])); it.enchant(net.minecraft.world.item.enchantment.Enchantments.UNBREAKING, 3); } }
                        menu.getSlot(i).set(it); }
                    menu.slotsChanged(menu.getSlot(1).container); var out = menu.getSlot(0); ItemStack r = out.getItem().copy(); log("craft " + line + " => " + r + " " + r.getTag());
                    if (!r.isEmpty()) { out.onTake(sp(), out.getItem()); for (int i = 1; i <= 9; i++) if (!menu.getSlot(i).getItem().isEmpty()) log("   left in grid " + menu.getSlot(i).getItem() + " " + menu.getSlot(i).getItem().getTag()); if (r.getItem() instanceof stonesarsenal.harness.HarnessItem) sp().setItemSlot(net.minecraft.world.entity.EquipmentSlot.CHEST, r); }
                    menu.getSlot(1).container.clearContent(); return null; }).join();
            // weapons on the harness: put one on, hold the fire key, report. Every launch and explosion is logged
            case "mount" -> { srv.submit(() -> { ItemStack g = GunItemBuilder.create().setId(new ResourceLocation(a[1])).setAmmoCount(Integer.parseInt(a[2])).setFireMode(FireMode.BURST).build();
                    for (int i = 3; i < a.length; i++) { ItemStack at = AttachmentItemBuilder.create().setId(new ResourceLocation(a[i])).build(); if (IGun.getIGunOrNull(g).allowAttachment(g, at)) IGun.getIGunOrNull(g).installAttachment(g, at); else log("REFUSED " + a[i]); }
                    ItemStack h = new ItemStack(net.minecraftforge.registries.ForgeRegistries.ITEMS.getValue(new ResourceLocation("stonesarsenal:gun_harness"))); stonesarsenal.harness.HarnessItem.setGuns(h, g); sp().setItemSlot(net.minecraft.world.entity.EquipmentSlot.CHEST, h); log("mounted " + h.getHoverName().getString()); return null; }).join(); sleep(10); }
            case "hfire" -> mc.submit(() -> { stonesarsenal.harness.client.HarnessClient.FIRE_KEY.setDown(a[1].equals("on")); }).join();
            // the second weapon: gun and rounds go next to what is worn, by the recipe's own code
            case "htap2" -> mc.submit(() -> KeyMapping.click(stonesarsenal.harness.client.HarnessClient.SECOND_FIRE_KEY.getKey())).join();
            case "hfire2" -> mc.submit(() -> { stonesarsenal.harness.client.HarnessClient.SECOND_FIRE_KEY.setDown(a[1].equals("on")); }).join();
            case "mounts" -> log(srv.submit(() -> { StringBuilder b = new StringBuilder("mounts " + stonesarsenal.harness.HarnessItem.worn(sp()).getHoverName().getString()); for (ItemStack k : stonesarsenal.harness.HarnessItem.mounts(stonesarsenal.harness.HarnessItem.worn(sp()))) { var w = stonesarsenal.harness.HarnessWeapons.on(k); var c = stonesarsenal.harness.HarnessCycle.of(k, w, sp().level(), 0); b.append(String.format(" [%s ammo=%d reload=%d %s]", w == null ? "jetpack" : w.name(), stonesarsenal.harness.HarnessItem.rounds(k), stonesarsenal.harness.HarnessItem.reloadTicksLeft(k, sp().level()), c == null ? "ready" : String.format("%.2f", c.raised()))); } return b.toString(); }).join());
            case "tip" -> mc.submit(() -> stonesarsenal.harness.HarnessItem.worn(mc.player).getTooltipLines(mc.player, net.minecraft.world.item.TooltipFlag.NORMAL).forEach(q -> log("tip " + q.getString()))).join();
            case "htap" -> mc.submit(() -> KeyMapping.click(stonesarsenal.harness.client.HarnessClient.FIRE_KEY.getKey())).join();
            case "hstate" -> log(srv.submit(() -> { ItemStack k = stonesarsenal.harness.HarnessItem.worn(sp()); var w = stonesarsenal.harness.HarnessWeapons.on(k); var c = stonesarsenal.harness.HarnessCycle.of(k, w, sp().level(), 0); int n = 0; for (var e : srv.overworld().getAllEntities()) if (e instanceof com.tacz.guns.entity.EntityKineticBullet) n++;
                    return String.format("hstate %s t=%d raised=%s ammo=%d reload=%d inAir=%d hp=%.1f", a.length > 1 ? a[1] : "", srv.overworld().getGameTime(), c == null ? "ready" : String.format("%.2f busy=%s", c.raised(), c.isBusy()), stonesarsenal.harness.HarnessItem.rounds(k), stonesarsenal.harness.HarnessItem.reloadTicksLeft(k, sp().level()), n, sp().getHealth()); }).join());
            case "booms" -> { log(String.format("booms %s n=%d blocks=%d", a.length > 1 ? a[1] : "", booms, boomBlocks)); booms = boomBlocks = 0; }
            // count block x0 y0 z0 x1 y1 z1
            case "count" -> log(srv.submit(() -> { int n = 0; for (var q : net.minecraft.core.BlockPos.betweenClosed(Integer.parseInt(a[2]), Integer.parseInt(a[3]), Integer.parseInt(a[4]), Integer.parseInt(a[5]), Integer.parseInt(a[6]), Integer.parseInt(a[7]))) if (srv.overworld().getBlockState(q).is(net.minecraftforge.registries.ForgeRegistries.BLOCKS.getValue(new ResourceLocation(a[1])))) n++; return line + " = " + n; }).join());
            case "mobs" -> srv.submit(() -> { StringBuilder b = new StringBuilder("mobs"); for (var e : srv.overworld().getAllEntities()) if (e instanceof net.minecraft.world.entity.Mob m && m.isAlive()) b.append(String.format(" %s@%.0f,%.0f,%.0f hp=%.0f", m.getType().toShortString(), m.getX(), m.getY(), m.getZ(), m.getHealth())); log(b.toString()); }).join();
            case "harness" -> mc.submit(() -> stonesarsenal.harness.client.HarnessClient.FIRE_KEY.setDown(a[1].equals("on"))).join();
            // follows every bullet until it is gone: highest point and the last place seen
            case "track" -> { Map<Integer, double[]> seen = new TreeMap<>(); for (int i = 0; i < Integer.parseInt(a[1]); i++) { srv.submit(() -> { for (var e : srv.overworld().getAllEntities()) if (e instanceof com.tacz.guns.entity.EntityKineticBullet b) { double[] d = seen.computeIfAbsent(b.getId(), k -> new double[]{b.getX(), b.getY(), b.getZ(), -999, 0, 0, 0, b.tickCount}); d[3] = Math.max(d[3], b.getY()); d[4] = b.getX(); d[5] = b.getY(); d[6] = b.getZ(); d[7] = b.tickCount; } }).join(); sleep(1); }
                    seen.forEach((k, d) -> log(String.format("track first=%.1f,%.1f,%.1f top=%.1f last=%.1f,%.1f,%.1f age=%.0f", d[0], d[1], d[2], d[3], d[4], d[5], d[6], d[7]))); }
            case "tab" -> { mc.submit(() -> { var s = new net.minecraft.client.gui.screens.inventory.CreativeModeInventoryScreen(mc.player, mc.player.connection.enabledFeatures(), true); mc.setScreen(s); try {
                    var t = stonesarsenal.ArsenalTab.TAB.get(); var pf = net.minecraft.client.gui.screens.inventory.CreativeModeInventoryScreen.class.getDeclaredField("pages"); pf.setAccessible(true); int n = 0;
                    for (var page : (List<net.minecraftforge.client.gui.CreativeTabsScreenPage>) pf.get(s)) { n++; if (page.getVisibleTabs().contains(t)) { s.setCurrentPage(page); log("page " + n); } }
                    net.minecraftforge.fml.util.ObfuscationReflectionHelper.findMethod(s.getClass(), "m_98560_", net.minecraft.world.item.CreativeModeTab.class).invoke(s, t); if (a.length > 2) { String[] at = {"f_91507_", "f_91508_"}; for (int i = 0; i < 2; i++) net.minecraftforge.fml.util.ObfuscationReflectionHelper.setPrivateValue(net.minecraft.client.MouseHandler.class, mc.mouseHandler, Double.parseDouble(a[i + 2]), at[i]); } if (a.length > 1) s.mouseScrolled(s.width / 2.0, s.height / 2.0, -Double.parseDouble(a[1])); } catch (ReflectiveOperationException x) { log("FAIL " + x); } }).join(); sleep(5);
                mc.submit(() -> { var t = stonesarsenal.ArsenalTab.TAB.get(); log("tab " + t.getDisplayName().getString() + " " + t.getDisplayItems().size() + " all tabs=" + net.minecraftforge.common.CreativeModeTabRegistry.getSortedCreativeModeTabs().stream().map(q -> q.getDisplayName().getString()).toList()); for (ItemStack q : t.getDisplayItems()) log("item " + q.getHoverName().getString()); }).join(); }
            case "quit" -> mc.stop();
            default -> log("? " + line);
        }
    }
}
