"""Les fils de Doflamingo : balles de fil, cinq fils tranchants, lance tressee chauffee a blanc, croix de marionnettiste, cage a oiseaux, aiguille. Fils blancs et roses torsades dans une legere gaine transparente."""
from acier import *
FIL = hx('4a0b2e 8f1f5c c92f7c ff6fb5 ffaad4 ffdcec ffffff'); BLA = hx('8a4a6c c98aac f0c4da fbe6f0 ffffff'); CHA = hx('a02a10 e8541c ff8a3a ffc06a ffe8b0 fffdf0'); LAQ = hx('22070c 420f16 6a1a22 922c30 b84a44')
Y.update(f_blanc=(BLA, 1, 'torsade'), f_rose=(FIL, 1, 'torsade'), f_chaud=(CHA, 1, 'torsade'), f_gaine=(FIL, .24, 'coque'), f_braise=(CHA, .16, 'coque'), f_filet=(FIL, .56, 'filet'), f_feu=(CHA, .55, 'plan'), f_lueur=(FIL, .80, 'lueur'), f_lueurc=(CHA, .85, 'lueur'), f_bois=(LAQ, 1, 'os'), f_coeur=(FIL, 1, 'vif'))
pg.ALPHA |= {'f_filet', 'f_feu', 'f_lueur', 'f_lueurc'}; pg.NOSOLID |= {'f_blanc', 'f_rose', 'f_chaud', 'f_gaine', 'f_braise', 'f_filet', 'f_feu', 'f_lueur', 'f_lueurc', 'f_coeur'}
AVANT_F = pm.paint
def paint(b, f, X):
    m = b.mat
    if m not in Y or Y[m][2] != 'torsade': return AVANT_F(b, f, X)
    R, A_, _ = Y[m]; U, W, w, h = X['U'], X['V'], X['w'], X['h']; n = X['n']; M_ = len(R)-1; k = np.modf((U*.9+W*.62+seed(b.name)%5)/1.7+50)[0]; s = M_*.66+b.p.get('t', 0.)+1.1*(k < .55)-.7*(k > .86)+.35*max(n[1], 0)-.5*max(-n[1], 0); return rampe(R, np.clip(s, 0, M_)), np.ones(U.shape), np.ones(U.shape)
pm.paint = paint
class F_(L):
    def fil(s, n, bone, a, b, e=.9, mat='f_blanc', gaine=1.9, **p):
        """un brin droit : deux boites croisees et sa gaine transparente"""
        a, b = V(*a), V(*b); s.bar(n, bone, a, b, e, e, mat, ext=.12, up=(0, 1, .01), **p); gaine and s.bar(n+'_g', bone, a, b, e*gaine, e*gaine, 'f_gaine', up=(0, 1, .01))
    def brin(s, n, bone, pts, e, mat, pas=2.6, **p):
        C = courbe(pts); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; N = max(2, int(round(L_[-1]/pas))); I = np.stack([np.interp(np.linspace(0, L_[-1], N+1), L_, C[:, j]) for j in range(3)], 1); [s.bar(f'{n}_{i+1}', bone, I[i], I[i+1], e, e, mat, ext=.2*e, up=(0, 1, .01), **p) for i in range(N)]
def balle():
    M = F_(); B = M.bone; B('balle', None, (0, 0, 0)); B('queue', None, (0, 0, 5))
    for i, (z, q) in enumerate(((-6.6, 1.5), (-4.8, 2.9), (-2.6, 4.0), (0, 4.5), (2.6, 3.8), (4.6, 2.4))): [M.box(f'tour_{i+1}{j}', 'balle', (q*1.5, q*1.5, 2.5), (0, 0, z), rz(45*j+18*i), 'f_blanc' if i%2 else 'f_rose', 'nsewud', 4, t=.2*j) for j in range(2)]
    M.box('pointe', 'balle', (.9, .9, 3.4), (0, 0, -8.6), rz(45), 'f_blanc', 'nsewud', 4, t=1.); M.rond('gaine', 'balle', (0, 0, -.6), (9.4, 9.4, 13.4), rz(20), 'f_gaine', .27, 1); M.box('lueur', 'balle', (17, 17, 0), (0, 0, 1), I3, 'f_lueur', 'n', 2)
    for i in range(3): a = 120*i; M.filet(f'queue_{i+1}', 'queue', [(1.4*math.sin(math.radians(a+70*k)), 1.4*math.cos(math.radians(a+70*k)), 4+5.2*k) for k in range(6)], [2., 1.8, 1.4, 1., .4], (0, 1, .01), 'f_filet', 5., 3, croix=False)
    return M
def griffe_fils():
    """cinq fils de huit blocs, qui trainent derriere la main ; la main va de la droite vers la gauche"""
    M = F_(); M.bone('eventail', None, (0, 0, 0))
    for k in range(5):
        R_ = 126*(1-.05*(k%2)); P_ = [tuple(pol(math.degrees((1-s_)**2*.9), (k-2)*8.8*s_, R_*s_)) for s_ in np.linspace(.02, 1, 12)]; o = f'fil_{k+1}'; M.bone(o, 'eventail', (0, 0, 0)); M.brin(o, o, P_, 1.0, 'f_blanc' if k%2 == 0 else 'f_rose', 9.); M.filet(o+'_g', o, P_, [1.2, 2.6, 3.6, 4., 3.2, .4], (0, 1, 0), 'f_filet', 11., 2, noyau=0)
        for j, (r0, a1) in enumerate(((.97, 46), (.78, 34))): y = (k-2)*8.8*r0; M.filet(f'{o}_coupe{j}', o, [tuple(pol(a, y, R_*r0)) for a in np.linspace(math.degrees((1-r0)**2*.9), a1, 7)], [3.2, 2.8, 2., 1.2, .2], (0, 1, 0), 'f_filet', 13., 2, croix=False, noyau=0)
    return M
def lance():
    """un troncon de tresse (16 de long, vers -Z), la tete en feu, et l'eclatement"""
    M = F_(); B = M.bone; B('troncon', None, (0, 0, 0)); T_ = ('f_blanc', 'f_rose', 'f_chaud')
    for h in range(3): P_ = [V(2.0*math.sin(a), 2.0*math.cos(a), -16*u) for u in np.linspace(0, 1, 9) for a in [math.radians(120*h+360*u)]]; [M.bar(f'brin_{h+1}{i}', 'troncon', P_[i], P_[i+1], 2.5, 2.5, T_[h], ext=.25, up=(0, 1, .01)) for i in range(8)]
    M.box('gaine', 'troncon', (7.6, 7.6, 16), (0, 0, -8), rz(45), 'f_braise', 'ewud', 3, arete=0); B('tete', None, (0, 0, 0))
    for h in range(3): P_ = [(q*math.sin(a), q*math.cos(a), -13*u) for u in np.linspace(0, 1, 6) for q, a in [(3.4*(1-u)**.8+.2, math.radians(120*h+260*u))]]; M.brin(f'pointe_{h+1}', 'tete', P_, 2.4, T_[h], 2.6); a = math.radians(120*h+60); d = V(math.sin(a), math.cos(a), 0); M.lame(f'barbe_{h+1}', 'tete', [tuple(d*2.4+V(0, 0, -5)), tuple(d*5.6+V(0, 0, -1)), tuple(d*8.6+V(0, 0, 5))], [2.6, 2., .3], .9, tuple(np.cross(d, (0, 0, 1))), 1, 2.4)
    M.rond('coeur', 'tete', (0, 0, -4), (5.4, 5.4, 8), I3, 'f_chaud', .26, 1, t=.8); M.box('lueur', 'tete', (34, 34, 0), (0, 0, -2), I3, 'f_lueurc', 'n', 2, rayons=7); [M.box(f'lueur_{j}', 'tete', (30, 26, 0), (0, 0, 1), rz(90*j)@rx(90), 'f_lueurc', 'n', 2) for j in range(2)]
    for i in range(6): a = 60*i; d = V(math.sin(math.radians(a)), math.cos(math.radians(a)), 0); M.langue(f'flamme_{i+1}', 'tete', [tuple(d*2.6+V(0, 0, -6)), tuple(d*6+V(0, 0, 1)), tuple(d*5.4+V(0, 0, 9)), tuple(d*8+V(0, 0, 17+3*(i%2)))], [4., 5., 3.2, .3], tuple(np.cross(d, (0, 0, 1))), 'f_feu', croix=.7, ep=.5, den=2)
    r = RS(5); B('eclat_coeur', None, (0, 0, 0)); [M.box(f'eclat_coeur_{j}', 'eclat_coeur', (64, 64, 0), (0, 0, 0), (I3, ry(90), rx(90))[j], 'f_lueurc', 'n', 1, rayons=11, dur=1.3) for j in range(3)]
    for i in range(24): y = 1-2*(i+.5)/24; a = math.radians(137.5*i); q = math.sqrt(1-y*y); d = V(q*math.sin(a), y, q*math.cos(a)); o = f'rayon_{i+1}'; B(o, None, (0, 0, 0)); k = norm(np.cross(d, (.3, 1, .2))); L_ = r.uniform(34, 66); M.brin(o, o, [d*6, d*L_*.5+k*5, d*L_*.85-k*4, d*L_+k*6], 1.5, T_[i%3], 9.)
    return M
def marionnette():
    """la croix du marionnettiste, un noeud pour chaque membre, une toile derriere"""
    M = F_(); B = M.bone; B('croix', None, (0, 0, 0)); R1, R2 = ry(0), ry(90)
    for j, (L_, R_) in enumerate(((26, R1), (17, R2))): M.rond(f'barre_{j}', 'croix', (0, .8*j, 0), (L_, 2.4, 2.8), R_, 'f_bois', .22, 1); [M.box(f'lien_{j}{i}', 'croix', (1.5, 3.2, 3.6), R_@V(x*L_, .8*j, 0), R_, 'f_blanc' if i%2 else 'f_rose', 'nsewud', 4) for i, x in enumerate((-.40, -.24, .24, .40))]; [M.box(f'bout_{j}{i}', 'croix', (1.8, 3.4, 3.8), R_@V(x*L_/2, .8*j, 0), R_, 'k_or', 'nsewud', 4) for i, x in enumerate((-1, 1))]
    M.rond('moyeu', 'croix', (0, .5, 0), (4.6, 4.2, 4.6), ry(45), 'k_or', .24, 1); M.rond('joyau', 'croix', (0, 3.2, 0), (2.6, 2.6, 2.6), ry(45), 'f_coeur', .26, 1, t=.6); [M.box(f'anse_{i}', 'croix', (.9, 3.2, .9), (3.4*math.sin(a), 6.4+3.4*math.cos(a), 0), rz(-math.degrees(a)+90), 'f_blanc', 'nsewud', 4) for i, a in enumerate(np.radians(range(-120, 121, 40)))]; M.box('halo', 'croix', (46, 46, 0), (0, .6, 0), rx(90), 'f_lueur', 'n', 2, rayons=8)
    B('noeud', None, (0, 0, 0)); [M.box(f'noeud_{i}', 'noeud', (3.6, 1.4, 1.6), (0, 0, 0), fromE((0, 60*i, 20*(-1)**i)), 'f_rose' if i%2 else 'f_blanc', 'nsewud', 4) for i in range(3)]; [M.box(f'boucle_{s_}', 'noeud', (3.4, 2.4, .8), (2.8*s_, .9, 0), rz(24*s_), 'f_rose', 'nsewud', 4, t=.4) for s_ in (1, -1)]; M.rond('noeud_g', 'noeud', (0, 0, 0), (6, 4.6, 5), I3, 'f_gaine', .27, 1); return M
def cage():
    """une cote de la cage (quart de cercle de rayon 64, du sommet vers -Z puis le sol), le sommet, une ancre"""
    M = F_(); B = M.bone; N = 14; pt = lambda k: V(0, 64*math.sin(math.radians(90-94.6*k/N)), -64*math.cos(math.radians(90-94.6*k/N)))
    for k in range(N): o = f'cote_{k+1}'; B(o, None, (0, 0, 0)); M.bar(o, o, pt(k), pt(k+1), .62, .62, 'f_blanc' if k%2 else 'f_rose', ext=.05, up=(1, 0, 0), t=.3*(k%2)); M.bar(o+'_b', o, pt(k)+V(.5, 0, 0), pt(k+1)+V(-.5, 0, 0), .34, .34, 'f_rose' if k%2 else 'f_blanc', up=(1, 0, 0)); M.bar(o+'_g', o, pt(k), pt(k+1), 1.7, 1.7, 'f_gaine', up=(1, 0, 0))
    B('sommet', None, (0, 64, 0)); [M.rond(f'pelote_{i}', 'sommet', (0, 64+1.4*i, 0), (5.4-1.3*i, 2.2, 5.4-1.3*i), ry(30*i), 'f_rose' if i%2 else 'f_blanc', .24, 1) for i in range(3)]; M.rond('oeil', 'sommet', (0, 62.2, 0), (3.2, 2.4, 3.2), ry(45), 'f_coeur', .28, 1, t=.8); M.box('sommet_lueur', 'sommet', (40, 40, 0), (0, 62.6, 0), rx(90), 'f_lueur', 'n', 2, rayons=12)
    for i in range(12): a = 30*i; M.lame(f'pic_{i+1}', 'sommet', [tuple(pol(a, 65, 2.4)), tuple(pol(a, 67.2, 6)), tuple(pol(a, 72 if i%2 else 69.6, 8.4))], [1.5, 1.2, .2], .5, tuple(pol(a+90, 0, 1)), 1, 2.6)
    B('ancre', None, (0, 0, -64)); [M.box(f'ancre_{i}', 'ancre', (2.4-.4*i, .8, 2.4-.4*i), (0, .4+.75*i, -64), ry(25*i), 'f_rose' if i%2 else 'f_blanc', 'nsewud', 4) for i in range(3)]; [M.lame(f'griffe_{i}', 'ancre', [tuple(V(0, 0, -64)+pol(120*i, 1.6, .8)), tuple(V(0, 0, -64)+pol(120*i, 1.5, 2.4)), tuple(V(0, 0, -64)+pol(120*i, -.6, 3.4))], [1., .9, .2], .5, tuple(pol(120*i+90, 0, 1)), 1, 1.6) for i in range(3)]; return M
def petits():
    """un brin de 16 (vers -Z), un point de couture, l'aiguille (pointe vers -Z), la toile d'accroche"""
    M = F_(); B = M.bone; B('fil', None, (0, 0, 0)); M.box('fil', 'fil', (.9, .9, 16), (0, 0, -8), I3, 'f_blanc', 'ewud', 4); M.box('fil_b', 'fil', (.55, .55, 16), (.45, .3, -8), rz(45), 'f_rose', 'ewud', 4); M.box('fil_g', 'fil', (2.2, 2.2, 16), (0, 0, -8), rz(45), 'f_gaine', 'ewud', 3); B('point', None, (0, 0, 0)); [M.box(f'point_{j}', 'point', (.8, 5.4, .9), (0, 0, 0), rz(45+90*j), 'f_rose' if j else 'f_blanc', 'nsewud', 5) for j in range(2)]; M.box('point_n', 'point', (1.6, 1.6, 1.4), (0, 0, 0), rz(45), 'f_rose', 'nsewud', 5, t=.6)
    B('aiguille', None, (0, 0, 0)); [M.box(f'tige_{i}', 'aiguille', (q, q, 4.6), (0, 0, -11.4+4.4*i), rz(45), 'k_clair', 'nsewud', 4, t=.4) for i, q in enumerate((.5, .9, 1.2, 1.3))]; [M.box(f'chas_{i}', 'aiguille', (.6, 3.4, .8), (1.0*s_, 0, 5.6), rx(90), 'k_clair', 'nsewud', 4) for i, s_ in enumerate((1, -1))]; [M.box(f'chas_b{i}', 'aiguille', (2.6, .8, .8), (0, 0, z), I3, 'k_or', 'nsewud', 4) for i, z in enumerate((3.8, 7.4))]
    B('toile', None, (0, 0, 0)); Q = lambda a, q, z=0: (q*math.sin(math.radians(a)), q*math.cos(math.radians(a)), z)
    for i in range(8): a = 45*i+10; L_ = 15+3*(i%3); M.fil(f'rayon_{i+1}', 'toile', Q(a, 0, 0), Q(a, L_, 1.6), .8, 'f_blanc' if i%2 else 'f_rose', 0); [M.fil(f'maille_{i+1}{j}', 'toile', Q(a, q, z), Q(a+45, q, z), .55, 'f_rose' if (i+j)%2 else 'f_blanc', 0) for j, (q, z) in enumerate(((4.6, .4), (9, .9)))]
    M.rond('noeud', 'toile', (0, 0, -.6), (3.4, 3.4, 2.), rz(45), 'f_rose', .26, 1, t=.4); M.box('toile_lueur', 'toile', (40, 40, 0), (0, 0, .4), I3, 'f_lueur', 'n', 2, rayons=8); return M
def vrille(t): g = G(t); L_ = .25; g.tourne('balle', 0, 0, 360*t/L_); g.tourne('queue', 6*sin(2*math.pi*t/L_), 6*cos(2*math.pi*t/L_), -360*t/L_); return g.fin()
def balaie_f(t):
    g = G(t); u = min(1, t/.4); s_ = u*u*(3-2*u); g.tourne('eventail', 0, SENS*(57-114*s_), 0); q = min(1, max(.2, t/.15)); [g.taille(f'fil_{k+1}', q, q*(1-.25*sm(.4, .6, t)), q) for k in range(5)]; g.taille('eventail', max(.02, 1-sm(.46, .6, t))); return g.fin()
def brule(t):
    g = G(t); L_ = .4; g.tourne('troncon', 0, 0, 360*t/L_); g.tourne('tete', 0, 0, 360*t/L_); langues_f(g, 6, t, L_); return g.fin()
def langues_f(g, n, t, L_): [(g.tourne(f'flamme_{i+1}', 7*sin(2*math.pi*t/L_+1.7*i), 0, 0), g.taille(f'flamme_{i+1}', 1, 1, 1+.16*sin(4*math.pi*t/L_+2.1*i))) for i in range(n)]
def eclate_f(t):
    g = G(t); u = t/.5; g.taille('eclat_coeur', max(.02, 1.15*snap(t/.09)*(1-sm(.14, .42, t)))); [g.taille(f'rayon_{i+1}', max(.02, snap((t-.01*(i%4))/.14)*(1+.25*u)*(1-sm(.26, .5, t)))) for i in range(24)]; return g.fin()
def danse(t): g = G(t); L_ = 1.2; g.tourne('croix', 12*sin(2*math.pi*t/L_), 14*sin(2*math.pi*t/L_+1), 14*sin(4*math.pi*t/L_+.5)); g.bouge('croix', 0, 1.4*sin(4*math.pi*t/L_), 0); return g.fin()
def luit(t): g = G(t); L_ = 2.; k = 1+.05*sin(2*math.pi*t/L_); g.taille('sommet', k, 1, k); g.tourne('sommet', 0, 360*t/L_/12*1, 0); return g.fin()
SENS = -1
MODELES = dict(string_bullet=(balle, 256, anim(vrille=(.25, True, vrille, 20)), CLAIR), string_claw=(griffe_fils, 512, anim(balaie=(.6, False, balaie_f, 20)), CLAIR), string_lance=(lance, 512, anim(brule=(.4, True, brule, 15), eclate=(.5, False, eclate_f, 20)), CLAIR), string_puppet=(marionnette, 512, anim(danse=(1.2, True, danse, 12)), CLAIR), string_cage=(cage, 512, anim(luit=(2., True, luit, 8)), CLAIR), string_bits=(petits, 256, lambda: {}, CLAIR))
