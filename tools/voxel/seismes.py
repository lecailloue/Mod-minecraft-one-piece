"""Les seismes de Barbe Blanche : l'air qui se brise comme une vitre, la sphere de seisme, l'onde de choc, la crevasse et l'ecume du tsunami. Coeur blanc, aretes bleu electrique, eclats de verre a demi transparents."""
from ames import *
SEI = hx('0b2a5e 14509c 2387d6 4fb8f2 90dcff ccf2ff ffffff'); VER = hx('1c6cb4 46a4e2 86cdf6 bce8ff e6f8ff ffffff'); MER = hx('0e3f78 1b68ae 3496d4 66c0ea a4e0f6 daf6ff ffffff'); PIE = hx('14181f 242a34 38414e 505c6b 6e7c8c 94a3b2')
Y.update(s_felure=(SEI, .95, 'felure'), s_verre=(VER, .34, 'verre'), s_bulle=(VER, .20, 'coque'), s_coeur=(SEI, 1, 'vif'), s_lueur=(SEI, .80, 'lueur'), s_onde=(SEI, .52, 'onde'), s_filet=(SEI, .56, 'filet'), s_eau=(MER, .58, 'filet'), s_ecume=(MER, .84, 'ecume'), s_rideau=(SEI, .62, 'rayon'), s_pierre=(PIE, 1, 'os'), s_plan=(SEI, .52, 'plan'), s_anneau=(SEI, .8, 'cercle'))
pg.ALPHA |= {m for m, v in Y.items() if m[:2] == 's_' and v[2] in ('felure', 'lueur', 'onde', 'filet', 'ecume', 'plan', 'cercle')}; pg.NOSOLID |= {m for m in Y if m[:2] == 's_' and m != 's_pierre'}
h2_ = lambda a, b: np.modf(np.abs(np.sin(a*12.9898+b*78.233+3.1)*43758.547))[0]
AVANT_S = pm.paint
def paint(b, f, X):
    m = b.mat
    if m not in Y or m[:2] != 's_' or Y[m][2] not in ('felure', 'verre', 'onde', 'ecume', 'cercle'): return AVANT_S(b, f, X)
    R, A_, g = Y[m]; p = b.p; sd = seed(b.name)+ord(f); U, W, w, h = X['U'], X['V'], X['w'], X['h']; sh = U.shape; M_ = len(R)-1; px = 1/b.den+.02; t = p.get('t', 0.); eS = np.minimum(U, w-U); eT, eB = W, h-W; n2 = vn(U, W, 1.5, sd)-.5; al = np.full(sh, A_); s = np.full(sh, M_*.6)
    if g == 'felure':                                                   # l'air fendu : eclairs brises, reliefs de vitre etoilee entre eux
        x, y = X['lx'], X['ly']; r_ = np.hypot(x, y); an = np.arctan2(x, y); D_ = np.full(sh, 99.)
        for P_, hw in p['traits']:
            d_ = np.min([np.hypot(x-cx, y-cy)-w_ for (cx, cy), w_ in zip(P_, hw)], axis=0); D_ = np.minimum(D_, d_)
        S_, N_ = p['ray'], p['nb']; c = h2_(np.floor((an+math.pi)/(2*math.pi)*N_), np.floor(r_/S_*4.2)); vi = np.where((r_ < S_*(.50+.22*h2_(np.floor((an+math.pi)/(2*math.pi)*N_), 9))) & (c > .30), .10+.20*c, 0); al = np.where(D_ < 0, 1, np.where(D_ < .55, .86, np.where(D_ < 1.2, .46, np.where(D_ < 2.1, .19, vi)))); s = np.where(D_ < 0, M_, np.where(D_ < .55, M_*.66, np.where(D_ < 1.2, M_*.42, np.where(D_ < 2.1, M_*.34, M_*(.42+.4*c))))); al = np.where(al < .11, 0, al)
    elif g == 'verre':                                                  # eclat de verre : face pale, biseau clair, un reflet
        d = np.minimum(eS, np.minimum(eT, eB)); re = np.abs(U*.8+W-h*.6) < .7; s = M_*.46+t+n2; al = np.where(d < px, .85, np.where(re, .60, A_)); s = np.where(d < px, M_*.95, np.where(re, M_*.9, s))
    elif g == 'onde': k = W/max(h, .1); d = .6*vn(U*.35+7, W*.9, 1., 5)+.4*vn(U*.9, W*2., 1., 9); al = np.where(k < .10, .95, np.where(d < .95-.75*k, A_*(1-.72*k), 0)); al = np.where(al < .11, 0, al); s = np.where(k < .10, M_, M_*(.86-.5*k)+.9*(d-.5))
    elif g == 'ecume': d = np.minimum(eS, np.minimum(eT, eB)); s = M_*.80+t+1.5*(vn(U*.8, W*.8, 1., sd)-.5); al = np.where((d < px) & (vn(U*1.2, W*1.2, 1., sd+5) > .52), 0, A_)
    else: x, y = (2*U-w)/w, (2*W-h)/h; r_ = np.hypot(x, y); an = np.arctan2(x, y); br = np.sin(5*an+2)*.5+np.sin(11*an)*.3; al = np.where((r_ > .86+.05*br) & (r_ < .95+.04*br), A_, np.where((r_ > .74) & (r_ < .90), .30, np.where((r_ > .95) & (r_ < 1), .2, 0))); s = np.where((r_ > .88) & (r_ < .93), M_, M_*.5)
    return rampe(R, np.clip(s, 0, M_)), al, np.ones(sh)
pm.paint = paint
class S(A):
    def felures(s, n, bone, O, F, R, N, graine, ouvert=360., vers=0., den=3):
        """une etoile de fissures dans le plan F (Z : normale) : N eclairs brises, leurs branches, et des arcs qui les relient comme sur une vitre"""
        r = RS(graine); T_ = []; dro = lambda P_, w0, w1: (np.concatenate([np.linspace(a, b, max(2, int(np.hypot(*(b-a))/.45)), endpoint=False) for a, b in zip(P_, P_[1:])]+[P_[-1:]]), w0, w1); fin = lambda q: T_.append((q[0], np.linspace(q[1], q[2], len(q[0])))); B_ = []
        def eclair(c, a, L_, k, w0):
            P_ = [V(*c)]; der = 0
            for i in range(1, k+1): der += r.uniform(-.5, .5)*L_*.09; of = der+(1 if i%2 else -1)*L_*.05*r.uniform(.3, 1); d = L_*i/k; P_.append(V(c[0]+d*math.sin(a)+of*math.cos(a), c[1]+d*math.cos(a)-of*math.sin(a)))
            fin(dro(np.array(P_), w0, .12)); return P_
        for i in range(N):
            a = math.radians(vers-ouvert/2+ouvert*(i+.25+.5*r.uniform())/N); L_ = R*r.uniform(.66, 1.); P_ = eclair((0, 0), a, L_, 8, 1.0); B_.append(P_)
            for j in (3, 5, 6): eclair(P_[j], a+(1 if (i+j)%2 else -1)*r.uniform(.45, 1.), L_*(.46-.05*j), 4, .5)
        for i in range(N if ouvert > 350 else N-1):
            for j in (2, 4, 5): (i+j)%3 and fin(dro(np.array([B_[i][j], (B_[i][j]+B_[(i+1)%N][j])*.44, B_[(i+1)%N][j]]), .36, .36))
        q = 2*R*1.1; s.box(n, bone, (q, q, 0), O, F, 's_felure', 'n', den, traits=T_, ray=R, nb=N)
    def eclat(s, n, bone, c, t, E, **p):
        """un morceau de vitre : une plaque et son biseau"""
        F = fromE(E); s.box(n+'_a', bone, (t[0], t[1], .7), c, F, 's_verre', 'nsewud', 3, **p); s.box(n+'_b', bone, (t[0]*.62, t[1]*1.3, .5), c, F@rz(28), 's_verre', 'nsewud', 3, **p)
# ===================================================================== la fissure dans l'air (rayon 40), ses eclats de verre, le point d'impact
def fissure():
    M = S(); B = M.bone; r = RS(3); B('felure', None, (0, 0, 0)); B('felure_b', None, (0, 0, 2.4)); B('felure_c', None, (0, 0, -2.4)); M.felures('felure', 'felure', (0, 0, 0), I3, 40, 9, 7); M.felures('felure_b', 'felure_b', (0, 0, 2.4), rz(20), 30, 8, 11); M.felures('felure_c', 'felure_c', (0, 0, -2.4), rz(-14), 20, 7, 13, den=3)
    B('impact', None, (0, 0, -3)); M.rond('impact', 'impact', (0, 0, -1), 5.2, fromE((30, 20, 40)), 's_coeur', .28, 1, t=.4); M.box('impact_lueur', 'impact', (44, 44, 0), (0, 0, -3.4), I3, 's_lueur', 'n', 1, rayons=9, dur=1.5)
    for i in range(20): a = 137.5*i; q = 7+27*math.sqrt((i+.5)/20); c = V(q*math.sin(math.radians(a)), q*math.cos(math.radians(a)), r.uniform(-3, 3)); o = f'eclat_{i+1}'; B(o, None, c); k = r.uniform(.7, 1.5)*(1.25-.5*q/34); M.eclat(o, o, c, (4.2*k, 5.6*k), (r.uniform(-30, 30), r.uniform(-30, 30), a))
    for i in range(10): d = norm(r.normal(size=3)); o = f'poudre_{i+1}'; B(o, None, d*6); t = r.uniform(.8, 1.6); M.box(o, o, (t, t, t), d*6, fromE(r.uniform(-40, 40, 3)), 's_coeur', 'nsewud', 4)
    return M
# ===================================================================== la sphere de seisme (rayon 8)
def sphere():
    M = S(); B = M.bone; B('coeur', None, (0, 0, 0)); M.rond('coeur', 'coeur', (0, 0, 0), 7.4, I3, 's_coeur', .27, 2, t=.6); [M.box(f'halo_{j}', 'coeur', (25, 25, 0), (0, 0, 0), (I3, ry(90), rx(90))[j], 's_lueur', 'n', 2, dur=1.3) for j in range(3)]
    B('bulle', None, (0, 0, 0))
    M.rond('bulle', 'bulle', (0, 0, 0), 14.4, I3, 's_bulle', .27, 2)
    for j, (n, E) in enumerate((('anneau_a', (72, 0, 14)), ('anneau_b', (100, 30, -20)))): B(n, None, (0, 0, 0)); M.box(n, n, (30+5*j, 30+5*j, 0), (0, 0, 0), fromE(E), 's_anneau', 'n', 2)
    B('eclairs', None, (0, 0, 0)); [M.felures(f'eclairs_{j}', 'eclairs', (0, 0, 0), ry(60*j), 13, 6, 21+j) for j in range(3)]; return M
# ===================================================================== l'onde de choc : un anneau d'air comprime autour de Z (rayon 32), le front vers -Z
def onde():
    M = S(); B = M.bone; r = RS(12); B('onde', None, (0, 0, 0)); N = 20
    for i in range(N):
        a = 360/N*i; R_ = rz(-a); q = lambda y, z: R_@V(0, y, z); M.box(f'front_{i+1}', 'onde', (10.6, 13, 0), q(31, 3.6), R_@rx(-64), 's_onde', 'n', 2); M.box(f'arriere_{i+1}', 'onde', (10.2, 11, 0), q(27, 5.6), R_@rx(-30), 's_onde', 'n', 2, t=-.4); M.box(f'arete_{i+1}', 'onde', (10.8, 1.5, 1.5), q(33.4, -2), R_@rz(4*(-1)**i), 's_coeur', 'nsewud', 3, t=.4*(i%2))
        if i%2 == 0: L_ = r.uniform(5, 10); M.box(f'pointe_{i+1}', 'onde', (1.5, L_, 1.), q(34+L_/2, -1.4), R_@rx(14)@rz(r.uniform(-14, 14)), 's_coeur', 'nsewud', 3); M.eclat(f'eclat_{i+1}', 'onde', q(r.uniform(35, 41), r.uniform(2, 9)), (3.4, 4.8), (r.uniform(-50, 50), r.uniform(-50, 50), a))
    # un pan d'onde qui court au sol (16 de large, le front vers -Z)
    B('houle', None, (0, 0, 0)); M.box('houle_a', 'houle', (17, 13, 0), (0, 5.6, 2.6), rx(-24), 's_onde', 'n', 2); M.box('houle_b', 'houle', (17, 9, 0), (0, 4, 6.4), rx(-38), 's_onde', 'n', 2, t=-.5); M.box('houle_c', 'houle', (17, 1.4, 1.4), (0, 11.4, -.2), rz(3), 's_coeur', 'nsewud', 3)
    for i in range(3): L_ = (6, 8.4, 4.6)[i]; M.box(f'houle_p{i}', 'houle', (1.3, L_, .9), (-5+5*i, 11+L_/2, -.6), rz(9*(i-1))@rx(-10), 's_coeur', 'nsewud', 3)
    M.eclat('houle_e', 'houle', (3.4, 13.6, 2.4), (3.4, 4.8), (20, 30, 40)); return M
# ===================================================================== la crevasse : un pan de lumiere (16 de long, vers -Z), des eclairs dresses, des dalles qui basculent
def crevasse():
    M = S(); B = M.bone; r = RS(8); B('fente', None, (0, 0, 0)); M.box('fente', 'fente', (7.4, 17, 0), (0, .5, -8), rx(90), 's_lueur', 'n', 2, dur=.9); Z_ = [(0, 0), (1.7, -3), (-1.4, -6.4), (1.9, -9.6), (-1., -13), (0, -16)]
    for i, ((x0, z0), (x1, z1)) in enumerate(zip(Z_, Z_[1:])): M.bar(f'trait_{i+1}', 'fente', (x0, .7, z0), (x1, .7, z1), 1.5, .8, 's_coeur', ext=.5, up=(0, 1, 0), t=.4); c = V((x0+x1)/2, 0, (z0+z1)/2); L_ = np.hypot(x1-x0, z1-z0); a = math.degrees(math.atan2(x1-x0, z1-z0)); h_ = (15, 22, 17, 25, 14)[i]; M.box(f'rideau_{i+1}', 'fente', (L_+.6, h_, 0), c+V(0, h_/2, 0), ry(a+90), 's_rideau', 'n', 2, v0=0, v1=1)
    for v in range(3): o = f'eclair_{v+1}'; B(o, None, (0, 0, 0)); h_ = (30, 24, 36)[v]; [M.box(f'{o}_{j}', o, (.1, .1, 0), (0, -9, 0), I3, 's_plan', 'n', 2, centre=(0, 0), traits=[(np.zeros((1, 2)), np.full(1, .01))]) for j in range(0)]; P_ = [V(0, 0, 0)]+[V(r.uniform(-4, 4)*(1-i/7), h_*i/6, r.uniform(-4, 4)*(1-i/7)) for i in range(1, 7)]; [M.bar(f'{o}_{i}', o, P_[i], P_[i+1], 1.5*(1-i/7), 1.5*(1-i/7), 's_coeur', ext=.3, up=(0, 0, 1)) for i in range(6)]; [M.bar(f'{o}_h{i}', o, P_[i], P_[i+1], 4.4*(1-i/7.5), 4.4*(1-i/7.5), 's_bulle', ext=.5, up=(0, 0, 1)) for i in range(6)]; [M.bar(f'{o}_b{i}', o, P_[2+i], P_[2+i]+V(6*(-1)**i, 5, 3*(-1)**i), .8, .8, 's_coeur', up=(0, 0, 1)) for i in range(2)]
    for v in range(3): o = f'dalle_{v+1}'; B(o, None, (0, 0, 0)); T_ = ((9, 5, 7), (6.4, 7.4, 6), (11, 4.4, 8.4))[v]; M.rond(o, o, (0, 0, 0), T_, fromE((9*v, 30*v, 12)), 's_pierre', .18, 1, t=.3*v); M.rond(o+'_b', o, (T_[0]*.3, T_[1]*.42, -T_[2]*.2), V(*T_)*.56, fromE((20, 50, -14)), 's_pierre', .2, 1, t=.5); M.box(o+'_f', o, (.8, T_[1]*.8, T_[2]*1.04), (T_[0]*.18, 0, 0), fromE((9*v, 30*v, 34)), 's_coeur', 'ns', 3)
    return M
# ===================================================================== la crete du tsunami (32 de large, 32 de haut) : des rouleaux d'eau et de lumiere qui s'enroulent vers -Z, des doigts d'ecume
def crete():
    M = S(); B = M.bone; r = RS(16); B('crete', None, (0, 0, 0))
    for i in range(7):
        x = -13.8+4.6*i; h_ = 1+.13*math.sin(2.2*i+1); o = f'rouleau_{i+1}'; B(o, 'crete', (x, 0, 6)); P_ = [(x, -3, 12), (x+.4, 9*h_, 9.4), (x-.3, 19*h_, 4.6), (x+.3, 26*h_, -3), (x, 26.4*h_, -11), (x-.2, 20.6*h_, -15), (x, 16.4*h_, -12.4)]; M.filet(o, o, P_, [7.4, 7.6, 7., 6.2, 5., 3.4, 1.2], (0, -.3, -1), 's_eau', 4.4, 2, croix=False, t=.3*(i%2)); M.filet(o+'_b', o, [tuple(V(*q)+V(2.3, -1.2, 1.6)) for q in P_[:5]], [6.4, 6.6, 6., 5., 2.], (0, -.3, -1), 's_eau', 5.4, 2, croix=False, t=-.7, noyau=0)
        for j, (y, z, k) in enumerate(((26.8, -6, 5.2), (25.6, -12.4, 4.6), (20, -16, 3.6), (22.6, 1.4, 4.4))): M.box(f'{o}_ecume{j}', o, V(1.1, .78, .9)*k, (x+r.uniform(-1, 1), y*h_, z), fromE(r.uniform(-30, 30, 3)), 's_ecume', 'nsewud', 3, t=.3*(j%2))
        c = V(x+r.uniform(-1, 1), 15*h_, -13.6); d = f'goutte_{i+1}'; B(d, 'crete', c); t = r.uniform(1.4, 2.6); M.box(d, d, (t, t, t), c, fromE(r.uniform(-40, 40, 3)), 's_ecume', 'nsewud', 3)
    M.box('lueur', 'crete', (34, 24, 0), (0, 13, 8), rx(-12), 's_lueur', 'n', 1, dur=.8, t=-1.5); return M
# ===================================================================== gestes
def brise(t):
    """l'air casse en trois coups, tient, puis tombe en morceaux"""
    g = G(t); k = .42*snap(t/.04)+.33*snap((t-.06)/.04)+.25*snap((t-.12)/.05); f = max(.02, k*(1-sm(.52, .64, t))); [g.taille(n, f*q) for n, q in (('felure', 1), ('felure_b', 1), ('felure_c', 1))]; g.taille('impact', max(.02, 1.3*snap(t/.06)*(1-sm(.12, .5, t)))); g.tourne('impact', 0, 0, 120*t); R_ = np.random.RandomState(6)
    for i in range(20): v = R_.uniform(-1, 1, 3); a = math.radians(137.5*i); u = max(0, t-.10-.012*(i%6)); o = f'eclat_{i+1}'; g.bouge(o, (26+14*v[0])*u*sin(a), (26+14*v[1])*u*cos(a)-46*u*u, (30*v[2]-14)*u); g.tourne(o, *(v*420*u)); g.taille(o, max(.02, snap(u/.06)*(1-sm(.52, .75, t))))
    for i in range(10): v = norm(R_.normal(size=3))*46; o = f'poudre_{i+1}'; q = 1-(1-min(1, t/.6))**2; g.bouge(o, *(v*q*.7-V(0, 18*t*t, 0))); g.taille(o, max(.02, 1-sm(.3, .7, t)))
    return g.fin()
def vibre(t):
    g = G(t); L_ = .4; j = lambda a, b: sin(2*math.pi*(a*t/L_)+b); g.taille('coeur', 1+.07*j(2, 0)+.05*j(5, 1)); g.tourne('coeur', 90*t/L_, 90*t/L_, 0); g.taille('bulle', 1+.05*j(3, 2), 1-.05*j(3, 2), 1+.05*j(2, 1)); g.tourne('anneau_a', 0, 0, 360*t/L_); g.tourne('anneau_b', 0, 0, -360*t/L_); g.tourne('eclairs', 0, 0, 60*math.floor(6*t/L_+1e-6)); g.taille('eclairs', 1+.18*j(4, .5)); return g.fin()
def roule_onde(t): g = G(t); g.taille('houle', 1, 1+.12*sin(4*math.pi*t/.5), 1); g.tourne('onde', 0, 0, 36*t/.5); k = 1+.03*sin(4*math.pi*t/.5); g.taille('onde', k, k, 1); return g.fin()
def jaillit(t): g = G(t); L_ = .4; g.taille('fente', 1+.12*sin(2*math.pi*t/L_), 1+.16*sin(4*math.pi*t/L_+1), 1); [(g.tourne(f'eclair_{v+1}', 0, 120*math.floor(3*t/L_+v+1e-6), 0), g.taille(f'eclair_{v+1}', 1, .8+.4*abs(sin(2*math.pi*t/L_*2+v)), 1)) for v in range(3)]; return g.fin()
def roule(t):
    g = G(t); L_ = .8
    for i in range(7): o = f'rouleau_{i+1}'; g.tourne(o, 4*sin(2*math.pi*t/L_+.7*i), 0, 2*sin(2*math.pi*t/L_+i)); g.taille(o, 1, 1+.05*sin(4*math.pi*t/L_+1.3*i), 1); v = (t/L_+.618*i)%1; d = f'goutte_{i+1}'; g.bouge(d, 0, 6*v-26*v*v, -9*v); g.taille(d, max(.02, sin(math.pi*v)**.6))
    return g.fin()
anim = lambda **k: (lambda: {n: anime(*v) for n, v in k.items()})
MODELES = dict(quake_crack=(fissure, 512, anim(brise=(.75, False, brise, 20)), CLAIR), quake_orb=(sphere, 512, anim(vibre=(.4, True, vibre, 20)), CLAIR), quake_wave=(onde, 512, anim(tourne=(.5, True, roule_onde, 10)), CLAIR), quake_rift=(crevasse, 256, anim(jaillit=(.4, True, jaillit, 20)), CLAIR), quake_crest=(crete, 512, anim(roule=(.8, True, roule, 12)), CLAIR))
