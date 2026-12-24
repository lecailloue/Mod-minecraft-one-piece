"""Les attaques de mochi de Katakuri : poings, trident en vrille, jambes geantes, vague collante, donuts, toupie a pointes, corps en mochi."""
from pates import *
# ===================================================================== le poing (blanc) et le poing noirci en feu : 15 unites de large
def poing(noir):
    M = D(); B = M.bone; r = RS(11); m = 'haki' if noir else 'mochi'; q = dict(arc=1) if noir else {}
    B('poing', None, (0, 0, 0)); b = 'poing'; M.rond('paume', b, (0, .2, 1.8), (14.2, 11.8, 10.6), I3, m, .2, 2); M.rond('dos', b, (0, 4.4, 2.4), (11.6, 4.6, 9.4), rx(-5), m, .24, **q)
    for i in range(4):                                                  # quatre doigts replies : premiere, deuxieme et derniere phalange, jointure en relief
        x = -5.25+3.5*i; u = (0, .75, .65, 0)[i]; e = (i-1.5)*-3.
        M.rond(f'phal_a{i+1}', b, (x, 4.5+u, -3.9), (3.4, 4.2, 6.4), rz(e)@rx(-7), m, .26); M.rond(f'phal_b{i+1}', b, (x, 1.+u*.6, -7.5-u*.5), (3.45, 6.8, 3.9), rz(e)@rx(5), m, .26, lt=.25); M.rond(f'phal_c{i+1}', b, (x*.97, -3.2, -5.7-u*.4), (3.3, 3.6, 5.2), rz(e)@rx(12), m, .26, dk=.2)
        M.rond(f'joint_{i+1}', b, (x, 5.3+u, -6.9-u*.4), (3.1, 3.1, 3.1), rz(e)@rx(45), m, .2, lt=.7); M.rond(f'jointb_{i+1}', b, (x, -1.9, -7.9-u*.4), (2.9, 2.2, 2.2), rz(e)@rx(45), m, .2, lt=.4)
    M.rond('pouce_a', b, (-7.6, -2.0, -1.6), (4.0, 4.6, 7.4), ry(-8)@rx(8), m, .25); M.rond('pouce_b', b, (-5.4, -4.4, -7.1), (6.6, 3.7, 3.9), ry(-28)@rz(-8), m, .27, lt=.3); M.rond('pouce_c', b, (-.6, -5.1, -8.9), (5.4, 3.3, 3.3), ry(-8)@rz(-4), m, .28, lt=.5)
    # le poignet et le gros bourrelet de pate
    M.boudin('poignet', b, [(0, 0, 6), (0, -.2, 11), (0, 0, 17)], [5.8, 5.2, 5.4], 'mochi' if not noir else 'haki', 1.9, 4, up=(0, 1, 0)); B('col', 'poing', (0, 0, 12)); an = lambda R_, z, a, k: boucle(lambda u: V((R_+a*math.sin(2*pi2*u+k))*math.cos(pi2*u), (R_+a*math.sin(3*pi2*u+k))*math.sin(pi2*u), z+.5*math.sin(3*pi2*u+k)))
    M.boudin('col_a', 'col', an(6.6, 12.2, .5, 0), lambda u: 2.55+.45*math.sin(3*pi2*u), 'mochi', 3., 3, True); M.boudin('col_b', 'col', an(5.9, 15.8, .4, 2), lambda u: 1.9+.35*math.sin(4*pi2*u+1), 'mochi', 3., 3, True, dk=.3)
    for i in range(3): B(f'goutte_{i+1}', 'col', (-4+4.2*i, -7.2, 12+1.4*(i%2))); M.goutte(f'goutte_{i+1}', f'goutte_{i+1}', (-4+4.2*i, -7.2, 12+1.4*(i%2)), (4.4, 6.4, 3.6)[i], 1.15)
    if noir:
        for i in range(9): a = 40*i+r.uniform(-9, 9); M.rond(f'eclabousse_{i+1}', 'col', V(6.9*math.sin(math.radians(a)), 6.9*math.cos(math.radians(a)), 9.6+r.uniform(-.4, .6)), (r.uniform(1.8, 3.2), 2.0, r.uniform(2.6, 5.6)), rz(-a), 'haki', .25)
        for i in range(16):                                             # langues de feu couchees par la vitesse
            a = 22.5*i+r.uniform(-7, 7); z = (-3.5, 3., 0, 6.)[i%4]; d = V(math.sin(math.radians(a)), math.cos(math.radians(a)), 0); c = V(7.2*d[0], 5.9*d[1]+.4, z); v = norm(.62*d+V(0, .30, 1.)); h = r.uniform(9, 15)*(1+.25*max(0, d[1])); t = norm(np.cross(v, d)); M.feu(f'feu_{i+1}', 'poing', c, h, h*.115+.35, np.stack([t, v, np.cross(t, v)], 1), bleu=False)
        for i in range(8): c = V(r.uniform(-7, 7), r.uniform(-4, 9), 8); B(f'braise_{i+1}', None, c); t = r.uniform(.8, 1.7); M.box(f'braise_{i+1}', f'braise_{i+1}', (t, t, t*1.6), c, fromE(r.uniform(-40, 40, 3)), 'flamme', 'nsewud', 4, v0=.35, v1=.8)
    return M
def poing_vole(noir):
    def f(t):
        g = G(t); w = pi2*t/.5; g.taille('poing', 1+.035*sin(2*w), 1-.035*sin(2*w), 1+.03*cos(2*w)); g.taille('col', 1+.07*sin(2*w+1), 1+.07*sin(2*w+1), 1+.12*cos(2*w)); g.tourne('col', 0, 0, 5*sin(w))
        for i in range(3): g.tourne(f'goutte_{i+1}', -16+12*sin(w+1.4*i), 0, 0); g.taille(f'goutte_{i+1}', 1, 1+.22*sin(2*w+i), 1)
        if noir:
            vacille(g, [f'feu_{i+1}' for i in range(16)], t, .5, .30)
            for i in range(8): u = (t/.5+i/8)%1; g.bouge(f'braise_{i+1}', 1.6*sin(9*u+i), 3*u, 30*u); g.tourne(f'braise_{i+1}', 300*u, 200*u, 0); g.taille(f'braise_{i+1}', max(.02, sin(math.pi*u)**.7))
        return g.fin()
    return f
# ===================================================================== le bras elastique, de l'epaule (z = 0) au poing (z = -64) ; le jeu l'etire
def bras():
    M = D(); B = M.bone; B('bras', None, (0, 0, 0))
    for i in range(8):
        b = f'bras_{i+1}'; z = -8*i; B(b, 'bras', (0, 0, z-4)); q = lambda u: 3.35+.42*math.sin(1.9*(i+u)+.6)+(1.9*(1-u)**2 if i == 0 else 0)
        M.boudin(f'pate_{i+1}', b, [(0, 0, z+.2), (0, 0, z-4), (0, 0, z-8.2)], q, 'mochi', 2., 4, up=(0, 1, 0), tour=11, pli=1); K = 5
        for j in range(2):                                              # deux cordons de pate torsades tout le long
            P = [V(q(k/K)*.98*math.cos(a), q(k/K)*.98*math.sin(a), z-8*k/K) for k in range(K+1) for a in [math.radians(180*j+62*(i+k/K))]]
            for k, (a, c) in enumerate(zip(P, P[1:])): M.bar(f'cordon_{i+1}{"ab"[j]}{k+1}', b, a, c, 1.5, 1.3, 'mochi', ext=.7, up=(0, 1, 0), lt=.7)
    B('epaule', 'bras', (0, 0, 0)); M.rond('epaule', 'epaule', (0, 0, .4), (9.6, 9.6, 5), I3, 'mochi', .26, 2); return M
def bras_ondule(t):
    g = G(t); w = pi2*t
    for i in range(8): g.bouge(f'bras_{i+1}', .8*sin(w*2-.8*i)*sin(math.pi*(i+.5)/8), .9*cos(w*2-.8*i)*sin(math.pi*(i+.5)/8), 0); k = 1+.07*sin(2*w-1.5*i); g.taille(f'bras_{i+1}', k, k, 1)
    return g.fin()
# ===================================================================== Mochi Tsuki : le trident d'ebene, enroule dans la pate, qui vrille
def trident():
    M = D(); B = M.bone; B('trident', None, (0, 0, 0)); b = 'trident'; r = RS(4)
    M.disc('hampe', b, 8, 1.75, -20, 10, 'haki'); M.disc('hampe_or1', b, 8, 2.35, -19, -16.4, 'or_', lt=.3); M.disc('hampe_or2', b, 8, 2.1, -8, -6.6, 'or_'); M.disc('hampe_or3', b, 8, 2.1, 4, 5.4, 'or_')
    M.rond('garde', b, (0, 0, -21.2), (8.4, 5.2, 4.6), I3, 'haki', .24, 2, arc=1); M.rond('garde_or', b, (0, 0, -21.2), (4.4, 6.2, 3.2), I3, 'or_', .24)
    for k in range(6): a, c = 4.6*(1-k/6)**.8+.45, 3.1*k; M.box(f'dent_c{k+1}', b, (a, 1.9*(1-k/7), 3.3), (0, 0, -24.6-c), I3, 'haki', 'nsewud', 4, lt=.5*(k > 3)); M.box(f'dent_cb{k+1}', b, (a*.52, 2.7*(1-k/7), 3.3), (0, 0, -24.5-c), I3, 'haki', 'nsewud', 4, lt=.8)
    M.pic('dent_c_bout', b, (0, 0, -42), rx(-90), 2.4, 5.6, 'k_spk', 'haki', 0)
    for s in (1, -1):
        q = 'droite' if s > 0 else 'gauche'; P = [(2*s, 0, -21), (7.2*s, 0, -21.8), (9.4*s, 0, -26), (8.6*s, 0, -32), (7.4*s, 0, -37.5)]; M.effile('dent_'+q, b, P, 1.9, .55, 'haki', 1.9); M.pic('dent_bout_'+q, b, (7.3*s, 0, -37.4), ry(4*s)@rx(-90), 1.7, 4.6, 'k_spk', 'haki', 0)
        for k in range(2): M.box(f'barbe_{q}{k+1}', b, (3.0-.6*k, .9, 1.6), (6.7*s+.4*s*k, 0, -31-3*k), ry(38*s), 'haki', 'nsewud', 4, lt=.9)
        M.rond('coude_'+q, b, (7.9*s, 0, -23.2), (3.2, 3.6, 3.2), ry(45), 'or_', .24)
    M.boudin('foret', b, [(0, 0, 13), (0, 0, 2), (0, 0, -15)], [6.4, 4.6, 1.7], 'mochi', 3., 4, tour=9)
    for j in range(3):                                                  # la pate s'enroule en foret
        H = [V(q*math.cos(a), q*math.sin(a), z) for u in np.linspace(0, 1, 44) for a, q, z in [(math.radians(120*j+820*u), 7.0-5.1*u**.9, 13-29.5*u)]]; M.boudin(f'pate_{"abc"[j]}', b, H, lambda u: 2.35-1.5*u, 'mochi', 2.5, 2, lt=.25)
    M.rond('main', b, (0, 0, 13.5), (10.4, 10.4, 9), I3, 'mochi', .24, 2)
    for i in range(4): M.rond(f'doigt_{i+1}', b, rz(90*i+20)@V(0, 5.2, 10.6), (3, 3, 6.4), rz(90*i+20)@rx(-14), 'mochi', .26, lt=.4)
    for k in range(3):
        B(f'souffle_{k+1}', None, (0, 0, -10))
        for i in range(8): a = 45*i+17*k; M.box(f'souffle_{k+1}_{i+1}', f'souffle_{k+1}', (13, 5.4, 0), (11*math.cos(math.radians(a)), 11*math.sin(math.radians(a)), -10+1.2*(i%2)), rz(a+90)@rx(64)@rz(16), 'vent_m', 'n', 3, d=.52)
    return M
def trident_vrille(t):
    g = G(t); g.tourne('trident', 0, 0, -1440*t); g.bouge('trident', .5*sin(8*pi2*t), .5*cos(8*pi2*t), 0)
    for k in range(3): u = (t/.5+k/3)%1; g.bouge(f'souffle_{k+1}', 0, 0, -26+58*u); g.taille(f'souffle_{k+1}', *(2*(.35+1.05*u,)), 1); g.tourne(f'souffle_{k+1}', 0, 0, -720*t); u > .9 and g.taille(f'souffle_{k+1}', 1-9.9*(u-.9))
    return g.fin()
# ===================================================================== Yanagi Mochi : une jambe geante qui ecrase (le sol est a y = 0)
def jambe():
    M = D(); B = M.bone; r = RS(8); B('pied', None, (0, 0, 0)); b = 'pied'
    M.rond('semelle', b, (0, 1.5, -3), (15.6, 3.2, 25), I3, 'haki', .28); [M.box(f'crampon_{i+1}{"g" if s < 0 else "d"}', b, (4.6, 1.5, 2.6), (4.2*s, .3, -12+4.6*i), I3, 'haki', 'nsewud', 4, lt=.6) for i in range(5) for s in (1, -1)]
    M.rond('pied_a', b, (0, 6.2, -5.6), (14.2, 7.6, 18.6), rx(4), 'mochi', .24, 2); M.rond('bout', b, (0, 5.2, -12.6), (13.4, 6.4, 7.6), rx(-6), 'mochi', .3, 2, lt=.2); M.rond('talon', b, (0, 6.6, 5), (12.6, 9.4, 9.6), I3, 'mochi', .26, 2); M.rond('cou', b, (0, 10.6, -.4), (11.6, 7.6, 11.6), rx(-16), 'mochi', .26, 2)
    for i in range(3): M.rond(f'pli_{i+1}', b, (0, 9.8-1.1*i, -6.4-2.9*i), (12.6-.3*i, 1.6, 1.8), rx(-28), 'mochi', .3, lt=.8)
    lp = lambda y, q, k: boucle(lambda u: V((q+.4*math.sin(3*pi2*u+k))*math.cos(pi2*u), y+.5*math.sin(2*pi2*u+k), 2+(q+.4*math.sin(2*pi2*u))*math.sin(pi2*u)))
    M.boudin('revers_a', b, lp(14.6, 6.4, 0), lambda u: 2.4+.4*math.sin(3*pi2*u), 'mochi', 3., 3, True, lt=.3); M.boudin('revers_b', b, lp(18.2, 5.6, 2), lambda u: 1.8+.3*math.sin(4*pi2*u), 'mochi', 3., 3, True, dk=.2)
    for i in range(6):                                                  # la jambe s'etire jusque dans le ciel
        y = 17+13.5*i; o = f'jambe_{i+1}'; B(o, 'pied' if i == 0 else f'jambe_{i}', (0, y, 2)); f = lambda u, i=i: max(.5, 5.6-.62*(i+u)+.5*math.sin(2.3*(i+u))-(2.0*u*u if i == 5 else 0)); M.boudin(f'jambe_{i+1}', o, [(0, y-.5, 2), (0, y+7, 2), (0, y+14.4, 2)], f, 'mochi', 2.8, 4, up=(0, 0, 1), tour=9, pli=1)
    for i in range(12):                                                 # couronne d'eclaboussures
        a = 30*i+r.uniform(-7, 7); o = f'gicle_{i+1}'; R = ry(-a); c = pol(a, 0, 14.5); B(o, None, c); h = r.uniform(6, 11); M.box(f'{o}_a', o, (5.4, h*.62, 3.2), c+R@V(0, h*.26, -1.2), R@rx(-24), 'mochi', 'nsewud', 4); M.box(f'{o}_b', o, (3.6, h*.56, 2.3), c+R@V(0, h*.70, -4.6), R@rx(-44), 'mochi', 'nsewud', 4, lt=.4); M.rond(f'{o}_c', o, c+R@V(0, h*.98, -8.2), 3.0, R@rx(20), 'mochi', .24, lt=.5)
        if i%2: M.rond(f'{o}_d', o, c+R@V(1.6, h*1.35, -10.5), 1.7, R@rx(50), 'mochi', .24, lt=.5)
    B('flaque', None, (0, 0, 0)); [M.rond(f'flaque_{i+1}', 'flaque', pol(36*i, .9, 13+2.4*(i%2)), (10+2*(i%3), 1.9, 8+2*(i%2)), ry(-36*i), 'mochi', .3) for i in range(10)]; M.disc('flaque_c', 'flaque', 12, 13, 0, 0, 'mochi') if 0 else [M.box(f'flaque_c{i+1}', 'flaque', (27, 1.5-.03*i, 7.4), (0, .75, 0), ry(30*i), 'mochi', 'nsewu', 3) for i in range(6)]
    B('souffle', None, (0, 0, 0)); M.vent('souffle', 'souffle', 21, 4, 12, 13, 8, 'vent_m', .56, incl=-18); return M
RIEN_J = ['flaque', 'souffle']+[f'gicle_{i+1}' for i in range(12)]
def jambe_tombe(t):
    g = G(t); w = pi2*t/.4; [g.taille(n, .02) for n in RIEN_J]; g.taille('pied', .96+.02*sin(w), 1.1, .96); g.tourne('pied', 5+2*sin(w), 0, 0)
    for i in range(6): g.tourne(f'jambe_{i+1}', 2.4*sin(w-.9*i), 0, 2.0*cos(w-.9*i)); g.taille(f'jambe_{i+1}', 1-.015*i, 1.03, 1-.015*i)
    return g.fin()
def jambe_ecrase(t):
    g = G(t); c = math.exp(-t/.11)*cos(26*t); g.taille('pied', 1+.30*c, 1-.38*c, 1+.24*c); m = sm(.36, .55, t); g.bouge('pied', 0, 60*m*m, 0); g.taille('pied', 1-.6*m, 1+.9*m, 1-.6*m); m > .93 and g.taille('pied', .02)
    for i in range(6): e = math.exp(-max(0, t-.02*i)/.14)*sin(24*max(0, t-.02*i)); g.tourne(f'jambe_{i+1}', 9*e, 0, 6*e*(-1)**i); g.bouge(f'jambe_{i+1}', 0, -3.4*math.exp(-t/.16)*(1 if i else .3), 0)
    for i in range(12): u = (t-.008*(i%4))/.42; h = sin(math.pi*min(1, max(0, u))**.62); g.taille(f'gicle_{i+1}', *((max(.02, min(1, .4+h)), max(.02, 1.5*h), 1) if 0 < u < 1 else (.02,)*3)); a = math.radians(30*i); 0 < u < 1 and g.bouge(f'gicle_{i+1}', 7*u*sin(a), 0, -7*u*cos(a))
    f = snap(min(1, t/.22)); g.taille('flaque', max(.02, 1.45*f*(1-.9*sm(.38, .55, t))), max(.02, 1.1-sm(.34, .55, t)), max(.02, 1.45*f*(1-.9*sm(.38, .55, t)))); u = min(1, t/.34); g.taille('souffle', *((.5+1.3*snap(u), 1.1*(1-u)+.05, .5+1.3*snap(u)) if u < 1 else (.02,)*3)); g.tourne('souffle', 0, 60*u, 0); return g.fin()
# ===================================================================== Nagare Mochi : la vague qui englue (92 unites de large, elle avance vers -Z)
def vague():
    M = D(); B = M.bone; r = RS(21); B('vague', None, (0, 0, 0)); PR = [(33, .4), (23, 2.4), (15, 6.6), (9, 12.4), (4.6, 18.6), (-.6, 24.), (-7.6, 26.6), (-14.6, 25.4), (-19.6, 21.)]; EP = (3.4, 5.4, 7.2, 8., 7.4, 5.8, 4.6, 4.); CR = [(-17.4, 20.4), (-10.6, 21.4), (-5.2, 17.4), (-3.6, 11), (-5.6, 4.8), (-13, .6)]; N = 8
    def lieu(x):                                                        # taille de la vague a cet endroit : trois sommets, bords qui retombent
        e = math.sqrt(max(.07, 1-(x/48.)**2)); h = e*(.92+.20*math.cos(x/7.4+.5)); return lambda q, dy=0, dz=0: V(x, q[1]*h+dy, q[0]*(.45+.55*e)+15*(1-e)**1.2-4*(h/e-.92)+dz), e
    os_ = lambda x: f'vague_{int(min(N, max(1, 1+(x+46.4)//11.6)))}'
    for k in range(N):
        x = -40.6+11.6*k; f, e = lieu(x); o = f'vague_{k+1}'; B(o, 'vague', (x, 0, 4)); L_ = 12.7-.05*(k%2)
        for i, (a, c) in enumerate(zip(PR, PR[1:])): M.bar(f'dos_{k+1}_{i+1}', o, f(a), f(c), L_, EP[i]*(.5+.5*e), 'mochi', ext=2.6, den=3, lt=.06*((i+k)%2))
        for i, (a, c) in enumerate(zip(CR, CR[1:])): M.bar(f'creux_{k+1}_{i+1}', o, f(a), f(c), L_-.1, 3., 'mochi', ext=1.8, den=3, dk=1.9-.3*i)
    X = np.linspace(-45, 45, 19)                                        # la levre et la crete : deux gros rouleaux d'un seul tenant
    M.boudin('levre', lambda u: os_(-45+90*u), [lieu(x)[0]((-19.2, 20.6)) for x in X], lambda u: (3.4+.9*math.sin(17*u))*(.45+.55*lieu(-45+90*u)[1]), 'mochi', 3.6, 4, up=(0, 1, 0), den=3, lt=.25); M.boudin('crete', lambda u: os_(-45+90*u), [lieu(x)[0]((-8, 27.4)) for x in X], lambda u: (3.0+1.0*math.sin(23*u+1))*(.4+.6*lieu(-45+90*u)[1]), 'mochi', 3.8, 3, up=(0, 1, 0), den=3, lt=.2)
    for j in range(9):                                                  # coulees de pate en biais sur le dos
        x0, dx = -40+10*j, (13, -9, 11)[j%3]; P = [lieu(max(-45, min(45, x0+dx*i/6)))[0](PR[i+1], 2.6*min(1, .4+.15*i)) for i in range(7)]; M.boudin(f'coulee_{j+1}', os_(x0+dx/2), P, [.7, 1.5, 2.1, 2.3, 2.0, 1.6, 1.0], 'mochi', 3.6, 3, den=3, lt=.15)
    for k in range(N):
        for j, c_ in enumerate('ab'):                                   # doigts de pate lances en avant, et longues gouttes sous la levre
            x = -43+11.6*k+6*j+r.uniform(-1, 1); f, e = lieu(x); c = f((-20.4, 21.6)); n = f'griffe_{k+1}{c_}'; o = f'vague_{k+1}'; B(n, o, c); g = r.uniform(.7, 1.35)*(.3+.7*e); haut = (k+j)%3 == 0
            P = [c+V(0, .6, 3), c+V(0, 1.4*g, -3*g), c+(V(.5, 4.6*g, -6.4*g) if haut else V(.4, -.8*g, -6.4*g)), c+(V(.6, 9.*g, -7.4*g) if haut else V(.7, -5.6*g, -8.*g))]; M.boudin(n, n, P, [2.8, 2.2, 1.5, .9], 'mochi', 2.2, 3, up=(1, 0, 0), lt=.2); M.rond(n+'_b', n, P[-1]+V(0, .8 if haut else -.8, 0), 2.9*(.6+.4*e), fromE((30, 20, 10)), 'mochi', .26, 2, lt=.3)
            n = f'goutte_{k+1}{c_}'; c = f((-17.6, 18.6))+V(2.6, 0, 0); B(n, o, c); M.goutte(n, n, c, r.uniform(4, 9)*(.4+.6*e), 1.3)
    for i in range(8): c = V(-36+10.4*i, 2.2, -17-3*(i%2)+12*(abs(i-3.5)/4)**2); B(f'bulle_{i+1}', None, c); M.rond(f'bulle_{i+1}', f'bulle_{i+1}', c, (3.4, 4.2, 5.)[i%3], fromE((20*i, 33*i, 0)), 'mochi', .26, 2, lt=.4)
    B('traine', 'vague', (0, 0, 28))
    for i in range(12): M.rond(f'traine_{i+1}', 'traine', (-38+7*i+r.uniform(-1, 1), .9, 31+r.uniform(0, 9)-6*(abs(i-5.5)/6)**2), (r.uniform(9, 13), 1.8, r.uniform(9, 16)), ry(r.uniform(-20, 20)), 'mochi', .3, den=3)
    for i in range(6): a = V(-32+13*i, 13*(1-(abs(i-2.5)/3.6)**2)+1, 10); M.boudin(f'fil_{i+1}', 'traine', [a, a+V(1, -6., 10), a+V(2, -a[1]+1, 24)], [1.4, .6, 1.1], 'mochi', 2.4, 2, lt=.4)
    return M
def vague_roule(t):
    g = G(t); w = pi2*t/.8
    for k in range(8): g.taille(f'vague_{k+1}', 1, 1+.08*sin(w+1.1*k), 1+.05*cos(w+1.1*k)); [(g.tourne(f'griffe_{k+1}{c}', 13*sin(w+.9*k+1.4*j), 0, 5*cos(w+k)), g.taille(f'griffe_{k+1}{c}', 1, 1, 1+.16*sin(w+.9*k+j))) for j, c in enumerate('ab')]; g.bouge(f'vague_{k+1}', 0, 0, 1.6*sin(w+1.1*k+1)); [(g.taille(f'goutte_{k+1}{c}', 1, 1+.34*sin(w+k+2.6*j), 1), g.tourne(f'goutte_{k+1}{c}', 14*sin(w+k+j), 0, 0)) for j, c in enumerate('ab')]
    for i in range(8): u = (t/.8+i*.375)%1; g.bouge(f'bulle_{i+1}', 0, 3.4*u, -1.4*u); g.taille(f'bulle_{i+1}', max(.02, 1.15*u**.5) if u < .86 else .02)
    g.taille('traine', 1, 1, 1+.10*sin(w)); return g.fin()
def vague_surgit(t):
    r_, p_, s_ = vague_roule(t); q = snap(min(1, t/.24)); g = G(t); g.r, g.p, g.s = r_, p_, s_; g.taille('vague', .35+.65*q, max(.05, q+.25*sin(math.pi*q)), .5+.5*q); return g.fin()
# ===================================================================== Muso Donuts : l'anneau d'ou sort un poing geant
def donut():
    M = D(); B = M.bone; B('donut', None, (0, 0, 0)); B('anneau', 'donut', (0, 0, 0)); R0 = 12.2
    M.boudin('pate', 'anneau', boucle(lambda u: V(R0*math.cos(pi2*u), R0*math.sin(pi2*u), 0)), lambda u: 5.1+.35*math.sin(4*pi2*u), 'mochi', 4., 4, True, up=(0, 0, 1))
    for j in range(3):                                                  # trois cordons torsades autour de l'anneau
        T = boucle(lambda u: (lambda a, c: V((R0+4.9*math.cos(c))*math.cos(a), (R0+4.9*math.cos(c))*math.sin(a), 4.9*math.sin(c)))(pi2*u, pi2*(4*u+j/3)), 180); M.boudin(f'torsade_{j+1}', 'anneau', T, 1.75, 'mochi', 4.4, 2, True, up=(0, 0, 1), lt=.55)
    for i in range(10): a = 36*i; M.rond(f'perle_{i+1}', 'anneau', rz(a)@V(0, R0+5.6, 0), (2.6, 2.2, 2.6), rz(a)@ry(30*i), 'haki', .24, lt=.4)
    B('oeil', 'donut', (0, 0, 1))                                       # le tourbillon sombre au milieu
    for i in range(10):
        a = 36*i; [M.box(f'oeil_{i+1}{"abc"[k]}', 'oeil', (5.6-1.3*k, 4.6-.7*k, 1.3), rz(-a-27*k)@V(0, 7.4-2.6*k, 0)+V(0, 0, .8-1.1*k), rz(-a-27*k-24), 'haki', 'nsewud', 4, lt=.5*k, **({'arc': 1} if (i+k)%5 == 0 else {})) for k in range(3)]
    M.box('oeil_c', 'oeil', (3, 3, 1), (0, 0, .6), rz(20), 'e_core' if 0 else 'k_vio', 'nsewud', 4, lv=5.4)
    for i in range(5): c = V(-9+4.5*i, -math.sqrt(max(1, 17.*17-(-9+4.5*i)**2))+1.4, 0); B(f'goutte_{i+1}', 'donut', c); M.goutte(f'goutte_{i+1}', f'goutte_{i+1}', c, (4, 6.5, 8.5, 5.4, 3.6)[i], 1.4)
    for i in range(6): B(f'onde_{i+1}', None, (0, 0, -4)); a = 60*i; [M.box(f'onde_{i+1}{"ab"[k]}', f'onde_{i+1}', (15-4*k, 5, 0), rz(-a-20*k)@V(0, 16+3*k, 0)+V(0, 0, -4), rz(-a-20*k+12), 'vent_m', 'n', 3, d=.55) for k in range(2)]
    return M
def donut_base(g, t, v=1.):
    w = pi2*t; g.tourne('anneau', 0, 0, -240*t*v); g.tourne('oeil', 0, 0, 720*t*v); [(g.taille(f'goutte_{i+1}', 1, 1+.25*sin(2*w+1.7*i), 1), g.tourne(f'goutte_{i+1}', 0, 0, 9*sin(2*w+i))) for i in range(5)]
def donut_nait(t):
    g = G(t); donut_base(g, t); q = snap(min(1, t/.34)); g.taille('donut', max(.05, q+.18*sin(math.pi*min(1, t/.34)))); g.tourne('donut', 0, 0, 300*(1-q)); c = sm(.40, .6, t); g.taille('donut', 1-.14*c, 1-.14*c, 1+.35*c); g.bouge('donut', 0, 0, 4*c); [g.taille(f'onde_{i+1}', .02) for i in range(6)]; return g.fin()
def donut_tire(t):
    g = G(t); donut_base(g, t+.6); e = math.exp(-t/.13); g.taille('donut', 1+.42*e*cos(24*t), 1+.42*e*cos(24*t), 1+.35*e-.5*e*sin(24*t)); g.bouge('donut', 0, 0, 4*e+7*math.exp(-t/.2)*sin(12*t)); g.taille('oeil', max(.02, 1-sm(.02, .2, t)))
    m = 1-sm(.62, .88, t); g.taille('donut', max(.02, m)); g.tourne('donut', 0, 0, 260*(1-m)); u = min(1, t/.4); [(g.taille(f'onde_{i+1}', max(.02, (.6+.9*snap(u))*(1 if u < 1 else 0))), g.bouge(f'onde_{i+1}', 0, 0, -14*u), g.tourne(f'onde_{i+1}', 0, 0, -90*u)) for i in range(6)]; return g.fin()
# ===================================================================== Zan Giri Mochi : l'avant-bras change en foret herisse de pointes
def toupie():
    M = D(); B = M.bone; r = RS(2); B('foret', None, (0, 0, 0)); b = 'foret'; Z = -5.
    M.boudin('bras', b, [(0, 0, 20), (0, 0, 8), (0, 0, -4)], [4.6, 7.4, 8.2], 'mochi', 2.8, 4, tour=9); lp = lambda q, z, k: boucle(lambda u: V((q+.5*math.sin(3*pi2*u+k))*math.cos(pi2*u), (q+.5*math.sin(2*pi2*u+k))*math.sin(pi2*u), z)); M.boudin('col', b, lp(9.2, 8, 0), lambda u: 3.1+.4*math.sin(3*pi2*u), 'mochi', 3.6, 3, True, lt=.3); M.boudin('col_b', b, lp(7.4, 13, 2), 2.2, 'mochi', 3.4, 3, True)
    for k in range(7):                                                  # le cone, taille en vis
        q = 9.2*(1-k/7.4)**.9; M.galette(f'cone_{k+1}', b, (0, 0, Z-1.9-3.7*k), I3, 8, q, 4.1, 'haki', 13*k); [M.box(f'filet_{k+1}{j+1}', b, (3.4*(q/9.2)**.6+.7, 1.5, 4.7), rz(120*j+34*k)@V(0, q+.35, 0)+V(0, 0, Z-1.9-3.7*k), rz(120*j+34*k)@ry(-34), 'haki', 'nsewud', 4, lt=1.2) for j in range(3)]
    M.pic('cone_bout', b, (0, 0, Z-27.2), rx(-90), 3.4, 8, 'k_spk', 'haki', 0)
    for c, (z, N, q, h) in enumerate(((-3, 7, 8.4, 15), (4.4, 7, 9.2, 13))):
        for i in range(N): a = 360/N*i+25*c; R = rz(-a)@rx(-24); M.pic(f'pointe_{c+1}{i+1}', b, rz(-a)@V(0, q-1, 0)+V(0, 0, z), R, 5.4, h, 'k_spk', 'haki', 0); M.rond(f'socle_{c+1}{i+1}', b, rz(-a)@V(0, q-.4, 0)+V(0, 0, z), (4.6, 2.6, 4.6), rz(-a), 'mochi', .26, lt=.4)
    for k in range(3):
        o = f'lame_{k+1}'; B(o, None, (0, 0, -2-5*k))
        for i in range(7): a = 120*k+19*i; M.box(f'{o}_{i+1}', o, (9.4, 6.2*math.sin(math.pi*(i+.7)/7.6), 0), rz(-a)@V(0, 24-1.4*k, 0)+V(0, 0, -2-5*k), rz(-a+6), 'vent_m', 'n', 3, d=.66)
    return M
def toupie_tourne(t):
    g = G(t); g.tourne('foret', 0, 0, -1440*t); w = pi2*t/.5; g.bouge('foret', .6*sin(w), .6*cos(w), 1.2*sin(2*w))
    for k in range(3): u = (t/.5+k/3)%1; g.tourne(f'lame_{k+1}', 0, 0, -720*t); g.taille(f'lame_{k+1}', max(.02, .72+.42*u) if .04 < u < .93 else .02)
    return g.fin()
# ===================================================================== le corps en mochi : flaque aux pieds, rubans de pate et trous qui s'ouvrent autour du corps
def corps():
    M = D(); B = M.bone; r = RS(31); B('flaque', None, (0, 0, 0))
    for i in range(14): a = 360/14*i; M.rond(f'flaque_{i+1}', 'flaque', pol(a, .8+.3*(i%2), 13+2.2*(i%3)), (7.4+(i%2), 1.9+.5*(i%3), 7.6), ry(-a), 'mochi', .3)
    for i in range(6): M.box(f'flaque_c{i+1}', 'flaque', (28, 1.6-.03*i, 7.6), (0, .8, 0), ry(30*i), 'mochi', 'nsewu', 3)
    for i in range(5): c = pol(72*i+20, 1.5, 9+3*(i%2)); B(f'bulle_{i+1}', None, c); M.rond(f'bulle_{i+1}', f'bulle_{i+1}', c, 3.4+.6*(i%3), fromE((15*i, 40*i, 0)), 'mochi', .26, 2, lt=.6)
    for j in range(3):
        o = f'ruban_{j+1}'; B(o, None, (0, 0, 0)); H = [pol(120*j+250*u, .5+31*u**1.1, 13.5-3.6*u) for u in np.linspace(0, 1, 14)]; M.boudin(o, o, H, lambda u: 1.55*(1-u)**.8+.7, 'mochi', 2.3, 3, lt=.1*j); M.rond(o+'_bout', o, H[-1], 2.5, fromE((30, 20, 0)), 'mochi', .24, 2, lt=.5)
    for i in range(4):                                                  # les trous : la pate s'ouvre avant le coup
        o = f'trou_{i+1}'; c = pol(90*i+45, (9, 20, 26, 15)[i], 14.5); F = ry(-90*i-45); B(o, None, c); M.boudin(o, o, boucle(lambda u: c+F@V(3.9*math.cos(pi2*u), 3.9*math.sin(pi2*u), 0)), 1.35, 'mochi', 2.2, 3, True, up=(0, 1, .01), lt=.4); [M.goutte(f'{o}_g{k}', o, c+F@V(-1.5+3*k, -4.6, 0), 2.2+k, .7) for k in range(2)]
    return M
def corps_coule(t):
    g = G(t); w = pi2*t/2; g.taille('flaque', 1+.05*sin(2*w), 1+.2*sin(3*w), 1+.05*sin(2*w)); g.tourne('flaque', 0, 40*sin(w)/pi2, 0)
    for i in range(5): u = (t+i*.4)%1; g.bouge(f'bulle_{i+1}', 0, 2.4*u, 0); g.taille(f'bulle_{i+1}', max(.02, u**.5) if u < .84 else .02)
    for j in range(3): g.tourne(f'ruban_{j+1}', 0, 360*t/2, 0); g.taille(f'ruban_{j+1}', 1+.05*sin(2*w+j), 1+.09*sin(2*w+2.1*j), 1+.05*sin(2*w+j))
    for i in range(4): g.tourne(f'trou_{i+1}', 0, 25*sin(w+i), 8*sin(2*w+i)); a = math.radians(90*i+45); k = 1.6*sin(2*w+1.6*i); g.bouge(f'trou_{i+1}', k*sin(a), 2*sin(w+1.9*i), -k*cos(a)); g.taille(f'trou_{i+1}', .78+.34*sin(2*w+1.6*i))
    return g.fin()
TOUT_C = ['flaque']+[f'bulle_{i+1}' for i in range(5)]+[f'ruban_{j+1}' for j in range(3)]+[f'trou_{i+1}' for i in range(4)]
def corps_nait(t):
    g = G(t); g.r, g.p, g.s = corps_coule(t); q = snap(min(1, t/.3)); g.taille('flaque', q, 1, q); [g.taille(f'ruban_{j+1}', .5+.5*sm(.05, .4, t), max(.02, sm(.06+.05*j, .34+.03*j, t)), .5+.5*sm(.05, .4, t)) for j in range(3)]; [g.taille(f'trou_{i+1}', max(.02, sm(.2+.03*i, .4, t))) for i in range(4)]; return g.fin()
def corps_fond(t):
    g = G(t); g.r, g.p, g.s = corps_coule(t); q = 1-sm(.1, .4, t); g.taille('flaque', max(.02, q), 1, max(.02, q)); [g.taille(f'ruban_{j+1}', 1+.3*(1-q), max(.02, 1-sm(0, .26, t)), 1+.3*(1-q)) for j in range(3)]; [(g.taille(f'trou_{i+1}', max(.02, 1-sm(0, .2, t))), g.bouge(f'trou_{i+1}', 0, -30*t, 0)) for i in range(4)]; return g.fin()
MODELES = dict(mochi_fist=(lambda: poing(False), 512, lambda: dict(vole=anime(.5, True, poing_vole(False), 32)), CLAIR), mochi_haki=(lambda: poing(True), 512, lambda: dict(vole=anime(.5, True, poing_vole(True), 32)), CLAIR),
    mochi_arm=(bras, 512, lambda: dict(ondule=anime(1., True, bras_ondule, 24)), CLAIR), mochi_trident=(trident, 512, lambda: dict(vrille=anime(.5, True, trident_vrille, 48)), CLAIR), mochi_leg=(jambe, 1024, lambda: dict(tombe=anime(.4, True, jambe_tombe, 30), ecrase=anime(.55, False, jambe_ecrase, 40)), CLAIR),
    mochi_wave=(vague, 1024, lambda: dict(surgit=anime(.25, False, vague_surgit, 40), roule=anime(.8, True, vague_roule, 30)), CLAIR), mochi_donut=(donut, 512, lambda: dict(nait=anime(.6, False, donut_nait, 40), tire=anime(.9, False, donut_tire, 40)), CLAIR), mochi_spin=(toupie, 1024, lambda: dict(tourne=anime(.5, True, toupie_tourne, 48)), CLAIR),
    mochi_body=(corps, 512, lambda: dict(nait=anime(.4, False, corps_nait, 40), coule=anime(2., True, corps_coule, 24), fond=anime(.4, False, corps_fond, 40)), CLAIR))
