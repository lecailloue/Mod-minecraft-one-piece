"""Les grandes attaques du predateur jurassique et du pterosaure (JuraWild, PteroWild, client/DinoShow) : le rugissement, les griffes, le seisme, la cage fossile et
la meteorite ; la tornade de feu, les lames d'ailes, la braise qui tombe et sa gerbe, le volcan. 16 unites = 1 bloc, l'avant est -Z. Les morceaux de sol sont de vrais blocs, poses par le jeu."""
from ressorts import *
import ressorts, terre
from terre import T_
VJ = hx('0c2a08 1c5a10 3c9a1c 74d834 b4f86c e4ffbc ffffff'); OSJ = hx('4a3a26 7c6444 ac9068 d2ba90 ece0bc faf4dc ffffff'); BSJ = hx('0c0a0e 1a161c 2c262e 423a44 5a505c 786c7a a092a2'); FMJ = hx('0c0a0c 1c181c 302a2e 4a4246 685e60 8c8080'); BRJ = hx('420c02 862004 c43c08 ee6414 ff8c26 ffb84c ffe8a4')
Y.update(k_vif=(VJ, 1, 'vif'), k_lueur=(VJ, .85, 'lueur'), k_filet=(VJ, .55, 'filet'), k_plan=(VJ, .50, 'plan'), k_disque=(VJ, .70, 'disque'), k_onde=(hx('6ab04c 9cdc74 c8f4a4 e8ffd4 ffffff ffffff ffffff'), .42, 'vapeur'), k_corps=(VJ, .60, 'vapeur'), k_os=(OSJ, 1, 'mat'), k_basalte=(BSJ, 1, 'mat'),
    k_poudre=(hx('5a4630 7c6344 9e8260 c0a582 dcc6a6 f0e0c8 fff6e6'), .46, 'vapeur'), k_fumee=(FMJ, .72, 'vapeur'), k_braise=(BRJ, 1, 'vif'), k_feu=(BRJ, .74, 'plan'), k_feuf=(BRJ, .70, 'filet'), k_feul=(BRJ, .85, 'lueur'), k_feud=(BRJ, .80, 'disque'), k_feug=(hx('3a0a02 741c04 b43606 e45c10 ff8422 ffae42 ffdc8c'), .80, 'filet'), k_corpsf=(BRJ, .72, 'vapeur'))
formes.range_('k_', ('k_os', 'k_basalte')); H_ = 172; rayon = lambda u: 13+36*max(0., u)**1.35
class K_(T_, R_): pass
def verdit(): Y['q_fente'] = (hx('0a1406 1c5a10 3c9a1c 74d834 b4f86c e4ffbc ffffff'), .95, 'fente')      # l'ambre des fissures devient vert ; chaque modele se fabrique a part
def part(n, k): return [f'{n}_{i+1}' for i in range(k)]
def autour(k, graine, q0, q1, y0, y1):
    """k places tout autour, tirees au sort : le modele et ses gestes s'en servent tous les deux"""
    r = RS(graine); return [pol(137.5*i, r.uniform(y0, y1), r.uniform(q0, q1)) for i in range(k)]
TRAITS = [(rz(137.5*i)@V(0, 6+.34*abs(-8-120*(i+.5)/26)*(.5+.65*((i*7)%10)/10), 0)+V(0, 0, -8-120*(i+.5)/26), norm(rz(137.5*i)@V(0, .36, 0)+V(0, 0, -1)), 16+24*((i*3)%10)/10) for i in range(26)]
ETINCELLES, BRAISES_C, DEBRIS, BOMBES = autour(22, 31, 14, 74, 2, 4), autour(14, 32, 8, 58, 22, 48), autour(16, 33, 6, 20, 4, 14), autour(8, 34, 26, 58, 0, 1)
def cri():
    """le rugissement : neuf anneaux de son brises, tous pareils (le geste les fait grandir en s'eloignant), des traits, l'air qui tremble"""
    M = K_(); B = M.bone; R, n = 34, 36; L_ = 2*math.pi*R/n*1.04
    for j in range(9):
        o = f'onde_{j+1}'; B(o, None, (0, 0, 0))
        for i in range(n): a = 360/n*i+7*j; e = 1+.32*math.sin(math.radians(3*a)+j); Q = rz(a); M.box(f'{o}_a{i+1}', o, (L_, 2.2, 5.2*e), Q@V(0, R, 0), Q@rx(-20), 'k_onde', 'nsewud', 2, t=.3*(i%2)); i%2 == 0 and M.box(f'{o}_b{i+1}', o, (L_*1.5, 1.1, 1.6), Q@V(0, R+2.4, -1.4), Q, 'k_vif', 'nsewud', 2, t=.8)
    for i, (c, d, l) in enumerate(TRAITS): o = f'trait_{i+1}'; B(o, None, c); M.bar(o, o, c-d*l/2, c+d*l/2, 1.1+.5*(i%3), 1.1+.5*(i%3), 'k_vif', t=1.)
    B('cone', None, (0, 0, 0)); [M.langue(f'souffle_{i+1}', 'cone', [tuple(rz(36*i)@V(0, 3, -4)), tuple(rz(36*i+8)@V(0, 15, -44)), tuple(rz(36*i-6)@V(0, 32, -96)), tuple(rz(36*i+10)@V(0, 54, -150))], [4, 12, 16, .5], tuple(rz(36*i+90)@V(0, 1, 0)), 'k_plan', den=1.5, ep=.6) for i in range(10)]
    return M
def seisme():
    """le pas qui brise le sol (rayon 92) : des fissures vertes, un anneau, des eclairs qui en sortent, de la poussiere et des etincelles"""
    verdit(); M = K_(); B = M.bone; B('fentes', None, (0, 0, 0)); M.fentes('fentes', 'fentes', (0, .7, 0), rx(90), 92, 11, 21, 2.6, 2); M.box('halo', 'fentes', (150, 150, 0), (0, .4, 0), rx(90), 'k_lueur', 'n', 1, dur=1.7, t=-1.); B('onde', None, (0, 0, 0)); M.box('onde', 'onde', (190, 190, 0), (0, 1.6, 0), rx(90), 'k_disque', 'n', 1)
    for i in range(16): a = 22.5*i; o = f'poussiere_{i+1}'; c = pol(a, 7, 70+8*(i%2)); B(o, None, c); M.nuage(o, o, c, 15+4*(i%3), 700+i, 'k_poudre', k=3)
    for i in range(12): a = 30*i+12; c = pol(a, 0, 24+18*(i%3)); M.langue(f'eclair_{i+1}', None, [tuple(c), tuple(c+V(1.5, 13, 0)), tuple(c+V(-1.5, 27, 0)), tuple(c+V(1, 42, 0))], [7, 6, 3.4, .3], tuple(pol(a, 0, 1)), 'k_plan', croix=.8, den=2, ep=.7)
    for i, c in enumerate(ETINCELLES): o = f'etincelle_{i+1}'; B(o, None, c); q = 1.6+.5*(i%4); M.box(o, o, (q, q, q), c, fromE((31*i, 47*i, 0)), 'k_vif', 'nsewud', 2, t=.5)
    return M
def griffes():
    """trois grandes griffures qui volent (vers -Z) : le fil brillant, la lame verte, leur trainee, des eclats"""
    M = K_(); B = M.bone; r = RS(8)
    for j, (x, y, z, R, a, l) in enumerate(((-17, -3, 5, 40, -16, 13), (0, 3, -4, 48, -11, 16), (17, -1, 6, 40, -6, 13))):
        o = f'griffe_{j+1}'; B(o, None, (x, y, z)); F = rz(90+a); C = (x, y, z+R*.72); M.croissant(o, o, R, 2.6, l, 'k_corps', 'k_vif', 'k_filet', 128, C, F, 4.4, 3)
        for i in range(7): b = math.radians(-54+18*i); c = V(*C)+F@V(R*.86*math.sin(b), 0, -R*.86*math.cos(b)); l_ = r.uniform(26, 56); M.langue(f'trainee_{j+1}_{i+1}', o, [tuple(c), tuple(c+V(0, r.uniform(-2, 2), l_*.4)), tuple(c+V(0, r.uniform(-3, 3), l_*.75)), tuple(c+V(0, r.uniform(-3, 3), l_))], [7, 6, 3.4, .3], (1, 0, 0), 'k_plan', croix=.4, den=2, ep=.6)
    for i in range(18): c = V(r.uniform(-34, 34), r.uniform(-38, 38), 6); o = f'eclat_{i+1}'; B(o, None, c); q = r.uniform(1.4, 3.4); M.box(o, o, (q, q, q*r.uniform(1, 2.6)), c, fromE(r.uniform(-40, 40, 3)), 'k_vif', 'nsewud', 2, t=.4)
    return M
COTES = [(i, s_, f'cote_{i+1}_{"dg"[s_ < 0]}') for i in range(6) for s_ in (1, -1)]
def fossile():
    """la cage fossile : le squelette d'un ancetre sort de terre, ses cotes se referment, son crane surveille ; fissures vertes"""
    verdit(); M = K_(); B = M.bone; B('fentes', None, (0, 0, 0)); M.fentes('fentes', 'fentes', (0, .7, 0), rx(90), 66, 10, 31, 2.2, 2); os_ = lambda n, b, p, q, e0, e1, **k: M.bar(n, b, V(*p), V(*q), e0, e1, 'k_os', ext=.8, **k); B('echine', None, (0, 0, 0))
    for i in range(11):
        z = -46+9.2*i; y = 62+7*math.sin(math.pi*(i+1.5)/13); M.rond(f'vertebre_{i+1}', 'echine', (0, y, z), (9.4, 8.6, 7.6), rx(6*(5-i)), 'k_os', .26, 1, t=.2*(i%2)); M.box(f'epine_{i+1}', 'echine', (2.6, 10-.35*abs(i-5), 4.4), (0, y+7.6, z+1.4), rx(-16), 'k_os', 'nsewud', 2, t=.4); M.box(f'epine_{i+1}b', 'echine', (1.7, 5.4, 2.8), (0, y+13.4-.35*abs(i-5), z+3), rx(-22), 'k_os', 'nsewud', 2, t=.6)
    for i, s_, o in COTES:
        z = -36+14.4*i; k = 1-.05*abs(i-2.5); B(o, None, (24*s_, 0, z)); P_ = [(24*s_*k, -12, z+3), (32*s_*k, 14, z+1.5), (35*s_*k, 30, z), (31*s_*k, 46, z-.5), (20*s_*k, 58, z), (5*s_, 64, z)]; e = (4.2, 5.6, 6.2, 5.8, 5.0, 4.4)
        for j in range(5): M.bar(f'{o}_{j+1}', o, V(*P_[j]), V(*P_[j+1]), e[j]*.92, e[j+1]*.80 if j < 4 else 4, 'k_os', ext=1.4, t=.3*((i+j)%2)-.2)
    C = V(0, 58, -66); B('crane', None, V(0, 58, -44)); q = lambda n, c, T9, e=(0, 0, 0), a=.2, b='crane', **p: M.rond(n, b, C+V(*c), T9, fromE(e), 'k_os', a, 1, **p)
    [os_(f'cou_{j}', 'crane', C+V(0, 3-1.5*j, 22-7*j), C+V(0, 2-1.5*j, 16-7*j), 8, 8, t=.2*(j%2)) for j in range(3)]; q('voute', (0, 6, -2), (25, 13, 20), t=.3); q('arcade_d', (11.6, 9.6, -10), (5.4, 5, 11), (0, -8, -8), t=.5); q('arcade_g', (-11.6, 9.6, -10), (5.4, 5, 11), (0, 8, 8), t=.5); q('museau', (0, 3.4, -23), (17.4, 9.6, 26), (3, 0, 0)); q('bout', (0, 2, -37.4), (13.4, 9, 7.4), t=.2); q('joue_d', (10.6, -.6, -6), (4, 9, 15), t=-.2); q('joue_g', (-10.6, -.6, -6), (4, 9, 15), t=-.2)
    for s_ in (1, -1): M.box(f'orbite_{s_}', 'crane', (2.2, 6, 7), C+V(12.4*s_, 4.6, -8.4), rx(10), 'k_basalte', 'nsewud', 3, t=-1); M.box(f'oeil_{s_}', 'crane', (2.8, 3.2, 3.4), C+V(12.6*s_, 4.6, -9), rx(45), 'k_vif', 'nsewud', 4, t=1); M.box(f'regard_{s_}', 'crane', (17, 17, 0), C+V(14*s_, 4.6, -9), ry(90), 'k_lueur', 'n', 1.5, rayons=6); M.box(f'narine_{s_}', 'crane', (1.8, 3, 4), C+V(7.8*s_, 4.4, -32), rx(20), 'k_basalte', 'nsewud', 3, t=-1)
    B('machoire', 'crane', C+V(0, -6, 2)); q('mandibule', (0, -14.6, -18), (15, 5, 32), (-22, 0, 0), b='machoire', t=-.1); q('menton', (0, -21.6, -34), (11.6, 5, 6), (-22, 0, 0), b='machoire'); [q(f'charniere_{s_}', (9.4*s_, -6, -2), (4, 11, 8), (-12, 0, 0), b='machoire', t=-.2) for s_ in (1, -1)]
    for i in range(7):
        for s_ in (1, -1): z = -12-4.1*i; h_ = (4.4, 6.4, 7.8, 6.2, 7.4, 5.6, 5)[i]; x = 7.6*s_-.35*i*s_; M.box(f'dent_h{i}{s_}', 'crane', (2.2, h_, 2.4), C+V(x, -1-h_/2, z), rz(-4*s_), 'k_os', 'nsewud', 2, t=1.2); M.box(f'dent_h{i}{s_}b', 'crane', (1.3, h_*.4, 1.4), C+V(x, -1-h_*1.1, z), rz(-4*s_), 'k_os', 'nsewud', 2, t=1.5); c = C+V(0, -6, 2)+rx(-22)@V(6.2*s_-.3*i*s_, -5+h_*.34, z-4); M.box(f'dent_b{i}{s_}', 'machoire', (2, h_*.8, 2.2), c, rx(-22), 'k_os', 'nsewud', 2, t=1.1)
    for i, c in enumerate(BRAISES_C): o = f'etincelle_{i+1}'; B(o, None, c); q_ = 1.2+.35*(i%4); M.box(o, o, (q_, q_, q_), c, fromE((31*i, 47*i, 0)), 'k_vif', 'nsewud', 2, t=.5)
    for i in range(12): a = 30*i+10; o = f'poussiere_{i+1}'; c = pol(a, 6, 40+6*(i%2)); B(o, None, c); M.nuage(o, o, c, 13+3*(i%3), 740+i, 'k_poudre', k=2)
    return M
def meteorite():
    """la meteorite (rayon 27, elle tombe vers -Z) : roche en fusion, flammes couchees vers l'arriere, eclats, fumee"""
    M = K_(); B = M.bone; r = RS(15); B('roche', None, (0, 0, 0))
    for i in range(20): y = 1-2*(i+.5)/20; a = math.radians(137.5*i); q = math.sqrt(1-y*y); d = V(q*math.sin(a), y, q*math.cos(a)); t = r.uniform(17, 26); M.box(f'roche_{i+1}', 'roche', (t, t*r.uniform(.8, 1.1), t*r.uniform(.8, 1.1)), d*(15+r.uniform(-1, 3)), fromE(r.uniform(-50, 50, 3)), 'a_croute', 'nsewud', 1.4, maille=6.5, chaud=.35 if d[2] < -.2 else .0)
    M.rond('noyau', 'roche', (0, 0, 0), (32, 32, 32), fromE((20, 30, 10)), 'a_croute', .2, 2, maille=7., chaud=.2); B('front', None, (0, 0, -18)); [M.box(f'front_{j}', 'front', (96, 96, 0), (0, 0, -8), (I3, ry(90), rx(90))[j], 'k_feul', 'n', .8, rayons=10, dur=1.4) for j in range(3)]; B('voile', None, (0, 0, 0))
    for j, (R0, n, L0, w) in enumerate(((24, 9, 120, 24), (19, 8, 165, 19), (29, 10, 82, 18))):
        for i in range(n):
            a = 360/n*i+17*j; l = L0*r.uniform(.78, 1.2); F = rz(a); p = lambda q, z, e=0: tuple(rz(a+e)@V(0, q, z)); P_ = [p(R0*.72, -20), p(R0*1.18, 6, 5), p(R0*.92, 6+l*.36, 14), p(R0*.6, 6+l*.7, 4), p(R0*.22, 6+l, 16)]
            if j == 2: M.filet(f'nappe_{i+1}', 'voile', P_, [4, w, w*.9, w*.6, .5], tuple(F@V(1, 0, 0)), 'k_feuf', 9., 1.2, croix=False)
            else: M.langue(f'flamme_{j+1}_{i+1}', None, P_, [6, w, w*.95, w*.6, .5], tuple(F@V(1, 0, 0)), 'k_feu', croix=.55, den=1.2, ep=1.2)
    for i in range(18): c = rz(137.5*i)@V(0, 24+16*((i*7)%10)/10, 0); o = f'eclat_{i+1}'; B(o, None, c); t = r.uniform(2.6, 7); M.box(o, o, (t, t, t), c, fromE(r.uniform(-60, 60, 3)), 'a_croute' if i%2 else 'k_braise', 'nsewud', 2, maille=3., chaud=.3); M.bar(o+'_t', o, c, c+V(0, 0, t*3.4), t*.5, .5, 'k_braise', t=-.4)
    for i in range(10): c = rz(137.5*i)@V(0, 6+14*((i*3)%10)/10, 0); o = f'fumee_{i+1}'; B(o, None, c); M.nuage(o, o, c, 34, 760+i, 'k_fumee', k=3)
    return M
def tornade():
    """la tornade de feu (172 de haut) : des bras de flammes qui montent en s'ouvrant, un coeur clair, une couronne au sol, des braises et de la fumee"""
    M = K_(); B = M.bone; r = RS(18)
    for j, (n, k_, w, m, tr) in enumerate(((6, 1., 21, 'k_feug', 1.15), (5, .66, 15, 'k_feuf', 1.6))):
        B(f'bras_{j+1}', None, (0, 0, 0)); [M.filet(f'bras_{j+1}_{i+1}', f'bras_{j+1}', [tuple(pol(360/n*i+20*j+360*tr*u, H_*u+2, rayon(u)*k_)) for u in np.linspace(0, 1, 13)], [w*.5, w*.9, w*1.1, w*1.3, w*1.35, w*1.1, w*.4], lambda q: V(q[0], .001, q[2]), m, 9., 1.3, croix=False) for i in range(n)]
    B('ronde', None, (0, 0, 0)); B('pied', None, (0, 0, 0)); B('haut', None, (0, H_, 0))
    for i in range(24): u = (i+.5)/24; a = 137.5*i; c = V(*pol(a, H_*u*.96, rayon(u)*.98)); t_ = V(*pol(a+90, 0, 1)); M.langue(f'langue_{i+1}', 'ronde', [tuple(c), tuple(c+t_*9+V(0, 7, 0)), tuple(c+t_*16+V(0, 18, 0)+V(*pol(a, 0, 5))), tuple(c+t_*20+V(0, 31, 0)+V(*pol(a, 0, 9)))], [9, 12, 7, .4], tuple(pol(a, 0, 1)), 'k_feu', croix=.7, den=1.4, ep=1.1)
    B('coeur', None, (0, 0, 0)); [M.box(f'coeur_{j}', 'coeur', (46, 190, 0), (0, 92, 0), ry(60*j), 'k_feul', 'n', .8, dur=2.2, t=.2) for j in range(3)]; B('sol', None, (0, 0, 0)); M.box('sol', 'sol', (130, 130, 0), (0, .8, 0), rx(90), 'k_feul', 'n', 1, dur=1.6)
    for i in range(18): a = 20*i+r.uniform(-6, 6); q = r.uniform(24, 46); l = r.uniform(14, 34); M.langue(f'couronne_{i+1}', 'pied', [tuple(pol(a, 0, q)), tuple(pol(a+7, l*.4, q+3)), tuple(pol(a+16, l*.75, q+1)), tuple(pol(a+26, l, q-4))], [11, 12, 7, .4], tuple(pol(a, 0, 1)), 'k_feu', croix=.7, den=1.4, ep=1.1)
    for i in range(30): o = f'braise_{i+1}'; B(o, None, (0, 0, 0)); t = r.uniform(1.6, 4.2); M.box(o, o, (t, t, t), (0, 0, 0), fromE(r.uniform(-60, 60, 3)), 'k_braise', 'nsewud', 2, t=.3)
    for i in range(12): a = 30*i; o = f'fumee_{i+1}'; c = V(*pol(a, H_+6+7*(i%3), 40+9*(i%2))); B(o, 'haut', c); M.nuage(o, o, c, 22+4*(i%3), 780+i, 'k_fumee', k=3)
    return M
def lames():
    """deux lames de feu croisees que lancent les ailes (vers -Z) ; chacune se dessine aussi toute seule"""
    M = K_(); B = M.bone; r = RS(21)
    for j, a in enumerate((34, -34)):
        o = f'lame_{j+1}'; B(o, None, (0, 0, 0)); F = rz(a); C = (0, 0, 40+3*j); M.croissant(o, o, 58, 3.2, 21, 'k_corpsf', 'k_braise', 'k_feuf', 132, C, F, 5., 2.4); M.box(f'lueur_{j+1}', o, (110, 44, 0), (0, 0, -13+3*j), F, 'k_feul', 'n', 1, dur=1.5, t=-.3)
        for i in range(6): b = math.radians(-55+22*i); c = V(*C)+F@V(50*math.sin(b), 0, -50*math.cos(b)); l = r.uniform(26, 58); M.langue(f'trainee_{j+1}_{i+1}', o, [tuple(c), tuple(c+V(r.uniform(-3, 3), r.uniform(-2, 5), l*.4)), tuple(c+V(r.uniform(-4, 4), r.uniform(0, 8), l*.72)), tuple(c+V(r.uniform(-5, 5), r.uniform(3, 12), l))], [12, 11, 6.4, .4], tuple(F@V(0, 1, 0)), 'k_feu', croix=.6, den=1.6, ep=1.)
        for i in range(12): c = F@V(-50+100*(i+.5)/12, r.uniform(-7, 7), 0); q = f'braise_{j+1}_{i+1}'; B(q, o, c); t = r.uniform(1.4, 3.6); M.box(q, q, (t, t, t), c, fromE(r.uniform(-50, 50, 3)), 'k_braise', 'nsewud', 2, t=.4)
    return M
def braise():
    """un rocher en feu qui tombe (vers -Z), 16 de large"""
    M = K_(); B = M.bone; r = RS(24); B('roche', None, (0, 0, 0)); [M.box(f'roche_{i+1}', 'roche', (t, t*.9, t), r.uniform(-3, 3, 3), fromE(r.uniform(-50, 50, 3)), 'a_croute', 'nsewud', 2, maille=4., chaud=.25) for i, t in enumerate((13, 12, 11, 10))]; B('front', None, (0, 0, 0)); [M.box(f'front_{j}', 'front', (38, 38, 0), (0, 0, -2), (I3, ry(90))[j], 'k_feul', 'n', 1.2, rayons=6) for j in range(2)]
    for i in range(8): a = 45*i; l = r.uniform(34, 66); p = lambda q, z, e=0: tuple(rz(a+e)@V(0, q, z)); M.langue(f'flamme_{i+1}', None, [p(5, -6), p(8.6, 4), p(6, 4+l*.45, 14), p(1.5, 4+l, 6)], [3, 11, 8, .4], tuple(rz(a)@V(1, 0, 0)), 'k_feu', croix=.5, den=1.6, ep=.9)
    return M
def gerbe():
    """la gerbe de feu d'un impact au sol (rayon 32) : un anneau, des langues qui jaillissent, des debris, de la fumee"""
    M = K_(); B = M.bone; r = RS(25); B('sol', None, (0, 0, 0)); M.box('sol', 'sol', (92, 92, 0), (0, .8, 0), rx(90), 'k_feul', 'n', 1, dur=1.4, rayons=10); B('onde', None, (0, 0, 0)); M.box('onde', 'onde', (110, 110, 0), (0, 1.4, 0), rx(90), 'k_feud', 'n', 1)
    for i in range(18): a = 20*i+r.uniform(-6, 6); q = 4+6*(i%3); l = r.uniform(26, 52)*(1-.12*(i%3)); M.langue(f'jet_{i+1}', None, [tuple(pol(a, 0, q)), tuple(pol(a, l*.45, q+5)), tuple(pol(a+5, l*.8, q+13)), tuple(pol(a+9, l, q+23))], [10, 12, 8, .4], tuple(pol(a+90, 0, 1)), 'k_feu', croix=.7, den=1.5, ep=1.)
    for i, c in enumerate(DEBRIS): t = r.uniform(2, 5); o = f'debris_{i+1}'; B(o, None, c); M.box(o, o, (t, t, t), c, fromE(r.uniform(-60, 60, 3)), ('a_croute', 'k_braise', 'k_basalte')[i%3], 'nsewud', 2, maille=2.6)
    for i in range(8): a = 45*i+20; o = f'fumee_{i+1}'; c = V(*pol(a, 10, 14)); B(o, None, c); M.nuage(o, o, c, 17, 800+i, 'k_fumee', k=2)
    return M
PENTE = ((84, 0), (70, 15), (57, 31), (45, 48), (34, 64), (25, 77))
def volcan():
    """le volcan qui sort de terre (rayon 84, 77 de haut) : un cone de basalte, des coulees, une fontaine de lave, des bombes, un panache"""
    M = K_(); B = M.bone; r = RS(27); B('cone', None, (0, 0, 0)); n = 18
    for j in range(5):
        (R0, y0), (R1, y1) = PENTE[j], PENTE[j+1]; m = n-2*j
        for i in range(m): a = 360/m*i+11*j; q = r.uniform(-2, 3); p0, p1 = V(*pol(a, y0-4, R0+q)), V(*pol(a, y1+2, R1+q)); w = 2*math.pi*R0/m*1.22; d = p1-p0; h_ = np.linalg.norm(d); d = d/h_; out = V(*pol(a, 0, 1)); x = norm(np.cross(d, out)); F = np.stack([x, d, np.cross(x, d)], 1); M.box(f'flanc_{j+1}_{i+1}', 'cone', (w, h_*1.12, 11+r.uniform(-2, 5)), (p0+p1)/2, F@rz(r.uniform(-5, 5)), 'k_basalte', 'nsewud', 1, t=r.uniform(-.7, .9))
    M.collier('levre', 'cone', (0, 78, 0), rx(-90), 28, 8, 8, 'k_basalte', 14, t=1.); B('lave', 'cone', (0, 78, 0)); M.box('lac', 'lave', (50, 50, 0), (0, 78, 0), rx(90), 'a_flaque', 'n', 1.5); M.box('lac_l', 'lave', (120, 120, 0), (0, 84, 0), rx(90), 'k_feul', 'n', 1, dur=1.5)
    for i in range(6):
        a = 60*i+r.uniform(-12, 12); P_ = [V(*pol(a+6*math.sin(2.2*j+i), y+3.2, R+5.5)) for j, (R, y) in enumerate(reversed(PENTE))][:4+(i%3)]
        for j in range(len(P_)-1): M.bar(f'coulee_{i+1}_{j+1}', 'cone', P_[j], P_[j+1], 5.4, 9.5+1.6*j, 'a_lave', up=tuple(pol(a, .5, 1)), ext=2.4, t=-.8-.35*j)
    for j in range(3): B(f'fontaine_{j+1}', None, (0, 76, 0))
    for i in range(16): a = 22.5*i; q = (6, 17, 30)[i%3]; h_ = (96, 74, 50)[i%3]*r.uniform(.85, 1.15); M.langue(f'jet_{i+1}', f'fontaine_{i%3+1}', [tuple(pol(a, 76, 7)), tuple(pol(a, 76+h_*.55, 7+q*.35)), tuple(pol(a, 76+h_*.95, 7+q*.75)), tuple(pol(a, 76+h_*(.98, .84, .66)[i%3], 7+q*1.25))], [15, 13, 10, 1.2], tuple(pol(a+90, 0, 1)), 'k_feu', croix=.8, den=1.2, ep=1.6)
    [M.box(f'colonne_{j}', 'fontaine_1', (17, 92, 17), (0, 118, 0), ry(45*j), 'a_lave', 'nsewud', 1, t=.6) for j in range(2)]; [M.box(f'lueur_{j}', 'fontaine_1', (130, 170, 0), (0, 128, 0), ry(60*j), 'k_feul', 'n', .6, dur=1.6) for j in range(3)]
    for i in range(8): o = f'bombe_{i+1}'; B(o, None, (0, 84, 0)); t = r.uniform(6, 11); M.box(o, o, (t, t, t), (0, 84, 0), fromE(r.uniform(-60, 60, 3)), 'a_croute', 'nsewud', 2, maille=3.4, chaud=.3); [M.box(f'{o}_l{j}', o, (t*2.6, t*2.6, 0), (0, 84, 0), (I3, ry(90))[j], 'k_feul', 'n', 1.2, dur=1.2) for j in range(2)]
    for i in range(16): o = f'panache_{i+1}'; B(o, None, (0, 150, 0)); M.nuage(o, o, (0, 150, 0), 40, 820+i, 'k_fumee', k=3)
    return M
# ------------------------------------------------------------------ les gestes
un = lambda q: min(1., max(0., q)); tour1 = lambda t, L_, i: (t/L_+.618*i)%1; vu = lambda k: max(.02, k)
def rugit(t):
    g = G(t); e = sm(0, .08, t)*(1-sm(1.02, 1.28, t)); k = vu(snap(un(t/.2))*(1-sm(1.0, 1.26, t))); g.taille('cone', k, k, vu(snap(un(t/.24)))); flamboie(g, part('souffle', 10), t, 1.3, 2, 5, .08, 5)
    for j in range(9):
        u = (t-.075*j)/.62; o = f'onde_{j+1}'
        if 0 < u < 1: k = (5+68*u)/34; g.bouge(o, 0, 0, -8-178*u**.9); g.taille(o, k, k, vu((.35+1.2*u)*(1-sm(.8, 1., u)))); g.tourne(o, 0, 0, 40*u*(-1)**j)
        else: g.taille(o, .02)
    for i, (c, d, l) in enumerate(TRAITS): v = tour1(t, .34, i); o = f'trait_{i+1}'; g.bouge(o, *(d*(100*v-46))); g.taille(o, vu(e*sin(math.pi*v)**.6))
    return g.fin()
def file_g(t):
    g = G(t); L_ = .4
    for j in range(3): flamboie(g, part(f'trainee_{j+1}', 7), t, L_, 2.4, 6, .16, 1); k = 1+.03*S_(t, L_, 1, 2*j); g.taille(f'griffe_{j+1}', k, k, 1)
    for i in range(18): v = tour1(t, L_, i); o = f'eclat_{i+1}'; g.bouge(o, 0, 0, 74*v-16); g.tourne(o, 300*v, 0, 160*v); g.taille(o, vu(sin(math.pi*v)))
    return g.fin()
def frappe_q(t):
    g = G(t); k = vu(.08+.92*snap(un(t/.18))); g.taille('fentes', k, 1, k); g.bouge('fentes', 0, -2.4*sm(1.25, 1.55, t), 0); k = vu(.10+.95*snap(un(t/.42))); g.taille('onde', k, 1, k); g.bouge('onde', 0, -4*sm(.30, .44, t), 0); t > .44 and g.taille('onde', .02)
    for i in range(12): a = .03+.035*(i%3); h_ = snap(un((t-a)/.1))*(1-sm(a+.2, a+.5, t)); o = f'eclair_{i+1}'; g.taille(o, 1 if h_ > .03 else .02, vu(1.25*h_), 1); g.tourne(o+'_b', 8*sin(30*t+i), 0, 8*cos(27*t+i))
    for i in range(16): u = un((t-.03-.02*(i%4))/1.05); o = f'poussiere_{i+1}'; g.bouge(o, *pol(22.5*i, 13*u, 34*snap(u)-26)); g.taille(o, vu((.3+1.*snap(un(u*2.2)))*(1-sm(.5, 1., u)))); g.tourne(o, 0, 70*u, 0)
    for i, c in enumerate(ETINCELLES): u = un(t/.95); d = c*V(1, 0, 1); d = d/np.linalg.norm(d); w = 90+14*(i%5); o = f'etincelle_{i+1}'; g.bouge(o, *(d*34*u+V(0, w*u*.95-105*u*u, 0))); g.tourne(o, 500*t, 380*t, 0); g.taille(o, vu(snap(un(t/.1))*(1-sm(.6, .95, t))))
    return g.fin()
def ossature(g, haut, ouvre, gueule, tete=(0, 0, 0)): [g.bouge(o, 0, haut, 0) for o in ['echine', 'crane']+[c[2] for c in COTES]]; [g.tourne(o, 0, 0, -ouvre*s_) for i, s_, o in COTES]; g.tourne('machoire', gueule, 0, 0); g.tourne('crane', *tete)
def bouffees(g, u): [(g.bouge(o, *pol(30*i+10, 12*u, 26*snap(u)-14)), g.taille(o, vu((.35+.95*snap(un(u*2)))*(1-sm(.45, 1., u))))) for i, o in enumerate(part('poussiere', 12))]
def sort_c(t):
    g = G(t); ossature(g, -84*(1-snap(un(t/.30))), 52*(1-hit(un((t-.28)/.2))), float(kf([(0, 0), (.3, -18), (.48, 20, hit), (.55, 8)], t)), (18*(1-sm(.2, .5, t)), 0, 0)); bouffees(g, un(t/.55)); k = vu(.1+.9*snap(un(t/.2))); g.taille('fentes', k, 1, k); [g.taille(o, .02) for o in part('etincelle', 14)]; return g.fin()
def tient_c(t):
    g = G(t); L_ = 1.6; ossature(g, 0, 1.4*S_(t, L_, 2)-.8, 5+7*S_(t, L_, 2, .6), (3*S_(t, L_, 2), 9*S_(t, L_), 2*S_(t, L_, 1, 1))); [g.taille(o, .02) for o in part('poussiere', 12)]
    for i, o in enumerate(part('etincelle', 14)): v = tour1(t, L_, i); g.bouge(o, 3*sin(7*v+i), 40*v-24, 3*cos(7*v+i)); g.taille(o, vu(sin(math.pi*v)))
    return g.fin()
def brise_c(t): g = G(t); ossature(g, -88*sm(.10, .5, t)**1.4, 60*sm(0, .26, t), 8-26*sm(0, .2, t), (-20*sm(0, .4, t), 0, 0)); bouffees(g, un((t-.05)/.45)); g.bouge('fentes', 0, -2.4*sm(.2, .5, t), 0); [g.taille(o, .02) for o in part('etincelle', 14)]; return g.fin()
def tombe_m(t):
    g = G(t); L_ = 1.; g.tourne('roche', 0, 0, 360*t/L_); g.tourne('voile', 0, 0, -360*t/L_); flamboie(g, part('flamme_1', 9), t, L_, 3, 8, .16, 4); flamboie(g, part('flamme_2', 8), t, L_, 3, 9, .2, 3); k = 1+.06*S_(t, L_, 4); g.taille('front', k); g.tourne('front', 0, 0, 90*t/L_)
    for i, o in enumerate(part('eclat', 18)): v = tour1(t*2, L_, i); q = 1+.5*v; c = rz(137.5*i)@V(0, 12*v, 0); g.bouge(o, c[0], c[1], 150*v-24); g.tourne(o, 0, 0, 200*v); g.taille(o, vu(q*sin(math.pi*v)**.7))
    for i, o in enumerate(part('fumee', 10)): v = (t/L_+i/10)%1; c = rz(137.5*i)@V(0, 16*v, 0); g.bouge(o, c[0], c[1], 74+150*v); g.tourne(o, 60*v, 90*v, 0); g.taille(o, vu((.45+.9*v)*sm(0, .16, v)*(1-sm(.74, 1., v))))
    return g.fin()
def tombe_b(t): g = G(t); L_ = .5; g.tourne('roche', 360*t/L_, 0, 0); flamboie(g, part('flamme', 8), t, L_, 5, 12, .18, 2); k = 1+.08*S_(t, L_, 2); g.taille('front', k); return g.fin()
def jaillit_g(t):
    g = G(t); fin = 1-sm(.42, .84, t); k = vu((.2+.95*snap(un(t/.14)))*fin); g.taille('sol', k, 1, k); k = vu(.12+.95*snap(un(t/.34))); g.taille('onde', k, 1, k); g.bouge('onde', 0, -4*sm(.24, .36, t), 0); t > .36 and g.taille('onde', .02)
    for i, o in enumerate(part('jet', 18)): a = .015*(i%3); h_ = snap(un((t-a)/.15))*(1-sm(.30+.05*(i%3), .74, t)); g.taille(o, vu(.45+.65*h_ if h_ > .03 else 0), vu(1.2*h_), 1); c = pol(20*i, 0, 1); g.tourne(o, 9*sin(26*t+i), 0, 9*cos(22*t+i)); g.tourne(o+'_b', 14*sin(30*t+2*i), 0, 14*cos(28*t+2*i)); g.bouge(o, *(c*9*snap(un(t/.5))))
    for i, c in enumerate(DEBRIS): u = un(t/.8); d = c*V(1, 0, 1); d = d/np.linalg.norm(d); o = f'debris_{i+1}'; w = 74+16*(i%4); g.bouge(o, *(d*(30+4*(i%5))*u+V(0, w*u*.9-92*u*u, 0))); g.tourne(o, 520*t, 400*t, 0); g.taille(o, vu(snap(un(t/.08))*(1-sm(.6, .82, t))))
    for i, o in enumerate(part('fumee', 8)): u = un((t-.12)/.78); g.bouge(o, *pol(45*i+20, 44*u, 14*u)); g.tourne(o, 40*u, 80*u, 0); g.taille(o, vu((.3+1.05*snap(u))*sm(0, .12, u)*(1-sm(.5, 1., u))))
    return g.fin()
def tourne_t(t):
    g = G(t); L_ = 1.; g.tourne('bras_1', 0, -360*t/L_, 0); g.tourne('bras_2', 0, -720*t/L_, 0); g.tourne('ronde', 0, -360*t/L_, 0); g.tourne('pied', 0, -360*t/L_, 0); g.tourne('haut', 0, -180*t/L_, 0); g.tourne('coeur', 0, -60*t/L_, 0); g.tourne('sol', 0, -360*t/L_, 0); k = 1+.05*S_(t, L_, 2); g.taille('bras_1', k, 1, k); k = 1+.06*S_(t, L_, 3, 1); g.taille('bras_2', k, 1, k)
    flamboie(g, part('langue', 24), t, L_, 6, 14, .22, 3); flamboie(g, part('couronne', 18), t, L_, 6, 14, .24, 3); [g.taille(o, 1+.10*S_(t, L_, 2, i)) for i, o in enumerate(part('fumee', 12))]
    for i, o in enumerate(part('braise', 30)): v = tour1(t, L_, i); q = rayon(v)*(1.05+.5*((i*7)%10)/10); g.bouge(o, *pol(137.5*i-520*v, H_*1.04*v, q)); g.tourne(o, 400*v, 300*v, 0); g.taille(o, vu(sin(math.pi*v)**.6))
    return g.fin()
def file_l(t):
    g = G(t); L_ = .4
    for j in range(2):
        flamboie(g, part(f'trainee_{j+1}', 6), t, L_, 3, 9, .2, 1); g.taille(f'lame_{j+1}', 1+.02*S_(t, L_, 1, j))
        for i, o in enumerate(part(f'braise_{j+1}', 12)): v = tour1(t, L_, i+5*j); g.bouge(o, 0, 8*v, 84*v-14); g.tourne(o, 300*v, 200*v, 0); g.taille(o, vu(sin(math.pi*v)))
    return g.fin()
def bombes(g, t, L_, k=1.):
    for i, c in enumerate(BOMBES): v = tour1(t, L_, i); o = f'bombe_{i+1}'; d = c*V(1, 0, 1); g.bouge(o, *(d*1.45*v+V(0, (150+26*(i%3))*v-250*v*v, 0))); g.tourne(o, 500*v, 360*v, 0); g.taille(o, vu(k*sm(0, .08, v)*(1-sm(.86, 1., v))))
def panache(g, t, L_, k=1.):
    for i, o in enumerate(part('panache', 16)): v = (t/L_+i/16)%1; a = 137.5*i+50*v; q = (4+42*v)*(.35+.65*((i*7)%10)/10); g.bouge(o, *pol(a, -6+118*v, q)); g.tourne(o, 30*v, 90*v, 0); g.taille(o, vu(k*(.55+.95*v)*sm(0, .10, v)*(1-sm(.80, 1., v))))
def fontaine(g, t, L_, k=1.):
    for j in range(3): w = 1+.05*S_(t, L_, 5, j); g.taille(f'fontaine_{j+1}', vu(k*w), vu(k*(1+.13*S_(t, L_, 4+j, 2*j))), vu(k*w))
    flamboie(g, part('jet', 16), t, L_, 3, 8, .18, 6)
def surgit_v(t):
    g = G(t); u = snap(un(t/.42)); g.bouge('cone', 0, -86*(1-u)+5*sin(math.pi*un((t-.3)/.3)), 0); g.tourne('cone', 1.6*sin(60*t)*(1-u), 0, 1.6*cos(53*t)*(1-u)); k = snap(un((t-.32)/.2)); fontaine(g, t, .8, k*(1.25-.25*sm(.5, .75, t))); bombes(g, t, .8, k); panache(g, t, 2., sm(.4, .8, t)); return g.fin()
def crache_v(t): g = G(t); L_ = 2.; fontaine(g, t, L_); bombes(g, 2*t, L_); panache(g, t, L_); g.taille('lave', 1+.04*S_(t, L_, 3)); return g.fin()
MODELES = dict(jura_roar=(cri, 1024, anim(rugit=(1.3, False, rugit, 20)), CLAIR), jura_claw=(griffes, 1024, anim(file=(.4, True, file_g, 20)), CLAIR), jura_quake=(seisme, 1024, anim(frappe=(1.6, False, frappe_q, 20)), CLAIR), jura_cage=(fossile, 1024, anim(sort=(.55, False, sort_c, 24), tient=(1.6, True, tient_c, 10), brise=(.5, False, brise_c, 20)), CLAIR), jura_meteor=(meteorite, 1024, anim(tombe=(1., True, tombe_m, 20)), CLAIR),
    ptero_twister=(tornade, 1024, anim(tourne=(1., True, tourne_t, 20)), CLAIR), ptero_blades=(lames, 1024, anim(file=(.4, True, file_l, 20)), CLAIR), ptero_ember=(braise, 512, anim(tombe=(.5, True, tombe_b, 16)), CLAIR), ptero_burst=(gerbe, 1024, anim(jaillit=(.9, False, jaillit_g, 20)), CLAIR), ptero_volcano=(volcan, 2048, anim(surgit=(.8, False, surgit_v, 20), crache=(2., True, crache_v, 15)), CLAIR))
