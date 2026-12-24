"""La troisieme forme du caoutchouc : le poing a ressort, le grand poing a pistons, le choc, l'onde au sol, la jambe a ressorts, le corps gonfle, l'explosion, les gantelets. Caoutchouc rose, laque prune, vapeur."""
from formes import *
import formes
NOI = hx('07050c 130d1e 241936 3e2d58 64508a a290c4 ece2fa'); CAO = hx('4c0a1e 82183a b83058 e25884 f88cac ffc2d2 fff0f4'); VAP = hx('b8788c d8a0b0 ecc4ce f8dee4 fff0f3 fffafb'); BRA = hx('6a0a18 b41e28 f04a38 ff944c ffcc80 fff2cc ffffff')
Y.update(x_laque=(NOI, 1, 'laque'), x_caout=(CAO, 1, 'caout'), x_toile=(CAO, 1, 'toile'), x_vif=(BRA, 1, 'vif'), x_vapeur=(VAP, .40, 'vapeur'), x_filet=(VAP, .52, 'filet'), x_filetr=(CAO, .58, 'filet'), x_plan=(VAP, .56, 'plan'), x_planr=(CAO, .62, 'plan'), x_lueur=(BRA, .80, 'lueur'), x_lueurv=(VAP, .80, 'lueur'), x_fente=(BRA, .92, 'filet'), x_cercle=(VAP, .85, 'cercle2'), x_cercler=(CAO, .85, 'cercle2'), x_coque=(VAP, .20, 'coque'), x_sceau=(CAO, .92, 'sceau'))
range_('x_', ('x_laque', 'x_caout', 'x_toile'))
AVANT_MOTIF = formes.motif
def motif(k, x, y, r_, an, n2):
    """le sceau de la 3e forme : une spirale de ressort, des chevrons qui poussent vers le dehors"""
    if k != 'ressort': return AVANT_MOTIF(k, x, y, r_, an, n2)
    al = np.zeros(x.shape); s = np.full(x.shape, .55); dg_ = np.degrees(an) % 360
    def met(m_, a, c): nonlocal al, s; al = np.where(m_, np.maximum(al, a), al); s = np.where(m_, c, s)
    met(r_ < .985, .12, .28); met((r_ > .955) & (r_ < .985), .95, .95); met((r_ > .90) & (r_ < .914), .75, .8); q = (r_-.10)/.42-an/(2*math.pi); w = np.abs((q*3.5 % 1)-.5); met((w > .40) & (r_ > .10) & (r_ < .52), .92, .9); met((w > .30) & (w < .34) & (r_ > .10) & (r_ < .52), .5, .6); met((r_ > .52) & (r_ < .545), .9, .95)
    c = np.abs(((dg_+7.5) % 15)-7.5)/7.5; [met((np.abs(r_-(R_-.055*c)) < e) & (c < .80) & (r_ > .56), a_, s_) for R_, e, a_, s_ in ((.66, .013, .7, .6), (.76, .016, .85, .78), (.87, .019, .95, .95))]; met(r_ < .075, .95, 1.)
    return al, s
formes.motif = motif
AVANT_X = pm.paint
def paint(b, f, X):
    m = b.mat
    if m not in Y or Y[m][2] not in ('laque', 'caout', 'toile', 'vapeur'): return AVANT_X(b, f, X)
    R, A_, g = Y[m]; p = b.p; sd = seed(b.name)+ord(f); U, W, w, h = X['U'], X['V'], X['w'], X['h']; sh = U.shape; n = X['n']; M_ = len(R)-1; px = 1/b.den+.02; t = p.get('t', 0.); eS, eT, eB = np.minimum(U, w-U), W, h-W; k = W/max(h, .1); aot = np.clip((X['ao']-.14)/.64, 0, 1); n2 = vn(U, W, 1.5, sd)-.5; ny = float(n[1]); un = np.ones(sh); petit = min(w, h) < 1.1; ombre = 1.0*max(ny, 0)-1.1*max(-ny, 0)-.35*abs(n[0]); non = np.zeros(sh)
    if g == 'laque':                                                    # caoutchouc noirci et poli : un reflet oblique, l'arete claire, un peu de rose qui remonte d'en bas
        s = 1.6+t+ombre*1.1+(.5-k)*1.0+.35*n2; re = np.abs((U*.75+W*.95+sd % 5) % 8.5-2.2); s = s if w*h < 7 else np.where(re < .45, s+2.0, np.where(re < .9, s+.8, s)); s = s if petit else np.where(eT < px, s+1.7, np.where(eB < px, s-.3, np.where(eS < px, s+.7, s))); col = rampe(R, np.clip(s*(.68+.32*aot), 0, M_)); ro = np.clip((k-.62)/.38, 0, 1)*(0 if petit else .42)*(1 if ny < .5 else 0); return col*(1-ro[..., None])+rampe(CAO, np.full(sh, 2.0))*ro[..., None], un, np.full(sh, float(p.get('gl', 0)))
    if g == 'caout':                                                    # caoutchouc tendu : mat, des plis en travers
        q = X['lz'] if f not in 'ns' else X['ly']; z = (q/2.6+40) % 1; s = 3.1+t+ombre*.9+(.5-k)*.6+.5*n2; s = s if petit else np.where(z < .16, s-.9, np.where(z < .36, s+.55, s)); s = s if petit else np.where(eT < px, s+.7, np.where(eB < px, s-.6, s)); return rampe(R, np.clip(s*(.64+.36*aot), 0, M_)), un, np.full(sh, float(p.get('gl', 0)))
    if g == 'toile':                                                    # la peau du ballon : des panneaux cousus, bombes, plus clairs au milieu
        x, y = (2*U-w)/w, (2*W-h)/h; bo = np.clip(1-np.maximum(np.abs(x), np.abs(y))**3, 0, 1); d = np.minimum(eS, np.minimum(eT, eB)); s = 2.5+t+ombre*1.0+1.0*bo+.5*n2+.35*(((sd % 7)-3)/3); s = np.where(d < px, s-1.5, np.where(d < px*2.1, s-.5, s)); pt = (np.abs(((U if w > h else W)*.62+40) % 1-.5) < .22) & (d > px*2.1) & (d < px*3.3); s = np.where(pt, s+1.5, s); re = np.hypot(x+.42, (y+.44)*1.3) < .20; s = np.where(re, s+1.1, s); return rampe(R, np.clip(s*(.62+.38*aot), 0, M_)), un, np.full(sh, float(p.get('gl', 0)))
    s = M_*.62+t+.9*max(ny, 0)-.9*max(-ny, 0)+1.*n2+(.5-k)*.7; return rampe(R, np.clip(s, 0, M_)), np.clip(A_*(1.04+.5*n2), 0, 1), un
pm.paint = paint
class R_(N):
    def ressort(s, n, bone, A, B, r0, r1, tours, ep, mat, pans=9, phase=0., **p):
        """un ressort de A a B, de rayon r0 puis r1"""
        A, B = V(*A), V(*B); d = norm(B-A); x = norm(np.cross(d, (.13, 1, .21))); y = np.cross(d, x); K_ = int(tours*pans); q = lambda k: A+(B-A)*k/K_+(x*math.cos(2*math.pi*k/pans+phase)+y*math.sin(2*math.pi*k/pans+phase))*(r0+(r1-r0)*k/K_)
        for k in range(K_): s.bar(f'{n}_{k+1}', bone, q(k), q(k+1), ep, ep, mat, up=tuple(d), ext=ep*.32, **p)
    def collier(s, n, bone, c, F, R, larg, ep, mat, N_=10, a0=0., **p):
        """un anneau plein de N_ plaques autour de l'axe Z du repere F"""
        c = V(*c); L = 2*R*math.tan(math.pi/N_)
        for i in range(N_): Q = F@rz(a0+360/N_*i); s.box(f'{n}_{i+1}', bone, (L*1.02, ep, larg), c+Q@V(0, R-ep/2, 0), Q, mat, 'nsewud', 4, **{**p, 't': p.get('t', 0)+.25*(i%2)})
    def nuage(s, n, bone, c, t, graine, mat='x_vapeur', k=3, **p):
        """une bouffee de vapeur : des blocs ronds transparents"""
        r = RS(graine); p = {'den': 1 if t > 17 else 2 if t > 7 else 3, **p}; [s.rond(f'{n}_{j}', bone, V(*c)+V(*r.uniform(-.34, .34, 3))*t*(j > 0), t*(1 if j == 0 else r.uniform(.5, .72)), fromE(r.uniform(-40, 40, 3)), mat, .28, 1, t=.3*r.uniform(-1, 1), bord=0, **p) for j in range(k)]
AR = lambda z: (0, 0, z)
def poing_file():
    """le poing qui file (l'avant est -Z) : laque prune, clous de braise, une manchette de caoutchouc, son ressort, des anneaux d'air et un sillage"""
    M = R_(); B = M.bone; B('poing', None, (0, 0, 0)); M.poing('poing', 'poing', 'x_laque'); [M.box(f'clou_{i}', 'poing', (2.2, 1.5, 2.2), (x, 7.4-.2*abs(i-1.5), -2.4), ry(45), 'x_vif', 'nsewud', 4, t=.4) for i, x in enumerate((-5.7, -1.9, 1.9, 5.7))]; M.collier('manchette', 'poing', AR(18.6), I3, 8.2, 4.4, 2.2, 'x_caout', 10, t=.4); M.collier('bague', 'poing', AR(22), I3, 6.9, 2.2, 2., 'x_laque', 10, 18); [M.box(f'rivet_{i}', 'poing', (1.6, 1., 1.6), rz(72*i)@V(0, 8.5, 18.6), rz(72*i)@ry(45), 'x_vif', 'nsewud', 4) for i in range(5)]
    B('ressort', None, AR(22)); M.ressort('ressort', 'ressort', AR(22), AR(50), 5.2, 3.0, 6, 1.9, 'x_caout', t=.3)
    B('sillage', None, AR(20)); [M.filet(f'sillage_{j}', 'sillage', [tuple(V(q*math.sin(a+u*2.2), q*math.cos(a+u*2.2), 14+70*u)) for u in np.linspace(0, 1, 7) for q in [9.5-4*u]], [.4, 5.4, 5.8, 3.6, .3], lambda m: V(m[0], m[1], .001), 'x_filetr' if j%2 else 'x_filet', 4.6, 2, croix=False) for j, a in enumerate(2*math.pi*np.arange(4)/4)]
    [M.langue(f'souffle_{i+1}', None, [tuple(rz(a)@V(0, 7.4, -9)), tuple(rz(a)@V(0, 11.2, 1)), tuple(rz(a)@V(0, 12.6, 12)), tuple(rz(a)@V(0, 11.2, 24))], [4.4, 6.4, 4.4, .3], tuple(rz(a)@V(1, 0, 0)), 'x_plan' if i%2 else 'x_planr', croix=.5, den=2, ep=.5) for i, a in enumerate(range(0, 360, 60))]
    for i, (z, q) in enumerate(((-8, 32), (6, 36), (20, 40))): o = f'anneau_{i+1}'; B(o, None, AR(z)); M.box(o, o, (q, q, 0), AR(z), I3, 'x_cercler' if i%2 else 'x_cercle', 'n', 2)
    for i in range(6): o = f'vapeur_{i+1}'; c = pol(137.5*i, 0, 5); c = V(c[0], c[2], 26); B(o, None, c); M.nuage(o, o, c, 6.4, 30+i, k=2)
    return M
def grand_poing():
    """le grand poing (vers -Z) : plaques, quatre pistons, un gros ressort double, la culasse qui souffle ; il se tasse en se chargeant"""
    M = R_(); B = M.bone; B('bras', None, (0, 0, 0)); B('poing', 'bras', (0, 0, 0)); M.poing('poing', 'poing', 'x_laque', k=1.62); [M.box(f'clou_{i}', 'poing', (3.8, 2.4, 3.8), (x, 11.8-.4*abs(i-1.5), -4), ry(45), 'x_vif', 'nsewud', 3, t=.4) for i, x in enumerate((-9.2, -3.1, 3.1, 9.2))]
    [M.rond(f'plaque_{l}', 'poing', (11.6*l, 1.4, 6.4), (2.6, 13, 13), rz(-6*l), 'x_caout', .26, 1, t=.3) for l in (1, -1)]; M.rond('plaque_h', 'poing', (0, 10.4, 8), (15, 2.6, 11), I3, 'x_caout', .26, 1, t=.5); M.collier('manchette', 'poing', AR(29.6), I3, 13.4, 6.4, 3.4, 'x_caout', 12, t=.4); M.collier('bague', 'poing', AR(34.4), I3, 11.6, 3.4, 3., 'x_laque', 12, 15); [M.box(f'rivet_{i}', 'poing', (2.6, 1.4, 2.6), rz(60*i)@V(0, 13.8, 29.6), rz(60*i)@ry(45), 'x_vif', 'nsewud', 3) for i in range(6)]
    B('ressort', 'bras', AR(35)); M.ressort('ressort', 'ressort', AR(35), AR(74), 9.4, 9.4, 5, 3.0, 'x_caout', 11, t=.3); M.ressort('ressort_b', 'ressort', AR(35), AR(74), 5., 5., 7, 1.9, 'x_laque', 8, 1., t=1.2)
    B('pistons', 'bras', AR(56)); [M.box(f'piston_{i}{"ab"[j]}', 'pistons', (3.4-1.1*j, 3.4-1.1*j, 17), rz(90*i+45)@V(0, 12.4, 45+15*(1-j)), rz(90*i+45), 'x_laque' if j == 0 else 'x_vif', 'nsewud', 3, t=.4*(1-j)) for i in range(4) for j in range(2)]
    B('culasse', 'bras', AR(78)); M.collier('culasse', 'culasse', AR(78), I3, 14.4, 9, 5, 'x_laque', 12, t=.2); M.collier('culasse_b', 'culasse', AR(84), I3, 12.4, 4, 4, 'x_caout', 12, 15, t=.2); M.rond('fond', 'culasse', AR(78), (18, 18, 6), rz(45), 'x_laque', .2, 1); [M.box(f'event_{i}', 'culasse', (4.4, 3, 4.4), rz(60*i+30)@V(0, 14.6, 79), rz(60*i+30), 'x_vif', 'nsewud', 3, t=-.4) for i in range(6)]
    [M.langue(f'jet_{i+1}', 'culasse', [tuple(rz(a)@V(0, 15, 80)), tuple(rz(a)@V(0, 24, 84)), tuple(rz(a)@V(0, 32, 92)), tuple(rz(a)@V(0, 36, 104))], [6, 8, 6, .4], tuple(rz(a)@V(1, 0, 0)), 'x_plan', croix=.7, den=2, ep=.7) for i, a in enumerate(range(30, 390, 60))]
    B('coeur', 'bras', (0, 0, -6)); [M.box(f'coeur_{j}', 'coeur', (64, 64, 0), (0, 0, -6), (I3, ry(90), rx(90))[j], 'x_lueur', 'n', 1, rayons=8, dur=1.6) for j in range(3)]
    for i, (z, q) in enumerate(((-16, 56), (4, 64), (26, 72), (50, 78))): o = f'anneau_{i+1}'; B(o, None, AR(z)); M.box(o, o, (q, q, 0), AR(z), I3, 'x_cercler' if i%2 else 'x_cercle', 'n', 1.5)
    [M.langue(f'souffle_{i+1}', None, [tuple(rz(a)@V(0, 11, -20)), tuple(rz(a)@V(0, 18, -4)), tuple(rz(a)@V(0, 21, 18)), tuple(rz(a)@V(0, 18, 44))], [7, 10, 7, .4], tuple(rz(a)@V(1, 0, 0)), 'x_plan' if i%2 else 'x_planr', croix=.5, den=1.5, ep=.7) for i, a in enumerate(range(0, 360, 45))]
    B('sillage', None, AR(40)); [M.filet(f'sillage_{j}', 'sillage', [tuple(V(q*math.sin(a+u*2.4), q*math.cos(a+u*2.4), 34+120*u)) for u in np.linspace(0, 1, 9) for q in [16-7*u]], [.4, 8, 9, 6, .3], lambda m: V(m[0], m[1], .001), 'x_filetr' if j%2 else 'x_filet', 7., 1.5, croix=False) for j, a in enumerate(2*math.pi*np.arange(4)/4)]
    for i in range(8): o = f'vapeur_{i+1}'; a = 137.5*i; c = rz(a)@V(0, 11, 60); B(o, None, c); M.nuage(o, o, c, 11, 50+i, k=2)
    return M
def chocs():
    """le choc d'un poing (rayon 20) ; l'anneau d'un bond ; les etoiles d'un etourdi"""
    M = R_(); B = M.bone; r = RS(7); B('flash', None, (0, 0, 0)); M.etincelle('flash', 'flash', (0, 0, 0), 54, 'x_lueur', 1, 8); B('cercle', None, (0, 0, 0)); M.box('cercle', 'cercle', (46, 46, 0), (0, 0, 0), I3, 'x_cercle', 'n', 2); B('cercle_b', None, (0, 0, 0)); M.box('cercle_b', 'cercle_b', (40, 40, 0), (0, 0, 0), ry(90), 'x_cercler', 'n', 2); B('dome', None, (0, 0, 0)); M.sphere('dome', 'dome', (0, 0, 0), 15, 'x_coque', 5, 10, 2, arete=1); B('jets', None, (0, 0, 0)); M.etoile('jet', 'jets', 12, 4, 20, 7, 'x_planr', 5); M.etoile('jetb', 'jets', 10, 3, 14, 6, 'x_plan', 9)
    for i in range(12): y = 1-2*(i+.5)/12; q = math.sqrt(1-y*y); d = pol(137.5*i, y, q); o = f'miette_{i+1}'; B(o, None, d*5); M.rond(o, o, d*5, r.uniform(1.6, 3.), fromE(r.uniform(-60, 60, 3)), 'x_caout' if i%3 else 'x_laque', .24, 1, t=.4)
    for i in range(7): y = 1-2*(i+.5)/7; q = math.sqrt(1-y*y); d = pol(137.5*i+60, y, q); o = f'bouffee_{i+1}'; B(o, None, d*6); M.nuage(o, o, d*6, 8, 70+i, k=3)
    B('bond', None, (0, 0, 0)); M.box('bond', 'bond', (46, 46, 0), (0, 1, 0), rx(90), 'x_cercle', 'n', 2); B('bond_b', None, (0, 0, 0)); M.cercle('bond_b', 'bond_b', 15, 3, [4, 5, 5, 4], 'x_filetr', pas=6., face='cote', den=2)
    for i in range(8): a = 45*i+10; c = pol(a, 2, 12); o = f'souffle_{i+1}'; B(o, None, c); M.nuage(o, o, c, 6, 90+i, k=2)
    B('ronde', None, (0, 0, 0)); M.ressort('spire', 'ronde', (0, 0, 0), (0, 5, 0), 3.4, .8, 2.4, .9, 'x_caout', 9, t=.8)
    for i in range(4):
        a = 90*i; c = pol(a, 1.6, 9); o = f'etoile_{i+1}'; B(o, 'ronde', c); [M.box(f'{o}_{j}', o, (2.9, 2.9, 1.2-.1*j), c, rz(45*j), 'x_vif', 'nsewud', 4, t=-.9) for j in range(2)]; M.box(o+'_l', o, (9, 9, 0), c, I3, 'x_lueur', 'n', 2, rayons=4)
    return M
def onde_sol():
    """l'ecrasement (rayon 120, soit 7,5 blocs) : le sceau du ressort, des fissures de braise, trois murs d'air, des jets de vapeur, des eclats"""
    M = R_(); B = M.bone; r = RS(12); B('sceau', None, (0, 0, 0)); M.box('sceau', 'sceau', (240, 240, 0), (0, .5, 0), rx(90), 'x_sceau', 'n', 1, motif='ressort'); B('flash', None, (0, 6, 0)); M.etincelle('flash', 'flash', (0, 6, 0), 130, 'x_lueur', .6, 10)
    for i in range(9):
        a = 40*i+r.uniform(-8, 8); o = f'fente_{i+1}'; B(o, None, (0, 0, 0)); P_ = [tuple(pol(a+q, 1.1, d)) for q, d in zip(r.uniform(-7, 7, 7)*[0, 1, -1, 1, -1, 1, .5], np.linspace(8, r.uniform(78, 112), 7))]; M.filet(o, o, P_, [7, 8, 6, 4.4, 3, .4], (.02, 1, .02), 'x_fente', 6., 1.5, croix=False, noyau=.6); j = 3; b = a+(-1)**i*24; c = P_[j]; M.filet(o+'_b', o, [c, tuple(pol(b, 1.1, 74)), tuple(pol(b+6, 1.1, 96))], [4, 3.4, .3], (.02, 1, .02), 'x_fente', 6., 1.5, croix=False, noyau=.6)
    for j, (R, l, m) in enumerate(((58, 22, 'x_filet'), (86, 18, 'x_filetr'), (112, 14, 'x_filet'))): o = f'mur_{j+1}'; B(o, None, (0, 0, 0)); M.cercle(o, o, R, l*.42, [l*.9, l, l*.9, l], m, pas=15., face='cote', den=1); M.box(o+'_s', o, (2*R+10, 2*R+10, 0), (0, 1.4+.2*j, 0), rx(90), 'x_cercle' if j%2 else 'x_cercler', 'n', .8)
    for i in range(16): a = 22.5*i+r.uniform(-5, 5); q = (40, 66)[i%2]; H = r.uniform(26, 48); M.langue(f'gerbe_{i+1}', None, [tuple(pol(a, .4, q)), tuple(pol(a+3, H*.45, q+8)), tuple(pol(a-3, H*.8, q+15)), tuple(pol(a+2, H, q+26))], [13, 15, 9, .4], pol(a+90, 0, 1), 'x_plan' if i%2 else 'x_planr', croix=.7, den=1, ep=1.)
    for i in range(14): a = 25.7*i+9; c = pol(a, 5, 34+7*(i%3)); o = f'vapeur_{i+1}'; B(o, None, c); M.nuage(o, o, c, 16+3*(i%3), 110+i, k=3)
    for i in range(14): a = 137.5*i; c = pol(a, 3, 16+5*(i%4)); o = f'eclat_{i+1}'; B(o, None, c); M.rond(o, o, c, r.uniform(4, 8), fromE(r.uniform(-60, 60, 3)), 'x_caout' if i%3 == 0 else 'x_laque', .22, 1, t=.3)
    return M
def jambe():
    """la jambe qui fait le tour : un maillon de 16 (vers -Z), la botte (la semelle vers le bas, la pointe vers +X, dans le sens du coup), l'arc de vent derriere elle (rayon 76, echelle 4)"""
    M = R_(); B = M.bone; r = RS(5); B('maillon', None, (0, 0, 0)); [M.box(f'maillon_{j}', 'maillon', (5.6, 5.6, 16), AR(-8), rz(45*j), 'x_caout', 'ewud', 3, t=.3*j) for j in range(2)]; M.ressort('spire', 'maillon', AR(0), AR(-16), 5.4, 5.4, 2, 1.7, 'x_laque', 10, t=.9); M.collier('joint', 'maillon', AR(-.6), I3, 5.4, 2.4, 2., 'x_laque', 8, t=.4)
    B('pied', None, (0, 0, 0)); q = lambda n, c, T_, mat='x_laque', R=I3, **p: M.rond(n, 'pied', c, T_, R, mat, .26, 1, **p); q('cheville', (0, 0, -4), (12, 13, 9), 'x_caout', t=.3); M.collier('cheville_b', 'pied', AR(-8.6), I3, 8.2, 3, 2.4, 'x_vif', 10); q('cou', (0, 0, -14), (14, 15, 12)); q('dessus', (5, 0, -21), (24, 15, 9), t=.2); q('pointe', (18.4, 0, -21.6), (9, 16, 10), 'x_caout', t=.6); q('talon', (-8.6, 0, -20), (6, 13, 11), t=-.2); q('semelle', (4.4, 0, -27.4), (35, 17.4, 4), 'x_caout', t=-.3); [M.box(f'crampon_{i}', 'pied', (4, 14, 2.6), (-9+8*i, 0, -30), I3, 'x_vif', 'nsewud', 3, t=-.2) for i in range(4)]; [M.box(f'clou_{i}', 'pied', (2.6, 2.6, 1.6), (22.8, y, -21), ry(90)@rz(45), 'x_vif', 'nsewud', 4) for i, y in enumerate((-5, 0, 5))]
    B('halo', None, (6, 0, -20)); [M.box(f'halo_{j}', 'halo', (62, 62, 0), (6, 0, -20), (I3, rx(90))[j], 'x_lueur', 'n', 1, rayons=8, dur=1.8, t=-.5) for j in range(2)]; [M.langue(f'vent_{i+1}', None, [(14, y, -21+z), (-4, y*1.5, -21+z*1.4), (-24, y*1.7, -21+z*1.5), (-46, y*1.4, -21+z)], [8, 10, 7, .4], (0, 1, .2), 'x_plan' if i%2 else 'x_planr', croix=.6, den=2, ep=.7) for i, (y, z) in enumerate(((9, 4), (9, -5), (-9, 4), (-9, -5), (0, 9)))]
    B('arc', None, (0, 0, 0))
    for j, (R, y, l, a1, m) in enumerate(((76, 0, 12, 104, 'x_filetr'), (71, 2.4, 9, 86, 'x_filet'), (62, 0, 10, 74, 'x_filet'), (50, -1, 8, 62, 'x_filetr'), (36, 0, 6, 50, 'x_filet'))): M.cercle(f'arc_{j}', 'arc', R, y, [.3, l*.45, l*.8, l, l*.9], m, -a1, -3, 6., 'cote' if j%2 == 0 else 'haut', 2, noyau=.6)
    [M.plan(f'nappe_{j}', 'arc', [([tuple(pol(a, y, q)) for a in np.linspace(-78+8*j, -4, 9)], [.4, 3, 6, 9, 10, 10])], tuple(pol(-40, y, q)), rx(-90), 'x_plan' if j else 'x_planr', den=1.5) for j, (q, y) in enumerate(((66, 1.2), (52, -.6)))]
    return M
def ballon():
    """le corps gonfle (49 de haut, la tete du joueur posee sur le col) : des panneaux cousus, des sangles laquees, une grosse valve, des bras et des jambes a ressort"""
    M = R_(); B = M.bone; r = RS(3); B('corps', None, (0, 4, 0)); C = (0, 25, 0); M.sphere('peau', 'corps', C, 20, 'x_toile', 9, 18, 3)
    for i in range(22): a = 360/22*i; L = 2*20.9*math.tan(math.pi/22); M.box(f'ceinture_{i}', 'corps', (L*1.02, 5.2, 1.8), V(*C)+pol(a, -1, 20.5), ry(-a), 'x_laque', 'nsewud', 3, t=.25*(i%2)); (i%2 == 0) and M.box(f'clou_{i}', 'corps', (2.2, 2.2, 1.4), V(*C)+pol(a, -1, 21.7), ry(-a)@rz(45), 'x_vif', 'nsewud', 4)
    for l in (1, -1):
        for i in range(22):
            a = -96+192/21*i; e = math.radians(a); D_ = V(.40*l*math.cos(e*.9), math.cos(e)*1., math.sin(e)); D_ = norm(D_); T_ = norm(np.cross((l*.92, 0, 0), D_)); F = np.stack([np.cross(T_, D_), T_, D_], 1); L = 20.6*math.radians(192/21)*1.12
            if D_[1] > -.62: M.box(f'sangle_{l}_{i}', 'corps', (4.2, L, 1.5), V(*C)+D_*20.5, F, 'x_laque', 'nsewud', 3, t=.25*(i%2))
    B('valve', 'corps', (0, 24, -21)); M.collier('valve', 'valve', (0, 24, -22), I3, 6.2, 4, 2.6, 'x_laque', 10, t=.6); M.rond('valve_f', 'valve', (0, 24, -21.4), (9.4, 9.4, 3), rz(22), 'x_caout', .2, 1, t=.5); [M.box(f'valve_r{i}', 'valve', (1.7, 8.8, 1.6), (0, 24, -23.4), rz(60*i), 'x_vif', 'nsewud', 4, t=.3) for i in range(3)]; M.rond('valve_c', 'valve', (0, 24, -24.4), 2.8, rz(45), 'x_laque', .24, 1, t=1.)
    B('col', 'corps', (0, 44, 0)); M.collier('col', 'col', (0, 44.6, 0), rx(-90), 7.4, 3.4, 3.4, 'x_laque', 10, t=.4); M.collier('col_b', 'col', (0, 46.4, 0), rx(-90), 6.4, 2., 2.4, 'x_caout', 10, 18, t=.4)
    for l, d in ((1, 'd'), (-1, 'g')):
        o = f'bras_{d}'; B(o, 'corps', (17*l, 31, -2)); M.collier(f'epaule_{d}', o, (17.4*l, 31, -2), ry(90*l)@rx(8), 6.4, 4, 3, 'x_laque', 10, t=.4); M.ressort(f'bras_{d}', o, (17*l, 31, -2), (30*l, 23, -8), 3.8, 3.8, 4, 1.7, 'x_caout', 9, t=.3); B(f'main_{d}', o, (30*l, 23, -8)); M.poing(f'main_{d}', f'main_{d}', 'x_laque', c=(32.4*l, 20.4, -15), k=.74, F=ry(-14*l)); M.collier(f'manchette_{d}', f'main_{d}', V(32.4*l, 20.4, -15)+ry(-14*l)@V(0, 0, 13), ry(-14*l), 6.4, 3.4, 2, 'x_caout', 10, t=.5); [M.box(f'main_{d}_clou{i}', f'main_{d}', (1.8, 1.4, 1.8), V(32.4*l, 20.4, -15)+ry(-14*l)@V(x, 5.6, -2), ry(45), 'x_vif', 'nsewud', 4) for i, x in enumerate((-4.2, -1.4, 1.4, 4.2))]
        o = f'jambe_{d}'; B(o, None, (8.4*l, 9, 0)); M.ressort(f'jambe_{d}', o, (8.4*l, 9, 0), (9.4*l, 3, 0), 3.8, 4., 2.4, 1.7, 'x_caout', 9, t=.3); M.rond(f'botte_{d}', o, (9.6*l, 2.6, -1.8), (9, 5.2, 13), ry(-8*l), 'x_laque', .27, 1, t=.2); M.rond(f'bout_{d}', o, (10.4*l, 2.8, -7.4), (9.4, 4.6, 4.4), ry(-8*l), 'x_caout', .27, 1, t=.6); M.rond(f'semelle_{d}', o, (9.7*l, .6, -2), (10, 1.3, 14), ry(-8*l), 'x_caout', .2, 1, t=-.6)
    for i, (x, y) in enumerate(((9, 36), (-9, 36), (0, 29))):
        o = f'soupape_{i+1}'; c = V(x, y, 0); D_ = norm(V(x*.055, (y-25)*.05, .8)); q = V(*C)+D_*20; F = frame_zy(D_, (0, 1, 0)); B(o, 'corps', q); M.collier(o, o, q+D_*1.6, F, 3.2, 4, 1.5, 'x_laque', 8, t=.6); M.box(o+'_c', o, (3, 3, 3.4), q+D_*1.4, F, 'x_vif', 'nsewud', 4)
        for j in range(2): e = f'jet_{2*i+j+1}'; p0 = q+D_*(5+2*j); B(e, 'corps', p0); M.nuage(e, e, p0, 5.4, 140+2*i+j, k=2)
    B('coque', 'corps', C); M.sphere('coque', 'coque', C, 24.5, 'x_coque', 6, 12, 2, arete=1); return M
def explosion():
    """le ballon eclate (rayon 120, soit 7,5 blocs) : une etoile, une coque d'air, trois couronnes, des langues, des lambeaux de caoutchouc, de grosses bouffees"""
    M = R_(); B = M.bone; r = RS(21); B('flash', None, (0, 8, 0)); M.etincelle('flash', 'flash', (0, 8, 0), 210, 'x_lueur', .4, 12); B('coque', None, (0, 6, 0)); M.sphere('coque', 'coque', (0, 6, 0), 84, 'x_coque', 7, 14, .6, cap=(0., 104.), arete=1); B('sceau', None, (0, 0, 0)); M.box('sceau', 'sceau', (230, 230, 0), (0, .5, 0), rx(90), 'x_sceau', 'n', 1, motif='ressort')
    for j, (R, l, m) in enumerate(((60, 30, 'x_filetr'), (90, 24, 'x_filet'), (114, 18, 'x_filetr'))): o = f'mur_{j+1}'; B(o, None, (0, 0, 0)); M.cercle(o, o, R, l*.40, [l*.9, l, l*.9, l], m, pas=17., face='cote', den=.8); M.box(o+'_s', o, (2*R+12, 2*R+12, 0), (0, 1.6+.3*j, 0), rx(90), 'x_cercler' if j%2 else 'x_cercle', 'n', .7)
    for i in range(24): y = (i+.5)/24; a = 137.5*i; q = math.sqrt(1-y*y); d = pol(a, y, q); k = norm(np.cross(d, (.3, .2, 1))); L_ = r.uniform(64, 104); M.langue(f'langue_{i+1}', None, [tuple(d*14), tuple(d*(14+L_*.36)+k*L_*.08), tuple(d*(14+L_*.7)-k*L_*.05), tuple(d*(14+L_)+k*L_*.08)], [22, 26, 16, .6], tuple(k), 'x_planr' if i%2 else 'x_plan', croix=.7, den=.8, ep=1.2)
    for i in range(18): y = .10+.85*(i+.5)/18; a = 137.5*i+30; q = math.sqrt(1-y*y); d = pol(a, y, q); c = d*18; o = f'lambeau_{i+1}'; B(o, None, c); t = r.uniform(9, 15); M.rond(o, o, c, (t, t*.8, 1.8), fromE(r.uniform(-70, 70, 3)), 'x_toile' if i%3 else 'x_laque', .2, 1, t=.4)
    for i in range(14): y = .06+.8*(i+.5)/14; a = 137.5*i+80; q = math.sqrt(1-y*y); d = pol(a, y, q); c = d*(24+4*(i%3)); o = f'vapeur_{i+1}'; B(o, None, c); M.nuage(o, o, c, 26+5*(i%3), 170+i, k=3)
    return M
def gantelets():
    """porte par le joueur (32 de haut) : des gantelets laques a ressort, des jambieres, un harnais a deux soupapes ; autour, de la vapeur qui monte et deux anneaux au sol"""
    M = R_(); B = M.bone; B('torse', None, (0, 24, 0)); [(B(f'bras_{d}', None, (5*s, 22, 0)), B(f'gant_{d}', f'bras_{d}', (6*s, 14, 0)), B(f'jambe_{d}', None, (1.9*s, 12, 0))) for d, s in (('right', 1), ('left', -1))]; q = lambda n, o, c, T_, mat='x_laque', R=I3, a=.24, **p: M.rond(n, o, c, T_, R, mat, a, 1, **p); H = rx(-90)
    for d, s in (('right', 1), ('left', -1)):
        o = f'gant_{d}'; q(o+'_avant', o, (6*s, 15.6, 0), (4.9, 5.6, 4.9), a=.05, t=.2); M.collier(o+'_bord', o, (6*s, 18.6, 0), H, 3.5, 1.6, 1.3, 'x_caout', 8, t=.5); M.ressort(o+'_ressort', o, (6*s, 18.8, 0), (6*s, 21.6, 0), 3.1, 3.4, 2, .9, 'x_caout', 8, t=.4); q(o+'_poing', o, (6*s, 11.8, 0), (5.6, 4.4, 5.8), a=.10, t=.4); [M.box(f'{o}_clou{i}', o, (1.2, 1.2, 1.), (6*s-1.8+1.2*i*1., 11.6, -3.1), rz(45), 'x_vif', 'nsewud', 5, t=.4) for i in range(4)]; q(o+'_garde', o, (8.5*s, 14.6, 0), (1.3, 6.6, 3.6), 'x_caout', t=.4); M.box(o+'_gemme', o, (1., 1.8, 1.8), (9.2*s, 15.6, 0), rx(45), 'x_vif', 'nsewud', 5, t=.6)
        o = f'jambe_{d}'; q(o+'_tibia', o, (2*s, 4.6, 0), (4.8, 4.8, 4.9), a=.05, t=.2); M.collier(o+'_bord', o, (2*s, 7.4, 0), H, 3.4, 1.4, 1.2, 'x_caout', 8, t=.5); M.ressort(o+'_ressort', o, (2*s, 7.6, 0), (2*s, 10.2, 0), 3., 3.2, 2, .8, 'x_caout', 8, t=.4); q(o+'_pied', o, (2*s, 1.3, -.8), (4.9, 2.7, 6.6), a=.08, t=.3); q(o+'_bout', o, (2*s, 1.3, -4), (5.1, 2.5, 1.8), 'x_caout', a=.12, t=.6); M.box(o+'_clou', o, (1.6, 1.6, 1.), (2*s, 5., -2.7), rz(45), 'x_vif', 'nsewud', 5, t=.4)
    o = 'torse'; [M.box(f'bretelle_{l}{f}', o, (2., 12.4, .9), (0, 18.2, 2.55*z), rz(38*l), 'x_laque', 'nsewud', 4, t=.4) for l in (1, -1) for f, z in (('a', -1), ('b', 1))]; q('ceinture', o, (0, 12.7, 0), (8.9, 1.8, 5.), t=.4); M.box('boucle', o, (2.6, 2.6, 1.1), (0, 18.2, -3.1), rz(45), 'x_vif', 'nsewud', 5, t=.5); M.box('boucle_b', o, (3.6, 3.6, .7), (0, 18.2, -2.9), rz(45), 'x_caout', 'nsewud', 5, t=.5)
    for l in (1, -1): M.collier(f'soupape_{l}', o, (2.6*l, 20.4, 3.8), rx(-24), 1.7, 3., .9, 'x_laque', 8, t=.7); M.box(f'soupape_{l}c', o, (1.6, 1.6, 2.2), (2.6*l, 20.2, 3.6), rx(-24), 'x_vif', 'nsewud', 5)
    B('sol', None, (0, 0, 0)); M.box('sol', 'sol', (40, 40, 0), (0, .5, 0), rx(90), 'x_cercler', 'n', 2); B('sol_b', None, (0, 0, 0)); M.box('sol_b', 'sol_b', (30, 30, 0), (0, .8, 0), rx(90), 'x_cercle', 'n', 2)
    for i in range(10): a = 137.5*i; c = pol(a, 6+2.2*(i%5), 8+1.2*(i%3)); o = f'vapeur_{i+1}'; B(o, None, c); M.nuage(o, o, c, 3.6+.6*(i%3), 200+i, k=2)
    return M
def rebond(u, n=2.4, a=5.): return 1-math.exp(-a*u)*math.cos(2*math.pi*n*u) if u > 0 else 0.
def file_x(t):
    g = G(t); L_ = .4; w = t/L_; g.tourne('poing', 2*S_(t, L_, 1), 0, 5*S_(t, L_, 1, 1)); g.taille('ressort', 1, 1, 1+.14*S_(t, L_, 2)); g.tourne('ressort', 0, 0, 360*w); g.tourne('sillage', 0, 0, -180*w); flamboie(g, [f'souffle_{i+1}' for i in range(6)], t, L_, 5, 12, .18, 1)
    for i in range(3): v = (w+i/3)%1; g.bouge(f'anneau_{i+1}', 0, 0, -14+44*v-(-8, 6, 20)[i]); g.taille(f'anneau_{i+1}', max(.02, (.45+.75*v)*min(1, 6*v, 4*(1-v))))
    for i in range(6): v = (w+.618*i)%1; g.bouge(f'vapeur_{i+1}', 0, 0, 34*v); g.taille(f'vapeur_{i+1}', max(.02, (.5+.9*v)*min(1, 5*v, 3*(1-v))))
    return g.fin()
def charge_x(t):
    """un ressort qu'on ecrase : le poing recule en tremblant, la culasse souffle, l'air est aspire vers les clous (1,5 s)"""
    g = G(t); u = min(1., t/1.5); c = 1-(1-u)**1.7; tr = u*u*sin(2*math.pi*13*t); tq = u*u*sin(2*math.pi*17*t+1); g.bouge('poing', .9*tr, .7*tq, 17*c); g.bouge('ressort', 0, 0, 17*c); g.taille('ressort', 1+.10*c, 1+.10*c, (39-17*c)/39); g.bouge('pistons', 0, 0, 8*c); g.taille('pistons', 1, 1, 1-.42*c); g.bouge('culasse', .5*tq, .5*tr, 0); g.tourne('culasse', 0, 0, 30*c); g.taille('coeur', max(.02, .15+.85*c+.10*sin(2*math.pi*6*t)*u)); g.tourne('coeur', 0, 0, 90*u); g.taille('sillage', .02)
    for i in range(6): g.taille(f'jet_{i+1}', *(3*[max(.02, (.25+.95*c)*(1+.22*sin(2*math.pi*5*t+2.1*i)))]))
    for i in range(4): v = (t*1.8+i/4)%1; g.taille(f'anneau_{i+1}', max(.02, (1.5-1.3*v)*min(1, 5*v))); g.bouge(f'anneau_{i+1}', 0, 0, -4-(-16, 4, 26, 50)[i]*1.-26*(1-v)); g.tourne(f'anneau_{i+1}', 0, 0, 90*v)
    for i in range(8): g.taille(f'souffle_{i+1}', .02); v = (t*1.6+.618*i)%1; d = rz(137.5*i)@V(0, 1, 0); g.bouge(f'vapeur_{i+1}', *(d*20*v+V(0, 8*v, 14))); g.taille(f'vapeur_{i+1}', max(.02, u*(.4+.8*v)*min(1, 5*v, 3*(1-v))))
    return g.fin()
def lance_x(t):
    g = G(t); L_ = .3; w = t/L_; [g.taille(n, .02) for n in ('culasse', 'pistons')]; g.tourne('poing', 1.4*S_(t, L_, 1), 0, 4*S_(t, L_, 1, 1)); g.taille('ressort', .92, .92, 1.5+.16*S_(t, L_, 2)); g.tourne('ressort', 0, 0, 360*w); g.taille('coeur', .55+.08*S_(t, L_, 2)); g.tourne('coeur', 0, 0, 90*w); g.tourne('sillage', 0, 0, -180*w); flamboie(g, [f'souffle_{i+1}' for i in range(8)], t, L_, 4, 9, .16, 1)
    for i in range(4): v = (w+i/4)%1; g.bouge(f'anneau_{i+1}', 0, 0, -26+100*v-(-16, 4, 26, 50)[i]); g.taille(f'anneau_{i+1}', max(.02, (.40+.80*v)*min(1, 6*v, 4*(1-v))))
    for i in range(8): v = (w+.618*i)%1; g.bouge(f'vapeur_{i+1}', 0, 0, -20+80*v); g.taille(f'vapeur_{i+1}', max(.02, (.5+.9*v)*min(1, 5*v, 3*(1-v))))
    return g.fin()
def eclate_c(t):
    g = G(t); u = t/.5; g.taille('flash', max(.02, 1.25*snap(t/.06)*(1-sm(.12, .34, t)))); g.tourne('flash', 0, 0, 40*u); k = max(.02, (.2+1.0*snap(u*1.3))*(1-sm(.30, .5, t))); g.taille('cercle', k); g.tourne('cercle', 0, 0, 150*u); k = max(.02, (.1+1.1*snap(u*1.1))*(1-sm(.26, .46, t))); g.taille('cercle_b', k); g.taille('dome', max(.02, (.3+1.*snap(u*1.6))*(1-sm(.20, .40, t)))); g.taille('jets', max(.02, (.25+.9*snap(t/.14))*(1-sm(.24, .46, t)))); g.tourne('jets', 0, 60*u, 0)
    for i in range(12): y = 1-2*(i+.5)/12; d = pol(137.5*i, y, math.sqrt(1-y*y)); g.bouge(f'miette_{i+1}', *(d*24*snap(u*1.1)+V(0, 6*u-22*u*u, 0))); g.tourne(f'miette_{i+1}', 500*u*(-1)**i, 380*u, 0); g.taille(f'miette_{i+1}', max(.02, snap(t/.05)*(1-sm(.30, .5, t))))
    for i in range(7): y = 1-2*(i+.5)/7; d = pol(137.5*i+60, y, math.sqrt(1-y*y)); g.bouge(f'bouffee_{i+1}', *(d*15*snap(u)+V(0, 5*u, 0))); g.taille(f'bouffee_{i+1}', max(.02, (.4+.8*snap(u*1.4))*(1-sm(.26, .5, t))))
    return g.fin()
def saute_c(t):
    g = G(t); u = t/.5; k = max(.02, (.25+1.1*snap(u*1.2))*(1-sm(.30, .5, t))); g.taille('bond', k, 1, k); k = .4+1.*snap(u*1.1); g.taille('bond_b', max(.02, k*(1-sm(.34, .5, t))), max(.02, 1.2*(1-u)), max(.02, k*(1-sm(.34, .5, t)))); g.bouge('bond_b', 0, -5*u, 0)
    for i in range(8): d = pol(45*i+10, 0, 1); g.bouge(f'souffle_{i+1}', *(d*17*snap(u)+V(0, -3*u, 0))); g.taille(f'souffle_{i+1}', max(.02, (.4+.9*snap(u*1.3))*(1-sm(.24, .5, t))))
    return g.fin()
def etourdi_c(t): g = G(t); L_ = 1.2; g.tourne('ronde', 7*S_(t, L_, 1), 360*t/L_, 7*S_(t, L_, 1, 1.6)); [(g.tourne(f'etoile_{i+1}', 0, 0, 360*t/L_*(-1)**i), g.bouge(f'etoile_{i+1}', 0, 1.3*S_(t, L_, 2, 1.6*i), 0)) for i in range(4)]; return g.fin()
def ecrase_o(t):
    g = G(t); T_ = 1.1; u = t/T_; f = 1-sm(.82, 1.1, t); k = max(.02, (.15+.85*snap(t/.22))*f); g.taille('sceau', k, 1, k); g.tourne('sceau', 0, 30*u, 0); g.taille('flash', max(.02, 1.2*snap(t/.07)*(1-sm(.12, .42, t)))); g.tourne('flash', 0, 40*u, 0)
    for i in range(9): k = max(.02, snap((t-.03*(i%3))/.16)); g.taille(f'fente_{i+1}', k*max(.02, f), 1, k*max(.02, f))
    for j in range(3): v = max(0, t-.07*j)/(T_-.14-.02*j); k = max(.02, (.12+.92*snap(v*1.15))); h_ = max(.02, 1.5*sin(math.pi*min(1, .12+.88*v))**.8); q = 1-sm(.90, 1., v); g.taille(f'mur_{j+1}', k*max(.02, q), h_*max(.02, q), k*max(.02, q)); g.tourne(f'mur_{j+1}', 0, (40, -50, 60)[j]*u, 0)
    for i in range(16): v = min(1, max(0, t-.05-.012*(i%4))/.72); h_ = max(.02, sin(math.pi*v**.55)); g.taille(f'gerbe_{i+1}', max(.02, min(1, h_*1.6)), h_*1.1, max(.02, min(1, h_*1.6))); g.tourne(f'gerbe_{i+1}', *(14*v*pol(22.5*i+90, 0, 1)*V(1, 0, 1)))
    for i in range(14): v = min(1, max(0, t-.04)/(.92+.02*(i%5))); d = pol(25.7*i+9, 0, 1); g.bouge(f'vapeur_{i+1}', *(d*62*snap(v)+V(0, 22*v, 0))); g.taille(f'vapeur_{i+1}', max(.02, (.3+1.1*snap(v*1.2))*(1-sm(.62, 1., v)))); w = t/.8; q = min(1, w); d = pol(137.5*i, 0, 1); g.bouge(f'eclat_{i+1}', *(d*(46+5*(i%5))*q+V(0, (66+6*(i%4))*q-80*q*q, 0))); g.tourne(f'eclat_{i+1}', 700*q*(-1)**i, 420*q, 200*q); g.taille(f'eclat_{i+1}', max(.02, snap(t/.05)*(1-sm(.62, .84, t))))
    return g.fin()
def tourne_j(t): g = G(t); L_ = .3; g.tourne('maillon', 0, 0, 180*t/L_); g.tourne('pied', 3*S_(t, L_, 1), 4*S_(t, L_, 1, 1), 0); g.taille('halo', 1+.12*S_(t, L_, 2)); g.tourne('halo', 0, 0, 90*t/L_); flamboie(g, [f'vent_{i+1}' for i in range(5)], t, L_, 5, 10, .18, 1); g.bouge('arc', 0, .6*S_(t, L_, 1), 0); g.tourne('arc', 0, 2*S_(t, L_, 1, 1), 0); return g.fin()
def vapeurs_b(g, t, L_, k=1., v0=1): [(lambda v, D_: (g.bouge(f'jet_{j+1}', *(D_*15*v+V(0, 9*v, 0))), g.taille(f'jet_{j+1}', max(.02, k*(.4+1.*v)*min(1, 5*v, 3*(1-v))))))((t/L_*v0+.5*(j%2)+.21*(j//2))%1, norm(V((.5, -.5, 0)[j//2], (.55, .55, .2)[j//2], .8))) for j in range(6)]
def respire_b(t):
    g = G(t); L_ = 2.4; q = S_(t, L_, 1); g.taille('corps', 1+.022*q, 1-.016*q, 1+.026*q); g.taille('coque', 1+.03*S_(t, L_, 2)); g.tourne('valve', 0, 0, 24*S_(t, L_, 1, 1)); [(g.tourne(f'bras_{d}', 5*S_(t, L_, 1, .5), 0, 4*l*S_(t, L_, 1)), g.bouge(f'main_{d}', 0, -1.2*S_(t, L_, 1, .8), 0), g.tourne(f'main_{d}', 6*S_(t, L_, 1, 1.4), 0, 0)) for l, d in ((1, 'd'), (-1, 'g'))]; vapeurs_b(g, t, L_, 1., 2); return g.fin()
def gonfle_b(t):
    """le souffle entre : le corps enfle, depasse sa taille et rebondit (.8 s)"""
    g = G(t); u = t/.8; k = .40+.60*rebond(u, 1.9, 4.6); g.taille('corps', max(.05, k*(1.02+.12*sin(2*math.pi*2.6*u)*math.exp(-3*u))), max(.05, k*(1-.12*sin(2*math.pi*2.6*u)*math.exp(-3*u))), max(.05, k)); k2 = .5+.5*rebond(u, 2.2, 5.); [(g.taille(f'jambe_{d}', max(.05, k2)), g.tourne(f'bras_{d}', -30*(1-snap(u*1.2)), 0, 46*l*(1-snap(u*1.3)))) for l, d in ((1, 'd'), (-1, 'g'))]; g.tourne('valve', 0, 0, -540*(1-snap(u))); g.taille('coque', max(.02, 1.3-.3*snap(u))); vapeurs_b(g, t, .8, 1.5*(1-u), 2); return g.fin()
def eclate_b(t):
    """il enfle encore, tremble, et va sauter (.5 s)"""
    g = G(t); u = t/.5; tr = sin(2*math.pi*16*t); g.taille('corps', 1+.50*u*u+.035*tr*u, 1+.34*u*u-.035*tr*u, 1+.50*u*u); g.bouge('corps', .8*tr*u, 0, .6*sin(2*math.pi*19*t+1)*u); g.tourne('valve', 0, 0, 720*u); g.bouge('valve', 0, 0, -3*u); g.taille('coque', 1+.25*u); [(g.tourne(f'bras_{d}', -20*u, 0, -52*l*u), g.tourne(f'main_{d}', 0, 0, 40*tr*u)) for l, d in ((1, 'd'), (-1, 'g'))]; vapeurs_b(g, t, .25, 1.+1.2*u, 1); return g.fin()
def eclate_e(t):
    g = G(t); T_ = 1.6; u = t/T_; f = 1-sm(1.2, 1.6, t); g.taille('flash', max(.02, 1.25*snap(t/.08)*(1-sm(.16, .60, t)))); g.tourne('flash', 0, 30*u, 40*u); g.taille('coque', max(.02, (.10+1.25*snap(u*1.25))*(1-sm(.55, 1.05, t)))); k = max(.02, (.10+.94*snap(t/.42))*f); g.taille('sceau', k, 1, k); g.tourne('sceau', 0, 40*u, 0)
    for j in range(3): v = min(1, max(0, t-.09*j)/(T_-.25)); k = max(.02, .08+.98*snap(v*1.1)); h_ = max(.02, 1.5*sin(math.pi*min(1, .10+.90*v))**.8); q = 1-sm(.88, 1., v); g.taille(f'mur_{j+1}', k*max(.02, q), h_*max(.02, q), k*max(.02, q)); g.tourne(f'mur_{j+1}', 0, (40, -50, 60)[j]*u, 0)
    for i in range(24): v = max(0, t-.012*(i%6)); g.taille(f'langue_{i+1}', max(.02, (.2+.9*snap(v/.22))*(1-sm(.42, .95, v))))
    for i in range(18): y = .10+.85*(i+.5)/18; d = pol(137.5*i+30, y, math.sqrt(1-y*y)); v = min(1, t/1.5); g.bouge(f'lambeau_{i+1}', *(d*(92+6*(i%5))*snap(v*1.15)+V(0, 26*v-70*v*v, 0))); g.tourne(f'lambeau_{i+1}', 900*v*(-1)**i, 520*v, 300*v); g.taille(f'lambeau_{i+1}', max(.02, snap(t/.06)*(1-sm(1.05, 1.5, t))))
    for i in range(14): y = .06+.8*(i+.5)/14; d = pol(137.5*i+80, y, math.sqrt(1-y*y)); v = min(1, max(0, t-.05)/(1.3+.04*(i%5))); g.bouge(f'vapeur_{i+1}', *(d*70*snap(v)+V(0, 20*v, 0))); g.taille(f'vapeur_{i+1}', max(.02, (.25+1.15*snap(v*1.2))*(1-sm(.60, 1., v))))
    return g.fin()
def vit_g(t):
    g = G(t); L_ = 2.; k = 1+.05*S_(t, L_, 2); g.taille('sol', k, 1, k); g.tourne('sol', 0, 360*t/L_, 0); k = 1+.10*S_(t, L_, 2, 2); g.taille('sol_b', k, 1, k); g.tourne('sol_b', 0, -360*t/L_, 0)
    for i in range(10): v = (t/L_*1.+.618*i)%1; a = math.radians(137.5*i); g.bouge(f'vapeur_{i+1}', 2.4*sin(a)*v, 15*v, -2.4*cos(a)*v); g.taille(f'vapeur_{i+1}', max(.02, (.4+.9*v)*min(1, 5*v, 3*(1-v))))
    return g.fin()
MODELES = dict(gum_fist=(poing_file, 512, anim(file=(.4, True, file_x, 15)), CLAIR), gum_cannon=(grand_poing, 1024, anim(charge=(1.5, False, charge_x, 20), lance=(.3, True, lance_x, 20)), CLAIR), gum_burst=(chocs, 512, anim(eclate=(.5, False, eclate_c, 20), saute=(.5, False, saute_c, 20), etourdi=(1.2, True, etourdi_c, 12)), CLAIR), gum_quake=(onde_sol, 1024, anim(ecrase=(1.1, False, ecrase_o, 20)), CLAIR), gum_leg=(jambe, 1024, anim(tourne=(.3, True, tourne_j, 20)), CLAIR), gum_balloon=(ballon, 1024, anim(respire=(2.4, True, respire_b, 12), gonfle=(.8, False, gonfle_b, 20), eclate=(.5, False, eclate_b, 20)), CLAIR), gum_blast=(explosion, 1024, anim(eclate=(1.6, False, eclate_e, 16)), CLAIR), gum_guard=(gantelets, 512, anim(vit=(2., True, vit_g, 12)), CLAIR))
