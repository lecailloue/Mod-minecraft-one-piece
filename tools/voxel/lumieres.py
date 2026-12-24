"""La lumiere de Kizaru : laser, joyaux, miroir, impact du coup de pied, epee. Coeur blanc, prismes dores, enveloppe transparente."""
from elements import *
Y.update(l_blanc=(LUM, 1, 'vif'), l_or=(LUM, 1, 'or'), l_coque=(LUM, .30, 'coque'), l_filet=(LUM, .66, 'filet'), l_plan=(LUM, .60, 'plan'), l_lueur=(LUM, .88, 'lueur'), l_glace=(LUM, .34, 'miroir'), l_cercle=(LUM, .85, 'cercle2'), l_trait=(LUM, .85, 'trait'))
pg.ALPHA |= {'l_filet', 'l_plan', 'l_lueur', 'l_glace', 'l_cercle', 'l_trait'}; pg.NOSOLID |= {m for m in Y if m[:2] == 'l_'}
AVANT_L = pm.paint
def paint(b, f, X):
    if b.mat not in Y or Y[b.mat][2] not in ('or', 'miroir', 'cercle2'): return AVANT_L(b, f, X)
    R, A_, g = Y[b.mat]; U, W, w, h = X['U'], X['V'], X['w'], X['h']; n = X['n']; sh = U.shape; px = 1/b.den+.02; d = np.minimum(np.minimum(U, w-U), np.minimum(W, h-W)); sd = seed(b.name)+ord(f)
    if g == 'or': s = 2.6+b.p.get('t', 0.)+1.1*max(n[1], 0)-1.*max(-n[1], 0)+.8*(.5-W/h)+.7*(vn(U, W, 1.4, sd)-.5); s = np.where(d < px, s+1.5, s); return rampe(R, np.clip(s, 0, 6)), np.ones(sh), np.ones(sh)
    x, y = (2*U-w)/w, (2*W-h)/h; r_ = np.hypot(x, y); an = np.arctan2(x, y)
    if g == 'miroir': re = np.abs(((x+y*.5)*7+20) % 5-1.2) < .5; re2 = np.abs(((x+y*.5)*7+20) % 5-2.6) < .16; al = np.where(r_ < .98, np.where(re, .66, np.where(re2, .8, A_+.16*r_)), 0); al = np.where((r_ > .90) & (r_ < .98), .95, al); s = np.where(re | re2, 6, 3.6+1.6*r_); return rampe(R, np.clip(s, 0, 6)), al, np.ones(sh)
    br = np.floor(an/math.pi*12)%2; al = np.where((r_ > .90) & (r_ < .97), A_, np.where((r_ > .78) & (r_ < .84) & (br > 0), .7, np.where((r_ > .60) & (r_ < .63), .6, np.where((r_ > .84) & (r_ < .90), .16, 0)))); return rampe(R, np.where(r_ > .9, 5.6, 4.)), al, np.ones(sh)
pm.paint = paint
def rayon():
    """un troncon du laser (16 de long, vers -Z), l'eclat du doigt, l'impact (une etoile de prismes)"""
    M = E(); B = M.bone; r = RS(3); B('troncon', None, (0, 0, 0)); [M.box(f'coeur_{j}', 'troncon', (2.6, 2.6, 16), (0, 0, -8), rz(45*j), 'l_blanc', 'ewud', 3, t=1.2) for j in range(2)]; [M.box(f'gaine_{j}', 'troncon', (6.2, 6.2, 16), (0, 0, -8), rz(45*j+22), 'l_coque', 'ewud', 3, arete=0) for j in range(2)]
    for h in range(2): P_ = [(4.6*math.sin(a), 4.6*math.cos(a), -16*u) for u in np.linspace(0, 1, 7) for a in [math.radians(180*h+360*u)]]; M.filet(f'ruban_{h+1}', 'troncon', P_, [2.4]*4, lambda m: V(m[0], m[1], .001), 'l_filet', 2.8, 3, croix=False)
    B('depart', None, (0, 0, 0)); M.rond('depart', 'depart', (0, 0, 0), 6, rz(45), 'l_blanc', .27, 1, t=1.); [M.box(f'depart_{j}', 'depart', (40, 40, 0), (0, 0, 0), (I3, ry(90), rx(90))[j], 'l_lueur', 'n', 2, rayons=8, dur=1.5) for j in range(3)]; B('bague', None, (0, 0, -7)); M.box('bague', 'bague', (26, 26, 0), (0, 0, -7), I3, 'l_cercle', 'n', 3); B('bague_b', None, (0, 0, -14)); M.box('bague_b', 'bague_b', (18, 18, 0), (0, 0, -14), I3, 'l_cercle', 'n', 3)
    B('impact', None, (0, 0, 0)); M.rond('impact', 'impact', (0, 0, 0), 11, fromE((30, 20, 40)), 'l_blanc', .27, 1, t=1.); [M.box(f'impact_{j}', 'impact', (88, 88, 0), (0, 0, 0), (I3, ry(90), rx(90))[j], 'l_lueur', 'n', 1, rayons=12, dur=1.3) for j in range(3)]; B('cercle', None, (0, 0, 0)); M.box('cercle', 'cercle', (74, 74, 0), (0, 0, 0), I3, 'l_cercle', 'n', 2)
    for i in range(16): y = 1-2*(i+.5)/16; a = math.radians(137.5*i); q = math.sqrt(1-y*y); d = V(q*math.sin(a), y, q*math.cos(a)); L_ = r.uniform(16, 34); w = r.uniform(1.8, 3.4); F = frame_zy(np.cross(d, (.31, .2, 1)), d); o = f'prisme_{i+1}'; B(o, None, (0, 0, 0)); [M.box(f'{o}_{j}', o, (w*q_, L_*h_, w*q_), d*(6+L_*y_), F@ry(45*j), 'l_or' if j else 'l_blanc', 'nsewud', 3) for j, (q_, h_, y_) in enumerate(((.7, 1., .5), (1., .6, .32)))]
    return M
def joyau():
    """un magatama de lumiere (la tete ronde devant), sa gaine, sa trainee ; l'etoile qui scintille avant le depart"""
    M = E(); B = M.bone; B('joyau', None, (0, 0, 0)); M.rond('tete', 'joyau', (0, 0, -1.4), (3.4, 5.6, 5.6), I3, 'l_or', .27, 1, t=1.4); [M.rond(f'corps_{i+1}', 'joyau', (0, y, z), (2.9-.35*i, q, q), rx(e), 'l_or', .25, 1, t=1.-.3*i) for i, (y, z, q, e) in enumerate(((-1.6, 1.8, 4.4, 20), (-1.6, 4.4, 3.4, 45), (-.2, 6.4, 2.4, 80), (1.6, 7.2, 1.5, 110)))]; M.box('trou', 'joyau', (3.8, 1.7, 1.7), (0, .4, -1.6), rx(45), 'l_blanc', 'ew', 5, t=2.); M.box('lueur', 'joyau', (18, 18, 0), (0, 0, 0), I3, 'l_lueur', 'n', 2)
    B('trainee', None, (0, 0, 4)); [M.box(f'trainee_{j}', 'trainee', (5-1.6*j, 34, 0), (0, 0, 21), rz(90*j)@rx(-90), 'l_trait', 'n', 2) for j in range(2)]
    B('etoile', None, (0, 0, 0)); [M.lame(f'branche_{i}', 'etoile', [tuple(V(math.sin(a), math.cos(a), 0)*1), tuple(V(math.sin(a), math.cos(a), 0)*L_*.5), tuple(V(math.sin(a), math.cos(a), 0)*L_)], [1.9, 1.1, .2], 1., (0, 0, 1), 1, 2.4, True) for i, (a, L_) in enumerate((math.radians(45*k), 9 if k%2 == 0 else 5) for k in range(8))]; [setattr(x, 'mat', 'l_blanc') for x in M.boxes if x.name.startswith('branche_')]; M.box('etoile_l', 'etoile', (24, 24, 0), (0, 0, .4), I3, 'l_lueur', 'n', 2); return M
def miroir():
    """le miroir octogonal (rayon 16) : un cadre dore, huit petales, la glace, des rayons ; et le croissant du coup de pied"""
    M = E(); B = M.bone; r = RS(8); B('miroir', None, (0, 0, 0)); M.box('glace', 'miroir', (31, 31, 0), (0, 0, 0), I3, 'l_glace', 'n', 3); B('cadre', None, (0, 0, 0))
    for i in range(8): a = 45*i; d = V(math.sin(math.radians(a)), math.cos(math.radians(a)), 0); M.box(f'cadre_{i+1}', 'cadre', (12.4, 2.6, 3), d*15.6, rz(-a), 'l_or', 'nsewud', 4, t=.4*(i%2)); M.box(f'liseret_{i+1}', 'cadre', (10.6, .9, 3.6), d*13.7, rz(-a), 'l_blanc', 'nsewud', 4); a2 = a+22.5; e = V(math.sin(math.radians(a2)), math.cos(math.radians(a2)), 0); M.lame(f'petale_{i+1}', 'cadre', [tuple(e*16), tuple(e*20.4), tuple(e*(27 if i%2 else 24))], [5.4, 4.2, .3], 1.5, (0, 0, 1), 1, 2.8, True); M.rond(f'gemme_{i+1}', 'cadre', e*17+V(0, 0, -.8), 3., rz(45-a2), 'l_blanc', .26, 1, t=.8)
    for x in M.boxes:
        if x.name.startswith('petale_'): x.mat = 'l_or'
    B('halo', None, (0, 0, 1.4)); M.box('halo', 'halo', (84, 84, 0), (0, 0, 1.6), I3, 'l_lueur', 'n', 1, rayons=16, dur=1.4); B('cercle', None, (0, 0, .8)); M.box('cercle', 'cercle', (58, 58, 0), (0, 0, .8), I3, 'l_cercle', 'n', 2)
    for i in range(14): a = 25.7*i; q = 6+3*(i%3); c = V(q*math.sin(math.radians(a)), q*math.cos(math.radians(a)), 0); o = f'eclat_{i+1}'; B(o, None, c); M.box(o, o, (r.uniform(2, 4), r.uniform(3, 6), .5), c, rz(a), 'l_coque', 'nsewud', 3)
    B('croissant', None, (0, 0, 0)); P_ = lambda q: [(q*math.sin(a), q*math.cos(a), 0) for a in np.radians(np.linspace(-80, 80, 13))]; M.filet('croissant', 'croissant', P_(28), [.3, 4, 8, 10, 8, 4, .3], (0, 0, 1), 'l_filet', 7., 2); M.plan('croissant_n', 'croissant', [(P_(28)[1:-1], [.2, 1.6, 3.2, 4, 3.2, 1.6, .2])], (0, 0, .4), I3, 'l_plan', den=2, noyau=1, t=1.4); return M
def epee():
    """l'epee de lumiere : la garde a l'origine, la lame vers +Y (31 de long)"""
    M = E(); B = M.bone; B('epee', None, (0, 0, 0)); M.lame('lame', 'epee', [(0, 2.4, 0), (0, 10, 0), (0, 20, 0), (0, 27, -.4), (0, 32, -1.6)], [2.9, 3., 2.7, 2.1, .3], 1.1, (1, 0, 0), 1, 2.8, True)
    for x in M.boxes: x.mat = 'l_blanc' if '_a' in x.name or '_f' in x.name or '_g' in x.name else 'l_or'
    M.box('ame', 'epee', (1.4, 24, .7), (0, 14, 0), I3, 'l_blanc', 'nsewud', 4, t=2.); M.gaine('gaine', 'epee', [(0, 2, 0), (0, 16, 0), (0, 30, -1)], [2.5, 2.4, 1.2], 'l_coque', 7., arete=0); M.rond('manche', 'epee', (0, -1.8, 0), (1.5, 5.6, 1.7), I3, 'l_or', .2, 1, t=-.6); [M.box(f'fil_{i}', 'epee', (1.9, .5, 2.1), (0, -3.6+1.4*i, 0), rx(14), 'l_blanc', 'nsewud', 5) for i in range(4)]; M.rond('pommeau', 'epee', (0, -5.2, 0), 2.4, ry(45), 'l_or', .27, 1, t=.8)
    for i in range(8): a = 45*i; c = V(0, 1.6, 0)+V(1.*0, 1.5*math.cos(math.radians(a)), 3.4*math.sin(math.radians(a))); M.box(f'garde_{i+1}', 'epee', (1.3, 1.3, 1.9), c, rx(a), 'l_or', 'nsewud', 5, t=.5*(i%2))
    [M.lame(f'aile_{s_}', 'epee', [(0, 1.6, 2.6*s_), (0, 2.6, 5*s_), (0, 5, 7.4*s_)], [2., 1.5, .2], .8, (1, 0, 0), 1, 1.8, True) for s_ in (1, -1)]
    for x in M.boxes:
        if x.name.startswith('aile_'): x.mat = 'l_or'
    B('lueur', None, (0, 0, 0)); [M.box(f'lueur_{j}', 'lueur', (12, 44, 0), (0, 15, 0), ry(90*j), 'l_lueur', 'n', 2, dur=1.4, t=-.4) for j in range(2)]
    for i in range(6): o = f'eclat_{i+1}'; c = V(1.6*(-1)**i, 4+4.4*i, 1.2*(-1)**(i//2)); B(o, None, c); [M.box(f'{o}_{j}', o, ((.4, 2.2), (2.2, .4))[j]+(.4,), c, ry(30*i), 'l_blanc', 'nsewud', 6, t=1.) for j in range(2)]
    return M
def brille(t):
    g = G(t); L_ = .3; g.tourne('troncon', 0, 0, 360*t/L_); k = 1+.08*S_(t, L_, 2); g.taille('depart', k); g.tourne('depart', 0, 0, 90*t/L_); g.tourne('bague', 0, 0, 360*t/L_); g.tourne('bague_b', 0, 0, -360*t/L_); return g.fin()
def frappe_l(t):
    g = G(t); u = t/.45; g.taille('impact', max(.02, 1.2*snap(t/.06)*(1-sm(.12, .40, t)))); k = max(.02, (.2+.9*snap(u*1.3))*(1-sm(.30, .45, t))); g.taille('cercle', k); g.tourne('cercle', 0, 0, 160*u); [g.taille(f'prisme_{i+1}', max(.02, snap((t-.006*(i%5))/.09)*(1+.3*u)*(1-sm(.20, .44, t)))) for i in range(16)]; return g.fin()
def luit_j(t): g = G(t); L_ = .4; g.tourne('joyau', 0, 0, 360*t/L_); g.taille('trainee', 1+.15*S_(t, L_, 2), 1, 1); k = 1+.22*S_(t, L_, 2); g.taille('etoile', k); g.tourne('etoile', 0, 0, 90*t/L_); return g.fin()
def reflete(t):
    """le miroir s'ouvre, tourne, puis eclate en morceaux de lumiere (.6 s)"""
    g = G(t); u = t/.6; q = snap(t/.10); f = 1-sm(.34, .46, t); g.taille('miroir', max(.02, q*f)); g.taille('cadre', max(.02, q*f*(1+.12*u))); g.tourne('cadre', 0, 0, 150*u); g.tourne('miroir', 0, 0, -60*u); g.taille('halo', max(.02, 1.1*snap(t/.08)*(1-sm(.20, .55, t)))); g.tourne('halo', 0, 0, 40*u); k = max(.02, (.3+.9*snap(u*1.3))*(1-sm(.42, .6, t))); g.taille('cercle', k); g.tourne('cercle', 0, 0, -200*u); R_ = np.random.RandomState(2)
    for i in range(14): v = R_.uniform(-1, 1, 3); a = math.radians(25.7*i); w = max(0, t-.32); n = f'eclat_{i+1}'; g.bouge(n, 90*w*sin(a), 90*w*cos(a)-60*w*w, 60*v[2]*w); g.tourne(n, *(v*900*w)); g.taille(n, max(.02, (1-sm(.44, .6, t))*1.2) if t > .32 else .02)
    g.taille('croissant', max(.02, 1.1*snap(t/.10)*(1-sm(.24, .46, t)))); g.tourne('croissant', 0, 0, 60-130*snap(u*1.4)); return g.fin()
def pulse_e(t): g = G(t); L_ = 1.2; k = 1+.10*S_(t, L_, 2); g.taille('lueur', k, 1+.03*S_(t, L_, 2, 1), k); [(g.taille(f'eclat_{i+1}', max(.02, sin(math.pi*((t/L_+.618*i)%1))**2)), g.bouge(f'eclat_{i+1}', 0, 5*((t/L_+.618*i)%1), 0)) for i in range(6)]; return g.fin()
MODELES = dict(light_beam=(rayon, 512, anim(brille=(.3, True, brille, 20), frappe=(.45, False, frappe_l, 20)), CLAIR), light_jewel=(joyau, 256, anim(luit=(.4, True, luit_j, 15)), CLAIR), light_mirror=(miroir, 512, anim(reflete=(.6, False, reflete, 20)), CLAIR), light_sword=(epee, 256, anim(pulse=(1.2, True, pulse_e, 12)), CLAIR))
