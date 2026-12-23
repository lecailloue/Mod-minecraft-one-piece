"""Les attaques de sable de Crocodile : lame, tornade, fleur de sables mouvants, epee geante, main qui desseche.

16 unites = 1 bloc multiplie par l'echelle de MODELES ; l'avant est -Z, la droite +X. Les gestes (animations) sont a la fin.
"""
from matieres import *
from pieces import *
from gestes import *
class S(P):
    ECLAIR, ONDE, ETINCELLE = 'a_bolt', 'a_ring', 'spark'
    def pic(s, n, bone, c, R, w, h, mat='g_spk', coeur='gres', a=32):
        """pointe a quatre faces (axe Y de R)"""
        R = R@ry(a); t = math.degrees(math.atan2(w/2, h)); L = math.hypot(h, w/2); c = np.array(c, float)
        for i in range(4): Q = R@ry(90*i); s.box(f'{n}_f{i+1}', bone, (w, L, 0), c+Q@np.array([0, h/2, -w/4]), Q@rx(t), mat, 'n', 5)
        for i, (k, y0, y1) in enumerate(((.72, -.35, .22), (.46, .22, .5))): s.box(f'{n}_c{i+1}', bone, (w*k, h*(y1-y0), w*k), c+R@np.array([0, h*(y0+y1)/2, 0]), R, coeur, 'nsewu', 4, lt=.3)
    def caillou(s, n, bone, c, t, graine, mat='gres', **p):
        r = RS(graine)
        for i in range(3): s.box(f'{n}_{i+1}', bone, np.array([t, t*.8, t*.9])*r.uniform(.72, 1.08, 3), np.array(c, float)+r.uniform(-.12, .12, 3)*t, fromE(r.uniform(-45, 45, 3)), mat, 'nsewud', 4, lt=.35*i, **p)
    def nappe(s, n, bone, c, R, w, h, d=.5, **p):
        """nappe de sable emporte par le vent : une feuille dechiquetee"""
        return s.box(n, bone, (w, h, 0), c, R, 'vent_s', 'n', p.pop('den', 4), d=d, **p)
    def grains(s, n, bone, r, cmin, cmax, k, t=(.7, 1.9), mat='sable'):
        for i in range(k): z = r.uniform(*t); s.box(f'{n}_{i+1}', bone, (z, z*r.uniform(.7, 1.1), z*r.uniform(.8, 1.3)), r.uniform(cmin, cmax), fromE(r.uniform(-50, 50, 3)), mat, 'nsewud', 4, lt=r.uniform(-.4, 1.2))
# ===================================================================== Desert Spada (echelle 1) : une vague tranchante qui laboure le sol
def lame_forme(t): f = -(13+18*math.sin(math.pi*(.04+.80*t))); return f, max(23-42*t**.72, f+2.6), 9.6*(1-t)**.8+1.3
def spada():
    M = S(); B = M.bone; r = RS(3); B('spada', None, (0, 0, 0)); N = 18
    for k in range(6): B(f'lame_{k+1}', 'spada', (0, 48*(k+.5)/6, 0))
    for i in range(N):
        t = (i+.5)/N; y = 48*t; h = 48/N+.35; f, a, w = lame_forme(t); b = f'lame_{1+i*6//N}'; j = r.uniform(-.35, .35); e = (0, r.uniform(-2, 2), 0); q = lambda n, w_, z0, z1, mat='sable', h_=h, **p: M.box(f'{n}{i+1}', b, (w_, h_, abs(z1-z0)), (j, y, (z0+z1)/2), fromE(e), mat, 'nsewud', 4, **p)
        if a-f > 8: q('corps', w, f+5, a, dk=.25*(i%2)); q('dos', w*.62, a-1, a+r.uniform(2.4, 6.5)*(1-t), 'sable', h*.86, dk=.8); q('tranchant', w*.55, f+.6, f+6, lt=.8)
        else: q('corps', w, f+1.4, a, lt=.3)
        q('fil', max(.8, w*.17), f-1.6, f+1.6, lt=2.)
    for s_ in (1, -1):                                                  # cannelures creusees par le vent, et fil de lumiere doree
        for j, u in enumerate((.34, .58, .82)):
            Z = [(s_*(lame_forme(t)[2]/2+.25), 48*t, lame_forme(t)[0]*(1-u)+lame_forme(t)[1]*u) for t in np.linspace(.03, .86-.12*j, 8)]
            for k, (a, c) in enumerate(zip(Z, Z[1:])): M.bar(f'cannelure{j+1}_{k+1}_{"d" if s_ > 0 else "g"}', f'lame_{min(6, 1+int(6*(a[1]+c[1])/96))}', a, c, 1.5, 1.7, 'sable', up=(1, 0, 0), ext=.8, lt=.75)
        Z = [(s_*(lame_forme(t)[2]/2+.2), 48*t, lame_forme(t)[0]+8.4*(1-t)+2.4) for t in np.linspace(.04, .93, 9)]
        for k, (a, c) in enumerate(zip(Z, Z[1:])): M.bar(f'lumiere_{k+1}_{"d" if s_ > 0 else "g"}', f'lame_{min(6, 1+int(6*(a[1]+c[1])/96))}', a, c, .8, .8, 'a_vio', up=(1, 0, 0), ext=.4, lv=4.6+1.5*(k%2))
    M.bone2('gerbe_right', 'spada', (5, 0, 0)); i0 = len(M.boxes)
    for k in range(8):                                                  # deux vagues de sable rejetees de chaque cote
        z = -20+6.4*k; g = 1-.09*abs(k-3); x = 5+.55*k; G_ = 'gerbe_right'; ec = -10-2.2*k
        M.box(f'vague_a{k+1}_right', G_, (4.4, 8*g, 7), (x+1, 3*g, z), fromE((0, ec, -24)), 'sable', 'nsewud', 4, dk=.3*(k%2)); M.box(f'vague_b{k+1}_right', G_, (3, 7*g, 7.2), (x+5, 8.4*g, z+1), fromE((0, ec, -50)), 'sable', 'nsewud', 4, lt=.5); M.box(f'vague_c{k+1}_right', G_, (1.8, 5.4*g, 6.6), (x+10.4, 11*g, z+1.6), fromE((0, ec, -82)), 'sable', 'nsewud', 4, lt=1.2); M.nappe(f'ecume{k+1}_right', G_, (x+9, 14*g, z+2), fromE((0, 90+ec, 0)), 12, 12, .52)
    M.grains('eclat_right', 'gerbe_right', r, (8, 8, -20), (19, 20, 30), 10); M.mirror(i0)
    for k in range(3): B(f'sillage_{k+1}', 'spada', (0, 0, 34+20*k))
    for k in range(9): M.box(f'butte{k+1}', f'sillage_{k//3+1}', (11-.9*k, 5.6-.5*k, 8), (r.uniform(-1, 1), 1.9-.2*k, 26+6.6*k), fromE((0, r.uniform(-14, 14), r.uniform(-9, 9))), 'sable', 'nsewu', 4, dk=.3); M.caillou(f'motte{k+1}', f'sillage_{k//3+1}', ((7.4-.5*k)*(-1)**k, 1.6, 28+6.6*k), 3.4-.2*k, 60+k, 'sable')
    for k in range(4): B(f'grains_{k+1}', 'spada', (0, 14, 18)); M.grains(f'grain{k+1}', f'grains_{k+1}', r, (-8, 3, 4), (8, 34, 26), 8); M.nappe(f'traine{k+1}', f'grains_{k+1}', ((-1)**k*3, 10+6*k, 20), fromE((0, 90, 0)), 26, 12, .5)
    return M
# ===================================================================== Sables (echelle 4) : la tornade, 24 blocs de haut
ray = lambda y: 6.4+25.6*(max(0, y)/96)**1.5
TOURS_T = (6, 6, 5, 5, 4, 4, 4, 3, 3, 3, 2, 2)
def tornade():
    M = S(); B = M.bone; r = RS(5); B('tornade', None, (0, 0, 0)); pol = lambda a, y, q: np.array([q*math.sin(math.radians(a)), y, q*math.cos(math.radians(a))])
    for k in range(12):
        y = 8*k+4; q = ray(y); lean = math.degrees(math.atan((ray(y+4)-ray(y-4))/8)); N = max(9, int(round(2*math.pi*q/(7.4+.45*k)))); L = 2*math.pi*q/N; n, v = f'noyau_{k+1}', f'voile_{k+1}'; B(n, 'tornade', (0, y, 0)); B(v, 'tornade', (0, y, 0)); a0 = r.uniform(0, 90)
        for i in range(N):
            a = a0+360/N*i; R = ry(a)@rx(lean)@rz(-15); d = r.uniform(-.8, .8); m = 'pous' if (i+k)%4 == 0 else 'sable'; M.box(f'{n}_{i+1}', n, (L*1.34, 9.8, 2.2), pol(a, y, q+d), R, m, 'nsewud', 3, dk=.9*((i*3+k)%3)/2, couche=2.6)
            if (i+k)%2 == 0: M.box(f'{n}_filet{i+1}', n, (L*1.25, 1.5+.4*(i%3), 1.3), pol(a+4, y+r.uniform(-3, 3), q+d+1.4), R, 'sable', 'nsewud', 4, lt=1.3)
        for j, (e, d) in enumerate(((1.15, .56), (1.34, .40))):
            for i in range(N-2): a = a0+20+360/(N-2)*i+13*j; M.nappe(f'{v}_{"ab"[j]}{i+1}', v, pol(a, y+r.uniform(-1.5, 1.5), q*e+1), ry(a+180)@rx(-lean)@rz(18), L*1.9, 11, d, den=3)
    for j in range(3):                                                  # rubans qui s'enroulent jusqu'en haut
        n = f'ruban_{j+1}'; B(n, 'tornade', (0, 48, 0)); Z = [pol(120*j-820*t, 2+93*t, ray(2+93*t)*1.09+.8) for t in np.linspace(0, 1, 40)]
        for k, (a, c) in enumerate(zip(Z, Z[1:])): w = 1.2+2.6*math.sin(math.pi*min(1, (k+.5)/39)); M.bar(f'{n}_{k+1}', n, a, c, w, 1.1, 'sable', up=norm(np.array([a[0]+c[0], 0, a[2]+c[2]])), ext=.7, lt=1.1+.5*(k%2))
    # ---------------------------------------------------------------- ce qu'elle emporte
    for g in range(3): B(f'debris_{g+1}', 'tornade', (0, 0, 0))
    def objet(g, a, y, e, k=1.32): return f'debris_{g}', pol(a, y, ray(y)*k+4), ry(a)@fromE(e)
    b, c, R = objet(1, 20, 62, (30, 10, 50)); q = lambda *v: c+R@np.array(v, float)      # palmier arrache
    for k in range(6): M.box(f'palmier_tronc{k+1}', b, (2.5-.16*k, 3.4, 2.5-.16*k), q(.3*k*k*.35, 3.1*k-8, 0), R@rz(-7*k), 'bois', 'nsewud', 4, lt=.5*(k%2))
    for k in range(7): a = 360/7*k; F = R@rz(-35)@ry(a); top = q(4, 9.5, 0); M.box(f'palme{k+1}_a', b, (2.2, .7, 6), top+F@np.array([0, .4, 3.2]), F@rx(-14), 'cactus', 'nsewud', 4, lt=1.2); M.box(f'palme{k+1}_b', b, (1.8, .6, 5.4), top+F@np.array([0, .2, 7.8]), F@rx(24), 'cactus', 'nsewud', 4, lt=.6)
    for i in range(3): M.box(f'coco{i+1}', b, (1.7, 1.7, 1.7), q(3.2+1.2*i, 8, (-1)**i*1.3), R@fromE((20*i, 30, 0)), 'bois', 'nsewud', 4)
    for i, (g, a, y) in enumerate(((2, 100, 40), (3, 250, 74))):         # cactus
        b, c, R = objet(g, a, y, (60, 20*i, 30)); q = lambda *v: c+R@np.array(v, float); M.box(f'cactus{i}_t', b, (3.4, 12, 3.4), c, R, 'cactus', 'nsewud', 4); M.box(f'cactus{i}_b1', b, (4, 2.4, 2.4), q(3, 1, 0), R, 'cactus', 'nsewud', 4); M.box(f'cactus{i}_b2', b, (2.4, 5, 2.4), q(5.2, 3, 0), R, 'cactus', 'nsewud', 4, lt=.4); M.box(f'cactus{i}_b3', b, (3.4, 2.2, 2.2), q(-2.8, -1.5, 0), R, 'cactus', 'nsewud', 4); M.box(f'cactus{i}_b4', b, (2.2, 4, 2.2), q(-4.4, .2, 0), R, 'cactus', 'nsewud', 4, lt=.4); M.box(f'cactus{i}_fleur', b, (1.8, 1.2, 1.8), q(0, 6.4, 0), R@ry(40), 'red', 'nsewud', 4, lt=1.5)
    b, c, R = objet(3, 60, 50, (25, 30, 15)); q = lambda *v: c+R@np.array(v, float); M.box('caisse', b, (6.4, 6.4, 6.4), c, R, 'bois', 'nsewud', 4, lt=.6)
    for i, (x, z) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))): M.box(f'caisse_m{i+1}', b, (1.3, 7, 1.3), q(3*x, 0, 3*z), R, 'bois', 'nsewud', 4, dk=.8)
    for i, y in enumerate((-3, 3)): M.box(f'caisse_h{i+1}', b, (7, 1.3, 7), q(0, y, 0), R, 'bois', 'nsewud', 4, dk=.5)
    b, c, R = objet(2, 215, 56, (70, 0, 40)); M.galette('tonneau', b, c, R, 8, 3.3, 8.4, 'bois'); [M.bague(f'tonneau_cercle{i+1}', b, c+R@np.array([0, 0, z]), R, 8, 3.7, .7, 1., 'or_b') for i, z in enumerate((-2.8, 2.8))]
    b, c, R = objet(1, 170, 30, (20, 50, 10)); M.bague('roue', b, c, R, 10, 5, 1.1, 1.3, 'bois'); [M.box(f'roue_rayon{i+1}', b, (.9, 8.4, .9), c, R@rz(60*i), 'bois', 'nsewud', 4, lt=.4) for i in range(3)]; M.galette('roue_moyeu', b, c, R, 6, 1.4, 2., 'or_b')
    b, c, R = objet(2, 330, 24, (50, 10, 70)); q = lambda *v: c+R@np.array(v, float); M.galette('colonne', b, c, R@rx(90), 8, 2.5, 9, 'gres', lt=.6); M.box('colonne_bas', b, (6.6, 1.6, 6.6), q(0, 5, 0), R, 'gres', 'nsewud', 4, lt=.8); M.box('colonne_haut', b, (5.4, 1.4, 5.4), q(0, 3.8, 0), R@ry(45), 'gres', 'nsewud', 4)
    for i in range(13): g = 1+i%3; y = 6+6.6*i; b, c, R = objet(g, 137.5*i+40, y, (0, 0, 0), 1.25+.02*(i%4)*4); M.caillou(f'roc{i+1}', b, c, 2.4+2.2*r.rand(), 90+i, ('gres', 'sable')[i%2])
    # ---------------------------------------------------------------- jupe de poussiere, et nuage qui tourne au sommet
    B('jupe', 'tornade', (0, 2, 0)); B('chapeau_1', 'tornade', (0, 97, 0)); B('chapeau_2', 'tornade', (0, 99, 0))
    for i in range(13): a = 360/13*i; M.nappe(f'jupe_a{i+1}', 'jupe', pol(a, 4.6, 12), ry(a+180)@rx(-38), 9, 11, .55); M.box(f'jupe_b{i+1}', 'jupe', (4.6+(i%3), 6.4-1.5*(i%3), 2.2), pol(a+12, 2.6, 9.4+1.5*(i%3)), ry(a+18)@rx(40+9*(i%3))@rz(-14), 'sable', 'nsewu', 4, dk=.3); M.caillou(f'jupe_c{i+1}', 'jupe', pol(a+4, 1.2+3*(i%2), 13.5+2.5*(i%3)), 2.6-.5*(i%3), 400+i, 'sable')
    for i in range(18): a = 20*i; M.box(f'nue_a{i+1}', 'chapeau_1', (17, 9-2*(i%2), 13), pol(a, 96+2.4*(i%3), 32), ry(a)@rx(14)@rz(-9), 'pous', 'nsewud', 2, dk=.9+.5*(i%2), couche=2.6); M.nappe(f'nue_v{i+1}', 'chapeau_1', pol(a+9, 98, 43), ry(a+180)@rx(66), 19, 20, .5, den=2)
    for i in range(12): a = 30*i; M.box(f'nue_b{i+1}', 'chapeau_2', (15, 8, 12), pol(a, 102+1.6*(i%2), 21), ry(a)@rx(10)@rz(-7), 'pous', 'nsewud', 2, dk=1.3-.6*(i%2), couche=2.6)
    for i in range(4): M.box(f'nue_c{i+1}', 'chapeau_2', (25-4*i, 6, 25-4*i), (0, 102+2.4*i, 0), ry(20+25*i), 'pous', 'nsewud', 2, dk=1.2-.35*i, couche=2.6)
    return M
# ===================================================================== Desert Girasole (echelle 4) : un tournesol de sables mouvants
def gouffre():
    M = S(); B = M.bone; r = RS(7); B('gouffre', None, (0, 0, 0)); pol = lambda a, y, q: np.array([q*math.sin(math.radians(a)), y, q*math.cos(math.radians(a))]); B('margelle', 'gouffre', (0, 1, 0))
    for i in range(18): a = 20*i; M.box(f'bord{i+1}', 'margelle', (6.8, 3.+.7*(i%3), 3.6), pol(a, 1.3, 18.2), ry(a)@fromE((-10, r.uniform(-8, 8), r.uniform(-4, 4))), 'gres', 'nsewu', 4, lt=.3*(i%2)); i%3 == 0 and M.caillou(f'bloc{i+1}', 'margelle', pol(a+8, 2.6, 18.8), 3.6, 200+i)
    for i in range(16):                                                 # petales : huit grands, huit petits
        a = 22.5*i; big = i%2 == 0; n = f'petale_{i+1}'; o = pol(a, 1.6 if big else 1., 17); R = ry(a); B(n, 'gouffre', o, R); q = lambda m, w, h, z0, z1, y, e=0, mat='sable', **p: M.box(f'{n}_{m}', n, (w, h, z1-z0), o+R@np.array([0, y, (z0+z1)/2]), R@rx(e), mat, 'nsewud', 4, **p); k = 1. if big else .74
        q('a', 6.4*k, 1.5, 0, 4.2*k, .4, -9, dk=.2); q('b', 7.2*k, 1.4, 3.8*k, 7.6*k, 1., -5); q('c', 5.4*k, 1.3, 7.2*k, 10.*k, 1.1, 5, lt=.4); q('d', 3.*k, 1.2, 9.6*k, 12.*k, .7, 14, lt=.8); q('e', 1.2, 1.1, 11.6*k, 13.2*k, .3, 18, lt=1.6); q('nervure', 1.1, 1.2, .6, 10.4*k, 1.7, -1, lt=1.4); big and q('or', .5, .4, 1.4, 9.6*k, 2.4, -1, 'a_vio', lv=5.4)
    for k, (q, y, N) in enumerate(((15., 2.1, 15), (11.6, 1.6, 12), (8.3, 1.05, 10), (5.4, .55, 8))):
        n = f'tour_{k+1}'; B(n, 'gouffre', (0, y, 0)); L = 2*math.pi*q/N
        for i in range(N): a = 360/N*i+9*k; M.box(f'{n}_{i+1}', n, (L*1.3, 1.5, 4.2), pol(a, y-.2, q), ry(a+13)@rx(13), 'sable' if i%3 else 'pous', 'nsewud', 4, dk=.35*k+.3*(i%2), couche=1.2); i%2 == 0 and M.box(f'{n}_vague{i+1}', n, (L*1.1, 1., 1.2), pol(a+5, y+.75, q+.6), ry(a+20)@rx(13), 'sable', 'nsewud', 4, lt=1.3)
        for i in range(3): a = 120*i+31*k; M.box(f'{n}_or{i+1}', n, (L*.9, .4, .5), pol(a, y+.75, q-1.2), ry(a+16)@rx(13), 'a_vio', 'nsewu', 4, lv=5)
    B('gueule', 'gouffre', (0, .4, 0)); M.galette('fond', 'gueule', (0, .15, 0), rx(-90), 8, 4.6, .3, 'void')
    for i in range(9): a = 40*i; M.pic(f'croc{i+1}', 'gueule', pol(a, .1, 4.5), ry(a)@rx(-24), 1.9, 3.8+.9*(i%2), 's_spk', 'sable')
    B('souffle', 'gouffre', (0, 4, 0))
    for i in range(12): a = 30*i; M.nappe(f'souffle{i+1}', 'souffle', pol(a, 3.6+1.6*(i%2), 6+4.2*(i%3)), ry(a+190)@rx(-18), 8, 8.5, .42)
    for i in range(8):
        n = f'epave_{i+1}'; B(n, 'gouffre', (0, 1.6, 0)); t = i%4; F = fromE(r.uniform(-40, 40, 3)); c = np.array([0, 1.6, 0])
        if t == 0: M.caillou(n+'_r', n, c, 3.6, 230+i)
        elif t == 1: M.box(n+'_c', n, (1.8, 6, 1.8), c, F, 'cactus', 'nsewud', 4); M.box(n+'_d', n, (4, 1.4, 1.4), c+F@np.array([1.4, 1, 0]), F, 'cactus', 'nsewud', 4, lt=.5)
        elif t == 2: M.box(n+'_os', n, (1., 5.4, 1.), c, F, 'os', 'nsewud', 4, lt=.6); [M.box(f'{n}_bout{j}', n, (1.9, 1.3, 1.5), c+F@np.array([0, 2.7*j, 0]), F, 'os', 'nsewud', 4, lt=1.) for j in (-1, 1)]
        else: M.box(n+'_planche', n, (2., .8, 6.4), c, F, 'bois', 'nsewud', 4, lt=.5); M.box(n+'_planche2', n, (5, .8, 1.5), c+F@np.array([0, .5, 1]), F@ry(12), 'bois', 'nsewud', 4)
    return M
# ===================================================================== Desert Grande Espada (echelle 2) : une gueule de crocodile crache une lame de 16 blocs
def epee():
    M = S(); B = M.bone; r = RS(9); c, q = M.c, M.r; I3 = np.eye(3); B('epee', None, (0, 0, 0)); B('garde', 'epee', (0, 0, 0)); B('haut', 'garde', (0, 2, 1)); B('bas', 'garde', (0, -2, 1)); G_ = 'garde'
    # poignee : cuir, anneaux d'or, crochet
    M.disc('manche', G_, 8, 2.3, 4, 18, 'leather', lt=.4); [M.disc(f'manche_or{i+1}', G_, 8, 2.9, z, z+1.3, 'or_') for i, z in enumerate((5.4, 10.4, 15.4))]; M.galette('pommeau', G_, (0, 0, 19.4), I3, 8, 3.4, 3., 'or_', lt=.3); M.hexa('pommeau_vis', G_, (0, 0, 20.8), I3, 1.5, 1., 'or_', 'or_s'); M.effile('crochet', G_, [(0, -2.6, 19), (0, -6.4, 20.4), (0, -11.4, 19), (0, -14, 14.6), (0, -12.6, 10.2)], 1.6, .3, 'or_', 1.4)
    # tete de crocodile en gres
    i0 = len(M.boxes); q('crane_right', G_, (0, 6.6), (-5.4, 5.6), (-7, 4.6), 'gres'); q('nuque_right', G_, (0, 5), (-4, 4.4), (4, 6.4), 'gres', dk=.5); c('joue_right', G_, (6.8, -.6, -2.6), (2, 7.4, 8), 'gres', e=(0, 5, 4), lt=.3); c('machoire_muscle_right', G_, (6.4, -3.6, 1.4), (2.4, 5, 5), 'gres', dk=.4)
    H, J = 'haut', 'bas'; q('museau_right', H, (0, 5.4), (3.4, 7.2), (-26, -5), 'gres', lt=.1); q('museau_plat_right', H, (0, 6), (3., 4.8), (-27, -4), 'gres', dk=.4); c('chanfrein_right', H, (2., 7.8, -14), (3.2, 1.6, 17), 'gres', e=(2, 0, -8), lt=.7); c('bout_right', H, (2.6, 6.4, -27), (5.2, 4.6, 3.4), 'gres', lt=.3); c('narine_right', H, (2.4, 9., -26.2), (2.6, 1.8, 3), 'gres', lt=.8); c('narine_trou_right', H, (2.4, 9.3, -27.7), (1.2, .8, .3), 'void')
    c('orbite_right', H, (4.2, 8.6, -3.4), (4.4, 4.2, 5.6), 'gres', e=(0, 0, -8), lt=.4); c('oeil_right', H, (6.4, 8.8, -4.2), (.8, 1.7, 2.8), 'a_eye', e=(0, 0, -8)); c('sourcil_right', H, (5.4, 10.8, -4), (3.2, 1.4, 6.4), 'gres', e=(8, 0, -14), lt=1.); q('gorge_right', J, (0, 5), (-7., -3.6), (-24, -4), 'gres', dk=.3); q('gorge_plat_right', J, (0, 5.6), (-5, -3.2), (-25, -4), 'gres'); c('menton_right', J, (2.4, -5.4, -25), (4.8, 3, 3), 'gres', lt=.4)
    for k in range(7): z = -7.6-2.8*k; h = (3.2, 2.4, 4.4, 2.8, 3.4, 4.6, 3.)[k]; M.pic(f'dent_h{k+1}_right', H, (5.2, 3.3, z), rx(180)@rz(6), 1.5, h, 's_spk', 'sable'); k < 6 and M.pic(f'dent_b{k+1}_right', J, (4.8, -3.5, z-1.4), rz(-6), 1.4, h*.8, 's_spk', 'sable')
    for k in range(4): M.pic(f'ecaille{k+1}_right', G_, (3.4, 5.6+.2*k, 3.4-2.6*k), rx(24)@rz(-14), 2.4, 3.4, 'g_spk', 'gres')
    for k in range(4): q(f'ride{k+1}_right', H, (0, 5.7), (6.9, 7.7), (-9.6-4*k, -8.2-4*k), 'gres', lt=.9)
    M.mirror(i0)
    # la lame : dix troncons de sable stratifie, un dos de gres, un fil clair, une rainure de lumiere
    HB = (6., 6.4, 11, 15, 15.4, 15, 15.4, 15, 14, 12)
    for i, h in enumerate(HB):
        n = f'seg_{i+1}'; z0 = -8-11*i; z1 = z0-11.3; zc = (z0+z1)/2; B(n, 'epee', (0, 0, zc)); q(n+'_ame', n, (-1.9, 1.9), (-h*.30, h*.34), (z1, z0), 'sable', dk=.3*(i%2)); q(n+'_dos', n, (-2.5, 2.5), (h*.32, h*.5+r.uniform(0, .8)), (z1+r.uniform(0, 1), z0), 'gres', lt=.3); q(n+'_biseau', n, (-1.3, 1.3), (-h*.42, -h*.26), (z1, z0), 'sable', lt=.9); q(n+'_fil', n, (-.5, .5), (-h*.5-r.uniform(0, .6), -h*.4), (z1, z0), 'sable', lt=2.)
        if i > 1:
            q(n+'_cadre_h', n, (-2.3, 2.3), (h*.17, h*.25), (z1+.4, z0-.4), 'gres', lt=.6); q(n+'_cadre_b', n, (-2.3, 2.3), (-h*.13, -h*.05), (z1+.4, z0-.4), 'gres'); q(n+'_rune', n, (-2.05, 2.05), (0, h*.12), (z1+2, z0-2), 'a_strip')
            for s_ in (1, -1): c(f'{n}_vague{s_}', n, (2.05*s_, -h*.20, zc+2.4*s_), (1., 1.3, 7.4), 'sable', e=(16, 0, 0), lt=1.2)
            M.pic(n+'_pic', n, (0, h*.48, zc+r.uniform(-2, 2)), rx(20), 3.6, 4.4+1.2*(i%2), 'g_spk', 'gres')
    B('pointe', 'epee', (0, 0, -121))
    for k, (h, l, y) in enumerate(((9.4, 5.4, -.2), (6.4, 5., -.9), (3.4, 4.4, -1.9), (1.4, 3.4, -2.8))): z = -118-4.7*k; q(f'pointe{k+1}', 'pointe', (-1.7+.3*k, 1.7-.3*k), (y-h/2, y+h/2), (z-l, z), 'sable', lt=.4*k); q(f'pointe_fil{k+1}', 'pointe', (-.5, .5), (y-h/2-1.1, y-h/2+.6), (z-l, z), 'sable', lt=2.)
    M.eclair('arc_lame', 'epee', [(3.2*(-1)**k, r.uniform(-3, 5), -26-9*k) for k in range(10)], .5, lv=5.6)
    # le sable jaillit de part et d'autre a l'impact (sol : 5,6 sous la poignee)
    for k in range(7):
        n = f'gerbe_{k+1}'; z = -14-17*k; B(n, None, (0, -5.6, z)); y0 = -5.6
        for s_ in (1, -1):
            c(f'{n}_a{s_}', n, (3.8*s_, y0+4, z), (3, 9, 14), 'sable', e=(0, 0, -18*s_), dk=.2); c(f'{n}_b{s_}', n, (7.4*s_, y0+9.4, z+1), (2.2, 8, 12), 'sable', e=(0, 0, -34*s_), lt=.6); M.nappe(f'{n}_c{s_}', n, (10.4*s_, y0+14, z), fromE((0, 90, 0))@rz(0)@rx(0), 17, 13, .55); M.caillou(f'{n}_d{s_}', n, (10*s_, y0+13, z-3), 3.4, 300+10*k+s_)
        M.grains(f'{n}_g', n, r, (-13, y0+6, z-8), (13, y0+21, z+8), 7, (.8, 2.2))
    return M
# ===================================================================== Ground Death (echelle 1) : une main de sable boit l'eau de sa victime (origine : l'epaule droite)
PB = 58.
def main():
    M = S(); B = M.bone; r = RS(13); c = M.c; B('membre', None, (0, 0, 0))
    for k in range(5):
        n = f'bras_{k+1}'; z = -4-12*k; B(n, 'membre', (0, 0, z)); q = 4.2+.25*k
        for i in range(8): a = 45*i+20*k; M.box(f'{n}_{i+1}', n, (2*q*math.tan(math.pi/8)*1.2, 2.3, 13.2), (0, 0, z)+rz(a)@np.array([0, q-1.1, 0]), rz(a)@ry(12)@rx(3), 'sable', 'nsewud', 4, dk=.5*(i%2), couche=1.6); i%2 == 0 and M.box(f'{n}_corde{i+1}', n, (1.2, 1.1, 14), (0, 0, z)+rz(a+20)@np.array([0, q+.4, 0]), rz(a+20)@ry(26), 'sable', 'nsewud', 4, lt=1.2)
        for i in range(4): a = 90*i+45*k; M.box(f'{n}_voile{i+1}', n, (9, 0, 15), (0, 0, z)+rz(a)@np.array([0, q+2.4, 0]), rz(a)@ry(24), 'vent_s', 'u', 4, d=.5)
    H = 'main'; B(H, 'membre', (0, 0, -PB)); z = -PB
    for i in range(8): a = 45*i; M.box(f'poignet{i+1}', H, (4.8, 2.6, 6), (0, 0, z-1)+rz(a)@np.array([0, 4.6, 0]), rz(a)@rx(-6), 'gres', 'nsewud', 4, lt=.3*(i%2))
    c('paume', H, (0, 0, z-11), (15, 5.4, 15), 'sable'); c('paume_dos', H, (0, 2.8, z-11.4), (13.4, 2, 13.4), 'sable', lt=.5); c('paume_bas', H, (0, -2.7, z-11), (13.6, 1.6, 13), 'sable', dk=.8); c('paume_cote', H, (7.4, 0, z-10.4), (2, 4.4, 12), 'sable', dk=.2); c('talon', H, (0, -.4, z-4.4), (12, 5.8, 4), 'sable', dk=.3)
    a = c('sceau', H, (0, 4., z-11), (6.4, .8, 6.4), 'gres', e=(0, 45, 0), lt=.3); M.bague('sceau_or', H, (0, 4.5, z-11), rx(-90), 8, 2.5, .6, .4, 'a_vio', lv=5.6); M.eclair('sceau_trait', H, [(-1.4, 4.7, z-9.6), (.6, 4.7, z-10.6), (-.6, 4.7, z-11.4), (1.4, 4.7, z-12.4)], .6, bone=False)
    for j, x in enumerate((-5.7, -1.9, 1.9, 5.7)):
        L = ((7., 5.6, 4.6), (7.8, 6.2, 5.), (7.4, 5.8, 4.8), (6., 4.8, 4.2))[j]; w = (3.5, 3.6, 3.5, 3.1)[j]; z0 = z-18; p = H; c(f'jointure{j+1}', H, (x, 1.4, z0-.2), (w+.5, 4.4, 3.4), 'gres', lt=.4)
        for k, l in enumerate(L):
            n = f'doigt_{j+1}{"abc"[k]}'; B(n, p, (x, 0, z0)); wk = w-.35*k; c(n+'_os', n, (x, 0, z0-l/2), (wk, wk*.95, l+.7), 'sable', dk=.3*(k%2), lt=.2*k); c(n+'_dessus', n, (x, wk*.46, z0-l/2), (wk*.7, .9, l*.8), 'sable', lt=1.1); k < 2 and c(n+'_noeud', n, (x, .3, z0-l), (wk+.3, wk+.2, 1.9), 'gres', lt=.2)
            if k == 2: M.pic(n+'_ongle', n, (x, .5, z0-l+.2), rx(-90)@rz(0), 2.2, 3.4, 's_spk', 'sable', 0)
            z0 -= l; p = n
    F = ry(38); o = np.array([-6.8, -.6, z-6.4]); p = H
    for k, l in enumerate((7.4, 5.6)):
        n = f'pouce_{"ab"[k]}'; B(n, p, o, F); M.box(n+'_os', n, (3.9-.4*k, 3.8-.3*k, l+.8), o+F@np.array([0, 0, -l/2]), F, 'sable', 'nsewud', 4, dk=.2*k); M.box(n+'_dessus', n, (2.6, .9, l*.8), o+F@np.array([0, 1.8, -l/2]), F, 'sable', 'nsewud', 4, lt=1.); o = o+F@np.array([0, 0, -l]); p = n
        if k == 1: M.pic(n+'_ongle', n, o+[0, .4, 0], F@rx(-90), 2.2, 3.2, 's_spk', 'sable', 0)
    for k in range(14): n = f'goutte_{k+1}'; B(n, 'membre', (0, 0, z-16)); t = r.uniform(1.3, 2.6); M.box(n+'_a', n, (t, t, t*1.5), (0, 0, z-16), fromE(r.uniform(-50, 50, 3)), 'eau', 'nsewud', 4, lv=4.6+2*r.rand()); M.box(n+'_b', n, (t*.6, t*.6, t*.7), (0, 0, z-16+t*1.4), fromE(r.uniform(-50, 50, 3)), 'eau', 'nsewud', 4, lv=6.8)
    for k in range(3): B(f'chute_{k+1}', 'membre', (0, -4, -20*k-10)); M.grains(f'chute{k+1}', f'chute_{k+1}', r, (-5, -10, -20*k-22), (5, 2, -20*k+2), 10, (.6, 1.6))
    return M
# ===================================================================== gestes
W2 = lambda t, L: pi2*t/L
def spada_surgit(t):
    g = G(t)
    for k in range(6): a = .018*k; g.bouge(f'lame_{k+1}', 0, -52*(1-snap(min(1, max(0, (t-a)/.18)))), 5*(1-sm(a, a+.2, t)))
    for d, s_ in D2: g.taille(f'gerbe_{d}', sm(.04, .2, t)); g.tourne(f'gerbe_{d}', 0, 0, 30*s_*(1-sm(.04, .26, t)))
    for k in range(3): g.taille(f'sillage_{k+1}', sm(.1+.05*k, .24+.03*k, t))
    for k in range(4): g.taille(f'grains_{k+1}', .02)
    return g.fin()
def spada_file(t):
    g = G(t); w = W2(t, .5)
    for k in range(6): g.bouge(f'lame_{k+1}', 1.1*sin(w+1.1*k)*(k+1)/6, 0, 1.3*cos(w+.9*k)); g.tourne(f'lame_{k+1}', 0, 1.6*sin(w+k), 0)
    for d, s_ in D2: z = 1+.13*sin(2*w+s_); g.taille(f'gerbe_{d}', 1+.06*sin(w), z, 1); g.tourne(f'gerbe_{d}', 0, 0, 5*s_*sin(w+1))
    for k in range(3): g.bouge(f'sillage_{k+1}', 0, .7*sin(w-1.4*k), 0)
    for k in range(4): u = (t/.5+k/4)%1; g.bouge(f'grains_{k+1}', 0, 7*sin(math.pi*u)-4*u, 30*u); g.taille(f'grains_{k+1}', sin(math.pi*u)**.6 if 0 < u < 1 else .02)
    return g.fin()
def spada_tombe(t):
    g = G(t)
    for k in range(6): u = sm(.04*(5-k)*.5, .2+.03*(5-k), t); g.bouge(f'lame_{k+1}', (4+2*k)*(-1)**k*u, -(48*(k+.5)/6+3)*u*u, -7*u); g.tourne(f'lame_{k+1}', -14*u, 30*(-1)**k*u, 22*(-1)**k*u); g.taille(f'lame_{k+1}', 1-sm(.14, .3, t))
    for d, s_ in D2: g.taille(f'gerbe_{d}', 1+.3*sm(0, .15, t), 1-.9*sm(.03, .26, t), 1); g.taille(f'gerbe_{d}', 1-sm(.2, .3, t))
    for k in range(3): g.taille(f'sillage_{k+1}', 1, 1-.95*sm(.1, .3, t), 1)
    for k in range(4): u = min(1, t/.3+.1*k); g.bouge(f'grains_{k+1}', 0, 14*sin(math.pi*u*.8), 10*u); g.taille(f'grains_{k+1}', max(.02, 1.4*(1-u)))
    return g.fin()
def tornade_tourne(t):
    g = G(t); w = W2(t, 2)
    for k, n in enumerate(TOURS_T): x, z = .22*k*sin(w+.55*k), .22*k*cos(w+.4*k); [(g.tourne(f'{m}_{k+1}', 0, -360*q*t/2, 0), g.bouge(f'{m}_{k+1}', x, 0, z)) for m, q in (('noyau', n), ('voile', n+1))]
    for j in range(3): g.tourne(f'ruban_{j+1}', 0, -360*3*t/2, 0); g.bouge(f'ruban_{j+1}', .8*sin(w), 0, .8*cos(w))
    for i, n in enumerate((2, 3, 2)): g.tourne(f'debris_{i+1}', 0, -360*n*t/2, 0); g.bouge(f'debris_{i+1}', 0, 3*sin(w+2*i), 0)
    g.tourne('jupe', 0, -360*3*t/2, 0); g.taille('jupe', 1+.07*sin(2*w), 1+.16*sin(3*w), 1+.07*sin(2*w)); g.tourne('chapeau_1', 0, -360*t/2, 0); g.tourne('chapeau_2', 0, -720*t/2, 0); g.bouge('chapeau_1', 2.4*sin(w+5), 0, 2.4*cos(w+4)); g.bouge('chapeau_2', 2.4*sin(w+5), .8*sin(2*w), 2.4*cos(w+4)); return g.fin()
def epaves(g, t, u0=0.):
    for i in range(8): u = (t/2+i/8+u0)%1; a = math.radians(45*i*3+560*u); q = 16.5*(1-u)**.8+1; g.bouge(f'epave_{i+1}', q*sin(a), 1.2-3.4*u, q*cos(a)); g.tourne(f'epave_{i+1}', 200*u, -300*u, 90*u); g.taille(f'epave_{i+1}', min(1, 9*u)*min(1, 5*(1-u)))
def gouffre_tourne(t):
    g = G(t); w = W2(t, 2)
    for i in range(16): g.tourne(f'petale_{i+1}', 3.4*sin(w*2-.785*i), 0, 0)
    for k in range(4): g.tourne(f'tour_{k+1}', 0, -360*(k+1)*t/2, 0); g.bouge(f'tour_{k+1}', 0, .18*sin(2*w+k), 0)
    g.tourne('gueule', 0, -360*2*t/2, 0); g.taille('gueule', 1, 1+.16*sin(3*w), 1); g.tourne('souffle', 0, -360*2*t/2, 0); g.taille('souffle', 1, 1+.2*sin(2*w), 1); epaves(g, t); return g.fin()
def gouffre_ouvre(t):
    g = G(t); u = sm(0, .3, t); g.taille('margelle', u, .1+.9*sm(.05, .3, t), u); g.tourne('margelle', 0, 60*(1-u), 0)
    for i in range(16): a = .10+.012*((i*5)%16); q = snap(min(1, max(0, (t-a)/.32))); g.tourne(f'petale_{i+1}', -118*(1-q), 0, 0); g.taille(f'petale_{i+1}', max(.02, q))
    for k in range(4): v = sm(.06+.05*k, .3+.05*k, t); g.taille(f'tour_{k+1}', v); g.tourne(f'tour_{k+1}', 0, -300*(1-v)*1, 0)
    v = sm(.3, .56, t); g.taille('gueule', v); g.taille('souffle', v); [g.taille(f'epave_{i+1}', .02) for i in range(8)]; return g.fin()
def gouffre_ferme(t):
    g = G(t)
    for i in range(16): a = .01*((i*7)%16); q = sm(a, a+.3, t); g.tourne(f'petale_{i+1}', -150*q, 0, 0); g.taille(f'petale_{i+1}', 1-sm(.32, .58, t))
    for k in range(4): v = 1-sm(.05*(3-k), .3+.06*(3-k), t); g.taille(f'tour_{k+1}', v); g.tourne(f'tour_{k+1}', 0, -400*(1-v), 0)
    v = 1-sm(0, .25, t); g.taille('gueule', v); g.taille('souffle', v); v = 1-sm(.36, .6, t); g.taille('margelle', v, v*v, v); [g.taille(f'epave_{i+1}', .02) for i in range(8)]; return g.fin()
def epee_abat(t):
    """levee a 0,3 s, impact a 0,5 s (tick 10)"""
    g = G(t); g.tourne('epee', float(kf([(0, 26), (.30, 104), (.37, 108), (.5, 0, hit), (.56, 4), (.62, 0), (1.1, 0)], t)), 0, 0); im = math.exp(-(t-.5)/.07) if t >= .5 else 0.; g.bouge('epee', 0, 1.2*im*sin(90*t), 0); g.taille('garde', sm(0, .1, t)); g.bouge('garde', 0, -16*(1-sm(0, .12, t)), 0)
    o = float(kf([(0, 0), (.1, 20), (.3, 8), (.36, 14), (.5, 3, hit), (.8, 3), (.95, 16)], t)); g.tourne('haut', o, 0, 0); g.tourne('bas', -o*.8, 0, 0)
    for i in range(10): a = .05+.017*i; q = snap(min(1, max(0, (t-a)/.13))); g.bouge(f'seg_{i+1}', 0, 0, (11*i+6)*(1-q)*.8); g.taille(f'seg_{i+1}', .25+.75*q if t > a else .02)
    q = snap(min(1, max(0, (t-.22)/.13))); g.bouge('pointe', 0, 0, 90*(1-q)); g.taille('pointe', q); g.taille('arc_lame', flick(t*2, 3, .7) if .2 < t < .75 else .02)
    for k in range(7): u = (t-.5-.012*k)/(.34+.02*k); h = sin(math.pi*min(1, u)**.7) if 0 < u < 1 else 0; g.taille(f'gerbe_{k+1}', max(.02, min(1, .5+h)), max(.02, 1.25*h), 1 if h else .02)
    R = np.random.RandomState(4); b = sm(.76, 1.08, t)
    for n in [f'seg_{i+1}' for i in range(10)]+['pointe']: v = R.uniform(-1, 1, 3); g.bouge(n, *(v*[5, 0, 4]*b+[0, -7*b*b, 0])); g.tourne(n, *(v*50*b)); g.taille(n, 1-sm(.84, 1.1, t))
    g.taille('garde', 1-sm(.9, 1.1, t)); return g.fin()
def main_saisit(t):
    """elle attrape a 0,2 s (tick 4), puis l'eau remonte le bras"""
    g = G(t); k = float(kf([(0, 0), (.17, 1.04, quick), (.24, 1), (1.3, 1)], t)); g.bouge('main', 0, 0, (PB-6)*(1-k)); tr = math.exp(-(t-.2)/.1) if t > .2 else 0; sq = .5+.5*sin(26*t) if .28 < t < .95 else 0; g.tourne('main', -4*sq+6*tr*sin(70*t), 0, 5*sin(9*t))
    for i in range(5): z = 4+12*i; g.bouge(f'bras_{i+1}', .7*sin(8*t+i), .7*cos(7*t+i), z*(1-min(1, k))); g.tourne(f'bras_{i+1}', 0, 0, (-1)**i*(150+40*i)*t); g.taille(f'bras_{i+1}', *((1+.10*sq,)*2), .3+.7*min(1, k)); g.taille(f'bras_{i+1}', sm(.01*i, .05+.02*i, t)*(1-sm(1.02+.03*(4-i), 1.2+.02*(4-i), t)))
    f = float(kf([(0, .3), (.16, -.4), (.24, 1, hit), (.95, 1), (1.05, .4)], t))+.10*sq
    for j in range(4): e = (j-1.5)*7*(1-min(1, max(0, f))); [g.tourne(f'doigt_{j+1}{c}', -v*f, -e if c == 'a' else 0, 0) for c, v in zip('abc', (44+3*j, 58, 46))]
    g.tourne('pouce_a', -26*f, -44*f, 0); g.tourne('pouce_b', 0, -40*f, 0)
    for i in range(14): u = ((t-.26)*1.9+i/14)%1 if .26 < t < 1.02 else 0; a = 7*u+i*2.4; q = 8.5*sin(math.pi*u)**.6 if u else 0; g.bouge(f'goutte_{i+1}', q*cos(a), q*sin(a), (PB+12)*u); g.tourne(f'goutte_{i+1}', 300*u, 200*u, 0); g.taille(f'goutte_{i+1}', max(.02, min(1, 6*u)*min(1, 5*(1-u))*sm(.26, .34, t)*(1-sm(.94, 1.02, t))))
    for i in range(3): u = (t*2.4+i/3)%1; g.bouge(f'chute_{i+1}', 0, -16*u*u-2, 0); g.taille(f'chute_{i+1}', max(.02, (1-u)*sm(.1, .2, t)*(1-sm(1.1, 1.3, t))))
    b = sm(1.0, 1.3, t); g.bouge('main', 0, -14*b*b, 0); g.tourne('main', -20*b, 0, 16*b); g.taille('main', 1-sm(1.08, 1.3, t)); return g.fin()
MODELES = dict(sand_spada=(spada, 512, lambda: dict(surgit=anime(.3, False, spada_surgit, 40), file=anime(.5, True, spada_file, 32), tombe=anime(.3, False, spada_tombe, 40))),
    sand_tornado=(tornade, 1024, lambda: dict(tourne=anime(2., True, tornade_tourne, 24))), sand_pit=(gouffre, 512, lambda: dict(ouvre=anime(.6, False, gouffre_ouvre, 40), tourne=anime(2., True, gouffre_tourne, 24), ferme=anime(.6, False, gouffre_ferme, 40))),
    sand_sword=(epee, 1024, lambda: dict(abat=anime(1.1, False, epee_abat, 40))), sand_hand=(main, 512, lambda: dict(saisit=anime(1.3, False, main_saisit, 40))))
