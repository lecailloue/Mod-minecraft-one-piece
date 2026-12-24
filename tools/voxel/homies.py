"""Ce que l'ame donne aux blocs de Big Mom : une couronne de feu et ses boules, un nuage d'orage et sa foudre, des sabres et un shako d'officier, une aureole et des ailes. Le bloc vivant (14,4 de cote, centre en (0, 7.2, 0)) et son visage sont dessines par le jeu ; tout ici tourne autour."""
from acier import *
FEU = hx('6e1604 b8340a ea5f12 ff932a ffc452 ffe79a fffce6'); ORA = hx('20222f 353a4e 4f566d 717a93 9da6ba cdd4df f4f6fa'); ECL = hx('9a7a10 e0b21e ffe04a fff3a0 ffffff'); NOI = hx('08090d 13161d 20252f 313846 48505f 677083'); ROU = hx('3a060a 6a0c14 a01822 cc2c34 ea5a58 fa9a90'); PLU = hx('8c86a8 b6b2cc d8d6e6 eeedf6 ffffff'); ORR = hx('4a300c 7a5216 ae7e26 dcab40 f6d678 fff4c4')
Y.update(h_feu=(FEU, .74, 'plan'), h_coeur=(FEU, 1, 'vif'), h_coque=(FEU, .26, 'coque'), h_lueur=(FEU, .85, 'lueur'), h_nuage=(ORA, 1, 'nuage'), h_brume=(ORA, .26, 'coque'), h_eclair=(ECL, 1, 'vif'), h_gaine=(ECL, .30, 'coque'), h_flash=(ECL, .85, 'lueur'), h_pluie=(ORA, .5, 'trait'), h_plume=(PLU, 1, 'plume'), h_plumet=(ROU, 1, 'plume'), h_voile=(PLU, .26, 'coque'), h_or2=(ORR, .85, 'lueur'), h_onde=(ORR, .6, 'disque'), h_soie=(PLU, .5, 'filet'))
pg.ALPHA |= {'h_feu', 'h_lueur', 'h_flash', 'h_pluie', 'h_or2', 'h_onde', 'h_soie'}; pg.NOSOLID |= {m for m in Y if m[:2] == 'h_' and m not in ('h_nuage', 'h_plume', 'h_plumet')}
K_.update(h_or=(ORR, 2.9), h_noir=(NOI, 1.9), h_rouge=(ROU, 2.6))
AVANT_H = pm.paint
def paint(b, f, X):
    m = b.mat
    if m not in Y or Y[m][2] not in ('nuage', 'plume'): return AVANT_H(b, f, X)
    R, A_, g = Y[m]; U, W, w, h = X['U'], X['V'], X['w'], X['h']; n = X['n']; M_ = len(R)-1; sd = seed(b.name)+ord(f); t = b.p.get('t', 0.); aot = np.clip((X['ao']-.14)/.64, 0, 1); px = 1/b.den+.02; eS, eT = np.minimum(U, w-U), W; k = W/max(h, .1)
    if g == 'nuage': s = M_*.55+t+1.6*max(n[1], 0)-1.9*max(-n[1], 0)+1.3*(.5-k)+1.1*(vn(U*.55, W*.55, 1., sd)-.5)+.6*(vn(U, W, 1.4, sd+4)-.5); s = np.where(eT < px, s+.7, s)
    else: d = np.abs(U-w/2); s = M_*.66+t+.7*max(n[1], 0)-.6*max(-n[1], 0)-.8*(np.modf((W+d*.9)/1.5+40)[0] < .28)+np.where(d < .3, .9, 0)+(.5-k)*.6
    return rampe(R, np.clip(s*(.66+.34*aot), 0, M_)), np.ones(U.shape), np.full(U.shape, .0)
pm.paint = paint
C0 = V(0, 7.2, 0)
class H(L):
    def zig(s, n, bone, a, b, k, e, graine, amp=.16, bout=None, **p):
        """un eclair en zigzag : barres d'or blanc et leur gaine"""
        r = RS(graine); a, b = V(*a), V(*b); L_ = np.linalg.norm(b-a); P_ = [a+(b-a)*i/k+(r.uniform(-1, 1, 3)*L_*amp/math.sqrt(k)*1.4 if 0 < i < k else 0) for i in range(k+1)]
        for i in range(k): q = e*(1-(0 if bout is None else (1-bout)*i/k)); s.bar(f'{n}_{i+1}', bone, P_[i], P_[i+1], q, q, 'h_eclair', ext=.35*q, up=(0, .1, 1), t=.8, **p); s.bar(f'{n}_g{i+1}', bone, P_[i], P_[i+1], q*2.7, q*2.7, 'h_gaine', ext=.5*q, up=(0, .1, 1), **p)
        return P_
def feu():
    """la couronne de flammes d'un bloc de feu, ses braises ; la boule de feu (vers -Z) et son impact"""
    M = H(); B = M.bone; r = RS(3); B('couronne', None, C0)
    for i in range(12):
        a = 30*i+(8 if i%2 else 0); q = lambda k, l: tuple(C0+V(k*math.sin(math.radians(a+l)), k*math.cos(math.radians(a+l)), 0)); h_ = (1, .74, .9)[i%3]*(1.12 if abs((a+180)%360-180) < 100 else .82); z = V(0, 0, 3.4); P_ = [tuple(V(*q(6.6, 0))+z), tuple(V(*q(11+1.5*h_, 9))+z*1.2), tuple(V(*q(13+5*h_, -5))+z*1.4), tuple(V(*q(15+10*h_, 11))+z*1.5)]; M.langue(f'flamme_{i+1}', 'couronne', P_, [8.4, 7.6, 4.8, .3], (0, 0, -1), 'h_feu', croix=.5, den=3, t=-.5, ep=.8)
    M.box('halo', 'couronne', (52, 52, 0), C0+V(0, 0, 5.4), I3, 'h_lueur', 'n', 1, dur=1.5, t=-.6)
    for s_ in (1, -1):                                                  # deux cornes de braise au-dessus du bloc
        M.boudin(f'corne_{s_}', 'couronne', [(5*s_, 14, 0), (8.4*s_, 17.4, -.4), (8.8*s_, 21.6, -1.4)], [2.4, 1.7, .4], 'h_coeur', 2.2, 2, den=4, t=-.8)
    for i in range(9): c = C0+V(*pol(40*i, 0, 12))+V(0, r.uniform(-7, 9), 0); o = f'braise_{i+1}'; B(o, None, c); t = r.uniform(.9, 1.8); M.box(o, o, (t, t, t), c, fromE(r.uniform(-40, 40, 3)), 'h_coeur', 'nsewud', 4, t=.4)
    B('boule', None, (0, 0, 0)); M.rond('noyau', 'boule', (0, 0, 0), 8.6, fromE((20, 30, 10)), 'h_coeur', .28, 2, t=.4); M.rond('croute', 'boule', (0, 0, 0), 11.6, I3, 'h_coque', .27, 1); B('trainee', None, (0, 0, 0)); [M.box(f'boule_lueur{j}', 'boule', (30, 30, 0), (0, 0, 0), (I3, ry(90), rx(90))[j], 'h_lueur', 'n', 2, dur=1.6) for j in range(3)]
    for i in range(7): a = 51.4*i; d = V(math.sin(math.radians(a)), math.cos(math.radians(a)), 0); k = (1, .8, .92)[i%3]; M.langue(f'queue_{i+1}', 'trainee', [tuple(d*2.6+V(0, 0, -4)), tuple(d*5.6+V(0, 0, 4)), tuple(d*4.6+V(0, 0, 14*k)), tuple(d*(6.4-3*(i%2))+V(0, 0, 27*k))], [6.4, 7., 4.6, .3], tuple(np.cross(d, (0, 0, 1))), 'h_feu', croix=.6, den=2, ep=.7, t=-.5)
    B('impact', None, (0, 0, 0)); [M.box(f'impact_{j}', 'impact', (56, 56, 0), (0, 0, 0), (I3, ry(90), rx(90))[j], 'h_lueur', 'n', 1, rayons=9, dur=1.2) for j in range(3)]
    for i in range(12): a = 137.5*i; y = 1-2*(i+.5)/12; q = math.sqrt(1-y*y); d = V(q*math.sin(math.radians(a)), y, q*math.cos(math.radians(a))); k = norm(np.cross(d, (.2, .3, 1))); M.langue(f'jet_{i+1}', 'impact', [tuple(d*3), tuple(d*11+k*2.4), tuple(d*19-k*2), tuple(d*(27+4*(i%2))+k*3)], [6, 7, 4.4, .3], tuple(k), 'h_feu', croix=.7, den=2, ep=.6, t=-.4)
    return M
def orage():
    """le nuage ou le bloc est assis, ses petits eclairs et sa pluie ; un troncon d'eclair (16, vers -Z) ; la foudre qui tombe (160 de haut)"""
    M = H(); B = M.bone; r = RS(14); B('nuage', None, (0, 0, 0))
    for i in range(12): a = 30*i; q = 10.4+1.6*(i%2); t = (9.4, 7.4, 8.4)[i%3]; o = f'bouffee_{i+1}'; c = pol(a, -.6+1.7*math.sin(2.1*i), q); B(o, 'nuage', c); M.rond(o, o, c, (t, t*.74, t*.92), fromE((r.uniform(-8, 8), -a, r.uniform(-8, 8))), 'h_nuage', .24, 1, t=.6*(i%2)-1.2, den=3)
    for i in range(7): a = 51.4*i+20; o = f'bouffee_{i+13}'; c = pol(a, -4.2, 6.2); B(o, 'nuage', c); M.rond(o, o, c, (8, 5.4, 7.6), ry(-a), 'h_nuage', .24, 1, t=-2.1, den=3)
    for i in range(4): a = 90*i+45; c = pol(a, 3.4, 12.4); o = f'volute_{i+1}'; B(o, 'nuage', c); M.rond(o, o, c, (5.4, 4.4, 5.), ry(-a), 'h_nuage', .24, 1, t=.3, den=3)
    for i in range(6): a = 60*i+15; M.rond(f'brume_{i+1}', 'nuage', pol(a, -1.4+1.2*(i%2), 11.4), (12, 9.4, 11), ry(-a), 'h_brume', .27, 1, den=2)
    for i in range(4): a = 90*i+20; o = f'arc_{i+1}'; c = pol(a, -5, 8); B(o, None, c); M.zig(o, o, c, c+V(r.uniform(-3, 3), -13, r.uniform(-3, 3)), 4, .9, 30+i, .2, .4)
    for i in range(9): c = pol(40*i, -8, 4+3*(i%3)); o = f'pluie_{i+1}'; B(o, None, c); M.box(o, o, (.9, 5, 0), c, ry(20*i), 'h_pluie', 'n', 4)
    for v in range(3): o = f'troncon_{v+1}'; B(o, None, (0, 0, 0)); M.zig(o, o, (0, 0, 0), (0, 0, -16), 4, 1.5, 50+v, .30)
    for v in range(2):
        o = f'foudre_{v+1}'; B(o, None, (0, 0, 0)); P_ = M.zig(o, o, (0, 160, 0), (0, 0, 0), 15, 3.4, 70+v, .20, .7)
        for j in range(5): i = 3+2*j; d = V(r.uniform(-1, 1), -1, r.uniform(-1, 1)); M.zig(f'{o}_b{j}', o, P_[i], P_[i]+norm(d)*r.uniform(18, 34), 4, 1.5, 90+5*v+j, .22, .3)
    B('choc', None, (0, .4, 0)); M.box('choc', 'choc', (86, 86, 0), (0, .5, 0), rx(90), 'h_flash', 'n', 1, rayons=10); [M.box(f'choc_{j}', 'choc', (50, 50, 0), (0, 14, 0), ry(90*j), 'h_flash', 'n', 1, rayons=7, dur=1.8) for j in range(2)]
    for i in range(8): a = 45*i; M.zig(f'choc_arc{i+1}', 'choc', pol(a, 1, 4), pol(a+14, 1.6, 34), 5, 1.6, 120+i, .16, .3)
    return M
def officier():
    """un bloc soldat : shako a plumet, epaulettes a franges, deux sabres qui flottent ; et la taille"""
    M = H(); B = M.bone; B('shako', None, (0, 14.4, 0)); k = [(14.8, 0, 2.6, 'h_noir'), (12.8, 2.4, 3.6, 'h_noir'), (13.2, 5.6, 3.8, 'h_noir'), (14.4, 9.2, 2.4, 'h_noir')]
    for i, (w, y, h_, m) in enumerate(k): [M.box(f'shako_{i}{j}', 'shako', (w*.80, h_, w*.80), (0, 14.6+y+h_/2, 0), ry(45*j), m, 'nsewud', 3, t=.3*(i%2)) for j in range(2)]
    for i, y in enumerate((17., 25.6)): [M.box(f'galon_{i}{j}', 'shako', ((11.2, 11.9)[i], 1.3, (11.2, 11.9)[i]), (0, y, 0), ry(45*j), 'h_or', 'nsewud', 4) for j in range(2)]
    M.box('visiere', 'shako', (10.6, .9, 4.6), (0, 15.0, -8.2), rx(16), 'h_noir', 'nsewud', 4, t=1.4); M.box('visiere_or', 'shako', (10.8, .7, .7), (0, 14.4, -10.4), rx(16), 'h_or', 'nsewud', 4); [M.box(f'cocarde_{j}', 'shako', (4.4-1.5*j, 4.4-1.5*j, .8), (0, 21, -5.8-.5*j), rz(45*j), ('h_or', 'h_rouge')[j], 'nsewud', 4, t=.4) for j in range(2)]
    B('plumet', 'shako', (0, 26, -4)); M.box('plumet_or', 'plumet', (2., 2.4, 2.), (0, 26.6, -4.4), I3, 'h_or', 'nsewud', 4); [M.rond(f'plumet_{i}', 'plumet', (0, 29.6+3.0*i, -4.4+.5*i*i*.4), (3.6+.5*i-1.1*max(0, i-2), 3.8, 3.6+.5*i-1.1*max(0, i-2)), rx(9*i), 'h_plumet', .22, 1, t=.35*i) for i in range(5)]
    for s_, c in ((1, 'right'), (-1, 'left')):
        o = f'epaulette_{c}'; B(o, None, (7.2*s_, 14, 0)); M.rond(o, o, (9.6*s_, 14.4, 0), (6.4, 1.8, 7.4), rz(-8*s_), 'h_or', .22, 1); [M.box(f'{o}_f{i}', o, (.9, 3.6, .9), (12.4*s_, 12.0, -3+1.2*i), rz(4*s_), 'h_or', 'nsewud', 4, t=.5*(i%2)-.3) for i in range(6)]
        b = f'sabre_{c}'; B(b, None, (17*s_, 7, 0)); x = 17*s_; M.lame(b, b, [(x, 9.4, 0), (x, 17, -.8), (x, 26, -2.6), (x, 34, -6.4), (x, 39, -10.6)], [3.2, 3.6, 3.8, 3.2, .3], 1.2, (1, 0, 0), 1, 3.); M.rond(b+'_fusee', b, (x, 4.4, .4), (1.9, 7., 2.1), I3, 'h_rouge', .2, 1); [M.box(f'{b}_fil{i}', b, (2.2, .5, 2.4), (x, 2.2+1.5*i, .4), I3, 'h_or', 'nsewud', 5) for i in range(4)]; M.rond(b+'_garde', b, (x, 8.6, 0), (4.4, 1.5, 6.4), rx(-6), 'h_or', .24, 1); [M.bar(f'{b}_arc{i}', b, (x, y0, z0), (x, y1, z1), 1., 1., 'h_or', ext=.3, up=(1, 0, 0)) for i, (y0, z0, y1, z1) in enumerate(((8.4, -3, 5.6, -4.6), (5.6, -4.6, 2.2, -4.0), (2.2, -4.0, .6, -.6)))]; M.rond(b+'_pommeau', b, (x, .4, .4), 2.4, ry(45), 'h_or', .26, 1); [M.box(f'{b}_dragonne{i}', b, (.9, 3.4, .9), (x+1.2*i-.6, -2.2, .6), rz(9*(2*i-1)), 'h_rouge', 'nsewud', 4, t=.6*i) for i in range(2)]
    B('taille', None, C0); F = rz(-28)@rx(-90); P_ = lambda q: [tuple(C0+F@V(q*math.sin(a), q*math.cos(a), 0)) for a in np.radians(np.linspace(-75, 75, 13))]; M.plan('taille', 'taille', [(P_(27), [.2, 1.6, 3., 3.8, 3., 1.6, .2])], C0, F, 'k_plan', den=3, t=.4); M.plan('taille_n', 'taille', [(P_(27)[1:-1], [.1, .8, 1.7, 2.1, 1.7, .8, .1])], C0+F@V(0, 0, .7), F, 'k_plan', den=3, noyau=1, t=1.); M.filet('taille_v', 'taille', P_(27), [.2, 3., 5.6, 7., 5.6, 3., .2], tuple(F@V(0, 0, 1)), 'k_air', 7., 2); return M
def gardien():
    """l'aureole double, deux ailes de plumes, et l'onde qui protege"""
    M = H(); B = M.bone; B('aureole', None, (0, 20.6, 0)); N = 16
    for i in range(N): a = 360/N*i; M.box(f'anneau_{i+1}', 'aureole', (3.3, 1.3, 1.5), pol(a, 20.6, 7.6), ry(-a), 'h_or', 'nsewud', 4, t=.4*(i%2)); i%2 == 0 and M.lame(f'rayon_{i+1}', 'aureole', [tuple(pol(a, 20.6, 8.4)), tuple(pol(a, 21.0, 10.4)), tuple(pol(a, 21.8, 13 if i%4 else 14.4))], [1.6, 1.3, .2], .7, (0, 1, 0), 1, 2., True)
    B('anneau_b', 'aureole', (0, 22.6, 0)); [M.box(f'anneau_b{i+1}', 'anneau_b', (2.4, .9, 1.), pol(30*i, 22.6, 5), ry(-30*i), 'h_or', 'nsewud', 4, t=.7) for i in range(12)]; M.box('aureole_lueur', 'aureole', (40, 40, 0), (0, 20.8, 0), rx(90), 'h_or2', 'n', 2, dur=1.2)
    for s_, c in ((1, 'right'), (-1, 'left')):
        o = f'aile_{c}'; B(o, None, (7*s_, 9.6, 3.2)); M.boudin(o+'_bras', o, [(7*s_, 9.6, 3.2), (12*s_, 15.4, 4.4), (18*s_, 16.6, 5), (22*s_, 14.4, 5)], [1.7, 1.7, 1.4, .7], 'h_plume', 3., 2, den=4)
        for i in range(8):
            q = f'{o}_plume{i+1}'; u = i/7; r0 = V((8.4+13*u)*s_, 11.4+5.6*math.sin(math.pi*min(1, u*1.1)*.8), 4.6+.25*(i%2)); a = math.radians(196-104*u); d = V(math.sin(a)*s_, math.cos(a), .05); L_ = (11, 13.4, 15.4, 17, 18, 18, 16.6, 14)[i]; B(q, o, r0); F = np.stack([norm(np.cross(d, (0, 0, 1))), norm(d), V(0, 0, 1)], 1); M.box(q, q, (4.2, L_*.74, .8), r0+d*L_*.36, F, 'h_plume', 'nsewud', 3, t=.3*(i%2)); M.box(q+'_p', q, (3., L_*.34, .7), r0+d*L_*.84, F, 'h_plume', 'nsewud', 3, t=.8); M.box(q+'_v', q, (5.6, L_*1.12, 1.6), r0+d*L_*.52, F, 'h_voile', 'nsewud', 2, arete=0)
        for i in range(5): u = i/4; r0 = V((9+9*u)*s_, 13+2.6*math.sin(math.pi*u*.8), 3.6); a = math.radians(192-80*u); d = V(math.sin(a)*s_, math.cos(a), .02); F = np.stack([norm(np.cross(d, (0, 0, 1))), norm(d), V(0, 0, 1)], 1); M.box(f'{o}_duvet{i}', o, (3.8, 7.4, .9), r0+d*3, F, 'h_plume', 'nsewud', 3, t=.6)
    B('onde', None, (0, .6, 0)); M.box('onde', 'onde', (64, 64, 0), (0, .6, 0), rx(90), 'h_onde', 'n', 2); M.box('onde_b', 'onde', (40, 40, 0), (0, 7, 0), rx(90), 'h_or2', 'n', 1, dur=1.)
    for i in range(8): o = f'eclat_{i+1}'; c = pol(45*i, 4+5*(i%3), 14); B(o, None, c); M.box(o, o, (.9, 2.4, .9), c, ry(45), 'h_eclair', 'nsewud', 4, t=.4); M.box(o+'_b', o, (2.4, .9, .9), c, ry(45), 'h_eclair', 'nsewud', 4, t=.4)
    return M
def flambe_h(t):
    g = G(t); L_ = .9; S2 = lambda k, p=0.: sin(2*math.pi*k*t/L_+p)
    for i in range(12): n = f'flamme_{i+1}'; g.tourne(n, 0, 0, 6*S2(1, 1.7*i)); g.tourne(n+'_b', 0, 0, 13*S2(1, 1.7*i-.9)); k = 1+.13*S2(2, 2.1*i); g.taille(n, k, k, 1)
    for i in range(7): n = f'queue_{i+1}'; g.tourne(n+'_b', 9*S2(2, 1.3*i), 9*S2(2, 1.3*i+1.4), 0); g.taille(n, 1, 1, 1+.14*S2(3, 2.*i))
    g.tourne('trainee', 0, 0, 120*t/L_*3); g.tourne('boule', 360*t/L_, 0, 360*t/L_)
    for i in range(9): v = (t/L_+.618*i)%1; n = f'braise_{i+1}'; g.bouge(n, 1.6*sin(6*v+i), 13*v-3, 1.6*cos(6*v+i)); g.taille(n, max(.02, sin(math.pi*v)))
    return g.fin()
def explose(t): g = G(t); u = t/.5; g.taille('impact', max(.02, (.35+.8*snap(t/.16))*(1-sm(.28, .5, t)))); [g.tourne(f'jet_{i+1}_b', 14*sin(9*u+i), 0, 14*cos(9*u+i)) for i in range(12)]; g.tourne('impact', 0, 50*u, 0); return g.fin()
def gronde(t):
    g = G(t); L_ = 1.6; S2 = lambda k, p=0.: sin(2*math.pi*k*t/L_+p)
    for i in range(19): g.taille(f'bouffee_{i+1}', 1+.06*S2(1, 1.7*i), 1+.09*S2(1, 1.7*i+.6), 1+.06*S2(1, 1.7*i)); g.bouge(f'bouffee_{i+1}', 0, .7*S2(1, 1.1*i), 0)
    for i in range(4): g.taille(f'volute_{i+1}', 1+.12*S2(1, 1.6*i)); g.taille(f'arc_{i+1}', flick(t, i, .42)); g.tourne(f'arc_{i+1}', 0, 90*math.floor(10*t+1e-6), 0)
    for i in range(9): v = (3*t/L_+.618*i)%1; n = f'pluie_{i+1}'; g.bouge(n, 0, -14*v, 0); g.taille(n, max(.02, min(1, 6*v, 4*(1-v))))
    return g.fin()
def tombe(t):
    g = G(t); k = (1 if t < .06 else .02 if t < .09 else 1.1 if t < .2 else 1-sm(.2, .36, t)); g.taille('foudre_1', max(.02, k), 1, max(.02, k)); q = 0 if t < .07 else 1 if t < .13 else .02 if t < .16 else 1-sm(.16, .3, t); g.taille('foudre_2', max(.02, q), 1, max(.02, q)); g.taille('choc', max(.02, 1.15*snap(t/.08)*(1-sm(.16, .4, t)))); return g.fin()
def garde(t):
    g = G(t); L_ = 1.6; S2 = lambda k, p=0.: sin(2*math.pi*k*t/L_+p); g.tourne('plumet', 7*S2(1), 0, 5*S2(1, 1)); g.bouge('shako', 0, .3*S2(1, .4), 0); g.tourne('shako', 1.4*S2(1), 0, 1.2*S2(1, 2))
    for s_, c in ((1, 'right'), (-1, 'left')): g.bouge(f'sabre_{c}', 0, 1.6*S2(1, s_), 1.2*S2(1, 2*s_)); g.tourne(f'sabre_{c}', 8*S2(1, s_+.6)-10, 0, -9*s_+4*S2(1, 1.5*s_)); g.tourne(f'epaulette_{c}', 0, 0, 3*S2(2, s_))
    return g.fin()
def tranche(t):
    g = G(t); u = t/.45; e = snap(u*1.5)
    for s_, c in ((1, 'right'), (-1, 'left')): g.tourne(f'sabre_{c}', -118*e+30*sm(.6, 1, u)*e, 0, s_*46*sin(math.pi*min(1, u*1.2))); g.bouge(f'sabre_{c}', -11*s_*sin(math.pi*min(1, u*1.2)), 2, -9*sin(math.pi*min(1, u*1.2)))
    k = max(.02, snap((u-.12)/.22)*(1-sm(.62, 1, u))) if u > .12 else .02; g.taille('taille', k); g.tourne('taille', 0, 40-90*snap(u*1.3), 0); return g.fin()
def veille(t):
    g = G(t); L_ = 1.6; S2 = lambda k, p=0.: sin(2*math.pi*k*t/L_+p); g.tourne('aureole', 4*S2(1), 360*t/L_/4, 0); g.bouge('aureole', 0, .8*S2(1, .5), 0); g.tourne('anneau_b', 0, -360*t/L_/2, 0); f = 22*S2(1)
    for s_, c in ((1, 'right'), (-1, 'left')): g.tourne(f'aile_{c}', 0, -10*s_*S2(1, .8), s_*f); [g.tourne(f'aile_{c}_plume{i+1}', 0, 0, s_*(5+.9*i)*S2(1, -.7-.16*i)) for i in range(8)]
    for i in range(8): v = (t/L_+.618*i)%1; n = f'eclat_{i+1}'; g.bouge(n, 0, 9*v, 0); g.tourne(n, 0, 0, 180*v); g.taille(n, max(.02, sin(math.pi*v)**2))
    return g.fin()
def pulse(t): g = G(t); u = t/.8; k = max(.02, .25+.95*snap(u*1.2)); g.taille('onde', k*(1-sm(.6, 1, u)) if u > 0 else .02, 1, max(.02, k*(1-sm(.6, 1, u)))); g.tourne('onde', 0, 90*u, 0); return g.fin()
MODELES = dict(homie_fire=(feu, 512, anim(brule=(.9, True, flambe_h, 12), explose=(.5, False, explose, 20)), CLAIR), homie_storm=(orage, 512, anim(gronde=(1.6, True, gronde, 10), tombe=(.4, False, tombe, 40)), CLAIR), homie_blade=(officier, 512, anim(garde=(1.6, True, garde, 10), tranche=(.45, False, tranche, 20)), CLAIR), homie_guard=(gardien, 512, anim(veille=(1.6, True, veille, 12), pulse=(.8, False, pulse, 20)), CLAIR))
