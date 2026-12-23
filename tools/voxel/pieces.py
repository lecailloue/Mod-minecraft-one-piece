"""Modeles de metal du fruit de Kidd : ferraille volante, pistolets, bras geant, taureau, aimant et couronne magnetique.

Memes matieres et memes pieces que le Titan et le Canon (dossier kit/, fourni avec eux). 16 unites = 1 bloc, l'avant est -Z, la droite +X.
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit"))
from kit import *
AV = ry(180)                                                              # repere dont Z regarde devant (-Z)
def courbe(P, n=24):
    P = np.array(P, float); Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); D = []
    for i in range(1, len(Q)-2):
        for t in np.linspace(0, 1, n, endpoint=False): a, b, c, d = Q[i-1:i+3]; D.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(D+[P[-1]])
class P(K):
    ECLAIR, ONDE, ETINCELLE = "bolt", "ring", "spark"
    def hexa(s, n, bone, c, F, ap=1.6, h=1.2, mat='plate', rondelle='bronze', a=0., **p):
        """tete de boulon a six pans, posee en c ; F : repere dont Z est la normale sortante"""
        c = np.array(c, float); z = F[:, 2]; L = 2*ap*math.tan(math.pi/6); e = 0.
        if rondelle:
            e = .36*ap**.5
            for i in range(2): s.box(f'{n}_rondelle{i+1}', bone, (ap*2.28, ap*2.28, e*(1-.12*i)), c+z*e*(1-.12*i)/2, F@rz(a+45*i), rondelle, 'nsewu' if 0 else 'nsewud', 4, lt=.2)
        for i in range(3): s.box(f'{n}_pan{i+1}', bone, (L, 2*ap, h-.04*i), c+z*(e+(h-.04*i)/2), F@rz(a+60*i), mat, 'nsewud', 4, lt=p.get('lt', .35))
        s.box(f'{n}_bout', bone, (ap*1.05, ap*1.05, .3), c+z*(e+h+.1), F@rz(a+30), 'mid', 'nsewud', 4, lt=.8)
    def boulons(s, n, b, f, uvs, ap=1.3, h=1., **p):
        """vrais boulons sur la face f d'une plaque, en fractions (u, v) de la face"""
        for i, (u, v) in enumerate(uvs): q, R = s.on(b, f, u, v); s.hexa(f'{n}_{i+1}' if 'right' not in n else n.replace('right', f'{i+1}_right'), b.bone, q, R@rx(-90), ap, h, a=17*i, **p)
    def bague(s, n, bone, c, F, N, ap, w, h, mat, a0=0., gap=0., dz=.05, only=None, **p):
        """anneau de N barreaux autour de l'axe Z du repere F"""
        c = np.array(c, float); L = 2*ap*math.tan(math.pi/N)-gap; out = []
        for i in range(N):
            if only is None or i in only: R = F@rz(a0+360/N*i); out.append(s.box(f'{n}_{i+1}', bone, (L, w, h-2*dz*(i%2)), c+R@np.array([0, ap-w/2, 0]), R, mat, 'nsewud', 4, **p))
        return out
    def galette(s, n, bone, c, F, N, ap, h, mat, a0=0., **p):
        """polygone plein autour de l'axe Z du repere F"""
        L = 2*ap*math.tan(math.pi/N)
        for i in range(N//2): s.box(f'{n}_{i+1}', bone, (L, 2*ap, h-.03*i), c, F@rz(a0+360/N*i), mat, 'nsewud', 4, **p)
    def effile(s, n, bone, pts, r0, r1, mat, step=1.7, **p):
        """tube qui s'amincit le long d'une courbe (corne)"""
        D = courbe(pts); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(D, axis=0), axis=1))]; N = max(2, int(round(L[-1]/step))); I = np.stack([np.interp(np.linspace(0, L[-1], N+1), L, D[:, k]) for k in range(3)], 1)
        for i in range(N):
            v = I[i+1]-I[i]; l = np.linalg.norm(v); R = frame_zy(v, (0, 1, 0) if abs(norm(v)[1]) < .9 else (0, 0, 1)); r = r0+(r1-r0)*(i+.5)/N
            for j in range(3): s.box(f'{n}_{i+1}{"abc"[j]}', bone, (r*1.1, r*1.86, l*1.16-.03*j), (I[i]+I[i+1])/2, R@rz(60*j), mat, 'nsewud', 4, lt=.15+.3*(i%2), **p)
        return I
    def eclair(s, n, parent, pts, t=.5, bone=True, lv=7.2):
        """arc electrique violet en ligne brisee"""
        pts = np.array(pts, float); b = n if bone else parent
        if bone: s.bone(n, parent, pts.mean(0))
        for k, (a, c) in enumerate(zip(pts, pts[1:])): s.bar(f'{n}_{k+1}', b, a, c, t, t, s.ECLAIR, ext=t*.6, up=(.13, 1, .21), lv=lv, edge=.6)
    def onde(s, n, parent, c, F, rad=2.6, N=20, den=12):
        """fin anneau d'onde (axe Z de F), agrandi par l'animation"""
        s.bone(n, parent, c)
        for j in range(N): R = F@rz(360/N*j); s.box(f'{n}_{j+1}', n, (2*rad*math.tan(math.pi/N)*(1.02 if j%5 != 4 else .6), .16+.07*(j%2), .13+.05*(j%3)), np.array(c, float)+R@np.array([0, rad, 0]), R, s.ONDE, 'nsewud', den, lv=6.8 if j%3 else 5.2, edge=.6)
    def etoile(s, n, parent, c, seedn, count=16, r0=1., l=(.5, 1.4), flat=(1, 1, 1), t=.17, warm=3):
        """gerbe d'eclats, agrandie par l'animation"""
        s.bone(n, parent, c); r = RS(seedn)
        for j in range(count): v = norm(r.normal(size=3)*np.array(flat)); L = r.uniform(*l); s.box(f'{n}_{j+1}', n, (t, t, L), np.array(c, float)+v*(r0+L/2), frame_zy(v, (.1, 1, .2)), s.ETINCELLE if warm and j%warm == 0 else s.ONDE, 'nsewud', 8, lv=r.uniform(0, 2) if warm and j%warm == 0 else 7)
# ===================================================================== ferraille volante : huit pieces, une par os
def ferraille():
    M = P(); B = M.bone
    for n in ('boulon', 'ecrou', 'engrenage', 'cle', 'scie', 'vis', 'ressort', 'plaque'): B(n, None, (0, 0, 0))
    b = 'boulon'; M.disc('tige', b, 8, 1.8, -6.6, 3.2, 'mid', dk=.4)
    for k in range(6): M.disc(f'filet{k+1}', b, 8, 2.35, -6.2+1.36*k, -5.55+1.36*k, 'plate', a0=11*k, lt=.1)
    M.disc('pointe', b, 8, 1.3, -7.5, -6.5, 'plate', lt=.4); M.disc('rondelle', b, 8, 4.4, 2.3, 3.2, 'bronze', a0=22.5, lt=.2); M.poly('lueur', b, 8, 2.75, .5, 1.5, 2.3, 'vio', lv=6.4)
    M.disc('tete', b, 6, 3.7, 3.2, 6.2, 'plate', lt=.3); M.disc('tete_bord', b, 6, 3.2, 6.1, 6.7, 'plate', lt=.6); M.disc('tete_creux', b, 8, 1.5, 6.6, 6.9, 'mid', dk=.5)
    b = 'ecrou'; M.poly('pan', b, 6, 4.9, 2.4, -2., 2., 'plate', lt=.25, dz=.06); M.poly('bord_av', b, 6, 4.4, 1.9, -2.6, -1.9, 'plate', lt=.5); M.poly('bord_ar', b, 6, 4.4, 1.9, 1.9, 2.6, 'plate', lt=.1); M.poly('fond', b, 8, 2.9, .45, -1.9, 1.9, 'vio', lv=4.6)
    for k in range(3): M.poly(f'pas{k+1}', b, 8, 2.6, .5, -2.1+1.6*k, -1.3+1.6*k, 'mid', a0=15*k)
    b = 'engrenage'; F = ry(90); M.gear('roue', b, (0, 0, 0), F, 5.4, 2., 11, 'plate'); M.bague('jante', b, (0, 0, 0), F, 8, 4., .8, 2.7, 'bronze', lt=.2); M.hexa('axe_a', b, (.9, 0, 0), F, 1.6, 1.1); M.hexa('axe_b', b, (-.9, 0, 0), ry(-90), 1.6, 1.1)
    b = 'cle'; M.r('manche', b, (-1.7, 1.7), (-1.15, 1.15), (-4.4, 5), 'plate', lt=.3); M.r('creux_a', b, (-.8, .8), (-1.3, 1.3), (-3., 3.6), 'mid'); M.r('filet_lueur', b, (-.35, .35), (-1.42, 1.42), (-2.4, 3.), 'vio', lv=5.8)
    M.r('machoire', b, (-3.1, 3.1), (-1.45, 1.45), (-6.8, -4.2), 'plate', lt=.4)
    for s_ in (-1, 1): M.c(f'joue{s_}', b, (2.45*s_, 0, -8.3), (2.1, 2.8, 4.2), 'plate', e=(0, 9*s_, 0), lt=.3); M.c(f'bec{s_}', b, (1.95*s_, 0, -10.2), (1.5, 2.2, 1.5), 'plate', e=(0, 32*s_, 0), lt=.5)
    M.bague('oeil', b, (0, 0, 7.4), rx(-90), 8, 3.7, 1.7, 2.7, 'plate', lt=.3); M.bague('oeil_int', b, (0, 0, 7.4), rx(-90), 6, 2.2, .5, 1.7, 'mid')
    b = 'scie'; F = ry(90); M.galette('disque', b, (0, 0, 0), F, 12, 5.3, .8, 'plate')
    for k in range(14): R = F@rz(360/14*k); M.box(f'dent{k+1}', b, (1.5, 2.3, .62), R@np.array([.2, 5.7, 0]), R@rz(28), 'plate', 'nsewud', 4, lt=.5)
    for k in range(4): R = F@rz(90*k+20); M.box(f'fente{k+1}', b, (.6, 2.2, .92), R@np.array([0, 3.9, 0]), R@rz(18), 'void', 'nsewud', 4)
    M.bague('cercle', b, (0, 0, 0), F, 8, 2.9, .5, 1.15, 'vio', lv=5.6); M.galette('moyeu', b, (0, 0, 0), F, 8, 2.2, 1.6, 'bronze'); M.hexa('ecrou_a', b, (.7, 0, 0), F, 1.15, .9, rondelle=None); M.hexa('ecrou_b', b, (-.7, 0, 0), ry(-90), 1.15, .9, rondelle=None)
    b = 'vis'; C = ((2.1, -1.4, 4.2), (1.7, -3.4, -1.3), (1.3, -5.2, -3.3), (.85, -6.8, -5.1), (.45, -8.2, -6.7))
    for k, (ap, z0, z1) in enumerate(C): M.disc(f'cone{k+1}', b, 6, ap, z0, z1, 'mid', a0=14*k, lt=.5+.1*k)
    for k in range(26): z = 3.7-.43*k; ap = np.interp(z, [-8.2, -5, -1.4, 4.2], [.5, 1.35, 2.1, 2.15]); R = rz(46*k); M.box(f'spire{k+1}', b, (1.9*ap/2.1+.35, .75, .6), R@np.array([0, ap+.25, z]), R@ry(8), 'plate', 'nsewud', 4, lt=.4)
    M.disc('tete_vis', b, 8, 3.9, 4., 5.3, 'plate', lt=.3); M.disc('tete_vis_haut', b, 8, 3., 5.2, 5.9, 'plate', a0=22.5, lt=.5); M.r('croix_a', b, (-2.2, 2.2), (-.45, .45), (5.6, 6.05), 'vio', lv=5.4); M.r('croix_b', b, (-.45, .45), (-2.2, 2.2), (5.6, 6.1), 'vio', lv=5.4)
    b = 'ressort'; q = lambda k: np.array([2.9*math.cos(k*math.pi/5), 2.9*math.sin(k*math.pi/5), -6.4+.36*k])
    for k in range(36): M.bar(f'tour{k+1}', b, q(k), q(k+1), 1.1, 1.1, 'copper', up=(0, 0, 1), ext=.35, k=k//2)
    M.poly('butee_av', b, 8, 3.6, 1.2, -7.4, -6.2, 'mid', lt=.4); M.poly('butee_ar', b, 8, 3.6, 1.2, 6.2, 7.4, 'mid', lt=.4)
    b = 'plaque'; a = M.c('tole', b, (0, 0, 0), (8.6, 1.2, 9.4), 'plate', lt=.1); M.boulons('tole_boulon', a, 'u', ((.17, .17), (.83, .8), (.17, .83)), 1.05, .8); a = M.c('tole_pli', b, (5., .95, -.8), (3.2, 1.1, 6.4), 'plate', e=(0, 0, 40), lt=.4); M.c('tole_coin', b, (2.6, .1, -5.6), (3.4, 1.1, 2.6), 'plate', e=(18, 24, 0), dk=.2); M.r('nervure_a', b, (-3.6, -2.2), (-1.5, -.5), (-4.4, 4.4), 'mid'); M.r('nervure_b', b, (1.6, 3.), (-1.5, -.5), (-4., 4.2), 'mid'); M.r('fente_plaque', b, (-.7, .7), (-.85, .85), (-2.8, 3.), 'vio', lv=5.2)
    for n, pts in (('boulon', ((4.2, 2, 2), (5.2, .4, 0), (3.6, -1, -1.6), (4.6, -2, -3.6), (2.4, -1.4, -5.4))), ('ecrou', ((-4.8, 2, 2), (-6.2, .5, .8), (-5.2, -1, -.8), (-6., -2.6, -2.2))), ('engrenage', ((2, 5, 3), (3.4, 6.6, .8), (2.2, 5.6, -1), (3., 5.4, -3.4))), ('cle', ((1.6, 1, 4), (2.8, 1.8, 1.8), (1.4, 1.2, 0), (2.8, 1.9, -2.4), (1.6, 1.2, -4.4))), ('scie', ((1, 4.4, -3), (2.2, 5.8, -1), (1., 5., .8), (2.2, 4.6, 3.2))), ('vis', ((-2.4, 1.6, 3), (-3.8, .6, 1), (-2.4, -.4, -.8), (-3., -1., -3), (-1.4, -.4, -5))), ('ressort', ((0, 0, -6), (.9, .7, -3.4), (-.8, -.4, -.6), (.8, -.5, 2.4), (0, 0, 6))), ('plaque', ((-4.8, .8, 3), (-6., 1.8, 1), (-4.9, 1., -.8), (-5.8, 1.6, -3)))): M.eclair(f'arc_{n}', n, pts, .42)
    return M
# ===================================================================== Punk Pistols : deux canons de ferraille aux epaules
GO = np.array([15., 23.5, -3.])
def pistolets():
    M = P(); B = M.bone; B('pistolets', None, (0, 0, 0)); M.bone2('arme_right', 'pistolets', GO); M.bone2('tube_right', 'arme_right', GO+[0, 0, -4]); M.bone2('roue_right', 'arme_right', GO+[-5.7, -.6, 2.6]); M.bone2('tremie_right', 'arme_right', GO+[0, 5, 2]); M.bone2('bande_right', 'arme_right', GO+[0, -4.6, 3])
    i0 = len(M.boxes); A, U = 'arme_right', 'tube_right'; x, y, z = GO; XY = (x, y); r = lambda n, b, X, Y, Z, mat, **k: M.r(n, b, (x+X[0], x+X[1]), (y+Y[0], y+Y[1]), (z+Z[0], z+Z[1]), mat, **k); c = lambda n, b, q, sz, mat, **k: M.c(n, b, GO+np.array(q, float), sz, mat, **k)
    # canon : ame sombre, quatre rails, trois bobines de cuivre, bouche rivetee
    M.disc('ame_right', U, 8, 2.8, z-17, z-3, 'dark', XY, lt=.4)
    for k in range(4): v = rz(45+90*k)@np.array([0, 3.35, 0]); c(f'rail{k+1}_right', U, (v[0], v[1], -10), (1.7, 1.7, 12.6), 'mid', e=(0, 0, 45+90*k), lt=.3)
    for k in range(3): M.poly(f'bobine{k+1}_right', U, 8, 4.7, 1.7, z-15.2+3.5*k, z-13.4+3.5*k, 'copper', XY, 22.5*k, k=k)
    m = M.poly('bouche_right', U, 8, 5.5, 2.5, z-20, z-16.8, 'plate', XY, lt=.35, dz=.1); M.poly('bouche_col_right', U, 8, 4.9, 1.6, z-17, z-15.9, 'bronze', XY, 22.5); M.poly('bouche_lueur_right', U, 8, 3.1, .7, z-19.7, z-15, 'vio', XY, lv=3.6, edge=2.4); M.disc('bouche_fond_right', U, 8, 2.6, z-16.2, z-15.6, 'vio', XY, lv=6.6)
    for k in range(0, 8, 2): M.boulons(f'bouche_boulon{k}_right', m[k], 'u', ((.5, .5),), .85, .7, rondelle=None)
    # culasse : caisson sombre, plaques boulonnees, grille violette
    r('caisson_right', A, (-4.4, 4.4), (-4.4, 3.6), (-4.4, 8.4), 'dark', lt=.2); a = r('flanc_right', A, (4., 6.), (-4.8, 3.8), (-3.6, 7.4), 'plate', lt=.15); M.boulons('flanc_boulon_right', a, 'e', ((.12, .17), (.88, .17), (.12, .83), (.88, .83)), .95, .7); r('grille_cadre_right', A, (5.6, 6.5), (-2.5, 1.7), (-1.6, 5.2), 'mid', lt=.2); r('grille_right', A, (6.3, 6.8), (-1.9, 1.1), (-.9, 4.5), 'vent')
    a = c('capot_av_right', A, (0, 3.9, -3.2), (8.8, 1.7, 4.6), 'plate', e=(-16, 0, 0), lt=.4); M.riv('capot_rivet_right', a, ((.14, .5), (.86, .5)), 'u', .9, .5); a = r('dos_right', A, (-4.8, 4.8), (-4.8, 4), (8, 10), 'plate', dk=.1); M.riv('dos_rivet_right', a, ((.1, .14), (.9, .14), (.1, .86), (.9, .86)), 's', .9, .5); r('ventre_right', A, (-4, 4.6), (-5.8, -4), (-3, 7), 'plate', dk=.3); r('flanc_int_right', A, (-5.4, -4.2), (-4.6, 3.4), (-3.4, 7.2), 'mid', dk=.1)
    for k, u in enumerate((-2.3, 2.3)): M.tube(f'echappement{k+1}_right', A, [GO+[u, -.6, 9.6], GO+[u, .4, 12.2], GO+[u, 3.2, 14.2]], 1.45, 'copper', 1.3); M.bague(f'echappement{k+1}_bague_right', A, GO+[u, 3.6, 14.4], rx(-55), 6, 2.05, .9, 1.2, 'mid', lt=.4)
    M.gear('roue_dent_right', 'roue_right', GO+[-6.3, -.6, 2.6], ry(90), 3.9, 1.5, 9, 'plate'); M.hexa('roue_axe_right', 'roue_right', GO+[-6.9, -.6, 2.6], ry(-90), 1.1, .9, rondelle=None)
    # tremie : cadre de bronze plein de boulons et d'ecrous
    T = 'tremie_right'; r('tremie_fond_right', T, (-3.6, 3.6), (3.4, 5), (-1.4, 6.4), 'dark', lt=.4)
    for k, (X, Z, sx, sz, e) in enumerate(((4.3, 2.5, 1.1, 9.2, (0, 0, -16)), (-4.3, 2.5, 1.1, 9.2, (0, 0, 16)), (0, -2.4, 8, 1.1, (-16, 0, 0)), (0, 7.4, 8, 1.1, (16, 0, 0)))): c(f'tremie_bas{k+1}_right', T, (X, 5.2, Z), (sx, 2.4, sz), 'bronze', e=e, lt=.2); c(f'tremie_haut{k+1}_right', T, (X*1.17, 8., 2.5+(Z-2.5)*1.17), (sx*1.1, 1.3, sz*1.16) if sx < 2 else (sx*1.24, 1.3, sz*1.1), 'bronze', e=e, lt=.5)
    for k, (X, Z) in enumerate(((4.6, -2.7), (-4.6, -2.7), (4.6, 7.7), (-4.6, 7.7))): c(f'tremie_coin{k+1}_right', T, (X, 6.4, Z), (1.5, 5, 1.5), 'mid', e=(16 if Z > 0 else -16, 0, -14 if X > 0 else 14), lt=.3)
    rg = RS(4)
    for k in range(9): q = GO+[rg.uniform(-2.6, 2.6), 6.4+.42*k, 2.5+rg.uniform(-3.6, 3.6)]; F = fromE(rg.uniform(-70, 70, 3)); M.hexa(f'vrac{k+1}_right', T, q, F, 1.25, 1.3, rondelle=None, mat=('plate', 'bronze', 'plate')[k%3]); M.box(f'vrac{k+1}_tige_right', T, (1.1, 1.1, 3.4), q-F[:, 2]*1.5, F@rz(20), 'mid', 'nsewud', 4, lt=.3)
    M.chain('bande_chaine_right', 'bande_right', [GO+[0, -4.6, 3], GO+[.8, -8, 4.4], GO+[.2, -11.6, 4]], 2.6, 1.9, .62); M.bague('bande_ecrou_right', 'bande_right', GO+[.2, -13.6, 4], ry(28), 6, 2.4, 1.1, 1.9, 'plate', lt=.3)
    q, R = M.on(a, 'u', .5, .5); M.spike('pic_right', A, GO+[0, 3.9, 8.8], np.eye(3), 3.4, 4.6)
    M.mirror(i0)
    for d, s_ in (('right', 1), ('left', -1)):
        g = lambda q: (GO+np.array(q, float))*[s_, 1, 1]
        M.eclair(f'arc_a_{d}', f'tube_{d}', [g(q) for q in ((2, 5.4, -4), (3.4, 7, -6), (1.6, 6, -8.4), (3, 7.2, -10.8), (1.2, 5.8, -13.4), (2.2, 5.6, -16.6))], .5); M.eclair(f'arc_b_{d}', f'tube_{d}', [g(q) for q in ((-3.4, -4.4, -3.4), (-5.2, -5.4, -6), (-3.8, -5.2, -8), (-5, -4.8, -11), (-3.6, -4.6, -14))], .5)
        M.etoile(f'feu_{d}', f'tube_{d}', g((0, 0, -20.4)), 7+s_, 18, .5, (.5, 1.7), (1, 1, .55), .22, 3); M.box(f'feu_coeur_{d}', f'feu_{d}', (1.2, 1.2, 1.6), g((0, 0, -20.9)), rz(45), 'beam', 'nsewud', 4, lv=8, edge=0)
    return M
# ===================================================================== Punk Gibson : le bras geant (origine : l'epaule droite)
def gibson():
    M = P(); B = M.bone; r, c = M.r, M.c
    B('gibson', None, (0, 0, 0)); B('epaule', 'gibson', (0, 0, 0)); B('roue_epaule', 'epaule', (10.6, 1.2, 0)); B('bras', 'gibson', (0, 0, -3)); B('coude', 'gibson', (0, 0, -16.5)); B('roue_coude', 'coude', (0, 0, -16.5)); B('avant_bras', 'gibson', (0, 0, -20)); B('roue_bras', 'avant_bras', (12.4, 1, -24)); B('poing', 'gibson', (0, 0, -42)); B('doigts', 'poing', (0, 3, -60)); B('pouce', 'poing', (-12, -5, -52))
    rg = RS(11); I3 = np.eye(3)
    # ---------------------------------------------------------------- epaule : epauliere en trois plaques, pics, engrenage
    E = 'epaule'; M.disc('rotule', E, 8, 5.6, -5.4, 6, 'dark', lt=.2); r('rotule_cote', E, (3, 9.4), (-4.4, 5), (-4.8, 4.8), 'dark', lt=.5)
    T = c('epauliere_haut', E, (2., 8., 0), (14.6, 2.8, 14.4), 'plate', e=(0, 0, -11), lt=.35); M.boulons('epauliere_boulon', T, 'u', ((.10, .12), (.10, .88), (.90, .12), (.90, .88)), 1.25, .9)
    for s_, n in ((-1, 'av'), (1, 'ar')): a = c(f'epauliere_{n}', E, (2., 5.2, 8.6*s_), (14.6, 7., 2.6), 'plate', e=(-26*s_, 0, -11), lt=.05); M.riv(f'epauliere_{n}_rivet', a, ((.1, .3), (.9, .3), (.5, .75)), 'n' if s_ < 0 else 's')
    a = c('epauliere_ext', E, (9.7, 3.4, 0), (2.6, 9.4, 15.4), 'plate', e=(0, 0, 9)); M.riv('epauliere_ext_rivet', a, ((.1, .14), (.9, .14)), 'e')
    for k, (u, v, w, h) in enumerate(((.30, .3, 4.4, 6.6), (.66, .5, 4.8, 7.6), (.34, .74, 4.2, 6))): q, R = M.on(T, 'u', u, v); M.spike(f'pic_epaule{k+1}', E, q, R, w, h)
    M.gear('engrenage_epaule', 'roue_epaule', (11.6, 1.2, 0), ry(-90), 4.6, 1.7, 10, 'mid'); M.hexa('engrenage_epaule_axe', 'roue_epaule', (12.4, 1.2, 0), ry(90), 1.4, 1.1)
    c('attache_dos', E, (-1, 1, 6.6), (9, 8, 2.4), 'mid', dk=.1); M.tube('gaine_epaule', E, [(-4, 5, 6), (-6.6, 3, 3), (-7, -1.4, -1), (-6, -4, -6)], 1.5, 'hose', 1.45)
    # ---------------------------------------------------------------- bras : noyau, plaques, verins
    A = 'bras'; M.disc('humerus', A, 8, 4.7, -16, -3.6, 'dark', lt=.3)
    for k in (0, 1, 2, 7): b = M.poly(f'bras_plaque{k}', A, 8, 6.7+.4*(k%2), 1.9, -13.6, -5.4, ('plate', 'mid')[k == 1], only=[k], lt=rg.uniform(-.1, .3), gap=.3)[0]; k in (0, 2) and M.boulons(f'bras_boulon{k}', b, 'u', ((.5, .24), (.5, .76)), 1., .8)
    for k, a in enumerate((118, 180, 242)): v = rz(a)@np.array([0, 5.7, 0]); r(f'verin{k+1}', A, (v[0]-1., v[0]+1.), (v[1]-1., v[1]+1.), (-15, -4), 'bronze' if k == 1 else 'mid', lt=.3); r(f'verin{k+1}_bague', A, (v[0]-1.5, v[0]+1.5), (v[1]-1.5, v[1]+1.5), (-8.4, -5), 'dark', lt=.8)
    M.poly('bras_collier', A, 8, 6.9, 2.2, -16, -14.2, 'bronze', lt=.2)
    # ---------------------------------------------------------------- coude : gros engrenages de chaque cote
    C = 'coude'; r('coude_noyau', C, (-5, 5), (-4.6, 4.6), (-21, -12.6), 'dark', lt=.4); M.galette('coude_axe', C, (0, 0, -16.5), ry(90), 8, 4.7, 11.6, 'mid', dk=.3)
    for s_ in (1, -1): F = ry(-90*s_); M.gear(f'coude_roue{s_}', 'roue_coude', (6.9*s_, 0, -16.5), F, 5.2, 1.8, 12, 'plate'); M.hexa(f'coude_boulon{s_}', 'roue_coude', (7.9*s_, 0, -16.5), ry(90*s_), 1.8, 1.4)
    # ---------------------------------------------------------------- avant-bras : manche evase, plaques boulonnees, hublots, propulseurs
    V = 'avant_bras'; M.disc('radius', V, 8, 6.8, -41, -19.4, 'dark', lt=.3)
    def manche(n, ap, w, a0, a1, mats, skip=(), bol=()):
        for i in range(8):
            if i in skip: continue
            q = rg.uniform(0, .5); b = M.poly(f'{n}{i}', V, 8, ap+q, w+q, -a1+rg.uniform(0, .4), -a0-rg.uniform(0, .4), mats[rg.randint(len(mats))], only=[i], gap=.4, lt=rg.uniform(-.15, .35))[0]
            if i in bol: M.boulons(f'{n}{i}_boulon', b, 'u', ((.24, .22), (.76, .78)) if a1-a0 > 9 else ((.5, .5),), 1.15, .9)
            elif b.mat != 'dark': M.riv(f'{n}{i}_rivet', b, ((.2, .5), (.8, .5)), 'u', .9, .5)
    manche('manche_ar', 8.6, 2.2, 20, 28, ('plate', 'mid', 'plate'), bol=(1, 7)); M.poly('manche_bague', V, 8, 9.8, 2.4, -29.6, -27.6, 'bronze', lt=.25); manche('manche_av', 11., 2.8, 29.4, 40, ('plate',), skip=(2, 6), bol=(1, 3, 5, 7)); M.poly('manche_bout', V, 8, 11.6, 3.2, -42.2, -39.6, 'plate', lt=.4); M.poly('manche_lueur', V, 8, 8.2, .9, -42.4, -40, 'vio', lv=4.2, edge=1.8)
    for s_ in (1, -1): X = lambda a, b: (a*s_, b*s_); r(f'hublot_cadre{s_}', V, X(8, 10.6), (-4.2, 4.2), (-39.4, -29.8), 'dark', lt=.6); r(f'hublot{s_}', V, X(10.3, 10.9), (-2.8, 2.8), (-38.4, -31), 'vent'); r(f'hublot_haut{s_}', V, X(8.6, 11.8), (3, 4.8), (-39.6, -29.8), 'bronze', lt=.2); r(f'hublot_bas{s_}', V, X(8.6, 11.6), (-4.8, -3), (-39.6, -29.8), 'bronze', dk=.1)
    for s_ in (1, -1): # propulseurs du dos de l'avant-bras
        q = np.array([5.2*s_, 10.6, -25.4]); F = rx(-8); M.bague(f'propulseur{s_}', V, q, F, 8, 3.2, 1., 8.4, 'mid', lt=.2); M.bague(f'propulseur_av{s_}', V, q+[0, .4, -4.4], F, 8, 3.6, 1.6, 2., 'plate', lt=.3); M.bague(f'propulseur_ar{s_}', V, q+[0, -.6, 4.4], F, 8, 4., 1.3, 1.8, 'bronze', lt=.3); M.galette(f'propulseur_feu{s_}', V, q+[0, -.3, 2.6], F, 8, 2.4, 1., 'vio', lv=5.4, edge=1.6)
        n = f'flamme_{"right" if s_ > 0 else "left"}'; B(n, V, q+[0, -.7, 5.2]); z0 = q+np.array([0, -.7, 5.2])
        for k, (w, l, lv, a) in enumerate(((3.4, 3.2, 6.4, 0), (2.5, 5.4, 7.2, 45), (1.4, 7.4, 8, 20))): M.box(f'{n}_{k+1}', n, (w, w, l), z0+F@np.array([0, 0, l/2]), F@rz(a), 'beam', 'nsewud', 3, lv=lv, edge=.3)
    for k, z in enumerate((-37.6, -33.4)): M.spike(f'pic_bras{k+1}', V, (0, 11.1, z), I3, 4.2-.3*k, 6.4-.9*k)
    for s_ in (1, -1): M.tube(f'gaine_bras{s_}', V, [(5.6*s_, -5.4, -19), (8.2*s_, -8, -22), (8.8*s_, -9, -27), (8.2*s_, -8.4, -32)], 1.6, 'hose', 1.45); c(f'gaine_bague{s_}', V, (8.8*s_, -9., -26.4), (4.2, 4.2, 1.6), 'copper', dk=.3)
    M.gear('roue_bras_dent', 'roue_bras', (10.4, 1, -24), ry(-90), 3.9, 1.6, 9, 'plate'); M.hexa('roue_bras_axe', 'roue_bras', (11.1, 1, -24), ry(90), 1.1, .9, rondelle=None)
    # ---------------------------------------------------------------- poing : boulons geants sur les phalanges
    G = 'poing'; M.disc('poignet', G, 8, 6.2, -48, -40, 'dark', lt=.5)
    for k in range(2): M.poly(f'poignet_bobine{k+1}', G, 8, 7.8, 1.9, -44.6-1.9*k, -43-1.9*k, 'copper', a0=22.5*k, k=k)
    c('paume', G, (0, -.8, -54), (22.4, 17.6, 16), 'dark'); a = c('poing_ar', G, (0, .8, -46.8), (23.4, 15.4, 2.6), 'plate', e=(5, 0, 0), dk=.1); M.boulons('poing_ar_boulon', a, 's', ((.1, .16), (.9, .16), (.1, .84), (.9, .84)), 1.2, .9)
    D_ = c('dos_main', G, (0, 9.6, -53.4), (25.6, 3.4, 15.8), 'plate', e=(3, 0, 0), lt=.35); M.boulons('dos_main_boulon', D_, 'u', ((.09, .14), (.91, .14), (.09, .86), (.91, .86)), 1.4, 1.); r('dos_grille_cadre', G, (-5.4, 5.4), (10.6, 12.), (-57.6, -50.6), 'mid', lt=.4); r('dos_lueur', G, (-4.2, 4.2), (11.6, 12.3), (-56.6, -51.6), 'vio', lv=5.4, edge=1.6)
    for k in range(3): r(f'dos_barre{k+1}', G, (-3.4+2.6*k, -1.8+2.6*k), (11.8, 12.9), (-57., -51.2), 'plate', lt=.5)
    a = c('main_ext', G, (13., .8, -53.6), (3.2, 16.4, 16.4), 'plate', e=(0, 0, 3), lt=.05); M.boulons('main_ext_boulon', a, 'e', ((.13, .14), (.87, .14), (.13, .86), (.87, .86)), 1.3, 1.); M.gear('main_roue', G, (15.6, .4, -53.6), ry(-90), 3.6, 1.4, 9, 'bronze')
    a = c('main_int', G, (-12.8, 2.4, -52.6), (3.2, 12.4, 14.6), 'plate', e=(0, 0, -4), dk=.1); M.riv('main_int_rivet', a, ((.1, .15), (.9, .15), (.9, .85)), 'w'); c('dessous', G, (0, -9.6, -52), (20.4, 2.6, 11), 'mid', dk=.4)
    for k, (u, v) in enumerate(((.27, .72), (.73, .72))): q, R = M.on(D_, 'u', u, v); M.spike(f'pic_main{k+1}', G, q, R, 4.4, 6.2)
    N = 'doigts'; c('doigts_fond', N, (0, -1.6, -60.6), (22.6, 14.6, 6), 'dark', dk=.3)
    for j, x in enumerate((-9.3, -3.1, 3.1, 9.3)):
        o = (.0, .7, .5, -.4)[j]; w = 5.8; q = lambda y, z: np.array([x, y, z-o])
        a = c(f'phalange{j+1}_a', N, q(5.4, -63.4), (w, 6.6, 6.4), 'plate', e=(-22, 0, 0), lt=.35); p_, R = M.on(a, 'n', .5, .46); M.hexa(f'phalange{j+1}_boulon', N, p_, R@rx(-90), 2.35, 2.1, a=30*(j%2), lt=.45)
        a = c(f'phalange{j+1}_b', N, q(-1.4, -64.6), (w, 7.2, 5.4), 'plate', e=(3, 0, 0)); M.riv(f'phalange{j+1}_b_rivet', a, ((.2, .22), (.8, .78)), 'n', .85, .45); a = c(f'phalange{j+1}_c', N, q(-7.4, -61.8), (w-.1, 6., 6.8), 'plate', e=(38, 0, 0), dk=.3); M.riv(f'phalange{j+1}_c_rivet', a, ((.5, .5),), 'n', .85, .45); c(f'phalange{j+1}_d', N, q(-8.6, -55.4), (w-.3, 4.2, 7), 'mid', e=(-8, 0, 0), dk=.2)
    H = 'pouce'; c('pouce_base', H, (-13.8, -5, -53), (4.6, 7.4, 8.4), 'dark', lt=.5); a = c('pouce_a', H, (-15., -5., -58.6), (5., 6.8, 8.4), 'plate', e=(6, -10, -8), lt=.1); M.boulons('pouce_boulon', a, 'w', ((.5, .5),), 1.2, .9); c('pouce_joint', H, (-14.2, -7.4, -63.4), (4.2, 4.6, 4.6), 'dark'); a = c('pouce_b', H, (-11.2, -8., -67.4), (8.6, 5.4, 4.6), 'plate', e=(8, 24, -6), lt=.2); M.riv('pouce_b_rivet', a, ((.3, .5), (.75, .5)), 'n', .9, .45)
    # ---------------------------------------------------------------- effets : anneaux aimantes, arcs, impact
    for k in range(5): n = f'anneau_{k+1}'; B(n, 'gibson', (0, 0, -30)); M.poly(f'{n}_fer', n, 8, 7.4-.25*(k%2), 1.9, -31.4, -28.6, 'mid' if k%2 else 'plate', a0=11*k, lt=.2); M.poly(f'{n}_cuivre', n, 8, 8., 1., -30.6, -29.4, 'copper', a0=11*k+22.5, k=k); M.poly(f'{n}_lueur', n, 8, 5.5, .6, -31.1, -28.9, 'vio', a0=11*k, lv=6.2)
    for g in (1, 2):
        n = f'arc_{g}'; B(n, 'gibson', (0, 0, 0)); rr = RS(20+g)
        for j in range(3): a0 = 120*j+60*g; M.eclair(f'{n}_{j}', n, [np.array([(2.2+2.4*rr.rand())*math.cos(math.radians(a0+18*k)), (2.2+2.4*rr.rand())*math.sin(math.radians(a0+18*k)), -1.25*k]) for k in range(9)], .42, bone=False)
    M.etoile('eclat', 'poing', (0, 0, -69), 3, 26, 1.2, (.6, 2.2), (1, 1, .7), .2, 3); M.onde('choc', 'poing', (0, 0, -68), I3)
    for b in M.boxes:
        if b.mat == 'dark' and max(b.size) > 6: b.den = 3
    return M
# ===================================================================== Punk Corna Dio : le taureau mecanique (pattes au sol, y = 0)
def taureau():
    M = P(); B = M.bone; r, c = M.r, M.c; I3 = np.eye(3); rg = RS(31)
    B('taureau', None, (0, 0, 0)); B('corps', 'taureau', (0, 24, 2)); B('coeur', 'corps', (0, 23.5, -19.6)); B('cou', 'corps', (0, 31, -14)); B('tete', 'cou', (0, 33, -22)); B('machoire', 'tete', (0, 26, -26)); M.bone2('corne_right', 'tete', (6, 38, -27)); M.bone2('oreille_right', 'tete', (6.4, 36, -23.6))
    M.bone2('roue_av_right', 'corps', (13.8, 28, -9)); M.bone2('roue_ar_right', 'corps', (12.6, 28.4, 14)); M.bone2('cuisse_av_right', 'corps', (9, 21, -10)); M.bone2('jambe_av_right', 'cuisse_av_right', (9.4, 11.6, -10.4)); M.bone2('sabot_av_right', 'jambe_av_right', (9.4, 4.6, -10.6)); M.bone2('cuisse_ar_right', 'corps', (8.6, 23, 14)); M.bone2('jambe_ar_right', 'cuisse_ar_right', (9, 13.4, 17.4)); M.bone2('sabot_ar_right', 'jambe_ar_right', (9, 4.6, 15.4)); M.bone2('flamme_right', 'corps', (6.4, 45, 14.6)); M.bone2('naseau_right', 'tete', (2.4, 28.2, -41.6))
    B('queue_1', 'corps', (0, 34, 20)); B('queue_2', 'queue_1', (0, 29.6, 26.4))
    C = 'corps'; i0 = len(M.boxes); TW = lambda n: ''.join(n) if 'right' in n else n
    # ---------------------------------------------------------------- noyau sombre, en trois tambours
    r('poitrail_right', C, (0, 9.4), (16.4, 38.4), (-16.4, -2), 'dark'); r('ventre_right', C, (0, 7.8), (18, 35.4), (-2.6, 9), 'dark', lt=.2); r('croupe_right', C, (0, 9), (17.4, 36), (8.4, 20), 'dark'); r('bosse_right', C, (0, 6.6), (37.6, 42.4), (-15.4, -3.4), 'dark', lt=.4)
    for k in range(9): z = rg.uniform(-15, 18); y = rg.uniform(16.6, 22); r(f'bloc{k+1}_right', C, (7.4, 9.9), (y, y+rg.uniform(2, 3.6)), (z, z+rg.uniform(2.4, 4.2)), ('dark', 'mid')[k%2], lt=rg.uniform(0, .5))
    # epaule : grande plaque boulonnee et engrenage
    a = c('epaule_right', C, (11., 31.2, -9.2), (2.8, 13.6, 14.4), 'plate', e=(0, 0, 7), lt=.1); M.boulons('epaule_boulon_right', a, 'e', ((.11, .12), (.89, .12), (.11, .88), (.89, .88)), 1.25, 1.)
    a = c('epaule_haut_right', C, (7.4, 40.4, -9.2), (8.6, 2.8, 14.8), 'plate', e=(0, 0, -34), lt=.35); M.riv('epaule_haut_rivet_right', a, ((.3, .1), (.3, .9), (.8, .5)), 'u', 1.1, .5); q, R = M.on(a, 'u', .55, .26); M.spike('pic_epaule1_right', C, q, R, 4.4, 6.6); q, R = M.on(a, 'u', .55, .74); M.spike('pic_epaule2_right', C, q, R, 4., 5.6)
    c('epaule_av_right', C, (7.8, 30.6, -17.2), (6.6, 12.6, 2.6), 'plate', e=(4, 34, 0), dk=.1); M.gear('roue_av_dent_right', 'roue_av_right', (13.6, 27.6, -9.2), ry(-90), 4.6, 1.7, 11, 'mid'); M.hexa('roue_av_axe_right', 'roue_av_right', (14.4, 27.6, -9.2), ry(90), 1.7, 1.3)
    # flanc : cotes de bronze sur une grille violette
    r('flanc_cadre_right', C, (7.6, 9.), (20.4, 33.4), (-1.6, 8.2), 'dark', lt=.7); r('flanc_lueur_right', C, (8.8, 9.3), (22, 31.6), (-1, 7.6), 'vent')
    for k, z in enumerate((-1.4, 2.9, 7.2)): c(f'cote{k+1}_a_right', C, (9.9, 27, z), (1.9, 10.4, 2.1), 'bronze', lt=.2); c(f'cote{k+1}_b_right', C, (8.4, 34.2, z), (1.9, 6., 2.1), 'bronze', e=(0, 0, 38), lt=.4); c(f'cote{k+1}_c_right', C, (8.4, 20, z), (1.9, 5.4, 2.1), 'bronze', e=(0, 0, -36), dk=.2); M.box(f'cote{k+1}_rivet_right', C, (.7, 1.1, 1.1), (11., 27, z), I3, 'rivet', 'nseud', 4)
    r('sangle_right', C, (0, 7.4), (16.2, 18.4), (-1.8, 7.8), 'mid', dk=.2); M.tube('tuyau_ventre_right', C, [(6.4, 17.4, -12), (7.8, 15.4, -6), (7.8, 15.2, 4), (6.4, 17.2, 13)], 1.35, 'copper', 1.5)
    # croupe
    a = c('hanche_right', C, (10.4, 30.4, 14), (2.6, 12.4, 11.4), 'plate', e=(0, 0, 8), lt=.05); M.boulons('hanche_boulon_right', a, 'e', ((.13, .13), (.87, .13), (.13, .87), (.87, .87)), 1.15, .9); a = c('hanche_haut_right', C, (6.6, 37., 14), (8.2, 2.6, 11.8), 'plate', e=(0, 0, -30), lt=.3); M.riv('hanche_haut_rivet_right', a, ((.3, .12), (.3, .88), (.8, .5)), 'u', 1.1, .5); a = r('croupe_ar_right', C, (0, 8.2), (22, 35), (19.4, 21.6), 'plate', dk=.1); M.boulons('croupe_ar_boulon_right', a, 's', ((.8, .16), (.8, .84)), 1.2, .9); r('croupe_ar_fente_right', C, (3.6, 5.2), (24.6, 32.4), (21.2, 22.1), 'strip'); r('croupe_ar_b_right', C, (0, 6), (17.6, 22.6), (19, 20.8), 'mid', dk=.2)
    M.gear('roue_ar_dent_right', 'roue_ar_right', (12.8, 27.6, 14), ry(-90), 3.8, 1.5, 9, 'plate'); M.hexa('roue_ar_axe_right', 'roue_ar_right', (13.5, 27.6, 14), ry(90), 1.4, 1.1)
    # gaines du flanc et pots d'echappement
    M.tube('gaine_flanc_right', C, [(9.4, 36.4, 10.6), (10.8, 38.2, 6), (10.6, 38.6, 1), (9., 37.4, -3.4)], 1.5, 'hose', 1.45); r('gaine_flanc_bague_right', C, (8.4, 12.6), (36.4, 40.6), (2.6, 4.2), 'copper', dk=.3)
    M.tube('pot_right', C, [(4.6, 36.4, 7), (5.4, 40, 8.4), (6, 42.8, 11), (6.4, 44.4, 13.6)], 1.9, 'copper', 1.45); F = frame_zy((.12, .5, .86), (0, 1, 0)); M.bague('pot_bout_right', C, (6.5, 45, 14.8), F, 8, 2.9, 1.2, 2.2, 'mid', lt=.4); M.galette('pot_feu_right', C, (6.45, 44.8, 14.4), F, 8, 1.9, 1., 'vio', lv=5.6, edge=1.6)
    for k, (w, l, lv, a) in enumerate(((2.8, 2.6, 6.4, 0), (2., 4.4, 7.2, 45), (1.1, 6., 8, 20))): M.box(f'flamme_{k+1}_right', 'flamme_right', (w, w, l), np.array([6.55, 45.4, 15.4])+F@np.array([0, 0, l/2]), F@rz(a), 'beam', 'nsewud', 3, lv=lv, edge=.3)
    # ---------------------------------------------------------------- pattes avant : bielles, verins, sabots boulonnes
    A, J, S = 'cuisse_av_right', 'jambe_av_right', 'sabot_av_right'
    M.bar('cuisse_av_os_right', A, (8.8, 23, -9.6), (9.4, 11.8, -10.4), 5.6, 6.6, 'dark', up=(0, 0, -1), lt=.3); a = c('cuisse_av_plaque_right', A, (12.2, 17.6, -10.2), (2.2, 10.4, 8.), 'plate', e=(0, 0, 3), lt=.1); M.riv('cuisse_av_rivet_right', a, ((.2, .14), (.8, .14), (.5, .86)), 'e', 1., .5); a = c('cuisse_av_devant_right', A, (9.2, 17.4, -14.4), (6.2, 9.6, 2), 'plate', e=(4, 0, 0), dk=.1); M.boulons('cuisse_av_boulon_right', a, 'n', ((.5, .3),), 1.2, .9); M.bar('verin_av_right', A, (9.4, 21, -5.4), (9.4, 12.4, -7), 2., 2., 'bronze')
    M.galette('genou_av_right', J, (9.4, 11.6, -10.4), ry(90), 8, 3.3, 7.4, 'mid', lt=.2); M.hexa('genou_av_boulon_right', J, (13.1, 11.6, -10.4), ry(90), 1.7, 1.2); M.bar('jambe_av_os_right', J, (9.4, 11, -10.4), (9.4, 4, -10.6), 4., 4.4, 'dark', up=(0, 0, -1), lt=.4); a = c('jambe_av_plaque_right', J, (9.4, 7.9, -13.4), (5.4, 6.8, 1.8), 'plate', e=(-3, 0, 0), lt=.2); M.riv('jambe_av_rivet_right', a, ((.5, .25), (.5, .78)), 'n', 1., .5)
    for s_ in (-1, 1): M.bar(f'jambe_av_tige{s_}_right', J, (9.4+2.6*s_, 10.6, -8.4), (9.4+2.6*s_, 4.6, -9), 1.3, 1.3, 'bronze')
    r('sabot_av_col_right', S, (6.6, 12.2), (3.2, 5), (-13.6, -7.8), 'bronze', lt=.2); r('sabot_av_haut_right', S, (6.2, 12.6), (1.5, 3.6), (-14.4, -7.4), 'plate', lt=.2); a = r('sabot_av_bas_right', S, (5.6, 13.2), (0, 1.9), (-15.4, -7.), 'plate', dk=.2); r('sabot_av_fente_right', S, (9., 9.8), (-.02, 3.7), (-15.6, -12.4), 'void'); M.box('sabot_av_vis_right', S, (.6, 1.3, 1.3), (12.8, 2.6, -10.8), I3, 'rivet', 'nseud', 4)
    # pattes arriere : grosse cuisse, jarret
    A, J, S = 'cuisse_ar_right', 'jambe_ar_right', 'sabot_ar_right'
    M.bar('cuisse_ar_os_right', A, (8.4, 25, 13), (9, 14, 17.2), 6.2, 9.4, 'dark', up=(0, 0, -1), lt=.3); a = c('cuisse_ar_plaque_right', A, (12.2, 20.4, 14.8), (2.2, 11.6, 10.), 'plate', e=(-18, 0, 2), lt=.1); M.boulons('cuisse_ar_boulon_right', a, 'e', ((.24, .2), (.76, .2), (.5, .84)), 1.05, .8); M.bar('cuisse_ar_devant_right', A, (8.6, 23, 8.2), (9, 15.4, 11.8), 5.6, 2, 'plate', up=(0, .3, -1), dk=.1); M.bar('verin_ar_right', A, (9, 24, 19.8), (9, 15.4, 20.6), 2., 2., 'bronze')
    M.galette('jarret_right', J, (9, 13.4, 17.4), ry(90), 8, 3.4, 7.2, 'mid', lt=.2); M.hexa('jarret_boulon_right', J, (12.6, 13.4, 17.4), ry(90), 1.7, 1.2); M.bar('jambe_ar_os_right', J, (9, 13, 17.4), (9, 4, 15.2), 4., 4.6, 'dark', up=(0, 0, -1), lt=.4); a = M.bar('jambe_ar_plaque_right', J, (9, 11.6, 14.2), (9, 4.8, 12.6), 5.4, 1.8, 'plate', up=(0, 0, -1), lt=.2); M.riv('jambe_ar_rivet_right', a, ((.5, .25), (.5, .78)), 'u', 1., .5)
    for s_ in (-1, 1): M.bar(f'jambe_ar_tige{s_}_right', J, (9+2.6*s_, 12.4, 19.4), (9+2.6*s_, 4.8, 17), 1.3, 1.3, 'bronze')
    r('sabot_ar_col_right', S, (6.2, 11.8), (3.2, 5), (12.4, 18.2), 'bronze', lt=.2); r('sabot_ar_haut_right', S, (5.8, 12.2), (1.5, 3.6), (11.6, 18.6), 'plate', lt=.2); r('sabot_ar_bas_right', S, (5.2, 12.8), (0, 1.9), (10.6, 19.), 'plate', dk=.2); r('sabot_ar_fente_right', S, (8.6, 9.4), (-.02, 3.7), (10.4, 13.6), 'void'); M.box('sabot_ar_vis_right', S, (.6, 1.3, 1.3), (12.4, 2.6, 15.2), I3, 'rivet', 'nseud', 4)
    # ---------------------------------------------------------------- cou : gaines et plaques
    N = 'cou'; c('cou_noyau_right', N, (3., 32, -18.6), (6, 14, 10.4), 'dark', e=(-12, 0, 0), lt=.2); a = c('cou_flanc_right', N, (7., 32.6, -18.6), (2.2, 11, 7.4), 'plate', e=(-12, 0, 5), dk=.05); M.riv('cou_flanc_rivet_right', a, ((.5, .15), (.5, .85)), 'e', 1.1, .5)
    M.tube('gaine_cou_right', N, [(6.6, 24.6, -15.6), (8.4, 23.4, -18.4), (8.2, 25, -22.4), (6., 28, -24.4)], 1.5, 'hose', 1.4); M.tube('gaine_cou2_right', N, [(3.2, 22.6, -17), (3.8, 21.6, -20.4), (3.4, 24, -24)], 1.3, 'copper', 1.35)
    # ---------------------------------------------------------------- tete : museau, sourcils, naseaux
    H = 'tete'; r('crane_right', H, (0, 6.4), (28.6, 39), (-32.6, -21.6), 'dark', lt=.2); a = c('front_right', H, (3.1, 38.4, -28.6), (6.4, 3.2, 9.6), 'plate', e=(-14, 0, -6), lt=.35); M.boulons('front_boulon_right', a, 'u', ((.68, .28),), 1.15, .9); c('front_av_right', H, (2.4, 35.8, -33.6), (5., 6., 2.6), 'plate', e=(-24, 0, 0), lt=.2)
    c('sourcil_right', H, (5., 35.8, -32.6), (6.4, 2.8, 4.4), 'plate', e=(0, 12, 20), lt=.4); r('orbite_right', H, (3., 7.), (30.8, 34.8), (-33.2, -31.4), 'void'); c('oeil_right', H, (5.1, 32.7, -33.2), (3.6, 2., 1.2), 'eye', e=(0, 10, 14)); c('tempe_right', H, (7.2, 32.8, -27.6), (2.2, 9.6, 9.4), 'plate', e=(0, 0, 3), dk=.1); M.hexa('tempe_boulon_right', H, (8.3, 33.6, -27.6), ry(90), 1.6, 1.2)
    r('museau_right', H, (0, 4.6), (25.4, 31.8), (-41., -31.8), 'mid', dk=.2); a = c('chanfrein_right', H, (1.75, 32.2, -36.6), (3.6, 2.4, 10.4), 'plate', e=(14, 0, 0), lt=.4); c('joue_right', H, (5., 29.2, -35.8), (2., 6.2, 8.4), 'plate', e=(0, 5, 0), lt=.1); M.box('joue_rivet_right', H, (.6, 1.1, 1.1), (6., 30.4, -34.6), ry(5), 'rivet', 'nseud', 4); r('nez_right', H, (0, 4.8), (25.6, 30.6), (-43., -40.6), 'plate', lt=.3); r('naseau_trou_right', H, (1.5, 3.7), (27.2, 29.2), (-43.3, -42.6), 'void'); r('naseau_lueur_right', H, (1.9, 3.3), (27.5, 28.7), (-43.4, -43.), 'vio', lv=5.6)
    r('dent_haut_right', H, (.5, 3.8), (24.4, 25.8), (-41.4, -36), 'plate', dk=.1); J = 'machoire'; r('machoire_os_right', J, (0, 4.), (21.6, 24.2), (-40.4, -26), 'mid', lt=.1); r('machoire_bout_right', J, (0, 3.6), (21., 24.8), (-42., -39.6), 'plate', lt=.1); r('machoire_joint_right', J, (3.6, 6.4), (22, 28), (-30, -25.6), 'dark', lt=.6)
    for k, (w, l) in enumerate(((1.7, 2.4), (.9, 4.2))): c(f'vapeur{k+1}_right', 'naseau_right', (2.6, 28, -43.4-l/2), (w, w, l), 'beam', e=(0, 0, 30*k), lv=6.6+k, edge=.3)
    c('oreille_a_right', 'oreille_right', (9.8, 36, -23.8), (6.4, 2.8, 1.4), 'plate', e=(0, 18, -16), lt=.1); c('oreille_b_right', 'oreille_right', (9.6, 35.9, -24.5), (4.4, 1.3, .6), 'copper', e=(0, 18, -16))
    # cornes : fer clair, bagues de bronze, pointe effilee vers l'avant
    Q = 'corne_right'; pts = [(6, 37.4, -27.4), (11, 38.2, -26.6), (16.6, 40, -26.8), (21, 43.6, -29.4), (22.4, 48.4, -34), (20.8, 52.2, -39.4)]; I = M.effile('corne_fer_right', Q, pts, 3.1, .55, 'plate', 1.75); D = courbe(pts)
    for k, i in enumerate((8, 40, 66)): F = frame_zy(D[i+2]-D[i], (0, 1, 0)); M.bague(f'corne_bague{k+1}_right', Q, D[i], F, 8, 4.1-.55*k, 1.5, 1.7, 'bronze', lt=.3)
    M.eclair('arc_corne_right', Q, [D[70]+[0, 1.8, 0], D[84]+[1.6, .6, 0], D[96]+[-1.2, 1.4, 0], D[106]+[1., .4, 0], D[118]+[-.6, 1., 0], D[-1]], .45)
    M.mirror(i0)
    M.bone('arc_corne_left', 'corne_left', M.bones['arc_corne_right']['W']*[-1, 1, 1])
    # ---------------------------------------------------------------- pieces du milieu : echine a pics, reacteur du poitrail, anneau, queue
    for k, (z, y, w, h) in enumerate(((-13.4, 43.4, 5., 8.4), (-6.6, 43.2, 4.8, 7.6), (1., 38.2, 4.4, 6.4), (8.2, 38., 4.2, 5.8), (15.4, 38, 3.8, 5.))): a = c(f'echine{k+1}', C, (0, y-1, z), (7.6 if k < 2 else 6.6, 2.4, 6.9), 'plate', e=(-7, 0, 0), lt=.3); M.riv(f'echine{k+1}_rivet', a, ((.12, .5), (.88, .5)), 'u', 1.1, .5); q, R = M.on(a, 'u', .5, .5); M.spike(f'pic_echine{k+1}', C, q, R, w, h)
    ctr = (0, 23.5, -20.); a = c('plastron', C, (0, 23.4, -17.4), (13.4, 13.4, 2.6), 'plate', dk=.15); M.boulons('plastron_boulon', a, 'n', ((.1, .1), (.9, .1), (.1, .9), (.9, .9)), 1.2, .9)
    M.poly('reacteur', C, 6, 5.6, 1.9, -20.8, -18.2, 'plate', ctr[:2], lt=.35); M.poly('reacteur_int', C, 6, 3.9, .6, -20.4, -18, 'vio', ctr[:2], lv=3.); M.disc('reacteur_cristal', 'coeur', 6, 3.5, -20.1, -18.6, 'core', ctr[:2], ctr=ctr); M.box('reacteur_noyau', 'coeur', (1.2, 1.2, .8), (0, 23.5, -20.4), rz(45), 'vio', 'nsewu', 4, lv=8, edge=0)
    M.bague('anneau_nez', 'machoire', (0, 23.6, -43.8), rx(12), 8, 2.9, .85, .85, 'bronze', lt=.5, only=(0, 1, 2, 3, 4, 5, 6, 7)); a = c('nuque', N, (0, 40.2, -18.4), (8.4, 2.6, 7.4), 'plate', e=(-10, 0, 0), lt=.2); q, R = M.on(a, 'u', .5, .5); M.spike('pic_nuque', N, q, R, 4.6, 7.)
    r('toupet', H, (-1.7, 1.7), (37.4, 41.6), (-33.6, -26), 'bronze', lt=.2)
    M.chain('queue_chaine1', 'queue_1', [(0, 34, 20.6), (0, 33.4, 24), (0, 29.6, 26.4)], 2.9, 2.2, .7); M.chain('queue_chaine2', 'queue_2', [(0, 29.6, 26.4), (0, 24.6, 27.4), (0, 20, 26.8)], 2.9, 2.2, .7); q = np.array([0, 17.2, 26.8])
    M.box('masse', 'queue_2', (4.4, 4.4, 4.4), q, ry(20), 'plate', 'nsewud', 4, lt=.2)
    for k, v in enumerate(((0, -1, 0), (1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1))): F = ry(20)@{0: rx(180), 1: rz(-90), 2: rz(90), 3: rx(90), 4: rx(-90)}[k]; M.spike(f'pic_masse{k+1}', 'queue_2', q+F[:, 1]*2.2, F, 3., 3.6)
    M.etoile('eclat', 'taureau', (0, 30, -46), 5, 26, 1.2, (.6, 2.2), (1, 1, .7), .2, 3)
    for b in M.boxes:
        if b.mat == 'dark' and max(b.size) > 6: b.den = 3
    return M
# ===================================================================== Attract : l'aimant geant (poles vers l'avant, centre = origine)
def aimant():
    M = P(); B = M.bone; r, c = M.r, M.c; rg = RS(41); I3 = np.eye(3); UP = rx(-90)
    B('aimant', None, (0, 0, 0)); B('culasse', 'aimant', (0, 0, 10)); M.bone2('branche_right', 'aimant', (13, 0, 4)); M.bone2('pole_right', 'branche_right', (13, 0, -17)); B('reacteur', 'aimant', (0, 0, 3)); B('coeur', 'reacteur', (0, 4.4, 3)); M.bone2('roue_right', 'culasse', (11.6, 5.4, 15))
    # culasse en demi-cercle : sept blocs rivetes
    for k in range(7):
        a = -90+30*k; R = ry(a); q = np.array([0, 0, 5])+R@np.array([0, 0, 13]); L = 2*17.4*math.tan(math.radians(15)); mt = ('plate', 'mid', 'plate')[k%3]
        M.box(f'arc_noyau{k+1}', 'culasse', (L*.86, 7.2, 7.4), q, R, 'dark', 'nsewud', 4, lt=.3); b = M.box(f'arc_ext{k+1}', 'culasse', (L*1.0, 8.6, 2.4), q+R@np.array([0, 0, 3.6]), R, 'plate', 'nsewud', 4, lt=.1+.2*(k%2)); u = M.box(f'arc_haut{k+1}', 'culasse', (L*.92, 1.9, 8.2), q+[0, 3.9, 0], R, mt, 'nsewud', 4, lt=.3); M.box(f'arc_bas{k+1}', 'culasse', (L*.92, 1.9, 8.2), q-[0, 3.9, 0], R, 'plate', 'nsewud', 4, dk=.3)
        if k%2 == 0: M.boulons(f'arc_boulon{k+1}', b, 's', ((.5, .5),), 1.7, 1.3); M.riv(f'arc_rivet{k+1}', u, ((.2, .2), (.8, .2), (.5, .8)), 'u', 1.1, .5)
        else: M.riv(f'arc_ext_rivet{k+1}', b, ((.16, .2), (.84, .2), (.16, .8), (.84, .8)), 's', 1., .5); M.boulons(f'arc_haut_boulon{k+1}', u, 'u', ((.5, .45),), 1.4, 1.)
    i0 = len(M.boxes); A = 'branche_right'; Q = 'pole_right'
    r('branche_noyau_right', A, (9.4, 16.6), (-3.6, 3.6), (-18, 6), 'dark', lt=.3); a = r('branche_col_right', A, (8.2, 17.8), (-4.8, 4.8), (1.6, 5.6), 'plate', lt=.2); M.boulons('branche_col_boulon_right', a, 'u', ((.22, .5), (.78, .5)), 1.1, .9); M.boulons('branche_col_boulon_e_right', a, 'e', ((.5, .5),), 1.3, 1.)
    for k in range(8): z = 1.-1.75*k; r(f'bobine{k+1}_right', A, (8.6-.25*(k%2), 17.4+.25*(k%2)), (-4.4-.25*(k%2), 4.4+.25*(k%2)), (z-1.6, z), 'copper', k=k)
    a = r('collier_right', Q, (8., 18.), (-5., 5.), (-16.4, -13.), 'plate', lt=.1); M.riv('collier_rivet_right', a, ((.12, .5), (.88, .5)), 'u', 1.1, .5); M.boulons('collier_boulon_right', a, 'e', ((.5, .5),), 1.4, 1.); r('sabot_right', Q, (8.8, 17.2), (-4.2, 4.2), (-22.4, -16), 'plate', lt=.5); r('sabot_bord_right', Q, (8.2, 17.8), (-4.8, 4.8), (-23.4, -21.6), 'bronze', lt=.4); r('pole_lueur_right', Q, (9.6, 16.4), (-3.4, 3.4), (-24., -22.6), 'vio', lv=6.2, edge=1.4); r('pole_coeur_right', Q, (11.2, 14.8), (-1.8, 1.8), (-24.6, -23.4), 'vio', lv=7.8, edge=.2)
    for s_ in (-1, 1): r(f'rail_{"haut" if s_ > 0 else "bas"}_right', A, (11.8, 14.2), sorted((4.2*s_, 5.8*s_)), (-13.6, 2), 'mid', lt=.4)
    M.tube('gaine_right', A, [(3.6, 1.6, 4), (6., 4.6, 2.4), (7.6, 6.2, -1.6), (9.6, 5.8, -5)], 1.4, 'hose', 1.4); r('gaine_bague_right', A, (7.4, 11.4), (4.4, 7.6), (-6.4, -4.8), 'mid', lt=.4)
    M.gear('roue_dent_right', 'roue_right', (11.6, 6.4, 15), rx(90), 3.7, 1.4, 9, 'bronze'); M.hexa('roue_axe_right', 'roue_right', (11.6, 7., 15), UP, 1.1, .9, rondelle=None)
    M.mirror(i0)
    # reacteur central entre les branches
    R_ = 'reacteur'; c('entretoise', R_, (0, 0, 4), (17.4, 3.6, 4.6), 'mid', dk=.1); c('reacteur_socle', R_, (0, -1.2, 3), (9.4, 5.4, 9.4), 'dark', e=(0, 45, 0), lt=.4); M.bague('reacteur_hex', R_, (0, 2.4, 3), UP, 6, 6.2, 2., 3.4, 'plate', lt=.3); M.bague('reacteur_int', R_, (0, 3., 3), UP, 6, 4.4, .7, 2.6, 'vio', lv=3.)
    for i in range(3): M.box(f'cristal_{i+1}', 'coeur', (2*3.8*math.tan(math.pi/6), 7.6, 1.4-.03*i), (0, 3.4, 3), UP@rz(60*i), 'vio', 'nsewud', 4, lv=6.4, edge=1.6)
    M.box('cristal_noyau', 'coeur', (1.9, 1.9, 1.2), (0, 4.4, 3), UP@rz(45), 'vio', 'nsewud', 4, lv=8, edge=0); c('anneau_levage_pied', 'culasse', (0, 6.2, 18), (4.6, 2.6, 4.6), 'mid', lt=.4); M.bague('anneau_levage', 'culasse', (0, 10, 18), I3, 8, 3.6, 1.2, 1.4, 'plate', lt=.4)
    # effets : arcs entre les poles, champ, onde et ferraille attiree
    rr = RS(43)
    for k in range(3): n = f'arc_{k+1}'; M.eclair(n, 'aimant', [(x, (1.6*rr.rand()+.6)*(-1)**i*(abs(x) < 9), -24.6-1.6*k-(1-(x/9.6)**2)*2.4*rr.rand()) for i, x in enumerate(np.linspace(-9.8, 9.8, 9))], .55)
    for k in range(3): M.onde(f'onde_{k+1}', 'aimant', (0, 0, -26), I3)
    for k in range(10):
        n = f'debris_{k+1}'; s_ = 1 if k%2 else -1; q = np.array([s_*(13+rr.uniform(-2.6, 2.6)), rr.uniform(-2.8, 2.8), -25.6-rr.uniform(0, 1.6)]); B(n, 'aimant', q); F = fromE(rr.uniform(-60, 60, 3))
        if k%3 == 0: M.hexa(n+'_tete', n, q, F, 1.5, 1.4, rondelle='bronze'); M.galette(n+'_tige', n, q-F[:, 2]*2.4, F, 6, .8, 4.8, 'mid', lt=.4)
        elif k%3 == 1: M.bague(n+'_ecrou', n, q, F, 6, 2.1, 1., 1.7, 'plate', lt=.4)
        else: M.gear(n+'_roue', n, q, F, 2., .9, 8, 'mid')
    return M
# ===================================================================== Repel : la couronne magnetique autour du joueur
RC_, HC = 17., 17.
def couronne():
    M = P(); B = M.bone; UP = rx(-90); B('couronne', None, (0, HC, 0))
    for k in range(8):
        a = 45*k; R = ry(-a)@ry(180); n = f'seg_{k+1}'; o = np.array([0, HC, 0])+R@np.array([0, 0, RC_]); B(n, 'couronne', o); c = lambda m, q, sz, mat, e=(0, 0, 0), **p: M.box(f'{n}_{m}', n, sz, o+R@np.array(q, float), R@fromE(e), mat, 'nsewud', 4, **p)
        c('noyau', (0, 0, 0), (12., 6.4, 2.8), 'dark', lt=.3); f = c('plaque', (0, 0, 2.1), (9.4, 6.6, 1.9), 'plate', lt=.1+.2*(k%2)); c('biseau_h', (0, 4., 1.1), (9.4, 3.4, 1.7), 'plate', (-48, 0, 0), lt=.45); c('biseau_b', (0, -4., 1.1), (9.4, 3.4, 1.7), 'plate', (48, 0, 0), dk=.2); c('lueur', (0, 0, -1.7), (8.6, 2., .6), 'strip')
        for s_ in (-1, 1): c(f'bride{s_}', (5.7*s_, 0, .8), (1.8, 9.2, 4.6), 'bronze', lt=.2); c(f'bobine{s_}', (7.2*s_, 0, .2), (1.3, 5.4, 3.4), 'copper', k=k); c(f'bride_rivet{s_}', (5.7*s_, 3.2, 3.3), (1., 1., .5), 'rivet')
        if k%2 == 0: M.boulons(f'{n}_boulon', f, 's', ((.5, .5),), 2., 1.6); M.riv(f'{n}_rivet', f, ((.12, .2), (.88, .2), (.12, .8), (.88, .8)), 's', .9, .5); M.spike(f'{n}_pic', n, o+R@np.array([0, 5.2, .6]), R, 3.6, 5.4)
        else: c('cadre', (0, 0, 3.1), (6.8, 4.6, .6), 'mid', lt=.3); c('grille', (0, 0, 3.4), (5.4, 3.4, .5), 'strip'); [c(f'barre{j}', (-1.8+1.8*j, 0, 3.8), (.7, 4.4, .5), 'plate', lt=.5) for j in range(3)]; M.gear(f'{n}_roue', n, o+R@np.array([0, 6.2, .4]), R@ry(180), 2.7, 1.2, 8, 'mid')
    rr = RS(51)
    for g in (1, 2):
        n = f'arcs_{g}'; B(n, 'couronne', (0, HC, 0))
        for k in range(8):
            if k%2 == g-1: A = [math.radians(45*k+22.5+d) for d in (-9, -5, -1, 3, 7, 10)]; M.eclair(f'{n}_{k}', n, [(q*math.sin(t), HC+rr.uniform(-2.6, 2.6), -q*math.cos(t)) for t, q in ((t, RC_+rr.uniform(-1, 1.6)) for t in A)], .5, bone=False)
    for k in range(3): M.onde(f'onde_{k+1}', 'couronne', (0, HC, 0), UP)
    M.etoile('eclat', 'couronne', (0, HC, 0), 9, 30, 3., (.8, 2.4), (1, .35, 1), .22, 3)
    return M
