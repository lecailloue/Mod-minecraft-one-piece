"""Le Predateur Jurassique : grand lezard chasseur vert, dresse sur ses pattes arriere (16 unites = 1 bloc, gueule vers -Z, sol a y = 0, droite +X).

La peau est faite d'ecailles posees une a une en couronnes autour d'un axe (peau) ; ventre creme en plaques, epines noires du crane au bout
de la queue, cornes orange, gueule complete. Les gestes sont dans predateur_gestes.py, les effets et l'hybride de la transformation dans predateur_effets.py.
"""
from pates import *
from rig import repere, lisse
# ------------------------------------------------------------------ matieres (couleurs relevees sur la planche)
VERT = hx('121a0a 232e12 374519 4c5e1b 617420 778829 8f9e33 a9b440 c4ca56 e2de7e'); CREME = hx('3e3216 5e4e26 7e6c38 9e8a50 bca66c d4c08a e8d8ae f6ecd2'); NOIR = hx('060607 0f0f12 1a1a1e 28282d 39393f 4e4e56 696972 8c8c96'); CORNE = hx('4a2206 7a3c08 aa5c0c d47e14 f29c22 ffb83c ffd268 ffe8a0')
GUEULE = hx('160606 2e0e0e 48191a 642628 7e3438 98464a b05c5e c67876'); LANGUE = hx('3e141e 5c2230 7c3244 984456 b25a6a c87482 dc949c eeb8ba'); DENT = hx('8a7a56 aa9a74 c8ba96 ded3b4 eee6cc f8f3e2 fffdf4 ffffff'); LUEUR = hx('06200a 0e4410 1c7418 38a820 62d232 92ee54 c0fb8c ecffd6'); ARC = hx('4a6a1c 7ea032 b0cc4c d6e86e eef49a fafccc ffffff')
TISSU = hx('04160c 0a2c18 124a28 1e6c38 34904a 56b664 88d890 c4f4c4'); FOUR = hx('2a5a2c 4c8c48 78b86c a4dc92 c6f2b2 defacc f0ffe4 ffffff')
JUR = dict(j_ecaille=VERT, j_ventre=CREME, j_plaque=NOIR, j_griffe=NOIR, j_corne=CORNE, j_gueule=GUEULE, j_langue=LANGUE, j_dent=DENT, j_oeil=CORNE, j_lueur=LUEUR, j_arc=ARC, j_trait=ARC, h_peau=LUEUR, h_tissu=TISSU, h_poil=FOUR, h_or=ARC)
TEINTE['d_spk'] = ('spk', hx('b0a07a d2c6a4 e8dfc6 f4eed8 fcf8ea ffffff ffffff ffffff ffffff'), 'STL', 0); TEINTE['x_spk'] = ('spk', hx('0a0a0c 141418 202025 303036 46464e 62626c 84848e a8a8b0 d0d0d6'), 'STL', 0)
pg.ALPHA |= {'d_spk', 'x_spk', 'j_arc'}; pg.NOSOLID |= {'d_spk', 'x_spk', 'j_arc', 'j_trait', 'j_lueur'}
def rampe(R, s, q=6): m = len(R)-1; s = np.clip(np.round(np.asarray(s, float)*q)/q, 0, m); i = np.minimum(s.astype(int), m-1); f = (s-i)[..., None]; return R[i]*(1-f)+R[i+1]*f
AVANT = pm.paint
def paint(b, f, X):
    m = b.mat
    if m not in JUR: return AVANT(b, f, X)
    p = b.p; R = JUR[m]; sd = seed(b.name)+ord(f); U, W, w, h = X['U'], X['V'], X['w'], X['h']; sh = U.shape; al = np.ones(sh); gl = np.zeros(sh); aot = np.clip((X['ao']-.16)/.64, 0, 1); ec = p.get('ech', 1); U, W, w, h = U*ec, W*ec, w*ec, h*ec; px = ec/b.den+.02
    eT, eB, eL, eR = W, h-W, U, w-U; k = W/max(h, .1); ny = float(X['n'][1]); hau, bas = max(ny, 0), max(-ny, 0); t = p.get('t', 0.); n2 = vn(U, W, 1.5, sd)-.5; nz = h2(X['iu'], X['iv'], np.full(sh, sd))-.5; petit = min(w, h) < 1.2; plat = np.minimum(np.minimum(eL, eR), np.minimum(eT, eB))
    def biseau(s, haut, cote, bas_):
        if petit: return s+haut*.35
        s = np.where(eB < px, s-bas_, s); s = np.where((eR < px) & (eB >= px), s-cote*.6, s); s = np.where((eL < px) & (eB >= px), s+cote, s); return np.where(eT < px, s+haut, s)
    if m == 'j_ecaille': s = t+.8*hau-1.3*bas+(.5-k)*.7+(.5-U/w)*.25+.35*n2+.16*nz; s = biseau(s, .5, .22, .6); col = rampe(R, np.clip(s*(.60+.40*aot), 0, 9))
    elif m == 'j_ventre': s = 4.7+t+.6*hau-1.*bas+(.5-k)*1.1+.5*n2+.2*nz; s = biseau(s, .9, .35, 1.2); col = rampe(R, np.clip(s*(.52+.48*aot), 0, 7))
    elif m in ('j_plaque', 'j_griffe'): s = (2.7 if m == 'j_plaque' else 2.3)+t+1.2*hau-.7*bas+(.5-k)*1.3+.5*n2+.2*nz; s = biseau(s, 1.9, .9, .6); s = np.where((U > .16*w) & (U < .32*w) & (W > .12*h) & (W < .7*h) & (min(w, h) > 1.4), s+1.1, s) if m == 'j_griffe' else s; col = rampe(R, np.clip(s*(.55+.45*aot), 0, 7))
    elif m in ('j_corne', 'j_dent'): s = (4.3 if m == 'j_corne' else 4.6)+t+.8*hau-1.*bas+(.5-k)*1.1+.5*n2; s = biseau(s, 1., .5, .9); col = rampe(R, np.clip(s*(.58+.42*aot), 0, 7))
    elif m in ('j_gueule', 'j_langue'): q = (U if p.get('pli', 0) == 1 else W)/1.7; fr = q-np.floor(q); s = (3.2 if m == 'j_gueule' else 4.6)+t+.6*hau-.4*bas+.6*n2-np.where((fr < .22) & (p.get('pli', 0) > 0), 1.1, 0); s = biseau(s, .7, .3, .6); s = np.where(np.abs(U-w/2) < px, s-1.2, s) if m == 'j_langue' and w > 2.5 else s; col = rampe(R, np.clip(s*(.45+.55*aot), 0, 7))
    elif m == 'j_oeil':                                                 # iris orange, pupille fendue, reflet
        d = np.hypot((U-w/2)/w, (W-h/2)/h); s = 6.3-4.2*d+.3*n2; col = rampe(R, s); gl = np.ones(sh); fente = np.abs(U-w*.5) < w*(.10-.05*np.abs(W-h/2)/h); col = np.where(fente[..., None], NOIR[0], col); gl = np.where(fente, 0, gl); r_ = (U > .60*w) & (U < .80*w) & (W > .14*h) & (W < .34*h); col = np.where(r_[..., None], [255, 252, 226], col)
    elif m == 'j_arc':                                                  # trainee de la queue : bord vif, arriere dechiquete
        v = (1-k) if p.get('sens', 1) > 0 else k; d = .60*vn(U*.35+7, W*1.1, 1., 5)+.40*vn(U*.8, W*2.0, 1., 9); al = (d < 1.12*v**.55-.02+p.get('d', 0)).astype(float); s = 1.6+4.4*v**1.5+.8*(d-.5)+t; col = rampe(R, s); gl = np.ones(sh)
    elif m in ('j_lueur', 'j_trait'): s = p.get('lv', 4.6)+1.1*np.clip(plat/(min(w, h)*.35+1e-6), 0, 1)-.4*(not petit)+.4*n2; col = rampe(R, np.clip(s, 0, len(R)-1)); gl = np.ones(sh)
    else: s = {'h_peau': 4.1, 'h_tissu': 2.6, 'h_poil': 5.0, 'h_or': 3.6}[m]+t+1.*hau-1.4*bas+(.5-k)*1.4+.7*n2+.3*nz; s = biseau(s, 1.5, .7, .8); col = rampe(R, np.clip(s*(.42+.58*aot), 0, len(R)-1)); gl = np.ones(sh)
    return col, al, gl
pm.paint = paint
# ------------------------------------------------------------------ la peau
def hasard(r): return float(r.choice([-1.9, -.9, 0, .7, 1.45], p=[.14, .21, .28, .23, .14]))
class J(D):
    def rond(s, n, bone, c, taille, R=I3, mat='j_ecaille', r=.22, niv=1, **p):
        """comme dans pates.py, mais "t" reste le ton de la matiere"""
        T_ = V(*taille) if np.ndim(taille) else V(taille, taille, taille); e = r*min(T_); q = .32*e; den = p.pop('den', 4)
        for k, d in enumerate([(0, e, e), (e, 0, e), (e, e, 0)]+([(q, q, e), (q, e, q), (e, q, q)] if niv > 1 else [])): s.box(f'{n}_{"abcdef"[k]}', bone, T_-2*V(*d)-.02*k, c, R, mat, 'nsewud', den, **p)
    def axe(s, A, n=24):
        """sections (x, y, z, demi-largeur, demi-hauteur du cote de la reference, demi-hauteur opposee) adoucies en courbe"""
        C = courbe(A, n); C[:, 3:] = np.maximum(C[:, 3:], .12); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C[:, :3], axis=0), axis=1))]; return C, L
    def lieu(s, C, L, l, ref):
        """a la longueur l : point, repere (X, Y vers le debut, Z vers la reference), demi-tailles"""
        q = np.array([np.interp(l, L, C[:, j]) for j in range(6)]); a, b = [np.array([np.interp(np.clip(l+d, 0, L[-1]), L, C[:, j]) for j in range(3)]) for d in (-.6, .6)]; T_ = norm(b-a); u = np.asarray(ref, float); u = norm(u-T_*np.dot(u, T_)); return q[:3], np.stack([np.cross(-T_, u), -T_, u], 1), q[3:]
    def peau(s, n, os_, A, larg, pas, ep=2., graine=1, e=2.35, ref=(0, 1, 0), arc=(-180, 180), teinte=None, mat='j_ecaille', N=None, marge=.34, sort=.2, den=3, l0=0., l1=None, **p):
        """couronnes d'ecailles du debut a la fin de l'axe ; teinte(u, angle, hasard) : ton, ou None pour sauter l'ecaille ; angle 0 du cote de la reference"""
        C, L = s.axe(A); r = RS(graine); l1 = l1 or L[-1]; K_ = max(1, int(round((l1-l0)/pas))); W_ = np.linspace(l0, l1, K_+1); aa = np.radians(np.linspace(*arc, 721)); si, co = np.sin(aa), np.cos(aa); RG = []
        for l in W_:
            c, F, (w, hu, hd) = s.lieu(C, L, l, ref); x = w*np.sign(si)*np.abs(si)**(2/e); y = np.where(co > 0, hu, hd)*np.sign(co)*np.abs(co)**(2/e); Q = c+np.outer(x, F[:, 0])+np.outer(y, F[:, 2]); G_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; RG.append((Q, G_))
        for k in range(K_):
            (Qa, Ga), (Qb, Gb) = RG[k], RG[k+1]; per = (Ga[-1]+Gb[-1])/2; nb = N or max(2 if arc != (-180, 180) else 4, int(round(per/larg))); u = (k+.5)/K_; b_ = os_((W_[k]+W_[k+1])/2) if callable(os_) else os_
            at = lambda Q, G_, v: np.array([np.interp(v*G_[-1], G_, Q[:, j]) for j in range(3)])
            for i in range(nb):
                v0, v1 = i/nb, (i+1)/nb; an = math.degrees(np.interp((v0+v1)/2*Ga[-1], Ga, aa)); t = teinte(u, an, r) if teinte else hasard(r)
                if t is None: continue
                P_ = [at(Qb, Gb, v0), at(Qb, Gb, v1), at(Qa, Ga, v0), at(Qa, Ga, v1)]; x = (P_[1]-P_[0]+P_[3]-P_[2])/2; y = (P_[2]-P_[0]+P_[3]-P_[1])/2; X_ = norm(x); Y = norm(y-X_*np.dot(X_, y)); Z = np.cross(X_, Y); h = r.uniform(0, sort*.5)+(sort*.5 if (i+k)%2 else 0)
                s.box(f'{n}_{k+1}_{i+1}', b_, (np.linalg.norm(x)+marge, abs(np.dot(Y, y))+marge, ep), sum(P_)/4+Z*(h-ep/2), np.stack([X_, Y, Z], 1), mat, 'nsewud', den, t=t, **p)
        return C, L
    def ame(s, n, os_, A, pas=5., ref=(0, 1, 0), k=.86, mat='j_ecaille', l0=0., l1=None, t=2.2):
        """le plein sous les ecailles : on ne voit jamais au travers quand le corps plie"""
        C, L = s.axe(A); l1 = l1 or L[-1]; N = max(1, int(round((l1-l0)/pas)))
        for i in range(N):
            l = l0+(l1-l0)*(i+.5)/N; c, F, (w, hu, hd) = s.lieu(C, L, l, ref); h = hu+hd; c = c+F[:, 2]*(hu-hd)/2; b_ = os_(l) if callable(os_) else os_; d = (l1-l0)/N*1.5
            for j, (a, b) in enumerate(((.98, .56), (.56, .98), (.80, .80))): s.box(f'{n}_{i+1}{"abc"[j]}', b_, (2*w*a*k, d-.05*j, h*b*k), c, F, mat, 'nsewud', 2, t=t)
# ------------------------------------------------------------------ squelette
#      x, y, z, demi-largeur, dos, ventre : du crane au bout de la queue
AXE = [(0, 47.2, -18.2, 5.3, 4.9, 5.4), (0, 42.6, -14.6, 5.5, 5.2, 5.7), (0, 38.4, -11.2, 6.3, 5.6, 6.2), (0, 34.6, -7.9, 7.7, 5.8, 6.4), (0, 31.2, -4.4, 8.2, 6.0, 6.8), (0, 28.2, -.4, 7.8, 6.1, 7.0), (0, 25.9, 3.8, 7.3, 6.4, 7.2), (0, 24.1, 8.4, 7.5, 6.9, 7.3), (0, 22.6, 13.2, 6.9, 6.4, 6.4),
       (0, 21.4, 18.2, 6.0, 5.6, 5.4), (0, 20.5, 23.6, 5.1, 4.8, 4.6), (0, 20.2, 29.6, 4.3, 4.1, 3.9), (0, 20.6, 35.6, 3.6, 3.4, 3.3), (0, 21.8, 41.6, 3.0, 2.8, 2.8), (0, 23.8, 47.2, 2.4, 2.3, 2.3), (0, 26.6, 52.2, 1.8, 1.8, 1.8), (0, 30.2, 56.2, 1.2, 1.2, 1.2), (0, 34.2, 58.8, .3, .3, .3)]
#      os, index de section ou il commence (en partant du crane)
CHAINE = [('cou_2', 0.), ('cou_1', 1.3), ('poitrine', 2.5), ('ventre', 4.9), ('bassin', 6.2), ('queue_1', 8.1), ('queue_2', 9.9), ('queue_3', 11.3), ('queue_4', 12.6), ('queue_5', 13.9), ('queue_6', 15.1)]
EPAULE, COUDE, POIGNET = V(8.8, 35.4, -7.6), V(15.0, 30.0, -4.6), V(16.6, 27.0, -11.6); HANCHE, GENOU, CHEVILLE, BALLE = V(6.8, 24.4, 7.2), V(11.4, 14.6, -1.6), V(12.6, 7.8, 6.8), V(13.6, 2.4, 1.4)
R_BRAS, R_AVANT, R_MAIN = repere(EPAULE-COUDE, AX_ := (0, 0, 1)), repere(COUDE-POIGNET, (0, 1, 0)), repere(-norm((.05, -.72, -.70)), (0, 1, 0)); R_CUISSE, R_TIBIA = repere(HANCHE-GENOU, AX_), repere(GENOU-CHEVILLE, AX_)
TETE, R_TETE, OUVERT, ZF = V(0, 48.0, -18.6), rx(8), -36., .87                       # ZF : la tete est un peu moins longue que large
def tour(t):
    """coup de queue : l'angle du corps qui tourne sur lui-meme (il s'arme, fait un tour, se replace)"""
    return float(kf([(0, 0), (.20, 34), (.62, -372, lambda q: q*q*(3-2*q)*.55+.45*(1-(1-q)**1.7)), (.76, -356), (.95, -360)], t))
def index(i): C = courbe(AXE, 24); return C[int(round(i*24))][:3]
def squelette(M):
    B = M.bone; B('predateur', None, (0, 0, 0)); B('bassin', 'predateur', (0, 24.6, 7)); B('ventre', 'bassin', index(6.2)); B('poitrine', 'ventre', index(4.9)); B('cou_1', 'poitrine', index(2.5)); B('cou_2', 'cou_1', index(1.3)); B('tete', 'cou_2', TETE, R_TETE); B('machoire', 'tete', TETE+R_TETE@V(0, -1.2, -.6), R_TETE@rx(OUVERT)); B('langue', 'machoire', TETE+R_TETE@V(0, -1.2, -.6)+R_TETE@rx(OUVERT)@V(0, -1.4, -4), R_TETE@rx(OUVERT))
    q = 'bassin'
    for n, i in CHAINE[5:]: B(n, q, index(i)); q = n
    for c, s in D2:
        m = V(s, 1, 1); X_ = lambda R: R if s > 0 else MX@R@MX; B('bras_'+c, 'poitrine', EPAULE*m, X_(R_BRAS)); B('avant_bras_'+c, 'bras_'+c, COUDE*m, X_(R_AVANT)); B('main_'+c, 'avant_bras_'+c, POIGNET*m, X_(R_MAIN)); B('cuisse_'+c, 'bassin', HANCHE*m, X_(R_CUISSE)); B('tibia_'+c, 'cuisse_'+c, GENOU*m, X_(R_TIBIA)); B('pied_'+c, 'tibia_'+c, CHEVILLE*m); B('orteils_'+c, 'pied_'+c, BALLE*m)
        for i in range(3): B(f'doigt{i+1}_{c}', 'main_'+c, (POIGNET+R_MAIN@V((-1.8, 0, 1.8)[i], -3.4, (.2, -.4, .2)[i]))*m, X_(R_MAIN@rz((-15, 0, 15)[i])@rx(-8)))
# ------------------------------------------------------------------ corps, cou et queue
def longueur(M):
    C, L = M.axe(AXE); n = 24; bornes = [(o, L[int(round(i*n))]) for o, i in CHAINE]; return C, L, lambda l: [o for o, b in bornes if l >= b-1e-6][-1]
def demi_creme(u):
    """largeur de la bande creme du ventre, en degres de chaque cote du dessous"""
    return float(np.interp(u, (0, .06, .16, .28, .42, .60, .80, 1), (64, 54, 36, 31, 38, 58, 64, 40)))
def tronc(M):
    C, L, os_ = longueur(M); Lt = L[-1]
    def ton(u, a, r):
        a = abs(a); bord = 180-demi_creme(u)
        if a > bord+5: return None
        k = np.clip((a-14)/110, 0, 1); k = k*k*(3-2*k); return 3.1+2.4*k+hasard(r)*(1. if a > 40 else .8)-(1.2 if a < 44 and r.rand() < .34 else 0)-(1.1 if u > .5 and a < 105 and math.sin(75*u) > .45 else 0)
    M.peau('peau', os_, AXE, 2.5, 2.5, 2.2, 3, 2.3, teinte=ton, l1=Lt-1.2); M.ame('ame', os_, AXE, 4.6, l0=1.2, l1=Lt-3)
    # le ventre : des plaques creme qui se chevauchent, de la gorge au bout de la queue
    K_ = 30; W_ = np.linspace(.3, Lt-4, K_+1); r = RS(5)
    for k in range(K_):
        l = (W_[k]+W_[k+1])/2; c, F, (w, hu, hd) = M.lieu(C, L, l, (0, 1, 0)); u = l/Lt; A_ = demi_creme(u); nb = 3 if w > 3 else 2 if w > 1.6 else 1; pas = W_[k+1]-W_[k]
        for i in range(nb):
            a0, a1 = [math.radians(180-A_*1.04+2*A_*1.04*q) for q in (i/nb, (i+1)/nb)]; pt = lambda a: V(w*np.sign(math.sin(a))*abs(math.sin(a))**(2/2.3), 0, hd*np.sign(math.cos(a))*abs(math.cos(a))**(2/2.3)); p0, p1 = pt(a0), pt(a1); x = p1-p0; Z = norm(V(-x[2], 0, x[0])); Z = Z if Z[2] < 0 or abs(Z[2]) < .2 and np.dot(Z, (p0+p1)/2) > 0 else -Z; X_ = norm(x); Y = np.cross(Z, X_); Q = F@np.stack([X_, Y, Z], 1)
            M.box(f'ventre_{k+1}_{i+1}', os_(l), (np.linalg.norm(x)+.5, pas+.85, 2.6), c+F@((p0+p1)/2)-F@Z*(.62+.18*(nb == 3 and i != 1)), Q@rx(5.5), 'j_ventre', 'nsewud', 3, t=float(np.clip(r.normal(0, .38), -.8, .8))+(.25 if i == 1 and nb == 3 else -.1))
    # les epines du dos : trois marches noires penchees vers l'arriere
    l = 1.4; i = 0
    while l < Lt-5:
        u = l/Lt; c, F, (w, hu, hd) = M.lieu(C, L, l, (0, 1, 0)); H = float(np.interp(u, (0, .05, .20, .36, .55, .78, 1), (5.2, 6.8, 8.2, 7.2, 5.0, 3.6, 1.8))); E_ = float(np.interp(u, (0, .3, .55, .75, 1), (5.6, 6.0, 4.6, 3.8, 2.3))); ep = float(np.interp(u, (0, .3, .6, 1), (3.2, 3.7, 2.9, 1.2))); G_ = np.stack([F[:, 0], F[:, 2], -F[:, 1]], 1)@rx(7); o = c+F[:, 2]*(hu-.8)
        for j, (a, b, d, y, z) in enumerate(((1., .42, .90, .18, -.02), (.86, .34, .74, .46, .07), (.68, .26, .54, .70, .15), (.46, .20, .32, .90, .23))): M.box(f'epine_{i+1}{"abcd"[j]}', os_(l), (ep*a, H*b, E_*d), o+G_@V(0, H*y, E_*z), G_, 'j_plaque', 'nsewud', 4, t=.3*j+(.25 if i%2 else 0))
        l += E_*1.02; i += 1
# ------------------------------------------------------------------ tete : repere local, x a droite, y en haut, -z devant ; l'origine est a l'arriere du crane, sur la ligne de la gueule
def tete(M):
    T0 = TETE; R = R_TETE; r = RS(31); at = lambda *v: T0+R@(V(*v)*[1, 1, ZF]); o = 'tete'; b = lambda n, c, t_, mat, e=(0, 0, 0), den=4, **p: M.box(n, o, t_, at(*c), R@(fromE(e) if len(np.shape(e)) == 1 else e), mat, 'nsewud', den, **p)
    # dessus du crane : du museau vers la nuque
    H = [(0, 0, -17.6, 4.3, 3.5, .5), (0, 0, -15.6, 4.8, 4.5, .5), (0, 0, -12, 5.2, 5.0, .5), (0, 0, -9, 5.7, 5.7, .5), (0, 0, -6, 6.4, 7.0, .5), (0, 0, -2.4, 6.7, 7.5, .5), (0, 0, 1.4, 6.3, 7.1, .5), (0, 0, 4.0, 5.4, 6.0, .5)]; W_ = [tuple(at(*q[:3]))+q[3:] for q in H]
    def ton(u, a, r): k = np.clip((abs(a)-10)/75, 0, 1); return 3.1+2.3*k+hasard(r)*.8-(.9 if abs(a) < 38 and u > .45 and r.rand() < .4 else 0)
    M.peau('crane', o, W_, 2.35, 2.35, 2.2, 32, 3.2, ref=R[:, 1], arc=(-93, 93), teinte=ton, sort=.2); b('crane_ame', (0, 3.0, -4), (11, 5.6, 13), 'j_ecaille', t=2.4, den=2); b('museau_ame', (0, 2.0, -13), (8.2, 3.6, 8.4), 'j_ecaille', t=2.4, den=2)
    for i, x in enumerate((-3.1, -1.05, 1.05, 3.1)):                    # le bout du museau, deux rangees, et les narines
        for j, y in enumerate((.95, 2.75)): b(f'museau_{i+1}{j+1}', (x*(1 if j == 0 else .93), y, -17.5), (2.3, 2.1, 1.6), 'j_ecaille', (6*j, -x*5, 0), t=4.6-.5*j+hasard(r)*.7)
    M.rond('narine_bosse_right', o, at(2.5, 4.0, -15.9), (2.4, 1.8, 3.0), R@ry(-8), 'j_ecaille', .22, t=3.6); b('narine_right', (3.45, 3.7, -16.3), (.7, .9, 1.4), 'j_griffe', (0, -14, 0)); i0 = len(M.boxes)-4
    b('palais', (0, -.25, -7.4), (9.4, 1.1, 14.6), 'j_gueule', t=.2, pli=2)
    # la levre : une ligne d'ecailles claires au ras des dents
    for i in range(8): z = -16.4+2.45*i; w = float(np.interp(z, (-17.6, -12, -6, 1), (4.4, 5.2, 6.4, 6.4))); b(f'levre_right_{i+1}', (w-.35, .15, z), (1.7, 1.7, 2.7), 'j_ecaille', (0, float(np.interp(z, (-17, -9, -5, 1), (12, 8, 5, -3))), 0), t=5.9+hasard(r)*.6)
    # dents du haut : plus grandes devant
    for i in range(7): z = -15.9+2.02*i; w = float(np.interp(z, (-17.6, -12, -6, 1), (3.7, 4.4, 5.4, 5.4))); M.pic(f'dent_h_right_{i+1}', o, at(w, -.4, z), R@rx(180)@rz(5), 1.45, (2.3, 2.9, 2.2, 2.6, 2.0, 2.2, 1.6)[i], 'd_spk', 'j_dent', 45)
    for i, x in enumerate((.95, 2.85)): M.pic(f'dent_av_right_{i+1}', o, at(x, -.3, -16.9), R@rx(174), 1.4, (1.9, 2.6)[i], 'd_spk', 'j_dent', 45)
    # l'oeil : une orbite sombre, l'iris orange, l'arcade noire qui porte la corne
    b('orbite_right', (6.25, 4.35, -6.6), (1.5, 3.5, 3.7), 'j_griffe', (0, 5, 0)); M.box('oeil_right', o, (.7, 2.4, 2.5), at(6.95, 4.25, -6.8), R@ry(5), 'j_oeil', 'nsewud', 6); b('paupiere_right', (6.85, 5.85, -6.6), (1.7, 1.2, 4.6), 'j_plaque', (6, 5, -8), t=.4); b('sous_oeil_right', (6.9, 2.55, -6.5), (1.4, 1.1, 4.0), 'j_ecaille', (0, 5, 6), t=3.0)
    b('arcade_right_1', (5.7, 7.3, -7.8), (3.6, 1.9, 5.0), 'j_plaque', (10, 6, -10), t=.3); b('arcade_right_2', (5.5, 7.4, -11.2), (2.8, 1.6, 3.2), 'j_plaque', (20, 10, -12), t=.1); b('arcade_right_3', (6.0, 7.9, -3.6), (3.2, 2.0, 4.4), 'j_plaque', (4, 0, -8), t=.2)
    P_ = [V(5.5, 8.5, -11.0), V(5.8, 9.2, -8.6), V(6.0, 9.7, -7.6), V(6.4, 10.8, -5.0), V(6.6, 11.3, -4.2), V(6.9, 12.2, -2.2)]
    for i, (a, c) in enumerate(zip(P_, P_[1:])): g = (3.2, 3.3, 3.1, 2.8, 2.2)[i]; n = 'j_corne' if i%2 == 0 else 'j_plaque'; M.bar(f'corne_right_{i+1}', o, at(*a), at(*c), g, g*.92, n, up=R[:, 1], ext=.3, t=(0, .3, .5, .7, 1.)[i])
    M.bar('corne_right_pointe', o, at(6.9, 12.2, -2.6), at(7.1, 13.0, -1.0), 1.4, 1.3, 'j_corne', up=R[:, 1], ext=.3, t=1.6)
    # la joue et le voile de la gueule
    for i, (y, z, h, d) in enumerate(((-1.6, -.9, 3.2, 3.6), (-1.5, 2.2, 3.4, 3.2), (-4.2, 1.6, 2.6, 3.6))): b(f'joue_right_{i+1}', (6.0-.2*i, y, z), (2.2, h, d), 'j_ecaille', (0, -3, 0), t=4.4+hasard(r)*.6)
    b('voile_right', (4.9, -3.0, -2.6), (.8, 6.4, 5.4), 'j_gueule', (8, 0, 4), t=-.3, pli=1); b('voile2_right', (4.6, -2.0, -5.6), (.6, 3.6, 3.2), 'j_gueule', (22, 0, 6), t=.1, pli=1); b('gorge', (0, -3.6, 1.2), (10, 7, 3), 'j_gueule', t=-1.4); g = [q for q in M.boxes[i0:] if 'right' in q.name]
    M.boxes[i0:] = [q for q in M.boxes[i0:] if 'right' not in q.name]+g; M.mirror(len(M.boxes)-len(g))
def machoire(M):
    T0 = M.bones['machoire']['W']; R = M.bones['machoire']['R']; r = RS(41); at = lambda *v: T0+R@(V(*v)*[1, 1, ZF]); o = 'machoire'; b = lambda n, c, t_, mat, e=(0, 0, 0), den=4, q=o, **p: M.box(n, q, t_, at(*c), R@fromE(e), mat, 'nsewud', den, **p)
    H = [(0, 0, -16.4, 3.8, .5, 3.0), (0, 0, -14, 4.3, .5, 3.6), (0, 0, -9.6, 4.9, .5, 4.0), (0, 0, -5.6, 5.6, .5, 4.7), (0, 0, -1.4, 6.1, .5, 5.5), (0, 0, 2.2, 5.8, .5, 5.4)]; W_ = [tuple(at(*q[:3]))+q[3:] for q in H]
    def cote(u, a, r): return float(np.clip(r.normal(.1, .45), -.9, .9))+(.4 if abs(a) > 150 else 0)
    M.peau('menton', o, W_, 2.7, 2.6, 2., 42, 3., ref=R[:, 1], arc=(87, 273), teinte=cote, mat='j_ventre', sort=.3); b('plancher', (0, -1.3, -7.4), (8.2, 1.2, 13.4), 'j_gueule', t=.3, pli=2); b('menton_ame', (0, -2.5, -5), (8.6, 2.0, 11.4), 'j_ventre', t=-.6, den=2)
    for i, x in enumerate((-2.55, -.85, .85, 2.55)): b(f'bout_{i+1}', (x, -1.4, -16.3), (1.95, 2.9, 1.5), 'j_ventre', (-4, -x*6, 0), t=.2+float(r.normal(0, .3)))
    i0 = len(M.boxes)
    for i in range(4): z = -4.6+2.3*i; b(f'gencive_right_{i+1}', (float(np.interp(z, (-5, 3), (5.4, 5.9))), -.6, z), (1.5, 2.2, 2.5), 'j_ecaille', (0, 4, 0), t=5.4+hasard(r)*.7)
    for i in range(6): z = -14.4+2.1*i; w = float(np.interp(z, (-15.8, -9.6, -3, 2), (3.0, 4.0, 4.9, 5.2))); M.pic(f'dent_b_right_{i+1}', o, at(w, -.2, z), R@rz(-5), 1.4, (2.5, 2.0, 2.4, 1.9, 2.1, 1.5)[i], 'd_spk', 'j_dent', 45)
    for i, x in enumerate((.85, 2.4)): M.pic(f'dent_bav_right_{i+1}', o, at(x, -.1, -15.8), R@rx(-6), 1.35, (1.7, 2.4)[i], 'd_spk', 'j_dent', 45)
    M.mirror(i0)
    for i, (y, z, w, d, e) in enumerate(((-.4, -4.4, 5.6, 4.4, 4), (.1, -7.8, 5.3, 4.2, 10), (1.1, -11., 4.4, 3.6, 18))): b(f'langue_{i+1}', (0, y, z), (w, 1.5-.15*i, d), 'j_langue', (e, 0, 0), q='langue', t=.2*i)
# ------------------------------------------------------------------ bras et mains (cote droit, recopie a gauche)
def griffe(M, n, bone, c, F, L_, w, mat='j_griffe'):
    """griffe recourbee : F, -Y va vers la pointe, -Z est le dessus"""
    p = V(*c); a = 0
    for i, (k, l) in enumerate(((1., .34), (.86, .30), (.62, .24))): Q = F@rx(a); M.box(f'{n}_{i+1}', bone, (w*k, L_*l+.5, w*k*1.06), p+Q@V(0, -L_*l/2, 0), Q, mat, 'nsewud', 4, t=.25*i); p = p+Q@V(0, -L_*l, 0); a += 14
    M.pic(n+'_bout', bone, p+F@rx(a)@V(0, .3, 0), F@rx(a)@rx(180), w*.5, L_*.24, 'x_spk', mat, 45)
def bras(M):
    r = RS(51); g = lambda bas_=4.2: (lambda u, a, r: bas_+.5*u+hasard(r)*.95-(.7 if abs(a) > 120 else 0)); i0 = len(M.boxes); u = norm(COUDE-EPAULE); A = [tuple(EPAULE-u*3.4)+(2.9, 2.9, 2.9), tuple(EPAULE-u*.4)+(4.1, 4.2, 4.2), tuple(EPAULE+u*3)+(3.8, 3.9, 3.9), tuple(EPAULE*.36+COUDE*.64)+(3.1, 3.2, 3.2), tuple(COUDE)+(2.7, 2.7, 2.7), tuple(COUDE+u*1.8)+(1.9, 1.9, 1.9)]
    M.peau('haut_right', 'bras_right', A, 2.4, 2.3, 1.9, 52, 2.2, ref=(0, 0, -1), teinte=g(4.0)); M.ame('haut_ame_right', 'bras_right', A, 3.6, (0, 0, -1))
    v = norm(POIGNET-COUDE); A = [tuple(COUDE-v*1.8)+(2.1, 2.1, 2.1), tuple(COUDE+v*.6)+(2.9, 3.0, 3.0), tuple(COUDE*.55+POIGNET*.45)+(2.9, 2.9, 2.9), tuple(POIGNET-v*.6)+(2.5, 2.3, 2.3), tuple(POIGNET+v*1.2)+(2.1, 1.8, 1.8)]
    M.peau('avant_right', 'avant_bras_right', A, 2.3, 2.2, 1.8, 53, 2.2, ref=(0, 1, 0), teinte=g(4.6)); M.ame('avant_ame_right', 'avant_bras_right', A, 3.2, (0, 1, 0))
    o = 'main_right'; q = lambda n, c, t_, t, e=(0, 0, 0): M.rond(n, o, POIGNET+R_MAIN@V(*c), t_, R_MAIN@fromE(e), 'j_ecaille', .2, t=t); q('paume_right', (0, -1.6, 0), (5.6, 4.0, 3.0), 5.2); [q(f'dos_main_right_{i+1}', (-1.8+1.8*i, -1.7+.3*abs(i-1), -1.15), (2.0, 3.2, 1.7), 5.8+hasard(r)*.6, (0, 0, (-1+i)*8)) for i in range(3)]
    for i in range(3):
        o = f'doigt{i+1}_right'; W0, F = M.bones[o]['W'], M.bones[o]['R']; a = F@rx(-12); c = F@rx(14); p1 = W0+a@V(0, -2.0, 0)
        M.rond(o+'_a', o, W0+a@V(0, -.9, 0), (2.2, 2.9, 2.4), a, 'j_ecaille', .22, t=6.0+hasard(r)*.5); M.rond(o+'_b', o, p1+c@V(0, -.9, 0), (2.1, 2.4, 2.3), c, 'j_ecaille', .22, t=5.6+hasard(r)*.5); griffe(M, o+'_griffe', o, p1+c@V(0, -1.7, 0), c@rx(8), 4.0, 1.85)
    M.mirror(i0)
def jambes(M):
    r = RS(61); i0 = len(M.boxes); g = lambda b_, k=1.: (lambda u, a, r: b_+.6*u+hasard(r)*k-(.6 if abs(a) > 125 else 0)); AV_ = (0, 0, -1)
    A = [tuple(HANCHE+V(.2, 5.6, .6))+(3.4, 4.2, 4.2), tuple(HANCHE+V(.9, 2.6, .2))+(5.3, 6.6, 6.4), tuple(HANCHE+V(1.7, -1.6, -1.6))+(6.0, 7.3, 6.9), tuple(HANCHE+V(2.7, -5.6, -4.2))+(5.7, 6.4, 6.2), tuple(GENOU+V(-.3, 1., .4))+(4.8, 4.9, 4.9), tuple(GENOU+V(.2, -1.8, -.2))+(3.6, 3.6, 3.6)]
    M.peau('cuisse_right', 'cuisse_right', A, 2.5, 2.4, 2.1, 62, 2.3, ref=AV_, teinte=g(3.9, 1.1)); M.ame('cuisse_ame_right', 'cuisse_right', A, 4.2, AV_)
    v = norm(CHEVILLE-GENOU); A = [tuple(GENOU-v*2.2)+(3.4, 3.4, 3.4), tuple(GENOU+v*.6)+(4.5, 4.6, 4.8), tuple(GENOU*.6+CHEVILLE*.4)+(4.3, 4.2, 4.6), tuple(GENOU*.2+CHEVILLE*.8)+(3.6, 3.4, 3.6), tuple(CHEVILLE+v*1.4)+(3.0, 2.8, 2.8)]
    M.peau('tibia_right', 'tibia_right', A, 2.4, 2.3, 2., 63, 2.3, ref=(0, 1, -1), teinte=g(4.3)); M.ame('tibia_ame_right', 'tibia_right', A, 3.6, (0, 1, -1))
    A = [tuple(CHEVILLE+V(-.1, 2.0, 1.2))+(2.6, 2.5, 2.6), tuple(CHEVILLE+V(0, -.2, .2))+(3.8, 3.7, 3.8), tuple(CHEVILLE*.45+BALLE*.55+V(0, .4, 0))+(4.2, 3.9, 4.0), tuple(BALLE+V(0, .9, 1.4))+(4.7, 3.6, 4.2), tuple(BALLE+V(0, -.6, 1.2))+(4.6, 3.4, 4.0)]
    M.peau('pied_right', 'pied_right', A, 2.4, 2.1, 1.9, 64, 2.5, ref=(0, .6, -1), teinte=g(4.8)); M.ame('pied_ame_right', 'pied_right', A, 3., (0, .6, -1)); M.rond('talon_right', 'pied_right', BALLE+V(-.1, -.4, 4.4), (7.4, 3.9, 4.6), I3, 'j_ecaille', .24, t=4.7);
    o = 'orteils_right'; M.rond('dessus_right', o, BALLE+V(0, .1, -.4), (9.4, 4.4, 4.6), I3, 'j_ecaille', .24, t=5.2)
    for i in range(3):
        a = (-17, 0, 17)[i]; Q = ry(-a); c = BALLE+V((-3.9, 0, 3.9)[i], -.2, (-1.6, -2.4, -1.6)[i]); M.rond(f'orteil_right_{i+1}a', o, c+Q@V(0, 0, -.9), (3.7, 4.0, 5.0), Q, 'j_ecaille', .22, t=5.6+hasard(r)*.5); M.rond(f'orteil_right_{i+1}b', o, c+Q@V(0, -.3, -4.6), (3.5, 3.5, 3.6), Q@rx(-6), 'j_ecaille', .22, t=6.1+hasard(r)*.5)
        for j, (k, y, z, l) in enumerate(((3.3, -.2, -7.0, 2.9), (2.9, -.6, -9.0, 2.6), (2.1, -1.1, -10.7, 2.0))): M.rond(f'ongle_right_{i+1}{"abc"[j]}', o, c+Q@V(0, y, z), (k, k*.98-.1*j, l), Q@rx(-7*j), 'j_griffe', .24, t=.3*j)
    M.mirror(i0)
def predateur():
    M = J(); squelette(M); tronc(M); tete(M); machoire(M); bras(M); jambes(M); return M
