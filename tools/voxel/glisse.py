"""Le fruit de la glisse : une vague de nacre et de savon sous les pieds, la toupie de rubans, le sol poli comme un miroir, la bulle parfaite, le palet, les mains savonneuses. Nacre rose et bleue, bulles irisees."""
from formes import *
NAC = hx('7c2458 b8488a ea82ba ffb0d6 ffd2e8 ffecf6 ffffff'); BLS = hx('225a96 3e92d0 74c6f0 a8e6ff ccf4ff ebfcff ffffff')
Y.update(g_nacre=(NAC, 1, 'nacre'), g_vague=(NAC, .46, 'nacre'), g_sol=(NAC, .44, 'sol'), g_film=(NAC, .13, 'film'), g_bulle=(NAC, 1, 'bulle'), g_blanc=(NAC, 1, 'vif'), g_filet=(NAC, .60, 'filet'), g_filetb=(BLS, .60, 'filet'), g_lueur=(NAC, .85, 'lueur'), g_lueurb=(BLS, .80, 'lueur'), g_plan=(NAC, .60, 'plan'), g_planb=(BLS, .60, 'plan'), g_cercle=(NAC, .85, 'cercle2'), g_cercleb=(BLS, .85, 'cercle2'), g_coque=(BLS, .24, 'coque'))
NAC2.update({m: BLS for m in ('g_nacre', 'g_vague', 'g_sol', 'g_film', 'g_bulle')}); range_('g_')
def vague():
    """la glissade : une nappe de nacre sous les pieds (l'avant est -Z), sa levre qui s'enroule, des gerbes, deux rubans, des bulles"""
    M = N(); B = M.bone; r = RS(4); B('nappe', None, (0, 0, 0)); M.box('nappe', 'nappe', (26, 44, 0), (0, .6, 6), rx(90), 'g_sol', 'n', 3, ray=3.4); M.box('nappe_b', 'nappe', (18, 32, 0), (0, 1.3, 4), rx(90), 'g_sol', 'n', 3, ray=4.6)
    B('levre', None, (0, 0, -12))
    for j, (R, y, z0, l, m) in enumerate(((20, 1.8, 3, 5.2, 'g_filetb'), (19.4, 5.2, 2.6, 5.2, 'g_filet'), (17.6, 8.4, 2.4, 4.6, 'g_filetb'), (14.4, 10.6, 2.6, 4.2, 'g_filet'))):
        o = f'lame_{j+1}'; B(o, 'levre', (0, y, z0-R)); k = 1-.10*j; M.cercle(o, o, R, y, [.3, l*.8, l, l*1.1, l, l*.8, .3], m, -66*k, 66*k, 4.6, 'cote' if j < 3 else 'haut', 3, c=(0, 0, z0), noyau=.6)
    for i in range(9): a_ = -52+13*i; c = pol(a_, 11.2-.0016*a_*a_, 13.2)+V(0, 0, 2.6); t = 2.6+1.2*(i%3); M.rond(f'ecume_{i+1}', 'levre', c, t, ry(20*i), 'g_nacre', .28, 1, t=.8, bord=0)
    for i in range(8): l = 1 if i%2 else -1; z = -8+6.4*(i//2); o = f'gerbe_{i+1}'; M.langue(o, None, [(8*l, .4, z), (12.4*l, 4.4, z+3), (17*l, 6.4-.7*(i//2), z+9), (19.6*l, 2.4, z+15)], [7, 8, 5.4, .4], (0, .5, 1), 'g_plan' if (i//2)%2 else 'g_planb', croix=.6, den=2, ep=.7)
    for l in (1, -1): o = f'ruban_{"d" if l > 0 else "g"}'; B(o, None, (6*l, 3, 14)); M.filet(o, o, [(5*l, 2, 8), (8*l, 5, 20), (4.6*l, 7.4, 32), (8.6*l, 4.6, 45), (5*l, 6, 60)], [5, 7, 5.6, 3.6, .3], (0, 1, .1), 'g_filet' if l > 0 else 'g_filetb', 3.6, 2)
    for i in range(12): c = (r.uniform(-10, 10), r.uniform(1, 8), r.uniform(4, 26)); o = f'bulle_{i+1}'; B(o, None, c); M.bulle(o, o, c, r.uniform(2.2, 5.), 'g_bulle')
    for i in range(6): c = (r.uniform(-11, 11), r.uniform(1, 9), r.uniform(-14, 18)); o = f'eclat_{i+1}'; B(o, None, c); M.etincelle(o, o, c, 7, 'g_lueur', 3)
    return M
def toupie():
    """la toupie : trois rubans de nacre qui s'ouvrent autour du corps (rayons 22, 42 et 64), une colonne, des croissants de savon, des bulles"""
    M = N(); B = M.bone; r = RS(6)
    for j, (R, y, l, m) in enumerate(((20, 24, 7, 'g_filet'), (34, 16, 8.4, 'g_filetb'), (50, 9, 9, 'g_filet'), (64, 5, 7, 'g_filetb'))):
        o = f'anneau_{j+1}'; B(o, None, (0, y, 0)); [M.cercle(f'{o}_{k}', o, R*(1+.03*k), y+1.6*k, [.3, l*.7, l, l*.8, .3], m, 70*j+120*k, 70*j+120*k+104, 6., 'cote') for k in range(3)]; [M.cercle(f'{o}_p{k}', o, R*.94, y-1, [.3, l*.6, l*.8, .3], m, 70*j+120*k+30, 70*j+120*k+110, 6., 'haut', noyau=0) for k in range(3)]
    B('colonne', None, (0, 0, 0)); [M.filet(f'colonne_{k}', 'colonne', [tuple(pol(120*k+46*u, 1+4.6*u, 10+1.2*u)) for u in range(8)], [.4, 4, 5.4, 5, 3, .3], lambda m: V(m[0], .001, m[2]), 'g_filet' if k%2 else 'g_filetb', 3.4, 3, croix=False) for k in range(3)]
    for i in range(6): o = f'croissant_{i+1}'; a = 60*i; B(o, None, (0, 12, 0)); P_ = [tuple(pol(a+d_, 12+5*math.sin(math.radians(3*d_)), 58)) for d_ in np.linspace(-24, 24, 9)]; M.plan(o, o, [([tuple(V(*p)) for p in P_], [.2, 1.8, 3.4, 4, 3.2, 1.6, .2])], tuple(pol(a, 12, 58)), np.stack([pol(a+90, 0, 1), V(0, 1, 0), np.cross(pol(a+90, 0, 1), V(0, 1, 0))], 1), 'g_plan', den=2)
    for i in range(12): a = 30*i+8; c = pol(a, 4+3*(i%5), 26+9*(i%4)); o = f'bulle_{i+1}'; B(o, None, c); M.bulle(o, o, c, 3+1.1*(i%4), 'g_bulle')
    B('sol', None, (0, 0, 0)); M.box('sol', 'sol', (132, 132, 0), (0, .6, 0), rx(90), 'g_cercle', 'n', 1); return M
def miroir_sol():
    """le sol lustre (rayon 64) : une flaque de nacre polie, sa margelle de mousse, des ondes, des etoiles de lumiere"""
    M = N(); B = M.bone; r = RS(9); B('sol', None, (0, 0, 0)); M.box('sol', 'sol', (128, 128, 0), (0, .5, 0), rx(90), 'g_sol', 'n', 2, ray=7.); B('reflet', None, (0, 0, 0)); M.box('reflet', 'reflet', (84, 84, 0), (0, 1., 0), rx(90), 'g_sol', 'n', 1.5, ray=4., t=.6)
    for i in range(3): o = f'onde_{i+1}'; B(o, None, (0, 0, 0)); M.box(o, o, (116, 116, 0), (0, 1.5+.3*i, 0), rx(90), 'g_cercleb' if i%2 else 'g_cercle', 'n', 1)
    for i in range(26): a = 13.85*i+r.uniform(-3, 3); q = 60+r.uniform(-2.4, 1.6); t = r.uniform(3, 7); M.rond(f'mousse_{i+1}', 'sol', pol(a, t*.18, q), (t, t*.62, t), ry(r.uniform(0, 90)), 'g_nacre', .28, 1, t=.6)
    for i in range(10): a = 137.5*i; q = 54*math.sqrt((i+.5)/10); c = pol(a, 5, q); o = f'etoile_{i+1}'; B(o, None, c); M.etincelle(o, o, c, 15, 'g_lueur' if i%2 else 'g_lueurb', 2)
    for i in range(12): a = 137.5*i+40; c = pol(a, 3, 58*math.sqrt((i+.5)/12)); o = f'bulle_{i+1}'; B(o, None, c); M.bulle(o, o, c, r.uniform(3, 7), 'g_bulle')
    return M
def perle():
    """la peau parfaite : une bulle autour du corps (les pieds a l'origine), deux anneaux, des etincelles qui courent"""
    M = N(); B = M.bone; B('bulle', None, (0, 16, 0)); M.sphere('bulle', 'bulle', (0, 16, 0), 21, 'g_film', 7, 14, 2, bord=1.)
    for j, E in enumerate(((78, 0, 12), (100, 40, -10))): o = f'anneau_{j+1}'; B(o, None, (0, 16, 0)); M.box(o, o, (50+4*j, 50+4*j, 0), (0, 16, 0), fromE(E), 'g_cercleb' if j else 'g_cercle', 'n', 2)
    B('halo', None, (0, 16, 0)); M.box('halo', 'halo', (58, 58, 0), (0, 16, 12), I3, 'g_lueur', 'n', 1, dur=2.2, t=-.6)
    for i in range(12): y = 1-2*(i+.5)/12; q = math.sqrt(1-y*y); c = pol(137.5*i, 16+20*y, 20.6*q); o = f'etincelle_{i+1}'; B(o, None, c); M.etincelle(o, o, c, 7+3*(i%3), 'g_lueur' if i%2 else 'g_lueurb', 3)
    return M
def bouts():
    """le palet (rayon 10) et son sillage, le choc contre un mur, les mains savonneuses"""
    M = N(); B = M.bone; r = RS(2); B('palet', None, (0, 0, 0)); [M.box(f'palet_{j}', 'palet', (20.6*math.cos(math.pi/16), 3., 20.6*math.sin(math.pi/16)*1.04), (0, 1.6, 0), ry(22.5*j), 'g_nacre', 'nsewud', 4, t=.3*(j%2)) for j in range(8)]; [M.box(f'liseret_{j}', 'palet', (22*math.cos(math.pi/16), 1.1, 22*math.sin(math.pi/16)*1.05), (0, 1.6, 0), ry(22.5*j), 'g_blanc', 'nsewud', 4, t=.8) for j in range(8)]; M.box('etoile', 'palet', (18, 18, 0), (0, 3.3, 0), rx(90), 'g_cercle', 'n', 3)
    B('sillage', None, (0, 0, 0)); [M.filet(f'sillage_{l}', 'sillage', [(8*l, 1, 4), (10*l, 2.4, 14), (7*l, 3, 26), (10*l, 1.6, 40)], [6, 6.4, 4, .3], (0, 1, .1), 'g_filet' if l > 0 else 'g_filetb', 3.4, 2) for l in (1, -1)]; [M.langue(f'gerbe_{i+1}', None, [tuple(pol(a, .6, 9)), tuple(pol(a+6, 4, 13)), tuple(pol(a+14, 5.6, 17)), tuple(pol(a+20, 3, 21))], [5, 5.4, 3.4, .3], pol(a+90, 0, 1), 'g_plan' if i%2 else 'g_planb', croix=.6, den=3, ep=.5) for i, a in enumerate(range(0, 360, 60))]
    B('choc', None, (0, 0, 0)); M.etincelle('choc', 'choc', (0, 0, 0), 60, 'g_lueur', 1, 8); B('cercle', None, (0, 0, 0)); M.box('cercle', 'cercle', (46, 46, 0), (0, 0, 0), I3, 'g_cercle', 'n', 2); B('jets', None, (0, 0, 0)); M.etoile('jet', 'jets', 10, 3, 18, 6, 'g_planb', 3)
    B('savon', None, (0, 0, 0)); M.rond('savon', 'savon', (0, 0, 0), (7.4, 3.6, 4.8), I3, 'g_nacre', .28, 2, t=.4); M.box('savon_m', 'savon', (4.2, .4, 2.), (0, 1.9, 0), I3, 'g_blanc', 'nsewud', 5, t=-1.)
    for i in range(14): a = 137.5*i; y = 1-2*(i+.5)/14; q = math.sqrt(1-y*y); c = pol(a, 7*y, 7*q); o = f'goutte_{i+1}'; B(o, None, c); (M.bulle(o, o, c, r.uniform(2.4, 5), 'g_bulle') if i%2 else M.rond(o, o, c, r.uniform(1.4, 2.8), fromE(r.uniform(-40, 40, 3)), 'g_nacre', .28, 1, t=.4))
    B('mousse', None, (0, 0, 0)); [M.rond(f'mousse_{i}', 'mousse', pol(45*i, 1.6*(i%2), 5.4), (4.4, 3.4, 4.4), ry(20*i), 'g_nacre', .28, 1, t=.7) for i in range(8)]; return M
def glisse_v(t):
    g = G(t); L_ = .5; g.taille('nappe', 1+.04*S_(t, L_, 2), 1, 1+.03*S_(t, L_, 1)); [(g.bouge(f'lame_{i+1}', 0, .7*S_(t, L_, 1, .9*i), .8*S_(t, L_, 1, .9*i+1)), g.taille(f'lame_{i+1}', 1+.03*S_(t, L_, 2, i), 1, 1)) for i in range(4)]; flamboie(g, [f'gerbe_{i+1}' for i in range(8)], t, L_, 5, 12, .16, 1); g.tourne('ruban_d', 0, 6*S_(t, L_, 1), 8*S_(t, L_, 1, 1)); g.tourne('ruban_g', 0, 6*S_(t, L_, 1, 3), 8*S_(t, L_, 1, 4))
    for i in range(12): v = (t/L_+.618*i)%1; g.bouge(f'bulle_{i+1}', 2*S_(t, L_, 1, i), 9*v, 26*v); g.taille(f'bulle_{i+1}', max(.02, min(1, 5*v, 4*(1-v))))
    for i in range(6): v = (t/L_+.618*i)%1; g.taille(f'eclat_{i+1}', max(.02, sin(math.pi*v)**2)); g.bouge(f'eclat_{i+1}', 0, 0, 14*v)
    return g.fin()
def tourne_t(t):
    g = G(t); L_ = .6; [g.tourne(f'anneau_{j+1}', 3*S_(t, L_, 1, j), -360*t/L_, 3*S_(t, L_, 1, j+1.5)) for j in range(4)]; g.tourne('colonne', 0, -720*t/L_, 0); [g.tourne(f'croissant_{i+1}', 0, -360*t/L_, 0) for i in range(6)]; g.tourne('sol', 0, -360*t/L_, 0)
    for i in range(12): a = math.radians(30*i+8); q = 26+9*(i%4); v = (t/L_+.618*i)%1; w = a+2*math.pi*v*.5; e = q*(.6+.9*v); g.bouge(f'bulle_{i+1}', e*sin(w)-q*sin(a), 5*v, -(e*cos(w)-q*cos(a))); g.taille(f'bulle_{i+1}', max(.02, min(1, 6*v, 4*(1-v))))
    return g.fin()
def brille_s(t):
    g = G(t); L_ = 3.; g.tourne('reflet', 0, 9*S_(t, L_, 1), 0)
    for i in range(3): v = (t/L_+i/3)%1; k = max(.02, 1.05*v); g.taille(f'onde_{i+1}', k*(1 if v < .9 else (1-v)*10), 1, k*(1 if v < .9 else (1-v)*10))
    for i in range(10): v = (t/L_+.618*i)%1; g.taille(f'etoile_{i+1}', max(.02, 1.2*max(0, sin(2*math.pi*v))**2)); g.tourne(f'etoile_{i+1}', 0, 0, 90*v)
    for i in range(12): v = (t/L_+.618*i)%1; g.bouge(f'bulle_{i+1}', 3*S_(t, L_, 1, i), 26*v, 3*S_(t, L_, 1, i+1.5)); g.taille(f'bulle_{i+1}', max(.02, min(1, 6*v, 8*(1-v))))
    return g.fin()
def luit_p(t):
    g = G(t); L_ = 2.; k = 1+.025*S_(t, L_, 1); g.taille('bulle', k, 1/k, k); g.tourne('bulle', 0, 5*S_(t, L_, 1, 1), 0); g.tourne('anneau_1', 0, 360*t/L_, 0); g.tourne('anneau_2', 0, -360*t/L_, 0); q = 1+.06*S_(t, L_, 2); g.taille('halo', q)
    for i in range(12): v = (t/L_*2+.618*i)%1; g.taille(f'etincelle_{i+1}', max(.02, 1.25*max(0, sin(math.pi*v))**3)); g.tourne(f'etincelle_{i+1}', 0, 0, 90*v)
    return g.fin()
def file_p(t): g = G(t); L_ = .4; g.tourne('palet', 0, -360*t/L_, 0); g.tourne('sillage', 0, 0, 5*S_(t, L_, 1)); flamboie(g, [f'gerbe_{i+1}' for i in range(6)], t, L_, 6, 14, .2, 1); return g.fin()
def cogne(t):
    g = G(t); u = t/.4; g.taille('choc', max(.02, 1.2*snap(t/.06)*(1-sm(.14, .36, t)))); k = max(.02, (.2+.9*snap(u*1.3))*(1-sm(.28, .4, t))); g.taille('cercle', k); g.tourne('cercle', 0, 0, 140*u); g.taille('jets', max(.02, (.3+.8*snap(t/.14))*(1-sm(.24, .4, t)))); return g.fin()
def echappe(t):
    """le savon gicle des mains : il file en l'air, les gouttes partent autour (.9 s)"""
    g = G(t); u = t/.9; g.bouge('savon', 0, 26*u-30*u*u, -10*u); g.tourne('savon', 420*u, 300*u, 0); g.taille('savon', max(.02, snap(t/.08)*(1-sm(.7, .9, t)))); g.taille('mousse', max(.02, (.4+.9*snap(t/.2))*(1-sm(.5, .85, t))))
    for i in range(14): y = 1-2*(i+.5)/14; q = math.sqrt(1-y*y); d = pol(137.5*i, y, q); g.bouge(f'goutte_{i+1}', *(d*20*snap(u*1.1)+V(0, (10*u if i%2 else 6*u-26*u*u), 0))); g.taille(f'goutte_{i+1}', max(.02, snap(t/.08)*(1-sm(.5+.03*(i%4), .88, t))))
    return g.fin()
MODELES = dict(slip_wave=(vague, 512, anim(glisse=(.5, True, glisse_v, 16)), CLAIR), slip_spin=(toupie, 1024, anim(tourne=(.6, True, tourne_t, 15)), CLAIR), slip_floor=(miroir_sol, 1024, anim(brille=(3., True, brille_s, 10)), CLAIR), slip_pearl=(perle, 512, anim(luit=(2., True, luit_p, 12)), CLAIR), slip_fx=(bouts, 512, anim(file=(.4, True, file_p, 15), cogne=(.4, False, cogne, 20), echappe=(.9, False, echappe, 20)), CLAIR))
