"""Le Titan solaire : colosse d'or de 9 blocs (16 unites = 1 bloc, face vers -Z, le sol a y = 0).

Le corps est couvert de dalles d'or posees une a une sur des surfaces arrondies (coque) ; la coupe afro est faite de cubes.
La droite du modele est +X ; le cote gauche est la copie miroir du droit.
"""
import math, os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); sys.path.insert(0, os.path.join(ICI, "kit"))
import numpy as np, pm, pg, matieres
from kit import *
from pg import hx, rampf, mix, vn, sm, h2, seed
V = lambda *a: np.array(a, float); I3 = np.eye(3)
# ------------------------------------------------------------------ matieres (couleurs relevees sur la planche)
OR = hx('341000 541f00 743000 954600 b65d02 d47806 ec960a f8b820 fcd648 fdee86'); CUIR = hx('270e02 3c1705 542509 6b3410 834517 9c5a22 b87434 d29450'); LUM = hx('a24000 d06600 ec8e08 fab41e ffd04a ffe48c fff3c8 fffdf0')
pg.NOSOLID |= {'t_lum'}; pg.ALPHA |= {'t_voile'}; pg.NOSOLID |= {'t_voile'}
CLES = [norm(v) for v in ((.30, .62, -.72), (-.30, .62, -.72), (.34, .70, .62), (-.34, .70, .62))]
AVANT = pm.paint
def rampe(R, s, q=6):
    """degrade par paliers, quelle que soit la longueur de la palette"""
    m = len(R)-1; s = np.clip(np.round(np.asarray(s, float)*q)/q, 0, m); i = np.minimum(s.astype(int), m-1); f = (s-i)[..., None]; return R[i]*(1-f)+R[i+1]*f
def paint(b, f, X):
    m = b.mat
    if not m.startswith('t_'): return AVANT(b, f, X)
    p = b.p; sd = seed(b.name)+ord(f); U, V_, w, h = X['U'], X['V'], X['w'], X['h']; sh = U.shape; al = np.ones(sh); gl = np.zeros(sh); aot = np.clip((X['ao']-.18)/.62, 0, 1); main_ = b.bone.startswith(('main', 'doigt', 'pouce')); aot = .80+.20*aot if main_ or p.get('clair') else aot; ec = p.get('ech', 1); U, V_, w, h = U*ec, V_*ec, w*ec, h*ec; px = ec/b.den+.02; eT, eB, eL, eR = V_, h-V_, U, w-U
    n = X['n']; ny = float(n[1])*(.35 if main_ else 1); t = p.get('t', 0.); n2 = vn(U, V_, 1.6, sd)-.5; nz = h2(X['iu'], X['iv'], np.full(sh, sd))-.5; petit = min(w, h) < 1.2
    def biseau(s, haut, cote, bas):
        if petit: return s+haut*.4
        s = np.where(eB < px, s-bas, s); s = np.where((eR < px) & (eB >= px), s-cote*.55, s); s = np.where((eL < px) & (eB >= px), s+cote, s); return np.where(eT < px, s+haut, s)
    if m in ('t_or', 't_chev', 't_lisse', 't_lis'):
        cle = max(float(n@k) for k in CLES[:2]); dos = max(float(n@k) for k in CLES[2:]); ecl = 1.9*sm(.82, .99, np.array(cle))+1.4*sm(.82, .99, np.array(dos))
        s = {'t_or': 5.35, 't_chev': 5.5, 't_lisse': 6.7, 't_lis': 6.35}[m]+t+float(ecl)*(.6 if m == 't_chev' else .25 if main_ else 1.)+1.05*max(ny, 0)-2.7*max(-ny, 0)
        s = s+(.5-V_/h)*(1.15 if m != 't_lisse' else .4)*min(1, h/4)+(.5-U/w)*.55+.45*n2+.12*nz
        s = biseau(s, *{'t_or': (1.1, .6, .95), 't_chev': (1.2, .7, 1.7), 't_lisse': (.8, .4, .8), 't_lis': (.9, .5, 1.6)}[m])
        if m == 't_chev': c = np.minimum(eL, eR)+np.minimum(eT, eB); s = np.where(c < 1.15, s-2.2, np.where(c < 1.6, s-.7, s))        # coins rabattus
        for q in p.get('trait', {}).get(f, []): s = np.where((U >= q[0]*w) & (U <= q[2]*w) & (V_ >= q[1]*h) & (V_ <= q[3]*h), q[4], s)
        col = rampe(OR, np.clip(s*({'t_chev': .34, 't_lisse': .72}.get(m, .42)+{'t_chev': .66, 't_lisse': .28}.get(m, .58)*aot), 0, 9)); gl = np.where(np.full(sh, bool(p.get('brille')) and f == 'n'), 1., gl)
    elif m == 't_cuir':                                                # cuir brun, un rien quadrille
        cu, cv = 3.4, 2.7; i, j = np.floor(U/cu+.5*(np.floor(V_/cv) % 2)), np.floor(V_/cv); g = h2(i, j, np.full(sh, sd+3))-.5; trait = ((V_/cv) % 1 < px/cv) | (((U/cu+.5*(j % 2)) % 1) < px/cu)
        s = 3.9+t+.8*g+.6*n2+.2*nz+(.5-V_/h)*.7+.6*max(ny, 0)-1.3*max(-ny, 0); s = np.where(trait, s-.55, s) if min(w, h) > 3 else s; s = biseau(s, .9, .4, .7); col = rampe(CUIR, np.clip(s*(.50+.50*aot), 0, 7))
    elif m == 't_oeil': d = np.minimum(np.minimum(eL, eR), np.minimum(eT, eB)); s = 6.4+.6*(d > px); col = rampe(LUM, s+nz*.2); gl = np.ones(sh)
    elif m in ('t_lum', 't_voile'):                                    # lumiere solaire : coeur blanc, bord dore
        lv = p.get('lv', 4.6); d = np.minimum(np.minimum(eL, eR), np.minimum(eT, eB)); s = lv+p.get('coeur', 1.1)*np.clip(d/(min(w, h)*.35+1e-6), 0, 1)-.5*(not petit)+.35*n2+.12*nz; col = rampe(LUM, np.clip(s, 0, 7)); gl = np.ones(sh)
    else: raise KeyError(m)
    return col, al, gl
pm.paint = paint
BATIR = pg.build
def batir(*a, **k): k.setdefault('maxd', 11.); return BATIR(*a, **k)
pg.build = batir
# ------------------------------------------------------------------ surfaces dallees
def repere(y, z):
    """colonnes X, Y, Z : Y suit y, Z au plus pres de z"""
    y = norm(y); z = np.asarray(z, float); z = norm(z-y*np.dot(y, z)); return np.stack([np.cross(y, z), y, z], 1)
class Courbe:
    """superellipse horizontale ; l'angle 0 est devant (-z), 90 a droite (+x) ; parcourue a pas egaux entre a0 et a1"""
    def __init__(s, rx_, rf, rb, n, a0=-180., a1=180., cx=0., cz=0.):
        a = np.radians(np.linspace(a0, a1, 1201)); q, c = np.sin(a), np.cos(a); s.x = cx+rx_*np.sign(q)*np.abs(q)**(2/n); s.z = cz-np.sign(c)*np.where(c > 0, rf, rb)*np.abs(c)**(2/n); s.L = np.r_[0, np.cumsum(np.hypot(np.diff(s.x), np.diff(s.z)))]; s.a = np.degrees(a)
    def __call__(s, u): t = u*s.L[-1]; return np.interp(t, s.L, s.x), np.interp(t, s.L, s.z)
    def angle(s, u): return float(np.interp(u*s.L[-1], s.L, s.a))
def ton(r, vif=.07, creux=.10):
    """la nuance d'une dalle : la plupart se ressemblent, quelques-unes brillent, d'autres sont sombres"""
    k = r.rand(); return r.uniform(1.5, 2.2) if k < vif else r.uniform(-1.6, -.9) if k > 1-creux else float(np.clip(r.normal(0, .55), -1.1, 1.1))
def dalle(M, nom, bone, P, ep, mat, C=V(0, 0, 0), R=I3, pente=1., marge=.35, sort=0., den=3, faces='nsewud', **p):
    """une plaque posee sur le quadrilatere P (bas gauche, bas droite, haut gauche, haut droite, vu de dehors a l'envers : x croit avec l'angle)"""
    P = [np.asarray(q, float) for q in P]; x = (P[1]-P[0]+P[3]-P[2])/2; y = (P[2]-P[0]+P[3]-P[1])/2; y = y*V(pente, 1, pente); X = norm(x); Y = norm(y-X*np.dot(X, y)); Z = np.cross(X, Y); F = R@np.stack([X, Y, Z], 1); c = C+R@(sum(P)/4)+F@V(0, 0, ep/2-sort)
    return M.box(nom, bone, (np.linalg.norm(x)+marge, abs(np.dot(Y, y))+marge, ep), c, F, mat, faces, den, **p)
def coque(M, nom, bone, rangs, larg, ep=3.4, C=V(0, 0, 0), R=I3, n=2.4, arc=(-180, 180), graine=1, mat='t_or', pente=.75, sail=.35, N=None, impair=False, saute=None, teinte=0., vif=.07, creux=.10, marge=.35, den=3, **p):
    """rangs : (y, rx, r avant, r arriere[, cx, cz]) de bas en haut ; une rangee de dalles entre deux lignes"""
    r = RS(graine); out = []
    for k in range(len(rangs)-1):
        A, B = [Courbe(q[1], q[2], q[3], n, *arc, *(q[4:6] if len(q) > 4 else ())) for q in rangs[k:k+2]]; L = (A.L[-1]+B.L[-1])/2; nb = N or max(1, round(L/larg))
        if N is None and arc == (-180, 180): nb = 2*max(2, round(L/larg/2))+(1 if impair else 0)
        for i in range(nb):
            u0, u1 = i/nb, (i+1)/nb; am = (A.angle((u0+u1)/2)+B.angle((u0+u1)/2))/2
            if saute and saute(k, am): continue
            f = lambda K, u, y: V(K(u)[0], y, K(u)[1]); P = [f(A, u0, rangs[k][0]), f(A, u1, rangs[k][0]), f(B, u0, rangs[k+1][0]), f(B, u1, rangs[k+1][0])]; t = ton(r, vif, creux); s = r.uniform(0, sail*.36)+(sail*.62 if (i+k) % 2 else 0)
            out.append(dalle(M, f'{nom}_{k+1}_{i+1}', bone, P, ep, mat, C, R, pente, marge, s, den, t=t+teinte, **p))
    return out
def couvercle(M, nom, bone, y, rx_, rf, rb, larg, C=V(0, 0, 0), R=I3, n=2.6, ep=3., cx=0., cz=0., bombe=0., sens=1, graine=1, den=3, teinte=0., vif=.07, creux=.08, mat='t_or', garde=None, **p):
    """dalles a plat qui ferment le dessus (sens = 1) ou le dessous (-1) d'un muscle"""
    r = RS(graine); nx = max(1, round(2*rx_/larg)); dx = 2*rx_/nx
    for i in range(nx):
        x = -rx_+dx*(i+.5); q = max(.05, 1-min(.97, (abs(x)+dx*.2)/rx_)**n)**(1/n); z0, z1 = -rf*q, rb*q; nz_ = max(1, round((z1-z0)/larg)); dz = (z1-z0)/nz_
        for k in range(nz_):
            z = z0+dz*(k+.5); a, b = abs(x)/rx_, (-z/rf if z < 0 else z/rb)
            if garde and not garde(x+cx, z+cz): continue
            F = R@rz(-bombe*x/rx_*sens)@rx(bombe*z/max(rf, rb)*sens)@(I3 if sens > 0 else rx(180)); h = y+sens*(r.uniform(0, .13)+.22*((i+k) % 2)-bombe*.09*(a*a+b*b)); M.box(f'{nom}_{i+1}_{k+1}', bone, (dx+.3, ep, dz+.3), C+R@V(x+cx, h-sens*ep/2, z+cz), F, mat, 'nsewu', den, t=ton(r, vif, creux)+teinte, **p)
def coussin(M, nom, bone, C, rx_, ry_, rf, rb, rgs, larg, e=2.5, R=I3, bas=-.9, haut=.9, bord=None, cap=(1, 1), **k):
    """superellipsoide dalle : muscles, epaules ; "bord" : le flanc interieur reste droit, a cette distance du milieu du corps"""
    T = np.linspace(bas, haut, rgs+1); q = lambda t: (1-min(1, abs(t))**e)**(1/e); C = np.asarray(C, float); cx = (lambda t: rx_*q(t)+bord-C[0]) if bord is not None else lambda t: 0.; coque(M, nom, bone, [(t*ry_, rx_*q(t), rf*q(t), rb*q(t), cx(t), 0.) for t in T], larg, C=C, R=R, **k)
    kk = {a: k[a] for a in ('n', 'graine', 'den', 'teinte', 'mat', 'clair') if a in k}
    for t, s_, oui in ((haut, 1, cap[0]), (bas, -1, cap[1])):
        if oui: couvercle(M, nom+('_haut' if s_ > 0 else '_bas'), bone, t*ry_, rx_*q(t)-1.2, rf*q(t)-1.2, rb*q(t)-1.2, larg, C-R@V(0, .7*s_, 0), R, cx=cx(t), bombe=9, sens=s_, **kk)
# ------------------------------------------------------------------ squelette
EPAULE, COUDE, POIGNET = V(37, 92, 7), V(51.6, 75, 6), V(56.6, 54.5, .6)
R_BRAS = repere(EPAULE-COUDE, (0, 0, 1)); R_AVANT = repere(COUDE-POIGNET, (0, 0, 1)); R_MAIN = repere((.04, 1, .08), (0, 0, 1)); L_MAIN = 19.4
HANCHE, GENOU, CHEVILLE = V(21.8, 46, 0), V(22.4, 26, -1.5), V(22.8, 9.5, 0); R_PIED = ry(-11)
DOIGTS = (-10.8, -3.6, 3.6, 10.8); PHAL = (11.8, 9.6, 6.8); PLI = (-87, -92, -86)
def squelette(M):
    B = M.bone; B2 = M.bone2; B('titan', None, (0, 0, 0)); B('bassin', 'titan', (0, 50, 0)); B('ventre', 'bassin', (0, 56, 0)); B('poitrine', 'ventre', (0, 80, 3)); B('cou', 'poitrine', (0, 102, 4)); B('tete', 'cou', (0, 106, 3)); B('cheveux', 'tete', (0, 120, 3))
    B2('epaule_right', 'poitrine', (27, 97, 7)); B2('bras_right', 'epaule_right', EPAULE, R_BRAS); B2('avant_bras_right', 'bras_right', COUDE, R_AVANT); B2('main_right', 'avant_bras_right', POIGNET, R_MAIN)
    for i, z in enumerate(DOIGTS):
        o = POIGNET+R_MAIN@V(-.2, -L_MAIN+1.2, z); F = R_MAIN; q = 'main_right'
        for k in range(3):
            F = F@rz(PLI[k]); n = f'doigt{i+1}_{k+1}_right'; B2(n, q, o, F); o = o+F@V(0, -PHAL[k], 0); q = n
    o = POIGNET+R_MAIN@V(-.6, -4.8, -12.9); F = R_MAIN@rz(-86); B2('pouce_1_right', 'main_right', o, F); B2('pouce_2_right', 'pouce_1_right', o+F@V(0, -10.6, 0), R_MAIN@rz(-1))
    for n, a in (('avant', 38), ('cote', 88), ('dos', 146)): B2(f'jupe_{n}_right', 'bassin', V(28*math.sin(math.radians(a)), 53, -28*math.cos(math.radians(a))), ry(-a))
    B('pagne', 'bassin', (0, 50, -31.5)); B('pagne_dos', 'bassin', (0, 53, 21.5)); B2('cuisse_right', 'bassin', HANCHE); B2('tibia_right', 'cuisse_right', GENOU); B2('pied_right', 'tibia_right', CHEVILLE, R_PIED)
# ------------------------------------------------------------------ corps
def tronc(M):
    box = M.box
    L = [(51, 26, 28.5, 20.5), (56.5, 28, 33, 21.8), (62, 29.2, 37.4, 22.6), (67.6, 29.7, 39.3, 23), (73, 29.3, 38.2, 23.2), (77.6, 28, 35, 23.2), (81.4, 26.6, 30.6, 23), (84.6, 25.6, 25, 23)]
    coque(M, 'ventre', 'ventre', L, 5.7, 4.6, n=2.25, graine=11, pente=.62, sail=.45, arc=(-124, 124)); couvercle(M, 'ventre_haut', 'ventre', 84.6, 24.6, 24.4, 12, 6, n=2.25, bombe=6, graine=14, garde=lambda x, z: z < -9)
    coque(M, 'flanc', 'poitrine', [(82, 26.6, 24, 23), (88, 26.8, 19, 23), (94, 27.6, 17, 23), (99.8, 28, 16.5, 22.6), (104.6, 25, 15, 20.5), (108, 16.5, 12, 15.5)], 5.8, 4.2, n=2.6, graine=12, pente=.8, teinte=-.25, arc=(-118, 118))
    for y0, y1, w, d, z in ((50, 79, 42, 42, -4), (79, 103, 44, 26, 4.5)): box(f'noyau_{y0}', 'ventre' if y0 < 60 else 'poitrine', (w, y1-y0, d), (0, (y0+y1)/2, z), I3, 't_or', 'nsewud', 1, t=-2.6)
    i0 = len(M.boxes)
    pec = [(81., 12.3, 11.6), (84.4, 14.2, 15.4), (88.4, 14.9, 17.2), (92.8, 15, 16.6), (97, 14.6, 14.2), (100.6, 13.4, 10.4)]; coque(M, 'pec_right', 'poitrine', [(y, w, d, 8, w+.5, 0) for y, w, d in pec], 5.2, 4.4, C=V(0, 0, -12.6), n=3., arc=(-116, 120), graine=21, pente=.95, vif=.10)
    couvercle(M, 'pec_right_haut', 'poitrine', 100.9, 12.2, 9.4, 7, 5.4, C=V(0, 0, -12.6), n=3., cx=13.9, bombe=5, graine=22)
    rg = [(55.6, 26.6, 10.8), (61.5, 28, 12.6), (67.5, 28.8, 14.8), (74, 29.4, 16.4), (81, 30, 17.4), (87.5, 30.2, 18), (94, 30.2, 17.8), (99.6, 29.2, 16), (103.4, 26, 12.4)]
    for a, b, os_, g in ((0, 4, 'ventre', 31), (4, 8, 'poitrine', 32)): coque(M, f'dos{a}_right', os_, [(y, w/2, 8, d, w/2+.35, 0) for y, w, d in rg[a:b+1]], 6.6, 4.2, C=V(0, 0, 9.4), n=3.7, arc=(70, 282), graine=g, pente=.85, vif=.05, sail=.3)
    for k in range(8): y = 59+5.9*k; box(f'echine_{k+1}', 'ventre' if y < 80 else 'poitrine', (4.4, 6.1, 4), (0, y, 8.4+np.interp(y, [q[0] for q in rg], [q[2] for q in rg])-3.4-.12*(k % 2)), I3, 't_or', 'sewud', 3, t=(-1.5, -1.2, -1.7)[k % 3])
    # trapeze : deux marches entre le cou et l'epaule
    for k, (x, y, w, h, d) in enumerate(((12.4, 104.4, 9.4, 5.6, 19), (20.2, 102.9, 9, 4.8, 21), (27.6, 100.9, 8, 4.6, 20))):
        for j in range(3): box(f'trapeze_right_{k+1}_{j+1}', 'poitrine', (w, h, d/3+.2), (x, y+.07*j, 5+(j-1)*d/3), rz(-8-3*k), 't_or', 'nsewud', 3, t=(.1, -.2, .3)[(j+k) % 3])
    M.mirror(i0)
def tete(M):
    b = lambda n, c, s, mat='t_lisse', e=(0, 0, 0), bone='tete', den=4, **p: M.c(n, bone, c, s, mat, e=e, den=den, **p)
    coque(M, 'cou', 'cou', [(97, 10, 11, 10), (102.4, 9.6, 10.4, 10), (107, 9.2, 10, 10)], 5.4, 3, n=3, C=V(0, 0, 3.5), graine=41, teinte=-.7)
    u, v = 1/20., 1/20.6; Z = -13.4
    b('visage', (0, 113.9, Z+9), (20, 20.6, 18), trait=dict(n=[(5.1*u, 13.6*v, 14.9*u, 15.1*v, 1.2), (5.1*u, 15.1*v, 14.9*u, 15.6*v, 7.6), (.1*u, 6.4*v, 6.8*u, 7.*v, 3.2), (13.2*u, 6.4*v, 19.9*u, 7.*v, 3.2)]))
    b('front', (0, 121.9, Z+.5), (20.5, 3.6, 2.2), t=-.3); b('nez', (0, 116.4, Z-1.5), (5.5, 7.4, 4), t=.35); b('nez_racine', (0, 119.6, Z-.7), (4.6, 2, 2.2), t=.1); b('levre', (0, 107.7, Z-.2), (9.4, .9, 1.1), t=.5)
    i0 = len(M.boxes)
    b('oeil_right', (6.5, 118.9, Z-.15), (6.4, 3, .9), 't_oeil'); b('arcade_right', (6.6, 120.75, Z-.5), (6.8, .9, 1.7), t=.2); b('tempe_right', (9.9, 112.6, Z+1.7), (1.1, 15.4, 3), t=-.2); b('machoire_right', (10.1, 108.4, Z+8.6), (1., 9.2, 9), t=-.5); M.mirror(i0)
def cheveux(M):
    r = RS(53); C = V(0, 123.4, 1.6); E = V(25.6, 18.9, 22.)
    # le fond, sombre, qui bouche les vides entre les cubes
    coque(M, 'coiffe', 'cheveux', [(y, *[k*math.sqrt(max(.05, 1-(y/16.)**2)) for k in (21.5, 17.8, 17.8)]) for y in (-15.4, -9, 0, 9, 13.6, 15.6)], 10.5, 3.5, C=C, n=2.2, graine=52, teinte=-2.4, vif=0, creux=0, sail=.2, saute=lambda k, a: abs(a) < 47 and k < 2, den=2)
    for s_ in (1, -1):
        for j, (x, y, z) in enumerate(((13.2, 119, -4), (18.6, 118.4, -4.4), (13.4, 113.8, -2.4), (18.8, 113.2, -2), (13.2, 108.8, .2), (18.2, 108.4, .8), (13.2, 104.6, 3.4))): N = norm((.42*s_, -.12, -.9)); M.box(f'favori_{"right" if s_ > 0 else "left"}_{j+1}', 'cheveux', (r.uniform(4.9, 5.9), r.uniform(4.7, 5.6), 8), V(x*s_, y, z+3.4), repere(V(0, 1, 0)-N*N[1], -N)@fromE((r.uniform(-8, 8), r.uniform(-8, 8), r.uniform(-9, 9))), 't_chev', 'nsewud', 3, t=r.uniform(-.7, .2))
    k = 0
    for j, ph in enumerate((90, 77.5, 65.5, 53.5, 41.5, 29.5, 17.5, 5.5, -6.5, -18.5, -30.5, -42.5, -55, -68)):
        q = math.radians(ph); nb = max(1, round(2*math.pi*24.6*math.cos(q)**(.8 if ph < 0 else 1)/6.05)); a0 = r.uniform(0, 360) if j < 4 else 180/nb*(j % 2)
        for i in range(nb):
            a = math.radians(a0+360/nb*i+r.uniform(-2.4, 2.4)); c_ = math.cos(q)**(.80 if ph < 0 else .94); d = V(c_*math.sin(a), math.sin(q), -c_*math.cos(a)); N = norm(d/E); P = C+E*d; w, h, e = r.uniform(4.8, 6.1), r.uniform(4.6, 5.7), 8.6
            # le visage reste degage ; sur les cotes la coupe recule vers les oreilles
            if P[1]-2.4 < 121.2 and P[2] < -7.6+.88*max(0, 121.8-P[1]) and (P[1] < 119.5 or abs(P[0]) < 13): continue
            up = V(0, 1, 0) if abs(N[1]) < .93 else V(0, 0, 1); F = repere(up-N*np.dot(up, N), -N)@fromE((r.uniform(-7, 7), r.uniform(-7, 7), r.uniform(-7, 7))); k += 1; t = ton(r, .10, .12)*.8+(.25 if (i+j) % 2 else -.35)
            M.box(f'boucle_{k}', 'cheveux', (w, h, e), P+N*((r.uniform(.8, 2.5) if (i+j) % 2 else r.uniform(-1.6, .1))-e/2+1.8), F, 't_chev', 'nsewud', 3, t=t)
def bras(M):
    i0 = len(M.boxes); e = lambda x, y, z: EPAULE+R_BRAS@V(x, y, z)
    coussin(M, 'deltoide_right', 'bras_right', V(39, 90, 7), 15., 13.6, 17.4, 16.6, 5, 6.2, e=2.6, n=2.6, R=rz(22), graine=61, pente=.85, ep=4.6, vif=.09, cap=(1, 0))
    coque(M, 'biceps_right', 'bras_right', [(-24.4, 12.6, 13.4, 13.2, .7, 0), (-19, 13, 14.2, 13.8, .9, 0), (-13.4, 12.6, 14, 13.8, .9, 0), (-8, 11.6, 13, 12.8, .6, 0)], 6., 4., C=EPAULE, R=R_BRAS, n=2.7, graine=62, pente=.9, teinte=-.15)
    M.box('os_bras_right', 'bras_right', (14, 26, 16), e(0, -13, 0), R_BRAS, 't_or', 'nsewud', 1, t=-2.6)
    # l'avant-bras : un tonneau qui grossit jusqu'au bracelet
    coque(M, 'avant_bras_right', 'avant_bras_right', [(-17.8, 14.2, 14.4, 14.2), (-12.2, 14.9, 15.2, 15), (-6.6, 15, 15.3, 15.1), (-1, 14.3, 14.8, 14.6), (4.2, 12.4, 13, 12.8), (7.4, 9.4, 10, 9.8)], 6.1, 4.2, C=COUDE, R=R_AVANT, n=2.6, graine=63, pente=.85, vif=.09); couvercle(M, 'coude_right', 'avant_bras_right', 7.6, 9.6, 10.2, 10, 6, COUDE, R_AVANT, bombe=9, graine=67); couvercle(M, 'poignet_right', 'avant_bras_right', -22.4, 13.2, 13.4, 13.2, 6.4, COUDE, R_AVANT, n=2.7, sens=-1, bombe=4, graine=68, teinte=-.5)
    M.box('os_avant_bras_right', 'avant_bras_right', (18, 24, 18), COUDE+R_AVANT@V(0, -9, 0), R_AVANT, 't_or', 'nsewud', 1, t=-2.6)
    for k, (y0, y1, g, mat, t, ep) in enumerate(((-23.2, -21.9, 1.1, 't_lis', 0, 3.2), (-22, -18.8, .5, 't_or', -.9, 3.), (-18.9, -17.5, 1.1, 't_lis', 0, 3.2))): coque(M, f'bracelet{k+1}_right', 'avant_bras_right', [(y0, 14.2+g, 14.2+g, 14.2+g), (y1, 14.2+g, 14.2+g, 14.2+g)], 6.3, ep, C=COUDE, R=R_AVANT, n=2.7, graine=64+k, mat=mat, teinte=t, vif=0, creux=0, sail=.1)
    # la main : la paume regarde la cuisse (-X), les doigts sont replies
    m = lambda x, y, z: POIGNET+R_MAIN@V(x, y, z)
    coque(M, 'paume_right', 'main_right', [(-L_MAIN-2.6, 6.6, 13.6, 13.6, 5.9), (-15.6, 7.5, 14.5, 14.5, 6.8), (-9.6, 7.6, 14.3, 14.2, 6.9), (-3.6, 7.6, 13.5, 13.4, 6.95), (3.4, 7.3, 12.2, 12.2, 6.8)], 7., 3.4, C=POIGNET, R=R_MAIN, n=4.4, graine=71, pente=1., sail=.3, vif=.06); M.box('os_main_right', 'main_right', (10, 19, 20), m(6.4, -9.8, 0), R_MAIN, 't_or', 'nsewud', 2, t=-1.2); couvercle(M, 'paume_bas_right', 'main_right', -L_MAIN-2.6, 6.4, 13.4, 13.4, 6.8, POIGNET, R_MAIN, n=4.4, cx=6.6, sens=-1, bombe=5, graine=72)
    for i, z in enumerate(DOIGTS):
        for k in range(3):
            n = f'doigt{i+1}_{k+1}_right'; F = M.bones[n]['R']; o = M.bones[n]['W']; l = PHAL[k]; g = (6.95, 7., 6.6)[k]*(1, 1.01, 1, .97)[i]; q = (8, 7.8, 6.8)[k]
            M.box(f'phalange{i+1}_{k+1}_right', n, (q, l-.9, g), o+F@V(0, -l/2-(.25 if k else -.4), 0), F, 't_or', 'nsewud', 3, t=(.0, .25, .8)[k]+(-.1, .15, -.1, .05)[i]); M.box(f'jointure{i+1}_{k+1}_right', n, (q-.9, q-.7, g-.8), o, F, 't_or', 'nsewud', 2, t=-1.5)
    for k, (l, g) in enumerate(((11, 8.6), (7.4, 8.))):
        n = f'pouce_{k+1}_right'; F = M.bones[n]['R']; o = M.bones[n]['W']; M.box(f'pouce_ph{k+1}_right', n, (g, l-.8, g), o+F@V(0, -l/2-(0 if k == 0 else .3), 0), F, 't_or', 'nsewud', 3, t=(.05, .7)[k]); M.box(f'pouce_joint{k+1}_right', n, (g-1, g-1, g-1), o, F, 't_or', 'nsewud', 2, t=-1.4)
    M.mirror(i0)
def jambes(M):
    i0 = len(M.boxes)
    coque(M, 'cuisse_right', 'cuisse_right', [(26.4, 12.4, 16, 15.2, 0, -1.4), (32, 13.2, 17.2, 16.2, 0, -.9), (37.6, 13.6, 17.6, 16.8, 0, -.4), (43.2, 13.4, 17.2, 16.8, 0, 0), (49, 11.8, 15, 15, 0, 0)], 6.5, 4.2, C=V(22, 0, 0), n=2.7, graine=81, pente=.85, vif=.08)
    M.box('os_cuisse_right', 'cuisse_right', (17, 24, 22), (22, 37, -.4), I3, 't_or', 'nsewud', 1, t=-2.6)
    coque(M, 'genou_right', 'tibia_right', [(21.6, 13.5, 17.8, 16.2), (27.6, 13.2, 17.3, 15.8)], 6.4, 4.4, C=V(22.4, 0, -1.2), n=2.8, graine=82, teinte=.25, vif=.08); couvercle(M, 'rotule_right', 'tibia_right', 27.2, 11.2, 15, 13.6, 6.6, C=V(22.4, 0, -1.2), n=2.8, bombe=9, graine=85, teinte=-.3); coussin(M, 'boule_genou_right', 'tibia_right', (22.4, 25.4, -.9), 11.7, 13.4, 15.4, 14, 3, 6.6, e=2.1, n=2.6, bas=.05, haut=.9, cap=(1, 0), graine=89, clair=1, teinte=-.35); couvercle(M, 'jarret_right', 'cuisse_right', 26.8, 11.4, 15, 14.2, 7, C=V(22, 0, -1.4), n=2.7, sens=-1, bombe=7, graine=86, teinte=-.6)
    coque(M, 'mollet_right', 'tibia_right', [(9., 11.8, 14.4, 15, 0, 1), (15.6, 12.5, 15.7, 16, 0, .4), (21.8, 12.6, 16.2, 15.8, 0, -.6)], 6.5, 4.2, C=V(22.6, 0, -.4), n=2.8, graine=83, pente=.85, vif=.08); M.box('os_tibia_right', 'tibia_right', (16, 20, 21), (22.5, 18, -.6), I3, 't_or', 'nsewud', 1, t=-2.6)
    # le pied : des marches, cinq orteils
    f = lambda x, y, z: CHEVILLE*V(1, 0, 1)+R_PIED@V(x+2.6, y, z); b = lambda n, c, s, **p: M.box(n+'_right', 'pied_right', s, f(*c), R_PIED, 't_or', 'nsewud', 3, **p); r = RS(84)
    x = -15.6
    for i, w in enumerate((7.3, 6.5, 6.2, 5.9, 5.5)):
        l = (12.6, 12.2, 11.4, 10.4, 9.2)[i]; z0 = -26.6+(0, .2, .9, 2., 3.4)[i]; b(f'orteil{i+1}', (x+w/2, 2.75, z0+l/2), (w-.4, 5.5, l), t=(.3, 0, .35, -.05, .2)[i]); b(f'orteil{i+1}_dos', (x+w/2, 6.1, z0+l/2+1.9), (w-1., 2.2, l-3), t=(.7, .5, .9, .4, .6)[i]); x += w
    for j, (y0, y1, wx, z0, z1, nx, nz_) in enumerate(((0, 7.8, 31.2, -15.4, 20.4, 5, 5), (7.6, 9.9, 28.4, -11.4, 18.6, 4, 4))):
        for i in range(nx):
            for k in range(nz_):
                if 0 < i < nx-1 and 0 < k < nz_-1: continue
                dx, dz = wx/nx, (z1-z0)/nz_; b(f'pied{j+1}_{i+1}_{k+1}', (-wx/2+dx*(i+.5), (y0+y1)/2+r.uniform(0, .25), z0+dz*(k+.5)), (dx+.12, y1-y0, dz+.12), t=ton(r, .06, .1))
    b('pied_coeur', (0, 5, 2), (24, 9.8, 26), t=-1.); couvercle(M, 'cou_de_pied_right', 'pied_right', 10.9, 11.2, 12.4, 14, 6.2, C=f(0, 0, 1.2), R=R_PIED, n=2.8, bombe=7, graine=87, teinte=-.1); couvercle(M, 'cheville_right', 'tibia_right', 9.4, 10.8, 13, 13.6, 7, C=V(22.6, 0, 0), n=2.8, sens=-1, bombe=5, graine=88, teinte=-.7); M.mirror(i0)
# ------------------------------------------------------------------ ceinture et jupe
TAILLE = (28.6, 33.4, 22.6)
def ceinture(M):
    def anneau(nom, y0, y1, arc, g):
        for q, (a, c, d, mat, t, ep) in enumerate(((y0, y0+1.5, .55, 't_lis', 0, 2.6), (y0+1.4, y1-1.4, 0, 't_cuir', -.3, 2.4), (y1-1.5, y1, .55, 't_lis', .2, 2.6))): R_ = [k+1.1+d for k in TAILLE]; coque(M, f'{nom}_{"abc"[q]}', 'bassin', [(a, *R_), (c, *R_)], 8.4, ep, n=2.3, arc=arc, graine=g+q, mat=mat, teinte=t, vif=0, creux=0, sail=.08, marge=.2, pente=1., den=4)
    anneau('ceinture', 53.4, 60.6, (33, 327), 91); anneau('ceinture_basse_right', 50.8, 58., (12, 34), 94); anneau('ceinture_basse_left', 50.8, 58., (-34, -12), 97)
    K_ = Courbe(*[k+1.5 for k in TAILLE], 2.3, -33.5, 33.5)
    for s, u in ((1, 1.), (-1, 0.)): x, z = K_(u); F = ry(-33.5*s); M.box('cran_'+('right' if s > 0 else 'left'), 'bassin', (1.7, 9.8, 2.8), V(x, 55.7, z)+F@V(0, 0, 1), F, 't_lis', 'nsewud', 4, t=.1)
    # la boucle : un cadre d'or, un soleil a huit rayons
    b = lambda n, c, s, mat='t_lis', e=(0, 0, 0), **p: M.c('boucle_or_'+n, 'bassin', V(0, 55, -35)+V(*c), s, mat, e=e, den=5, **p)
    b('fond', (0, 0, 1.2), (19, 12.4, 3), 't_cuir', t=-1.2); b('haut', (0, 6.3, .5), (21.4, 1.9, 3.6), t=.2)
    for s in (1, -1): q = 'right' if s > 0 else 'left'; b('cote_'+q, (9.8*s, .2, .55), (1.9, 12.6, 3.5)); b('bas_'+q, (8.*s, -6.2, .5), (5.6, 1.9, 3.6)); b('marche_'+q, (5.9*s, -7, .56), (1.7, 3, 3.5), t=-.1)
    b('bas', (0, -7.7, .5), (11.4, 1.8, 3.6), t=-.1); b('fond_bas', (0, -6.2, 1.3), (10.4, 2, 2.8), 't_cuir', t=-1.2)
    b('soleil', (0, 0, -.7), (5.2, 5.2, 1.4), t=-.4); b('soleil_coeur', (0, 0, -1.3), (3.5, 3.5, 1.2), t=.7)
    for i in range(4): F = rz(90*i); l = (2.1, 3.1)[i % 2]; b(f'rayon_{i+1}', F@V(0, 3.3+l/2, -.6), (1.3, l, 1.1) if i % 2 == 0 else (l, 1.3, 1.1), t=.4)
    for i, (sx, sy) in enumerate(((1, 1), (1, -1), (-1, -1), (-1, 1))):
        for j, d in enumerate((3.35, 4.45)): b(f'rayon_d{i+1}_{j+1}', (sx*(d+.35*j), sy*d, -.55-.04*j), (1.5, 1.4, 1.05), t=.4)
def pan(M, nom, bone, P, a, w, h, ouvre, ep=1.7, bord=1.25, t=0., vrille=0., cote=True):
    """un pan de cuir borde d'or : accroche en P, tourne vers l'angle a, ecarte de "ouvre" degres"""
    F = ry(-a)@rx(ouvre)@ry(vrille); b = lambda n, c, s, mat, **p: M.box(f'{nom}_{n}', bone, s, np.asarray(P, float)+F@V(*c), F, mat, 'nsewud', 3, **p)
    b('cuir', (0, -h/2, 0), (w, h, ep), 't_cuir', t=t); b('bas', (0, -h+bord/2-.1, -.05), (w+.3, bord, ep+.7), 't_lis', t=-.3)
    if cote: b('bord', (w/2-.35, -h/2+.4, -.04), (.8, h-2., ep+.4), 't_or', t=-1.2)
def jupe(M):
    K1, K2 = Courbe(*[k-.6 for k in TAILLE], 2.3, 0, 180), Courbe(*[k+.7 for k in TAILLE], 2.3, 0, 180); i0 = len(M.boxes); r = RS(101)
    zone = lambda a: 'jupe_avant_right' if a < 62 else 'jupe_cote_right' if a < 117 else 'jupe_dos_right'
    # de longs plis qui se chevauchent, bordes d'or en bas ; deux rabats courts sur la hanche
    for i in range(10):
        u = .125+(i+.5)*(.985-.125)/10; x, z = K1(u); a = K1.angle(u); pan(M, f'pli_right_{i+1}', zone(a), (x, 53.6+.12*(i % 2), z), a, 9.4, (16, 16.9)[i % 2]+(1.6 if i == 9 else .8 if 2 < i < 7 else 0), (8, 16, 22, 24, 24, 23, 21, 18, 15, 12)[i], t=r.uniform(-.35, .5), vrille=9)
    ev = lambda d: [k+d for k in TAILLE]
    coque(M, 'basque_right', 'jupe_cote_right', [(46.4, *ev(5.9)), (53.6, *ev(1.6))], 8.6, 2., n=2.3, arc=(36, 128), graine=103, mat='t_cuir', teinte=.35, pente=1., sail=.12, vif=0, creux=0); coque(M, 'basque_bord_right', 'jupe_cote_right', [(45.3, *ev(7.)), (46.7, *ev(6.3))], 8.6, 2.9, n=2.3, arc=(35.5, 128.5), graine=104, mat='t_lis', teinte=-.1, pente=1., sail=.1, vif=0, creux=0, marge=.2)
    for i in range(2, 12):
        u = (i+.5)/12; x, z = K1(u); a = K1.angle(u); F = ry(-a)@rx(19); M.box(f'doublure_right_{i+1}', zone(a), (10.4, 13.6, 1), V(x*.955, 53, z*.955)+F@V(0, -6.8, .6), F, 't_cuir', 'nsewud', 1, t=-1.5)
    pan(M, 'sangle_right', 'jupe_avant_right', (14.2, 51.5, -30.8), 14, 7.4, 15, 5, ep=2., t=.45); M.mirror(i0)
    # le pagne de devant, au bas en escalier ; celui de derriere, plus sombre
    def pagne(bone, y, z, h, e, t, tag, s):
        F = rx(e); o = V(0, y, z); b = lambda n, c, sz, mat='t_lis', **p: M.box(f'pagne{tag}_{n}', bone, sz, o+F@(V(*c)*V(1, 1, s)), F, mat, 'nsewud', 4, **p)
        b('toile', (0, -h/2, 0), (18.2, h, 1.6), 't_cuir', t=t); b('toile2', (0, -h-1.3, .02), (11.4, 3.4, 1.55), 't_cuir', t=t-.1); b('toile3', (0, -h-3.7, .04), (6.6, 2.4, 1.5), 't_cuir', t=t-.2)
        for q in (1, -1): k = 'r' if q > 0 else 'l'; b('bord_'+k, (q*9.5, -h/2, -.1), (2, h+.2, 2.4), t=-.1); b('marche1_'+k, (q*7.6, -h-.7, -.1), (5.7, 1.8, 2.36), t=-.2); b('mont1_'+k, (q*5.6, -h-1.7, -.12), (1.8, 3.4, 2.32), t=-.1); b('marche2_'+k, (q*4.4, -h-3.3, -.1), (3.8, 1.7, 2.36), t=-.2); b('mont2_'+k, (q*3.3, -h-4.2, -.12), (1.7, 2.8, 2.3), t=-.1)
        b('fond', (0, -h-5.2, -.1), (7.6, 1.7, 2.4), t=.1)
    pagne('pagne', 50.4, -32.6, 17.6, -9, -.75, '', 1); pagne('pagne_dos', 53, 22.6, 16.4, 11, -1.3, '_dos', -1)
# ------------------------------------------------------------------ lumiere solaire (invisible au repos : les os sont reduits a rien)
def anneau_lumiere(M, nom, bone, C, F, r_, nb, larg, ep, plein=.8, lv=4.6, graine=1, **p):
    """cercle fait de barreaux, dans le plan X-Y du repere F"""
    r = RS(graine); L = 2*math.pi*r_/nb
    for i in range(nb):
        if r.rand() > plein: continue
        a = 360/nb*i; Q = F@rz(-a); M.box(f'{nom}_{i+1}', bone, (L*r.uniform(.82, 1.04), larg*r.uniform(.8, 1.25), ep), np.asarray(C, float)+Q@V(0, r_, 0), Q, 't_lum', 'nsewud', 2, lv=lv+r.uniform(-.4, .9), **p)
def eclats(M, nom, bone, C, F, r0, r1, nb, t0, t1, graine, lv=5., plat=True, h=(0, 0)):
    """carres de lumiere semes en couronne"""
    r = RS(graine)
    for i in range(nb):
        a = 360/nb*(i+r.uniform(-.3, .3)); d = r.uniform(r0, r1); t = r.uniform(t0, t1); Q = F@rz(-a); M.box(f'{nom}_{i+1}', bone, (t, t, t*.45 if plat else t), np.asarray(C, float)+Q@V(0, d, 0)+F@V(0, 0, r.uniform(*h)), Q@rz(r.uniform(-25, 25)), 't_lum', 'nsewud', 2, lv=lv+r.uniform(-.8, 1.2))
def lumieres(M):
    B = M.bone; r = RS(201); W = M.bones['main_left']['W']; H = M.bones['main_left']['R']; m = lambda x, y, z: W+H@V(-x, y, z)            # repere de la main gauche, x compte vers le dos de la main
    # la paume qui s'allume : un pave de carreaux, blanc au centre
    i0 = len(M.boxes); wR, hR = M.bones['main_right']['W'], M.bones['main_right']['R']; M.bone2('paume_feu_right', 'main_right', wR+hR@V(-.6, -10.4, 0), hR)
    for i in range(5):
        for k in range(6):
            y, z = -10.6+(i-2)*4.6, (k-2.5)*4.6; d = math.hypot(y+10.6, z)/4.6
            M.box(f'lueur_right_{i+1}_{k+1}', 'paume_feu_right', (.7, 4.45, 4.5), wR+hR@V(-1.45+.10*d, y, z), hR, 't_lum', 'nsewud', 3, lv=float(np.interp(d, (0, .75, 1.6, 2.3, 3.2), (6.6, 6.3, 4.7, 3.2, 1.9))), coeur=.45)
    M.mirror(i0)
    # le cercle solaire autour de la main gauche
    C = m(4.5, -10.4, 0); F = H@ry(90); B('halo', 'main_left', C, H)
    for n in ('halo_grand', 'halo_petit', 'halo_rayons', 'halo_eclats'): B(n, 'halo', C, H)
    anneau_lumiere(M, 'grand', 'halo_grand', C, F, 37, 44, 1.4, 1.2, .93, 4.2, 211); anneau_lumiere(M, 'grand2', 'halo_grand', C, F, 34, 32, .6, .7, .7, 2.8, 212); anneau_lumiere(M, 'petit', 'halo_petit', C, F, 23.5, 28, 1., .9, .85, 3.8, 213)
    eclats(M, 'grand_carre', 'halo_grand', C, F, 35, 38.8, 22, 2., 4.6, 214); eclats(M, 'petit_carre', 'halo_petit', C, F, 22.4, 25, 12, 1.6, 2.9, 215); eclats(M, 'carre', 'halo_eclats', C, F, 26, 47, 28, 1.1, 3., 216, h=(-6, 6))
    for i in range(24): a = 15*i+r.uniform(-3, 3); d0, d1 = r.uniform(15, 20), r.uniform(29, 45); Q = F@rz(-a); M.box(f'trait_{i+1}', 'halo_rayons', (r.uniform(.35, .8), d1-d0, .4), C+Q@V(0, (d0+d1)/2, .4), Q, 't_lum', 'nsewud', 2, lv=r.uniform(2.6, 4.))
    # l'onde de choc : trois cercles au sol, des traits qui montent
    S = rx(90); B('onde', 'titan', (0, 0, 0))
    for k, (R_, nb, lg, pl) in enumerate(((62, 30, 2.2, .86), (84, 38, 2.8, .9), (108, 46, 4.4, .96))): b = f'onde_{k+1}'; B(b, 'onde', (0, 0, 0)); anneau_lumiere(M, f'cercle{k+1}', b, (0, 1.2+.3*k, 0), S, R_, nb, lg, 1.6+.5*k, pl, 4.3+.3*k, 221+k); eclats(M, f'dalle{k+1}', b, (0, 1.4+.3*k, 0), S, R_-5, R_+7, 9+5*k, 3, 6.4, 225+k)
    B('onde_traits', 'onde', (0, 0, 0))
    for i in range(30): a = math.radians(12*i+r.uniform(-4, 4)); d = r.uniform(96, 122); h = r.uniform(16, 58); M.box(f'jet_{i+1}', 'onde_traits', (r.uniform(.8, 1.7), h, r.uniform(.8, 1.7)), (d*math.sin(a), h/2+r.uniform(0, 8), -d*math.cos(a)), ry(-math.degrees(a)), 't_lum', 'nsewud', 1, lv=r.uniform(2.6, 4.8))
    # le poing solaire : une carapace de lumiere autour de l'avant-bras et du poing gauches, et sa trainee
    W2, A2 = M.bones['avant_bras_left']['W'], M.bones['avant_bras_left']['R']; B('poing_feu', 'main_left', m(0, -9, 0), H); P0 = lambda x, y, z: m(x, y, z)
    dx, dz, xc, y0_, y1_ = 17.6, 16.4, -1., -26.4, 27.
    for a_ in (-1, 1):
        for b_ in (-1, 1): M.box(f'arete_{a_+2}{b_+2}', 'poing_feu', (1.1, y1_-y0_, 1.1), P0(xc+a_*dx, (y0_+y1_)/2, b_*dz), H, 't_lum', 'nsewud', 1, lv=3.8)
        for k, y in enumerate((y0_, -9, 9)): e_ = 1.1-.2*k; M.box(f'cadre_x{a_+2}_{k+1}', 'poing_feu', (e_, e_+.2, 2*dz+1.4), P0(xc+a_*dx, y, 0), H, 't_lum', 'nsewud', 1, lv=(5.2, 3.4, 2.4)[k]); M.box(f'cadre_z{a_+2}_{k+1}', 'poing_feu', (2*dx, e_+.2, e_), P0(xc, y, a_*dz), H, 't_lum', 'nsewud', 1, lv=(5.2, 3.4, 2.4)[k])
    for i in range(4):                                                   # quatre grands doigts de lumiere, vus de face
        for k, (c_, h_, e_) in enumerate(((-13.4, 6.6, 2.2), (.4, 19.6, 4.2), (14.4, 6.8, 2.8))): M.box(f'doigt_feu_{i+1}_{k+1}', 'poing_feu', (h_, e_, 6.5), P0(xc+c_, y0_+1.6-e_/2-(.6 if i in (1, 2) else 0), (i-1.5)*7.9), H, 't_lum', 'nsewud', 2, lv=(2.4, 2.9, 1.9)[k]+(.2, .5, .3, 0)[i], coeur=1.3)
    for i in range(40):                                                  # ecailles de lumiere sur les flancs, serrees vers l'avant
        f = i % 4; y = y0_+(y1_-y0_)*r.rand()**1.8; u = r.uniform(-1, 1); t, l = r.uniform(2.6, 7), r.uniform(2.6, 7.5); s_ = 1 if f % 2 else -1
        c, sz = ((xc+s_*(dx+.5), y, u*(dz-4)), (1, l, t)) if f < 2 else ((xc+u*(dx-4), y, s_*(dz+.5)), (t, l, 1)); M.box(f'plaque_{i+1}', 'poing_feu', sz, P0(*c), H, 't_lum', 'nsewud', 2, lv=float(np.interp(y, (y0_, y1_), (4.6, 1.8)))+r.uniform(-.5, .5))
    B('poing_trainee', 'poing_feu', m(0, -9, 0), H)
    for i in range(34): a = r.uniform(0, 6.283); q = r.uniform(20, 38); y0 = r.uniform(-34, 26); l = r.uniform(14, 46); M.box(f'filet_{i+1}', 'poing_trainee', (r.uniform(.5, 1.3), l, r.uniform(.5, 1.3)), P0(q*math.cos(a), y0+l/2, q*math.sin(a)), H, 't_lum', 'nsewud', 1, lv=r.uniform(2.6, 5.))
    for i in range(30): a = r.uniform(0, 6.283); q = r.uniform(22, 44); t = r.uniform(1.4, 4.2); M.box(f'braise_{i+1}', 'poing_trainee', (t, t*r.uniform(1, 2.2), t), P0(q*math.cos(a), r.uniform(-44, 46), q*math.sin(a)), H@fromE(r.uniform(-30, 30, 3)), 't_lum', 'nsewud', 1, lv=r.uniform(3.4, 5.8))
    # la garde doree : un dome quadrille
    B('dome', 'titan', (0, 0, 0)); RD, HD, e = 98., 156., 2.55; pt = lambda t: (RD*max(0, math.cos(t))**(2/e), HD*max(0, math.sin(t))**(2/e)); T_ = np.linspace(0, math.pi/2, 2001); Q_ = np.array([pt(t) for t in T_]); L_ = np.r_[0, np.cumsum(np.hypot(*np.diff(Q_, axis=0).T))]; arc = lambda u: (np.interp(u*L_[-1], L_, Q_[:, 0]), np.interp(u*L_[-1], L_, Q_[:, 1])); NP, NM = 9, 20
    for i in range(NM):
        a = 360/NM*i; Q = ry(-a)
        for k in range(NP):
            (r0, y0), (r1, y1) = arc(k/NP), arc((k+1)/NP)
            if k == NP-1 and i % 4: continue
            if k == NP-2 and i % 2: continue
            v = V(0, y1-y0, r0-r1); M.box(f'meridien_{i+1}_{k+1}', 'dome', (1., np.linalg.norm(v)+.8, 1.), Q@V(0, (y0+y1)/2, -(r0+r1)/2), Q@repere(v, (0, 0, 1)), 't_lum', 'nsewud', 1, lv=r.uniform(1.6, 3.6))
    for k in range(NP):
        R_, y = arc(k/NP); nb = (NM, NM, NM, NM, NM, NM, NM, 10, 6)[k]; l = 2*R_*math.tan(math.pi/nb)
        for i in range(nb): Q = ry(-360/nb*(i+.5)); M.box(f'parallele_{k+1}_{i+1}', 'dome', (l+.5, 2.6 if k == 0 else 1., 3 if k == 0 else 1.), Q@V(0, y+(1.3 if k == 0 else 0), -R_), Q, 't_lum', 'nsewud', 1, lv=4.6 if k == 0 else r.uniform(1.8, 3.8))
    for i in range(26):                                                  # quelques carreaux pleins de lumiere
        k = r.randint(0, NP-3); a = 360/NM*(r.randint(0, NM)+.5); (r0, y0), (r1, y1) = arc(k/NP), arc((k+1)/NP); v = V(0, y1-y0, r0-r1); Q = ry(-a); t = r.uniform(3, 8); M.box(f'carreau_{i+1}', 'dome', (t, t, .7), Q@V(r.uniform(-7, 7), (y0+y1)/2+r.uniform(-4, 4), -(r0+r1)/2), Q@repere(v, (0, 0, 1)), 't_lum', 'nsewud', 1, lv=r.uniform(3.8, 5.6))
    # la transformation : une colonne de lumiere, des spirales, des carres qui montent
    B('colonne', 'titan', (0, 0, 0))
    for i in range(18): a = 2*math.pi*(i+r.uniform(-.3, .3))/18; q = r.uniform(13, 21); h = r.uniform(40, 178) if i % 3 else r.uniform(14, 46); t = r.uniform(.7, 1.9); M.box(f'faisceau_{i+1}', 'colonne', (t, h, t), (q*math.sin(a), h/2+r.uniform(0, 10), q*math.cos(a)), ry(r.uniform(0, 90)), 't_lum', 'nsewud', 1, lv=r.uniform(3., 5.8))
    anneau_lumiere(M, 'socle', 'colonne', (0, 1, 0), S, 20, 18, 3, 1.6, 1., 5., 241); anneau_lumiere(M, 'socle2', 'colonne', (0, .8, 0), S, 30, 22, 1.6, 1.2, .8, 4., 242); B('spirale', 'titan', (0, 0, 0))
    for i in range(72): u = i/71; a = 2.6*360*u; q = 29-4*math.sin(u*math.pi*2); y = 6+50*u; Q = ry(-a)@rz(6); M.box(f'spire_{i+1}', 'spirale', (2*math.pi*q*2.6/71*1.10, 1.2+1.9*math.sin(u*math.pi), 1.2), ry(-a)@V(0, y, -q), Q, 't_lum', 'nsewud', 1, lv=r.uniform(4., 6.))
    B('spirale_eclats', 'titan', (0, 0, 0))
    for i in range(34): a = r.uniform(0, 6.283); q = r.uniform(20, 46); t = r.uniform(1.6, 4.4); M.box(f'etincelle_{i+1}', 'spirale_eclats', (t, t, t), (q*math.sin(a), r.uniform(2, 120), q*math.cos(a)), fromE(r.uniform(-40, 40, 3)), 't_lum', 'nsewud', 1, lv=r.uniform(3.6, 5.8))
EFFETS = ('paume_feu_right', 'paume_feu_left', 'halo', 'onde', 'poing_feu', 'dome', 'colonne', 'spirale', 'spirale_eclats')
def corps():
    M = K(); squelette(M); tronc(M); tete(M); cheveux(M); bras(M); jambes(M); ceinture(M); jupe(M); return M
ECH = 32.; CACHE = V(0, 66, -2)
def range_effets(M):
    """chaque effet est reduit 32 fois, dans le ventre ou dans la main : le modele se regarde aussi sans animation"""
    fils = lambda n: [n]+[q for m in M.order if M.bones[m]['parent'] == n for q in fils(m)]
    for e in EFFETS:
        O = M.bones[e]['W'].copy(); O2 = CACHE if M.bones[e]['parent'] == 'titan' else O; F = set(fils(e))
        for n in F: M.bones[n]['W'] = O2+(M.bones[n]['W']-O)/ECH
        for b in M.boxes:
            if b.bone in F: b.c = O2+(b.c-O)/ECH; b.size = b.size/ECH; b.den = b.den*ECH; b.p['ech'] = ECH
def titan():
    M = corps(); lumieres(M); range_effets(M); return M
