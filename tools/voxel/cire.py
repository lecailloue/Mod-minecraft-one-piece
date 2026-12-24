"""Les attaques de cire de Mr. 3 : harpon-bougie, entrave, mur, doubles, armure, grand gateau de bougies, statue et eclaboussure."""
from pates import *
def larmes(M, n, bone, t, c, graine, nb=3, faces='nsew', lmin=.2, lmax=.6, w=(2.2, 3.6), mat='cire', e=1.1, **p):
    """des coulures sur les flancs d'un bloc de taille t centre en c"""
    r = RS(graine); t = V(*t); c = V(*c)
    for f in faces:
        a = {'n': 180, 's': 0, 'e': 90, 'w': 270}[f]; L = t[0] if f in 'ns' else t[2]; d = (t[2] if f in 'ns' else t[0])/2
        for i in range(nb): u = (i+.5)/nb-.5+r.uniform(-.10, .10); M.coulure(f'{n}_{f}{i+1}', bone, c+ry(a)@V(u*L*.92, t[1]/2-.3, d), ry(a), t[1]*r.uniform(lmin, lmax), min(r.uniform(*w), L/nb*.8), e, mat, **p)
# ===================================================================== harpon (la pointe a z = -14, la flamme derriere)
def harpon():
    M = D(); B = M.bone; b = 'harpon'; r = RS(5); B(b, None, (0, 0, 0)); K = 11
    for k in range(K):                                                  # bougie torsadee, un cordon rose dans le creux
        for j in range(3): M.box(f'hampe_{k+1}{"abc"[j]}', b, (3.2, 5.4, 3.2-.03*j), (0, 0, 3+3*k), rz(60*j+17*k), 'cire', 'nsewud', 4, lt=.25*(k%2))
        for j in range(2): a = 180*j+17*k+30; M.box(f'filet_{k+1}{j+1}', b, (1.5, 1.2, 3.7), rz(a)@V(0, 2.75, 0)+V(0, 0, 3+3*k), rz(a)@ry(-26), 'creme', 'nsewud', 4)
    for z, q in ((.6, 3.9), (10.5, 3.6), (33, 3.6)): M.bague(f'bague_{int(z)}', b, (0, 0, z), I3, 8, q, 1.4, 2.0, 'or_', lt=.3)
    M.rond('garde', b, (0, 0, -1.6), (9.6, 5.6, 4.2), I3, 'cire', .24, 2, lt=.6)
    for a in (0, 90): M.box(f'fer_{a}', b, (6.2, 1.8, 8.4), (0, 0, -6.4), rz(a)@I3, 'cire', 'nsewud', 4, lt=1.2); M.box(f'fer2_{a}', b, (3.6, 1.3, 6), (0, 0, -11.6), rz(a), 'cire', 'nsewud', 4, lt=1.5)
    M.pic('pointe', b, (0, 0, -12.6), rx(-90), 3.6, 9.4, 'c_spk', 'cire', 0)
    for i in range(4):                                                  # quatre barbes recourbees vers l'arriere
        F = rz(90*i+45); P = [F@V(0, 1.6, -5), F@V(0, 5.4, -5.4), F@V(0, 8.2, -1.6), F@V(0, 9.4, 4.4)]; M.effile(f'barbe_{i+1}', b, P, 1.7, .5, 'cire', 1.8); M.pic(f'barbe_bout_{i+1}', b, F@V(0, 9.3, 4), F@rx(94), 1.6, 5, 'c_spk', 'cire', 0)
    M.boudin('fonte', b, boucle(lambda u: V(3.3*math.cos(pi2*u), 3.3*math.sin(pi2*u), 35.6)), 1.35, 'cire', 2.6, 3, True, up=(0, 0, 1), chaud=.5); M.box('meche', b, (.8, .8, 3), (0, 0, 37.4), rz(20), 'charbon', 'nsewud', 4); M.feu('feu', b, (0, 0, 37), 17, 2.7, rx(90))
    for i in range(6): c = rz(60*i+r.uniform(-20, 20))@V(0, 3.4, 0)+V(0, 0, 14+4*i); o = f'larme_{i+1}'; B(o, None, c); t = r.uniform(1.3, 2.1); M.rond(o, o, c, (t, t, t*2.4), I3, 'cire', .26, lt=.5); M.box(o+'_q', o, (t*.5, t*.5, t*2.2), c+V(0, 0, t*2), I3, 'cire', 'nsewud', 4, lt=.5)
    return M
def harpon_file(t):
    g = G(t); w = pi2*t/.4; g.tourne('harpon', 0, 0, -360*t/.4); vacille(g, ['feu'], t, .4, .3); g.taille('feu', 1, 1, 1.05+.18*sin(3*w))
    for i in range(6): u = (t/.4+i/6)%1; a = 1.047*i+2*u; g.bouge(f'larme_{i+1}', 3.4*u*cos(a), 3.4*u*sin(a), 26*u); g.taille(f'larme_{i+1}', max(.02, sin(math.pi*min(1, u*1.02))**.6))
    return g.fin()
# ===================================================================== entrave : cire figee autour des jambes, cadenas et bougies (22 de large, 15 de haut) ; "jet" : la boule en vol
def entrave():
    M = D(); B = M.bone; r = RS(9); B('jet', None, (0, 0, 0)); M.tas('jet', 'jet', (0, 0, 0), (9, 8, 9), 3, 'cire', 3)
    for i in range(7): a = 51*i; q = r.uniform(2, 4.4); P = [V(q*math.cos(a), q*math.sin(a), 2), V(q*1.3*math.cos(a+.4), q*1.3*math.sin(a+.4), 8), V(q*math.cos(a+.8), q*math.sin(a+.8), 14+3*(i%3))]; M.boudin(f'jet_queue{i+1}', 'jet', P, [1.9, 1.1, .5], 'cire', 2.2, 2, lt=.3); M.rond(f'jet_perle{i+1}', 'jet', P[-1]+V(0, 0, 2.6), 1.7, I3, 'cire', .26, lt=.6)
    B('bloc', None, (0, 0, 0)); b = 'bloc'
    for i, (t, c, a) in enumerate((((22, 4.2, 22), (0, 1.9, 0), 0), ((18.6, 6, 18.6), (0, 5.6, 0), 24), ((15, 5.6, 15), (.3, 10, -.2), -14), ((11.6, 4.4, 11.8), (-.2, 13.4, .2), 32))): M.rond(f'marche_{i+1}', b, c, t, ry(a), 'cire', .24, 2, lt=.15*i); M.rond(f'marcheb_{i+1}', b, c, (t[0]*.94, t[1]*.9, t[2]*.94), ry(a+45), 'cire', .24, 1, lt=.15*i)
    for i in range(14): a = 360/14*i+r.uniform(-6, 6); k = i%3; M.coulure(f'coulee_{i+1}', b, pol(a, (15.2, 12.2, 8.2)[k], (6.8, 8.6, 10.4)[k]), ry(-a+180), r.uniform(4, 8)*(1 if k < 2 else .6), r.uniform(2.4, 3.6), 1.7, 'cire', lt=.4)
    for i in range(9): a = 40*i; M.rond(f'flaque_{i+1}', b, pol(a, .8, 12.4+1.6*(i%2)), (8.4, 1.8, 6.4), ry(-a), 'cire', .3)
    c = V(0, 7.6, -11.4); M.rond('cadenas', b, c, (8.4, 7.4, 3.8), rx(6), 'rouge', .24, 2); M.rond('cadenas_bord', b, c+V(0, 3.2, 0), (9, 1.5, 4.4), rx(6), 'or_', .24); M.rond('cadenas_bas', b, c+V(0, -3.2, 0), (9, 1.5, 4.4), rx(6), 'or_', .24); M.boudin('anse', b, [c+V(-2.7, 3, .4), c+V(-2.7, 6.4, .6), c+V(0, 8.4, .8), c+V(2.7, 6.4, .6), c+V(2.7, 3, .4)], .95, 'or_', 1.8, 2, lt=.2); M.box('serrure_a', b, (2, 2, .6), c+V(0, .6, -2.1), rx(6)@rz(45), 'charbon', 'nsewud', 4); M.box('serrure_b', b, (1, 2.6, .6), c+V(0, -.9, -2.0), rx(6), 'charbon', 'nsewud', 4)
    for i, (x, z, h, q) in enumerate(((8.2, -5.6, 7.6, 1.5), (-8.6, -4.2, 5.4, 1.35), (6.4, 8, 5.8, 1.35), (-6.2, 7.6, 8.4, 1.5))): M.bougie(f'bougie_{i+1}', b, (x, 4, z), q, h, fromE((0, 20*i, -3*x/8)), 'cire', 20+i)
    return M
FEUX_E = [f'bougie_{i+1}_feu' for i in range(4)]
def entrave_vole(t): g = G(t); w = pi2*t/.4; g.taille('bloc', .02); g.tourne('jet', 0, 0, 900*t); g.taille('jet', 1+.1*sin(2*w), 1-.1*sin(2*w), 1+.08*cos(2*w)); return g.fin()
def entrave_tient(t): g = G(t); g.taille('jet', .02); vacille(g, FEUX_E, t, 1.2, .2); k = 1+.012*sin(pi2*t/1.2); g.taille('bloc', k, 1/k, k); return g.fin()
def entrave_prend(t): g = G(t); g.r, g.p, g.s = entrave_tient(t); q = min(1, t/.3); e = 1+.28*sin(math.pi*q)*(1-q); g.taille('bloc', (.45+.55*snap(q))*e, max(.05, snap(q))/e**.5, (.45+.55*snap(q))*e); [g.taille(n, max(.02, sm(.24, .4, t))) for n in FEUX_E]; return g.fin()
def entrave_fond(t): g = G(t); g.r, g.p, g.s = entrave_tient(t); q = sm(0, .32, t); g.taille('bloc', 1+.35*q, max(.05, 1-.92*q), 1+.35*q); q > .97 and g.taille('bloc', .02); [g.taille(n, max(.02, 1-4*t)) for n in FEUX_E]; return g.fin()
# ===================================================================== mur : le jeu pose un bloc de cire par case ; "haut" coiffe le dernier
def mur():
    M = D(); B = M.bone; r = RS(14)
    for v in range(3):
        o = f'bloc_{v+1}'; B(o, None, (0, 0, 0)); M.rond(o, o, (0, 8, 0), (16.7, 16.3, 16.7), I3, 'cire', .10, 1, dk=.12*v); T = (16.7, 16, 16.7); larmes(M, o+'_l', o, T, (0, 8, 0), 30+v, 3, lmin=.35, lmax=.95, w=(1.8, 3.2), lt=.3)
        for f, a in zip('nsew', (180, 0, 90, 270)): R = ry(a); q = (v+a//90)%3; M.box(f'{o}_joint{f}', o, (16.9, 1.1, .6), (0, 15.4, 0)+R@V(0, 0, 8.3), R, 'cire', 'nsewud', 4, lt=.7); q == 0 and M.box(f'{o}_plaque{f}', o, (6.4, 5.4, .7), (0, 6.2, 0)+R@V(-3.2, 0, 8.3), R, 'cire', 'nsewud', 4, dk=.3)
        if v == 1: M.rond(o+'_sceau', o, (0, 8, -8.7), (6.2, 6.2, 1.6), rz(0), 'rouge', .24, 2); M.rond(o+'_sceau2', o, (0, 8, 8.7), (6.2, 6.2, 1.6), rz(0), 'rouge', .24, 2); [M.box(f'{o}_sceau_c{k}{q}', o, (.9, 3.4, .5), (0, 8, z), rz(90*k+45), 'or_', 'nsewud', 4) for k in range(2) for q, z in enumerate((-9.6, 9.6))]
    for v in range(3):
        o = f'haut_{v+1}'; B(o, None, (0, 0, 0)); M.rond(o, o, (0, 1.6, 0), (18.6, 3.8, 18.6), I3, 'cire', .24, 2, lt=.5); M.rond(o+'_b', o, (0, 3.6, 0), (15.4, 2.6, 15.4), ry(8), 'cire', .24, 1, lt=.7); larmes(M, o+'_l', o, (18.6, 3, 18.6), (0, .6, 0), 40+v, 3, lmin=.6, lmax=2.3, w=(3, 4.8), lt=.6, e=1.3)
        L = (((-3.4, 2.4, 11, 2.3), (4, -3, 7, 1.8), (2.6, 4.6, 5, 1.5)), ((0, 0, 14, 2.7), (5.4, 4.4, 5.6, 1.5)), ((-4.6, -3.4, 6.4, 1.7), (3.8, 2.6, 9.4, 2.1)))[v]
        for i, (x, z, h, q) in enumerate(L): M.bougie(f'{o}_bougie{i+1}', o, (x, 3.6, z), q, h, ry(33*i), 'cire' if (i+v)%3 else 'creme', 50+10*v+i)
    return M
FEUX_M = [f'haut_{v}_bougie{i}_feu' for v, n in ((1, 3), (2, 2), (3, 2)) for i in range(1, n+1)]
def mur_tient(t): g = G(t); vacille(g, FEUX_M, t, 1.6, .2); return g.fin()
# ===================================================================== double de cire : un mannequin qui fond, une meche allumee sur la tete
def double():
    M = D(); B = M.bone; r = RS(17); B('corps', None, (0, 0, 0)); B('tete', 'corps', (0, 24, 0)); [B(f'bras_{d}', 'corps', (5.4*s, 21.6, 0)) for d, s in D2]; B('flaque', None, (0, 0, 0)); c = 'corps'
    M.rond('torse', c, (0, 18, 0), (8.6, 12, 4.8), I3, 'cire', .20, 2); M.rond('epaules', c, (0, 22.6, 0), (9.6, 3.6, 5.6), I3, 'cire', .28, 2, lt=.3); M.rond('ceinture', c, (0, 12.6, 0), (9, 2, 5.2), I3, 'rouge', .24, 1); M.rond('boucle', c, (0, 12.6, -2.7), (2.4, 2.4, .8), I3, 'or_', .24)
    for s in (1, -1): M.rond(f'jambe_{"d" if s > 0 else "g"}', c, (2.1*s, 7.4, 0), (4.3, 9, 4.6), I3, 'cire', .2, 1, dk=.15); M.rond(f'pied_{"d" if s > 0 else "g"}', c, (2.4*s, 2.4, -.6), (5.6, 4.6, 6.6), ry(-8*s), 'cire', .26, 2)
    larmes(M, 'torse_l', c, (8.6, 11.6, 4.8), (0, 18.4, 0), 3, 3, lmin=.3, lmax=.9, w=(1.4, 2.2), e=.8, lt=.4); larmes(M, 'jambes_l', c, (8.6, 9, 4.6), (0, 8.4, 0), 6, 3, lmin=.3, lmax=.8, w=(1.4, 2.), e=.7, lt=.35)
    M.rond('tete', 'tete', (0, 28.2, 0), (8.6, 8.4, 8.6), I3, 'cire', .16, 2); M.rond('calotte', 'tete', (0, 32.2, 0), (9.6, 2.6, 9.6), I3, 'cire', .3, 2, lt=.6); larmes(M, 'tete_l', 'tete', (9.2, 3, 9.2), (0, 31.6, 0), 8, 4, lmin=.5, lmax=1.9, w=(1.4, 2.3), e=.9, lt=.6)
    for s in (1, -1): M.box(f'oeil_{"d" if s > 0 else "g"}', 'tete', (1.9, 1.5, .5), (1.95*s, 28.2, -4.3), rz(-6*s), 'charbon', 'nsewud', 5); M.box(f'reflet_{"d" if s > 0 else "g"}', 'tete', (.6, .6, .3), (1.6*s, 28.5, -4.6), I3, 'cire', 'nsewud', 5, lt=2); M.box(f'sourcil_{"d" if s > 0 else "g"}', 'tete', (2.7, .7, .6), (2*s, 29.9, -4.35), rz(-9*s), 'cire', 'nsewud', 4, dk=1.6)
    M.box('bouche', 'tete', (2.6, .6, .4), (0, 25.9, -4.3), I3, 'charbon', 'nsewud', 5); [M.box(f'bouche_{k}', 'tete', (.6, .8, .4), (1.5*k, 26.2, -4.3), I3, 'charbon', 'nsewud', 5) for k in (-1, 1)]
    M.bougie('meche', 'tete', (0, 32.8, 0), 1.9, 4.4, I3, 'creme', 4, flamme='feu', feu=6.4)
    for d, s in D2: o = f'bras_{d}'; M.rond(o+'_a', o, (6.5*s, 19.4, 0), (4.4, 7.4, 4.6), rz(4*s), 'cire', .22, 2); M.rond(o+'_b', o, (7.*s, 13.8, -.2), (3.9, 5.6, 4.1), rz(3*s), 'cire', .22, 1, lt=.2); M.rond(o+'_m', o, (7.2*s, 10.6, -.3), (4.4, 3.4, 4.6), I3, 'cire', .28, 2, lt=.4); M.goutte(o+'_g', o, (7.2*s, 9.2, 0), 3.4, .9); larmes(M, o+'_l', o, (4.4, 7, 4.6), (6.5*s, 19.6, 0), 20+s, 2, lmin=.4, lmax=.9, w=(1.3, 2.), e=.7, lt=.4)
    for i in range(10): a = 36*i; M.rond(f'flaque_{i+1}', 'flaque', pol(a, .8, 6.6+1.4*(i%2)), (6.4+(i%3), 1.8, 5.6), ry(-a), 'cire', .3)
    M.rond('flaque_c', 'flaque', (0, .8, 0), (13, 1.7, 13), ry(20), 'cire', .3); return M
def double_attend(t): g = G(t); w = pi2*t/2; g.taille('corps', 1, 1+.012*sin(w), 1); g.tourne('tete', 0, 5*sin(w), 2*sin(w+1)); [g.tourne(f'bras_{d}', 3*sin(w+1), 0, 2*s*(1+sin(w))) for d, s in D2]; vacille(g, ['feu'], t, 2, .2); g.taille('flaque', 1+.04*sin(w), 1, 1+.04*sin(w)); return g.fin()
def double_nait(t): g = G(t); g.r, g.p, g.s = double_attend(t); q = snap(min(1, t/.32)); e = 1+.35*sin(math.pi*q)*(1-q); g.taille('corps', (.7+.3*q)*e, max(.05, q), (.7+.3*q)*e); g.taille('flaque', max(.05, snap(min(1, t/.14)))*(1+.5*(1-q))); g.taille('feu', max(.02, sm(.28, .42, t))); return g.fin()
def double_eclate(t):
    g = G(t); g.part(['tete', 'bras_right', 'bras_left'], 0, .5, 6, 70, 60, 150); q = min(1, t/.16); g.taille('corps', 1+.5*q, max(.05, 1-q*q), 1+.5*q); g.taille('corps', max(.02, 1-sm(.12, .2, t))); g.taille('feu', max(.02, 1-6*t)); m = sm(.3, .5, t); g.taille('flaque', (1+1.2*snap(min(1, t/.2)))*max(.02, 1-m), 1, (1+1.2*snap(min(1, t/.2)))*max(.02, 1-m)); return g.fin()
# ===================================================================== armure : une piece par membre, posee sur le corps du joueur (1 unite = 1 pixel du joueur)
def armure():
    M = D(); B = M.bone; r = RS(23); B('casque', None, (0, 24, 0)); B('torse', None, (0, 24, 0)); [(B(f'bras_{d}', None, (5*s, 22, 0)), B(f'epaule_{d}', f'bras_{d}', (5*s, 22, 0)), B(f'gant_{d}', f'bras_{d}', (6*s, 14, 0)), B(f'jambe_{d}', None, (1.9*s, 12, 0))) for d, s in D2]
    q = lambda n, o, c, t, mat='cire', R=I3, a=.2, niv=1, **p: M.rond(n, o, c, t, R, mat, a, niv, **p)
    o = 'casque'; q('dome', o, (0, 32, 0), (10.2, 2.8, 10.2), a=.3, niv=2, lt=.5); q('nuque', o, (0, 28, 4.8), (10.2, 8.4, 1.8)); [q(f'joue_{d}', o, (4.9*s, 28, .6), (1.7, 8.4, 8.6)) for d, s in D2]; q('front', o, (0, 31, -4.9), (10.2, 2.6, 1.9), lt=.3); q('arete', o, (0, 29.8, -5.6), (1.8, 5.4, 1.6), 'or_', rx(6)); [q(f'menton_{d}', o, (3.5*s, 25.2, -4.9), (3.4, 3, 1.7), R=ry(12*s), lt=.3) for d, s in D2]
    q('bandeau', o, (0, 30.2, 0), (10.8, 1.3, 10.8), 'rouge', a=.15); [M.pic(f'corne_{d}', o, (5.4*s, 31.2, -1), rz(-58*s), 2.6, 7, 'c_spk', 'cire', 0) for d, s in D2]; larmes(M, 'casque_l', o, (10.4, 3, 10.4), (0, 31.6, 0), 5, 3, faces='sew', lmin=.5, lmax=2., w=(1.5, 2.4), e=.8, lt=.5); M.bougie('cierge', o, (0, 33, .6), 2.1, 5.6, I3, 'cire', 6, flamme='feu', feu=7.4)
    o = 'torse'; q('plastron', o, (0, 18.8, -2.9), (9.8, 8.2, 2.8), a=.26, niv=2, lt=.35); q('dos', o, (0, 18.6, 2.9), (9.8, 9, 2.4), a=.26, niv=2); [q(f'pectoral_{d}', o, (2.4*s, 20, -4.3), (4.6, 4.4, 1.8), R=rz(-5*s), a=.28, niv=2, lt=.6) for d, s in D2]; q('col', o, (0, 23.2, 0), (9.6, 2, 6.8), 'rouge', a=.26); [q(f'flanc_{d}', o, (4.7*s, 17.4, 0), (1.6, 7.4, 4.8)) for d, s in D2]
    [q(f'abdo_{i+1}', o, (0, 14.8-1.7*i, -2.5), (8.8-.5*i, 1.9, 2.4), a=.26, lt=.2*(1-i)) for i in range(2)]; q('ceinture', o, (0, 12.2, 0), (9.2, 1.9, 5.6), 'rouge', a=.2); M.rond('medaillon', o, (0, 18.2, -5.2), (3, 3, 1.1), rz(45), 'or_', .22, 2); q('rubis', o, (0, 18.2, -5.8), (1.5, 1.5, .8), 'rouge', rz(45), lt=1.4); larmes(M, 'torse_l', o, (9.8, 7, 7.6), (0, 19, 0), 7, 3, faces='ns', lmin=.4, lmax=.95, w=(1.4, 2.2), e=.8, lt=.45)
    for d, s in D2:
        o = f'epaule_{d}'; q(o+'_a', o, (6.8*s, 22.6, 0), (7.6, 5.4, 7.6), R=rz(-12*s), a=.3, niv=2, lt=.4); q(o+'_b', o, (6.9*s, 20.2, 0), (7., 2., 7.), 'or_', rz(-12*s), .24); larmes(M, o+'_l', o, (7.2, 3.4, 7.2), (6.8*s, 21, 0), 40+s, 2, lmin=.5, lmax=1.5, w=(1.5, 2.4), e=.8, lt=.5); M.bougie(o+'_bougie', o, (8.2*s, 24.6, 0), 1.1, 3.4, rz(-14*s), 'creme', 60+s)
        o = f'gant_{d}'; q(o+'_manchette', o, (6*s, 15.8, 0), (6.2, 3, 6.2), 'rouge', a=.24); q(o+'_poing', o, (6.2*s, 11.8, -.3), (7.4, 6.6, 8), a=.28, niv=2, lt=.3); q(o+'_jointures', o, (6.4*s, 10.4, -3.8), (6, 2.6, 2), a=.28, lt=.7); q(o+'_pouce', o, (3.2*s, 12, -2.8), (2.2, 3, 3.6), R=rz(8*s), a=.28, lt=.4); larmes(M, o+'_l', o, (7.2, 5, 7.6), (6.2*s, 12.8, 0), 70+s, 2, faces='nsew', lmin=.35, lmax=.95, w=(1.4, 2.2), e=.7, lt=.45); [q(f'{o}_clou{k}', o, (6*s, 15.8, z), (1.2, 1.2, .8), 'or_', rz(45)) for k, z in enumerate((-3.2, 3.2))]
        o = f'jambe_{d}'; q(o+'_cuisse', o, (2.1*s, 9.2, -.2), (4.8, 4.6, 5.2), a=.24, lt=.1); q(o+'_genou', o, (2.2*s, 6.2, -2.6), (4, 3.2, 1.8), 'or_', a=.26); q(o+'_botte', o, (2.2*s, 3.4, -.2), (5.4, 5.2, 5.8), a=.26, niv=2, lt=.25); q(o+'_pied', o, (2.3*s, 1.2, -1.4), (5.6, 2.8, 8), a=.28, niv=2, lt=.45); larmes(M, o+'_l', o, (5.2, 4, 5.6), (2.2*s, 4.4, 0), 80+s, 2, faces='ns'+('e' if s > 0 else 'w'), lmin=.4, lmax=.9, w=(1.2, 2.), e=.7, lt=.4)
    return M
def armure_brule(t): g = G(t); vacille(g, ['feu', 'epaule_right_bougie_feu', 'epaule_left_bougie_feu'], t, 1.6, .2); return g.fin()
# ===================================================================== grand gateau de bougies (echelle 2 : 5 blocs de large, 6 de haut)
ETAGES = ((20, 0, 7.6), (14, 7.6, 7.6), (8, 15.2, 7.6))
def gateau():
    M = D(); B = M.bone; r = RS(33); B('gateau', None, (0, 0, 0)); H = I3; T_ = rx(-90)
    for i, (R_, y, h) in enumerate(ETAGES):
        o = f'etage_{i+1}'; B(o, 'gateau', (0, y, 0)); N = 16; M.galette(f'{o}_bas', o, (0, y+1.1, 0), T_, N, R_+.9, 2.2, 'cire', 5, lt=.3); M.galette(f'{o}_corps', o, (0, y+h/2+.3, 0), T_, N, R_, h-1.2, 'cire', 0, dk=.25); M.galette(f'{o}_creme', o, (0, y+h-.9, 0), T_, N, R_+.7, 1.9, 'creme', 5, lt=.4); M.galette(f'{o}_ruban', o, (0, y+h*.42, 0), T_, N, R_+.25, 1.1, 'rouge', 0)
        n = (18, 13, 8)[i]
        for k in range(n): a = 360/n*k+r.uniform(-4, 4); M.coulure(f'{o}_coulee{k+1}', o, pol(a, y+h-1.2, R_+.4), ry(-a+180), r.uniform(1.6, h*.62), 360/n*R_*.0174*.62, 1.3, 'creme', lt=.35)
        for k in range(n): a = 360/n*(k+.5); M.rond(f'{o}_perle{k+1}', o, pol(a, y+1.2, R_+1.2), 2.5, ry(-a)@rx(30), 'or_' if k%3 == 0 else 'creme', .26, lt=.3)
        m = (8, 6, 0)[i]
        for k in range(m):                                              # rosettes de creme et fruits rouges entre les bougies
            a = 360/m*(k+.5); q = R_*(.80 if i == 0 else .78); [M.rond(f'{o}_rosette{k+1}{"abc"[j]}', o, pol(a, y+h+.7+1.15*j, q), (3.7-1.05*j, 1.5, 3.7-1.05*j), ry(30*j-a), 'creme', .28, lt=.2*j) for j in range(3)]; M.rond(f'{o}_fruit{k+1}', o, pol(a, y+h+4.1, q), 1.9, fromE((20, 30*k, 10)), 'rouge', .24, 2, lt=.6)
        nb, q, bh, br = ((8, 14.8, 7.4, 1.35), (5, 9.6, 6.4, 1.2), (0, 0, 0, 0))[i]
        for k in range(nb): a = 360/nb*k; M.bougie(f'{o}_bougie{k+1}', o, pol(a, y+h-.2, q), br, bh*(1+.10*math.sin(2.3*k)), ry(-a), 'cire' if k%2 else 'creme', 100+20*i+k, tors=24)
    B('cierge', 'etage_3', (0, 22.6, 0)); M.galette('cierge_socle', 'cierge', (0, 23.4, 0), T_, 8, 4.6, 2, 'or_', 0, lt=.2); M.bougie('cierge', 'cierge', (0, 24, 0), 2.9, 17, I3, 'cire', 9, flamme='grand_feu', feu=11, larmes=6, tors=19)
    for k in range(12): a = 30*k; M.bar(f'cierge_ruban{k+1}', 'cierge', pol(a*1.5, 25+1.25*k, 2.95), pol(a*1.5+45, 26.25+1.25*k, 2.95), 1.3, .7, 'rouge', ext=.5, up=tuple(pol(a*1.5+22, 0, 1)))
    for k in range(12): a = 30*k; M.rond(f'flaque_{k+1}', 'gateau', pol(a, .6, 21+1.8*(k%2)), (11, 1.5, 7), ry(-a), 'cire', .3)
    for j, (q, y, n, h) in enumerate(((31, 7, 11, 9), (43, 5, 14, 8), (55, 4, 17, 7))): B(f'vapeur_{j+1}', None, (0, 0, 0)); M.vent(f'vapeur_{j+1}', f'vapeur_{j+1}', q, y, n, 20, h, 'vent_c', .40-.04*j, 9*j, 0, 9)
    return M
FEUX_G = [f'etage_1_bougie{k+1}_feu' for k in range(8)]+[f'etage_2_bougie{k+1}_feu' for k in range(5)]+['grand_feu']
def gateau_tourne(t):
    g = G(t); w = pi2*t/4; vacille(g, FEUX_G, t, 1., .2); g.tourne('etage_1', 0, 45*t/4*2, 0); g.tourne('etage_2', 0, -72*t/4*1, 0); g.tourne('etage_3', 0, 45*t/4*2, 0)
    for j in range(3): n = (1, -1, 1)[j]; g.tourne(f'vapeur_{j+1}', 0, 360*n*t/4, 0); g.taille(f'vapeur_{j+1}', 1+.05*sin(w+j), 1+.25*sin(2*w+2*j), 1+.05*sin(w+j)); g.bouge(f'vapeur_{j+1}', 0, 1.2*sin(w+2*j), 0)
    return g.fin()
def gateau_monte(t):
    g = G(t); vacille(g, FEUX_G, t, 1., .2); g.taille('gateau', max(.05, snap(min(1, t/.3))), 1, max(.05, snap(min(1, t/.3))))
    for i in range(3): a = .06+.11*i; q = min(1, max(0, (t-a)/.24)); e = snap(q)+.22*sin(math.pi*q)*(1-q); y = ETAGES[i][1]; g.bouge(f'etage_{i+1}', 0, -(y+6)*(1-e), 0); g.taille(f'etage_{i+1}', .8+.2*e, max(.05, e), .8+.2*e); g.tourne(f'etage_{i+1}', 0, 160*(1-q)*(-1)**i, 0)
    q = snap(min(1, max(0, (t-.36)/.22))); g.taille('cierge', max(.05, q), max(.05, q+.2*sin(math.pi*q)), max(.05, q)); [g.taille(n, max(.02, sm(.5+.012*i, .62+.012*i, t))) for i, n in enumerate(FEUX_G)]; [g.taille(f'vapeur_{j+1}', max(.02, sm(.4+.08*j, .72, t))) for j in range(3)]; return g.fin()
def gateau_fond(t):
    g = G(t); g.r, g.p, g.s = gateau_tourne(0); q = sm(0, .38, t)
    for i in range(3): y = ETAGES[i][1]; g.bouge(f'etage_{i+1}', 0, -y*q, 0); g.taille(f'etage_{i+1}', 1+.35*q, max(.05, 1-.94*q), 1+.35*q)
    [g.taille(n, max(.02, 1-5*t)) for n in FEUX_G]; [g.taille(f'vapeur_{j+1}', max(.02, 1-3*t)) for j in range(3)]; g.taille('gateau', max(.02, 1-sm(.28, .4, t))); return g.fin()
# ===================================================================== statue : la cire qui recouvre une victime (16 x 32 x 16, etiree a sa taille)
def statue():
    M = D(); B = M.bone; r = RS(41); B('socle', None, (0, 0, 0)); B('voile', None, (0, 32, 0)); M.rond('socle_a', 'socle', (0, 1.4, 0), (20, 3, 20), ry(10), 'cire', .28, 2); M.rond('socle_b', 'socle', (0, 3.4, 0), (17, 3.4, 17), ry(38), 'cire', .28, 2, lt=.2)
    for i in range(8): a = 45*i; M.rond(f'socle_c{i+1}', 'socle', pol(a, .8, 11+1.6*(i%2)), (7, 1.7, 6), ry(-a), 'cire', .3)
    for i in range(8): a = 45*i+22; h = r.uniform(5, 13); M.boudin(f'stalagmite_{i+1}', 'socle', [pol(a, 3, 8.6), pol(a+4, 3+h*.5, 8.3), pol(a, 3+h, 8.1)], [2.6, 1.5, .7], 'cire', 2.4, 2, up=(0, 0, 1), lt=.2)
    M.rond('chapeau', 'voile', (0, 32.4, 0), (17.6, 3.4, 17.6), I3, 'cire', .3, 2, lt=.4); M.rond('chapeau_b', 'voile', (0, 34.2, 0), (12.6, 2.8, 12.6), ry(45), 'cire', .3, 2, lt=.6)
    for i in range(18): a = 20*i+r.uniform(-5, 5); q = 8.4/max(abs(math.sin(math.radians(a))), abs(math.cos(math.radians(a)))); q = min(q, 10.2); M.coulure(f'coulee_{i+1}', 'voile', pol(a, 32.2, q), ry(-a+180), (24, 9, 17, 12, 28, 7)[i%6]*r.uniform(.8, 1.05), r.uniform(2.2, 3.4), 1.6, 'cire', lt=.3)
    M.bougie('cierge', 'voile', (-1, 35, .6), 2.2, 6, rz(4), 'cire', 3, flamme='feu', feu=8); M.bougie('cierge_b', 'voile', (4, 34.6, -2.6), 1.4, 3.6, rz(-6), 'creme', 5, flamme='feu_b'); return M
def statue_fige(t): g = G(t); vacille(g, ['feu', 'feu_b'], t, 1.2, .2); return g.fin()
def statue_prend(t): g = G(t); g.r, g.p, g.s = statue_fige(t); q = sm(.05, .45, t); g.taille('voile', snap(min(1, t/.15)), max(.05, q), snap(min(1, t/.15))); k = snap(min(1, t/.3)); g.taille('socle', max(.05, k), max(.05, sm(.1, .4, t)), max(.05, k)); [g.taille(n, max(.02, sm(.36, .5, t))) for n in ('feu', 'feu_b')]; return g.fin()
# ===================================================================== eclaboussure de cire (impact)
def eclat():
    M = D(); B = M.bone; r = RS(51)
    for i in range(11):
        a = 360/11*i+r.uniform(-9, 9); o = f'gicle_{i+1}'; R = ry(-a); c = pol(a, 0, 3.4); B(o, None, c); h = r.uniform(8, 15); P = [c, c+R@V(0, h*.55, -2.4), c+R@V(0, h, -6.4), c+R@V(0, h*1.04, -9.5)]; M.boudin(o, o, P, [2.6, 1.8, 1.2, .8], 'cire', 2.2, 2, up=(1, 0, .1), lt=.2); M.rond(o+'_b', o, P[-1]+R@V(0, 0, -1.4), 2.6, R@rx(30), 'cire', .26, 2, lt=.5)
    for i in range(12): c = V(*r.uniform((-3, 2, -3), (3, 8, 3))); o = f'eclat_{i+1}'; B(o, None, c); M.rond(o, o, c, r.uniform(1.6, 3.6, 3), fromE(r.uniform(-60, 60, 3)), 'creme' if i%4 == 0 else 'cire', .2, lt=.4)
    B('nappe', None, (0, 0, 0)); [M.rond(f'nappe_{i+1}', 'nappe', pol(45*i, .7, 6+1.4*(i%2)), (6.6, 1.5, 6), ry(-45*i), 'cire', .3) for i in range(8)]; return M
def eclat_jaillit(t):
    g = G(t)
    for i in range(11): u = (t-.006*(i%4))/.48; h = sin(math.pi*min(1, max(0, u))**.6); g.taille(f'gicle_{i+1}', *((max(.02, min(1, .4+h)), max(.02, 1.25*h), max(.02, min(1, .5+h))) if 0 < u < 1 else (.02,)*3)); a = math.radians(360/11*i); 0 < u < 1 and g.bouge(f'gicle_{i+1}', 5*u*sin(a), 0, -5*u*cos(a))
    g.part([f'eclat_{i+1}' for i in range(12)], 0, .55, 8, 62, 70, 170); f = snap(min(1, t/.2)); m = 1-sm(.38, .55, t); g.taille('nappe', max(.02, 1.5*f*m), max(.02, m), max(.02, 1.5*f*m)); return g.fin()
MODELES = dict(wax_harpoon=(harpon, 512, lambda: dict(file=anime(.4, True, harpon_file, 40)), CLAIR), wax_lock=(entrave, 1024, lambda: dict(vole=anime(.4, True, entrave_vole, 30), prend=anime(.45, False, entrave_prend, 40), tient=anime(1.2, True, entrave_tient, 24), fond=anime(.35, False, entrave_fond, 40)), CLAIR),
    wax_wall=(mur, 1024, lambda: dict(tient=anime(1.6, True, mur_tient, 20)), CLAIR), wax_twin=(double, 512, lambda: dict(nait=anime(.45, False, double_nait, 40), attend=anime(2., True, double_attend, 20), eclate=anime(.5, False, double_eclate, 40)), CLAIR), wax_armor=(armure, 512, lambda: dict(brule=anime(1.6, True, armure_brule, 20)), CLAIR),
    wax_cake=(gateau, 1024, lambda: dict(monte=anime(.75, False, gateau_monte, 40), tourne=anime(4., True, gateau_tourne, 16), fond=anime(.4, False, gateau_fond, 40)), CLAIR), wax_statue=(statue, 512, lambda: dict(prend=anime(.5, False, statue_prend, 40), fige=anime(1.2, True, statue_fige, 20)), CLAIR), wax_splash=(eclat, 512, lambda: dict(jaillit=anime(.6, False, eclat_jaillit, 40)), CLAIR))
