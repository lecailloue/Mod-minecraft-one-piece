"""Le feu d'Ace : balles de feu, poing de feu, lucioles, colonne de flammes, soleil, et le souffle de leurs explosions."""
from elements import *
ROG = hx('3e0a02 7c1804 bc2e08 e8520e ff7a1e ffa63e ffdc84')
Y.update(m_rouge=(ROG, .72, 'plan'), m_filet=(FEU, .74, 'filet'), m_vif=(FEU, 1, 'vif'), m_corps=(FEU, 1, 'braise'), m_luciole=(AUR, 1, 'vif'), m_lueurl=(AUR, .8, 'lueur'), m_aile=(AUR, .4, 'coque'), m_onde=(FEU, .8, 'disque'), m_fumee=(NOI, .5, 'plan'))
pg.ALPHA |= {'m_rouge', 'm_filet', 'm_lueurl', 'm_onde', 'm_fumee'}; pg.NOSOLID |= {'m_rouge', 'm_filet', 'm_vif', 'm_luciole', 'm_lueurl', 'm_aile', 'm_onde', 'm_fumee', 'm_corps'}
AVANT_M = pm.paint
def paint(b, f, X):
    if b.mat not in Y or Y[b.mat][2] != 'braise': return AVANT_M(b, f, X)
    # chair de feu : filets clairs qui montent, creux orange fonce
    R, A_, _ = Y[b.mat]; U, W, w, h = X['U'], X['V'], X['w'], X['h']; sd = seed(b.name)+ord(f); n = X['n']; P = X['P']; px = 1/b.den+.02; aot = np.clip((X['ao']-.14)/.64, 0, 1); c = vn(P[..., 0]*.8+P[..., 1]*.5+60, P[..., 2]*.35+P[..., 1]*.3+60, 1., 5)-.5; s = 3.1+b.p.get('t', 0.)+5.*c+1.*max(n[1], 0)-1.2*max(-n[1], 0)+.7*(vn(U, W, 1.4, sd)-.5); d = np.minimum(np.minimum(U, w-U), np.minimum(W, h-W)); s = np.where(d < px, s-1.9, s); return rampe(R, np.clip(s*(.42+.58*aot), .8, 6)), np.ones(U.shape), np.ones(U.shape)
pm.paint = paint
def balle():
    M = E(); B = M.bone; B('balle', None, (0, 0, 0)); M.rond('noyau', 'balle', (0, 0, -1), (4., 4., 7), rz(20), 'm_vif', .27, 1, t=.8); M.box('pointe', 'balle', (1.8, 1.8, 3), (0, 0, -5.6), rz(45), 'm_vif', 'nsewud', 4, t=1.4); M.rond('gaine', 'balle', (0, 0, 0), (7, 7, 11), I3, 'h_coque', .27, 1); M.box('lueur', 'balle', (20, 20, 0), (0, 0, 1), I3, 'h_lueur', 'n', 2)
    for i in range(5): a = 72*i; d = V(math.sin(math.radians(a)), math.cos(math.radians(a)), 0); M.langue(f'queue_{i+1}', 'balle', [tuple(d*1.4+V(0, 0, -2)), tuple(d*3.4+V(0, 0, 4)), tuple(d*2.4+V(0, 0, 11)), tuple(d*(3.4-2*(i%2))+V(0, 0, 20+3*(i%2)))], [3.6, 4., 2.6, .2], tuple(np.cross(d, (0, 0, 1))), 'h_feu', croix=.6, den=3, ep=.5, t=-.4)
    return M
def poing_feu():
    """le poing de feu : un poing de braise dans sa flamme, des spirales de feu autour du poignet"""
    M = E(); B = M.bone; r = RS(4); B('poing', None, (0, 0, 0)); M.poing('poing', 'poing', 'm_corps'); M.box('lueur', 'poing', (56, 56, 0), (0, 0, 14), I3, 'h_lueur', 'n', 1, dur=1.8, t=-.8)
    for i in range(12): a = 30*i; d = V(math.sin(math.radians(a)), math.cos(math.radians(a)), 0); k = (1, .78, .9)[i%3]; M.langue(f'flamme_{i+1}', 'poing', [tuple(d*5.4+V(0, 0, 5+2*(i%2))), tuple(d*(10+2*(i%2))+V(0, 0, 14)), tuple(d*8.4+V(0, 0, 26*k)), tuple(d*(13-6*(i%2))+V(0, 0, 50*k))], [8, 10, 6.4, .4], tuple(np.cross(d, (0, 0, 1))), 'h_feu' if i%2 else 'm_rouge', croix=.6, den=2, ep=.7, t=-.3)
    for h in range(2): o = f'spirale_{h+1}'; B(o, None, (0, 0, 0)); P_ = [(q*math.sin(a), q*math.cos(a), 6+34*u) for u in np.linspace(0, 1, 11) for q, a in [(13+3*u, math.radians(180*h+400*u))]]; M.filet(o, o, P_, [.4, 5, 7, 6, 3.4, .4], lambda m: V(m[0], m[1], .001), 'm_filet', 7., 2, croix=False)
    for i in range(12): o = f'braise_{i+1}'; B(o, None, (0, 0, 8)); t = r.uniform(1., 2.2); M.box(o, o, (t, t, t), (0, 0, 8), fromE(r.uniform(-40, 40, 3)), 'm_vif', 'nsewud', 4)
    return M
def luciole():
    M = E(); B = M.bone; B('luciole', None, (0, 0, 0)); M.rond('corps', 'luciole', (0, 0, 0), (2.6, 2.6, 3.6), I3, 'm_luciole', .27, 1, t=.8); M.box('lueur', 'luciole', (13, 13, 0), (0, 0, 0), I3, 'm_lueurl', 'n', 3); M.box('lueur_b', 'luciole', (13, 13, 0), (0, 0, 0), ry(90), 'm_lueurl', 'n', 3)
    for s_, c in ((1, 'right'), (-1, 'left')): o = f'aile_{c}'; B(o, 'luciole', (.8*s_, 1., 0)); M.box(o, o, (4.6, .3, 2.6), (3.2*s_, 1.6, .4), rz(18*s_), 'm_aile', 'nsewud', 4)
    M.box('dard', 'luciole', (.9, .9, 2.4), (0, 0, 2.8), rx(20), 'm_vif', 'nsewud', 4); return M
def colonne():
    """la colonne de feu (rayon 62, hauteur 150) : quatre voiles de flammes en helice, un coeur, une couronne au sol, des braises"""
    M = E(); B = M.bone; r = RS(8); B('coeur', None, (0, 0, 0)); [M.box(f'coeur_{j}', 'coeur', (54, 150, 0), (0, 74, 0), ry(60*j), 'm_mur', 'n', 1, haut=1.) for j in range(3)]
    for h in range(4): o = f'helice_{h+1}'; B(o, None, (0, 0, 0)); P_ = [tuple(pol(90*h+250*u, 2+132*u, 44-10*u)) for u in np.linspace(0, 1, 13)]; M.filet(o, o, P_, [8, 26, 30, 26, 18, .6], lambda m: V(m[0], 0, m[2]), 'm_filet', 14., 1.5, croix=False)
    for h in range(3): o = f'anse_{h+1}'; B(o, None, (0, 0, 0)); P_ = [tuple(pol(120*h-300*u, 6+118*u, 58-12*u)) for u in np.linspace(0, 1, 13)]; M.filet(o, o, P_, [.6, 10, 13, 11, 7, .5], lambda m: V(m[0], 0, m[2]), 'm_filet', 13., 1.5, croix=False, t=.6)
    for i in range(16): a = 22.5*i; k = (1, .7, .86)[i%3]; M.langue(f'flamme_{i+1}', None, [tuple(pol(a, -2, 58)), tuple(pol(a+5, 14*k, 62)), tuple(pol(a-3, 30*k, 58)), tuple(pol(a+7, 50*k, 63))], [22, 24, 15, .6], pol(a, 0, 1), 'h_feu', croix=.5, den=1.5, ep=1., t=-.5)
    B('sol', None, (0, 1, 0)); M.box('sol', 'sol', (150, 150, 0), (0, 1, 0), rx(90), 'm_onde', 'n', 1); M.box('sol_b', 'sol', (120, 120, 0), (0, 1.6, 0), rx(90), 'h_lueur', 'n', 1, rayons=14, dur=1.)
    for i in range(18): o = f'braise_{i+1}'; c = pol(20*i, 0, 26+34*r.uniform()); B(o, None, c); t = r.uniform(2, 4.4); M.box(o, o, (t, t, t), c, fromE(r.uniform(-40, 40, 3)), 'm_vif', 'nsewud', 3)
    return M
def soleil():
    """le petit soleil (rayon 16) : une croute de braise, des arches de feu, une couronne de flammes, un halo transparent"""
    M = E(); B = M.bone; r = RS(6); B('soleil', None, (0, 0, 0)); M.rond('soleil', 'soleil', (0, 0, 0), 29, I3, 'e_soleil', .27, 2, den=2)
    for i in range(18): y = 1-2*(i+.5)/18; a = 137.5*i; q = math.sqrt(1-y*y); d = V(q*math.sin(math.radians(a)), y, q*math.cos(math.radians(a))); F = frame_zy(d, (.1, 1, .2)); w = r.uniform(6, 10); M.box(f'plaque_{i+1}', 'soleil', (w, w*.8, 2.6), d*14.2, F@rz(r.uniform(0, 90)), 'e_soleil', 'nsewud', 2, t=.7*(i%3)-.4)
    for i in range(6):                                                  # protuberances : des arches qui sortent et retombent
        d = norm(r.normal(size=3)); k = norm(np.cross(d, r.normal(size=3))); P_ = [tuple(d*13+k*4.6), tuple(d*18.4+k*4.8), tuple(d*21), tuple(d*18.4-k*4.8), tuple(d*13-k*4.6)]; M.boudin(f'arche_{i+1}', 'soleil', P_, [1.5, 1.1, .9, 1.1, 1.5], 'm_vif', 4., 2, up=(.1, 1, .2), den=2, t=-.9)
    B('halo', None, (0, 0, 0)); M.rond('halo', 'halo', (0, 0, 0), 36, I3, 'h_coque', .27, 1, den=2, arete=0); [M.box(f'halo_{j}', 'halo', (92, 92, 0), (0, 0, 0), (I3, ry(90), rx(90))[j], 'h_lueur', 'n', 1, rayons=13, dur=1.7) for j in range(3)]
    B('couronne', None, (0, 0, 0)); M.etoile('flamme', 'couronne', 26, 12.5, 13, 10, 'm_rouge', 9); return M
def souffle():
    """l'explosion (rayon 32) : une boule qui s'ouvre, des jets, un anneau, des braises et de la fumee"""
    M = E(); B = M.bone; r = RS(12); B('boule', None, (0, 0, 0)); M.rond('boule', 'boule', (0, 0, 0), 24, fromE((20, 30, 10)), 'm_corps', .27, 2, t=1.4, den=2); M.rond('boule_b', 'boule', (0, 0, 0), 34, I3, 'h_coque', .27, 1, den=2, arete=0); B('eclair', None, (0, 0, 0)); [M.box(f'eclair_{j}', 'eclair', (92, 92, 0), (0, 0, 0), (I3, ry(90), rx(90))[j], 'h_lueur', 'n', 1, rayons=11, dur=1.2) for j in range(3)]
    B('jets', None, (0, 0, 0)); M.etoile('jet', 'jets', 12, 6, 30, 13, 'm_rouge', 5); M.etoile('jeta', 'jets', 8, 5, 20, 12, 'h_feu', 15, t=-.2); B('fumees', None, (0, 0, 0)); M.etoile('fumee', 'fumees', 10, 14, 22, 15, 'm_fumee', 7, croix=.6); B('onde', None, (0, 0, 0)); M.box('onde', 'onde', (76, 76, 0), (0, 0, 0), rx(90), 'm_onde', 'n', 1)
    for i in range(16): d = norm(r.normal(size=3)); o = f'braise_{i+1}'; B(o, None, d*8); t = r.uniform(1.6, 3.4); M.box(o, o, (t, t, t), d*8, fromE(r.uniform(-40, 40, 3)), 'm_vif', 'nsewud', 3)
    return M
Y.update(m_mur=(FEU, .62, 'mur')); pg.ALPHA |= {'m_mur'}; pg.NOSOLID |= {'m_mur'}
AVANT_M2 = pm.paint
def paint(b, f, X):
    if b.mat not in Y or Y[b.mat][2] != 'mur': return AVANT_M2(b, f, X)
    # un voile de feu : pointu en haut, creuse de trous, plus clair au milieu
    R, A_, _ = Y[b.mat]; U, W, w, h = X['U'], X['V'], X['w'], X['h']; x = np.abs(2*U/w-1); k = 1-W/h; n_ = .6*vn(U*.16+7, W*.05, 1., 5)+.4*vn(U*.4, W*.12, 1., 9); l = (1-.55*k)*(.72+.5*n_); d = l-x; al = np.where((d > 0) & (k < .80+.4*n_), np.clip(A_*(.35+1.2*d)*(1.25-k), 0, .9), 0); al = np.where(al < .11, 0, np.round(al*10)/10); s = 6*(.34+.75*np.clip(d, 0, 1))+1.6*(n_-.5)-1.2*k; return rampe(R, np.clip(s, 0, 6)), al, np.ones(U.shape)
pm.paint = paint
def file_b(t): g = G(t); L_ = .3; g.tourne('balle', 0, 0, 360*t/L_); flamboie(g, [f'queue_{i+1}' for i in range(5)], t, L_, 5, 12, .14, 1); return g.fin()
def file_p(t):
    g = G(t); L_ = .6; flamboie(g, [f'flamme_{i+1}' for i in range(12)], t, L_, 5, 12, .12, 1); g.tourne('poing', 0, 0, 3*S_(t, L_)); [g.tourne(f'spirale_{h+1}', 0, 0, 360*t/L_) for h in range(2)]
    for i in range(12): v = (t/L_+.618*i)%1; a = 2.4*i+3*v; q = 8+8*v; n = f'braise_{i+1}'; g.bouge(n, q*sin(a), q*cos(a), 46*v-8); g.taille(n, max(.02, sin(math.pi*v))); g.tourne(n, 300*v, 200*v, 0)
    return g.fin()
def vole(t): g = G(t); L_ = .2; g.tourne('aile_right', 0, 0, 34*S_(t, L_)); g.tourne('aile_left', 0, 0, -34*S_(t, L_)); g.taille('luciole', 1+.12*S_(t, L_)); return g.fin()
def monte(t):
    g = G(t); L_ = 1.; g.tourne('coeur', 0, 60*t/L_*1, 0); k = 1+.06*S_(t, L_, 3); g.taille('coeur', k, 1+.04*S_(t, L_, 2, 1), k); [g.tourne(f'helice_{h+1}', 0, 90*t/L_, 0) for h in range(4)]; [g.tourne(f'anse_{h+1}', 0, -120*t/L_, 0) for h in range(3)]; flamboie(g, [f'flamme_{i+1}' for i in range(16)], t, L_, 4, 10, .20, 2); g.tourne('sol', 0, -120*t/L_*3, 0)
    for i in range(18): v = (t/L_+.618*i)%1; n = f'braise_{i+1}'; g.bouge(n, 10*sin(6*v+i), 140*v, 10*cos(6*v+i)); g.taille(n, max(.02, sin(math.pi*v)**.7)); g.tourne(n, 300*v, 200*v, 0)
    return g.fin()
def brule_s(t): g = G(t); L_ = 2.; g.tourne('soleil', 8*S_(t, L_), 360*t/L_/2*2, 0); k = 1+.04*S_(t, L_, 3); g.taille('halo', k); g.tourne('halo', 0, 0, 90*t/L_); g.tourne('couronne', 0, -360*t/L_, 0); flamboie(g, [f'flamme_{i+1}' for i in range(26)], t, L_, 5, 13, .18, 3); return g.fin()
def explose_m(t):
    g = G(t); u = t/.6; g.taille('boule', max(.02, 1.3*snap(t/.10)*(1-sm(.16, .42, t)))); g.taille('eclair', max(.02, 1.15*snap(t/.07)*(1-sm(.12, .36, t)))); g.taille('jets', max(.02, (.25+.85*snap(t/.22))*(1-sm(.34, .58, t)))); g.taille('fumees', max(.02, (.1+1.05*snap((t-.1)/.4))*(1-sm(.46, .6, t))) if t > .1 else .02); k = max(.02, (.15+.95*snap(u*1.2))*(1-sm(.46, .6, t))); g.taille('onde', k, 1, k); g.tourne('onde', 0, 200*u, 0); [g.tourne(f'jet_{i+1}_b', 15*sin(8*u+i), 0, 15*cos(8*u+i)) for i in range(12)]; R_ = np.random.RandomState(12)
    for i in range(16): d = norm(R_.normal(size=3)); R_.uniform(1.6, 3.4); R_.uniform(-40, 40, 3); q = 1-(1-u)**2; n = f'braise_{i+1}'; g.bouge(n, *(d*30*q-V(0, 26*u*u, 0))); g.tourne(n, 500*t, 300*t, 0); g.taille(n, max(.02, 1-sm(.32, .6, t)))
    return g.fin()
MODELES = dict(fire_bullet=(balle, 256, anim(file=(.3, True, file_b, 20)), CLAIR), fire_fist=(poing_feu, 1024, anim(file=(.6, True, file_p, 15)), CLAIR), fire_fly=(luciole, 128, anim(vole=(.2, True, vole, 20)), CLAIR), fire_pillar=(colonne, 1024, anim(monte=(1., True, monte, 12)), CLAIR), fire_sun=(soleil, 1024, anim(brule=(2., True, brule_s, 10)), CLAIR), fire_blast=(souffle, 1024, anim(explose=(.6, False, explose_m, 20)), CLAIR))
