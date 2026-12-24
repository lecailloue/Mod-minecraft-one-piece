"""Autour du Predateur Jurassique : l'arc du coup de queue, la gueule qui claque, la poussiere de la charge, le tourbillon de pixels verts et l'hybride
lumineux de la transformation. 16 unites = 1 bloc ; tout est centre sur les pieds du joueur."""
from predateur import *
def effets():
    M = J(); B = M.bone; r = RS(7); I_ = I3
    # l'arc de la queue : un croissant a plat, vif au bord, dechiquete vers l'interieur
    N = 30
    for g in range(6): B(f'arc_{g+1}', None, (0, 0, 0))
    for i in range(N):
        u = (i+.5)/N; a = -268*u; R_ = 70+7*math.sin(math.pi*u); w = 34*math.sin(math.pi*min(1, (1-u)*1.02))**.6*(.35+.65*(1-u))+3; L_ = 2*math.pi*R_*268/360/N; o = f'arc_{1+i*6//N}'; F = ry(-a); y = 20+5*math.sin(2.6*u)
        M.box(f'arc_a{i+1}', o, (L_*1.12, 0, w), V(0, y, 0)+F@V(0, 0, -(R_-w/2)), F@rx(4), 'j_arc', 'u', 2, sens=1, t=.2); M.box(f'arc_b{i+1}', o, (L_*1.12, 0, w*.62), V(0, y+2.4, 0)+F@V(0, 0, -(R_-4-w*.31)), F@rx(-9), 'j_arc', 'u', 2, sens=1, t=.5, d=-.1); M.box(f'arc_c{i+1}', o, (L_*1.1, 1.5*(1-u)+.5, 1.9*(1-u)+.6), V(0, y+.4, 0)+F@V(0, 0, -R_), F, 'j_trait', 'nsewud', 2, lv=4.4)
        if i%3 == 0: M.box(f'arc_e{i+1}', o, (r.uniform(2, 5), 1.1, 1.1), V(0, y+r.uniform(-5, 7), 0)+F@V(r.uniform(-4, 4), 0, -(R_+r.uniform(3, 12))), F@rz(r.uniform(-20, 20)), 'j_trait', 'nsewud', 2, lv=3.6)
    # la gueule fantome : deux rangees de crocs qui claquent, et des eclats
    C = V(0, 40, -44)
    for n, s in (('haut', 1), ('bas', -1)):
        B('crocs_'+n, None, C)
        for i in range(7):
            a = -54+18*i; Q = ry(-a); h = (9, 13, 11, 12, 11, 13, 9)[i]; c = C+Q@V(0, 0, -13)+V(0, 13*s, 13); M.pic(f'croc_{n}_{i+1}', 'crocs_'+n, c, Q@(rx(180) if s > 0 else I_), 5.2, h, 'd_spk', 'j_dent', 45); M.box(f'gencive_{n}_{i+1}', 'crocs_'+n, (5.4, 2.4, 3.6), c+V(0, .9*s, 0), Q, 'j_gueule', 'nsewud', 3, t=.8)
    for i in range(9): a = -72+18*i; v = norm(V(math.sin(math.radians(a)), .55*math.sin(2.4*i), -math.cos(math.radians(a)))); o = f'eclat_{i+1}'; B(o, None, C+v*15); M.bar(o+'_a', o, C+v*14, C+v*(24+4*(i%3)), 2.6, 1.7, 'j_trait', lv=4.6); M.bar(o+'_b', o, C+v*(23+4*(i%3)), C+v*(31+5*(i%3)), 1.5, 1.1, 'j_trait', lv=5.2)
    # la charge : poussiere, mottes de terre et traits de vitesse
    for i in range(9): o = f'poussiere_{i+1}'; c = V(r.uniform(-17, 17), r.uniform(3, 6), r.uniform(-4, 20)); B(o, None, c); t = r.uniform(7, 12); M.tas(o, o, c, (t, t*.8, t), 500+i, 'pous', 2)
    for i in range(8): o = f'motte_{i+1}'; c = V(r.uniform(-16, 16), 3, r.uniform(-8, 10)); B(o, None, c); t = r.uniform(1.8, 3.8); M.rond(o, o, c, (t, t*.8, t), fromE(r.uniform(-50, 50, 3)), 'gres', .2)
    for i in range(12): a = 30*i+r.uniform(-10, 10); q = r.uniform(26, 38); o = f'trait_{i+1}'; c = V(q*math.sin(math.radians(a)), max(5, 30+q*.75*math.cos(math.radians(a))), 0); B(o, None, c); L_ = r.uniform(26, 52); M.box(o, o, (.9, .9, L_), c, I_, 'j_trait', 'nsewud', 1, lv=5.2); M.box(o+'_b', o, (.5, .5, L_*.6), c+V(2.4, 1.6, 12), I_, 'j_trait', 'nsewud', 1, lv=4.4)
    # la transformation : un cercle au sol, trois rubans de pixels en spirale, des pixels qui montent
    B('cercle', None, (0, 0, 0))
    for i in range(34): a = 360/34*i; q = 23+1.6*(i%2); t = 3.3+.8*(i%3); M.box(f'cercle_{i+1}', 'cercle', (t, 1.3+.8*(i%2), t), pol(a, .9, q), ry(-a), 'j_lueur', 'nsewud', 2, lv=3.4+1.2*(i%3 == 0)); i%2 == 0 and M.box(f'cercle_b{i+1}', 'cercle', (2.3, .9, 2.3), pol(a+4, .6, 17), ry(-a), 'j_lueur', 'nsewud', 2, lv=2.6)
    for j in range(3):
        o = f'ruban_{j+1}'; B(o, None, (0, 0, 0))
        for i in range(26): u = i/25; a = 120*j+400*u; t = 1.1+3.1*math.sin(math.pi*u)**.8; M.box(f'{o}_{i+1}', o, (t*1.25, t, t*.8), pol(a, 2+44*u, 22-5*u+1.2*math.sin(9*u)), ry(-a), 'j_lueur', 'nsewud', 2, lv=3.2+2.4*math.sin(math.pi*u)); i%4 == 1 and M.box(f'{o}_o{i+1}', o, (t*.6,)*3, pol(a+9, 3+44*u, 26-4*u), ry(20*i), 'j_lueur', 'nsewud', 2, lv=5.6)
    for i in range(12):
        o = f'pixels_{i+1}'; B(o, None, (0, 0, 0))
        for k in range(3): t = r.uniform(1.1, 2.9); M.box(f'{o}_{k+1}', o, (t, t, t), pol(30*i+r.uniform(-14, 14), r.uniform(0, 9), r.uniform(9, 27)), ry(r.uniform(0, 90)), 'j_lueur', 'nsewud', 2, lv=r.uniform(2.6, 6))
    return M
ARC_, CHG = [f'arc_{i+1}' for i in range(6)], [f'poussiere_{i+1}' for i in range(9)]+[f'motte_{i+1}' for i in range(8)]+[f'trait_{i+1}' for i in range(12)]; CROCS = ['crocs_haut', 'crocs_bas']+[f'eclat_{i+1}' for i in range(9)]; LUM_ = ['cercle']+[f'ruban_{i+1}' for i in range(3)]+[f'pixels_{i+1}' for i in range(12)]
def eteint(g, *L):
    for G_ in L:
        for n in G_: g.taille(n, .02)
def balaie(t):
    """le croissant suit le bout de la queue (il part 0,22 s apres le debut du geste), puis s'efface par l'arriere"""
    g = G(t); eteint(g, CROCS, CHG, LUM_); angle = tour(min(.95, t+.22))+34-180
    for i in range(6): a = lisse(.0+.018*i, .07+.018*i, t); z = 1-lisse(.24+.025*(5-i), .34+.028*(5-i), t); k = a*z; g.tourne(f'arc_{i+1}', 0, angle, 0); g.taille(f'arc_{i+1}', *((.72+.32*lisse(0, .3, t), 1, .72+.32*lisse(0, .3, t)) if k > .06 else (.02,)*3)); k > .06 and g.taille(f'arc_{i+1}', .9+.1*k)
    return g.fin()
def croque(t):
    """claque a 0,1 s"""
    g = G(t); eteint(g, ARC_, CHG, LUM_); f = float(kf([(0, -11), (.05, -12), (.10, 11.5, hit), (.14, 9.5), (.30, 10)], t)); v = lisse(0, .04, t)*(1-lisse(.24, .34, t))
    for n, s in (('haut', 1), ('bas', -1)): g.bouge('crocs_'+n, 0, -f*s, 0); g.taille('crocs_'+n, max(.02, v))
    for i in range(9): u = (t-.10-.006*(i%3))/.22; a = -72+18*i; q = V(math.sin(math.radians(a)), .55*math.sin(2.4*i), -math.cos(math.radians(a))); 0 < u < 1 and g.bouge(f'eclat_{i+1}', *(16*snap(u)*q)); g.taille(f'eclat_{i+1}', max(.02, sin(math.pi*min(1, u*1.02))**.5*(1.1-.5*u)) if 0 < u < 1 else .02)
    return g.fin()
def fonce(t):
    g = G(t); eteint(g, ARC_, CROCS, LUM_)
    for i in range(9): u = (t/.5+i*4/9)%1; g.bouge(f'poussiere_{i+1}', 0, 12*u**.7, 46*u); g.tourne(f'poussiere_{i+1}', 60*u, 90*u, 0); g.taille(f'poussiere_{i+1}', max(.02, (.35+1.05*u)*min(1, 6*u)*(1-lisse(.55, 1, u))))
    for i in range(8): u = (t/.5+i*3/8)%1; g.bouge(f'motte_{i+1}', 0, 34*u-38*u*u, 40*u); g.tourne(f'motte_{i+1}', 500*u, 300*u, 0); g.taille(f'motte_{i+1}', max(.02, min(1, 8*u)*(1-lisse(.8, 1, u))))
    for i in range(12): u = (t/.5+i*5/12)%1; g.bouge(f'trait_{i+1}', 0, 0, -70+150*u); g.taille(f'trait_{i+1}', max(.02, sin(math.pi*u)**.6), max(.02, sin(math.pi*u)**.6), 1 if .02 < u < .98 else .02)
    return g.fin()
def tourbillon(t):
    """1,9 s : les pixels montent, tournent de plus en plus vite, puis tout s'ouvre d'un coup a 1,7 s"""
    g = G(t); eteint(g, ARC_, CROCS, CHG); a = lisse(0, .25, t); f = lisse(1.66, 1.90, t); v = 210*t+190*t*t; o = 1+1.9*f; z = 1-f**2; g.tourne('cercle', 0, -v*.5, 0); q = (.3+.7*snap(min(1, t/.3)))*(1+.05*sin(14*t))*o; g.taille('cercle', max(.02, q*z), max(.02, a*z), max(.02, q*z))
    for j in range(3): b = lisse(.10+.12*j, .75+.12*j, t); g.tourne(f'ruban_{j+1}', 0, -v, 0); g.taille(f'ruban_{j+1}', max(.02, (1.05-.18*lisse(.9, 1.6, t))*o*z*min(1, 4*b)), max(.02, b*z), max(.02, (1.05-.18*lisse(.9, 1.6, t))*o*z*min(1, 4*b)))
    for i in range(12): u = (t*(.9+.35*(i%3))+i*.29)%1; g.bouge(f'pixels_{i+1}', 0, 50*u, 0); g.tourne(f'pixels_{i+1}', 0, -v*.4-40*u, 0); k = max(.02, sin(math.pi*u)**.6*a*z); g.taille(f'pixels_{i+1}', max(.02, k*o), k, max(.02, k*o)) if k > .05 else g.taille(f'pixels_{i+1}', .02)
    return g.fin()
# ===================================================================== l'hybride : l'homme-lezard de lumiere, entre l'homme et la bete (34 de haut)
def hybride():
    M = J(); B = M.bone; r = RS(77); B('corps', None, (0, 0, 0)); B('buste', 'corps', (0, 15, 0)); B('tete', 'buste', (0, 26.5, -.6)); B('machoire', 'tete', (0, 28, -1.6)); B('queue', 'corps', (0, 14, 3)); [B(f'bras_{c}', 'buste', (5.8*s, 23.6, 0)) for c, s in D2]
    q = lambda n, o, c, t_, mat='h_peau', R=I3, a=.2, niv=1, **p: M.rond(n, o, c, t_, R, mat, a, niv, **p)
    for c, s in D2:
        o = 'corps'; q('cuisse_'+c, o, (3.4*s, 10.4, -.4), (5.2, 7.4, 5.8), R=rx(10)); q('tibia_'+c, o, (3.7*s, 5, .6), (4.2, 6.6, 4.4), R=rx(-10), t=.3); q('pied_'+c, o, (4.1*s, 1.4, -1.2), (5.2, 2.8, 7), t=.6); [M.box(f'ongle_{c}_{i}', o, (1.3, 1.5, 2.2), ((4.1+1.6*(i-1))*s, .9, -5.4), I3, 'j_griffe', 'nsewud', 4) for i in range(3)]
        o = f'bras_{c}'; q(o+'_a', o, (7.4*s, 21, .2), (4.2, 6.6, 4.6), R=rz(14*s)@rx(-8)); q(o+'_b', o, (9.2*s, 15.9, -1.6), (3.8, 6.4, 4), R=rz(10*s)@rx(34), t=.4); q(o+'_m', o, (9.8*s, 12.8, -4.4), (4.2, 3.2, 4.2), t=.8); [M.box(f'{o}_g{i}', o, (1.1, 3, 1.2), ((9.8+1.35*(i-1))*s, 10.6, -5.6), rx(24), 'j_griffe', 'nsewud', 4) for i in range(3)]; q(o+'_manche', o, (6.6*s, 23, .1), (5, 3.6, 5.4), 'h_tissu', rz(14*s)); q(o+'_poil', o, (7.6*s, 20.9, .1), (5.4, 1.6, 5.8), 'h_poil', rz(14*s))
    q('short', 'corps', (0, 13.4, 0), (10.8, 4.6, 6.8), 'h_tissu', niv=2); [q(f'revers_{c}', 'corps', (3.3*s, 10.9, -.2), (5.8, 1.5, 6.6), 'h_tissu', R=rx(8), t=1.) for c, s in D2]; q('ceinture', 'buste', (0, 15.9, 0), (10.8, 1.7, 6.8), 'h_or', t=-.6); q('boucle', 'buste', (0, 15.9, -3.6), (2.8, 2.5, 1), 'h_or', t=1.4)
    q('ventre', 'buste', (0, 18.6, -.2), (8.6, 5, 5.4), t=.9); q('torse', 'buste', (0, 22.6, 0), (10, 5.6, 6), niv=2, t=.6); [q(f'gilet_{c}', 'buste', (3.9*s, 20.3, -.1), (3.4, 8.6, 6.9), 'h_tissu') for c, s in D2]; q('gilet_dos', 'buste', (0, 20.4, 3.2), (9.4, 8.6, 1.4), 'h_tissu'); [q(f'bord_{c}', 'buste', (2.2*s, 20.4, -3.5), (1.4, 8.8, 1.2), 'h_poil', R=rz(-3*s)) for c, s in D2]
    for i in range(11): a = 360/11*i; q(f'fourrure_{i+1}', 'buste', pol(a, 25.3+.4*(i%2), 4.7), (3.8, 3., 3.2), 'h_poil', ry(-a)@rx(-14), .28, t=.4*(i%2))
    o = 'tete'; q('cou', 'buste', (0, 26.4, -.2), (5.2, 4, 5), t=.2); q('crane', o, (0, 30.6, -.6), (7.6, 5.4, 7.6), niv=2, t=.3); q('museau', o, (0, 29.8, -6.4), (5.8, 3.2, 6), R=rx(5), niv=2, t=.7); q('nez', o, (0, 30.6, -8.9), (4.6, 1.6, 1.6), t=1.2); q('arcade', o, (0, 32.6, -3.2), (8, 1.4, 3), 'h_tissu', t=-.8); q('menton', 'machoire', (0, 26.2, -5.2), (5.2, 1.8, 7.2), 'h_poil', R=rx(-24), t=-1.); M.box('bouche', o, (4.6, 1.2, 6), (0, 28.1, -5), I3, 'j_gueule', 'nsewud', 4, t=.6)
    for c, s in D2: M.box(f'oeil_{c}', o, (.5, 1.6, 1.8), (3.85*s, 31.4, -2.9), I3, 'j_oeil', 'nsewud', 6); M.bar(f'corne_{c}', o, (2.8*s, 33.2, -3.4), (3.6*s, 35.4, .4), 1.6, 1.5, 'j_corne', t=1.); [M.pic(f'dent_{c}{i}', o, (2.2*s, 28.3, -4.4-1.9*i), rx(180), 1., 1.6, 'd_spk', 'j_dent', 45) for i in range(3)]
    for i in range(5): M.box(f'epine_{i+1}', o if i < 2 else 'buste', (1.6, 2.4-.2*i, 2.6), (0, (33.2, 31.4, 27.6, 24.4, 21.4)[i], (2., 4., 3.8, 4.4, 4.6)[i]), rx(20+12*i), 'h_tissu', 'nsewud', 4, t=-1.4)
    M.boudin('queue', 'queue', [(0, 14, 2.6), (0, 11, 9), (0, 7.4, 15), (0, 6.2, 21), (0, 8, 26)], [3., 2.5, 1.9, 1.2, .5], 'h_peau', 2.4, 3); return M
def hybride_brille(t):
    g = G(t); w = pi2*t/.6; g.taille('corps', 1+.02*sin(2*w), 1+.025*sin(w), 1+.02*sin(2*w)); g.tourne('buste', -4+2*sin(w), 1.5*sin(2*w), 0); g.tourne('tete', 9+4*sin(w), 3*sin(2*w), 0); g.tourne('machoire', -8+5*sin(w), 0, 0); g.tourne('queue', -4+4*sin(w), 14*sin(w), 0)
    for c, s in D2: g.tourne(f'bras_{c}', 8*sin(w), 0, s*(14+5*sin(2*w)))
    return g.fin()
EFFETS_J = dict(jurassic_fx=(effets, 1024, lambda: dict(balaie=anime(.5, False, balaie, 50), croque=anime(.35, False, croque, 50), fonce=anime(.5, True, fonce, 40), tourbillon=anime(1.9, False, tourbillon, 30)), .55), jurassic_hybrid=(hybride, 512, lambda: dict(brille=anime(.6, True, hybride_brille, 30)), .55))
