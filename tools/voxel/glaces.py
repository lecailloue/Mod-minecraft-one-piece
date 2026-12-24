"""La glace d'Aokiji : lances barbelees, grand faisan de cristal, prison de glace et ere glaciaire. Coeur clair, facettes blanches, une couche transparente par-dessus."""
from elements import *
Y.update(i_filet=(GLA, .56, 'filet'), i_plan=(GLA, .56, 'plan'), i_coque=(GLA, .20, 'coque'), i_lueur=(GLA, .75, 'lueur'), i_vif=(GLA, 1, 'vif'), i_oeil=(hx('0b2a5e 14509c 2387d6 4fb8f2 90dcff ccf2ff ffffff'), 1, 'vif'), i_onde=(GLA, .7, 'onde2'))
pg.ALPHA |= {'i_filet', 'i_plan', 'i_lueur', 'i_onde'}; pg.NOSOLID |= {'i_filet', 'i_plan', 'i_coque', 'i_lueur', 'i_vif', 'i_oeil', 'i_onde'}
AVANT_I = pm.paint
def paint(b, f, X):
    if b.mat not in Y or Y[b.mat][2] != 'onde2': return AVANT_I(b, f, X)
    R, A_, _ = Y[b.mat]; U, W, w, h = X['U'], X['V'], X['w'], X['h']; k = 1-W/h; n_ = vn(U*.5+7, W*.3, 1., 5); l = .35+.6*n_+.25*np.abs(((U*.9) % 4)-2); al = np.where(k < l, A_*(1.05-.7*k), 0); al = np.where(al < .11, 0, al); s = 6*(.45+.5*(np.abs(k-l) < .06)+.2*n_); return rampe(R, np.clip(s, 0, 6)), al, np.ones(U.shape)
pm.paint = paint
class Gl(E):
    def cristal(s, n, bone, c, d, L_, w, tours=0., mat='e_cristal', coeur=True, den=3, **p):
        """un cristal pose en c, pointe vers d : un prisme a deux boites croisees, une pointe en trois etages, une ame blanche"""
        d = norm(d); F = frame_zy(np.cross(d, (.3, .2, 1)) if abs(d[2]) < .95 else np.cross(d, (.2, 1, .1)), d)@ry(tours); c = V(*c); b = lambda k, y, T_, e=0., m=mat, **o: s.box(f'{n}_{k}', bone, T_, c+F@V(0, y, 0), F@ry(e), m, 'nsewud', den, **{**p, **o})
        for j in range(2): b(f'a{j}', L_*.34, (w, L_*.68, w), 45*j); b(f'b{j}', L_*.76, (w*.70, L_*.20, w*.70), 45*j+20, t=p.get('t', 0)+.3)
        b('c', L_*.93, (w*.38, L_*.16, w*.38), 10, t=p.get('t', 0)+.7); coeur and b('d', L_*.36, (w*.40, L_*.62, w*.40), 22, 'e_glace', t=.8)
def lance():
    """la lance (pointe vers -Z, 46 de long) : fer barbele, hampe torsadee, givre qui s'enroule"""
    M = Gl(); B = M.bone; r = RS(2); B('lance', None, (0, 0, 0)); M.cristal('fer', 'lance', (0, 0, -6), (0, 0, -1), 24, 5.4, den=4)
    for i in range(4): a = 90*i+45; d = V(math.sin(math.radians(a)), math.cos(math.radians(a)), 0); M.cristal(f'barbe_{i+1}', 'lance', d*2+V(0, 0, -9), d*.75+V(0, 0, 1), 10.4, 2.6, coeur=False); M.cristal(f'aileron_{i+1}', 'lance', d*1.6+V(0, 0, 13), d*.62+V(0, 0, 1), 8.4, 2.2, coeur=False)
    for i in range(6): M.box(f'hampe_{i+1}', 'lance', (3.3, 3.3, 4.6), (0, 0, -3.6+4.1*i), rz(30*i), 'e_glace' if i%2 else 'e_cristal', 'nsewud', 4, t=.4)
    M.rond('bague', 'lance', (0, 0, -6.6), (6.6, 6.6, 3), rz(20), 'e_glace', .24, 1, t=.3); M.box('lueur', 'lance', (34, 34, 0), (0, 0, -8), I3, 'i_lueur', 'n', 1, dur=1.8)
    for h in range(2): o = f'givre_{h+1}'; B(o, None, (0, 0, 0)); M.filet(o, o, [(q*math.sin(a), q*math.cos(a), -18+52*u) for u in np.linspace(0, 1, 11) for q, a in [(5.4+2.6*u, math.radians(180*h+420*u))]], [.3, 2.2, 3.2, 3, 1.8, .3], lambda m: V(m[0], m[1], .001), 'i_filet', 5., 3, croix=False)
    for i in range(8): o = f'flocon_{i+1}'; B(o, None, (0, 0, 10)); t = r.uniform(.8, 1.7); M.box(o, o, (t, t, t), (0, 0, 10), fromE(r.uniform(-50, 50, 3)), 'i_vif', 'nsewud', 4, t=.6)
    return M
def faisan():
    """le faisan de glace (envergure 86, le bec vers -Z, le corps en (0, 0, 0))"""
    M = Gl(); B = M.bone; r = RS(3); B('corps', None, (0, 0, 0)); M.rond('ventre', 'corps', (0, -.6, 1), (10, 9.4, 18), rx(-6), 'e_glace', .24, 2, t=.1); M.rond('gorge', 'corps', (0, .8, -8.4), (8.2, 8.6, 8), rx(14), 'e_glace', .24, 1, t=.4); M.rond('croupe', 'corps', (0, .8, 10.6), (7, 6.4, 8), rx(8), 'e_glace', .24, 1); M.rond('voile', 'corps', (0, 0, .4), (13.4, 12.4, 27), I3, 'i_coque', .27, 1, arete=0)
    for i in range(9): z = -10+2.6*i; [M.cristal(f'ecaille_{i+1}{s_}', 'corps', (3.4*s_, 1.4-1.2*(i%2), z), (.9*s_, .25, 1.1), 6, 2.2, coeur=False) for s_ in (1, -1)]
    B('cou', 'corps', (0, 2.6, -10)); M.boudin('cou', 'cou', [(0, 2, -10), (0, 6, -14), (0, 11.4, -15.6), (0, 15, -17.6)], [4.0, 3.2, 2.7, 2.6], 'e_glace', 2.8, 2, den=3, t=.4); B('tete', 'cou', (0, 15, -17.6)); M.rond('tete', 'tete', (0, 16, -18.6), (5.4, 5.2, 7), rx(-6), 'e_glace', .24, 1, t=.6); M.cristal('bec', 'tete', (0, 15.2, -20.8), (0, -.34, -1), 11, 3., den=4, t=.4); M.cristal('bec_b', 'tete', (0, 13.8, -20.4), (0, -.52, -1), 7, 2.2, coeur=False, den=4)
    for s_ in (1, -1): M.box(f'oeil_{s_}', 'tete', (.7, 1.3, 1.7), (2.8*s_, 17, -20), rz(12*s_), 'i_oeil', 'nsewud', 5, t=-.6); M.box(f'sourcil_{s_}', 'tete', (1., .8, 3.6), (2.8*s_, 18.3, -20), rx(-14)@rz(16*s_), 'e_glace', 'nsewud', 4, t=1.); M.cristal(f'joue_{s_}', 'tete', (2.3*s_, 15.4, -16.6), (.7*s_, -.3, 1), 6.4, 1.8, coeur=False)
    for i in range(5): M.cristal(f'huppe_{i+1}', 'tete', (0, 18.2-.3*i, -18.4+1.3*i), (.22*(-1)**i, 1.1-.18*i, .75+.3*i), 8.6+1.6*i, 1.9, coeur=False, t=.5)
    for s_, c in ((1, 'right'), (-1, 'left')):
        o = f'aile_{c}'; B(o, 'corps', (4.4*s_, 3, -4)); M.boudin(o+'_bras', o, [(3.6*s_, 2.8, -4), (12*s_, 6.4, -7), (20*s_, 6.8, -8)], [2.9, 2.4, 2.], 'e_glace', 3., 2, den=3, t=.4); q = f'avant_aile_{c}'; B(q, o, (20*s_, 6.8, -8)); M.boudin(q+'_bras', q, [(20*s_, 6.8, -8), (30*s_, 5.4, -7), (38*s_, 3, -3)], [2., 1.7, 1.], 'e_glace', 3., 2, den=3, t=.5)
        for i in range(10): u = i/9; b_ = o if u < .45 else q; x = 5+31*u; r0 = V(x*s_, 4.6+2.*math.sin(3.1*u), -5.4-2.4*math.sin(3.1*u)+4*u*u); d = V((.16+1.5*u**1.6)*s_, -.05, 1.); L_ = 15+9*math.sin(math.pi*min(1, .25+u*.85)); M.box(f'{o}_plume{i+1}', b_, (4.4, .9, L_*.74), r0+norm(d)*L_*.37, frame_zy(d, (0, 1, 0)), 'e_cristal', 'nsewud', 3, t=.4*(i%2)); M.cristal(f'{o}_pointe{i+1}', b_, r0+norm(d)*L_*.62, d, L_*.52, 2.4, coeur=False, t=.4); M.box(f'{o}_couv{i+1}', b_, (3.8, 1.1, L_*.40), r0+norm(d)*L_*.17+V(0, .9, 0), frame_zy(d, (0, 1, 0)), 'e_glace', 'nsewud', 3, t=.6)
        M.cristal(f'griffe_{c}', q, (37*s_, 3.4, -4), (.7*s_, .1, -.8), 7, 2.2)
    B('queue', 'corps', (0, 1.6, 13))
    for i in range(7): x = i-3; o = f'plume_{i+1}'; B(o, 'queue', (.7*x, 1.8, 14)); L_ = 40-3.6*abs(x); P_ = [V(.7*x, 1.8, 13), V(2.*x, 4.6, 13+L_*.34), V(3.6*x, 4, 13+L_*.7), V(5.6*x, -.4, 13+L_)]; M.ruban(o, o, [tuple(q_) for q_ in P_], [2.2, 3.4, 3.2, .5], .9, (0, 1, 0), 'e_cristal', 3.8, faces='nsewud', den=3, t=.3*(i%2)); M.filet(o+'_v', o, [tuple(q_+V(0, .5, 0)) for q_ in P_], [2., 4.6, 4.8, .5], (0, 1, 0), 'i_filet', 6., 2, croix=False, noyau=0); M.box(o+'_oeil', o, (2.6, 1.3, 3.2), P_[2]+V(0, .5, 0), I3, 'i_vif', 'nsewud', 4, t=.4)
    for i in range(10): o = f'flocon_{i+1}'; B(o, None, (0, 0, 12)); t = r.uniform(1., 2.2); M.box(o, o, (t, t, t), (0, 0, 12), fromE(r.uniform(-50, 50, 3)), 'i_vif', 'nsewud', 4, t=.6)
    return M
def prison():
    """la prison de glace, pour un etre de 16 de large et 32 de haut : un bloc transparent, des cristaux au pied et aux epaules"""
    M = Gl(); B = M.bone; r = RS(9); B('bloc', None, (0, 0, 0)); M.rond('bloc', 'bloc', (0, 17, 0), (19, 35, 19), I3, 'e_bloc', .16, 1, den=2); M.rond('bloc_b', 'bloc', (0, 16.6, 0), (22.6, 31, 22.6), ry(45), 'i_coque', .2, 1, den=2, arete=0)
    for i in range(12): a = 30*i+r.uniform(-8, 8); L_ = r.uniform(11, 25); o = f'pied_{i+1}'; B(o, None, pol(a, 0, 9)); M.cristal(o, o, pol(a, -1, 8.4), pol(a, 1.8, 1.), L_, r.uniform(3.4, 5.6), coeur=i%2 == 0, tours=20*i)
    for i in range(7): a = 51*i+20; y = 24+9*(i%3)/2; o = f'haut_{i+1}'; B(o, None, pol(a, y, 7)); M.cristal(o, o, pol(a, y, 7), pol(a, .9+.5*(i%2), 1.), r.uniform(7, 13), r.uniform(2.4, 3.8), coeur=False, tours=30*i)
    B('sol', None, (0, .3, 0)); M.box('sol', 'sol', (46, 46, 0), (0, .3, 0), rx(90), 'e_givre', 'n', 2)
    for i in range(7): o = f'eclat_{i+1}'; c = pol(51*i, 6+4*i, 13); B(o, None, c); [M.box(f'{o}_{j}', o, ((.6, 3.2), (3.2, .6))[j]+(.6,), c, ry(-51*i), 'i_vif', 'nsewud', 5, t=1.) for j in range(2)]
    return M
def ere():
    """l'ere glaciaire : un disque de givre (rayon 64), l'onde qui avance (16 de large, vers -Z), six pics et une fleur de glace"""
    M = Gl(); B = M.bone; r = RS(5); B('sol', None, (0, .4, 0)); M.box('sol', 'sol', (128, 128, 0), (0, .5, 0), rx(90), 'e_givre', 'n', 2); B('front', None, (0, 0, 0)); M.box('front_a', 'front', (17, 15, 0), (0, 6.6, 1.6), rx(-20), 'i_onde', 'n', 2); M.box('front_b', 'front', (17, 10, 0), (0, 4.4, 5), rx(-34), 'i_onde', 'n', 2, t=-.5); [M.cristal(f'front_c{i}', 'front', (-5+5*i, -1, 0), (.25*(i-1), 1, -.5), (9, 13, 8)[i], 3., coeur=False) for i in range(3)]
    for v in range(6):
        o = f'pic_{v+1}'; B(o, None, (0, 0, 0)); L_ = (16, 13, 18, 11, 15, 20)[v]; M.cristal(o+'_a', o, (0, -1, 0), (.06*(v-2), 1, .05*(v%3)), L_, 4.4+.3*(v%3), tours=15*v)
        for j in range(2+v%2): a = 120*j+40*v; M.cristal(f'{o}_b{j}', o, pol(a, -1, 2.2), pol(a, 1.5, .8+.2*j), L_*(.62-.1*j), 3.1, coeur=False, tours=25*j)
    B('fleur', None, (0, 0, 0))
    for c_, (N, L_, w, e) in enumerate(((8, 22, 5.6, .72), (6, 19, 4.6, 1.5), (4, 17, 3.8, 3.4))): [M.cristal(f'petale_{c_}{i}', 'fleur', pol(360/N*i+20*c_, 0, 3-c_*.8), pol(360/N*i+20*c_, e, 1.), L_, w, coeur=c_ == 1, tours=10*i, t=.2*c_) for i in range(N)]
    return M
def vrille_g(t):
    g = G(t); L_ = .6; g.tourne('lance', 0, 0, 360*t/L_); [g.tourne(f'givre_{h+1}', 0, 0, -360*t/L_) for h in range(2)]
    for i in range(8): v = (t/L_+.618*i)%1; a = 2.4*i+2*v; q = 4+4*v; n = f'flocon_{i+1}'; g.bouge(n, q*sin(a), q*cos(a), 34*v-4); g.taille(n, max(.02, sin(math.pi*v))); g.tourne(n, 300*v, 200*v, 0)
    return g.fin()
def vole_g(t):
    g = G(t); L_ = .8; f = S_(t, L_)
    for s_, c in ((1, 'right'), (-1, 'left')): g.tourne(f'aile_{c}', 0, 0, s_*(30*f+4)); g.tourne(f'avant_aile_{c}', 0, 0, s_*(26*S_(t, L_, 1, -.9)))
    g.bouge('corps', 0, -2.4*S_(t, L_, 1, .2), 0); g.tourne('corps', 2.5*S_(t, L_, 1, 1), 0, 0); g.tourne('cou', 5*S_(t, L_, 1, 1.6), 0, 0); g.tourne('tete', -5*S_(t, L_, 1, 1.2), 0, 0); g.tourne('queue', 7*S_(t, L_, 1, -1), 0, 0); [g.tourne(f'plume_{i+1}', 6*S_(t, L_, 1, -1.4-.2*i), 3*S_(t, L_, 1, .5*i), 0) for i in range(7)]
    for i in range(10): v = (t/L_+.618*i)%1; a = 2.4*i; q = 14+18*(i%3)/2; n = f'flocon_{i+1}'; g.bouge(n, q*sin(a), .5*q*cos(a), 40*v-10); g.taille(n, max(.02, sin(math.pi*v))); g.tourne(n, 300*v, 200*v, 0)
    return g.fin()
def prend(t):
    """la glace pousse d'un coup (.35 s), puis scintille"""
    g = G(t); q = snap(t/.22); g.taille('bloc', max(.02, .3+.7*q), max(.02, q), max(.02, .3+.7*q)); g.taille('sol', max(.02, snap(t/.3)), 1, max(.02, snap(t/.3)))
    for i in range(12): k = max(.02, snap((t-.015*i)/.12)) if t > .015*i else .02; g.taille(f'pied_{i+1}', k)
    for i in range(7): k = max(.02, snap((t-.16-.02*i)/.12)) if t > .16+.02*i else .02; g.taille(f'haut_{i+1}', k); g.taille(f'eclat_{i+1}', .02)
    return g.fin()
def scintille(t): g = G(t); L_ = 2.1; [g.taille(f'eclat_{i+1}', max(.02, 1.3*max(0, sin(math.pi*((t/L_*7-i) % 7)/1.) if (t/L_*7-i) % 7 < 1 else 0))) for i in range(7)]; return g.fin()
def avance(t): g = G(t); L_ = .4; g.taille('front', 1, 1+.12*S_(t, L_), 1); return g.fin()
MODELES = dict(ice_lance=(lance, 512, anim(vrille=(.6, True, vrille_g, 15)), CLAIR), ice_pheasant=(faisan, 1024, anim(vole=(.8, True, vole_g, 15)), CLAIR), ice_prison=(prison, 512, anim(prend=(.4, False, prend, 20), scintille=(2.1, True, scintille, 10)), CLAIR), ice_age=(ere, 512, anim(avance=(.4, True, avance, 10)), CLAIR))
