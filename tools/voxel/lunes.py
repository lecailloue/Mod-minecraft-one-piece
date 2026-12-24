"""Le fruit de la Lune : le croissant lance, les petites lames, l'epee geante, la dechirure du ciel, la lune qui tombe et son cratere, la lune rouge et son sceau. Argent bleute, or pale ; rouge sang pour la derniere."""
from formes import *
LUN = hx('1a2250 3440922 5e76cc 94b0f2 c6d8ff ecf2ff ffffff'.replace('3440922', '344092')); ARG = hx('3c3c4c 66667a 9492a0 bcb8b8 dcd6c8 f4eedc ffffff'); ORL = hx('4a300c 8a5e18 cc9a30 f4cc60 ffe9a4 fff7da ffffff'); VIL = hx('120828 26154a 442c78 6a4aac 9c7ce0 ccb4fa ffffff'); SAN = hx('180204 3c0510 760e1c b41e2a ea4440 ff8468 ffd0b4'); VID = hx('02020a 080618 140e34 2a1c5e 5a48a8 a8a0f0 ffffff')
Y.update(u_corps=(LUN, 1, 'mat'), u_fil=(LUN, 1, 'vif'), u_voile=(LUN, .46, 'filet'), u_plan=(LUN, .56, 'plan'), u_lueur=(LUN, .85, 'lueur'), u_coque=(LUN, .22, 'coque'), u_cercle=(LUN, .85, 'cercle2'), u_sceau=(LUN, .92, 'sceau'), u_rayon=(LUN, .34, 'rayon'), u_verre=(LUN, .40, 'nacre'), u_trait=(LUN, .8, 'trait'), u_vide=(VID, 1, 'etoiles'), u_lune=(ARG, 1, 'lune'), u_roche=(ARG, 1, 'mat'), u_or=(ORL, 1, 'or'), u_orl=(ORL, .85, 'lueur'), u_orp=(ORL, .56, 'plan'), u_orf=(ORL, .56, 'filet'), u_manche=(VIL, 1, 'mat'), u_gemme=(VIL, 1, 'vif'),
         u_slune=(SAN, 1, 'lune'), u_scorps=(SAN, 1, 'mat'), u_sfil=(SAN, 1, 'vif'), u_svoile=(SAN, .50, 'filet'), u_splan=(SAN, .60, 'plan'), u_slueur=(SAN, .85, 'lueur'), u_ssceau=(SAN, .92, 'sceau'), u_srayon=(SAN, .42, 'rayon'), u_sgoutte=(SAN, 1, 'vif'), u_scercle=(SAN, .85, 'cercle2'))
range_('u_', ('u_roche', 'u_manche'))
def croissant():
    """le croissant lance (le ventre vers -Z, 92 de large) : une lame de lune epaisse, des crateres, son voile, trois echos, des etoiles"""
    M = N(); B = M.bone; r = RS(3); B('lame', None, (0, 0, 0)); k = len(M.boxes); M.croissant('lame', 'lame', 40, 5.4, 15, 'u_corps', 'u_fil', None, 158., (0, 0, 24), pas=6., den=3)
    for b in M.boxes[k:]: b.p['gl'] = 1
    M.croissant('lame2', 'lame', 40, 2.6, 19, 'u_corps', 'u_fil', None, 140., (0, 0, 24), pas=7., den=3); a_ = np.linspace(-72, 72, 13); M.filet('voile_h', 'lame', [tuple(V(0, 0, 24)+pol(a, 0, 41)) for a in a_], [.4, 14, 22, 27, 22, 14, .4], (.02, 1, .02), 'u_voile', 7., 2, croix=False); M.filet('voile_v', 'lame', [tuple(V(0, 0, 24)+pol(a, 0, 43)) for a in a_], [.4, 8, 13, 16, 13, 8, .4], lambda m: V(m[0], .01, m[2]-24), 'u_voile', 7., 2, croix=False)
    for i in range(7): a = -54+18*i; t = 2.2+1.6*((i*3)%4)/3; c = V(0, 2.7, 24)+pol(a, 0, 37+2*((-1)**i)); [M.box(f'cratere_{i}_{j}', 'lame', (t, .5, t), c, ry(45*j+a), 'u_corps', 'nsewu', 4, b=.42, gl=1) for j in range(2)]
    for j in range(3): o = f'echo_{j+1}'; B(o, None, (0, 0, 0)); q = 1-.08*j; M.filet(o, o, [tuple(V(0, 0, 34+11*j)+pol(a, 0, 41*q)) for a in a_], [.3, 7, 11, 13, 11, 7, .3], (.02, 1, .02), 'u_voile', 8., 2, croix=False, noyau=0, t=-.4*j)
    for i in range(12): c = (r.uniform(-38, 38), r.uniform(-4, 5), r.uniform(4, 50)); o = f'etoile_{i+1}'; B(o, None, c); M.etincelle(o, o, c, r.uniform(6, 13), 'u_lueur' if i%3 else 'u_orl', 2)
    B('halo', None, (0, 0, 0)); M.box('halo', 'halo', (104, 50, 0), (0, 0, 10), I3, 'u_lueur', 'n', 1, dur=2., t=-.8); return M
def lames():
    """les petites lames (16 de large), blanche et rouge ; un troncon du trait de lune (16 vers -Z), son depart et son anneau"""
    M = N(); B = M.bone
    for o, c, f, v, l in (('mini', 'u_corps', 'u_fil', 'u_voile', 'u_lueur'), ('mini_r', 'u_scorps', 'u_sfil', 'u_svoile', 'u_slueur')):
        B(o, None, (0, 0, 0)); k = len(M.boxes); M.croissant(o, o, 8, 1.8, 4.6, c, f, None, 160., (0, 0, 4.6), pas=2.6, den=4)
        for b in M.boxes[k:]: b.p['gl'] = 1
        a_ = np.linspace(-74, 74, 9); M.filet(o+'_v', o, [tuple(V(0, 0, 4.6)+pol(a, 0, 8.6)) for a in a_], [.3, 5, 8, 5, .3], (.02, 1, .02), v, 4., 3, croix=False, noyau=0); M.filet(o+'_w', o, [tuple(V(0, 0, 4.6)+pol(a, 0, 8.8)) for a in a_], [.3, 3.4, 5.4, 3.4, .3], lambda m: V(m[0], .01, m[2]-4.6), v, 4., 3, croix=False, noyau=0); M.box(o+'_l', o, (22, 16, 0), (0, 0, .6), I3, l, 'n', 2, dur=1.9, t=-.6)
    B('trait', None, (0, 0, 0)); [M.box(f'trait_{j}', 'trait', (3., 3., 16), (0, 0, -8), rz(45*j), 'u_fil', 'ew', 3, t=1.) for j in range(2)]; [M.box(f'trait_g{j}', 'trait', (9, 9, 16), (0, 0, -8), rz(45*j+22), 'u_coque', 'ewud', 3, arete=0) for j in range(2)]
    for h in range(2): P_ = [(6.4*math.sin(a), 6.4*math.cos(a), -16*u) for u in np.linspace(0, 1, 7) for a in [math.radians(180*h+360*u)]]; M.filet(f'trait_r{h}', 'trait', P_, [3.4]*4, lambda m: V(m[0], m[1], .001), 'u_voile', 2.8, 3, croix=False)
    B('depart', None, (0, 0, 0)); M.etincelle('depart', 'depart', (0, 0, 0), 60, 'u_lueur', 1, 8); B('anneau', None, (0, 0, 0)); M.box('anneau', 'anneau', (40, 40, 0), (0, 0, 0), I3, 'u_sceau', 'n', 3, motif='lune'); return M
def epee_geante():
    """l'epee en croissant de lune, geante : le manche vers +Z, la lame vers -Z (170 de long), tranchant vers le bas"""
    M = N(); B = M.bone; r = RS(7); B('epee', None, (0, 0, 0)); M.boudin('manche', 'epee', [(0, 0, 14), (0, .4, -10), (0, 0, -34)], [2.6, 2.4, 2.8], 'u_manche', 4., 2, up=(0, 1, 0), den=3, b=.42)
    for i in range(7): z = 10-6*i; M.box(f'fil_{i}', 'epee', (5.4, 5.4, 1.5), (0, .2, z), rz(45*(i%2))@rx(14), 'u_or', 'nsewud', 3, t=.4*(i%2))
    M.rond('pommeau', 'epee', (0, 0, 17), 7.4, rz(45), 'u_gemme', .28, 2, t=-1.); [M.boudin(f'griffe_{i}', 'epee', [rz(90*i)@V(0, 2.6, 12), rz(90*i)@V(0, 5.4, 16), rz(90*i)@V(0, 3.2, 21)], [1.2, 1.2, .3], 'u_or', 2.4, 2, den=4) for i in range(4)]
    k = len(M.boxes); M.croissant('garde', 'epee', 15, 4., 7, 'u_or', 'u_or', None, 170., (0, 0, -25), F=rz(90)@I3, pas=3.6, den=4); M.rond('gemme', 'epee', (0, 0, -40), (7, 7, 7), rx(45), 'u_gemme', .28, 2, t=.4); [M.box(f'rayon_{i}', 'epee', (1.2, 9+3*(i%2), 1.2), V(0, 0, -39)+rx(60*i)@V(0, 7, 0), rx(60*i), 'u_or', 'nsewud', 4, t=.8) for i in range(6)]
    P_ = [(0, 2, -38), (0, -9, -60), (0, -13, -86), (0, -8, -112), (0, 6, -134), (0, 25, -148), (0, 45, -152)]; k = len(M.boxes); M.lame('lame', 'epee', P_, [9, 19, 25, 25, 20, 12, .4], 4.4, (1, 0, 0), 1, 6., False, 3)
    for b in M.boxes[k:]: q = b.name.split('_')[1][0]; b.mat = {'f': 'u_fil', 'd': 'u_or'}.get(q, 'u_corps'); b.p.update(b={'a': .60, 'b': .80}.get(q, .7), gl=1)
    C = courbe(P_); M.filet('voile', 'epee', [tuple(q) for q in C[::12]], [10, 26, 35, 36, 29, 18, .4], (1, 0, 0), 'u_voile', 8., 2, croix=False); M.filet('voile_t', 'epee', [tuple(q-V(0, 3, 0)) for q in C[::12]], [2, 10, 14, 14, 10, 5, .3], (0, 1, .2), 'u_voile', 8., 2, croix=False, noyau=0)
    for i in range(6): q = C[18+22*i]; t = 3+2.2*((i*2)%3); [M.box(f'cratere_{i}_{j}_{l}', 'epee', (.5, t, t), q+V(2.4*l, 1.5, 0), rx(45*j+20*i), 'u_corps', 'ew', 4, b=.42, gl=1) for j in range(2) for l in (1, -1)]
    for i in range(4): o = f'lune_{i+1}'; a = 90*i; c = V(12*math.sin(math.radians(a)), 12*math.cos(math.radians(a)), -30); B(o, None, (0, 0, -30)); M.sphere(o, o, c, 2.7, 'u_lune', 5, 8, 4); M.box(o+'_l', o, (12, 12, 0), c, I3, 'u_orl', 'n', 2)
    for i in range(10): q = C[10+14*i]+V(r.uniform(-5, 5), r.uniform(-14, 10), 0); o = f'etoile_{i+1}'; B(o, None, q); M.etincelle(o, o, q, r.uniform(8, 16), 'u_lueur' if i%3 else 'u_orl', 2)
    B('sceau', None, (0, 0, -34)); M.box('sceau', 'sceau', (46, 46, 0), (0, 0, -34), I3, 'u_sceau', 'n', 3, motif='lune'); return M
def dechirure():
    """la dechirure du ciel (208 de long, vue d'en dessous) : le vide etoile, deux levres de lumiere brisees, des eclats de ciel, une lune qui regarde, des rayons qui tombent"""
    M = N(); B = M.bone; r = RS(12); B('vide', None, (0, 0, 0)); M.box('vide', 'vide', (208, 46, 0), (0, 0, 0), rx(90), 'u_vide', 'n', 2); B('levres', None, (0, 0, 0)); bo = lambda x: 23*max(0, 1-abs(x/104)**2.2)**.8
    for l in (1, -1):
        X_ = np.linspace(-104, 104, 24); P_ = [V(x, 0, l*(bo(x)*(.92+.16*(r.uniform()-.5))+(2.2 if i%2 else -2.2)*min(1, bo(x)/8))) for i, x in enumerate(X_)]
        for i in range(23): e = .8+2.*min(1, bo((X_[i]+X_[i+1])/2)/16); M.bar(f'levre_{l}_{i}', 'levres', P_[i], P_[i+1], e, e*1.1, 'u_fil', ext=.5*e, den=2, t=1.); M.bar(f'levre_g{l}_{i}', 'levres', P_[i], P_[i+1], e*3., e*2.4, 'u_coque', ext=.8*e, den=2, arete=0)
        for i in range(2, 21, 3):                                       # les branches qui courent dans le ciel
            a = P_[i]; z = r.uniform(9, 26)*l; b = a+V(r.uniform(-9, 9), 0, z*.5); c = b+V(r.uniform(-11, 11), 0, z*.6); M.bar(f'branche_{l}_{i}a', 'levres', a, b, 1.5, 1.4, 'u_fil', ext=.6, den=2, t=.8); M.bar(f'branche_{l}_{i}b', 'levres', b, c, .9, .9, 'u_fil', ext=.4, den=2, t=.6); M.bar(f'branche_g{l}_{i}', 'levres', a, b, 4.6, 3.2, 'u_coque', den=2, arete=0)
    M.box('halo', 'levres', (250, 96, 0), (0, 1.4, 0), rx(90), 'u_lueur', 'n', .5, dur=1.5, t=-1.4)
    B('lune', None, (0, 4, 0)); M.sphere('lune', 'lune', (0, 6, 0), 15, 'u_lune', 8, 16, 2); M.box('lune_l', 'lune', (62, 62, 0), (0, 2, 0), rx(90), 'u_orl', 'n', 1, rayons=14, dur=1.4)
    for i in range(16): x = r.uniform(-86, 86); l = (-1)**i; z = l*(bo(x)+r.uniform(-4, 9)); o = f'eclat_{i+1}'; c = V(x, -r.uniform(2, 9), z); B(o, None, c); t = r.uniform(4, 10); M.box(o+'_a', o, (t, t*1.4, .9), c, fromE(r.uniform(-70, 70, 3)), 'u_verre', 'nsewud', 2); M.box(o+'_b', o, (t*.6, t*1.8, .7), c, fromE(r.uniform(-70, 70, 3)), 'u_verre', 'nsewud', 2)
    for i in range(9): x = -80+20*i; o = f'rayon_{i+1}'; w = 5+5*((i*5)%4)/3; B(o, None, (x, 0, 0)); [M.box(f'{o}_{j}', o, (w, 224, 0), (x, -112, 0), ry(90*j+45), 'u_rayon', 'n', .5, v0=.15, v1=1.) for j in range(2)]
    for i in range(14): c = V(r.uniform(-90, 90), -r.uniform(4, 60), r.uniform(-14, 14)); o = f'etoile_{i+1}'; B(o, None, c); M.etincelle(o, o, c, r.uniform(8, 18), 'u_lueur' if i%3 else 'u_orl', 1)
    return M
def lune_pleine():
    """la lune qui tombe (rayon 28) : ses crateres, sa couronne de feu blanc et or, sa longue traine, des eclats de roche"""
    M = N(); B = M.bone; r = RS(5); R = 28; B('lune', None, (0, 0, 0)); M.sphere('lune', 'lune', (0, 0, 0), R, 'u_lune', 12, 24, 2)
    B('halo', None, (0, 0, 0)); M.sphere('halo_s', 'halo', (0, 0, 0), 31, 'u_coque', 6, 14, 1, arete=0); [M.box(f'halo_{j}', 'halo', (118, 118, 0), (0, 0, 0), (I3, ry(90), rx(90))[j], 'u_orl', 'n', .5, dur=1.7, t=-.6) for j in range(3)]
    for i in range(16): a = 22.5*i; q = (30, 27, 31, 24)[i%4]; h_ = (54, 84, 62, 100)[i%4]; o = f'flamme_{i+1}'; M.langue(o, None, [tuple(pol(a, 11+3*(i%2), q-3)), tuple(pol(a+5, 25, q+1.4)), tuple(pol(a-3, 14+h_*.55, q-5)), tuple(pol(a+6, 14+h_, q*.40))], [12, 16, 12, .6], pol(a, 0, 1), 'u_orp' if i%2 else 'u_plan', croix=.5, den=1, ep=1.2, t=.2)
    for i in range(4): a = 90*i+30; o = f'traine_{i+1}'; M.langue(o, None, [tuple(pol(a, 24, 10)), tuple(pol(a, 64, 11)), tuple(pol(a+30, 104, 8)), tuple(pol(a, 150, 3))], [22, 26, 16, .6], pol(a+45, 0, 1), 'u_plan' if i%2 else 'u_orp', croix=.6, den=1, ep=1.2)
    for i in range(12): a = 137.5*i; c = pol(a, 10+34*r.uniform(), 34+6*r.uniform()); o = f'roche_{i+1}'; B(o, None, c); t = r.uniform(2.4, 6); M.rond(o, o, c, V(1, .8, .9)*t, fromE(r.uniform(-50, 50, 3)), 'u_roche', .22, 1, t=.3)
    B('sceau', None, (0, -34, 0)); M.box('sceau', 'sceau', (92, 92, 0), (0, -35, 0), rx(90), 'u_sceau', 'n', 1.5, motif='lune'); return M
def cratere():
    """l'impact (rayon 64) : un dome de lumiere, une couronne de roche et de poussiere, des colonnes, des morceaux de lune"""
    M = N(); B = M.bone; r = RS(9); B('dome', None, (0, 0, 0)); M.sphere('dome', 'dome', (0, 0, 0), 30, 'u_coque', 6, 18, 1, (0., 90.), arete=0); [M.box(f'dome_{j}', 'dome', (120, 120, 0), (0, 4, 0), (I3, ry(90), rx(90))[j], 'u_orl', 'n', .5, rayons=14, dur=1.2) for j in range(3)]
    B('onde', None, (0, 0, 0)); M.box('onde', 'onde', (132, 132, 0), (0, 1, 0), rx(90), 'u_sceau', 'n', 1, motif='lune'); B('front', None, (0, 0, 0))
    for i in range(24): a = 15*i; [M.box(f'front_{i}_{j}', 'front', (17.6, l, 0), pol(a, y, q), ry(-a)@rx(e), 'u_orp' if False else 'u_voile2', 'n', 1, k=j) for j, (l, y, q, e) in enumerate(((18, 8, 62, 18), (13, 5, 56, 38)))]
    B('jets', None, (0, 0, 0)); [M.langue(f'jet_{i+1}', 'jets', [tuple(pol(a, 0, 20)), tuple(pol(a+4, 18, 31)), tuple(pol(a-3, 34, 42)), tuple(pol(a+5, 38+9*(i%3), 58))], [14, 17, 11, .5], pol(a+90, 0, 1), 'u_plan' if i%2 else 'u_orp', croix=.6, den=1, ep=1.) for i, a in enumerate(range(0, 360, 30))]
    B('colonne', None, (0, 0, 0)); [M.box(f'colonne_{j}', 'colonne', (26, 150, 0), (0, 75, 0), ry(60*j), 'u_rayon', 'n', .5, v0=0., v1=1.) for j in range(3)]
    for i in range(18): a = 137.5*i; c = pol(a, 4, 14+20*r.uniform()); o = f'roche_{i+1}'; B(o, None, c); t = r.uniform(4, 11); M.rond(o, o, c, V(1, .8, .9)*t, fromE(r.uniform(-50, 50, 3)), 'u_roche', .22, 1, t=.3)
    return M
def lune_rouge():
    """la lune rouge (rayon 40, tournee vers +Z) : ses crateres, une couronne qui bat, deux sceaux, des coulures, l'eclair de l'execution"""
    M = N(); B = M.bone; r = RS(15); R = 40; B('lune', None, (0, 0, 0)); M.sphere('lune', 'lune', (0, 0, 0), R, 'u_slune', 12, 28, 2)
    B('halo', None, (0, 0, 0)); M.box('halo', 'halo', (230, 230, 0), (0, 0, -8), I3, 'u_slueur', 'n', .5, dur=1.5); M.box('halo_b', 'halo', (124, 124, 0), (0, 0, -6), I3, 'u_slueur', 'n', 1, dur=.8, t=.8)
    B('couronne', None, (0, 0, -4))
    for i in range(26): a = 360/26*i; d = V(math.sin(math.radians(a)), math.cos(math.radians(a)), 0); e = V(d[1], -d[0], 0); l = (14, 24, 17, 32)[i%4]; M.langue(f'flamme_{i+1}', 'couronne', [tuple(d*36+V(0, 0, -4)), tuple(d*(40+l*.35)+e*2.4+V(0, 0, -4)), tuple(d*(40+l*.7)-e*1.8+V(0, 0, -4)), tuple(d*(40+l)+e*3+V(0, 0, -4))], [10.6, 11, 7, .4], (0, 0, 1), 'u_splan', croix=0, den=1, ep=1.2)
    B('sceau_1', None, (0, 0, -10)); M.box('sceau_1', 'sceau_1', (148, 148, 0), (0, 0, -10), I3, 'u_ssceau', 'n', 1.5, motif='sang'); B('sceau_2', None, (0, 0, -12)); M.box('sceau_2', 'sceau_2', (196, 196, 0), (0, 0, -12), I3, 'u_scercle', 'n', 1)
    for i in range(12): x = -33+6*i; y = -math.sqrt(max(0, R*R-x*x))*.985; o = f'goutte_{i+1}'; z = 4.; B(o, None, (x, y, z)); l = 14+10*((i*5)%4)/3; M.boudin(o, o, [(x, y+3, z-1), (x, y-l*.5, z+1), (x, y-l, z+1)], [1.7, 1.2, .8], 'u_sgoutte', 5., 2, up=(0, 0, 1), den=2, t=-.8); M.rond(o+'_b', o, (x, y-l-1, z+1), (3.4, 4.4, 3.4), ry(45), 'u_sgoutte', .28, 1, t=-.2)
    B('eclair', None, (0, 0, 4)); M.box('eclair', 'eclair', (270, 270, 0), (0, 0, 44), I3, 'u_slueur', 'n', .5, rayons=18, dur=.9, t=1.6)
    for i in range(3): o = f'onde_{i+1}'; B(o, None, (0, 0, -6)); M.box(o, o, (200, 200, 0), (0, 0, -6-i), I3, 'u_scercle', 'n', 1, t=.6)
    return M
def sceau_sang():
    """le sceau de sang au sol (rayon 64), ses piliers, des croissants rouges en orbite"""
    M = N(); B = M.bone; r = RS(2); B('sol', None, (0, 0, 0)); M.box('sol', 'sol', (128, 128, 0), (0, .3, 0), rx(90), 'u_ssceau', 'n', 2, motif='sang'); B('sol_b', None, (0, 0, 0)); M.box('sol_b', 'sol_b', (92, 92, 0), (0, .6, 0), rx(90), 'u_scercle', 'n', 1); M.box('sol_l', 'sol_b', (150, 150, 0), (0, .1, 0), rx(90), 'u_slueur', 'n', .5, dur=1.3, t=-.8)
    for i in range(18): a = 20*i; h_ = 14+13*r.uniform(); o = f'pilier_{i+1}'; B(o, None, pol(a, 0, 48)); [M.box(f'{o}_{j}', o, (2.6, h_, 0), pol(a, h_/2, 48), ry(90*j-a), 'u_srayon', 'n', 2, v0=0., v1=1.) for j in range(2)]
    B('centre', None, (0, 0, 0)); [M.box(f'centre_{j}', 'centre', (7, 40, 0), (0, 20, 0), ry(60*j), 'u_srayon', 'n', 1, v0=0., v1=1.) for j in range(3)]; return M
# le front de poussiere du cratere : la matiere "onde" des seismes, en argent
Y.update(u_voile2=(ORL, .62, 'onde')); pg.ALPHA.add('u_voile2'); pg.NOSOLID.add('u_voile2')
AVANT_U = pm.paint
def paint(b, f, X):
    if b.mat != 'u_voile2': return AVANT_U(b, f, X)
    U, W, w, h = X['U'], X['V'], X['w'], X['h']; k = W/max(h, .1); d = .6*vn(U*.35+7, W*.6, 1., 5)+.4*vn(U*.9, W*1.4, 1., 9); al = np.where(k < .10, .95, np.where(d < .92-.62*k, .66*(1-.60*k), 0)); al = np.where(al < .11, 0, al); s = np.where(k < .10, 6, 5.4-3.2*k+.9*(d-.5)); return rampe(ORL, np.clip(s, 0, 6)), al, np.ones(U.shape)
pm.paint = paint
def file_c(t):
    g = G(t); L_ = .6; g.tourne('lame', 0, 0, 3*S_(t, L_, 1)); k = 1+.06*S_(t, L_, 2); g.taille('halo', k)
    for j in range(3): v = (t/L_+j/3)%1; g.bouge(f'echo_{j+1}', 0, 0, 9*v); g.taille(f'echo_{j+1}', 1-.10*v, 1, 1); 
    for i in range(12): v = (t/L_+.618*i)%1; g.bouge(f'etoile_{i+1}', 0, 0, 26*v); g.taille(f'etoile_{i+1}', max(.02, sin(math.pi*v)**1.5)); g.tourne(f'etoile_{i+1}', 0, 0, 90*v)
    return g.fin()
def tourne_m(t): g = G(t); L_ = .4; g.tourne('trait', 0, 0, 360*t/L_); g.tourne('anneau', 0, 0, 90*t/L_); k = 1+.1*S_(t, L_, 1); g.taille('depart', k); return g.fin()
def luit_e(t):
    g = G(t); L_ = 2.; g.tourne('sceau', 0, 0, 360*t/L_); [g.tourne(f'lune_{i+1}', 0, 0, -360*t/L_) for i in range(4)]
    for i in range(10): v = (t/L_*2+.618*i)%1; g.taille(f'etoile_{i+1}', max(.02, max(0, sin(math.pi*v))**2)); g.tourne(f'etoile_{i+1}', 0, 0, 90*v)
    return g.fin()
def ciel(t, L_=4., k=1.):
    g = G(t); g.tourne('lune', 0, 360*t/L_, 0); g.taille('levres', 1, 1, 1+.05*S_(t, L_, 3))
    for i in range(16): g.bouge(f'eclat_{i+1}', 0, 2.4*S_(t, L_, 1, 1.3*i), 0); g.tourne(f'eclat_{i+1}', 12*S_(t, L_, 1, i), 20*S_(t, L_, 1, i+1), 0)
    for i in range(9): q = .75+.30*S_(t, L_, 2, 1.9*i); g.taille(f'rayon_{i+1}', q, 1, q)
    for i in range(14): v = (t/L_*2+.618*i)%1; g.bouge(f'etoile_{i+1}', 0, -34*v, 0); g.taille(f'etoile_{i+1}', max(.02, sin(math.pi*v)**1.4))
    return g
def plane_c(t): return ciel(t).fin()
def ouvre_c(t):
    """le ciel craque d'un trait, puis s'ouvre (.9 s)"""
    g = ciel(t); a = snap(t/.30); b = snap((t-.22)/.55); [g.taille(n, max(.02, a), 1, max(.04, .05+.95*b)) for n in ('vide', 'levres')]; g.taille('lune', max(.02, snap((t-.40)/.45))); [g.taille(f'eclat_{i+1}', max(.02, snap((t-.2-.012*i)/.3))) for i in range(16)]; [g.taille(f'rayon_{i+1}', max(.02, b), max(.02, b), max(.02, b)) for i in range(9)]; [g.taille(f'etoile_{i+1}', max(.02, b)) for i in range(14)]; return g.fin()
def tombe(t):
    g = G(t); L_ = .8; flamboie(g, [f'flamme_{i+1}' for i in range(16)], t, L_, 4, 9, .14, 3); flamboie(g, [f'traine_{i+1}' for i in range(4)], t, L_, 3, 7, .08, 1); g.tourne('sceau', 0, 120*t/L_, 0); k = 1+.04*S_(t, L_, 2); g.taille('halo', k); g.tourne('lune', 0, 0, 0)
    for i in range(12): v = (t/L_+.618*i)%1; g.bouge(f'roche_{i+1}', 0, 74*v, 0); g.tourne(f'roche_{i+1}', 360*v, 360*v, 0); g.taille(f'roche_{i+1}', max(.02, min(1, 6*v, 4*(1-v))))
    return g.fin()
def eclate_c(t):
    g = G(t); u = t/2.; g.taille('dome', max(.02, (.2+1.3*snap(t/.35))*(1-sm(.30, .80, t)))); k = max(.02, (.12+1.0*snap(t/.9))*(1-sm(1.3, 1.95, t))); g.taille('onde', k, 1, k); g.tourne('onde', 0, 90*u, 0); q = max(.02, .15+1.05*snap(t/.95)); g.taille('front', q, max(.02, (1.5-.9*snap(t/1.2))*(1-sm(1.0, 1.8, t))), q); g.taille('jets', max(.02, (.25+.9*snap(t/.5))*(1-sm(.7, 1.5, t)))); w = max(.02, snap(t/.12)*(1-sm(.5, 1.6, t))); g.taille('colonne', w, max(.02, snap(t/.2)), w); R_ = np.random.RandomState(4)
    for i in range(18): v = R_.uniform(.5, 1, 2); d = pol(137.5*i, 0, 1); g.bouge(f'roche_{i+1}', *(d*58*v[0]*u*1.6+V(0, 150*v[1]*u-190*u*u, 0))); g.tourne(f'roche_{i+1}', 700*u*v[0], 600*u, 0); g.taille(f'roche_{i+1}', max(.02, 1-sm(1.2, 1.9, t)))
    return g.fin()
def bat_l(t, L_=1.2):
    g = G(t); p_ = lambda c, l: math.exp(-((t-c)/l)**2); q = .10*p_(.18, .08)+.06*p_(.46, .10); g.taille('halo', 1+q*1.6); g.taille('lune', 1+q*.25); g.taille('couronne', 1+q*.8, 1+q*.8, 1); flamboie(g, [f'flamme_{i+1}' for i in range(26)], t, L_, 1.4, 4, .12, 2); g.tourne('sceau_1', 0, 0, 30*t/L_); g.tourne('sceau_2', 0, 0, -30*t/L_)
    for i in range(12): v = (t/L_+.618*i)%1; g.taille(f'goutte_{i+1}', 1, .55+.55*sin(math.pi*v), 1)
    g.taille('eclair', .02); [g.taille(f'onde_{i+1}', .02) for i in range(3)]; return g.fin()
def execute(t):
    g = G(t); g.taille('eclair', max(.02, 1.1*snap(t/.10)*(1-sm(.14, .55, t))))
    for i in range(3): v = max(0, min(1, (t-.16*i)/1.0)); k = max(.02, (.35+1.5*snap(v))*min(1, 8*v)*(1-sm(.6, 1., v))); g.taille(f'onde_{i+1}', k, k, 1); g.tourne(f'onde_{i+1}', 0, 0, 120*v)
    return g.fin()
def tourne_ss(t):
    g = G(t); L_ = 6.; g.tourne('sol', 0, 60*t/L_, 0); g.tourne('sol_b', 0, -90*t/L_, 0); [g.taille(f'pilier_{i+1}', 1, .75+.30*S_(t, L_, 4, 1.7*i), 1) for i in range(18)]; k = 1+.12*S_(t, L_, 5); g.taille('centre', k, 1, k); return g.fin()
MODELES = dict(moon_slash=(croissant, 1024, anim(file=(.6, True, file_c, 15)), CLAIR), moon_mini=(lames, 512, anim(tourne=(.4, True, tourne_m, 15)), CLAIR), moon_blade=(epee_geante, 1024, anim(luit=(2., True, luit_e, 12)), CLAIR), moon_rift=(dechirure, 1024, anim(ouvre=(.9, False, ouvre_c, 20), plane=(4., True, plane_c, 10)), CLAIR), moon_full=(lune_pleine, 1024, anim(tombe=(.8, True, tombe, 15)), CLAIR), moon_impact=(cratere, 1024, anim(eclate=(2., False, eclate_c, 15)), CLAIR), blood_moon=(lune_rouge, 1024, anim(bat=(1.2, True, bat_l, 12), execute=(1.5, False, execute, 15)), CLAIR), blood_seal=(sceau_sang, 1024, anim(tourne=(6., True, tourne_ss, 6)), CLAIR))
