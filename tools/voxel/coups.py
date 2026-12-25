"""Les coups du caoutchouc, un impact par forme : l'etoile de dessin anime (premiere forme), la vrille de vapeur (seconde), les eclats de cristal (Fulgurance), la membrane qui rebondit (ballon). Celui du Colosse est gum_burst (ressorts.py)."""
from ressorts import *
import ressorts
JAU = hx('8a2c08 c8500e f28a1e ffc040 ffe07a fff4c2 ffffff'); ROU = hx('4a0810 86141c c22c30 ee5446 ff8c74 ffc4b0 fff0e8'); CRI = hx('0c060b 150910 220b14 380d1a 5a1021 861529 ba2036 ec3c48 ff7c7a ffd6ce'); BLA = hx('b8b0c4 d4ccdc e8e2ee f6f2f8 ffffff ffffff')
Y.update(c_jaune=(JAU, 1, 'mat'), c_vif=(JAU, 1, 'vif'), c_rouge=(ROU, 1, 'caout2'), c_cristal=(CRI, 1, 'fulgur'), c_lueur=(JAU, .85, 'lueur'), c_lueurr=(CRI, .85, 'lueur'), c_coque=(JAU, .20, 'coque'), c_cercle=(JAU, .80, 'cercle2'), c_cercler=(CRI, .85, 'cercle2'), c_blanc=(BLA, .92, 'filet'), c_plan=(BLA, .60, 'plan'), c_planj=(JAU, .55, 'plan'))
formes.range_('c_', ('c_jaune', 'c_rouge', 'c_cristal'))
AVANT_C = pm.paint
def paint(b, f, X):
    m = b.mat
    if m not in Y or Y[m][2] not in ('fulgur', 'caout2'): return AVANT_C(b, f, X)
    R, A_, g = Y[m]; p = b.p; sd = seed(b.name)+ord(f); U, W, w, h = X['U'], X['V'], X['w'], X['h']; sh = U.shape; n = X['n']; M_ = len(R)-1; px = 1/b.den+.02; t = p.get('t', 0.); eS, eT, eB = np.minimum(U, w-U), W, h-W; d = np.minimum(eS, np.minimum(eT, eB)); k = W/max(h, .1); aot = np.clip((X['ao']-.14)/.64, 0, 1); n2 = vn(U, W, 1.5, sd)-.5; ny = float(n[1]); un = np.ones(sh)
    if g == 'caout2':                                                   # caoutchouc rouge et lisse, un long reflet
        s = 2.7+t+.8*max(ny, 0)-.9*max(-ny, 0)+(.5-k)*.7+.4*n2; s = np.where((k > .16) & (k < .34) & (eS > px), s+1.5, s); s = np.where(eT < px, s+.8, np.where(eB < px, s-.7, s)); return rampe(R, np.clip(s*(.66+.34*aot), 0, M_)), un, np.zeros(sh)
    # cristal noir : de grandes facettes en biais, des aretes rouges qui brillent
    z = ((U*.8+W+sd % 7) % 6.5)/6.5; s = 1.5+t+.5*n2+np.where(z < .40, 1.9, np.where(z > .84, .9, 0))+.7*max(ny, 0); ar = (d < px) if min(w, h) > 1.4 else (eT < px); s = np.where(ar, 7.2, s); return rampe(R, np.clip(s, 0, M_)), un, np.where(ar, 1., 0.)
pm.paint = paint
def nuage_de(M, n, k, R, z, t, graine, mat='x_vapeur'):
    """k bouffees en couronne"""
    for i in range(k): a = 360/k*i+17; c = rz(a)@V(0, R, z); o = f'{n}_{i+1}'; M.bone(o, None, c); M.nuage(o, o, c, t, graine+i, mat, k=3)
def pow_():
    """premiere forme : une etoile epaisse, blanche au coeur, deux anneaux de caoutchouc rouge, des gouttes, des traits (l'avant est -Z, celui qui frappe est du cote +Z)"""
    M = R_(); B = M.bone; r = RS(3); B('etoile', None, (0, 0, 0))
    for i in range(12):
        F = rz(30*i)@rx(12 if i%2 == 0 else 24); L_ = (20 if i%4 == 0 else 17) if i%2 == 0 else 11.5; q = 4.5
        for j, (l, e) in enumerate(((6.6, 4.4), (5.0, 3.4), (3.2, 2.4), (1.5, 1.5))): c = F@V(0, q+L_/8+j*L_/4, 0); M.box(f'pointe_{i+1}_{j}', 'etoile', (l, L_/4+.1, e), c, F, 'c_jaune', 'nsewud', 3, b=.42-.05*j, t=.2*(i%2)); j < 3 and M.box(f'clair_{i+1}_{j}', 'etoile', (l*.56, L_/4+.1, .9), c+F@V(0, -.4, e/2+.1), F, 'c_vif', 'nsewud', 3, t=1.1-.7*j)
    M.rond('coeur', 'etoile', (0, 0, 1.4), (12.4, 12.4, 5.4), I3, 'c_vif', .30, 1, t=1.6); M.rond('coeur_b', 'etoile', (0, 0, 1.2), (10.4, 10.4, 6.4), rz(45), 'c_vif', .30, 1, t=2.4)
    B('anneau', None, (0, 0, 0)); M.collier('anneau', 'anneau', (0, 0, -1), I3, 15, 3.4, 2.8, 'c_rouge', 16); B('anneau_b', None, (0, 0, 0)); M.collier('anneau_b', 'anneau_b', (0, 0, -5), I3, 11, 2.6, 2.2, 'c_rouge', 14, 9, t=1.2)
    B('cercle', None, (0, 0, 0)); M.box('cercle', 'cercle', (46, 46, 0), (0, 0, 2), I3, 'c_cercle', 'n', 2); B('dome', None, (0, 0, 0)); M.sphere('dome', 'dome', (0, 0, 0), 15, 'c_coque', 5, 10, 2, arete=1); B('flash', None, (0, 0, 0)); M.etincelle('flash', 'flash', (0, 0, 2), 50, 'c_lueur', 1, 8)
    for i in range(12): d = rz(137.5*i)@V(0, math.cos(math.radians(20+5*(i%7))), math.sin(math.radians(20+5*(i%7)))); o = f'goutte_{i+1}'; B(o, None, d*6); M.rond(o, o, d*6, r.uniform(1.8, 3.2), fromE(r.uniform(-60, 60, 3)), 'c_rouge' if i%3 else 'c_vif', .26, 1, t=.6)
    for i in range(8): a = 45*i+22; o = f'trait_{i+1}'; B(o, None, rz(a)@V(0, 21, 0)); M.box(o, o, (1.2, 8.5, 1.2), rz(a)@V(0, 21, 2), rz(a), 'c_vif', 'nsewud', 2, t=2)
    return M
def jet_():
    """seconde forme : une pointe de caoutchouc qui traverse, trois rubans en vrille, deux anneaux, de la vapeur rejetee en arriere"""
    M = R_(); B = M.bone; r = RS(4); B('pointe', None, (0, 0, 0)); [M.rond(f'pointe_{j}', 'pointe', (0, 0, -2-5.4*j), (l, l, 6), rz(22.5*j), 'x_caout', .28, 1, t=.4+.55*j) for j, l in enumerate((11, 9, 6.8, 4.4, 2.2))]; [M.box(f'aile_{i+1}', 'pointe', (1.2, 6, 9), rz(90*i+45)@V(0, 7.6, -3), rz(90*i+45)@rx(-24), 'x_vif', 'nsewud', 3, t=.6) for i in range(4)]
    B('vrille', None, (0, 0, 0)); [M.langue(f'vrille_{i+1}', 'vrille', [tuple(rz(120*i+210*u)@V(0, 15-9*u, 13-38*u)) for u in (0, .25, .5, .75, 1)], [1, 8, 9, 6, .4], tuple(rz(120*i+90)@V(0, 1, .2)), 'x_planr' if i else 'x_plan', croix=.6, den=2, ep=1.1) for i in range(3)]
    B('anneau', None, (0, 0, 0)); M.collier('anneau', 'anneau', (0, 0, 3), I3, 13, 3.2, 2.6, 'x_caout', 14, t=.5); B('anneau_b', None, (0, 0, 0)); M.collier('anneau_b', 'anneau_b', (0, 0, -9), I3, 9.4, 2.4, 2.0, 'x_caout', 12, 13, t=1.4); B('cercle', None, (0, 0, 0)); M.box('cercle', 'cercle', (46, 46, 0), (0, 0, 4), I3, 'x_cercle', 'n', 2); B('flash', None, (0, 0, 0)); M.etincelle('flash', 'flash', (0, 0, 2), 50, 'x_lueurv', 1, 8)
    nuage_de(M, 'bouffee', 9, 9, 5, 8.4, 300)
    for i in range(10): a = 36*i+8; q = 9+4*(i%3); o = f'trait_{i+1}'; B(o, None, rz(a)@V(0, q, -8)); M.box(o, o, (1.1, 1.1, 10+4*(i%2)), rz(a)@V(0, q, -8), I3, 'x_vif' if i%3 == 0 else 'x_caout', 'nsewud', 2, t=2.2)
    return M
def shard_():
    """la Fulgurance : une gerbe de cristaux noirs aux aretes rouges, un anneau taille, trois rubans blancs qui s'enroulent, des braises"""
    M = R_(); B = M.bone; r = RS(6)
    for i in range(13):
        e = math.radians((14, 34, 52)[i%3]); d = rz(137.5*i)@V(0, math.cos(e), math.sin(e)); k = norm(np.cross(d, (.2, .3, 1))); F = np.stack([k, d, np.cross(k, d)], 1)@ry(45); o = f'cristal_{i+1}'; B(o, None, d*4); L_ = r.uniform(.85, 1.25)
        for j, (q, l, e_) in enumerate(((5, 4.6, 3.2), (10.4, 6.8, 4.6), (16, 5.2, 3.0), (19.6, 2.6, 1.5))): M.box(f'{o}_{j}', o, (e_, l*L_, e_), d*q*L_, F, 'c_cristal', 'nsewud', 3, t=.4*(i%3))
    M.bone('coeur', None, (0, 0, 0)); M.rond('coeur', 'coeur', (0, 0, 0), (9, 9, 7), rz(30), 'c_cristal', .2, 1, t=1); B('anneau', None, (0, 0, 0)); M.collier('anneau', 'anneau', (0, 0, -2), I3, 14, 4, 2.6, 'c_cristal', 12); B('cercle', None, (0, 0, 0)); M.box('cercle', 'cercle', (48, 48, 0), (0, 0, 2), I3, 'c_cercler', 'n', 2); B('flash', None, (0, 0, 0)); M.etincelle('flash', 'flash', (0, 0, 2), 54, 'c_lueurr', 1, 8)
    for i in range(3): o = f'ruban_{i+1}'; B(o, None, (0, 0, 0)); M.filet(o, o, [tuple(rz(120*i+230*u)@V(0, 8+13*u-(4*max(0, u-.7)/.3), 5*math.sin(3*u))) for u in np.linspace(0, 1, 9)], [.4, 3.6, 5, 5.4, 4.6, 3, .4], (.02, .02, 1), 'c_blanc', 4., 2, croix=False)
    for i in range(12): d = rz(137.5*i+40)@V(0, .82, .57); o = f'braise_{i+1}'; B(o, None, d*6); M.box(o, o, (1.9, 1.9, 1.9), d*6, fromE(r.uniform(-60, 60, 3)), 'x_vif', 'nsewud', 3, t=-.6+.8*(i%2))
    return M
def boing_():
    """le ballon : trois bourrelets de caoutchouc qui ondulent comme une membrane, une bosse au milieu, de grosses bouffees"""
    M = R_(); B = M.bone; B('bosse', None, (0, 0, 0)); M.rond('bosse', 'bosse', (0, 0, 0), (10, 10, 6), I3, 'x_caout', .30, 1, t=1.4); M.rond('bosse_b', 'bosse', (0, 0, 1), (8, 8, 7), rz(45), 'x_vif', .30, 1, t=1.6)
    for j, (R, l, e, m) in enumerate(((9, 4, 3.4, 'x_caout'), (16, 5, 4.2, 'x_toile'), (23.4, 5.6, 4.6, 'x_caout'))): o = f'bourrelet_{j+1}'; B(o, None, (0, 0, 0)); M.collier(o, o, (0, 0, 0), I3, R, l, e, m, 12+4*j, 7*j, t=.9-.3*j)
    B('dome', None, (0, 0, 0)); M.sphere('dome', 'dome', (0, 0, 0), 19, 'x_coque', 5, 12, 2, arete=1); B('cercle', None, (0, 0, 0)); M.box('cercle', 'cercle', (58, 58, 0), (0, 0, 2), I3, 'x_cercler', 'n', 2); B('flash', None, (0, 0, 0)); M.etincelle('flash', 'flash', (0, 0, 2), 60, 'x_lueurv', 1, 8); nuage_de(M, 'bouffee', 10, 14, 2, 11, 340)
    for i in range(8): a = 45*i; o = f'langue_{i+1}'; M.langue(o, None, [tuple(rz(a)@V(0, 10, 0)), tuple(rz(a+7)@V(0, 18, 4)), tuple(rz(a+2)@V(0, 26, 6)), tuple(rz(a+12)@V(0, 32, 5))], [7, 9, 6, .4], tuple(rz(a+90)@V(0, 1, 0)), 'x_planr' if i%2 else 'x_plan', croix=.6, den=2, ep=.9)
    return M
F_ = lambda t, a=.30, b=.5: 1-sm(a, b, t)
res = lambda t, n=5., k=11.: 1-math.exp(-k*t)*math.cos(2*math.pi*n*t)           # un ressort : il depasse, puis se pose
def pow_c(t):
    g = G(t); u = t/.5; k = max(.02, 1.06*res(t)*F_(t, .30, .48)) if t > 0 else .02; g.taille('etoile', k, k, max(.02, k*(1+.5*math.exp(-12*t)))); g.tourne('etoile', 0, 0, -16*snap(u)); g.taille('flash', max(.02, 1.3*snap(t/.05)*(1-sm(.10, .28, t)))); g.tourne('flash', 0, 0, 50*u); q = max(.02, (.35+1.05*snap(u*1.2))*F_(t, .26, .46)); g.taille('anneau', q, q, max(.02, 1.3*q-.6*u)); g.bouge('anneau', 0, 0, 7*u); q = max(.02, (.3+1.5*snap(u*1.1))*F_(t, .22, .44)); g.taille('anneau_b', q, q, max(.02, q*.8)); g.bouge('anneau_b', 0, 0, -9*snap(u)); q = max(.02, (.2+1.0*snap(u*1.4))*F_(t)); g.taille('cercle', q); g.taille('dome', max(.02, (.4+.95*snap(u*1.6))*F_(t, .16, .36)))
    for i in range(12): d = rz(137.5*i)@V(0, 1, .5); g.bouge(f'goutte_{i+1}', *(d*(19+3*(i%4))*snap(u*1.1)+V(0, 7*u-24*u*u, 0))); g.tourne(f'goutte_{i+1}', 420*u*(-1)**i, 360*u, 0); g.taille(f'goutte_{i+1}', max(.02, snap(t/.05)*F_(t, .30, .5)))
    for i in range(8): v = min(1, max(0, t-.02)/.30); d = rz(45*i+22)@V(0, 1, 0); g.bouge(f'trait_{i+1}', *(d*(-9+16*snap(v)))); g.taille(f'trait_{i+1}', *(3*[max(.02, sin(math.pi*min(1, .15+.85*v)))]))
    return g.fin()
def jet_c(t):
    g = G(t); u = t/.5; k = max(.02, res(t, 4., 14.)*F_(t, .24, .44)) if t > 0 else .02; g.taille('pointe', k, k, max(.02, k*1.15)); g.bouge('pointe', 0, 0, 9-20*snap(u*1.4)); g.tourne('pointe', 0, 0, 300*u); g.taille('vrille', max(.02, (.35+.85*snap(u*1.5))*F_(t, .26, .48))); g.tourne('vrille', 0, 0, 420*u); g.taille('flash', max(.02, 1.2*snap(t/.05)*(1-sm(.10, .28, t)))); g.tourne('flash', 0, 0, -60*u); q = max(.02, (.4+1.1*snap(u*1.3))*F_(t, .24, .46)); g.taille('anneau', q, q, max(.02, q*(1.2-.6*u))); g.bouge('anneau', 0, 0, 9*u); q = max(.02, (.4+1.3*snap(u*1.2))*F_(t, .28, .48)); g.taille('anneau_b', q, q, max(.02, q*.9)); g.bouge('anneau_b', 0, 0, -16*snap(u)); g.taille('cercle', max(.02, (.2+1.05*snap(u*1.4))*F_(t)))
    for i in range(9): d = rz(40*i+17)@V(0, 1, .75); g.bouge(f'bouffee_{i+1}', *(d*(15+3*(i%3))*snap(u)+V(0, 6*u, 0))); g.taille(f'bouffee_{i+1}', max(.02, (.4+.95*snap(u*1.4))*F_(t, .26, .5)))
    for i in range(10): v = min(1, max(0, t-.012*(i%4))/.32); g.bouge(f'trait_{i+1}', 0, 0, 12-34*snap(v)); g.taille(f'trait_{i+1}', *(3*[max(.02, sin(math.pi*min(1, .12+.88*v)))]))
    return g.fin()
def shard_c(t):
    g = G(t); u = t/.5; g.taille('coeur', max(.02, 1.2*snap(t/.05)*(1-sm(.14, .34, t)))); g.taille('flash', max(.02, 1.25*snap(t/.05)*(1-sm(.10, .30, t)))); g.tourne('flash', 0, 0, 45*u); q = max(.02, (.4+1.05*snap(u*1.25))*F_(t, .26, .48)); g.taille('anneau', q, q, max(.02, q*(1.1-.5*u))); g.tourne('anneau', 0, 0, 70*snap(u)); g.taille('cercle', max(.02, (.2+1.0*snap(u*1.4))*F_(t))); g.tourne('cercle', 0, 0, -90*u)
    for i in range(13): e = math.radians((14, 34, 52)[i%3]); d = rz(137.5*i)@V(0, math.cos(e), math.sin(e)); v = max(0, t-.008*(i%4)); k = max(.02, res(v, 4.5, 13.)*F_(t, .30, .5)) if v > 0 else .02; g.taille(f'cristal_{i+1}', k); g.bouge(f'cristal_{i+1}', *(d*(1+9*max(0, u-.35)))); g.tourne(f'cristal_{i+1}', 0, 0, 14*(-1)**i*max(0, u-.3))
    for i in range(3): g.taille(f'ruban_{i+1}', max(.02, (.3+1.0*snap(u*1.3))*F_(t, .32, .5))); g.tourne(f'ruban_{i+1}', 0, 0, 150*snap(u))
    for i in range(12): d = rz(137.5*i+40)@V(0, .82, .57); g.bouge(f'braise_{i+1}', *(d*(22+3*(i%4))*snap(u*1.1)+V(0, 6*u-20*u*u, 0))); g.tourne(f'braise_{i+1}', 500*u, 380*u*(-1)**i, 0); g.taille(f'braise_{i+1}', max(.02, snap(t/.05)*F_(t, .30, .5)))
    return g.fin()
def boing_c(t):
    g = G(t); u = t/.5; f = F_(t, .32, .5); k = max(.02, res(t, 4., 9.)*f) if t > 0 else .02; g.taille('bosse', k, k, max(.02, k*1.2)); g.bouge('bosse', 0, 0, -7*math.exp(-6*t)*math.cos(2*math.pi*4*t)); g.taille('flash', max(.02, 1.2*snap(t/.06)*(1-sm(.12, .32, t)))); g.tourne('flash', 0, 0, 40*u)
    for j in range(3): v = max(0, t-.035*j); q = max(.02, (.25+.85*snap(v/.20))*f); g.taille(f'bourrelet_{j+1}', q, q, max(.02, q*(1+.3*math.exp(-7*v)))); g.bouge(f'bourrelet_{j+1}', 0, 0, (-8+2*j)*math.exp(-5*v)*math.cos(2*math.pi*4*v)); g.tourne(f'bourrelet_{j+1}', 0, 0, (20, -26, 30)[j]*u)
    g.taille('dome', max(.02, (.4+1.*snap(u*1.6))*F_(t, .18, .40))); g.taille('cercle', max(.02, (.2+1.1*snap(u*1.3))*F_(t)))
    for i in range(10): d = rz(36*i+17)@V(0, 1, .25); g.bouge(f'bouffee_{i+1}', *(d*(17+3*(i%3))*snap(u)+V(0, 5*u, 0))); g.taille(f'bouffee_{i+1}', max(.02, (.4+.9*snap(u*1.4))*F_(t, .26, .5)))
    for i in range(8): g.taille(f'langue_{i+1}', max(.02, (.2+.95*snap(t/.16))*F_(t, .24, .46)))
    return g.fin()
MODELES = dict(gum_pow=(pow_, 512, anim(eclate=(.5, False, pow_c, 20)), CLAIR), gum_jet=(jet_, 512, anim(eclate=(.5, False, jet_c, 20)), CLAIR), gum_shard=(shard_, 512, anim(eclate=(.5, False, shard_c, 20)), CLAIR), gum_boing=(boing_, 512, anim(eclate=(.5, False, boing_c, 20)), CLAIR))
