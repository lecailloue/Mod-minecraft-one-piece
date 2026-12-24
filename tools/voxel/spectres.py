"""Les fantomes du fruit de Perona : un petit fantome de chiffon (un oeil rond, un oeil-bouton, une bouche cousue, un noeud), le gros et sa couronne de bougies, et ce qu'ils laissent (eclatement, nuage de deprime, etoiles, voile du geant, brume)."""
from formes import *
SPC = hx('4c4a78 7f80b0 aeb2da d2d8f2 eaeefc f8faff ffffff'); ROS = hx('5c1038 a02460 dc4c94 ff86ba ffbcda ffe6f2 ffffff'); NOE = hx('040209 100a1c 20143a 3c2860 6a4c9c b49ae6'); DEP = hx('140c26 281a48 432e74 6448a4 9274cc c8b2f2 f2eaff')
Y.update(p_drap=(SPC, 1, 'mat'), p_ombre=(NOE, 1, 'trou'), p_blanc=(SPC, 1, 'vif'), p_rose=(ROS, 1, 'mat'), p_coque=(SPC, .20, 'coque'), p_filet=(SPC, .60, 'filet'), p_lueur=(DEP, .60, 'lueur'), p_vif=(DEP, 1, 'vif'), p_flamme=(DEP, .66, 'plan'), p_joue=(ROS, .75, 'lueur'), p_nuage=(DEP, 1, 'nuage'), p_pluie=(DEP, .80, 'trait'), p_coeur=(ROS, 1, 'mat'), p_cercle=(DEP, .85, 'cercle2'), p_or=(hx('4a300c 7a5216 ae7e26 dcab40 f6d678 fff4c4 ffffff'), 1, 'or'), p_cire=(SPC, 1, 'os'), p_eclair=(SPC, .85, 'lueur'), p_voile=(SPC, .42, 'plan'))
range_('p_', ('p_drap', 'p_nuage', 'p_ombre'))
class F_(N):
    def noeud(s, n, bone, c, k=1., R=I3):
        q = lambda x, T_, E_=(0, 0, 0), **o: s.rond(f'{n}_{len(s.boxes)}', bone, V(*c)+R@(V(*x)*k), V(*T_)*k, R@fromE(E_), 'p_rose', .22, 1, **o); q((0, 0, 0), (2.4, 2.6, 2.2), t=.7); [q((2.9*l, .3, .1), (4.2, 4., 1.8), (0, 0, 14*l)) for l in (1, -1)]; [q((1.7*l, -2.9, .2), (1.8, 4., 1.2), (0, 0, 24*l), t=-.5) for l in (1, -1)]
    def coeur(s, n, bone, c, k, mat='p_coeur', casse=0):
        """un coeur ; casse : seulement la moitie de ce cote, au bord dechire"""
        G_ = ('.##.##.', '#######', '#######', '#######', '.#####.', '..###..', '...#...'); br = (0, 1, 0, 1, 0, 1, 0)
        for l in ((1, -1) if not casse else (casse,)):
            for j, li in enumerate(G_):                                 # la cassure en zigzag passe entre les deux moities
                X_ = [i for i, z in enumerate(li) if z == '#' and ((i-3 > -br[j]) if l > 0 else (i-3 <= -br[j]))]
                while X_:
                    a = X_[0]; b = a
                    while b+1 in X_: b += 1
                    s.box(f'{n}_{"ab"[l < 0]}{j}_{a}', bone, V(b-a+1, 1.02, 2.2 if 1 <= j <= 4 else 1.6)*k, V(*c)+V((a+b)/2-3, 3-j, 0)*k, I3, mat, 'nsewud', 4, t=.9-.28*j+(.5 if l < 0 and j < 3 else 0)); X_ = [i for i in X_ if i > b]
def fantome(gros=False):
    """le milieu du corps est a l'origine, il regarde -Z ; petit : 13 de large et 24 de haut ; gros : bouche ouverte pleine de dents, couronne de bougies, cape"""
    M = F_(); B = M.bone; r = RS(3); k = 1.; B('corps', None, (0, 0, 0)); B('tete', 'corps', (0, 0, 0)); D = 'p_drap'
    lg = 1.34 if gros else 1.; M.rond('crane', 'tete', (0, 5.4, 0), (12.8*lg, 11.8, 11.8*lg), I3, D, .31, 2, t=.4); M.rond('buste', 'corps', (0, -1.6, .3), (14.2*lg, 8.6, 12.8*lg), I3, D, .24, 2); M.rond('jupe', 'corps', (0, -7.2, .8), (13.2*lg, 5.4, 12.*lg), I3, D, .26, 1, t=-.6)
    N_ = 12 if gros else 10
    for i in range(N_):                                                 # l'ourlet en lambeaux
        a = 360/N_*i+6; L_ = (4.6, 7.4, 5.4, 8.4)[i%4]; q = 5.4*lg; o = f'lambeau_{i+1}'; B(o, 'corps', pol(a, -8, q)); M.boudin(o, o, [tuple(pol(a, -7.4, q)), tuple(pol(a+4, -9-L_*.5, q+.9)), tuple(pol(a-5, -9.4-L_, q+.4)+V(0, 0, 1.6))], [2.3, 1.7, .4], D, 2.6, 2, den=3, t=-.4)
    B('meche', 'tete', (0, 10.6, 0)); M.boudin('meche', 'meche', [(0, 9.8, .4), (.6, 13.4, .8), (3.4, 15.4, 1.), (4.6, 13.4, .6), (3.4, 12.4, .2)] if not gros else [(-4, 9, 2.4), (-5.4, 13, 3.4), (-9, 15.6, 3.6), (-11.4, 13.4, 3.)], [2.6, 2., 1.3, .9, .5] if not gros else [2.8, 2.1, 1.3, .4], D, 1.7, 2, den=4, t=.5)
    if gros: M.boudin('meche2', 'meche', [(4, 9, 2.4), (5.4, 13, 3.4), (9, 15.6, 3.6), (11.4, 13.4, 3.)], [2.8, 2.1, 1.3, .4], D, 1.7, 2, den=4, t=.5)
    z = -5.9*lg                                                         # le visage : un oeil rond qui luit, un oeil-bouton cousu
    M.rond('oeil_g', 'tete', (3.0*lg, 6.0, z+.1), (3.4*lg, 4.6, 1.), I3, 'p_ombre', .3, 1, t=-.6); M.box('eclat_g', 'tete', (1.1, 1.5, .3), (2.5*lg, 7.1, z-.5), I3, 'p_blanc', 'nsewud', 6); M.box('eclat_g2', 'tete', (.7, .7, .3), (3.7*lg, 5.0, z-.5), I3, 'p_vif', 'nsewud', 6, t=.8)
    [M.box(f'bouton_{j}', 'tete', (3.8*lg, 3.8*lg, 1.), (-3.0*lg, 6.2, z), rz(45*j+10), 'p_ombre', 'nsewud', 5, t=.9) for j in range(2)]; [M.box(f'bouton_f{j}', 'tete', (3.0*lg, .5, .4), (-3.0*lg, 6.2, z-.55), rz(45+90*j+10), 'p_blanc', 'nsewud', 6, t=-1.4) for j in range(2)]; M.box('fil_sourcil', 'tete', (3.6*lg, .7, .5), (-3.1*lg, 9.2, z+.3), rz(-14), 'p_ombre', 'nsewud', 5, t=1.); M.box('fil_sourcil2', 'tete', (3.4*lg, .7, .5), (3.1*lg, 9.4, z+.3), rz(14), 'p_ombre', 'nsewud', 5, t=1.)
    [M.box(f'joue_{l}', 'tete', (4.4, 3., 0), (5.0*lg*l, 3.4, z-.34), I3, 'p_joue', 'n', 4, dur=1.) for l in (1, -1)]
    if not gros:                                                        # la bouche cousue
        M.box('bouche', 'tete', (6.4, .8, .5), (0, 2.5, z+.05), I3, 'p_ombre', 'nsewud', 5, t=.2); [M.box(f'point_{i}', 'tete', (.55, 2.2, .7), (-2.4+1.6*i, 2.5, z-.05), rz((-1)**i*12), 'p_ombre', 'nsewud', 6, t=1.2) for i in range(4)]; M.noeud('noeud', 'corps', (0, -1.6, -6.7), .85); M.box('piece', 'corps', (4.2, 4.2, .4), (4.2, -4.8, -6.1), rz(12), 'p_rose', 'nsewud', 4, t=.5); [M.box(f'piece_{j}', 'corps', (.5, 1.6, .5), (4.2+2.1*(j-.5)*2, -4.8, -6.25), rz(80), 'p_ombre', 'nsewud', 6, t=1.) for j in range(2)]
    else:
        M.rond('gueule', 'corps', (0, -.6, z-.35), (12.4, 7.6, 1.4), I3, 'p_ombre', .3, 1, t=-1.); [M.boudin(f'dent_h{i}', 'corps', [(-5+2*i, 3., z-1.), (-5+2*i, .6-.8*(i%2), z-1.4)], [1.05, .15], 'p_blanc', 1.2, 2, den=5, t=-.6) for i in range(6)]; [M.boudin(f'dent_b{i}', 'corps', [(-4+2*i, -4.1, z-1.), (-4+2*i, -1.8+.7*(i%2), z-1.4)], [.95, .15], 'p_blanc', 1.2, 2, den=5, t=-.9) for i in range(5)]; M.box('gorge', 'corps', (13, 9, 0), (0, -.6, z-1.1), I3, 'p_lueur', 'n', 3, dur=1.2, t=.6)
        B('couronne', 'tete', (0, 11, .6)); M.rond('cercle', 'couronne', (0, 11.6, .6), (11.6, 2.2, 10.6), ry(22), 'p_or', .2, 1, t=-.2)
        for i in range(5):
            a = 72*i; c = pol(a, 12, 5)+V(0, 0, .6); M.rond(f'cire_{i}', 'couronne', c+V(0, 2.2+.7*(i%2), 0), (2.1, 4.8+1.4*(i%2), 2.1), ry(a), 'p_blanc', .2, 1, t=-1.); q = c+V(0, 5.6+1.4*(i%2), 0); o = f'bougie_{i+1}'; M.langue(o, 'couronne', [tuple(q-V(0, .8, 0)), tuple(q+V(.4, 1.6, 0)), tuple(q+V(-.2, 3.4, .2)), tuple(q+V(.5, 5., 0))], [2.6, 2.8, 1.6, .2], (0, 0, -1), 'p_flamme', croix=.9, den=4, ep=.4, t=.7)
        M.noeud('noeud', 'corps', (0, -6.6, -8.4), 1.2)
        for i in range(5): x = -8+4*i; o = f'cape_{i+1}'; M.langue(o, 'corps', [(x*.7, 3, 7.4), (x, -4, 10.4), (x*1.2, -12, 12.6), (x*1.25, -19-3*(i%2), 15)], [5.4, 6.4, 5.4, .4], (0, 0, 1), 'p_voile', croix=0, den=2, ep=.5)
    for c_, l in (('right', 1), ('left', -1)):                         # deux moignons tendus, et leurs doigts ronds
        o = f'bras_{c_}'; B(o, 'corps', (6*lg*l, 0, -1)); M.boudin(o, o, [(5.4*lg*l, .4, -1), (8.8*lg*l, .6, -4), (9.2*lg*l, 1.8, -8.2)], [2.3, 2.1, 1.8], D, 2.2, 2, den=4, t=.2); M.rond(o+'_main', o, (9.2*lg*l, 2., -9.6), (4.2, 4., 4.4), I3, D, .28, 1, t=.4); M.rond(o+'_pouce', o, (7.*lg*l, 2.8, -9.4), (1.7, 2.2, 1.9), rz(20*l), D, .28, 1, t=.4)
    B('queue', 'corps', (0, -7, 3)); [M.filet(f'queue_{j}', 'queue', [(x, -7, 3.4), (x*1.5, -13, 5.6), (x*.6, -18.6, 9.4), (x*1.9, -22, 15), (x*.8, -24.4-2*j, 21)], [6.4, 5.4, 4., 2.4, .3], (1, 0, .1), 'p_filet', 3., 3) for j, x in enumerate((-3.2*lg, 0, 3.2*lg))]
    M.rond('gaze', 'corps', (0, 5.2, .2), (16*lg, 15, 15.4*lg), I3, 'p_coque', .30, 1, den=3, arete=0); M.rond('gaze_b', 'corps', (0, -6, .6), (18*lg, 11.6, 16.8*lg), I3, 'p_coque', .30, 1, den=3, arete=0); M.box('halo', 'corps', (52*lg, 52*lg, 0), (0, 0, 9), I3, 'p_lueur', 'n', 1, dur=1.7, t=-.4)
    for i in range(5): a = 72*i; c = pol(a, -3+4*(i%3), 14*lg); o = f'feu_{i+1}'; M.langue(o, None, [tuple(c), tuple(c+V(.8, 2, .3)), tuple(c+V(-.5, 4.6, 0)), tuple(c+V(.9, 6.8, .4))], [3.4, 3.4, 1.8, .2], (0, 0, -1), 'p_flamme', croix=.9, den=3, ep=.5, t=.4)
    return M
def effets():
    """tout ce que laissent les fantomes : voir les os sans parent"""
    M = F_(); B = M.bone; r = RS(8)
    B('eclat', None, (0, 0, 0)); M.rond('eclat', 'eclat', (0, 0, 0), 10, fromE((20, 30, 0)), 'p_blanc', .28, 1); [M.box(f'eclat_{j}', 'eclat', (66, 66, 0), (0, 0, 0), (I3, ry(90), rx(90))[j], 'p_eclair', 'n', 1, rayons=9, dur=1.3) for j in range(3)]; B('onde', None, (0, 0, 0)); M.box('onde', 'onde', (74, 74, 0), (0, 0, 0), rx(90), 'p_cercle', 'n', 2); B('jets', None, (0, 0, 0)); M.etoile('jet', 'jets', 12, 4, 24, 8, 'p_voile', 6)
    for i in range(12): y = 1-2*(i+.5)/12; a = 137.5*i; q = math.sqrt(1-y*y); d = pol(a, 0, q)+V(0, y, 0); o = f'lambeau_{i+1}'; B(o, None, d*6); t = r.uniform(2, 4.4); M.rond(o, o, d*6, (t, t*.9, t), fromE(r.uniform(-40, 40, 3)), 'p_drap', .28, 1, t=.4); M.filet(o+'_q', o, [tuple(d*5), tuple(d*1.5+V(0, .6, 0)), tuple(d*-3)], [t*.9, t*.6, .2], (0, 1, .2), 'p_filet', 3., 3)
    # la deprime : un petit nuage noir au-dessus de la tete, sa pluie, des coeurs brises qui tournent
    B('nuage', None, (0, 9, 0)); [M.rond(f'nuage_{i}', 'nuage', c, t, ry(12*i), 'p_nuage', .28, 1, t=.3*(i%2)) for i, (c, t) in enumerate((((0, 9, 0), (9, 6.4, 8)), ((-5, 8.4, .6), (7, 5, 6)), ((5, 8.6, -.4), (7, 5.2, 6.4)), ((1.4, 11.6, .4), (6, 5, 5.6)), ((-2.6, 10.8, -1.4), (5.4, 4.4, 5)), ((0, 7.4, -3), (8, 3.6, 3.4))))]; M.box('nuage_l', 'nuage', (30, 22, 0), (0, 9, 2), I3, 'p_lueur', 'n', 2, dur=1.6, t=-.6)
    for i in range(9): a = 40*i; o = f'goutte_{i+1}'; c = pol(a, 3, 1.6+3.4*((i*5)%3)/2); B(o, None, c); [M.box(f'{o}_{j}', o, (1.6, 6, 0), c, ry(90*j+a), 'p_pluie', 'n', 4) for j in range(2)]
    for i in range(3):
        o = f'coeur_{i+1}'; a = 120*i; c = pol(a, 0, 11); B(o, None, c); B(o+'_d', o, c+V(.4, -1, 0)); B(o+'_g', o, c+V(-.4, -1, 0)); M.coeur(o+'_d', o+'_d', c+V(.35, 0, 0), 1.1, casse=1); M.coeur(o+'_g', o+'_g', c-V(.35, 0, 0), 1.1, casse=-1)
    B('spirale', None, (0, -1, 0)); M.box('spirale', 'spirale', (34, 34, 0), (0, -1, 0), rx(90), 'p_cercle', 'n', 3)
    # assomme : etoiles et petits fantomes en ronde
    for i in range(6):
        a = 60*i; o = f'etoile_{i+1}'; c = pol(a, 0, 9.4); B(o, None, c)
        if i%2 == 0: [M.box(f'{o}_{j}', o, T_, c, rz(e), 'p_or', 'nsewud', 4, t=t_) for j, (T_, e, t_) in enumerate((((7.4, 1.1, .9), 0, .9), ((1.1, 7.4, .9), 0, .9), ((4.4, 1.9, 1.2), 0, 1.4), ((1.9, 4.4, 1.2), 0, 1.4), ((2.5, 2.5, 1.5), 45, 1.8)))]
        else: M.rond(o+'_t', o, c+V(0, .6, 0), (3.6, 3.8, 3.4), ry(-a), 'p_drap', .28, 1, t=.4); M.boudin(o+'_q', o, [tuple(c-V(0, .8, 0)), tuple(pol(a-14, -2.4, 9.8)), tuple(pol(a-28, -2.8, 9.6))], [1.5, 1., .2], 'p_drap', 1.6, 2, den=4); [M.box(f'{o}_o{l}', o, (.7, 1.1, .3), c+ry(-a-90)@V(.8*l, .9, -1.8), ry(-a-90), 'p_ombre', 'nsewud', 6) for l in (1, -1)]
    B('ronde', None, (0, 0, 0)); M.box('ronde', 'ronde', (26, 26, 0), (0, -.6, 0), rx(90), 'p_cercle', 'n', 3)
    # le voile de la forme geante, fait sur un joueur debout (les pieds a l'origine)
    B('voile', None, (0, 0, 0))
    for i in range(9): x = -11+2.75*i; o = f'pan_{i+1}'; z = 4.6+1.6*math.cos(math.radians(14*(i-4))); M.langue(o, 'voile', [(x*.62, 23.4, z-1.4), (x*.9, 15, z+1.4), (x*1.08, 7, z+3.6), (x*1.12, -1.4+1.8*(i%2), z+7)], [4.2, 5.2, 4.8, .5], (0, 0, 1), 'p_voile', croix=0, den=3, ep=.4)
    for l in (1, -1): M.filet(f'epaule_{l}', 'voile', [(4*l, 24, 3), (9*l, 26, 1.), (12*l, 23.4, 1.6), (15*l, 25.4, 4.6), (18.4*l, 22.4, 8)], [4., 5., 4., 2.4, .3], (0, .3, 1), 'p_filet', 2.6, 3)
    B('sol', None, (0, 0, 0)); M.box('sol', 'sol', (52, 52, 0), (0, .5, 0), rx(90), 'p_cercle', 'n', 2); M.box('sol_l', 'sol', (62, 62, 0), (0, .3, 0), rx(90), 'p_lueur', 'n', 1, dur=1.2)
    for i in range(8): a = 45*i; o = f'flamme_{i+1}'; c = pol(a, 1+3.2*(i%4), 15+2*(i%2)); M.langue(o, None, [tuple(c), tuple(c+V(.9, 2.4, .3)), tuple(c+V(-.6, 5.4, 0)), tuple(c+V(1., 8., .4))], [4., 4., 2.2, .2], pol(a, 0, 1), 'p_flamme', croix=.9, den=3, ep=.5, t=.4)
    B('brume', None, (0, 0, 0)); [M.filet(f'brume_{i}', 'brume', [tuple(pol(a, 1+i, 7)), tuple(pol(a+50, 5+i, 9.4)), tuple(pol(a+100, 10+i, 9)), tuple(pol(a+150, 16+i, 8)), tuple(pol(a+190, 22+i, 9))], [.4, 4, 5, 3.4, .3], lambda m: V(m[0], .001, m[2]), 'p_filet', 3.4, 2, croix=False) for i, a in enumerate((0, 120, 240))]
    return M
def vole(t, gros=False):
    g = G(t); L_ = 1.2; g.bouge('corps', 0, 1.1*S_(t, L_, 1), 0); g.tourne('corps', 5+3*S_(t, L_, 1, .8), 0, 4*S_(t, L_, 1, 1.6)); g.tourne('tete', 0, 5*S_(t, L_, 1, 2.2), 5*S_(t, L_, 1, .4)); g.tourne('meche', 12*S_(t, L_, 2), 0, 14*S_(t, L_, 1, 1)); g.tourne('queue', 10*S_(t, L_, 1, 2.4), 12*S_(t, L_, 1, 1), 0)
    for q, l in (('right', 1), ('left', -1)): g.tourne('bras_'+q, 12*S_(t, L_, 2, .7*l), 10*l*S_(t, L_, 1), 10*l*S_(t, L_, 2, 1))
    [g.tourne(f'lambeau_{i+1}', 14*S_(t, L_, 2, .9*i), 0, 12*S_(t, L_, 1, 1.3*i)) for i in range(12 if gros else 10)]
    if gros: [g.tourne(f'cape_{i+1}', 8*S_(t, L_, 1, .8*i), 0, 5*S_(t, L_, 1, i)) for i in range(5)]; flamboie(g, [f'bougie_{i+1}' for i in range(5)], t, L_, 6, 14, .2, 4)
    [(g.bouge(f'feu_{i+1}', 0, 2.4*S_(t, L_, 1, 1.4*i), 0), g.taille(f'feu_{i+1}', .8+.25*S_(t, L_, 2, i))) for i in range(5)]; return g.fin()
def eclate_p(t):
    g = G(t); u = t/.6; g.taille('eclat', max(.02, 1.25*snap(t/.07)*(1-sm(.14, .40, t)))); g.taille('jets', max(.02, (.3+.8*snap(t/.2))*(1-sm(.34, .58, t)))); g.tourne('jets', 0, 70*u, 0); k = max(.02, (.15+.95*snap(u*1.2))*(1-sm(.42, .6, t))); g.taille('onde', k); g.tourne('onde', 0, 160*u, 0)
    for i in range(12): y = 1-2*(i+.5)/12; q = math.sqrt(1-y*y); d = pol(137.5*i, 0, q)+V(0, y, 0); g.bouge(f'lambeau_{i+1}', *(d*30*snap(u)+V(0, -6*u*u, 0))); g.tourne(f'lambeau_{i+1}', 200*u, 160*u, 0); g.taille(f'lambeau_{i+1}', max(.02, 1-sm(.30, .58, t)))
    return g.fin()
def deprime(t):
    g = G(t); L_ = 2.; g.bouge('nuage', 0, .7*S_(t, L_, 1), 0); k = 1+.05*S_(t, L_, 2); g.taille('nuage', k, 1/k, k); g.tourne('spirale', 0, 360*t/L_, 0)
    for i in range(9): v = (t/L_*3+.618*i)%1; g.bouge(f'goutte_{i+1}', 0, 3-13*v, 0); g.taille(f'goutte_{i+1}', 1, max(.02, min(1, 6*v, 5*(1-v))), 1)
    for i in range(3): o = f'coeur_{i+1}'; a = math.radians(120*i); w = a-2*math.pi*t/L_; g.bouge(o, 11*(sin(w)-sin(a)), 1.2*S_(t, L_, 2, 2*i), -11*(cos(w)-cos(a))); g.tourne(o, 0, -math.degrees(w), 0); e = .5+.5*S_(t, L_, 2, 2.1*i); g.tourne(o+'_d', 0, 0, -26*e); g.tourne(o+'_g', 0, 0, 26*e)
    return g.fin()
def ronde(t):
    g = G(t); L_ = 1.; g.tourne('ronde', 0, 360*t/L_, 0)
    for i in range(6): o = f'etoile_{i+1}'; a = math.radians(60*i); w = a-2*math.pi*t/L_; g.bouge(o, 9.4*(sin(w)-sin(a)), 1.4*S_(t, L_, 1, 2.1*i), -9.4*(cos(w)-cos(a))); g.tourne(o, 0, 360*t/L_ if i%2 else 720*t/L_, 0)
    return g.fin()
def flotte_v(t):
    g = G(t); L_ = 2.; g.tourne('sol', 0, 360*t/L_, 0); g.tourne('brume', 0, 360*t/L_, 0); [(g.tourne(f'pan_{i+1}', 9*S_(t, L_, 1, .7*i)-4, 0, 3*S_(t, L_, 1, i)), g.tourne(f'pan_{i+1}_b', 14*S_(t, L_, 1, .7*i-.9), 0, 0)) for i in range(9)]
    for i in range(8): o = f'flamme_{i+1}'; v = (t/L_+.618*i)%1; g.bouge(o, 0, 15*v, 0); g.taille(o, max(.02, min(1, 5*v, 3*(1-v)))); g.tourne(o+'_b', 0, 0, 14*S_(t, L_, 3, i))
    return g.fin()
MODELES = dict(ghost_small=(fantome, 512, anim(vole=(1.2, True, vole, 12)), CLAIR), ghost_big=(lambda: fantome(True), 512, anim(vole=(1.2, True, lambda t: vole(t, True), 12)), CLAIR), ghost_fx=(effets, 1024, anim(eclate=(.6, False, eclate_p, 20), deprime=(2., True, deprime, 12), ronde=(1., True, ronde, 12), flotte=(2., True, flotte_v, 10)), CLAIR))
