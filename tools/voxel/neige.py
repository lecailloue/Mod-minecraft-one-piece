"""Les attaques de neige de Monet : boules, seisme, terre de neige, soldats, equipement de glace, mini blizzard, grand blizzard, fonte."""
from pates import *
AX = (0, 0, 1)
# ===================================================================== boule de neige herissee d'eclats de glace
def boule():
    M = D(); B = M.bone; r = RS(3); B('boule', None, (0, 0, 0)); M.tas('boule', 'boule', (0, 0, 0), 6.6, 4, 'neige', 3)
    for i in range(6): v = norm(r.normal(size=3)*[1, 1, .7]-V(0, 0, .3)); M.glacon(f'eclat_{i+1}', 'boule', v*2.4, frame_zy(np.cross(v, (.3, .2, 1)), v), 1.9, 4.6, 20*i)
    for i in range(8): c = V(r.uniform(-2, 2), r.uniform(-2, 2), 5+2*i*.6); o = f'trainee_{i+1}'; B(o, None, c); t = r.uniform(1.2, 2.6)*(1-.06*i); M.box(o, o, (t, t, t), c, fromE(r.uniform(-50, 50, 3)), 'glace' if i%4 == 1 else 'neige', 'nsewud', 4, lt=.4)
    B('sillage', None, (0, 0, 4)); [M.box(f'sillage_{i+1}', 'sillage', (4.4, 15, 0), rz(90*i)@V(0, 2.4, 11), rz(90*i)@rx(84), 'vent_n', 'n', 4, d=.6) for i in range(4)]; return M
def boule_file(t):
    g = G(t); g.tourne('boule', 900*t, 0, 450*t*2); g.tourne('sillage', 0, 0, -900*t)
    for i in range(8): u = (t/.4+i/8)%1; g.bouge(f'trainee_{i+1}', 2.2*sin(6*u+i), 2.2*cos(6*u+2*i), 14*u); g.tourne(f'trainee_{i+1}', 360*u, 200*u, 0); g.taille(f'trainee_{i+1}', max(.02, (1-u)*1.1))
    return g.fin()
# ===================================================================== seisme : le front d'avalanche (48 de large) et cinq blocs qui surgissent derriere lui
def seisme():
    M = D(); B = M.bone; r = RS(12); B('front', None, (0, 0, 0))
    for i in range(3): c = V(-15+15*i, 9-(i%2), 1.5*(i%2)); o = f'rouleau_{i+1}'; B(o, 'front', c); M.tas(o, o, c, (15.5, 14-i%2, 14), 20+i, 'neige', 3, den=3); [M.glacon(f'{o}_g{k+1}', o, c+R_@V(0, 5.4, 0), R_, 3.4, 8, 15*k) for k, R_ in enumerate((rx(-50)@rz(30), rx(70)@rz(-20), rx(200)@rz(15)))]
    for i in range(9):                                                  # langues de neige qui deferlent
        x = -21+5.3*i; o = f'langue_{i+1}'; c = V(x, 9+4*math.sin(1.7*i), -3); B(o, 'front', c); h = r.uniform(7, 12); M.boudin(o, o, [c, c+V(r.uniform(-1, 1), h*.7, -3.4), c+V(r.uniform(-1, 1), h, -9), c+V(r.uniform(-1, 1), h*.7, -13.4)], [4.2, 3.2, 2.2, 1.2], 'neige', 2.8, 3, up=(1, 0, .1)); M.box(o+'_b', o, 2.4, c+V(0, h*.55, -15), fromE((30, 20, 40)), 'neige', 'nsewud', 4, lt=.5) if 0 else M.rond(o+'_b', o, c+V(0, h*.5, -15), 2.6, fromE((30, 20, 40)), 'neige', .24, lt=.5)
    for i in range(7): M.glacon(f'dent_{i+1}', 'front', (-20+6.7*i, 1, -5+1.5*(i%2)), rx(-58+9*(i%3))@rz(r.uniform(-14, 14)), 4.6, r.uniform(9, 14), 12*i)
    for i in range(10): c = V(r.uniform(-22, 22), r.uniform(8, 18), r.uniform(-6, 8)); o = f'motte_{i+1}'; B(o, 'front', c); M.rond(o, o, c, r.uniform(1.8, 3.6, 3), fromE(r.uniform(-50, 50, 3)), 'neige' if i%3 else 'glace', .2, lt=.4)
    B('poudre', 'front', (0, 8, 4)); [M.box(f'poudre_{i+1}', 'poudre', (26, 12, 0), (r.uniform(-14, 14), 9+3*(i%3), 2+4*i*.8), fromE((r.uniform(-20, 10), r.uniform(-24, 24), r.uniform(-8, 8))), 'vent_n', 'n', 3, d=.56) for i in range(8)]
    for v in range(5):                                                  # ce que la vague souleve sur son passage
        o = f'bloc_{v+1}'; B(o, None, (0, 0, 0))
        if v == 0: M.tas(o, o, (0, 7, 0), (17, 15, 16), 30, 'neige', 3); [M.glacon(f'{o}_g{k}', o, (x, 9, z), fromE((e, 0, f)), 5, h, 20*k) for k, (x, z, e, f, h) in enumerate(((-3, 2, 12, 14, 19), (5, -2, -14, -24, 14)))]
        elif v == 1: R = fromE((-16, 20, 22)); M.rond(o+'_dalle', o, (0, 9, 0), (17, 7, 15), R, 'neige', .2, 2); M.rond(o+'_dessous', o, V(0, 9, 0)-R@V(0, 4.4, 0), (15.4, 4.4, 13.6), R, 'glace', .2); M.tas(o+'_pied', o, (0, 2.6, 0), (14, 7, 13), 31, 'neige', 2)
        elif v == 2: M.tas(o+'_pied', o, (0, 2.4, 0), (17, 6, 16), 32, 'neige', 2); [M.glacon(f'{o}_g{k}', o, (3.4*math.sin(k*1.4), 2, 3.4*math.cos(k*1.4)), fromE((e, 0, f)), w_, h, 18*k) for k, (e, f, w_, h) in enumerate(((0, 3, 8.4, 31), (24, 10, 6, 21), (-20, -26, 6, 22), (8, 34, 5, 16), (-30, 20, 4.6, 14)))]
        elif v == 3: M.tas(o+'_a', o, (-3, 8, 0), (15, 15, 14), 33, 'neige', 3); M.tas(o+'_b', o, (6, 17.4, 2), (9, 8, 9), 34, 'neige', 2); M.rond(o+'_c', o, (6, 4, -4), (9, 7, 8), ry(30), 'glace', .2, 2)
        else: R = fromE((22, -30, -18)); M.rond(o+'_dalle', o, (0, 11, 0), (15, 13, 7), R, 'glace', .18, 2); M.rond(o+'_neige', o, V(0, 11, 0)+R@V(0, 6.6, 0), (16, 4.6, 8.4), R, 'neige', .26, 2, lt=.3); M.tas(o+'_pied', o, (0, 2.6, 0), (15, 7, 13), 35, 'neige', 2); M.glacon(o+'_g', o, (6, 3, -3), fromE((-26, 0, -30)), 4.6, 15)
    return M
def seisme_front(t):
    g = G(t); w = pi2*t/.5; g.bouge('front', 0, 1.2*abs(sin(w)), 0)
    for i in range(3): g.tourne(f'rouleau_{i+1}', -360*t/.5, 0, 0)
    for i in range(9): g.taille(f'langue_{i+1}', 1, 1+.22*sin(w+1.3*i), 1+.16*cos(w+1.3*i)); g.tourne(f'langue_{i+1}', -12*sin(w+1.3*i), 0, 6*sin(w+2*i))
    for i in range(10): u = (t/.5+i/10)%1; g.bouge(f'motte_{i+1}', 0, 15*sin(math.pi*u)-2, -9*u+3); g.tourne(f'motte_{i+1}', 360*u, 180*u, 0); g.taille(f'motte_{i+1}', max(.02, min(1, 5*u)*min(1, 4*(1-u))))
    g.taille('poudre', 1+.08*sin(w), 1+.14*sin(2*w), 1+.16*cos(w)); return g.fin()
# ===================================================================== terre de neige (cristal a l'echelle 2 ; cretes de 34 de large a l'echelle 4)
def terre():
    M = D(); B = M.bone; r = RS(6); T_ = rx(-90); B('cristal', None, (0, 0, 0)); M.flocon('cristal', 'cristal', (0, 1.2, 0), T_, 34, 2.2, 'glace', 2, lt=.4); M.flocon('cristal_b', 'cristal', (0, 1.5, 0), T_@rz(30), 21, 2.0, 'neige', 1)
    for i in range(6): a = 60*i; M.bar(f'veine_{i+1}', 'cristal', pol(a, 2.5, 4), pol(a, 2.5, 30), .9, .5, 'givre', up=(0, 1, 0), lt=.6); M.rond(f'noeud_{i+1}', 'cristal', pol(a, 2., 33), (4.6, 3, 4.6), ry(45-a), 'glace', .24, 2, lt=.8)
    for i in range(12): a = 30*i+15; o = f'petale_{i+1}'; q = 15+4*(i%2); B(o, None, pol(a, 0, q)); M.glacon(o, o, pol(a, 0, q), ry(-a)@rx(-34-8*(i%2)), 6.6-(i%2), 21-6*(i%2), 0); M.tas(o+'_n', o, pol(a, 1, q-1), (8, 4.6, 7), 60+i, 'neige', 1)
    for v in range(2):                                                  # la neige roule vers l'exterieur (-Z)
        o = f'crete_{v+1}'; B(o, None, (0, 0, 0)); M.rond(o+'_dos', o, (0, 2.2, 6), (35, 4, 13), rx(13), 'neige', .24, 2)
        for i in range(4): x = -13+8.8*i; M.tas(f'{o}_t{i+1}', o, (x, 4.6+(i+v)%2, 0), (10.5, 8.5, 8.5), 70+10*v+i, 'neige', 2); M.boudin(f'{o}_l{i+1}', o, [(x+2, 7, 0), (x+2.4, 11-(i+v)%2, -2.6), (x+2.6, 10.4, -6.6), (x+2.6, 7, -8.6)], [3, 2.4, 1.7, 1.], 'neige', 2.8, 2, up=(1, 0, .1))
        for i in range(3): M.glacon(f'{o}_g{i+1}', o, (-11+10*i+3*v, 1.6, -2.6), rx(-50)@rz(-12+12*i), 3.4, 9, 10*i)
        [M.box(f'{o}_p{i+1}', o, (30, 9, 0), (0, 9+3*i, 2+5*i), rx(-24), 'vent_n', 'n', 3, d=.56) for i in range(2)]
    return M
def terre_eclot(t):
    g = G(t); q = snap(min(1, t/.4)); g.taille('cristal', max(.05, q)); g.tourne('cristal', 0, 90*(1-q), 0); g.bouge('cristal', 0, -.5*(1-q), 0)
    for i in range(12): a = .10+.018*((i*5)%12); u = min(1, max(0, (t-a)/.3)); e = snap(u)+.25*sin(math.pi*u)*(1-u); g.taille(f'petale_{i+1}', max(.05, .5+.5*e) if u else .02, max(.05, e) if u else .02, max(.05, .5+.5*e) if u else .02)
    return g.fin()
# ===================================================================== armes et armure de glace, partagees par le joueur et les soldats
def epee_glace(M, n, bone, c, F, k=1.):
    """la poignee est en c, la lame suit l'axe Y de F ; son plat est dans le plan Y-Z"""
    c = V(*c); b = lambda q, p, t, mat, R=I3, **o: M.box(f'{n}_{q}', bone, V(*t)*k, c+F@(V(*p)*k), F@R, mat, 'nsewud', 4, **o); b('poignee', (0, 0, 0), (1.5, 5.6, 1.7), 'laine'); [b(f'lien{i}', (0, -1.8+1.8*i, 0), (1.8, .6, 2.), 'neige') for i in range(3)]; b('pommeau', (0, -3.6, 0), (2.4, 2.4, 2.4), 'glace', rx(45), lt=.8)
    b('garde', (0, 3.4, 0), (2.6, 1.8, 8.6), 'neige', lt=.4); b('garde_c', (0, 3.6, 0), (3., 3., 3.), 'glace', rx(45), lt=1.)
    for s in (1, -1): M.glacon(f'{n}_quillon{s}', bone, c+F@(V(0, 3.4, 4*s)*k), F@rx(64*s), 2.2*k, 5.4*k, 0)
    for i, (y, w_) in enumerate(((7.4, 4.4), (12.4, 4.0), (17.2, 3.6), (21.6, 3.0))): b(f'lame{i+1}', (0, y, 0), (1.1, 5.3, w_), 'glace', lt=.25*i); b(f'fil{i+1}', (0, y+.4, -w_/2-.1), (.6, 5., .9), 'glace', lt=1.6); b(f'arete{i+1}', (0, y, .2), (1.5, 5., .8), 'givre', lt=.4)
    M.glacon(n+'_pointe', bone, c+F@(V(0, 23.4, 0)*k), F, 2.8*k, 7.6*k, 0); [M.glacon(f'{n}_dent{i}', bone, c+F@(V(0, 8+5.4*i, 1.7)*k), F@rx(38), 1.7*k, 4.4*k, 0) for i in range(2)]
def bouclier_glace(M, n, bone, c, F, k=1.):
    """la face regarde l'axe Z de F"""
    c = V(*c); L = 2*7.2*math.tan(math.pi/8); [M.box(f'{n}_fond{i+1}', bone, V(L, 14.4, 1.5-.03*i)*k, c, F@rz(45*i), 'glace', 'nsewud', 4) for i in range(4)]; M.bague(n+'_bord', bone, c+F@V(0, 0, .5*k), F, 8, 7.9*k, 1.9*k, 2.6*k, 'neige', lt=.3); M.flocon(n+'_flocon', bone, c+F@V(0, 0, 1.2*k), F, 6.2*k, .9*k, 'givre', 1, lt=.4); M.rond(n+'_bosse', bone, c+F@V(0, 0, 1.7*k), V(3.2, 3.2, 1.8)*k, F@rz(45), 'glace', .24, 2, lt=1.)
    for i in range(4): R = F@rz(90*i+45); M.glacon(f'{n}_pic{i+1}', bone, c+R@(V(0, 7.4, .6)*k), R, 2.6*k, 4.8*k, 0)
# ===================================================================== soldat de neige : 35 de haut, avec son equipement (os e_ : caches s'il ne l'a pas)
def soldat():
    M = D(); B = M.bone; r = RS(44); B('corps', None, (0, 11, 0)); B('tete', 'corps', (0, 26, 0)); B('echarpe', 'corps', (3, 25, -5)); B('e_torse', 'corps', (0, 20, 0)); B('e_casque', 'tete', (0, 30, 0))
    for d, s in D2: B(f'jambe_{d}', None, (3.6*s, 11, 0)); B(f'e_jambe_{d}', f'jambe_{d}', (3.6*s, 5, 0)); B(f'bras_{d}', 'corps', (8.4*s, 23, 0)); B(f'e_epaule_{d}', f'bras_{d}', (9*s, 23, 0))
    B('e_epee', 'bras_right', (10, 12, 0)); B('e_bouclier', 'bras_left', (-10, 14, -3))
    q = lambda n, o, c, t, mat='neige', R=I3, a=.24, niv=2, **p: M.rond(n, o, c, t, R, mat, a, niv, **p); c = 'corps'
    q('ventre', c, (0, 15, 0), (13.4, 9.6, 10.6), a=.28); q('buste', c, (0, 21.4, 0), (14.6, 8.6, 10.2), a=.28, lt=.15); [M.rond(f'motif_{i}', c, (0, 14.6+3.6*i, -5.3), 1.7, fromE((20, 30*i, 10)), 'charbon', .24) for i in range(3)]; M.glacon('coeur_a', c, (4.4, 21.6, -4.2), rx(-78)@rz(-20), 2.6, 4.4); M.glacon('coeur_b', c, (5.6, 19, -4), rx(-84)@rz(-40), 2., 3.6)
    [q(f'cou_{i+1}', c, pol(45*i, 25.4, 4.8), (5.2, 2.9, 3.4), 'laine', ry(-45*i), .26, 1) for i in range(8)]; M.box('echarpe_a', 'echarpe', (3.4, 7, 1.3), (3.2, 21.8, -6.2), rx(6)@rz(7), 'laine', 'nsewud', 4); M.box('echarpe_b', 'echarpe', (3.4, 5.6, 1.2), (3.7, 16.2, -6.6), rx(-4)@rz(5), 'laine', 'nsewud', 4, lt=.3); [M.box(f'frange_{i}', 'echarpe', (.7, 1.8, .9), (2.8+1.1*i, 12.8, -6.5), I3, 'laine', 'nsewud', 4, lt=.8) for i in range(3)]
    o = 'tete'; q('tete', o, (0, 30.6, 0), (11, 9.6, 10.6), a=.26, lt=.25); q('joues', o, (0, 28.4, -.8), (11.6, 4.4, 10.4), a=.3, lt=.35)
    for d, s in D2: M.rond(f'oeil_{d}', o, (2.6*s, 31.4, -5.3), (1.9, 2.2, 1.1), I3, 'charbon', .24); M.box(f'lueur_{d}', o, (.7, .7, .4), (2.3*s, 31.9, -5.9), I3, 'givre', 'nsewud', 5, lt=1.6); M.box(f'sourcil_{d}', o, (3.4, 1., 1.3), (2.8*s, 33.4, -5.2), rz(20*s), 'glace', 'nsewud', 4, lt=.4)
    M.effile('nez', o, [(0, 29.8, -5), (.2, 29.7, -7.6), (.4, 29.2, -10.2)], 1.25, .35, 'carotte', 1.2); [M.box(f'bouche_{i}', o, (.95, .95, .8), (-2.4+1.2*i, 27.4+.36*abs(i-2), -5.6), rz(20*i), 'charbon', 'nsewud', 5) for i in range(5)]
    for i, (x, z, e, f, h) in enumerate(((0, -1, -10, 0, 8), (-2.4, 1, 4, 22, 6), (2.4, 1, 4, -22, 6), (0, 3, 26, 4, 7), (-3.6, 3, 24, 34, 4.6), (3.6, 3, 24, -34, 4.6))): M.glacon(f'meche_{i+1}', o, (x, 34.4, z), fromE((e, 0, f)), 2.9, h, 15*i)
    for d, s in D2:
        o = f'bras_{d}'; q(o+'_a', o, (9.6*s, 20.6, 0), (5.8, 7.4, 6.2), R=rz(8*s), a=.28); q(o+'_b', o, (10.4*s, 15.2, -.2), (5, 6.2, 5.4), R=rz(4*s), a=.28, niv=1, lt=.2); q(o+'_m', o, (10.4*s, 11.6, -.4), (5.6, 4.6, 6), 'laine', a=.28); q(o+'_p', o, (10.4*s, 13.9, -.4), (6, 1.7, 6.4), a=.24, niv=1, lt=.5)
        o = f'jambe_{d}'; q(o+'_a', o, (3.6*s, 8, 0), (6.2, 7, 6.8), a=.26); q(o+'_b', o, (3.7*s, 2.8, -.8), (6.8, 5.6, 8.8), a=.28, lt=.2); [M.glacon(f'{o}_g{i}', o, (3.7*s+(1.8*i-1.8), 1., -4.6), rx(-72), 1.7, 3.2, 0) for i in range(3)]
        o = f'e_jambe_{d}'; q(o+'_plaque', o, (3.7*s, 5.4, -4.2), (5.4, 6.2, 1.9), 'glace', a=.24, lt=.3); q(o+'_tour', o, (3.7*s, 7.8, -.1), (7.4, 1.8, 7.8), 'glace', a=.2, niv=1, lt=.8)
        o = f'e_epaule_{d}'; q(o+'_a', o, (9.9*s, 24, 0), (8, 5, 8.4), 'glace', rz(-14*s), .28, lt=.3); q(o+'_b', o, (10*s, 21.6, 0), (7.4, 1.8, 7.8), 'neige', rz(-14*s), .24, 1, lt=.5); [M.glacon(f'{o}_g{i}', o, ((9.4+1.5*i)*s, 25.6, -1.4+2.8*i), rz(-(16+22*i)*s), 3, 7-1.6*i, 10*i) for i in range(2)]
    o = 'e_torse'; q('e_plastron', o, (0, 20.8, -4.9), (12.4, 8.6, 2.6), 'glace', a=.26, lt=.2); q('e_dos', o, (0, 20.8, 4.9), (12.4, 8.6, 2.4), 'glace', a=.26); q('e_ceinture', o, (0, 15.4, 0), (14.4, 2.2, 11.6), 'glace', a=.2, niv=1, lt=.7); M.flocon('e_flocon', o, (0, 21, -6.4), ry(180), 3.8, .9, 'givre', 1, lt=.5); [q(f'e_cote_{d}', o, (7.2*s, 19.6, 0), (1.6, 6, 8.4), 'glace', niv=1) for d, s in D2]
    o = 'e_casque'; q('e_dome', o, (0, 35.2, 0), (12.6, 3.2, 12.2), 'glace', a=.3, lt=.5); q('e_bord', o, (0, 33.5, 0), (13., 1.5, 12.6), 'neige', a=.2, niv=1, lt=.6); q('e_nuque', o, (0, 30.6, 5.6), (11.6, 6.4, 1.8), 'glace', a=.24, niv=1); [q(f'e_joue_{d}', o, (5.9*s, 30, .6), (1.6, 7, 8), 'glace', a=.24, niv=1) for d, s in D2]; [M.glacon(f'e_crete_{i+1}', o, (0, 36, -4+2.7*i), rx(-14+13*i), 3.2, 8.6-.8*abs(i-1), 0) for i in range(4)]
    epee_glace(M, 'epee', 'e_epee', (10.4, 11.4, -.6), rx(-72), .92); bouclier_glace(M, 'bouclier', 'e_bouclier', (-10.8, 15, -5.4), ry(180), .95); return M
def soldat_repos(t):
    g = G(t); w = pi2*t/2; g.taille('corps', 1+.012*sin(w), 1+.018*sin(w), 1+.012*sin(w)); g.tourne('tete', 2*sin(w), 5*sin(w), 2*sin(w+1)); g.tourne('echarpe', -5+5*sin(2*w), 0, 4*sin(w)); [g.tourne(f'bras_{d}', 3*sin(w+s), 0, s*(4+2*sin(w))) for d, s in D2]; return g.fin()
def soldat_marche(t):
    g = G(t); w = pi2*t; g.bouge('corps', 0, 1.1*abs(sin(w)), 0); g.tourne('corps', -5, 5*sin(w), 3*sin(w)); g.tourne('tete', 4, -4*sin(w), 0); g.tourne('echarpe', -26+9*sin(2*w), 0, 6*sin(w))
    for d, s in D2: g.tourne(f'jambe_{d}', 40*sin(w)*s, 0, 0); g.bouge(f'jambe_{d}', 0, 1.6*max(0, cos(w)*s), 0); g.tourne(f'bras_{d}', -34*sin(w)*s, 0, 5*s)
    return g.fin()
def soldat_frappe(t):
    g = G(t); a = float(kf([(0, 0), (.14, 118), (.20, 122), (.30, -34, hit), (.40, -20), (.5, 0)], t)); u = float(kf([(0, 0), (.16, -20), (.30, 26, hit), (.5, 0)], t)); g.tourne('bras_right', a, 0, 0); g.tourne('corps', -.35*u, .7*u, 0); g.tourne('bras_left', -.8*u, 0, 0); g.tourne('tete', 0, -.5*u, 0); return g.fin()
def soldat_nait(t):
    g = G(t); q = snap(min(1, t/.4)); e = .3*sin(math.pi*q)*(1-q); g.taille('corps', .75+.25*q+e, max(.05, q+e), .75+.25*q+e); g.bouge('corps', 0, -11*(1-q), 0)
    for d, s in D2: g.taille(f'jambe_{d}', .8+.2*q, max(.05, q), .8+.2*q); g.bouge(f'jambe_{d}', 0, -11*(1-q), 0); g.tourne(f'bras_{d}', 150*(1-sm(.2, .6, t)), 0, 20*s*(1-sm(.2, .6, t)))
    return g.fin()
# ===================================================================== equipement porte par le joueur (1 unite = 1 pixel du joueur)
def equipement():
    M = D(); B = M.bone; B('casque', None, (0, 24, 0)); B('torse', None, (0, 24, 0)); B('epee', None, (0, 0, 0)); B('bouclier', None, (-5, 22, 0)); [(B(f'bras_{d}', None, (5*s, 22, 0)), B(f'jambe_{d}', None, (1.9*s, 12, 0))) for d, s in D2]
    q = lambda n, o, c, t, mat='glace', R=I3, a=.22, niv=1, **p: M.rond(n, o, c, t, R, mat, a, niv, **p); o = 'casque'
    q('dome', o, (0, 32.2, 0), (10, 2.6, 10), a=.3, niv=2, lt=.5); q('nuque', o, (0, 28.6, 4.8), (9.8, 7.4, 1.6)); [q(f'joue_{d}', o, (4.9*s, 28.4, .8), (1.5, 7.4, 8)) for d, s in D2]; q('fourrure', o, (0, 30.6, 0), (10.8, 1.8, 10.8), 'neige', a=.24, niv=2, lt=.4); q('front', o, (0, 31.2, -5), (4.4, 3.2, 1.6), lt=.7); M.flocon('front_flocon', o, (0, 31.4, -5.9), ry(180), 1.9, .6, 'givre', 1, lt=.6)
    [M.glacon(f'crete_{i+1}', o, (0, 33, -3.6+2.4*i), rx(-16+14*i), 2.7, 7.4-.8*abs(i-1), 0) for i in range(4)]; [M.glacon(f'corne_{d}', o, (5.4*s, 30.6, 0), rz(-52*s)@rx(10), 2.3, 6.4, 0) for d, s in D2]
    o = 'torse'; q('plastron', o, (0, 19.4, -2.8), (8.8, 7.4, 2.2), a=.28, niv=2, lt=.25); q('dos', o, (0, 19, 2.8), (8.8, 8.2, 2), a=.26, niv=2); [q(f'pect_{d}', o, (2.2*s, 20.8, -3.7), (4, 3.6, 1.4), R=rz(-6*s), a=.28, lt=.6) for d, s in D2]; q('col', o, (0, 23.4, .3), (9.8, 2.4, 7.4), 'neige', a=.28, niv=2, lt=.4); [q(f'tasse_{i}', o, (0, 14.9-1.6*i, -2.4), (8.2-.4*i, 1.8, 1.9), a=.26, lt=.2) for i in range(2)]; q('ceinture', o, (0, 12.5, 0), (8.9, 1.5, 5.2), 'laine', a=.2); M.flocon('emblème'.replace('è', 'e'), o, (0, 18.9, -4.5), ry(180), 2.7, .8, 'givre', 1, lt=.5); [q(f'flanc_{d}', o, (4.5*s, 18, 0), (1.2, 6.4, 4.4)) for d, s in D2]
    for d, s in D2:
        o = f'bras_{d}'; q(o+'_epaule', o, (6.5*s, 23, 0), (6.2, 4, 6.4), R=rz(-14*s), a=.3, niv=2, lt=.35); q(o+'_poil', o, (6.4*s, 21, 0), (5.8, 1.6, 6), 'neige', rz(-14*s), .26, lt=.5); [M.glacon(f'{o}_g{i}', o, ((6.4+1.3*i)*s, 24.4, -1.2+2.4*i), rz(-(18+24*i)*s), 2.3, 5.4-1.3*i, 0) for i in range(2)]; q(o+'_brassard', o, (6*s, 14.6, 0), (5, 4.6, 5.2), a=.24, niv=2, lt=.2); q(o+'_bord', o, (6*s, 17.2, 0), (5.4, 1.2, 5.6), 'neige', a=.24, lt=.5); M.glacon(o+'_lame', o, (8.3*s, 13.4, 0), rz(-24*s), 1.8, 5.4, 0)
        o = f'jambe_{d}'; q(o+'_genou', o, (2*s, 6.6, -2.5), (3.4, 3, 1.5), a=.26, niv=2, lt=.6); q(o+'_botte', o, (2*s, 3, 0), (4.9, 4.8, 5), a=.24, niv=2, lt=.15); q(o+'_poil', o, (2*s, 5.6, 0), (5.3, 1.4, 5.4), 'neige', a=.24, lt=.5); q(o+'_pied', o, (2.05*s, 1, -1.2), (5, 2.2, 6.8), a=.26, lt=.4); M.glacon(o+'_pic', o, (2*s, 7.4, -3), rx(-26), 1.7, 3.6, 0)
    epee_glace(M, 'lame', 'epee', (0, 0, 0), I3, 1.); bouclier_glace(M, 'pavois', 'bouclier', (-6.3, 14.6, -4.6), ry(180), .88); return M
# ===================================================================== les blizzards : mini (echelle 2, rayon 36) et grand (echelle 6, rayon 53)
def tempete(grand):
    M = D(); B = M.bone; r = RS(70+grand); R_, H, nb, ng, nv, nn = (53, 42, 26, 18, 6, 18) if grand else (35, 34, 16, 11, 4, 14)
    B('base', None, (0, 0, 0))
    for i in range(nb): a = 360/nb*i; t = r.uniform(.85, 1.2); M.tas(f'base_{i+1}', 'base', pol(a, 2.4, R_+r.uniform(-1.5, 1.5)), V(12, 8, 10.5)*t*(1.1 if grand else .92), 200+i, 'neige', 2, den=2 if grand else 3)
    for i in range(ng): a = 360/ng*(i+.5); h = r.uniform(9, 17); M.glacon(f'pique_{i+1}', 'base', pol(a, 1, R_), ry(-a)@rz(28)@rx(r.uniform(-14, 14)), h*.34, h, 10*i)
    for k in range(nv): o = f'vent_{k+1}'; y = 5+(H-6)*k/(nv-1); B(o, None, (0, y, 0)); M.vent(o, o, R_+(1.6*math.sin(2*k)+(3 if k == nv-1 else 0)), y, nn, 2*math.pi*R_/nn*1.7, 11 if not grand else 10, 'vent_n', .54, 13*k, 0, 12)
    for j in range(3): o = f'ruban_{j+1}'; B(o, None, (0, 0, 0)); M.boudin(o, o, [pol(120*j+(290 if grand else 330)*u, 3+(H-6)*u, R_+.8*math.sin(9*u)) for u in np.linspace(0, 1, 26)], lambda u: (.35+1.15*math.sin(math.pi*u)**.7)*(1.25 if grand else 1.), 'neige', 5.6 if grand else 4.6, 2, den=3, lt=.5)
    B('eclats', None, (0, 0, 0))
    for i in range(14 if grand else 10): a = 137.5*i; y = r.uniform(8, H-6); c = pol(a, y, R_-1.6*(i%3)); T_ = ry(-a)@rz(-90+r.uniform(-16, 16)); h = r.uniform(5, 9); M.glacon(f'eclat_{i+1}a', 'eclats', c, T_, h*.42, h, 0); M.glacon(f'eclat_{i+1}b', 'eclats', c, T_@rx(180), h*.42, h*.7, 0)
    for i in range(8 if grand else 6): a = 360/(8 if grand else 6)*i+20; o = f'flocon_{i+1}'; c = pol(a, (10, 22, 15, 28)[i%4]*(1.15 if grand else 1), R_-3.5); B(o, None, (0, 0, 0)); B(o+'_t', o, c); M.flocon(o, o+'_t', c, ry(-a), 4.6 if grand else 4., .8, 'givre' if i%2 else 'glace', 1, lt=.5)
    if grand:
        B('nuages', None, (0, 0, 0)); [M.tas(f'nuage_{i+1}', 'nuages', pol(360/15*i, H+2+2*(i%2), R_-2-7*(i%2)), V(21, 9, 16)*r.uniform(.9, 1.15), 300+i, 'neige', 2, den=2, dk=.9) for i in range(15)]
    return M
def tempete_tourne(grand):
    nv, nf = (6, 8) if grand else (4, 6); L = 4. if grand else 2.; T_ = (1, 2, 1, 2, 1, 2) if grand else (2, 1, 2, 1)
    def f(t):
        g = G(t); w = pi2*t/L; g.tourne('base', 0, -360/(26 if grand else 16)*2*t/L*1 if 0 else -360*t/L*(1 if not grand else 1), 0); g.taille('base', 1, 1+.12*sin(4*w), 1)
        for k in range(nv): g.tourne(f'vent_{k+1}', 0, -360*T_[k]*t/L, 0); g.bouge(f'vent_{k+1}', 0, 1.3*sin(2*w+k), 0); g.taille(f'vent_{k+1}', 1+.025*sin(2*w+1.3*k), 1+.15*sin(3*w+k), 1+.025*sin(2*w+1.3*k))
        for j in range(3): g.tourne(f'ruban_{j+1}', 0, -360*2*t/L, 0); g.taille(f'ruban_{j+1}', 1, 1+.05*sin(2*w+2*j), 1)
        g.tourne('eclats', 0, -360*3*t/L if not grand else -360*2*t/L, 0); g.bouge('eclats', 0, 1.6*sin(2*w), 0)
        for i in range(nf): g.tourne(f'flocon_{i+1}', 0, -360*(1+i%2)*t/L, 0); g.tourne(f'flocon_{i+1}_t', 0, 0, 360*(1 if i%2 else -1)*2*t/L); g.bouge(f'flocon_{i+1}', 0, 2.4*sin(w+1.4*i), 0)
        if grand: g.tourne('nuages', 0, -360/15*2*t/L, 0); g.taille('nuages', 1, 1+.08*sin(2*w), 1)
        return g.fin()
    return f
def tempete_nait(grand):
    f = tempete_tourne(grand); nv, nf = (6, 8) if grand else (4, 6)
    def h(t):
        g = G(t); g.r, g.p, g.s = f(t); q = snap(min(1, t/.34)); g.taille('base', max(.05, q)*(1+.12*sin(math.pi*q)), max(.05, q+.4*sin(math.pi*q)), max(.05, q)*(1+.12*sin(math.pi*q)))
        for k in range(nv): u = snap(min(1, max(0, (t-.05*k)/.36))); g.taille(f'vent_{k+1}', max(.02, u)); g.bouge(f'vent_{k+1}', 0, -22*(1-u), 0); g.tourne(f'vent_{k+1}', 0, 240*(1-u), 0)
        for j in range(3): u = sm(.1+.06*j, .5+.04*j, t); g.taille(f'ruban_{j+1}', max(.02, u))
        for n in ['eclats']+[f'flocon_{i+1}' for i in range(nf)]+(['nuages'] if grand else []): g.taille(n, max(.02, sm(.25, .6, t)))
        return g.fin()
    return h
def tempete_fond(grand):
    f = tempete_tourne(grand); nv, nf = (6, 8) if grand else (4, 6)
    def h(t):
        g = G(t); g.r, g.p, g.s = f(t); q = sm(.1, .6, t); g.taille('base', 1+.12*q, max(.05, 1-.95*q), 1+.12*q)
        for k in range(nv): u = sm(.05*(nv-k), .34+.05*(nv-k), t); g.taille(f'vent_{k+1}', 1+.3*u, max(.02, 1-u), 1+.3*u)
        for j in range(3): g.taille(f'ruban_{j+1}', 1, max(.02, 1-sm(.05, .42, t)), 1)
        for i, n in enumerate(['eclats']+[f'flocon_{i+1}' for i in range(nf)]+(['nuages'] if grand else [])): g.taille(n, max(.02, 1-sm(.05, .45, t))); g.bouge(n, 0, -26*sm(0, .5, t)*(n != 'nuages'), 0)
        return g.fin()
    return h
# ===================================================================== fonte : la neige l'avale ou le rend
def fonte():
    M = D(); B = M.bone; r = RS(91); T_ = rx(-90)
    for i in range(12):
        a = 30*i+r.uniform(-7, 7); o = f'gerbe_{i+1}'; R = ry(-a); c = pol(a, 0, 8.6); B(o, None, c); h = r.uniform(15, 27); M.boudin(o, o, [c, c+R@V(0, h*.5, -1.6), c+R@V(0, h, -5), c+R@V(0, h*1.05, -8.8)], [4.4, 3.2, 2., 1.1], 'neige', 3., 3, up=(1, 0, .1)); M.rond(o+'_b', o, c+R@V(0, h*1.0, -10.8), 2.6, R@rx(30), 'neige' if i%3 else 'glace', .24, lt=.4)
    for i in range(6): a = 60*i+15; o = f'glace_{i+1}'; c = pol(a, 0, 6.4); B(o, None, c); M.glacon(o, o, c, ry(-a)@rx(-20), 5, 19+4*(i%2), 0)
    B('flocon', None, (0, 5, 0)); M.flocon('flocon', 'flocon', (0, 5, 0), T_, 13, 1.1, 'givre', 2, lt=.4); B('sol', None, (0, 0, 0)); [M.tas(f'sol_{i+1}', 'sol', pol(36*i, .8, 9.6+2*(i%2)), (9, 3.4, 8), 400+i, 'neige', 1) for i in range(10)]
    for i in range(12): c = V(*r.uniform((-6, 2, -6), (6, 10, 6))); o = f'motte_{i+1}'; B(o, None, c); M.rond(o, o, c, r.uniform(1.6, 3.6, 3), fromE(r.uniform(-50, 50, 3)), 'neige' if i%4 else 'glace', .2, lt=.3)
    return M
def fonte_jaillit(t):
    g = G(t)
    for i in range(12): u = (t-.008*((i*5)%7))/.5; h = sin(math.pi*min(1, max(0, u))**.55); g.taille(f'gerbe_{i+1}', *((max(.02, min(1, .45+h)), max(.02, 1.2*h), max(.02, min(1, .45+h))) if 0 < u < 1 else (.02,)*3)); a = math.radians(30*i); 0 < u < 1 and g.bouge(f'gerbe_{i+1}', 5*u*sin(a), 0, -5*u*cos(a))
    for i in range(6): u = (t-.03)/.42; h = sin(math.pi*min(1, max(0, u))**.6); g.taille(f'glace_{i+1}', *((max(.02, .6+.4*h), max(.02, h), max(.02, .6+.4*h)) if 0 < u < 1 else (.02,)*3))
    q = min(1, t/.5); g.bouge('flocon', 0, 26*snap(q), 0); g.tourne('flocon', 0, 400*q, 0); g.taille('flocon', max(.02, 1.25*snap(min(1, t/.2))*(1-sm(.36, .58, t)))); f = snap(min(1, t/.18)); m = 1-sm(.4, .6, t); g.taille('sol', max(.02, 1.4*f), max(.02, m), max(.02, 1.4*f)); m < .06 and g.taille('sol', .02); g.part([f'motte_{i+1}' for i in range(12)], 0, .6, 9, 52, 84, 180); return g.fin()
MODELES = dict(snow_ball=(boule, 512, lambda: dict(file=anime(.4, True, boule_file, 40)), CLAIR), snow_quake=(seisme, 1024, lambda: dict(front=anime(.5, True, seisme_front, 32)), CLAIR), snow_field=(terre, 1024, lambda: dict(eclot=anime(.7, False, terre_eclot, 40)), CLAIR),
    snow_soldier=(soldat, 1024, lambda: dict(repos=anime(2., True, soldat_repos, 20), marche=anime(1., True, soldat_marche, 24), frappe=anime(.5, False, soldat_frappe, 40), nait=anime(.6, False, soldat_nait, 40)), CLAIR), snow_gear=(equipement, 1024, lambda: dict(porte=anime(1., True, lambda t: ({}, {}, {}), 4)), CLAIR),
    snow_storm=(lambda: tempete(0), 1024, lambda: dict(nait=anime(.65, False, tempete_nait(0), 40), tourne=anime(2., True, tempete_tourne(0), 24), fond=anime(.65, False, tempete_fond(0), 40)), CLAIR), snow_tempest=(lambda: tempete(1), 1024, lambda: dict(nait=anime(.75, False, tempete_nait(1), 40), tourne=anime(4., True, tempete_tourne(1), 16), fond=anime(.65, False, tempete_fond(1), 40)), CLAIR),
    snow_burst=(fonte, 1024, lambda: dict(jaillit=anime(.6, False, fonte_jaillit, 40)), CLAIR))
