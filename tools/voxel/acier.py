"""Les lames de Mr. 1 : griffes, grand X, forets, patins, fleur de lames, corps d'acier. Acier poli a biseaux, fils brillants, trainees d'air a demi transparentes."""
from ames import *
from titan_gestes import cles
ACI = hx('10161f 1f2a38 36465a 55697f 7f96ad acc2d6 d6e6f2 f8fdff'); AIR = hx('4c74a0 76a2cc a2c8e6 c8e2f6 e6f4ff ffffff'); LAI = hx('5a3a14 86602a b48a44 dcb668 f6e0a0'); ETI = hx('d8641c f69a34 ffd070 fff4c8')
Y.update(k_air=(AIR, .52, 'filet'), k_plan=(AIR, .46, 'plan'), k_lueur=(AIR, .85, 'lueur'), k_eti=(ETI, 1, 'vif'), k_gel=(AIR, .16, 'coque'), k_trait=(AIR, .62, 'trait'), k_disque=(AIR, .50, 'disque'))
pg.ALPHA |= {'k_air', 'k_plan', 'k_lueur', 'k_trait', 'k_disque'}; pg.NOSOLID |= {'k_air', 'k_plan', 'k_lueur', 'k_eti', 'k_gel', 'k_trait', 'k_disque'}
K_ = dict(k_acier=(ACI, 4.3), k_sombre=(ACI, 2.2), k_clair=(ACI, 5.6), k_fil=(ACI, 6.9), k_or=(LAI, 2.6))
AVANT_K = pm.paint
def paint(b, f, X):
    m = b.mat
    if m in Y and Y[m][2] == 'disque':                                  # un disque d'air tranche : arcs tournants, bord vif
        R, A_, _ = Y[m]; U, W, w, h = X['U'], X['V'], X['w'], X['h']; x, y = (2*U-w)/w, (2*W-h)/h; r_ = np.hypot(x, y); an = np.arctan2(x, y); d = .5+.5*np.sin(3*an+9*r_); q = np.clip((r_-.30)/.65, 0, 1); al = np.where((r_ < .99) & (r_ > .24), A_*(.15+.95*q*d), 0); al = np.where((r_ > .93) & (r_ < .99), np.maximum(al, .75*np.clip(d*1.6, .25, 1)), al); al = np.round(al*12)/12; al = np.where(al < .11, 0, al); s = 5*(.35+.6*q*d); return rampe(R, np.clip(s, 0, 5)), al, np.ones(U.shape)
    if m not in K_: return AVANT_K(b, f, X)
    R, s0 = K_[m]; p = b.p; sd = seed(b.name)+ord(f); U, W, w, h = X['U'], X['V'], X['w'], X['h']; n = X['n']; M_ = len(R)-1; px = 1/b.den+.02; t = p.get('t', 0.); aot = np.clip((X['ao']-.14)/.64, 0, 1); eS, eT, eB = np.minimum(U, w-U), W, h-W; k = W/max(h, .1); petit = min(w, h) < 1.1
    s = s0+t+1.05*max(n[1], 0)-1.3*max(-n[1], 0)-.55*abs(n[0])+(.5-k)*.7+.55*(vn(U*2.2+sd%60, W*.16, 1., sd)-.5)+.35*(vn(U, W, 1.5, sd+3)-.5)   # metal brosse dans la longueur
    if not petit: re = np.abs((U*.9+W*.5+sd%9)%13.-3.) < .8; s = np.where(re, s+.7, s); d = np.minimum(eS, np.minimum(eT, eB)); s = np.where(d < px, s+(.9 if m != 'k_sombre' else .6), s)
    if m == 'k_fil': s = np.maximum(s, 6.2)
    col = rampe(R, np.clip(s*(.60+.40*aot) if m != 'k_fil' else s, 0, M_)); return col, np.ones(U.shape), np.full(U.shape, 1. if m == 'k_fil' and p.get('gl', 1) else 0.)
pm.paint = paint
class L(A):
    def lame(s, n, os_, pts, larg, ep=1.4, face=(0, 0, 1), sens=1, pas=3.2, double=False, den=3, **p):
        """une lame le long d'une courbe : corps, biseau, fil brillant du cote sens*X local, dos sombre de l'autre ; double : deux tranchants ; face : la normale de la lame"""
        C = courbe(pts); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; N = max(2, int(round(L_[-1]/pas))); I = np.stack([np.interp(np.linspace(0, L_[-1], N+1), L_, C[:, j]) for j in range(3)], 1); f0 = lambda m: np.asarray(face(m) if callable(face) else face, float)
        for i in range(N):
            u = (i+.5)/N; y = I[i+1]-I[i]; l = np.linalg.norm(y); y = y/l; m = (I[i]+I[i+1])/2; z = f0(m); z = norm(z-y*np.dot(z, y)); F = np.stack([np.cross(y, z), y, z], 1); w = max(.25, float(np.interp(u, np.linspace(0, 1, len(larg)), larg))); e = ep*(.45+.55*min(1, w/max(larg)*1.3)); o = os_(u) if callable(os_) else os_; b = lambda q, x, t_, mat, **k: s.box(f'{n}_{q}{i+1}', o, t_, m+F@V(x, 0, 0), F, mat, 'nsewud', den, **{**p, **k})
            if double: b('a', 0, (w*.34, l*1.05, e), 'k_acier'); [b('b' if q > 0 else 'c', q*w*.27, (w*.36, l*1.04, e*.5), 'k_clair') for q in (1, -1)]; [b('f' if q > 0 else 'g', q*w*.47, (max(.3, w*.10), l*1.03, e*.22), 'k_fil') for q in (1, -1)]
            else: b('a', -sens*w*.10, (w*.56, l*1.05, e), 'k_acier'); b('b', sens*w*.27, (w*.36, l*1.04, e*.5), 'k_clair'); b('f', sens*w*.47, (max(.3, w*.10), l*1.03, e*.22), 'k_fil'); w > 1.6 and b('d', -sens*w*.42, (w*.18, l*1.05, e*1.3), 'k_sombre')
        return I
    def rivet(s, n, bone, c, d, r=.8): d = norm(d); F = frame_zy(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0)); [s.box(f'{n}_{j}', bone, (r*1.5, r*1.5, r*1.2), V(*c)+d*.2*r, F@rz(45*j), 'k_or', 'nsewud', 4, t=.4*j) for j in range(2)]
arc = lambda r, a0, a1, y=0., n=11, dy=0.: [tuple(pol(a, y+dy*i/(n-1), r)) for i, a in enumerate(np.linspace(a0, a1, n))]
# ===================================================================== griffes : cinq doigts-lames et leurs trainees ; la main part de la droite (0 = devant)
def griffes():
    M = L(); M.bone('griffes', None, (0, 0, 0))
    for i in range(5): y = 27.5-2.6*i; r = 23.5+(0, 1.2, 1.6, 1., -1.2)[i]; o = f'doigt_{i+1}'; M.bone(o, 'griffes', (0, y, 0)); M.lame(o, o, arc(r, 26, -8, y, 7, -.8), [1.6, 2.9, 2.6, .3], 1.2, (0, 1, 0), 1, 2.6); M.filet(o+'_vent', o, arc(r+.4, 98-5*i, 20, y+.4, 9, -.6), [.3, 1.6, 2.6, 2.6, 1.6], (0, 1, 0), 'k_air', 6., 3)
    for i in range(9): c = pol(70-10*i, 17+2.2*(i%5), 25.5); o = f'eclat_{i+1}'; M.bone(o, 'griffes', c); M.box(o, o, (.7, .7, 2.6-.2*(i%3)), c, ry(-70+10*i+90), 'k_eti', 'nsewud', 4)
    return M
# ===================================================================== grand X : deux croissants d'acier croises, l'air tranche derriere (il file vers -Z)
def grand_x():
    M = L(); M.bone('x', None, (0, 0, 0))
    for j, e in enumerate((45, -45)):
        F = rz(e); o = f'croissant_{j+1}'; M.bone(o, 'x', (0, 0, 0)); Q = lambda r, a, d=0: [tuple(F@V(r*math.sin(t), .5*(1-2*j), -r*math.cos(t)+r+d)) for t in np.radians(np.linspace(-a, a, 13))]
        M.lame(o, o, Q(33, 50), [.3, 3.4, 6.6, 8.6, 6.6, 3.4, .3], 2.4, tuple(F@V(0, 1, 0)), -1, 3.6)
        for k, a in enumerate((-32, -16, 0, 16, 32)): c = F@V(33*math.sin(math.radians(a)), .5*(1-2*j), 33-33*math.cos(math.radians(a))+2.8); M.lame(f'{o}_dent{k}', o, [tuple(c), tuple(c+F@V(2.2*np.sign(a), 0, 3.4)), tuple(c+F@V(3.6*np.sign(a), 0, 7.4))], [2.8, 1.8, .3], 1.2, tuple(F@V(0, 1, 0)), 1, 2.6)
        M.plan(o+'_air', 'x', [(Q(33, 56, 5.4), [.2, 2.4, 4.6, 5.8, 4.6, 2.4, .2])], (0, 0, 0), F@rx(-90), 'k_plan', den=2); M.plan(o+'_air2', 'x', [(Q(30, 46, 15), [.2, 1.4, 2.8, 3.6, 2.8, 1.4, .2])], (0, 0, 0), F@rx(-90), 'k_plan', den=2, t=-.6)
    r = RS(4)
    for i in range(10): a = 36*i; c = V(r.uniform(6, 20)*math.sin(math.radians(a)), r.uniform(6, 20)*math.cos(math.radians(a)), r.uniform(6, 16)); o = f'eclat_{i+1}'; M.bone(o, 'x', c); M.box(o, o, (r.uniform(1, 2.2), r.uniform(2, 4.4), .7), c, fromE(r.uniform(-60, 60, 3)), 'k_clair', 'nsewud', 4)
    return M
# ===================================================================== foret : un cone cannele, trois lames en helice, un collier boulonne (la pointe vers -Z)
def foret():
    M = L(); M.bone('foret', None, (0, 0, 0)); M.bone('vent', None, (0, 0, 0)); n = 9
    for i in range(n): u = i/n; q = 4.9*(1-u)+.5; z = -1.6-26*u; [M.box(f'ame_{i+1}{j}', 'foret', (q*1.55, q*1.55, 26/n*1.12), (0, 0, z-26/n/2), rz(24*i+45*j), 'k_sombre' if i%2 else 'k_acier', 'nsewud', 3, t=.5*u) for j in range(2)]
    for h in range(3): P_ = [(q*math.sin(a), q*math.cos(a), -1.2-26.4*u) for u in np.linspace(0, 1, 15) for q, a in [(6.6*(1-u)**.92+.35, math.radians(120*h+400*u))]]; M.lame(f'helice_{h+1}', 'foret', P_, [3.4, 3.6, 3., 2.3, 1.5, .5], 1.0, lambda m: V(m[0]*.0, 0, 1)+norm(V(-m[1], m[0], 0.0001))*.55, -1 if 0 else 1, 2.6)
    M.lame('pointe', 'foret', [(0, 0, -25), (0, 0, -28), (0, 0, -32)], [2.6, 1.8, .3], 1.4, (1, 0, 0), 1, 2., True)
    for i in range(8): c = pol(45*i, 0, 6.2); c = V(c[0], -c[2], 0); M.box(f'collier_{i+1}', 'foret', (5.4, 2.6, 4.4), c+V(0, 0, .6), rz(-45*i), 'k_acier', 'nsewud', 3, t=.3*(i%2)); M.rivet(f'rivet_{i+1}', 'foret', c*1.18+V(0, 0, .6), V(c[0], c[1], 0), .7)
    M.rond('bague', 'foret', (0, 0, 3.4), (8.4, 8.4, 3.), I3, 'k_sombre', .24, 1)
    for h in range(2): P_ = [(q*math.sin(a), q*math.cos(a), 2-30*u) for u in np.linspace(0, 1, 13) for q, a in [(10.6*(1-u)+2.2, math.radians(180*h+300*u))]]; M.filet(f'vent_{h+1}', 'vent', P_, [.3, 2.4, 3.2, 2.4, .3], lambda m: V(m[0], m[1], 0.0001), 'k_air', 6., 3, croix=False)
    for i in range(6): o = f'etincelle_{i+1}'; M.bone(o, None, (0, 0, -30)); M.box(o, o, (.7, .7, 2.4), (0, 0, -30), I3, 'k_eti', 'nsewud', 4)
    return M
# ===================================================================== patin : une lame sous la semelle (y = 0 : le sol), pointe devant
def patin():
    M = L(); M.bone('patin', None, (0, 0, 0)); M.lame('lame', 'patin', [(0, 3.4, 8.4), (0, 1.5, 5.6), (0, 1.2, 0), (0, 1.3, -6), (0, 3.2, -10.4), (0, 7.6, -12.6)], [1.4, 2.8, 3., 3., 2.6, .4], 1.1, (1, 0, 0), 1, 2.6)
    M.rond('semelle', 'patin', (0, 3.4, -.2), (4.9, 1.6, 10.4), I3, 'k_sombre', .2, 1); [M.box(f'pilier_{i+1}', 'patin', (1.5, 2.4, 2.6), (0, 2.4, z), I3, 'k_acier', 'nsewud', 4) for i, z in enumerate((-3.6, 0, 3.6))]; [M.rivet(f'rivet_{i}{s_}', 'patin', (2.4*s_, 3.4, -3.4+3.2*i), (s_, 0, 0), .55) for i in range(3) for s_ in (1, -1)]
    M.lame('eperon', 'patin', [(0, 4.2, 5.4), (0, 6.8, 9.2), (0, 11, 10.6)], [2.6, 1.9, .3], 1.0, (1, 0, 0), 1, 2.4); [M.lame(f'aile_{s_}', 'patin', [(2.2*s_, 3.4, -1), (4.2*s_, 5., 3), (4.8*s_, 7.4, 7.6)], [2.4, 1.8, .3], .8, (.4*s_, 1, 0), s_, 2.4) for s_ in (1, -1)]
    M.bone('sillage', None, (0, 0, 6)); [M.box(f'sillage_{i+1}', 'sillage', (w, 22, 0), (x, y, 18), rx(-90)@ry(90*(i%2)), 'k_trait', 'n', 3) for i, (x, y, w) in enumerate(((0, 1.2, 2.4), (0, 1.2, 3.4), (1.6, 3.6, 1.4), (-1.6, 3., 1.2)))]
    for i in range(7): o = f'etincelle_{i+1}'; M.bone(o, None, (0, .8, 4)); t = .5+.12*(i%3); M.box(o, o, (t, t, t*2.4), (0, .8, 4), I3, 'k_eti', 'nsewud', 5)
    return M
# ===================================================================== fleur de lames : deux couronnes de petales a double tranchant autour d'un moyeu (face vers -Z)
def fleur():
    M = L(); M.bone('fleur', None, (0, 0, 0))
    for c_, (N, L_, w, z, a0, r0) in enumerate(((9, 33, 7.4, 0, 0, 3.4), (7, 21, 6., -2.6, 20, 2.6))):
        for i in range(N):
            a = a0+360/N*i; R_ = rz(-a); o = f'petale_{c_+1}_{i+1}'; M.bone(o, 'fleur', (0, 0, z), R_); q = lambda y, zz: tuple(V(0, 0, z)+R_@V(0, y, zz)); M.lame(o, o, [q(r0, 0), q(L_*.35, -2.2), q(L_*.72, -2.4), q(L_, 1.2)], [2.2, w, w*.86, .3], 1.7, tuple(R_@V(0, .0, 1)), 1, 3.4, True); M.box(o+'_nerf', o, (.9, L_*.55, 1.1), V(0, 0, z)+R_@V(0, L_*.34, -2.5), R_@rx(3), 'k_sombre', 'nsewud', 3)
    M.bone('moyeu', 'fleur', (0, 0, -4)); [M.box(f'moyeu_{j}', 'moyeu', (7.4, 6.4, 3.4), (0, 0, -3.6), rz(60*j), 'k_acier', 'nsewud', 3, t=.2*j) for j in range(3)]; M.rond('dome', 'moyeu', (0, 0, -5.8), (4.6, 4.6, 2.6), rz(45), 'k_sombre', .26, 1); [M.rivet(f'rivet_{i+1}', 'moyeu', (2.9*math.sin(1.047*i), 2.9*math.cos(1.047*i), -5.2), (0, 0, -1), .75) for i in range(6)]; M.lame('dard', 'moyeu', [(0, 0, -6), (0, 0, -9), (0, 0, -13)], [2.4, 1.6, .3], 1.2, (1, 0, 0), 1, 2.4, True)
    M.bone('disque', None, (0, 0, 1.6)); M.box('disque', 'disque', (74, 74, 0), (0, 0, 1.6), I3, 'k_disque', 'n', 2); M.bone('flash', None, (0, 0, -3)); M.box('flash', 'flash', (62, 62, 0), (0, 0, -3), I3, 'k_lueur', 'n', 1, rayons=9, dur=1.5)
    r = RS(9)
    for i in range(14): o = f'eclat_{i+1}'; M.bone(o, None, (0, 0, -2)); M.box(o, o, (1.1, 3.2, .6), (0, 0, -2), fromE(r.uniform(-60, 60, 3)), 'k_clair', 'nsewud', 4)
    return M
# ===================================================================== corps d'acier : des plaques et des lames sur un joueur debout (1 unite par pixel)
def armure():
    M = L(); B = M.bone; B('torse', None, (0, 24, 0)); B('tete', None, (0, 24, 0))
    for i in range(3): y = 22-3.3*i; [M.lame(f'cote_{i+1}{"d" if s_ > 0 else "g"}', 'torse', [(.3*s_, y-1.8, -2.9), (2.4*s_, y-.6, -3.1), (4.3*s_, y+1., -2.2)], [2.2, 2.6, 1.2], .8, (0, .25, -1), -s_, 1.8, t=.2*(i%2)) for s_ in (1, -1)]
    M.rond('plastron', 'torse', (0, 18.6, -2.3), (7.6, 9.4, 1.), I3, 'k_sombre', .2, 1); M.rond('dos', 'torse', (0, 18.6, 2.4), (7.6, 9.6, 1.), I3, 'k_sombre', .2, 1); M.rond('ceinture', 'torse', (0, 13, 0), (8.8, 2., 4.9), I3, 'k_acier', .16, 1); [M.rivet(f'boucle_{x}', 'torse', (x, 13, -2.6), (0, 0, -1), .6) for x in (-2.6, 0, 2.6)]
    for i in range(4): y = 22.6-2.6*i; M.lame(f'dorsale_{i+1}', 'torse', [(0, y, 2.6), (0, y+1.4, 5.0), (0, y+3.8, 6.8-.4*i)], [2.4, 1.8, .3], .9, (1, 0, 0), 1, 2.)
    for i in range(5): a = -60+30*i; c = pol(a, 30.4, 4.6); M.box(f'bandeau_{i+1}', 'tete', (2.6, 1.7, .8), c, ry(-a), 'k_acier', 'nsewud', 4, t=.3*(i%2))
    M.lame('front', 'tete', [(0, 29.8, -4.7), (0, 32.4, -5.2), (0, 35.6, -4.2)], [2., 1.8, .3], .9, (0, 0, -1), 1, 1.8, True); [M.lame(f'tempe_{s_}', 'tete', [(4.5*s_, 30, -2.4), (5.2*s_, 31.4, 1.6), (5.4*s_, 34, 5.6)], [1.8, 1.6, .3], .7, (s_, 0, 0), 1, 2.) for s_ in (1, -1)]
    for c, s_ in D2:
        b, a, j = f'bras_{c}', f'avant_bras_{c}', f'jambe_{c}'; B(b, None, (5*s_, 22, 0)); B(a, b, (6*s_, 18, 0)); B(j, None, (1.9*s_, 12, 0)); M.rond(b+'_epaule', b, (6.2*s_, 23.4, 0), (5.2, 2.6, 5.2), rz(-8*s_), 'k_acier', .22, 1)
        for i in range(3): M.lame(f'{b}_lame{i+1}', b, [(6.6*s_, 23.4-.8*i, -1.5+1.5*i), (9.0*s_, 24.8-.8*i, -1.8+1.7*i), (11.4*s_, 27.4-1.4*i, -2+2*i)], [2.2, 1.9, .3], .8, (0, .2, 1), s_, 2.)
        M.rond(a+'_brassard', a, (6*s_, 15.4, 0), (4.9, 5.8, 4.9), I3, 'k_acier', .16, 1); [M.box(f'{a}_bague{i}', a, (5.2, .9, 5.2), (6*s_, 13.1+4.6*i, 0), I3, 'k_sombre', 'nsewud', 4) for i in range(2)]; M.lame(a+'_lame', a, [(8.3*s_, 19.4, 0), (10.2*s_, 16.4, 0), (10.6*s_, 12.4, 0), (8.8*s_, 7.6, 0)], [.6, 3.0, 3.4, .3], 1.0, (0, 0, 1), -s_, 2.2); M.rond(a+'_main', a, (6*s_, 11.9, 0), (4.6, 2., 4.6), I3, 'k_clair', .2, 1)
        M.lame(a+'_pointe', a, [(6*s_, 11.4, 0), (6*s_, 8.4, 0), (6*s_, 4.4, 0)], [3., 2.4, .3], 1.0, (0, 0, 1), 1, 2.2, True)
        M.rond(j+'_genou', j, (1.9*s_, 6.8, -2.3), (3.4, 2.8, 1.4), I3, 'k_acier', .24, 1); M.lame(j+'_tibia', j, [(1.9*s_, 7.4, -2.6), (1.9*s_, 4.4, -2.9), (1.9*s_, .8, -2.7)], [2.8, 2.6, 1.6], .9, (0, 0, -1), 1, 2., True); M.lame(j+'_mollet', j, [(2.6*s_, 7.8, 2.1), (3.6*s_, 5.4, 4.2), (4.0*s_, 1.6, 4.8)], [1.8, 2., .3], .8, (1, 0, -.4*s_), 1, 2.)
    return M
# ===================================================================== gestes
def griffe(t):
    g = G(t); u = t/.45; g.tourne('griffes', 0, -76+150*snap(u*1.25), 0); k = max(.02, snap(t/.05)*(1-sm(.33, .45, t)))
    for i in range(5): o = f'doigt_{i+1}'; g.taille(o, k)
    for i in range(9): o = f'eclat_{i+1}'; a = math.radians(70-10*i); g.bouge(o, 16*u*sin(a), 5*u-14*u*u, -16*u*cos(a)); g.taille(o, max(.02, snap(t/.08)*(1-sm(.24, .44, t))))
    return g.fin()
def x_file(t):
    g = G(t); L_ = .4
    for i in range(10): o = f'eclat_{i+1}'; v = (t/L_+.618*i)%1; g.bouge(o, 0, 0, 16*v); g.tourne(o, 360*v*(1 if i%2 else -1), 0, 360*v); g.taille(o, max(.02, sin(math.pi*v)))
    return g.fin()
def fore(t):
    g = G(t); L_ = .4; g.tourne('foret', 0, 0, 1080*t/L_); g.tourne('vent', 0, 0, -720*t/L_)
    for i in range(6): v = (t/L_*1+.618*i)%1; a = 2.1*i; o = f'etincelle_{i+1}'; g.bouge(o, 13*v*cos(a), 13*v*sin(a), 9*v); g.tourne(o, 0, 0, 90*i); g.taille(o, max(.02, 1-v))
    return g.fin()
def glisse(t):
    g = G(t); L_ = .3; g.taille('sillage', 1+.2*sin(2*math.pi*t/L_), 1, 1+.15*sin(4*math.pi*t/L_))
    for i in range(7): v = (t/L_+.618*i)%1; o = f'etincelle_{i+1}'; g.bouge(o, 3.2*v*sin(2.4*i), 7*v-8*v*v+1.2*(i%3)*v, 15*v); g.taille(o, max(.02, 1-v))
    return g.fin()
def eclot(t):
    """en bouton pendant .4 s, puis la fleur s'ouvre d'un coup (le choc)"""
    g = G(t); u = max(0, t-.4); o = snap(u/.13) if u > 0 else 0; ferme = 1-o; fin = max(.02, 1-sm(.72, .9, t)); g.tourne('fleur', 0, 0, 200*t+700*u*(1 if u > 0 else 0)*(1-.4*u)); g.bouge('fleur', 0, 0, -6*sm(0, .36, t)); g.taille('fleur', (.45+.25*sm(0, .3, t)+.36*o)*fin)
    for c_, N in enumerate((9, 7)):
        for i in range(N): g.tourne(f'petale_{c_+1}_{i+1}', -(80-6*c_)*ferme+9*sin(9*u)*o*math.exp(-6*u), 0, 0)
    g.taille('disque', max(.02, (.4+.8*snap(u/.16))*(1-sm(.62, .84, t))) if u > 0 else .02); g.tourne('disque', 0, 0, -900*u); g.taille('flash', max(.02, 1.2*snap(u/.06)*(1-sm(.44, .66, t))) if u > 0 else .02); R_ = np.random.RandomState(3)
    for i in range(14): v = R_.uniform(-1, 1, 3); n = f'eclat_{i+1}'; a = 26*i; q = 1-(1-min(1, u/.5))**2; g.bouge(n, 44*q*sin(math.radians(a)), 44*q*cos(math.radians(a))-24*u*u, -10*q*(1+v[2])); g.tourne(n, *(v*700*u)); g.taille(n, max(.02, 1-sm(.6, .9, t)) if u > 0 else .02)
    return g.fin()
anim = lambda **k: (lambda: {n: anime(*v) for n, v in k.items()})
MODELES = dict(blade_claws=(griffes, 512, anim(griffe=(.45, False, griffe, 20)), CLAIR), blade_cross=(grand_x, 512, anim(file=(.4, True, x_file, 15)), CLAIR), blade_drill=(foret, 512, anim(fore=(.4, True, fore, 20)), CLAIR), blade_skates=(patin, 256, anim(glisse=(.3, True, glisse, 20)), CLAIR), blade_daisy=(fleur, 512, anim(eclot=(.9, False, eclot, 20)), CLAIR), blade_armor=(armure, 512, lambda: {}, CLAIR))
