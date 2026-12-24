"""Le fruit de la terre, embelli : les vrais blocs restent, on ajoute la lumiere d'ambre qui les habite (fissures, sceau aux montagnes, obelisques), la poussiere, les ondes de choc, le relief des dalles."""
from formes import *
AMB = hx('4a2004 9a4a08 ea8a14 ffbe3c ffe27e fff6cc ffffff'); POU = hx('4c3a28 6e563c 947656 b69872 d2b892 ead8ba faf0dc'); PIE = hx('1c1a1c 302d2e 4a4646 666060 847c78 a69c94 cabfb2')
Y.update(q_vif=(AMB, 1, 'vif'), q_lueur=(AMB, .85, 'lueur'), q_sceau=(AMB, .92, 'sceau'), q_cercle=(AMB, .85, 'cercle2'), q_coque=(AMB, .22, 'coque'), q_rayon=(AMB, .42, 'rayon'), q_filet=(AMB, .60, 'filet'), q_plan=(AMB, .56, 'plan'), q_poudre=(POU, 1, 'nuage'), q_brume=(POU, .34, 'coque'), q_jet=(POU, .74, 'plan'), q_trainee=(POU, .56, 'filet'), q_pierre=(PIE, 1, 'mat'), q_or=(hx('4a300c 8a5e18 cc9a30 f4cc60 ffe9a4 fff7da ffffff'), 1, 'or'), q_fente=(AMB, .95, 'fente'))
range_('q_', ('q_poudre', 'q_pierre')); pg.ALPHA.add('q_fente')
AVANT_X = pm.paint
def paint(b, f, X):
    if b.mat != 'q_fente': return AVANT_X(b, f, X)
    # une etoile de fissures incandescentes : coeur blanc, bord d'ambre, levre sombre
    R, A_, _ = Y[b.mat]; x, y = X['lx'], X['ly']; D_ = np.full(x.shape, 99.); p = b.p
    for P_, hw in p['traits']: D_ = np.minimum(D_, np.min([np.hypot(x-cx, y-cy)-w_ for (cx, cy), w_ in zip(P_, hw)], axis=0))
    al = np.where(D_ < 0, 1, np.where(D_ < .8, .92, np.where(D_ < 1.7, .74, np.where(D_ < 3.4, .22, 0)))); s = np.where(D_ < -.3, 6, np.where(D_ < 0, 5, np.where(D_ < .8, 3.2, np.where(D_ < 1.7, .2, 2.4)))); return rampe(R, s), al, np.ones(x.shape)
pm.paint = paint
class T_(N):
    def fentes(s, n, bone, O, F, R, nb, graine, large=1.2, den=2):
        """nb fissures brisees qui partent du centre, et leurs branches"""
        r = RS(graine); L_ = []
        def trait(c, a, l, k, w0):
            P_ = [V(*c)]
            for i in range(1, k+1): d = l*i/k; q = (1 if i%2 else -1)*l*.055*r.uniform(.4, 1.2); P_.append(V(c[0]+d*math.sin(a)+q*math.cos(a), c[1]+d*math.cos(a)-q*math.sin(a)))
            Q = np.concatenate([np.linspace(u, v, max(2, int(np.hypot(*(v-u))/.6)), endpoint=False) for u, v in zip(P_, P_[1:])]+[[P_[-1]]]); L_.append((Q, np.linspace(w0, .1, len(Q)))); return P_
        for i in range(nb):
            a = 2*math.pi*(i+.3+.4*r.uniform())/nb; l = R*r.uniform(.70, 1.); P_ = trait((0, 0), a, l, 7, large)
            for j in (2, 4, 5): trait(P_[j], a+(1 if (i+j)%2 else -1)*r.uniform(.5, 1.), l*(.44-.05*j), 3, large*.5)
        s.box(n, bone, (2.2*R, 2.2*R, 0), O, F, 'q_fente', 'n', den, traits=L_)
    def bouffee(s, n, bone, c, t, graine=1):
        """un petit nuage de poussiere, et sa couche transparente"""
        r = RS(graine); c = V(*c); s.rond(n, bone, c, V(1, .8, 1)*t, ry(r.uniform(0, 90)), 'q_poudre', .28, 1, t=.3); s.rond(n+'_b', bone, c+V(t*.4, t*.16, -t*.1), V(.7, .6, .7)*t, ry(r.uniform(0, 90)), 'q_poudre', .28, 1); s.rond(n+'_c', bone, c, V(1.35, 1.1, 1.35)*t, ry(r.uniform(0, 90)), 'q_brume', .28, 1, arete=0)
def habit():
    """ce qui habite un rocher en vol (fait pour un cube de 16, centre a l'origine) : des fissures sur ses six faces, un anneau de runes, un halo, sa trainee de poussiere (vers +Z)"""
    M = T_(); B = M.bone; B('fentes', None, (0, 0, 0))
    for j, (n_, R) in enumerate((((0, 0, -1), I3), ((0, 0, 1), ry(180)), ((1, 0, 0), ry(-90)), ((-1, 0, 0), ry(90)), ((0, 1, 0), rx(90)), ((0, -1, 0), rx(-90)))): M.fentes(f'fente_{j}', 'fentes', V(*n_)*8.25, R, 7.2, 5, 3+j, .42, 4)
    for j, E in enumerate(((74, 0, 16), (98, 30, -14))): o = f'anneau_{j+1}'; B(o, None, (0, 0, 0)); M.box(o, o, (34+5*j, 34+5*j, 0), (0, 0, 0), fromE(E), 'q_sceau' if j == 0 else 'q_cercle', 'n', 3, motif='terre')
    B('halo', None, (0, 0, 0)); [M.box(f'halo_{j}', 'halo', (44, 44, 0), (0, 0, 0), (I3, ry(90), rx(90))[j], 'q_lueur', 'n', 1, dur=1.7, t=-.8) for j in range(3)]
    B('trainee', None, (0, 0, 0)); [M.filet(f'trainee_{i}', 'trainee', [tuple(rz(60*i)@V(0, 6, 4)), tuple(rz(60*i+14)@V(0, 8.4, 16)), tuple(rz(60*i-8)@V(0, 6, 30)), tuple(rz(60*i+10)@V(0, 8, 46))], [8, 10, 7, .4], tuple(rz(60*i)@V(1, 0, 0)), 'q_trainee', 5., 2) for i in range(6)]
    for i in range(8): a = 45*i; o = f'braise_{i+1}'; c = V(9*math.sin(math.radians(a)), 9*math.cos(math.radians(a)), 6); B(o, None, c); t = 1.2+.5*(i%3); M.box(o, o, (t, t, t), c, fromE((20*i, 30, 0)), 'q_vif', 'nsewud', 4, t=.6)
    return M
def fissure_sol():
    """le sol qui se fend (rayon 32) : fissures d'ambre, rayons de lumiere qui en montent, poussiere"""
    M = T_(); B = M.bone; r = RS(6); B('fentes', None, (0, 0, 0)); M.fentes('fentes', 'fentes', (0, .5, 0), rx(90), 32, 9, 11, 1.5, 3); M.box('lueur', 'fentes', (64, 64, 0), (0, .3, 0), rx(90), 'q_lueur', 'n', 1, dur=1.7, t=-1.)
    for i in range(10): a = 137.5*i; q = 7+20*math.sqrt((i+.5)/10); o = f'rayon_{i+1}'; B(o, None, pol(a, 0, q)); h_ = 12+12*r.uniform(); [M.box(f'{o}_{j}', o, (3.4, h_, 0), pol(a, h_/2, q), ry(90*j+a), 'q_rayon', 'n', 2, v0=0., v1=1.) for j in range(2)]
    for i in range(9): a = 40*i; o = f'poudre_{i+1}'; c = pol(a, 2, 24+3*(i%3)); B(o, None, c); M.bouffee(o, o, c, 4.6+1.6*(i%3), i)
    return M
def choc():
    """un coup sur la terre (rayon 32) : l'eclair d'ambre, l'anneau, un bourrelet de poussiere, des jets, des colonnes"""
    M = T_(); B = M.bone; r = RS(8); B('eclair', None, (0, 0, 0)); M.etincelle('eclair', 'eclair', (0, 4, 0), 74, 'q_lueur', 1, 10); B('sceau', None, (0, 0, 0)); M.box('sceau', 'sceau', (70, 70, 0), (0, .6, 0), rx(90), 'q_sceau', 'n', 2, motif='terre'); B('jets', None, (0, 0, 0)); [M.langue(f'jet_{i+1}', 'jets', [tuple(pol(a, 0, 9)), tuple(pol(a+4, 9, 14)), tuple(pol(a-4, 18, 19)), tuple(pol(a+5, 22+6*(i%2), 27))], [8, 10, 7, .4], pol(a+90, 0, 1), 'q_jet' if i%2 else 'q_plan', croix=.7, den=2, ep=.7) for i, a in enumerate(range(0, 360, 36))]
    for i in range(16): a = 22.5*i; o = f'poudre_{i+1}'; c = pol(a, 3.4, 18); B(o, None, c); M.bouffee(o, o, c, 6.4+2.2*(i%3), i)
    return M
def crete():
    """le front de la vague de terre (48 de large, vers -Z) : des bouffees qui roulent, une crete de lumiere, des gerbes"""
    M = T_(); B = M.bone; r = RS(3)
    for i in range(7): x = -21+7*i; o = f'bouffee_{i+1}'; c = V(x, 4+2*(i%2), -5+4*(i%2)); B(o, None, c); M.bouffee(o, o, c, 8+2.4*((i*2)%3), i)
    B('arete', None, (0, 0, 0)); M.filet('arete', 'arete', [(-26, 2, -4), (-14, 6, -8), (0, 8, -9.4), (14, 6, -8), (26, 2, -4)], [.4, 4, 6, 4, .4], (0, .4, -1), 'q_filet', 5., 3)
    for i in range(6): x = -20+8*i; M.langue(f'gerbe_{i+1}', None, [(x, 0, -6), (x*1.05, 8, -9), (x*1.1, 15+4*(i%2), -8), (x*1.16, 18+6*(i%2), -2)], [7, 8, 5, .4], (0, .2, -1), 'q_jet' if i%2 else 'q_plan', croix=.6, den=2, ep=.6)
    B('sol', None, (0, 0, 0)); M.box('sol', 'sol', (58, 34, 0), (0, .5, 2), rx(90), 'q_lueur', 'n', 1, dur=1.4, t=-.6); return M
def obelisque():
    """un obelisque de l'arene (14 de large, 46 de haut) : pierre sculptee, runes d'ambre, pointe d'or, un anneau et des pierres qui flottent"""
    M = T_(); B = M.bone; r = RS(4); B('pierre', None, (0, 0, 0)); M.rond('socle', 'pierre', (0, 2, 0), (15, 4, 15), I3, 'q_pierre', .18, 1, t=-.4); M.rond('socle_b', 'pierre', (0, 5, 0), (12.4, 2.6, 12.4), I3, 'q_pierre', .18, 1, t=.3)
    for i, (w, y, h_) in enumerate(((10., 12, 12), (9., 23, 10.4), (8., 32.4, 8.8))): M.rond(f'fut_{i}', 'pierre', (0, y, 0), (w, h_, w), I3, 'q_pierre', .14, 1, t=.15*i); M.rond(f'joint_{i}', 'pierre', (0, y+h_/2+.1, 0), (w+.8, 1.2, w+.8), I3, 'q_or', .2, 1, t=-.4)
    [M.box(f'pointe_{j}', 'pierre', (6.4-1.9*j, 2.3, 6.4-1.9*j), (0, 38.6+2.1*j, 0), I3, 'q_or', 'nsewu', 4, t=.4*j) for j in range(3)]; M.rond('gemme', 'pierre', (0, 46.4, 0), 2.8, fromE((45, 0, 35)), 'q_vif', .26, 1, t=.6)
    for j in range(4):                                                  # sur chaque face : une montagne, un trait brise, un losange
        F = ry(90*j); q = lambda n, x, y, z, T2, e=0, **o: M.box(f'rune_{j}_{n}', 'pierre', T2, F@V(x, y, -z), F@rz(e), 'q_vif', 'nsewud', 4, **{'t': .3, **o}); q('m1', -1.4, 13, 5.1, (.9, 5.4, .4), -32); q('m2', 1.4, 13, 5.1, (.9, 5.4, .4), 32); q('m3', 0, 9.6, 5.1, (5.6, .9, .4)); q('z1', -.9, 24.8, 4.6, (.9, 3., .4), 40); q('z2', .3, 22.8, 4.6, (.9, 3., .4), -40); q('z3', -.5, 20.6, 4.6, (.9, 2.6, .4), 40); q('l', 0, 32.4, 4.1, (2.4, 2.4, .4), 45, t=.8)
    B('anneau', None, (0, 30, 0)); M.box('anneau', 'anneau', (26, 26, 0), (0, 30, 0), rx(90), 'q_sceau', 'n', 4, motif='terre'); B('halo', None, (0, 46, 0)); M.etincelle('halo', 'halo', (0, 46.4, 0), 30, 'q_lueur', 1, 6)
    for i in range(5): a = 72*i; o = f'caillou_{i+1}'; c = pol(a, 18+4*(i%3), 11.4); B(o, None, c); t = 1.6+.6*(i%3); M.rond(o, o, c, (t, t*.8, t), fromE(r.uniform(-40, 40, 3)), 'q_pierre', .24, 1, t=.4)
    B('rayon', None, (0, 0, 0)); [M.box(f'rayon_{j}', 'rayon', (5, 60, 0), (0, 76, 0), ry(90*j), 'q_rayon', 'n', 1, v0=0., v1=1.) for j in range(2)]; return M
def sceau_terre():
    """le sceau divin au sol (rayon 64) : deux cercles qui tournent, six bornes de pierre, une couronne de lumiere"""
    M = T_(); B = M.bone; B('sol', None, (0, 0, 0)); M.box('sol', 'sol', (128, 128, 0), (0, .5, 0), rx(90), 'q_sceau', 'n', 2.5, motif='terre'); B('sol_b', None, (0, 0, 0)); M.box('sol_b', 'sol_b', (100, 100, 0), (0, .9, 0), rx(90), 'q_cercle', 'n', 1); B('lueur', None, (0, 0, 0)); M.box('lueur', 'lueur', (144, 144, 0), (0, .2, 0), rx(90), 'q_lueur', 'n', .5, dur=1.4, t=-.8)
    for i in range(6): a = 60*i; o = f'borne_{i+1}'; B(o, None, pol(a, 0, 52)); M.rond(o+'_a', o, pol(a, 4, 52), (6, 9, 6), ry(-a), 'q_pierre', .16, 1); M.rond(o+'_b', o, pol(a, 10, 52), (4.4, 4.4, 4.4), ry(-a)@rz(45), 'q_or', .2, 1, t=.2); M.box(o+'_r', o, (1., 5, .5), pol(a, 4, 55.2), ry(-a), 'q_vif', 'nsewud', 4); [M.box(f'{o}_l{j}', o, (4, 26, 0), pol(a, 24, 52), ry(90*j-a), 'q_rayon', 'n', 2, v0=0., v1=1.) for j in range(2)]
    B('rideau', None, (0, 0, 0)); [M.box(f'rideau_{i}', 'rideau', (13, 13, 0), pol(11.25*i*2, 6.5, 62), ry(-22.5*i), 'q_rayon', 'n', 1, v0=0., v1=1., t=-.4) for i in range(16)]; return M
def dalle():
    """le relief d'une dalle (48 de large, 64 de haut, face vers -Z, posee au sol) : une main sculptee aux lignes d'ambre, un cadre, des coins d'or"""
    M = T_(); B = M.bone; B('relief', None, (0, 0, 0)); q = lambda n, x, y, T2, e=0, z=0., mat='q_pierre', **o: M.rond(n, 'relief', (x, y, -1.-z), T2, rz(e), mat, .16, 1, den=2, **o)
    q('paume', 0, 24, (22, 20, 4)); q('talon', 0, 13, (17, 6, 3.6), t=-.3)
    for i, (x, h_, e) in enumerate(((-8.6, 13, 7), (-2.9, 17, 2), (2.9, 17.6, -2), (8.6, 14, -7))): q(f'doigt_{i}', x-e*.12, 34+h_/2, (4.8, h_, 3.8), e, t=.2); q(f'phalange_{i}', x-e*.12-math.sin(math.radians(e))*h_*.24, 34+h_*.72, (5.2, 1.2, 4.4), e, t=-.8)
    q('pouce_a', -14, 22, (6, 12, 3.8), 38); q('pouce_b', -18.6, 29.6, (4.8, 8, 3.6), 24, t=.2)
    for n, x, y, T2, e in (('l1', 0, 27, (17, 1.1, 5), 10), ('l2', 1, 22, (15, 1.1, 5), -14), ('l3', -4.4, 22, (1.1, 13, 5), 16)): M.box(n, 'relief', T2, (x, y, -1.4), rz(e), 'q_vif', 'nsewud', 3, t=.2)
    M.rond('gemme', 'relief', (0, 24.4, -3.4), (5, 5, 3), rz(45), 'q_vif', .24, 1, t=.7); M.box('gemme_l', 'relief', (38, 38, 0), (0, 24.4, -4.6), I3, 'q_lueur', 'n', 1, dur=1.5, t=-.5)
    for l in (1, -1): M.box(f'cadre_v{l}', 'relief', (2.4, 60, 2.6), (22*l, 32, -.7), I3, 'q_pierre', 'nsewud', 2, t=.5); M.box(f'cadre_h{l}', 'relief', (46, 2.4, 2.6), (0, 32+29*l, -.7), I3, 'q_pierre', 'nsewud', 2, t=.5); [M.rond(f'coin_{l}_{k}', 'relief', (22*l, 32+29*k, -1.6), (5, 5, 3.4), rz(45), 'q_or', .2, 1) for k in (1, -1)]
    B('fentes', None, (0, 0, 0)); M.fentes('fentes', 'fentes', (0, 24, -.35), I3, 28, 8, 5, .9, 2); return M
def habite(t):
    g = G(t); L_ = 2.; g.tourne('anneau_1', 0, 0, 0); g.tourne('anneau_1', 0, 360*t/L_, 0); g.tourne('anneau_2', 0, -360*t/L_, 0); k = 1+.10*S_(t, L_, 2); g.taille('halo', k); g.tourne('trainee', 0, 0, 180*t/L_*2)
    for i in range(8): v = (t/L_*2+.618*i)%1; g.bouge(f'braise_{i+1}', 0, 0, 30*v); g.taille(f'braise_{i+1}', max(.02, min(1, 5*v, 4*(1-v))))
    return g.fin()
def fend(t):
    """le sol se fend (.4 s)"""
    g = G(t); k = max(.02, snap(t/.3)); g.taille('fentes', k, 1, k); [g.taille(f'rayon_{i+1}', max(.02, snap((t-.03*i)/.2)), max(.02, snap((t-.03*i)/.25)), 1) for i in range(10)]; [(g.taille(f'poudre_{i+1}', max(.02, snap(t/.3)*(1.1-.3*sm(.3, .4, t)))), g.bouge(f'poudre_{i+1}', *(pol(40*i, 0, 1)*-14*(1-k)))) for i in range(9)]; return g.fin()
def couve(t):
    g = G(t); L_ = 1.6; g.taille('fentes', 1+.02*S_(t, L_, 1), 1, 1+.02*S_(t, L_, 1)); [g.taille(f'rayon_{i+1}', 1, .72+.32*S_(t, L_, 1, 1.9*i), 1) for i in range(10)]
    for i in range(9): v = (t/L_+.618*i)%1; g.bouge(f'poudre_{i+1}', 0, 7*v, 0); g.taille(f'poudre_{i+1}', max(.02, min(1, 5*v)*(1-v)**.6*1.1)); g.tourne(f'poudre_{i+1}', 0, 90*v, 0)
    return g.fin()
def frappe_t(t):
    g = G(t); u = t/.75; g.taille('eclair', max(.02, 1.15*snap(t/.07)*(1-sm(.12, .42, t)))); k = max(.02, (.15+.95*snap(u*1.2))*(1-sm(.5, .74, t))); g.taille('sceau', k, 1, k); g.tourne('sceau', 0, 50*u, 0); g.taille('jets', max(.02, (.3+.8*snap(t/.2))*(1-sm(.40, .70, t))))
    for i in range(16): d = pol(22.5*i, 0, 1); q = snap(u); g.bouge(f'poudre_{i+1}', *(d*(18*q-6)+V(0, 5*u, 0))); g.tourne(f'poudre_{i+1}', 0, 160*u, 0); g.taille(f'poudre_{i+1}', max(.02, (.4+.9*q)*(1-sm(.36, .74, t))))
    return g.fin()
def roule(t):
    g = G(t); L_ = .6; [(g.tourne(f'bouffee_{i+1}', -360*t/L_ if i%2 else -360*t/L_, 0, 0), g.bouge(f'bouffee_{i+1}', 0, 2.4*S_(t, L_, 1, 1.4*i), 0)) for i in range(7)]; flamboie(g, [f'gerbe_{i+1}' for i in range(6)], t, L_, 6, 14, .22, 1); g.taille('arete', 1, 1+.12*S_(t, L_, 2), 1); return g.fin()
def sort_o(t):
    """il sort du mur (.6 s)"""
    g = G(t); u = snap(t/.5); g.bouge('pierre', 0, -48*(1-u), 0); g.tourne('pierre', 0, 0, 3*sin(40*t)*(1-u)); k = max(.02, snap((t-.3)/.3)); [g.taille(n, k) for n in ['anneau', 'halo', 'rayon']+[f'caillou_{i+1}' for i in range(5)]]; return g.fin()
def veille(t):
    g = G(t); L_ = 3.; g.tourne('anneau', 0, 360*t/L_, 0); g.bouge('anneau', 0, 2*S_(t, L_, 1), 0); k = 1+.14*S_(t, L_, 3); g.taille('halo', k); q = 1+.2*S_(t, L_, 2, 1); g.taille('rayon', q, 1, q)
    for i in range(5): a = math.radians(72*i); w = a+2*math.pi*t/L_; g.bouge(f'caillou_{i+1}', 11.4*(sin(w)-sin(a)), 1.6*S_(t, L_, 2, i), -11.4*(cos(w)-cos(a))); g.tourne(f'caillou_{i+1}', 0, 360*t/L_, 0)
    return g.fin()
def tourne_st(t):
    g = G(t); L_ = 6.; g.tourne('sol', 0, 60*t/L_, 0); g.tourne('sol_b', 0, -90*t/L_, 0); k = 1+.05*S_(t, L_, 4); g.taille('lueur', k, 1, k); [(g.bouge(f'borne_{i+1}', 0, 1.4*S_(t, L_, 2, i), 0)) for i in range(6)]; g.taille('rideau', 1, .8+.25*S_(t, L_, 3), 1); return g.fin()
def eveille(t): g = G(t); k = 1.+.03*S_(t, 1., 2); g.taille('relief', 1, 1, 1+.12*S_(t, 1., 1)); g.taille('fentes', k, k, 1); return g.fin()
MODELES = dict(earth_boulder=(habit, 512, anim(habite=(2., True, habite, 12)), CLAIR), earth_crack=(fissure_sol, 512, anim(fend=(.4, False, fend, 20), couve=(1.6, True, couve, 12)), CLAIR), earth_shock=(choc, 512, anim(frappe=(.75, False, frappe_t, 20)), CLAIR), earth_crest=(crete, 512, anim(roule=(.6, True, roule, 15)), CLAIR), earth_obelisk=(obelisque, 512, anim(sort=(.6, False, sort_o, 20), veille=(3., True, veille, 10)), CLAIR), earth_seal=(sceau_terre, 1024, anim(tourne=(6., True, tourne_st, 6)), CLAIR), earth_slab=(dalle, 512, anim(eveille=(1., True, eveille, 10)), CLAIR))
