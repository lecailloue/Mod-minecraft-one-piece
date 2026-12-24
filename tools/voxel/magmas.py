"""Le magma d'Akainu : le poing, le molosse, l'eruption et la flaque. Croute sombre fendue de lave, coulures, fumee, une chaleur transparente."""
from flammes import *
Y.update(a_croute=(LAV, 1, 'magma'), a_lave=(LAV, 1, 'vif'), a_flamme=(ROG, .74, 'plan'), a_filet=(LAV, .78, 'filet'), a_coque=(LAV, .16, 'coque'), a_lueur=(LAV, .80, 'lueur'), a_fumee=(NOI, .55, 'plan'), a_croc=(LAV, 1, 'croc'), a_flaque=(LAV, .96, 'flaque'))
pg.ALPHA |= {'a_flamme', 'a_filet', 'a_lueur', 'a_fumee', 'a_flaque'}; pg.NOSOLID |= {'a_lave', 'a_flamme', 'a_filet', 'a_coque', 'a_lueur', 'a_fumee', 'a_flaque'}
AVANT_A = pm.paint
def paint(b, f, X):
    if b.mat not in Y or Y[b.mat][2] not in ('croc', 'flaque'): return AVANT_A(b, f, X)
    R, A_, g = Y[b.mat]; U, W, w, h = X['U'], X['V'], X['w'], X['h']; sh = U.shape
    if g == 'croc': k = W/h; s = 5.6-1.8*k+.6*np.maximum(X['n'][1], 0)+b.p.get('t', 0.); return rampe(R, np.clip(s, 3.4, 6)), np.ones(sh), np.ones(sh)
    x, y = (2*U-w)/w, (2*W-h)/h; r_ = np.hypot(x, y); an = np.arctan2(x, y); bo = .84+.09*np.sin(3*an+1)+.06*np.sin(7*an+2); D_, N_ = cellules(np.stack([X['lx'], X['ly'], X['lx']*0], -1), 8.5, .6); il = (N_ > .46) & (D_ > 1.5) & (r_ < bo*.92); s = 6*(.62+.22*vn(U*.4, W*.4, 1., 7))-1.6*np.clip(1-D_/1.4, 0, 1)*0+1.3*np.clip(1-r_, 0, 1); col = np.where(il[..., None], rampe(MAG, np.clip(1.4+2.6*N_, 0, 5)), rampe(R, np.clip(np.where(r_ > bo-.08, 6, s), 0, 6))); return col, np.where(r_ < bo, 1, np.where(r_ < bo+.07, .4, 0)), np.where(il, 0., 1.)
pm.paint = paint
def coule(M, n, bone, c, L_, w): c = V(*c); M.boudin(n, bone, [c, c-V(0, L_*.5, 0), c-V(0, L_, 0)], [w, w*.7, w*.5], 'a_lave', 2.2, 2, up=(0, 0, 1), den=3, t=-.6); M.rond(n+'_g', bone, c-V(0, L_+w*.3, 0), (w*1.7, w*2., w*1.7), I3, 'a_lave', .27, 1, t=.2)
def poing_magma():
    """le poing de magma : des plaques de croute sur la lave, des coulures, une trainee de flammes et de fumee"""
    M = E(); B = M.bone; r = RS(4); B('poing', None, (0, 0, 0)); M.poing('poing', 'poing', 'a_croute', chaud=.12); M.box('lueur', 'poing', (60, 60, 0), (0, 0, 15), I3, 'a_lueur', 'n', 1, dur=1.8, t=-1.)
    for i in range(9): a = 40*i+10; q = V(math.sin(math.radians(a)), math.cos(math.radians(a)), 0); M.rond(f'plaque_{i+1}', 'poing', q*V(8.2, 6.8, 0)+V(0, 0, 1+5*(i%3)), (6.4, 5.4, 6.6), rz(-a)@rx(12), 'a_croute', .22, 1, t=.5*(i%2), chaud=-.1)
    for i, (x, y, z, l) in enumerate(((-6, -6.4, -6, 7), (-1.6, -7, -4, 10), (3, -7, -7, 6), (6.6, -5.6, 1, 9), (0, -6.6, 6, 8))): o = f'goutte_{i+1}'; B(o, 'poing', (x, y, z)); coule(M, o, o, (x, y, z), l, 1.5)
    for i in range(10): a = 36*i; d = V(math.sin(math.radians(a)), math.cos(math.radians(a)), 0); k = (1, .76, .88)[i%3]; M.langue(f'flamme_{i+1}', 'poing', [tuple(d*5.4+V(0, 0, 9)), tuple(d*(9.4+2*(i%2))+V(0, 0, 17)), tuple(d*7.6+V(0, 0, 28*k)), tuple(d*(12-6*(i%2))+V(0, 0, 48*k))], [8, 9.6, 6, .4], tuple(np.cross(d, (0, 0, 1))), 'a_flamme' if i%3 else 'a_fumee', croix=.6, den=2, ep=.7)
    for i in range(12): o = f'braise_{i+1}'; B(o, None, (0, 0, 10)); t = r.uniform(1.4, 3.); M.rond(o, o, (0, 0, 10), t, fromE(r.uniform(-40, 40, 3)), 'a_lave' if i%2 else 'a_croute', .22, 1)
    return M
def molosse():
    """la tete du molosse de magma (museau vers -Z), sa criniere de flammes, un cou qui coule en lave"""
    M = E(); B = M.bone; r = RS(6); B('tete', None, (0, 0, 0)); c = lambda n, x, T_, e=(0, 0, 0), o='tete', q=.2, **p: M.rond(n, o, x, T_, fromE(e), 'a_croute', q, 1, **p)
    c('crane', (0, 2, 2), (16, 13, 14), chaud=.06); c('front', (0, 6.4, -2.4), (13.4, 6, 8), (16, 0, 0), t=.5); c('museau', (0, .4, -9.4), (9.2, 7, 13), (3, 0, 0), t=.3); c('truffe', (0, 2.6, -16.2), (5.4, 3.8, 3.4), t=-1., chaud=-.2); c('levre_d', (3.9, -1.4, -8.8), (3, 5, 12), (0, 5, -6)); c('levre_g', (-3.9, -1.4, -8.8), (3, 5, 12), (0, -5, 6)); c('nuque', (0, 1.4, 10), (14, 13, 9), t=-.3)
    for s_ in (1, -1):
        c(f'joue_{s_}', (6.4*s_, -.8, -1), (5.4, 8.4, 10), (0, 8*s_, 0)); c(f'arcade_{s_}', (4.4*s_, 6, -5.4), (6.4, 2.8, 4.6), (8, 0, 24*s_), t=.8); M.box(f'oeil_{s_}', 'tete', (3.8, 1.8, 1.2), (4.2*s_, 3.9, -6.2), rz(20*s_)@ry(-14*s_), 'a_croc', 'nsewud', 5, t=.6); M.box(f'oeil_l{s_}', 'tete', (12, 8, 0), (4.6*s_, 4., -7.0), ry(-20*s_), 'a_lueur', 'n', 3)
        o = f'oreille_{"right" if s_ > 0 else "left"}'; B(o, 'tete', (5.6*s_, 7.6, 3)); M.boudin(o, o, [(5.4*s_, 7, 3), (8*s_, 13, 4), (9.4*s_, 18.6, 8)], [3.6, 2.6, .5], 'a_croute', 2.8, 2, up=(0, 0, 1), den=3, t=.3); M.boudin(f'corne_{s_}', 'tete', [(3.4*s_, 9, -2), (4.6*s_, 13, -1), (4.4*s_, 16.4, 2.4)], [1.7, 1.2, .3], 'a_lave', 2.4, 2, up=(0, 0, 1), den=4, t=-.8)
        for i in range(5): z = -4.4-2.5*i; L_ = (2.6, 3., 2.6, 3.2, 5.6)[i]; M.lame(f'croc_{s_}{i}', 'tete', [(3.8*s_-.22*i*s_, -2.8, z), (3.7*s_-.22*i*s_, -2.8-L_*.6, z-.3), (3.3*s_-.22*i*s_, -2.8-L_, z-.1)], [1.7, 1.2, .25], 1.4, (s_, 0, 0), 1, 1.6, True); [setattr(x, 'mat', 'a_croc') for x in M.boxes if x.name.startswith(f'croc_{s_}{i}')]
    B('machoire', 'tete', (0, -3, 1)); c('mach_a', (0, -5.4, -6.8), (7.4, 3.6, 14), (-4, 0, 0), 'machoire', t=-.2); c('mach_b', (0, -5., 1), (11, 5, 7), (0, 0, 0), 'machoire', t=-.4); M.rond('langue', 'machoire', (0, -3.4, -7), (4, 1.4, 11), rx(-3), 'a_lave', .24, 1, t=-1.2)
    for s_ in (1, -1):
        for i in range(4): z = -5.6-2.5*i; L_ = (2.2, 2.4, 2.6, 4.6)[i]; M.lame(f'bas_{s_}{i}', 'machoire', [(3.1*s_-.2*i*s_, -4., z), (3.1*s_-.2*i*s_, -4.+L_*.6, z-.2), (2.9*s_-.2*i*s_, -4.+L_, z)], [1.5, 1.1, .25], 1.2, (s_, 0, 0), 1, 1.6, True); [setattr(x, 'mat', 'a_croc') for x in M.boxes if x.name.startswith(f'bas_{s_}{i}')]
        coule(M, f'bave_{s_}', 'machoire', (2.8*s_, -6.6, -10+2*s_), 6, 1.1)
    B('cou', None, (0, 0, 12)); P_ = [(0, 0, 12), (0, 1.6, 22), (0, .4, 34), (0, -1, 48)]; M.boudin('cou', 'cou', P_, [7.4, 6.4, 4.6, .8], 'a_croute', 5., 3, den=2, chaud=.3)
    for i in range(16): a = 22.5*i; d = V(math.sin(math.radians(a)), math.cos(math.radians(a)), 0); j = i%2; k = (1, .8, .9)[i%3]; M.langue(f'criniere_{i+1}', 'tete' if j else 'cou', [tuple(d*V(7, 6.4, 0)+V(0, 0, 6+7*j)), tuple(d*(12+2*j)+V(0, 0, 13+7*j)), tuple(d*(12-2*j)+V(0, 0, 24*k+7*j)), tuple(d*(16-4*j)+V(0, 0, 36*k+7*j))], [8, 9.6, 6.4, .4], tuple(np.cross(d, (0, 0, 1))), 'a_flamme' if i%4 else 'h_feu', croix=.6, den=2, ep=.7)
    M.box('lueur', 'cou', (62, 62, 0), (0, 0, 18), I3, 'a_lueur', 'n', 1, dur=1.8, t=-1.)
    for i in range(8): o = f'braise_{i+1}'; B(o, None, (0, 0, 16)); t = r.uniform(1.4, 2.8); M.rond(o, o, (0, 0, 16), t, fromE(r.uniform(-40, 40, 3)), 'a_lave', .22, 1)
    return M
def eruption():
    """l'eruption (rayon 32) : une bulle de lave qui creve, des gerbes, des roches ; et la flaque (rayon 24), ses ilots et ses bulles"""
    M = E(); B = M.bone; r = RS(11); B('bulle', None, (0, 0, 0)); M.rond('bulle', 'bulle', (0, 0, 0), 24, fromE((20, 30, 10)), 'a_croute', .27, 2, chaud=.7, den=2); M.rond('bulle_b', 'bulle', (0, 0, 0), 34, I3, 'a_coque', .27, 1, den=2, arete=0); B('eclair', None, (0, 0, 0)); [M.box(f'eclair_{j}', 'eclair', (92, 92, 0), (0, 0, 0), (I3, ry(90), rx(90))[j], 'a_lueur', 'n', 1, rayons=9, dur=1.2) for j in range(3)]
    B('jets', None, (0, 0, 0)); M.etoile('jet', 'jets', 12, 6, 28, 13, 'a_flamme', 5); M.etoile('gerbe', 'jets', 8, 5, 22, 9, 'h_feu', 15, t=.2); B('fumees', None, (0, 0, 0)); M.etoile('fumee', 'fumees', 10, 14, 24, 17, 'a_fumee', 7, croix=.6)
    for i in range(14): d = norm(r.normal(size=3)+V(0, .5, 0)); o = f'roche_{i+1}'; B(o, None, d*8); t = r.uniform(3, 7); M.rond(o, o, d*8, V(1, .8, .9)*t, fromE(r.uniform(-50, 50, 3)), 'a_croute', .2, 1, chaud=.1*(i%3))
    B('flaque', None, (0, .3, 0)); M.box('flaque', 'flaque', (52, 52, 0), (0, .5, 0), rx(90), 'a_flaque', 'n', 3); M.box('flaque_l', 'flaque', (74, 74, 0), (0, 1.2, 0), rx(90), 'a_lueur', 'n', 1, dur=1.1, t=-1.6)
    for i in range(8): a = 45*i+r.uniform(-14, 14); q = r.uniform(9, 20); M.rond(f'ilot_{i+1}', 'flaque', pol(a, .7, q), (r.uniform(4, 8), 1.8, r.uniform(4, 7)), ry(-a), 'a_croute', .2, 1)
    for i in range(6): a = 60*i+20; o = f'cloque_{i+1}'; c_ = pol(a, .8, 6+4*(i%3)); B(o, None, c_); M.rond(o, o, c_, (4.6, 3.8, 4.6), ry(a), 'a_lave', .27, 1, t=-.2); B(f'fumerolle_{i+1}', None, c_); M.langue(f'vapeur_{i+1}', f'fumerolle_{i+1}', [tuple(c_), tuple(c_+V(1.4, 6, 0)), tuple(c_+V(-1, 12, .6)), tuple(c_+V(1.6, 19, 0))], [4, 5, 3.4, .3], (0, 0, 1), 'a_flamme' if i%2 else 'a_fumee', croix=.7, den=2, ep=.4)
    return M
def file_a(t):
    g = G(t); L_ = .8; flamboie(g, [f'flamme_{i+1}' for i in range(10)], t, L_, 5, 12, .12, 1); g.tourne('poing', 0, 0, 2*S_(t, L_))
    for i in range(5): v = (t/L_+.4*i)%1; g.taille(f'goutte_{i+1}', 1, .5+.7*v, 1)
    for i in range(12): v = (t/L_+.618*i)%1; a = 2.4*i+2*v; q = 7+7*v; n = f'braise_{i+1}'; g.bouge(n, q*sin(a), q*cos(a)-9*v*v, 44*v-6); g.taille(n, max(.02, sin(math.pi*v))); g.tourne(n, 300*v, 200*v, 0)
    return g.fin()
def court(t):
    g = G(t); L_ = .8; o = max(0, S_(t, L_, 2)); g.tourne('machoire', -8-26*o, 0, 0); g.tourne('tete', 5*S_(t, L_, 2, .4), 4*S_(t, L_), 3*S_(t, L_, 1, 1)); g.tourne('oreille_right', 9*S_(t, L_, 2, 1), 0, 6*S_(t, L_, 2)); g.tourne('oreille_left', 9*S_(t, L_, 2, 1.6), 0, -6*S_(t, L_, 2)); g.tourne('cou', 4*S_(t, L_, 1, -1), 6*S_(t, L_, 1, -.8), 0); flamboie(g, [f'criniere_{i+1}' for i in range(16)], t, L_, 5, 13, .14, 2)
    for i in range(8): v = (t/L_+.618*i)%1; a = 2.4*i+2*v; q = 8+8*v; n = f'braise_{i+1}'; g.bouge(n, q*sin(a), q*cos(a), 34*v-6); g.taille(n, max(.02, sin(math.pi*v))); g.tourne(n, 300*v, 200*v, 0)
    return g.fin()
def creve(t):
    g = G(t); u = t/.6; g.taille('bulle', max(.02, 1.3*snap(t/.10)*(1-sm(.16, .40, t)))); g.taille('eclair', max(.02, 1.1*snap(t/.07)*(1-sm(.12, .36, t)))); g.taille('jets', max(.02, (.25+.85*snap(t/.22))*(1-sm(.36, .58, t)))); g.taille('fumees', max(.02, (.1+1.1*snap((t-.1)/.4))*(1-sm(.48, .6, t))) if t > .1 else .02); [g.tourne(f'jet_{i+1}_b', 15*sin(8*u+i), 0, 15*cos(8*u+i)) for i in range(12)]; R_ = np.random.RandomState(3)
    for i in range(14): d = norm(R_.normal(size=3)+V(0, .8, 0)); q = 1-(1-u)**2; n = f'roche_{i+1}'; g.bouge(n, *(d*34*q-V(0, 34*u*u, 0))); g.tourne(n, *(R_.uniform(-1, 1, 3)*500*t)); g.taille(n, max(.02, 1-sm(.42, .6, t)))
    return g.fin()
def bout(t):
    g = G(t); L_ = 1.2; k = 1+.02*S_(t, L_, 2); g.taille('flaque', k, 1, k)
    for i in range(6): v = (t/L_+.618*i)%1; n = f'cloque_{i+1}'; q = v/.7; g.taille(n, max(.02, .3+1.1*q if q < 1 else .02)); g.bouge(n, 0, 1.4*min(1, q), 0); g.taille(f'fumerolle_{i+1}', max(.02, min(1, 4*v)*(1-.7*v)), max(.02, .4+.8*v), max(.02, min(1, 4*v)*(1-.7*v))); g.bouge(f'fumerolle_{i+1}', 0, 5*v, 0)
    return g.fin()
MODELES = dict(magma_fist=(poing_magma, 1024, anim(file=(.8, True, file_a, 12)), CLAIR), magma_hound=(molosse, 1024, anim(court=(.8, True, court, 15)), CLAIR), magma_blast=(eruption, 1024, anim(creve=(.6, False, creve, 20), bout=(1.2, True, bout, 12)), CLAIR))
