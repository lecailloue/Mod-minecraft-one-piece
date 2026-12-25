package net.lecailloue.onepiece.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.lecailloue.onepiece.ForestForm;
import net.lecailloue.onepiece.ShowEntity;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.client.renderer.texture.TextureAtlas;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Ce que montrent Perona, la glisse, la terre et la foret. Modeles ghost_*, slip_*, earth_* et forest_* : voir tools/voxel (spectres, glisse,
 * terre, foret). La terre garde les vrais blocs du sol : le modele n'y ajoute que la lumiere, la poussiere et le relief.
 * La troisieme forme du caoutchouc est dessinee par GearShow, le phenix par PhoenixShow, les dinosaures par DinoShow.
 */
public class ShowRenderer extends EntityRenderer<ShowEntity> {
    private static final int BRIGHT = LightTexture.FULL_BRIGHT;
    private static final String[] POP = ZoanShot.parts("lambeau", 12, "eclat", "onde", "jets"), GLOOM = ZoanShot.join(ZoanShot.parts("goutte", 9, "nuage", "spirale"), ZoanShot.parts("coeur", 3)),
            STARS = ZoanShot.parts("etoile", 6, "ronde"), CLOAK = ZoanShot.parts("flamme", 8, "voile", "sol"), AURA = ZoanShot.parts("flamme", 8, "sol"), MIST = ZoanShot.parts("flamme", 8, "brume");
    private static final String[] SPUN = ZoanShot.join(ZoanShot.parts("anneau", 4, "sol"), ZoanShot.parts("croissant", 6), ZoanShot.parts("bulle", 12)), GLINTS = ZoanShot.parts("etincelle", 12),
            SOAP = ZoanShot.parts("goutte", 14, "savon", "mousse"), PUCK = ZoanShot.parts("gerbe", 6, "palet", "sillage");
    private static final String[] TAIL = ZoanShot.parts("braise", 8, "trainee");
    private static final String[] GUST = ZoanShot.parts("suit", 12, "sillage"), BURST = ZoanShot.join(ZoanShot.parts("feuille", 26, "eclair", "sceau", "jets"), ZoanShot.parts("echarde", 10)),
            SPROUT = ZoanShot.join(ZoanShot.parts("pousse", 8, "sol"), ZoanShot.parts("volute", 3)), SKY = ZoanShot.parts("rayon", 12, "ciel", "ciel_b"), FALL = ZoanShot.join(ZoanShot.parts("chute", 10), ZoanShot.parts("feuille", 14)),
            LIMBS = ZoanShot.parts("luciole", 12, "bras_droit", "bras_gauche", "sol");

    public ShowRenderer(EntityRendererProvider.Context context) { super(context); }

    static float hash(int i) { return Mth.frac(Mth.sin(i * 12.9898F + 3.7F) * 43758.547F); }

    static float in(float age, float ticks) { return Mth.clamp((age + 1) / ticks, 0.05F, 1); }

    @Override
    public void render(ShowEntity show, float yaw, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        float age = show.tickCount + partialTick, left = show.left(age);
        // jamais tout a fait dans le noir
        int lit = LightTexture.pack(Math.max(7, LightTexture.block(light)), LightTexture.sky(light));
        if (left > 0.02F) {
            pose.pushPose();
            switch (show.kind()) {
                case GHOST, HAUNT, POP, STUN, CLOAK, MIST -> ghost(show, age, left, partialTick, pose, buffers, lit);
                case SLIDE, SPIN, SOAP, FLOOR, PEARL, PUCK, BUMP -> slip(show, age, left, partialTick, pose, buffers);
                case ARM -> SnakeArm.draw(show, left, partialTick, pose, buffers, lit);
                case FIST, CANNON, BLOW, RING, LAND, KICK, BOOM, DAZE -> GearShow.draw(show, age, left, partialTick, pose, buffers, lit);
                case FEATHER, FLARE, PLUNGE, BIND, WHIRL, LIFE, EGG, NOVA, WINGS -> PhoenixShow.draw(show, age, left, partialTick, pose, buffers);
                case ROAR, CLAW, QUAKE, FOSSIL, METEOR, CRASH, RAPTOR, EMBER, SCORCH, TORNADO, BLADE, VOLCANO, BIRD, GRIP -> DinoShow.draw(show, age, left, partialTick, pose, buffers, lit);
                case BOULDER, CRACK, SHOCK, CREST, SLAB, OBELISK, SEAL -> earth(show, age, left, partialTick, pose, buffers, lit);
                default -> forest(show, age, left, partialTick, pose, buffers, lit);
            }
            pose.popPose();
        }
        super.render(show, yaw, partialTick, pose, buffers, light);
    }

    /** Amene le dessin aux pieds de l'etre "aux", la ou on le voit ; null s'il n'est plus la. */
    static LivingEntity onto(ShowEntity show, float partialTick, PoseStack pose) {
        if (!(show.level().getEntity(show.aux()) instanceof LivingEntity target)) return null;
        Vec3 way = target.getPosition(partialTick).subtract(show.getPosition(partialTick));
        pose.translate(way.x, way.y, way.z);
        return target;
    }

    static LivingEntity owner(ShowEntity show) { return show.level().getEntity(show.ownerId()) instanceof LivingEntity living ? living : null; }

    /** Tourne avec le corps du lanceur, a sa taille : le modele est fait sur un joueur debout de 32 unites. */
    private static float worn(LivingEntity owner, float partialTick, PoseStack pose) {
        if (owner == null) return 0.9375F;
        ZoanShot.face(pose, Mth.rotLerp(partialTick, owner.yBodyRotO, owner.yBodyRot), 0);
        return 0.9375F * owner.getScale();
    }

    /** Un vrai bloc du jeu, centre ici. */
    private static void block(BlockState state, PoseStack pose, MultiBufferSource buffers, float size, int light) {
        pose.pushPose();
        pose.scale(size, size, size);
        pose.translate(-0.5F, -0.5F, -0.5F);
        Minecraft.getInstance().getBlockRenderer().renderSingleBlock(state, pose, buffers, Glow.tame(light), OverlayTexture.NO_OVERLAY);
        pose.popPose();
    }

    static void piece(BlockState state, PoseStack pose, MultiBufferSource buffers, double x, double y, double z, float turn, float tilt, float size, int light) {
        pose.pushPose();
        pose.translate(x, y, z);
        pose.mulPose(Axis.YP.rotationDegrees(turn));
        pose.mulPose(Axis.XP.rotationDegrees(tilt));
        pose.mulPose(Axis.ZP.rotationDegrees(tilt * 0.6F));
        block(state, pose, buffers, size, light);
        pose.popPose();
    }

    // ---------------------------------------------------------------- Perona

    private static void ghost(ShowEntity show, float age, float left, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        ZoanShot fx = new ZoanShot("ghost_fx");
        switch (show.kind()) {
            case GHOST -> {
                boolean big = show.aux() == 1;
                pose.translate(0, 0.55F * show.value() + 0.4F * (1 - left), 0);
                ZoanShot.face(pose, show.getYRot(), Mth.clamp(show.getXRot() * 0.6F, -25, 25));
                new ZoanShot(big ? "ghost_big" : "ghost_small").play("vole", age, 1).draw(pose, show.value() * (big ? 0.56F : 0.62F) * in(age, 6) * left, buffers, light);
            }
            case HAUNT -> {
                LivingEntity target = onto(show, partialTick, pose);
                if (target == null) return;
                pose.translate(0, target.getBbHeight() + 0.12F, 0);
                float size = in(age, 8) * left;
                pose.translate(0, 0.16F, 0);
                fx.play("deprime", age, 1).draw(pose, 0.58F * Math.max(0.9F, target.getBbWidth() * 1.3F) * size, buffers, light, GLOOM);
                // le petit fantome tourne au-dessus du nuage
                float a = age * 0.12F, r = 0.55F + 0.45F * target.getBbWidth();
                pose.translate(Mth.cos(a) * r, 0.55F, Mth.sin(a) * r);
                ZoanShot.face(pose, ZoanShot.yaw(-Mth.sin(a), Mth.cos(a)), 0);
                new ZoanShot("ghost_small").play("vole", age, 1).draw(pose, show.value() * size, buffers, light);
            }
            case POP -> fx.play("eclate", age, 1).draw(pose, show.value() * 0.7F, buffers, BRIGHT, POP);
            case STUN -> {
                LivingEntity target = onto(show, partialTick, pose);
                if (target == null) return;
                pose.translate(0, target.getBbHeight() + 0.2F, 0);
                fx.play("ronde", age, 1).draw(pose, 0.75F * Math.max(0.8F, target.getBbWidth() * 1.3F) * in(age, 5) * left * Mth.clamp((30 - age) / 4, 0.05F, 1), buffers, light, STARS);
            }
            case CLOAK -> {
                boolean eyes = ZoanShot.carry(show, partialTick, pose);
                fx.play("flotte", age, 1).draw(pose, worn(owner(show), partialTick, pose) * in(age, 8) * left, buffers, light, eyes ? AURA : CLOAK);
            }
            default -> {
                ZoanShot.carry(show, partialTick, pose);
                fx.play("flotte", age, 1).draw(pose, worn(owner(show), partialTick, pose) * in(age, 8) * left, buffers, BRIGHT, MIST);
            }
        }
    }

    // ---------------------------------------------------------------- la glisse

    private static void slip(ShowEntity show, float age, float left, float partialTick, PoseStack pose, MultiBufferSource buffers) {
        switch (show.kind()) {
            case SLIDE -> {
                ZoanShot.carry(show, partialTick, pose);
                ZoanShot.face(pose, show.getYRot(), 0);
                new ZoanShot("slip_wave").play("glisse", age, 1).draw(pose, 1.05F * in(age, 3) * left, buffers, BRIGHT);
            }
            case SPIN -> {
                boolean eyes = ZoanShot.carry(show, partialTick, pose);
                // les rubans s'ouvrent jusqu'ou la toupie frappe (le modele a quatre blocs de rayon)
                float wide = show.value() / 4 * in(age, 6) * (0.4F + 0.6F * left);
                pose.scale(wide, 1.1F * left, wide);
                ZoanShot spin = new ZoanShot("slip_spin").play("tourne", age, 1);
                if (eyes) spin.draw(pose, 1, buffers, BRIGHT, SPUN);
                else spin.draw(pose, 1, buffers, BRIGHT);
            }
            case SOAP -> {
                LivingEntity target = onto(show, partialTick, pose);
                if (target == null) return;
                pose.translate(0, target.getBbHeight() * 0.62F, 0);
                ZoanShot.face(pose, show.getYRot() + 180, 0);
                pose.translate(0, 0, -0.35F - target.getBbWidth() / 2);
                new ZoanShot("slip_fx").play("echappe", age, 1).draw(pose, Math.max(0.85F, target.getBbWidth() * 1.2F), buffers, BRIGHT, SOAP);
            }
            case FLOOR -> {
                float wide = show.value() / 4 * in(age, 10) * left * Mth.clamp((200 - age) / 10, 0.02F, 1);
                pose.translate(0, 0.03F, 0);
                pose.scale(wide, 1, wide);
                new ZoanShot("slip_floor").play("brille", age, 1).draw(pose, 1, buffers, BRIGHT);
            }
            case PEARL -> {
                boolean eyes = ZoanShot.carry(show, partialTick, pose);
                float size = worn(owner(show), partialTick, pose) * in(age, 7) * left;
                ZoanShot pearl = new ZoanShot("slip_pearl").play("luit", age, 1);
                if (eyes) pearl.draw(pose, size, buffers, BRIGHT, GLINTS);
                else pearl.draw(pose, size, buffers, BRIGHT);
            }
            case PUCK -> {
                LivingEntity target = onto(show, partialTick, pose);
                if (target == null) return;
                pose.translate(0, 0.02F, 0);
                ZoanShot.face(pose, show.getYRot(), 0);
                new ZoanShot("slip_fx").play("file", age, 1).draw(pose, (target.getBbWidth() * 0.9F + 0.3F) / 0.62F * in(age, 4) * left, buffers, BRIGHT, PUCK);
            }
            default -> {
                ZoanShot.face(pose, show.getYRot(), 0);
                new ZoanShot("slip_fx").play("cogne", age, 1).draw(pose, 1, buffers, BRIGHT, "choc", "cercle", "jets");
            }
        }
    }

    // ---------------------------------------------------------------- la terre

    private static void earth(ShowEntity show, float age, float left, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        switch (show.kind()) {
            case BOULDER -> boulder(show, age, pose, buffers);
            case CRACK -> {
                float wide = show.value() / 2 * (0.35F + 0.65F * left);
                pose.pushPose();
                pose.scale(wide, 0.5F + 0.5F * Math.min(2, wide) * left, wide);
                ZoanShot crack = new ZoanShot("earth_crack");
                (age < 8 ? crack.play("fend", age, 1) : crack.play("couve", age, 1)).draw(pose, 1, buffers, BRIGHT);
                pose.popPose();
                // des plaques du vrai sol se soulevent autour
                for (int i = 0; i < 9; i++) {
                    float a = i * 40 + 30 * hash(i), r = show.value() * (0.72F + 0.25F * hash(i + 20)), up = Mth.clamp((age - i * 0.4F) / 4, 0, 1) * left, size = Math.min(1.1F, show.value() * (0.16F + 0.10F * hash(i + 9)));
                    double x = Mth.sin(a * Mth.DEG_TO_RAD) * r, z = Mth.cos(a * Mth.DEG_TO_RAD) * r;
                    BlockState ground = show.level().getBlockState(BlockPos.containing(show.getX() + x, show.getY() - 0.5, show.getZ() + z));
                    if (up > 0.05F && !ground.isAir() && ground.getFluidState().isEmpty()) piece(ground, pose, buffers, x, size * (0.30F * up - 0.42F), z, a, -28 * up, size, light);
                }
            }
            case SHOCK -> {
                BlockState state = Block.stateById(show.aux());
                float size = show.value() / 2;
                ZoanShot.face(pose, show.getYRot(), 0);
                new ZoanShot("earth_shock").play("frappe", age, 1).draw(pose, size, buffers, light);
                // des morceaux du sol sautent
                for (int i = 0; i < 16 && !state.isAir(); i++) {
                    float a = i * 2.39996F, far = (0.25F + age * (0.05F + 0.035F * hash(i))) * size * 1.5F, rise = (0.34F + 0.22F * hash(i + 30)) * age - 0.030F * age * age;
                    piece(state, pose, buffers, Mth.sin(a) * far, Math.max(-0.4F, rise) * Math.min(2, size), Mth.cos(a) * far, age * 24 + i * 50, age * 31 + i * 40, (0.14F + 0.13F * hash(i + 7)) * Math.min(2.4F, size) * Mth.clamp((15 - age) / 4, 0.02F, 1), light);
                }
            }
            case CREST -> {
                BlockState state = Block.stateById(show.aux());
                ZoanShot.face(pose, show.getYRot(), 0);
                pose.scale(show.value() * 1.15F, 1.45F * left, 1.2F * left);
                new ZoanShot("earth_crest").play("roule", age, 1).draw(pose, in(age, 4), buffers, light);
                for (int i = 0; i < 9 && !state.isAir(); i++) {
                    float t = Mth.frac(age * 0.09F + hash(i)), x = (hash(i + 3) - 0.5F) * 3;
                    piece(state, pose, buffers, x, 0.2F + 2.6F * t - 2.4F * t * t, -0.5F - 0.9F * t, age * 20 + i * 40, age * 26 + i * 70, 0.18F + 0.20F * hash(i + 11), light);
                }
            }
            case SLAB -> slab(show, age, left, pose, buffers);
            case OBELISK -> {
                pose.translate(0, -3.2F * (1 - left), 0);
                ZoanShot.face(pose, show.getYRot(), 0);
                ZoanShot obelisk = new ZoanShot("earth_obelisk");
                (age < 12 ? obelisk.play("sort", age, 1) : obelisk.play("veille", age, 1)).draw(pose, 1.1F, buffers, light);
            }
            default -> {
                boolean lid = show.aux() >= 2;
                if (show.aux() == 1) ZoanShot.carry(show, partialTick, pose);
                if (lid) {
                    // le couvercle qui tombe : une vraie dalle de cinq blocs sur cinq, le sceau dessus
                    BlockState state = Block.stateById(show.aux() - 2);
                    float size = in(age, 4);
                    for (int x = -2; x <= 2; x++) for (int z = -2; z <= 2; z++) {
                        pose.pushPose();
                        pose.translate(x * size, 0.5F, z * size);
                        block(state, pose, buffers, size, BRIGHT);
                        pose.popPose();
                    }
                    pose.translate(0, 1.02F, 0);
                }
                float wide = show.value() / 4 * in(age, 8) * Math.min(1, left * 4);
                pose.translate(0, 0.03F, 0);
                pose.scale(wide, Math.min(1.5F, wide), wide);
                new ZoanShot("earth_seal").play("tourne", age * (lid ? 6 : 1), 1).draw(pose, 1, buffers, light);
            }
        }
    }

    /** Un rocher du sol : le bloc, ses bosses, des cailloux en orbite, l'ambre dans ses fissures ; en vol, sa trainee. */
    private static void boulder(ShowEntity show, float age, PoseStack pose, MultiBufferSource buffers) {
        BlockState state = Block.stateById(show.aux());
        float size = show.value();
        boolean near = ZoanShot.eyes(show) && show.position().distanceTo(Minecraft.getInstance().player.position()) < size + 3;
        boolean flying = show.position().distanceToSqr(show.xo, show.yo, show.zo) > 0.8;
        block(state, pose, buffers, size * 0.94F, BRIGHT);
        for (int i = 0; i < 16; i++) {
            float y = 1 - 2 * (i + 0.5F) / 16, q = Mth.sqrt(1 - y * y), a = i * 2.39996F, x = Mth.sin(a) * q, z = Mth.cos(a) * q;
            // pose sur la face la plus proche : le cube devient un rocher
            float out = 0.47F * size / Math.max(Math.abs(x), Math.max(Math.abs(y), Math.abs(z)));
            piece(state, pose, buffers, x * out, y * out, z * out, 360 * hash(i), 360 * hash(i + 40), size * (0.20F + 0.20F * hash(i + 80)), BRIGHT);
        }
        for (int i = 0; i < 7; i++) {
            float a = age * 0.09F + i * 0.8976F, r = size * (0.86F + 0.16F * hash(i));
            piece(state, pose, buffers, Mth.cos(a) * r, size * 0.42F * Mth.sin(age * 0.06F + i * 2), Mth.sin(a) * r, age * 6 + i * 50, age * 4, size * (0.05F + 0.06F * hash(i + 5)), BRIGHT);
        }
        ZoanShot dress = new ZoanShot("earth_boulder").play("habite", age, 1);
        dress.draw(pose, size, buffers, BRIGHT, "fentes");
        if (!near) dress.draw(pose, size, buffers, BRIGHT, "halo", "anneau_1", "anneau_2");
        if (flying) {
            ZoanShot.face(pose, show.getYRot(), show.getXRot());
            dress.draw(pose, size, buffers, BRIGHT, TAIL);
        }
    }

    /** Une dalle dressee, faite de vrais blocs ; une main sculptee sur la face tournee vers la cible, des fissures de l'autre cote. */
    private static void slab(ShowEntity show, float age, float left, PoseStack pose, MultiBufferSource buffers) {
        BlockState state = Block.stateById(show.aux() >> 1);
        boolean big = (show.aux() & 1) == 1;
        int thick = big ? 3 : 2, wide = big ? 5 : 3, high = big ? 5 : 4;
        ZoanShot.face(pose, show.getYRot(), 0);
        pose.scale(1, left, 1);
        for (int x = 0; x < wide; x++) for (int y = 0; y < high; y++) for (int z = 0; z < thick; z++) {
            pose.pushPose();
            pose.translate(x - (wide - 1) / 2F, y + 0.5F, z - (thick - 1) / 2F);
            block(state, pose, buffers, 1, BRIGHT);
            pose.popPose();
        }
        ZoanShot carved = new ZoanShot("earth_slab").play("eveille", age, 1);
        for (int side = 0; side < 2; side++) {
            pose.pushPose();
            pose.mulPose(Axis.YP.rotationDegrees(180 * side));
            pose.translate(0, 0, -thick / 2F - 0.01F);
            pose.scale(wide / 3F, high / 4F, 1);
            if (side == 0) carved.draw(pose, 1, buffers, BRIGHT);
            else carved.draw(pose, 1, buffers, BRIGHT, "fentes");
            pose.popPose();
        }
    }

    // ---------------------------------------------------------------- la foret

    private static void forest(ShowEntity show, float age, float left, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        switch (show.kind()) {
            case ROOTS, VINE -> roots(show, age, left, partialTick, pose, buffers, light);
            case CAGE -> {
                float wide = 1, high = 1;
                if (show.level().getEntity(show.aux()) instanceof LivingEntity target) {
                    // faite pour un etre de la taille d'un joueur
                    wide = Math.max(0.75F, target.getBbWidth() * 1.45F);
                    high = Math.max(0.6F, target.getBbHeight() * 0.54F);
                }
                pose.scale(wide * (0.8F + 0.2F * left), high * left, wide * (0.8F + 0.2F * left));
                ZoanShot cage = new ZoanShot("forest_cage");
                (age < 9 ? cage.play("pousse", age, 1) : cage.play("serre", age, 1)).draw(pose, 1, buffers, light);
            }
            case SPIRIT -> {
                boolean eyes = ZoanShot.carry(show, partialTick, pose);
                LivingEntity owner = owner(show);
                if (owner != null) ZoanShot.face(pose, owner.getViewYRot(partialTick), 0);
                ZoanShot spirit = new ZoanShot("forest_spirit").play("vit", age, 1);
                float swing = owner == null ? 0 : owner.getAttackAnim(partialTick), hit = Mth.sin(Mth.sqrt(swing) * Mth.PI);
                if (swing > 0) {
                    // le bras droit s'abat devant
                    float[] arm = spirit.turns[spirit.m.bone("bras_droit")], fore = spirit.turns[spirit.m.bone("avant_droit")];
                    arm[0] -= 38 * hit;
                    arm[1] += 62 * hit;
                    fore[0] -= 40 * hit;
                }
                float size = in(age, 10) * left;
                pose.scale(0.4F + 0.6F * size, size, 0.4F + 0.6F * size);
                // par ses propres yeux, ni tronc ni feuillage : on voit devant soi, entre ses deux bras
                if (eyes) spirit.draw(pose, 1, buffers, light, LIMBS);
                else {
                    spirit.draw(pose, 1, buffers, light);
                    tree(pose, buffers, 1.6F);
                }
            }
            case GUST -> {
                ZoanShot.face(pose, show.getYRot(), show.getXRot());
                new ZoanShot("forest_burst").play("file", age, 1).draw(pose, 1.35F * in(age, 3) * left, buffers, light, GUST);
                // le chene lui-meme, la couronne devant
                pose.mulPose(Axis.XP.rotationDegrees(-90));
                pose.mulPose(Axis.YP.rotationDegrees(age * 9));
                pose.translate(0, -3, 0);
                tree(pose, buffers, 1);
            }
            case BURST -> {
                ZoanShot.face(pose, show.getYRot(), 0);
                new ZoanShot("forest_burst").play("eclate", age, 1).draw(pose, show.value() * 0.5F, buffers, light, BURST);
            }
            case LEAVES -> {
                boolean eyes = ZoanShot.carry(show, partialTick, pose);
                float wide = show.value() / 3.5F * in(age, 6) * (0.5F + 0.5F * left);
                pose.scale(wide, 1.15F * left, wide);
                ZoanShot storm = new ZoanShot("forest_leaves").play("tourne", age, 1);
                if (eyes) storm.draw(pose, 1, buffers, light, "couronne_2", "couronne_3", "sol");
                else storm.draw(pose, 1, buffers, light);
            }
            case SEED -> {
                ZoanShot.face(pose, show.getYRot(), show.getXRot());
                new ZoanShot("forest_seed").play("vole", age, 1).draw(pose, 0.8F, buffers, light, "gland");
            }
            case SPROUT -> {
                float size = show.value();
                if (show.aux() >= 0) {
                    LivingEntity target = onto(show, partialTick, pose);
                    if (target == null) return;
                    size *= Math.max(0.9F, target.getBbWidth() * 1.4F);
                }
                new ZoanShot("forest_seed").play("germe", age, 1).draw(pose, size * (0.3F + 0.7F * left), buffers, light, SPROUT);
            }
            case GROVE -> {
                float wide = show.value() / 4 * (0.5F + 0.5F * left);
                pose.scale(wide, Math.min(1.5F, show.value() / 4) * left, wide);
                ZoanShot grove = new ZoanShot("forest_grove");
                (age < 20 ? grove.play("pousse", age, 1) : grove.play("respire", age, 1)).draw(pose, 1, buffers, light);
            }
            case SKY -> {
                ZoanShot seal = new ZoanShot("forest_seal").play("tourne", age, 1);
                seal.draw(pose, 1.5F * in(age, 8) * left, buffers, BRIGHT, "cible");
                pose.translate(0, show.value(), 0);
                seal.draw(pose, 2.6F * in(age, 18) * left, buffers, BRIGHT, SKY);
            }
            default -> {
                // l'arbre qui s'abat ; le vent de la chute s'arrete quand il touche le sol
                pose.pushPose();
                pose.scale(1, left, 1);
                tree(pose, buffers, show.value());
                pose.popPose();
                pose.translate(0, 2, 0);
                if (show.aux() == 0) new ZoanShot("forest_seal").play("tourne", age, 1).draw(pose, 3 * in(age, 4) * left, buffers, light, FALL);
            }
        }
    }

    /** Un chene du jeu, bloc par bloc, debout sur ce point. */
    private static void tree(PoseStack pose, MultiBufferSource buffers, float size) {
        BlockState log = Blocks.OAK_LOG.defaultBlockState(), leaves = Blocks.OAK_LEAVES.defaultBlockState();
        for (int[] cell : ForestForm.cells()) {
            pose.pushPose();
            pose.translate(cell[0] * size, (cell[1] + 0.5F) * size, cell[2] * size);
            block(cell[3] == 1 ? log : leaves, pose, buffers, size, BRIGHT);
            pose.popPose();
        }
    }

    /** Des racines torsadees partent des deux mains et frappent la cible ; la liane, elle, part d'une seule et s'y accroche. */
    private static void roots(ShowEntity show, float age, float left, float partialTick, PoseStack pose, MultiBufferSource buffers, int light) {
        LivingEntity owner = owner(show);
        if (owner == null || !(show.level().getEntity(show.aux()) instanceof LivingEntity target)) return;
        boolean eyes = ZoanShot.carry(show, partialTick, pose), vine = show.kind() == ShowEntity.Kind.VINE;
        ZoanShot shot = new ZoanShot("forest_root").play("bouge", age, 1);
        Vec3 look = owner.getViewVector(partialTick), right = Vec3.directionFromRotation(0, owner.getViewYRot(partialTick) + 90);
        Vec3 aim = target.getPosition(partialTick).add(0, target.getBbHeight() / 2, 0).subtract(owner.getPosition(partialTick));
        for (int s = 0; s < (vine ? 1 : 2); s++) {
            int side = vine || s == 1 ? 1 : -1;
            Vec3 hand = new Vec3(0, owner.getEyeHeight() - (eyes ? 0.62 : 0.55), 0).add(look.scale(eyes ? 0.75 : 0.5)).add(right.scale(0.45 * side));
            // les racines ondulent autour de la cible ; la liane reste tendue
            Vec3 end = vine ? aim : aim.add(right.scale(Mth.sin(age * 0.9F + s * 3) * 0.35)).add(0, Mth.cos(age * 0.7F + s) * 0.2, 0);
            end = hand.lerp(end, Mth.clamp(age / 4, 0.05F, 1) * left);
            Vec3 way = end.subtract(hand);
            double length = way.length();
            if (length < 0.3) continue;
            int links = Mth.clamp((int) Math.ceil(length / 1.05), 1, 28);
            double sway = vine ? 0.12 : 0.42;
            for (int n = 0; n < 2 * links; n++) {
                shot.pass(1 + n / links);
                shot.span(pose, bend(hand, way, right, n % links / (double) links, age, s, sway), bend(hand, way, right, (n % links + 1) / (double) links, age, s, sway), vine ? 0.75F : eyes ? 0.62F : 0.78F, buffers, light, vine ? "liane" : "troncon");
            }
            shot.pass(0);
            Vec3 last = end.subtract(bend(hand, way, right, 1 - 0.5 / links, age, s, sway));
            for (int k = 0; k < 2; k++) {
                pose.pushPose();
                Vec3 at = k == 0 ? end : hand, to = k == 0 ? last : way;
                pose.translate(at.x, at.y, at.z);
                ZoanShot.face(pose, ZoanShot.yaw(to.x, to.z), (float) (Mth.atan2(-to.y, to.horizontalDistance()) * Mth.RAD_TO_DEG));
                if (k == 0) shot.draw(pose, vine ? 0.8F : 0.95F, buffers, light, vine ? "crochet" : "griffe");
                else shot.draw(pose, (vine ? 0.4F : 0.62F) * (eyes ? 0.7F : 1), buffers, light, "gaine");
                pose.popPose();
            }
        }
    }

    private static Vec3 bend(Vec3 from, Vec3 way, Vec3 right, double t, float age, int side, double sway) {
        double wave = Math.sin(Math.PI * t) * sway;
        return from.add(way.scale(t)).add(right.scale(Math.sin(t * 9 - age * 0.55 + side * 2) * wave)).add(0, Math.cos(t * 8 - age * 0.45 + side) * wave, 0);
    }

    @Override
    @SuppressWarnings("deprecation")
    public ResourceLocation getTextureLocation(ShowEntity show) { return TextureAtlas.LOCATION_BLOCKS; }
}
