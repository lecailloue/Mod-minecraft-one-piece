"""Ce que partagent les elements (tenebres, feu, glace, magma, lumiere) : un poing serre, un souffle d'explosion, et de nouvelles matieres (spirale, magma fissure, cristal, soleil)."""
from homies import *
TEN = hx('040107 0b0514 170a28 291245 452070 6e38a6 a468dc dcb4fa'); MAG = hx('120808 221010 35191a 4c2620 68382a 8a5038'); LAV = hx('5a0c04 a81c06 e8420c ff7a1a ffb43a ffe68a fffbe0'); GLA = hx('0f3c6a 1f6cac 409fda 78caf2 a8e5fc d6f6ff ffffff'); LUM = hx('8c5c04 d89a12 ffcb2a ffe86a fff5ae fffce0 ffffff')
H3 = lambda a, b, c: np.modf(np.abs(np.sin(a*12.9898+b*78.233+c*37.719+1.7)*43758.547))[0]
def cellules(P, k, sd=0.):
    """bruit de Voronoi dans l'espace : distance au bord de la cellule la plus proche, et le numero de la cellule"""
    Q = np.asarray(P)/k+sd; I = np.floor(Q); F1 = np.full(Q.shape[:-1], 9.); F2 = np.full(Q.shape[:-1], 9.); N_ = np.zeros(Q.shape[:-1])
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                J = I+[dx, dy, dz]; a, b, c = J[..., 0], J[..., 1], J[..., 2]; S_ = J+np.stack([H3(a, b, c), H3(b, c, a+9), H3(c, a+5, b)], -1); d = np.linalg.norm(S_-Q, axis=-1); m = d < F1; F2 = np.where(m, F1, np.minimum(F2, d)); N_ = np.where(m, H3(a+3, b+1, c+7), N_); F1 = np.where(m, d, F1)
    return (F2-F1)*k, N_
Y.update(e_magma=(LAV, 1, 'magma'), e_soleil=(FEU, 1, 'soleil'), e_cristal=(GLA, .60, 'cristal'), e_glace=(GLA, 1, 'cristal'), e_bloc=(GLA, .24, 'cristal'), e_spirale=(TEN, .96, 'spirale'), e_noir=(TEN, 1, 'nuit'), e_givre=(GLA, .86, 'givre'))
pg.ALPHA |= {'e_spirale', 'e_givre'}; pg.NOSOLID |= {'e_soleil', 'e_cristal', 'e_bloc', 'e_spirale', 'e_givre'}
AVANT_E = pm.paint
def paint(b, f, X):
    m = b.mat
    if m not in Y or Y[m][2] not in ('magma', 'soleil', 'cristal', 'spirale', 'nuit', 'givre'): return AVANT_E(b, f, X)
    R, A_, g = Y[m]; p = b.p; sd = seed(b.name)+ord(f); U, W, w, h = X['U'], X['V'], X['w'], X['h']; sh = U.shape; n = X['n']; M_ = len(R)-1; px = 1/b.den+.02; t = p.get('t', 0.); eS, eT, eB = np.minimum(U, w-U), W, h-W; d = np.minimum(eS, np.minimum(eT, eB)); k = W/max(h, .1); aot = np.clip((X['ao']-.14)/.64, 0, 1); al = np.full(sh, float(A_)); gl = np.ones(sh); petit = min(w, h) < 1.1; n2 = vn(U, W, 1.5, sd)-.5
    if g == 'magma':                                                    # croute sombre, fissures de lave ; "chaud" : la croute est plus mince
        D_, N_ = cellules(X['P'], p.get('maille', 4.6), .37); D_ = D_+.8*(vn(U*1.3+30, W*1.3, 1., sd)-.5); ch = p.get('chaud', 0.); L_ = .55+ch; s = np.clip(M_*.98-4.2*np.clip(D_, 0, 9)/max(L_, .1), 0, M_)+t; lave = D_ < L_; bord = (D_ >= L_) & (D_ < L_+.7); c = 1.6+2.1*N_+.9*max(n[1], 0)-1.*max(-n[1], 0)+.9*n2+p.get('t', 0.); c = np.where(d < px, c+.6, c); col = np.where(lave[..., None], rampe(R, np.clip(s, 1.2, M_)), rampe(MAG, np.clip(c*(.55+.45*aot), 0, 5))); col = np.where(bord[..., None], rampe(R, np.full(sh, .9)), col); return col, al, np.where(lave | bord, 1., 0.)
    if g == 'soleil': D_, N_ = cellules(X['P'], p.get('maille', 5.4), .11); s = M_*.36+t+2.4*np.clip(D_/1.8, 0, 1)*(.35+N_)-1.5*np.clip(1-D_/.9, 0, 1)+1.1*n2+(1.4*(N_ > .80)); return rampe(R, np.clip(s, 0, M_)), al, gl
    if g == 'cristal':                                                  # glace : faces a facettes, biseaux blancs, reflets et veines
        re = np.abs((U*.9+W*.6+sd % 11) % 9.-2.4) < .75; ve = np.abs(vn(U*.5, W*.28, 1., sd+8)-.5) < .035; s = M_*.56+t+1.1*max(n[1], 0)-1.*max(-n[1], 0)-.5*abs(n[0])+(.5-k)*1.0+1.0*n2; s = np.where(re, s+1.2, s); s = np.where(ve, s+1.4, s); s = s if petit else np.where(d < px, s+1.9, s)
        if A_ < 1: al = np.where(re | ve, A_+.22, al*(1+.35*n2)); al = np.where(d < px, min(.92, A_+.44), al)
        return rampe(R, np.clip(s, 0, M_)), al, np.full(sh, 1. if A_ < 1 else 0.)
    if g == 'nuit':                                                     # tenebres : noir profond, reflets violets sur les aretes, volutes
        v = vn(U*.7+sd % 40, W*.45, 1., sd)-.5; s = 1.3+t+1.2*max(n[1], 0)+1.6*np.clip(v*2.2, 0, 1)+.6*n2; s = np.where(d < px, s+(1.9 if not petit else 1.1), s); return rampe(R, np.clip(s*(.7+.3*aot), 0, M_)), al, gl
    if g == 'givre': x, y = (2*U-w)/w, (2*W-h)/h; r_ = np.hypot(x, y); an = np.arctan2(x, y); D_, N_ = cellules(np.stack([X['lx'], X['ly'], X['lx']*0], -1), 9., .2); br = np.abs(((np.degrees(an)+360) % 30)-15)*r_*w/115; et = (br < .55+.35*np.sin(r_*34)) & (r_ < .97); s = M_*(.46+.18*N_)+.8*n2; al = np.where(r_ < 1-.10*N_, .34+.22*N_, 0); s = np.where(D_ < .8, M_*.95, np.where(et, M_*.92, s)); al = np.where((D_ < .8) & (al > 0), .86, np.where(et & (al > 0), .80, al)); return rampe(R, np.clip(s, 0, M_)), np.where(al < .11, 0, al), gl
    # spirale : un disque de tenebres qui tourne, son coeur noir et son anneau de lumiere
    x, y = (2*U-w)/w, (2*W-h)/h; r_ = np.hypot(x, y); an = np.arctan2(x, y); br = p.get('bras', 4); c0 = p.get('coeur', .24); on = np.sin(br*an-p.get('tour', 9.)*np.log(np.maximum(r_, .03)*3.2)+1.2*(vn(x*9+20, y*9+20, 1., 7)-.5)); q = np.clip((r_-c0)/(1-c0), 0, 1); s = 1.4+2.6*np.clip(on, 0, 1)**1.6*(1-.35*q)+.8*(vn(x*16+40, y*16+40, 1., 9)-.5); al = np.where(r_ < c0, 1, np.clip(A_*(1.04-q**1.7*.9)*np.where(on > -.35, 1, .55+.3*(1-q)), 0, 1)); s = np.where(r_ < c0, .2, s); an_ = np.abs(r_-c0-.018) < .02; s = np.where(an_, M_, s); al = np.where(an_, 1, al); fin = np.clip((1-r_)/.10, 0, 1); al = np.where(r_ < 1, al*fin, 0); al = np.where(al < .11, 0, np.round(al*12)/12); return rampe(R, np.clip(s, 0, M_)), al, gl
pm.paint = paint
class E(H):
    def poing(s, n, bone, m, c=(0, 0, 0), k=1., F=I3, **p):
        """un poing serre, les phalanges vers -Z, le pouce a gauche (main droite) : 16 de large, 14 de haut, 26 de long avec le poignet"""
        c = V(*c); q = lambda j, x, T_, E_=(0, 0, 0), r=.2, **o: s.rond(f'{n}_{j}', bone, c+F@(V(*x)*k), V(*T_)*k, F@fromE(E_), m, r, 1, **{**p, **o})
        q('dos', (0, .4, 2.2), (15.4, 11.6, 11)); q('paume', (0, -3.4, 1), (13.6, 6.4, 10), t=p.get('t', 0)-.5); q('poignet', (.4, -.2, 11), (11.4, 10, 9.4), r=.16); q('poignet_b', (.6, -.4, 17.4), (12.6, 11.2, 5), r=.16)
        for i, (x, dy, dz) in enumerate(((-5.7, -.3, .5), (-1.9, .5, -.2), (1.9, .4, 0), (5.7, -.5, .8))): q(f'doigt{i+1}_a', (x, 3.6+dy, -5+dz), (3.7, 4.4, 7.2), (6, 0, 0)); q(f'doigt{i+1}_b', (x, -.6+dy, -8.6+dz), (3.6, 7.6, 4.0), (-5, 0, 0), t=p.get('t', 0)+.3); q(f'doigt{i+1}_c', (x, -4.7+dy*.5, -6+dz), (3.4, 3.4, 5.4), t=p.get('t', 0)-.4); q(f'jointure{i+1}', (x, 5.6+dy, -2.6+dz), (4.0, 2.6, 4.2), r=.28, t=p.get('t', 0)+.5)
        q('pouce_a', (-8.0, -2.6, -1.6), (4.4, 4.6, 8), (0, -10, 0)); q('pouce_b', (-5.8, -4.0, -8.2), (7.4, 4.0, 4.4), (0, 24, 8), t=p.get('t', 0)+.3); q('pouce_c', (-1.2, -4.2, -10.2), (5., 3.5, 3.6), (0, 8, 4), t=p.get('t', 0)+.2)
    def etoile(s, n, bone, N, r0, L_, larg, mat, graine=1, croix=.7, den=2, alea=.25, bones=True, **p):
        """N langues qui jaillissent dans toutes les directions"""
        r = RS(graine)
        for i in range(N): y = 1-2*(i+.5)/N; a = math.radians(137.5*i); q = math.sqrt(max(0, 1-y*y)); d = V(q*math.sin(a), y, q*math.cos(a)); k = norm(np.cross(d, (.3, .2, 1))); l = L_*(1+r.uniform(-alea, alea)); s.langue(f'{n}_{i+1}', bone, [tuple(d*r0), tuple(d*(r0+l*.36)+k*l*.10), tuple(d*(r0+l*.70)-k*l*.07), tuple(d*(r0+l)+k*l*.10)], [larg*.9, larg, larg*.62, .3], tuple(k), mat, croix=croix, den=den, ep=.6, bones=bones, **p)
def flamboie(g, noms, t, L, a=5., b=12., h=.14, k=2):
    for i, n in enumerate(noms): p = 1.7*i; w = 2*math.pi*k*t/L; g.tourne(n, .6*a*sin(w+p+1), .4*a*sin(w+p+2), a*sin(w+p)); g.tourne(n+'_b', .7*b*sin(w+p+.1), 0, b*sin(w+p-.9)); g.taille(n, 1+.4*h*sin(1.5*w+p) if k%2 == 0 else 1, 1+h*sin(1.5*w+2.1*i) if k%2 == 0 else 1+h*sin(2*w+2.1*i), 1)
S_ = lambda t, L, k=1, p=0.: sin(2*math.pi*k*t/L+p)
