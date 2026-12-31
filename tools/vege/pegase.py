"""Le pegase de la falaise : un guerrier masque aux flammes vertes, et ses trois formes. L'homme en armure de lames ; l'hybride, un centaure aile ; le pegase tout entier.
Chaque forme a son squelette (ph_, py_, pc_), taille dans le repere du corps debout (y : le sol a 0 ; z + : le devant ; sa droite vers x -). L'unite : l'homme en fait cent. client/PegaseRenderer les met a l'echelle, les anime
et les enflamme. Les mesures viennent des images de reference (tours des trois formes, details). Usage : python3 tools/vege/pegase.py [prefixe_os ...]"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sculptures as SC, titan as T_
from sculptures import *
from atelier import TEX, G, rot, Bloc
from titan import net, net64, brume, bruit64, repere, meche, HALO, HD as HD_T
HD = {}
# ------------------------------------------------------------------ les formes et leurs os
class Corps:
    def __init__(s, prefixe): s.p, s.OS, s.PIVOT = prefixe, {}, {}
    def os(s, nom, parent, x, y, z, fin=7.):
        def f(g):
            P = s.PIVOT.get(parent, (0, 0, 0)); s.PIVOT[nom] = (x, y, z); s.OS[nom] = (parent, (x-P[0], y-P[1], z-P[2]))
            def h(b): b.pose(None, (-x, -y, -z)); g(b)
            S[s.p+nom] = dict(f=h, fr="", en="", fin=fin); return g
        return f
    def paire(s, nom, parent, x, y, z, fin=7.):
        """Un membre de gauche (x > 0) et son reflet : g(b) dessine toujours la gauche."""
        def f(g):
            for sg, l in ((1, "_g"), (-1, "_d")):
                pa = parent+l if parent+l in s.PIVOT else parent; P = s.PIVOT.get(pa, (0, 0, 0)); n = nom+l; s.PIVOT[n] = (x*sg, y, z); s.OS[n] = (pa, (x*sg-P[0], y-P[1], z-P[2]))
                def h(b, sg=sg):
                    b.pose(None, (-x, -y, -z)); g(b)
                    if sg < 0:
                        for q in b.q: q[0], q[1], q[3], q[4] = (q[0]*(-1, 1, 1))[::-1], q[1][::-1], q[3][::-1], q[4]*(-1, 1, 1)
                S[s.p+n] = dict(f=h, fr="", en="", fin=fin)
            return g
        return f
PH, PY, PC = Corps("ph_"), Corps("py_"), Corps("pc_")
# ------------------------------------------------------------------ les matieres : 64 points pour 16 unites ; des pieces carrees, chacune sa nuance, comme les pixels de l'image
def pieces(nom, base, pas=6, ecart=.09, froid=.02, grain=.012, stries=None, lave=0.):
    """pas : la taille d'une piece, en points ; stries : (largeur, teintes, joint) des planches debout."""
    r = rg(nom); n = int(np.ceil(64/pas)); y, x = np.mgrid[0:64, 0:64]; dec = r.integers(0, pas, n+1); iy = y//pas; ix = (x+dec[iy])//pas % n; t = 1+ecart*(2*r.random((n, n))-1); f = froid*(2*r.random((n, n))-1); a = np.array(base, float)*t[iy % n, ix][..., None]*np.stack([1+f[iy % n, ix], np.ones((64, 64)), 1-f[iy % n, ix]], -1)
    if lave: a = a*(1+lave*np.clip(bruit64(r, 2, 4), -1, 1))[..., None]
    if stries:
        l, tons, j = stries; k = x//l; a = a*np.array(tons)[k % len(tons)][..., None]; a[(x % l) == 0] *= j
    net64(nom, a*(1+grain*(2*r.random((64, 64, 1))-1)))
LA, BA, AR, NU, LT, CH, CA, PO, NO, SO, RU, RF, VI, VC, OSA = "pg_lame", "pg_barre", "pg_arete", "pg_nuit", "pg_lattes", "pg_cheveu", "pg_cheveu_a", "pg_peau", "pg_noir", "pg_botte", "pg_ruban", "pg_ruban_f", "pg_vif", "pg_eclat", "pg_aile"
pieces(LA, (106, 99, 116), 8, .07); pieces(BA, (130, 123, 141), 8, .07); pieces(AR, (188, 180, 198), 8, .05); pieces(NU, (52, 50, 61), 7, .13, stries=(8, (1., .86, 1.08, .92), .74)); pieces(LT, (112, 105, 122), 7, .10, stries=(7, (1., 1.05, .62, 1.0, .98, .58, 1.04, .66, 1.0), .72))
pieces(CH, (162, 154, 172), 7, .09, lave=.05); pieces(CA, (208, 200, 216), 8, .04); pieces(PO, (246, 206, 186), 6, .04); pieces(NO, (24, 23, 30), 8, .12); pieces(SO, (84, 79, 94), 7, .13); pieces(RU, (30, 124, 100), 6, .10); pieces(RF, (16, 78, 66), 6, .14); pieces(VI, (22, 206, 142), 5, .08); pieces(VC, (240, 255, 250), 8, .02); pieces(OSA, (172, 165, 182), 9, .07); pieces("pg_tete", (76, 71, 84), 6, .10)
def vagues_(nom, fond, trait):
    """Les vagues en ecailles, claires sur le pagne sombre."""
    N = 512; y, x = (np.mgrid[0:N, 0:N]+.5)/8; m = np.zeros((N, N))   # 64 points : huit rangs de huit, une vague de 21 points
    for j in range(-1, 10):
        for i in range(-1, 5): d = np.hypot(x-(i*64/3+32/3*(j % 2)), y-(j*8+9)); k = (d < 12.2) & (y < j*8+9); m[k] = ((d > 10.4) | (d > 6.4) & (d < 8.3) | (d < 4.2) & (d > 2.2))[k]
    q = m.reshape(64, 8, 64, 8).mean((1, 3))[..., None]; r = rg(nom); n = 11; t = 1+.09*(2*r.random((n, n))-1); f = np.array(fond, float)*t[(np.mgrid[0:64, 0:64][0]//6) % n, (np.mgrid[0:64, 0:64][1]//6) % n][..., None]; net64(nom, f*(1-q)+np.array(trait, float)*q)
WA = "pg_vagues"; vagues_(WA, (92, 85, 102), (150, 142, 161)); HD.update({k: HD_T.pop(k) for k in list(HD_T) if k.startswith("pg_")})
# ------------------------------------------------------------------ les outils
O8 = np.array([(x, y, z) for x in (0, 1) for y in (0, 1) for z in (0, 1)])
def piece8(b, P, mat, bis=.3, arete=AR, sans="", mats={}, c=1., clair=1.):
    """Un solide a huit coins, P[x][y][z] : ses faces pleines, ses aretes cassees et claires ; la matiere suit la face, sans coupure."""
    P = np.asarray(P, float); I = np.zeros((2, 2, 2, 3, 3)); ctr = P.mean((0, 1, 2)); caches = sans.split(); nom = lambda ax, s: "-+"[s]+"xyz"[ax]; Cc = lambda ax, s, u, v: tuple(s if a == ax else u if a == (ax+1) % 3 else v for a in range(3)); dehors = lambda q: q if np.cross(np.subtract(q[2], q[0]), np.subtract(q[3], q[1]))@(np.mean(q, 0)-ctr) > 0 else q[::-1]
    for k in map(tuple, O8):
        for ax in range(3):
            p = P[k].copy()
            for o in range(3):
                if o != ax: j = list(k); j[o] ^= 1; d = P[tuple(j)]-P[k]; l = np.linalg.norm(d); p += d/max(l, 1e-6)*min(bis, l*.42)
            I[k][ax] = p
    for ax in range(3):
        for s in (0, 1):
            if nom(ax, s) in caches: continue
            b.face(dehors([I[Cc(ax, s, u, v)][ax] for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]), mats.get(nom(ax, s), mat), c)
    if bis <= 0: return
    for ax in range(3):
        i, j = (ax+1) % 3, (ax+2) % 3
        for si in (0, 1):
            for sj in (0, 1):
                if nom(i, si) in caches or nom(j, sj) in caches: continue
                k0, k1 = [0]*3, [0]*3; k0[ax], k1[ax] = 0, 1; k0[i] = k1[i] = si; k0[j] = k1[j] = sj; k0, k1 = tuple(k0), tuple(k1); b.face(dehors([I[k0][i], I[k1][i], I[k1][j], I[k0][j]]), arete, c*clair)
    for k in map(tuple, O8):
        if any(nom(a, s) in caches for a, s in enumerate(k)): continue
        t = I[k]; q = [t[0], t[1], t[2], t[2]]; n = np.cross(t[1]-t[0], t[2]-t[0]); b.face(q if n@(t.mean(0)-ctr) > 0 else [t[1], t[0], t[2], t[2]], arete, c*clair)
b8 = lambda x0, x1, y0, y1, z0, z1: np.array([[[(x, y, z) for z in (z0, z1)] for y in (y0, y1)] for x in (x0, x1)], float)
def bte(b, x0, x1, y0, y1, z0, z1, mat, R=None, bis=.3, **k):
    P = b8(min(x0, x1), max(x0, x1), min(y0, y1), max(y0, y1), min(z0, z1), max(z0, z1)); o = P.mean((0, 1, 2)); piece8(b, P if R is None else (P-o)@R.T+o, mat, bis, **k)
def dalle4(b, F, e, mat, bis=.25, n=None, **k):
    """Une plaque donnee par sa face de devant (bas-gauche, bas-droite, haut-droite, haut-gauche), epaisse de e."""
    F = np.asarray(F, float); n = unit(np.cross(F[2]-F[0], F[3]-F[1])) if n is None else unit(n); P = np.zeros((2, 2, 2, 3))
    for i, (x, y) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): P[x, y, 1], P[x, y, 0] = F[i], F[i]-n*e
    piece8(b, P, mat, bis, **k)
def barre(b, pts, n, l=1.7, e=1.5, mat=BA, bis=.32, arete=AR, c=1., bouts=(True, True)):
    """Une baguette large de l, epaisse de e, tournee vers n (un vecteur par point), qui suit pts ; les angles sont vifs, les bords clairs."""
    P = np.asarray(pts, float); k = len(P); l_, e_ = np.broadcast_to(np.asarray(l, float), (k,)), np.broadcast_to(np.asarray(e, float), (k,)); N = np.broadcast_to(np.asarray(n, float), (k, 3)); d = unit(np.diff(P, axis=0)); A = []
    for i in range(k):
        t = unit(d[max(0, i-1)]+d[min(k-2, i)]); m = unit(N[i]-t*(N[i]@t)); w = np.cross(t, m); f = 1/max(.6, t@d[min(k-2, i)]); a, q = l_[i]/2, e_[i]/2; h = min(bis, a*.5, q*.6); A.append([P[i]+w*x+m*z for x, z in ((a, q*f-h), (a-h, q*f), (-a+h, q*f), (-a, q*f-h), (-a, -q), (a, -q))])
    b.nappe(A, lambda i, j: arete if j in (0, 2) else mat, bas=mat if bouts[0] else None, haut=mat if bouts[1] else None, c=np.full((k, 6), c))
def lame_(b, pts, l, e, n, mat=CH, arete=CA, bis=.4, c=1., fl=0, cs=None):
    """Une meche en pointe : quatre pans et des aretes claires, large de l et epaisse de e a chaque point (le dernier peut finir a rien)."""
    P = np.asarray(pts, float); k = len(P); l_, e_ = np.broadcast_to(np.asarray(l, float), (k,)), np.broadcast_to(np.asarray(e, float), (k,)); N = np.broadcast_to(np.asarray(n, float), (k, 3)); g = unit(np.gradient(P, axis=0)); A = []
    for i in range(k):
        t = g[i]; m = unit(N[i]-t*(N[i]@t)); w = np.cross(t, m); a, q = max(l_[i], .04)/2, max(e_[i], .04)/2; h = min(bis, a*.45, q*.7); A.append([P[i]+w*x+m*z for x, z in ((a, q-h), (a-h, q), (-a+h, q), (-a, q-h), (-a*.8, -q), (a*.8, -q))])
    b.nappe(A, lambda i, j: arete if j in (0, 2) else mat, bas=mat, haut=mat, c=np.full((k, 6), c) if cs is None else np.repeat(np.asarray(cs, float)[:, None], 6, 1), fl=fl)
def cadre8(y, x0, x1, z0, z1, ch): return A_(*[(x, y, z) for x, z in ((x1, z1-ch), (x1-ch, z1), (x0+ch, z1), (x0, z1-ch), (x0, z0+ch), (x0+ch, z0), (x1-ch, z0), (x1, z0+ch))])
def A_(*q): return np.array(q, float)
def fut(b, L, mat, bas=True, haut=True, c=None): b.nappe([cadre8(*q) for q in L], mat, bas=(mat if isinstance(mat, str) else NU) if bas else None, haut=(mat if isinstance(mat, str) else NU) if haut else None, c=c)
def bague(b, y0, y1, x0, x1, z0, z1, ch, mat=BA, e=.35, arete=AR, dx=0.):
    """Un anneau a pans coupes autour d'un membre, ses deux bords casses."""
    q = lambda y, d, k=0.: (y, x0-d+k, x1+d+k, z0-d, z1+d, ch); L = [q(y0, -.5), q(y0, -e), q(y0+e, 0, dx*.2), q(y1-e, 0, dx*.8), q(y1, -e, dx), q(y1, -1.2, dx)]; m = (None, arete, mat, arete, mat); b.nappe([cadre8(*l) for l in L], lambda i, j: m[i] or mat)
def etages(b, H, B, ts, dehors=1, e=1.1, hb=1.8, saut=.5, rentre=.35, mat=LT, cadres=(1.5, 1.5), haut=False, lacets=(), points=(), montants=(), segs=None, bmat=BA, via=None):
    """Des lames qui se recouvrent le long d'une ligne brisee : H, B, ses points en haut et en bas ; ts : ou finit chaque lame (le premier : ou tout commence). Chacune, des lattes sombres, une baguette claire en bas et des montants aux deux bouts.
    lacets : (segment, part du segment) des liens verts qui passent par-dessus la baguette ; points : (segment, part, hauteur) des clous verts."""
    H, B = np.asarray(H, float), np.asarray(B, float); k = len(H); Q_ = (H+B)/2 if via is None else np.asarray(via, float); g_ = lambda t: H*(1-t)**2+2*Q_*t*(1-t)+B*t*t
    for t0, t1 in zip(ts[:-1], ts[1:]):
        V = unit((g_(t1)-g_(t0)).mean(0)); d = np.diff((g_(t0)+g_(t1))/2, axis=0); ns = [unit(np.cross(V, q))*dehors for q in d]; N = np.array([unit(ns[max(0, i-1)]+ns[min(k-2, i)]) for i in range(k)]); M = np.array([1/max(.6, N[i]@ns[min(k-2, i)]) for i in range(k)])[:, None]; f = lambda t, s: g_(t)+N*M*s
        U, D = f(t0, -rentre), f(t1, saut); L = np.linalg.norm(U-D, axis=1).mean()
        for i in range(k-1):
            if segs is None or i in segs: dalle4(b, (D[i], D[i+1], U[i+1], U[i]) if dehors*1 > 0 else (D[i+1], D[i], U[i], U[i+1]), e, mat, 0, n=ns[i], sans="-z" if 0 else "")
        up = lambda s: D+(U-D)*s/L; barre(b, up(hb/2-.15)+N*.12, N, hb, e+.75, bmat)
        if haut and t0 == ts[0]: barre(b, U+(D-U)*hb*.45/L+N*.12, N, hb*.9, e+.6, bmat)
        for j, w in zip((0, k-1), cadres):
            if w: q = d[0] if j == 0 else -d[-1]; q = unit(q)*w/2; barre(b, (up(hb*.5)[j]+q+N[j]*.06, U[j]+q+N[j]*.06+(U[j]-D[j])/L*.1), ns[0 if j == 0 else -1], w, e+.62, bmat)
        for i in montants: barre(b, (up(hb*.5)[i]+N[i]*.05, U[i]+N[i]*.05+(U[i]-D[i])/L*.1), N[i], 1.25, e+.62, bmat)
        for s, u in lacets:
            n = ns[s]; p, q = D[s]*(1-u)+D[s+1]*u, U[s]*(1-u)+U[s+1]*u; v = unit(q-p); r_ = lambda s_, h: p+v*s_+n*h; b.latte(r_(-.1, .62), r_(hb+.6, .62), .85, .5, n, RU, .1, RU, c=.8); b.latte(r_(hb+.5, .16), r_(L*.98, .16), .5, .3, n, RF, 0)
        for s, u, h in points: n = ns[s]; p, q = D[s]*(1-u)+D[s+1]*u, U[s]*(1-u)+U[s+1]*u; o = p+(q-p)*h+n*.3; b.latte(o-unit(q-p)*.35, o+unit(q-p)*.35, .7, .45, n, VI, .08, VI, c=.72)
def loque(b, P, l, bout, n, e=.7, mat=RU, c=1., marches=3):
    """Une bande d'etoffe verte dont le bas s'effiloche en escalier : P, sa ligne ; l, sa largeur en haut et en bas ; bout : de combien chaque marche descend plus que l'autre."""
    P = np.asarray(P, float); d = unit(P[-1]-P[-2]); n = unit(n); w = np.cross(d, unit(n-d*(n@d))); barre(b, P, n, np.linspace(l[0], l[1], len(P)), e, mat, .1, mat, c); x0 = -l[1]/2; s = l[1]/marches
    for i in range(marches): L = bout[i]; o = P[-1]+w*(x0+s*(i+.5)); b.latte(o-d*.4, o+d*L*.8, s*1.02, e, n, mat, 0, c=c*(1-.05*i))
def lacet(b, o, up, n, h=2.4, l=.95): o, up, n = A_(*o), unit(A_(*up)), unit(A_(*n)); b.latte(o-up*h/2, o+up*h/2, l, .5, n, RU, .12, RU)
def clou(b, o, up, n, s=.7): o, up, n = A_(*o), unit(A_(*up)), unit(A_(*n)); b.latte(o-up*s/2, o+up*s/2, s, .5, n, VI, .1, VI)
EMBLEME = [".....##.....", ".....##.....", "....####....", "...##..##...", "..##....##..", ".##......##.", "##...##...##", "#...####...#", "#...####...#", "##...##...##", ".##......##.", "..##....##..", "...##..##...", "....####....", ".....##.....", ".....##....."]
# ------------------------------------------------------------------ l'homme : ce que partagent sa forme et l'hybride (la ceinture a 64)
DY = 11.6   # l'hybride porte le meme buste, plus haut
def ceinture_(b, zc=0.):
    """Le noeud et la ceinture de ruban."""
    fut(b, [(62.4, -7.0, 7.0, -7.0, 7.0, 2.6), (63.0, -7.35, 7.35, -7.35, 7.35, 2.7), (65.6, -7.35, 7.35, -7.35, 7.35, 2.7), (66.1, -7.0, 7.0, -7.0, 7.0, 2.6)], lambda i, j: RU, True, True); bague(b, 65.0, 66.0, -7.45, 7.45, -7.45, 7.45, 2.7, RU, .2, RU); bague(b, 62.7, 63.6, -7.45, 7.45, -7.45, 7.45, 2.7, RF, .2, RU)
    bte(b, -1.15, 1.15, 62.4, 66.3, 6.6, 8.9, RU, bis=.35, arete=RU, clair=1.2)
    for s in (-1, 1):
        barre(b, ((s*.9, 64.6, 8.0), (s*3.2, 65.0, 8.3), (s*5.2, 64.4, 7.9)), (0, 0, 1), (1.5, 2.2, 1.9), 1.1, RU, .2, RU, 1.05)
        barre(b, ((s*.9, 63.4, 8.4), (s*2.4, 61.4, 9.3), (s*4.0, 58.0, 9.5)), (0, .1, 1), (1.5, 2.1, 2.4), .9, RU, .2, RU); barre(b, ((s*.7, 63.0, 8.3), (s*1.6, 59.0, 9.2), (s*2.1, 52.6, 9.5)), (0, .05, 1), (1.4, 2.0, 2.2), .9, RU, .2, RU, .96); bte(b, s*.85, s*3.35, 53.9, 55.4, 8.7, 10.3, RU, bis=.2, arete=RU, clair=1.2); bte(b, s*.95, s*3.25, 51.7, 53.9, 8.8, 10.1, RU, bis=.2, arete=RU)
def tablier_(b, k=1., y0=63.5, z0=7.2, z1=8.6, bas=0.):
    """Le pan sombre borde de vert vif, son bas en escalier, l'embleme au milieu."""
    P = lambda x, y, h=0.: A_(x*k, y0+(y-63.5)*k-bas*(63.5-y)/32, z0+(z1-z0)*(63.5-y)/32+h)
    for x, y, y2 in ((3.9, 63.5, 38.0), (2.35, 38.0, 34.8), (.9, 34.8, 31.3)): dalle4(b, (P(-x, y2), P(x, y2), P(x, y), P(-x, y)), .7, NO, 0, n=(0, 0, 1))
    B = [(3.5, 63.5), (3.5, 38.5), (1.95, 38.5), (1.95, 35.3), (.55, 35.3), (.55, 31.6)]
    for s in (-1, 1):
        for (x, y), (x2, y2) in zip(B[:-1], B[1:]):
            if x == x2: dalle4(b, (P(s*x-.42, y2-.42, .32), P(s*x+.42, y2-.42, .32), P(s*x+.42, y+(.42 if y < 60 else 0), .32), P(s*x-.42, y+(.42 if y < 60 else 0), .32)), 1.3, VI, .1, n=(0, 0, 1), arete=VI)
            else: a, c = sorted((s*x, s*x2)); dalle4(b, (P(a-.42, y-.42, .32), P(c+.42, y-.42, .32), P(c+.42, y+.42, .32), P(a-.42, y+.42, .32)), 1.3, VI, .1, n=(0, 0, 1), arete=VI)
    p = .40*k; o = P(0, 48.0, 0); v = unit(P(0, 48)-P(0, 40)); b.motif(EMBLEME, o-A_(6*p, 0, 0), (1, 0, 0), v, p, .45, VI, 1.0)
def torse_(b):
    fut(b, [(62.5, -6.4, 6.4, -5.6, 5.6, 2), (68, -6.4, 6.4, -5.8, 5.8, 2), (76, -6.9, 6.9, -6.0, 6.0, 2), (82, -7.0, 7.0, -5.6, 5.6, 2), (84.2, -4.4, 4.4, -4.4, 4.4, 1.6)], NU)
    # le plastron et le dos : quatre lames, une baguette sous chacune ; les cotes, un cran plus bas
    for s, z, L in ((1, 6.5, (81.2, 77.6, 73.8, 69.9, 68.3)), (-1, 6.5, (81.2, 77.6, 73.8, 69.9, 68.3))):
        for i, (y1, y0) in enumerate(zip(L[:-1], L[1:])):
            w = 5.6; F = ((-w, y0, s*(z+.35)), (w, y0, s*(z+.35)), (w, y1, s*z), (-w, y1, s*z)); dalle4(b, F if s > 0 else [F[k] for k in (1, 0, 3, 2)], 1.6, LT, 0, n=(0, 0, s))
        for y in ((76.8, 73.0, 69.1) if s > 0 else (80.6, 76.8, 73.0, 69.1)):
            barre(b, ((-6.0, y, s*(z-.5)), (-5.2, y, s*(z+.55)), (5.2, y, s*(z+.55)), (6.0, y, s*(z-.5))), ((-.6, 0, s), (-.3, 0, s), (.3, 0, s), (.6, 0, s)), 1.75, 1.5)
            for x in (-3.8, 3.8): lacet(b, (x, y+.25, s*(z+1.35)), (0, 1, 0), (0, 0, s), 2.5, .8); clou(b, (x, y+2.3, s*(z+.35)), (0, 1, 0), (0, 0, s), .7) if y < 80 else None
    for s in (-1, 1):
        for y in (76.0, 72.0, 68.6):
            barre(b, ((s*5.7, y, 5.6), (s*7.2, y, 4.6), (s*7.2, y, -4.6), (s*5.7, y, -5.6)), ((s*.4, 0, 1), (s, 0, .4), (s, 0, -.4), (s*.4, 0, -1)), 1.6, 1.3, LA)
        # le col : une baguette en V, et la plaque dressee contre le cou
        s > 0 and barre(b, ((-5.4, 84.6, 4.6), (-4.9, 82.8, 6.6), (-2.8, 81.5, 7.7), (2.8, 81.5, 7.7), (4.9, 82.8, 6.6), (5.4, 84.6, 4.6)), ((0, .4, 1), (0, .3, 1), (0, .1, 1), (0, .1, 1), (0, .3, 1), (0, .4, 1)), 1.4, 1.4); dalle4(b, ((-2.7, 78.4, 7.0), (2.7, 78.4, 7.0), (2.7, 81.4, 6.9), (-2.7, 81.4, 6.9)), 1.2, LA, .1, n=(0, 0, 1)) if s > 0 else None
        barre(b, ((s*4.2, 82.4, 7.0), (s*1.6, 80.2, 7.5), (s*.3, 79.0, 7.6)), (0, .2, 1), 1.2, .9, LA)
        F = ((s*4.4, 82.0, 5.4), (s*6.9, 82.4, 3.6), (s*7.4, 86.2, 3.4), (s*5.0, 86.2, 5.0)); F = F if s > 0 else (F[1], F[0], F[3], F[2]); dalle4(b, F, 1.0, NU, .1); barre(b, ((s*4.7, 82.0, 5.6), (s*5.2, 86.0, 5.2), (s*7.2, 86.0, 3.7)), ((s*.5, 0, 1),)*3, 1.0, 1.1); F = ((s*6.9, 82.4, 3.4), (s*6.9, 82.4, -4), (s*7.4, 85.4, -4), (s*7.4, 86.0, 3.4)); dalle4(b, F if s > 0 else (F[1], F[0], F[3], F[2]), .9, LA, .15)
        # les deux croix de lacet vert vif
        o = A_(s*4.7, 79.6, 7.4); [b.latte(o-A_(d, 1, 0)*1.25, o+A_(d, 1, 0)*1.25, .8, .8, (0, 0, 1), VI, .12, VI, c=.92) for d in (-1, 1)]
    dalle4(b, ((5.4, 82, -5.6), (-5.4, 82, -5.6), (-4.6, 85.2, -4.8), (4.6, 85.2, -4.8)), 1.1, LA, .2)
MA, OEV, OEB = "pg_barre", "pg_vif", "pg_eclat"
def tete_(b):
    """Le visage derriere son masque de fer a fentes, les yeux verts, la criniere grise en meches."""
    fut(b, [(80, -3.6, 3.6, -3.6, 3.4, 1.4), (88, -3.7, 3.7, -4.2, 3.4, 1.4)], NU); fut(b, [(85.6, -4.0, 4.0, -4.6, 4.0, 1.2), (88, -4.6, 4.6, -5.2, 4.6, 1.2), (95.4, -4.7, 4.7, -5.2, 5.0, 1.2), (97.8, -3.6, 3.6, -4.0, 4.2, 1.2)], CH, c=np.full((4, 8), .62))
    bte(b, -4.3, 4.3, 87.6, 95.4, 4.0, 6.9, PO, bis=.5, arete=PO)
    # les yeux et les sourcils froncés
    for s in (-1, 1):
        q = lambda P: [A_(s*x, y, z) for x, y, z in P][::s]; e = 6.98; b.face(q(((.95, 89.5, e), (3.7, 89.7, e), (3.7, 91.1, e), (.95, 90.7, e))), NO); b.face(q(((1.05, 89.55, e+.05), (3.5, 89.75, e+.05), (3.5, 91.0, e+.05), (1.05, 90.6, e+.05))), VI, 1., fl=LUEUR); s > 0 and b.face(q(((1.75, 89.72, e+.10), (2.7, 89.82, e+.10), (2.7, 90.82, e+.10), (1.75, 90.68, e+.10))), VC, 1., fl=LUEUR); b.face(q(((.6, 89.2, e+.3), (4.0, 89.4, e+.3), (4.0, 91.3, e+.3), (.6, 90.9, e+.3))), VI, .40, fl=LUEUR | HALO)
        F = [A_(s*x, y, z) for x, y, z in ((.55, 90.75, 7.5), (4.1, 91.35, 7.2), (4.25, 92.25, 7.2), (.6, 91.65, 7.5))]; dalle4(b, F if s > 0 else (F[1], F[0], F[3], F[2]), .7, NO, .1, n=(0, 0, 1), arete=NU)
    # le masque : deux joues qui se rejoignent en arete, trois fentes de chaque cote, la machoire, l'oreille
    for s in (-1, 1):
        q = lambda P: [A_(s*x, y, z) for x, y, z in P][::s]; U = lambda u, v, h=0.: (A_(0, 84.2, 8.2)*(1-u)+A_(4.9, 86.2, 5.0)*u)*(1-v)+(A_(0, 89.3, 8.3)*(1-u)+A_(4.9, 89.4, 5.4)*u)*v+unit(A_(.62, 0, 1))*h; c_ = lambda u0, u1, v0, v1, h: q([U(u0, v0, h), U(u1, v0, h), U(u1, v1, h), U(u0, v1, h)])
        for u0, u1, v0, v1 in ((0, 1, 0, .24), (0, 1, .74, 1), (0, .20, .24, .74), (.36, .54, .24, .74), (.70, 1, .24, .74)): dalle4(b, c_(u0, u1, v0, v1, 0), 1.0, BA, .0, c=.84)
        for u0, u1 in ((.20, .36), (.54, .70)): b.face(c_(u0, u1, .22, .76, -.45), NO, .6)
        barre(b, [A_(s*x, y, z) for x, y, z in ((0, 89.35, 8.25), (4.9, 89.45, 5.4))], (s*.6, .3, 1), .7, .9, BA, .2, BA, 1.0); barre(b, [A_(s*x, y, z) for x, y, z in ((0, 84.2, 8.15), (4.9, 86.2, 4.9))], (s*.6, -.3, 1), .6, .9, BA, .2, BA, .82)
        bte(b, s*4.0, s*5.5, 86.0, 90.4, 1.4, 5.6, BA, rot(6, 0, 0), .3, arete=BA, c=.80, clair=1.15); bte(b, s*4.4, s*5.9, 88.0, 91.8, -1.2, 1.6, BA, None, .3, arete=BA, c=.82, clair=1.15); bte(b, s*5.7, s*6.2, 88.8, 91.0, -.6, 1.0, NU, None, .1, c=1)
    barre(b, ((0, 84.0, 8.35), (0, 89.5, 8.45)), (0, 0, 1), .8, .8, BA, .25, BA, .98)
    # la criniere : les meches du front, celles des cotes qui remontent en crochet, le dos en eventail
    F = [(((.9, 97.2, 5.4), (-1.6, 96.6, 8.4), (-3.3, 93.2, 9.4), (-3.9, 87.6, 8.9)), (2.6, 3.0, 2.6, 1.5), 1.5, (-.1, .3, 1)), (((1.2, 97.0, 5.8), (-.2, 95.8, 8.8), (-1.1, 93.0, 9.4), (-1.3, 90.2, 9.0)), (1.8, 2.3, 1.9, 1.1), 1.2, (.1, .3, 1)), (((-1.2, 97.6, 4.6), (-3.8, 96.2, 7.0), (-5.0, 92.6, 7.6), (-5.2, 89.2, 6.8)), (2.4, 2.8, 2.2, .6), 1.4, (-.5, .3, 1)),
        (((1.0, 97.4, 5.6), (3.4, 96.6, 7.6), (5.8, 95.4, 6.6), (7.6, 96.4, 5.6)), (2.0, 2.9, 2.6, .5), 1.7, (.2, .5, 1)), (((2.6, 96.8, 6.6), (3.9, 95.6, 7.9), (4.3, 92.9, 7.6)), (1.6, 2.0, 1.5), 1.2, (.3, .1, 1)), (((3.4, 96.4, 5.2), (6.4, 93.9, 5.8), (9.0, 92.4, 4.6), (10.4, 93.2, 3.4)), (2.4, 3.2, 2.6, .3), 1.9, (.5, .5, .9)), (((4.4, 93.4, 3.6), (6.4, 89.8, 4.4), (8.6, 87.8, 3.2), (9.9, 88.4, 2.2)), (2.4, 3.0, 2.3, .3), 1.8, (.6, .4, .8)), (((4.6, 90.0, 1.6), (5.8, 87.2, 1.8), (7.2, 85.2, .8)), (2.4, 2.4, .3), 1.6, (.8, .1, .6)),
        (((-2.0, 97.6, 4.4), (-5.4, 95.8, 5.6), (-8.2, 95.4, 4.4), (-9.6, 97.4, 3.0)), (2.4, 3.1, 2.8, .3), 1.9, (-.5, .6, .8)), (((-3.6, 95.6, 4.8), (-6.8, 92.6, 5.6), (-9.2, 91.2, 4.2), (-10.4, 92.6, 2.8)), (2.6, 3.3, 2.7, .3), 1.9, (-.5, .5, .9)), (((-4.4, 92.4, 3.6), (-6.6, 89.0, 4.2), (-8.6, 87.4, 3.0), (-9.7, 88.4, 2.0)), (2.4, 3.0, 2.3, .3), 1.8, (-.6, .4, .8)), (((-4.6, 89.6, 1.6), (-5.6, 87.0, 2.0), (-6.8, 85.2, 1.0)), (2.4, 2.4, .3), 1.6, (-.8, .1, .6)),
        (((1.6, 98.0, 3.6), (-2.4, 98.6, 3.6), (-5.6, 98.4, 2.6), (-7.0, 100.0, 1.4)), (2.6, 3.4, 2.6, .3), 1.9, (-.1, .9, .5)), (((-.6, 97.8, .4), (.4, 99.4, 2.0), (3.0, 98.8, 3.2), (4.6, 97.6, 3.6)), (2.6, 3.4, 3.0, 1.0), 1.8, (.2, .9, .5)),
        # les tempes : elles filent vers l'arriere
        *[([(x*k, y, z) for x, y, z in P], l, e, (n[0]*k, *n[1:])) for k in (1, -1) for P, l, e, n in ((((3.4, 97.4, 4.0), (4.4, 98.2, 0), (3.6, 98.8, -5.0)), (2.2, 3.0, .4), 1.8, (.7, .8, 0)), (((4.4, 95.6, 4.2), (5.7, 95.2, -1.2), (5.8, 94.8, -4.6), (5.2, 95.8, -7.8)), (2.4, 3.3, 2.9, .3), 1.8, (1, .3, 0)), (((4.6, 93.4, 3.2), (6.1, 92.2, -2.0), (6.0, 90.8, -6.4), (5.0, 90.4, -10.2)), (2.4, 3.6, 3.1, .3), 1.9, (1, .1, 0)), (((4.7, 91.0, .4), (5.9, 89.2, -3.2), (5.4, 87.2, -6.8), (4.8, 87.2, -9.2)), (2.6, 3.4, 2.7, .3), 1.8, (1, 0, 0)), (((4.6, 88.8, -.8), (5.2, 86.8, -3.0), (4.6, 84.8, -6.6)), (2.6, 2.8, .3), 1.6, (1, -.1, 0)))],
        # le dos
        (((-.4, 98.4, 2.2), (0, 99.6, -1.6), (0, 99.0, -4.8)), (4.2, 4.6, 3.6), 1.8, (0, 1, -.2)), (((0, 98.6, -1.0), (.6, 96.6, -6.2), (1.0, 92.4, -8.8), (1.2, 88.6, -10.0)), (3.0, 3.4, 2.8, 1.8), 1.9, (0, .5, -1)), (((-.6, 98.4, -1.0), (-2.8, 95.8, -6.0), (-4.6, 91.8, -8.0), (-6.2, 89.4, -8.4)), (3.0, 3.6, 3.0, .4), 1.9, (-.3, .5, -1)), (((1.2, 98.4, -1.0), (3.6, 95.8, -5.8), (5.4, 91.6, -7.6), (6.6, 88.8, -8.2)), (3.0, 3.6, 3.0, .4), 1.9, (.4, .5, -1)),
        (((1.6, 98.2, 0), (5.2, 97.0, -2.2), (8.0, 95.8, -3.2), (9.8, 97.2, -3.6)), (3.0, 3.6, 2.9, .3), 1.9, (.4, .9, -.3)), (((3.0, 97.0, -.6), (6.6, 94.4, -2.6), (9.4, 92.0, -3.8), (11.0, 93.2, -4.4)), (3.0, 3.7, 2.9, .3), 1.9, (.7, .7, -.4)), (((4.0, 94.0, -1.0), (6.8, 90.4, -3.4), (8.8, 87.6, -4.6), (10.2, 88.0, -5.4)), (3.0, 3.5, 2.7, .3), 1.9, (.8, .4, -.6)), (((3.8, 90.4, -3.0), (4.8, 87.6, -5.4), (6.0, 85.2, -6.6)), (2.8, 2.8, .4), 1.7, (.5, .2, -1)),
        (((-1.6, 98.2, 0), (-5.0, 96.6, -2.2), (-7.4, 94.4, -3.6), (-8.8, 94.6, -4.4)), (3.0, 3.6, 2.9, .3), 1.9, (-.4, .9, -.3)), (((-3.4, 95.6, -.8), (-6.4, 92.0, -3.0), (-8.6, 89.0, -4.2), (-10.0, 89.2, -5.0)), (3.0, 3.6, 2.8, .3), 1.9, (-.8, .5, -.5)), (((-3.8, 91.0, -3.0), (-4.8, 87.6, -5.4), (-6.2, 85.4, -6.4)), (2.8, 2.8, .4), 1.7, (-.5, .2, -1)), (((1.0, 91.0, -5.0), (1.6, 86.6, -7.0), (1.8, 83.0, -8.0)), (2.6, 2.5, 1.6), 1.6, (0, .2, -1)), (((-1.4, 91.0, -5.0), (-1.8, 87.0, -6.8), (-1.6, 84.8, -7.4)), (2.6, 2.4, 1.6), 1.6, (0, .2, -1))]
    for i, (P, l, e, n) in enumerate(F): lame_(b, P, l, e, n, c=.92+.10*((i*5) % 4)/3)
E1, C1, M1 = (9.6, 81.0, 0.), (13.6, 67.6, .2), (17.0, 55.2, 1.6)   # l'epaule, le coude, le poignet (a gauche)
def brasse_(b):
    """La manche, la grande epauliere a trois lames, la peau nue du coude."""
    with repere(b, E1, rot(0, 0, 16)):
        fut(b, [(-13.0, -3.9, 3.9, -4.3, 4.3, 1.2), (-11.0, -4.0, 4.0, -4.4, 4.4, 1.2), (-2, -3.4, 3.4, -3.9, 3.9, 1.2), (2.2, -2.4, 2.4, -3.0, 3.0, 1.0)], NU); fut(b, [(-17.6, -2.4, 2.4, -2.6, 2.6, .8), (-12.0, -2.6, 2.6, -2.8, 2.8, .8)], PO)
    H = ((6.8, 84.3, 4.6), (12.4, 84.3, 4.6), (13.7, 84.1, 3.2), (13.7, 84.1, -3.8), (12.4, 84.3, -5.2), (6.8, 84.3, -5.2)); B = ((11.2, 71.0, 5.4), (17.2, 71.4, 5.4), (18.8, 71.6, 3.8), (18.8, 71.6, -4.8), (17.2, 71.4, -6.4), (11.2, 71.0, -6.4))
    c_ = A_(10.2, 0, -.3); d_ = A_(15, 0, -.4); b.nappe([[A_(*H[i])*(1, 1, 1)+(c_-A_(*H[i]))*(.16, 0, .22) for i in range(6)], [A_(*B[i])+(d_-A_(*B[i]))*(.16, 0, .20)+(0, 1.2, 0) for i in range(6)]], NO, haut=None, bas=NO); b.face([A_(*H[i])-(0, .1, 0) for i in (0, 1, 4, 5)], LA); b.face([A_(*H[i])-(0, .1, 0) for i in (1, 2, 3, 4)], LA); etages(b, H, B, (0, .25, .60, 1.0), 1, 1.0, 1.9, .55, .25, haut=True, cadres=(1.7, 1.7), montants=(1, 4), lacets=((0, .40), (2, .25), (2, .75), (4, .45)), points=((0, .75, .55), (2, .5, .55), (4, .75, .55)))
    q = A_(*H[0]), A_(*H[5]); barre(b, (q[0]+(0, -.5, 0), q[1]+(0, -.5, 0)), (-1, .6, 0), 1.6, 1.4)
def avant_(b):
    with repere(b, C1, rot(-6, 0, 15)):
        fut(b, [(-13.4, -2.5, 2.5, -2.6, 2.6, .9), (-8.0, -3.0, 3.0, -3.1, 3.1, 1.0), (-1.4, -3.4, 3.4, -3.5, 3.5, 1.1)], NU, True, True); bague(b, -2.6, -.4, -3.6, 3.6, -3.7, 3.7, 1.2, LA, .35); bague(b, -6.2, -3.9, -4.1, 4.1, -4.2, 4.2, 1.3, BA, .4); fut(b, [(1.0, -2.4, 2.4, -2.5, 2.5, .8), (-1.0, -2.6, 2.6, -2.7, 2.7, .8)], PO)
        [b.latte(A_(s*2.2, -7, 3.15), A_(s*1.9, -13, 2.7), .5, .3, (0, 0, 1), RF, 0) for s in (-1, 1)]
def main_(b, ouverte=False):
    """Le gant noir : la paume, et le pouce. Dans le repere du poignet, les doigts vers y-."""
    bte(b, -2.3, 2.3, -4.4, .6, -2.7, 2.7, NO, bis=.6, arete=NU, c=1.5); bte(b, -1.9, 1.9, -1.2, 1.2, -2.2, 2.2, NO, bis=.3, arete=NU, c=1.3)
    P = ((-1.6, -1.6, 2.4), (-2.4, -3.6, 4.0), (-2.2, -5.6, 4.8)); barre(b, P, (-.4, 0, 1), (1.9, 1.8, 1.5), 1.7, NO, .4, NU, 1.6)
def doigts_(b):
    """Quatre doigts replies, chacun d'un seul tenant : trois phalanges a angles vifs."""
    for i, z in enumerate((2.05, .7, -.65, -2.0)): k = (0, .35, .25, -.3)[i]; barre(b, ((1.2, -3.6, z), (1.7, -6.0-k, z), (.1, -7.7-k, z), (-1.7, -6.9-k, z)), ((1, -.2, 0), (1, -.6, 0), (0, -1, 0), (-1, -.7, 0)), 1.22, (2.1, 1.9, 1.7, 1.4), NO, .3, NU, 1.55)
def main_au(b, g):
    with repere(b, M1, rot(-6, 0, 12)): g(b)
# ------------------------------------------------------------------ les jupes et les jambes
def pan_jupe(b, H, B, ts, lac, pts, mont=()): etages(b, H, B, ts, 1, 1.0, 1.75, .55, .30, cadres=(1.6, 1.3), montants=mont, lacets=lac, points=pts)
def jupe_h(b):
    """Le cote gauche de la jupe de l'homme : cinq lames du devant au dos, une languette, les loques vertes."""
    H = ((3.6, 63.6, 6.0), (5.8, 63.6, 6.0), (7.0, 63.6, 4.4), (7.0, 63.6, -4.4), (5.8, 63.6, -6.0), (2.6, 63.6, -6.0)); B = ((6.7, 36.8, 7.2), (15.2, 36.8, 6.8), (17.6, 36.8, 4.2), (17.6, 36.8, -8.6), (14.8, 36.8, -12.0), (4.4, 36.8, -12.2))
    pan_jupe(b, H, B, (0, .20, .37, .56, .78, 1.0), ((0, .55), (2, .5), (4, .5)), ((0, .25, .6), (2, .2, .6), (2, .8, .6), (4, .25, .6)), (1,))
    fut(b, [(37.6, 3.4, 13.6, -9.0, 4.6, 3), (50, 1.0, 11.4, -7.6, 5.0, 3), (62, .2, 6.4, -5.4, 5.2, 2)], NO, bas=True)
    dalle4(b, ((10.4, 31.6, 6.4), (13.8, 31.7, 5.8), (13.0, 38.4, 5.4), (9.8, 38.4, 6.0)), 1.2, LA, .3); barre(b, ((10.2, 32.4, 6.7), (14.0, 32.5, 6.1)), (.1, 0, 1), 1.7, 1.2); dalle4(b, ((14.6, 31.4, -1.2), (14.6, 31.4, -6.0), (14.2, 38.4, -5.4), (14.2, 38.4, -1.0)), 1.2, LA, .3); barre(b, ((14.8, 32.3, -1.0), (14.8, 32.3, -6.2)), (1, 0, 0), 1.7, 1.2); barre(b, ((14.8, 32.0, -1.7), (14.4, 38, -1.5)), (1, 0, 0), 1.3, 1.2)
    loque(b, ((14.6, 39, 1.2), (16.2, 34, .9), (17.0, 30.4, .8)), (4.2, 4.0), (4.6, 2.4, .4), (.7, 0, .75)); loque(b, ((13.2, 39, -3.0), (14.2, 33, -3.6), (14.6, 27.4, -3.8)), (4.6, 4.2), (6.0, 3.4, .8), (.8, 0, .6), c=.84); loque(b, ((13.8, 39, -9.6), (15.2, 34, -11.0), (16.0, 30.0, -11.6)), (4.2, 3.8), (4.6, 2.2, .4), (.6, 0, -1)); loque(b, ((10.4, 39, -9.2), (11.4, 33, -10.4), (11.9, 26.6, -10.8)), (4.0, 3.6), (6.2, 3.4, .6), (.2, 0, -1), c=.82)
def jupe_dos_h(b):
    for i, (y1, y0, z1, z0, w) in enumerate(((63.4, 58.4, -5.8, -7.4, 2.5), (59.2, 53.8, -7.0, -8.7, 2.6), (54.6, 48.4, -8.2, -10.0, 2.7), (49.2, 41.6, -9.4, -11.6, 2.8))):
        dalle4(b, ((w, y0, z0), (-w, y0, z0), (-w+.2, y1, z1), (w-.2, y1, z1)), 1.0, LT, 0); barre(b, ((w+.3, y0+.75, z0-.25), (-w-.3, y0+.75, z0-.25)), (0, .2, -1), 1.75, 1.6); clou(b, (0, (y0+y1)/2+.4, (z0+z1)/2-.2), (0, 1, 0), (0, 0, -1)) if i else None; [lacet(b, (x, y0+1.0, z0-.95), (0, 1, 0), (0, .2, -1), 2.5, .7) for x in ((-1.7, 1.7) if i % 2 else (1.7,))]
    loque(b, ((-2.0, 50, -8.6), (-2.0, 38, -10.4), (-1.8, 30.6, -10.8)), (5.0, 5.0), (1.0, 3.6, 5.8), (0, .1, -1), c=.95); loque(b, ((2.2, 50, -8.2), (2.2, 38, -9.8), (2.0, 27.4, -10.2)), (5.0, 4.8), (5.0, 2.6, .4), (0, .1, -1), c=.86); loque(b, ((0, 48, -7.4), (.2, 34, -8.8), (.4, 23.0, -9.2)), (6.0, 5.4), (.6, 5.6, 2.6), (0, .1, -1), c=.76)
def braies(b, xc, L, y0, y1, zc=0.):
    """La culotte bouffante, les vagues en bas ; L : (y, demi-largeur, demi-profondeur)."""
    fut(b, [(y, xc-w, xc+w, zc-p, zc+p, min(w, p)*.42) for y, w, p in L], lambda i, j: WA if L[i][0] < y1 else LA, True, True)
def jambieres(b, xc, zc, L, bandes):
    """La jambe sombre, ses anneaux clairs ou verts : bandes, (y0, y1, demi-largeur, demi-profondeur, matiere)."""
    fut(b, [(y, xc-w, xc+w, zc-p, zc+p, min(w, p)*.42) for y, w, p in L], LT, True, True)
    for y0, y1, w, p, m in bandes:
        bague(b, y0, y1, xc-w, xc+w, zc-p, zc+p, min(w, p)*.44, m, .35, AR if m == BA else {RU: RU, LA: BA}.get(m, m))
        if m in (RF, RU): [b.latte(A_(xc+s*w*.42, y0-.1, zc+p+.1), A_(xc+s*w*.42, y1+.1, zc+p+.1), 1.0, .5, (0, 0, 1), RU, .1, RU) for s in (-1, 1)]
def cuisse_h(b): fut(b, [(27.6, 2.6, 11.5, -5.5, 5.9, 2.4), (28.4, 2.2, 11.7, -5.7, 6.1, 2.5), (37.5, 2.8, 10.4, -5.2, 5.6, 2.3), (52, 1.6, 9.6, -5.0, 5.0, 2.2)], lambda i, j: WA if i < 2 else LA, True, True)
def tibia_h(b): jambieres(b, 7.2, -.3, [(6.6, 3.1, 4.1), (16, 3.1, 3.7), (22, 3.4, 4.2), (28.4, 3.5, 4.4)], ((21.8, 24.6, 4.35, 5.1, BA), (18.9, 20.4, 3.8, 4.4, RF), (13.4, 15.5, 3.7, 4.2, BA), (10.8, 12.2, 3.4, 3.9, LA)))
def pied_h(b):
    P = b8(3.3, 12.9, 0, 5.6, -5.4, 8.2); P[:, 1, 1, 1] = 4.6; P[:, 1, :, 0] += A_(.25, -.25)[:, None]; c = 2.3; L = [[(x, 0, z) for x, z in ((12.9, 8.2-c), (12.9-c, 8.2), (3.3+c, 8.2), (3.3, 8.2-c), (3.3, -5.4+c), (3.3+c, -5.4), (12.9-c, -5.4), (12.9, -5.4+c))]]; h = lambda z: 5.7 if z < 2 else 5.7-(z-2)*.17
    for d, k in ((0, 0), (.45, -.35)): L.append([(x+(8.1-x)*d*.10, h(z)-.35+(.35 if d else 0), z-d*.4*np.sign(z)) for x, _, z in L[0]])
    b.nappe(L, lambda i, j: SO if i == 0 else BA, bas=NO, haut=SO); fut(b, [(5.2, 4.0, 10.6, -4.6, 3.8, 1.8), (7.4, 4.2, 10.4, -4.4, 3.6, 1.8)], NU)
# ------------------------------------------------------------------ l'homme
PH.os("bassin", None, 0, 64, 0)(ceinture_); PH.os("tablier", "bassin", 0, 63, 7)(tablier_); PH.paire("jupe", "bassin", 6, 62, 0)(jupe_h); PH.os("jupe_dos", "bassin", 0, 62, -5)(jupe_dos_h)
PH.os("torse", "bassin", 0, 65, 0)(torse_); PH.os("tete", "torse", 0, 84.5, 0)(tete_); PH.paire("bras", "torse", *E1)(brasse_); PH.paire("avant", "bras", *C1)(avant_)
PH.paire("main", "avant", *M1)(lambda b: main_au(b, main_)); PH.paire("doigts", "main", M1[0]+.9, M1[1]-3.6, M1[2])(lambda b: main_au(b, doigts_))
PH.paire("cuisse", "bassin", 6.2, 56, 0)(cuisse_h); PH.paire("tibia", "cuisse", 7.0, 28, 0)(tibia_h); PH.paire("pied", "tibia", 7.4, 7, -.4)(pied_h)
# ------------------------------------------------------------------ les ailes : dans leur plan, x vers le dehors, y vers le haut, z devant ; le meme dessin pour les deux formes ailees
OS_AILE = [((.4, 1.6), (7.4, 4.2), (11, -2.4), (.6, -3.4)), ((5.8, 4.4), (11.4, 6.6), (15, 2.2), (7, -.4)), ((10.2, 8.2), (16.2, 10.6), (18.4, 4.6), (10.4, 1.4)), ((14, 13.4), (22.8, 16.8), (22.6, 8.6), (14, 6.0)), ((20, 17.8), (30.4, 20.8), (30.6, 13.4), (22, 12.4)), ((29.6, 20.6), (42, 24.4), (42, 19.6), (29.6, 15.8))]   # l'os de l'aile, bloc par bloc : haut dedans, haut dehors, bas dehors, bas dedans
VERTS = [(10, 78, 64), (4, 118, 82), (6, 160, 104), (18, 206, 134), (52, 236, 160), (128, 252, 200), (206, 255, 234)]; VE = [f"pg_v{i}" for i in range(7)]; [pieces(n, c, 7, .07) for n, c in zip(VE, VERTS)]   # les verts des flammes, du plus sombre au plus vif
HD.update({k: HD_T.pop(k) for k in list(HD_T) if k.startswith("pg_")})
def plume(b, o, a, L, l, z, v=1., e=.8):
    """Une remige : des pieces carrees qui passent du gris au vert vif, le bout en escalier. o : sa racine ; a : son angle (0 : vers le dehors, -90 : vers le bas) ; v : jusqu'ou elle s'enflamme."""
    a = np.radians(a); d, w = A_(np.cos(a), np.sin(a), 0), A_(-np.sin(a), np.cos(a), 0); o = A_(*o, z); n = max(3, int(round(L/1.75))); m = 3; r = b.R
    for j in range(m):   # j = 0 : le bord du bas, le plus long et le plus clair
        fin = n-j*(1 if v else 0); v0, v1 = (j/m-.5)*l, ((j+1)/m-.5)*l
        for i in range(fin):
            t = (i+.5)/n; k = lambda u: min(1, .60+.55*u); q = [o+d*(i*L/n)+w*v0*k(i/n), o+d*((i+1)*L/n)+w*v0*k((i+1)/n), o+d*((i+1)*L/n)+w*v1*k((i+1)/n), o+d*(i*L/n)+w*v1*k(i/n)]; f = (t-.50)/.50*v*7.2+(1-j)*.55+r.uniform(-.55, .55) if v else -1; g = int(np.clip(np.floor(f), 0, 6)) if f >= 0 else None
            M, c, lu = (VE[g], 1., LUEUR if g >= 2 else 0) if g is not None else (LA, r.uniform(.74, .92), 0); h = A_(0, 0, e/2)
            b.face([x+h for x in q], M, c, fl=lu); b.face([x-h for x in q[::-1]], M, c, fl=lu)
            for x, y, cote in ((q[0], q[1], j == 0), (q[2], q[3], j == m-1 or i >= n-j-1), (q[1], q[2], i == fin-1)):
                if cote: b.face([x-h, y-h, y+h, x+h], VE[min(6, g+1)] if g is not None else BA, c, fl=lu)
def couverture(b, o, a, L, l, z, c=1.):
    """Une plume courte et grise, coupee net."""
    a = np.radians(a); d, w = A_(np.cos(a), np.sin(a), 0), A_(-np.sin(a), np.cos(a), 0); o = A_(*o, z); P = np.zeros((2, 2, 2, 3))
    for i, u in enumerate((0, L)):
        for j, v in enumerate((-l/2, l/2)):
            for k, h in enumerate((-.45, .45)): P[i, j, k] = o+d*u*(1 if v < 0 or i == 0 else .95)+w*v*(.7 if i == 0 else 1)+A_(0, 0, h)
    piece8(b, P, BA, .22, OSA, c=c)
REMIGES = (((34, 20), -1, 16.5, 5.0, 1.), ((28, 16.4), -2, 26, 4.8, .55), ((25, 14), -10, 30.5, 5.6, 1.), ((23, 11), -26, 26.5, 5.6, 1.), ((20, 8.6), -43, 24, 5.4, 1.), ((16.6, 6), -56, 21.5, 5.2, 1.), ((13, 4), -67, 19.4, 4.8, 1.), ((9.6, 2.4), -77, 16.2, 4.4, .6), ((6.4, 1), -80, 13.4, 4.0, .25), ((3.4, -.4), -86, 11, 3.8, 0))
SOUS = (((26, 15), -6, 24, 4.6, .55), ((24, 12.4), -18, 24, 4.8, .6), ((21.4, 9.6), -35, 21.5, 4.8, .55), ((18.2, 7.2), -50, 19.5, 4.6, .5), ((14.8, 5), -62, 17.6, 4.4, .45), ((11.2, 3.2), -72, 15.6, 4.2, .4))   # dessous, plus sombres, entre deux
COUV = (((23, 13), -6, 14, 4.4), ((20.4, 9.4), -23, 12.8, 4.4), ((17, 6.8), -39, 12.8, 4.4), ((13.6, 4.6), -49, 12.4, 4.2), ((10.2, 2.8), -60, 11.8, 4.0), ((7, 1), -69, 10.8, 3.8), ((4, -.6), -77, 9.4, 3.5))
def aile_(b, dehors):
    """dehors : la main de l'aile (les longues remiges), sinon son bras."""
    for i, (hd, he, be, bd) in enumerate(OS_AILE):
        if (i >= 3) != dehors: continue
        e = 2.0-.16*i; P = np.zeros((2, 2, 2, 3)); Z = lambda q, z: A_(*q, z)
        for z, h in enumerate((-e, e)): P[0, 0, z], P[1, 0, z], P[0, 1, z], P[1, 1, z] = Z(bd, h*.62), Z(be, h*.62), Z(hd, h), Z(he, h)
        piece8(b, P, OSA, .42, AR, c=1.0-.02*(i % 2))
    for L_, z, k in ((SOUS, -.2, 3), (REMIGES, .55, 5)):
        for i, (o, a, L, l, v) in enumerate(L_):
            if (i < k) == dehors: plume(b, o, a, L, l, z-.16*(i % 2) if L_ is REMIGES else z-.22*(i % 2), v)
    for i, (o, a, L, l) in enumerate(COUV):
        if (i < 3) == dehors: [couverture(b, o, a, L*(1 if s > 0 else .97), l, s*(1.35-.10*(i % 2)), .86+.06*(i % 3)) for s in (1, -1)]
def monte_aile(b, o, k, incl, dehors):
    """L'aile dans le repere du corps : o, son attache ; k, son echelle ; incl : de combien de degres son plan part vers l'arriere, puis tourne dans son plan."""
    m = len(b.q)
    with repere(b, o, rot(0, incl, 0)@np.diag((k, k, k))): aile_(b, dehors)
    for q in b.q[m:]: q[4] = q[4]/np.linalg.norm(q[4])
# ------------------------------------------------------------------ ce qui brule sans cesse : crinieres et queues, en meches de pieces vertes
def flot(b, P, l, e, n, t0=0., t1=1., bas=1.2, haut=5.6, cols=3, pas=2.4, pointe=.30, gris=0.):
    """Une meche de flamme le long de P, large de l et epaisse de e, tournee vers n ; t0, t1 : la part qu'on dessine ; bas, haut : ses verts, du creux a la crete. Son coeur est clair, son bout s'assombrit et s'amincit."""
    P = np.asarray(P, float); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u /= u[-1]; L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); m = max(3, int(round(L/pas))); T = np.linspace(0, 1, m+1); r = np.random.default_rng(int(abs(P).sum()*97) % 2**31)
    def lisse(t):   # Catmull-Rom sur les points
        i = int(np.clip(np.searchsorted(u, t, "right")-1, 0, len(P)-2)); f = (t-u[i])/(u[i+1]-u[i]); a, b_, c, d = P[max(0, i-1)], P[i], P[i+1], P[min(len(P)-1, i+2)]; m0, m1 = (c-a)/2, (d-b_)/2; return (2*f**3-3*f*f+1)*b_+(f**3-2*f*f+f)*m0+(-2*f**3+3*f*f)*c+(f**3-f*f)*m1
    C = np.array([lisse(t) for t in T]); g = unit(np.gradient(C, axis=0)); n = A_(*n); W = l*np.clip(np.minimum((T+.10)/.28, 1), .45, 1)*(1-(1-pointe)*np.clip((T-.55)/.45, 0, 1)**1.4); E_ = e*np.clip(1-.55*T, .3, 1); al = r.uniform(-.05, .05, m+1)*l; S = []
    for i in range(m+1): k = unit(n-g[i]*(n@g[i])); w = np.cross(g[i], k); S.append((C[i]+w*al[i]*(T[i] > .15), w*W[i]/2, k*E_[i]/2))
    bruit = r.uniform(-.6, .6, (m, cols+2)); pic = lambda t: bas+(haut-bas)*np.sin(np.pi*np.clip(.10+.95*t, 0, 1))**1.1
    for i in range(m):
        t = (T[i]+T[i+1])/2
        if not t0 <= t < t1: continue
        (c0, w0, k0), (c1, w1, k1) = S[i], S[i+1]
        for sg in (1, -1):
            for c in range(cols):
                a0, a1 = c/cols*2-1, (c+1)/cols*2-1; q = [c0+w0*a0+k0*sg, c0+w0*a1+k0*sg, c1+w1*a1+k1*sg, c1+w1*a0+k1*sg]; h_ = unit(w0)[1]*(a0+a1)*.5; v = int(np.clip(round(pic(t)-.9+bruit[i, c]*.8+2.5*h_-(.4 if sg < 0 else 0)), 0, 6)); b.face(q if sg > 0 else q[::-1], VE[v], 1., fl=LUEUR if v >= 2 else 0)
            q = [c0+w0*sg-k0, c0+w0*sg+k0, c1+w1*sg+k1, c1+w1*sg-k1]; v = int(np.clip(round(pic(t)-1.0+bruit[i, -1]*.6+1.7*unit(w0)[1]*sg), 0, 6)); b.face(q if sg < 0 else q[::-1], VE[v], 1., fl=LUEUR if v >= 2 else 0)
        for bout, (c, w, k), s_ in ((i == 0 or T[i] <= t0 < T[i+1], S[i], -1), (i == m-1, S[i+1], 1)):
            if bout: q = [c-w-k, c+w-k, c+w+k, c-w+k]; b.face(q if np.cross(q[1]-q[0], q[3]-q[0])@g[i]*s_ > 0 else q[::-1], VE[1], 1.)
def corps_long(b, L, mat, n=12, e=2.6):
    """Le tronc du cheval : des anneaux debout le long de z ; L : (z, y du milieu, demi-largeur, demi-hauteur)."""
    A = np.arange(n)*2*np.pi/n+np.pi/n; R = []
    for z, y, hx, hy in L: c, s_ = np.cos(A), np.sin(A); r = (abs(c)**e+abs(s_)**e)**(-1/e); R.append(np.stack([hx*r*c, y+hy*r*s_, np.full(n, float(z))], 1))
    b.nappe(R, mat, bas=NU, haut=NU)
def sabot_(b, xc, zc, k=1., y1=7.2, av=1.2):
    """Le sabot a pans coupes, evase vers le bas, et le paturon sombre."""
    q = lambda y, w, p, d: (y, xc-w*k, xc+w*k, zc-p*k+d, zc+p*k+d, min(w, p)*k*.58); b.nappe([cadre8(*c) for c in (q(0, 6.3, 6.4, av), q(y1-.5, 4.9, 4.9, .1), q(y1, 4.5, 4.5, 0))], lambda i, j: SO if i == 0 else BA, bas=NO, haut=SO); fut(b, [(y1-.6, xc-3.7*k, xc+3.7*k, zc-3.8*k, zc+3.8*k, 1.9*k), (y1+3.2, xc-3.6*k, xc+3.6*k, zc-3.7*k, zc+3.7*k, 1.8*k)], NU)
# ------------------------------------------------------------------ l'hybride : le meme homme, sur un corps de cheval
def haut_(g): return lambda b: dessus(b, g)
def dessus(b, g):
    with repere(b, (0, DY, 0)): g(b)
def jupe_y(b):
    H = ((3.8, 75.2, 6.2), (5.8, 75.2, 6.2), (7.2, 75.2, 4.4), (7.2, 75.2, -4.4), (5.8, 75.2, -6.2), (2.0, 75.2, -6.2)); B = ((8.0, 45.6, 7.9), (20.0, 45.6, 7.5), (23.0, 45.6, 4.4), (23.0, 45.6, -10.4), (20.0, 45.6, -13.0), (8.0, 45.6, -13.4))
    pan_jupe(b, H, B, (0, .175, .345, .547, .767, 1.0), ((0, .55), (2, .35), (2, .85), (4, .5)), ((0, .25, .55), (2, .15, .55), (2, .6, .55), (4, .25, .55)), (1,)); fut(b, [(46.6, 5.4, 18.0, -10.0, 4.6, 3), (60, 2.4, 13, -8.4, 5.0, 3), (74, .2, 6.4, -5.4, 5.2, 2)], NO, bas=True)
    dalle4(b, ((14.8, 40.0, 6.4), (19.2, 40.2, 5.6), (18.2, 47.4, 5.2), (13.8, 47.4, 6.0)), 1.2, LT, .1); barre(b, ((14.6, 40.9, 6.7), (19.5, 41.1, 5.8)), (.15, 0, 1), 1.8, 1.4); barre(b, ((15.3, 41, 6.6), (14.4, 47, 6.2)), (.15, 0, 1), 1.4, 1.3)
    dalle4(b, ((21.2, 39.8, 1.4), (21.2, 39.8, -10.8), (20.2, 47.4, -10.2), (20.2, 47.4, 1.2)), 1.2, LT, .1); barre(b, ((21.5, 40.7, 1.7), (21.5, 40.7, -11.1)), (1, 0, 0), 1.8, 1.4); [barre(b, ((21.4, 41, z), (20.4, 47, z)), (1, 0, 0), 1.4, 1.3) for z in (.9, -10.4)]; clou(b, (21.2, 44.0, -2.4), (0, 1, 0), (1, 0, 0), .9)
    loque(b, ((18.4, 48, 2.0), (21.4, 42, 1.8), (22.8, 38.0, 1.7)), (4.8, 4.6), (4.4, 2.4, .4), (.7, 0, .75)); loque(b, ((17.6, 48, -4.0), (19.6, 40, -4.4), (20.4, 32.6, -4.6)), (5.2, 5.0), (6.4, 3.4, .8), (.8, 0, .6), c=.84); loque(b, ((16.4, 48, -9.4), (17.8, 40, -10.0), (18.2, 35.0, -10.2)), (5.0, 4.4), (.6, 3.0, 5.4), (1, 0, -.2), c=.76)
def dos_y(b):
    """Le tronc, ses deux rangs de lames, le pagne aux vagues, l'etoffe qui le separe de l'homme."""
    corps_long(b, [(-46.0, 53, 8.0, 8.0), (-43, 53.5, 13.5, 11.0), (-34, 54, 16.0, 11.4), (-24, 52.5, 15.4, 11.4), (-12, 52, 14.6, 11.4), (-2, 52, 11.0, 10.0), (3, 52, 8, 8)], NU)
    for s in (1, -1):
        T = b.T; m = len(b.q)
        etages(b, ((1.0, 66.0, -12.0), (1.0, 66.0, -26.0)), ((20.0, 47.6, -13.6), (20.0, 47.6, -27.4)), (0, .44, .73, 1.0), 1, 1.0, 1.8, .5, .3, cadres=(1.5, 1.5), via=((13.5, 65.4, -12.6), (13.5, 65.4, -26.6)), lacets=((0, .22), (0, .78)), points=((0, .5, .5),))
        etages(b, ((.6, 67.0, -24.6), (.6, 67.0, -33.0), (.5, 66.6, -35.6), (.3, 66.0, -36.8)), ((20.8, 47.2, -26.6), (20.8, 47.2, -40.0), (18.0, 47.2, -44.6), (10.6, 47.2, -46.6)), (0, .44, .74, 1.0), 1, 1.0, 1.8, .55, .3, cadres=(1.5, 1.5), montants=(2,), via=((14.6, 66.4, -25.4), (14.6, 66.4, -37.0), (12.2, 65.4, -42.0), (6.4, 64.6, -43.8)), lacets=((0, .28), (0, .82), (2, .5)), points=((0, .55, .5),))
        dalle4(b, ((19.2, 40.0, -31.4), (19.2, 40.0, -43.4), (18.6, 48.6, -42.6), (18.6, 48.6, -30.6)), 1.2, LT, .1); barre(b, ((19.5, 40.9, -31.1), (19.5, 40.9, -43.7)), (1, 0, 0), 1.8, 1.4); [barre(b, ((19.4, 41, z), (18.9, 48, z)), (1, 0, 0), 1.4, 1.3) for z in (-31.8, -43.0)]; clou(b, (19.4, 44.8, -36), (0, 1, 0), (1, 0, 0), .9)
        dalle4(b, ((12.4, 40.6, -45.4), (6.4, 40.6, -45.8), (6.2, 48.6, -45.2), (12.8, 48.6, -44.8)), 1.1, LT, .1) if 0 else None
        dalle4(b, ((17.8, 39.6, -17.6), (17.0, 38.6, -31.6), (17.6, 49.0, -31.2), (18.4, 49.0, -17.0)), 1.3, WA, .3)
        loque(b, ((11.0, 64, -11.6), (17.4, 52, -14.4), (18.0, 40.0, -15.8)), (3.6, 5.2), (1.4, 4.4, 5.4), (1, .1, .2), c=.95); loque(b, ((10.0, 62, -11.0), (16.0, 50, -12.0), (16.6, 38.0, -12.2)), (4.6, 4.6), (3.0, 1.0, .2), (1, 0, 0), c=.74)
        b.reflet = getattr(b, "reflet", [])+[(m, len(b.q))]
    m0, m1 = b.reflet[1]   # le cote droit est le reflet du gauche ; b.T n'est qu'une translation
    t = b.T[1][0]
    for q in b.q[m0:m1]: p = q[0].copy(); p[:, 0] = 2*t-p[:, 0]; q[0], q[1], q[3], q[4] = p[::-1], q[1][::-1], q[3][::-1], q[4]*(-1, 1, 1)
    loque(b, ((-2.4, 46, -40.0), (-2.4, 36, -43.0), (-2.2, 28.0, -44.0)), (5.6, 5.2), (1.0, 3.8, 6.2), (0, 0, -1), c=.80); loque(b, ((2.6, 46, -39.6), (2.6, 36, -42.4), (2.4, 28.6, -43.2)), (5.4, 5.0), (6.0, 3.0, .4), (0, 0, -1), c=.72); loque(b, ((0, 44, -8.6), (0, 34, -8.6), (0, 26.6, -8.2)), (7.6, 6.8), (.8, 5.2, 2.4), (0, 0, 1), c=.72); loque(b, ((5.0, 44, -7.6), (5.2, 36, -7.6), (5.2, 31.6, -7.4)), (5.0, 4.4), (.4, 2.4, 4.2), (0, 0, 1), c=.64); loque(b, ((-5.0, 44, -7.6), (-5.2, 36, -7.6), (-5.2, 31.6, -7.4)), (5.0, 4.4), (4.2, 2.4, .4), (0, 0, 1), c=.64)
def cuisse_ay(b): fut(b, [(35.6, 4.0, 14.8, -4.4, 9.4, 3), (36.4, 3.6, 15.0, -4.6, 9.6, 3.1), (47, 4.4, 14.0, -4.2, 8.6, 3), (56, 2.4, 12.0, -4.0, 6.4, 2.6)], lambda i, j: WA if i < 2 else LA)
BANDES = ((28.4, 31.6, 5.0, 5.2, BA), (25.4, 27.0, 4.5, 4.7, RF), (17.6, 20.0, 4.6, 4.7, BA), (13.4, 15.4, 4.2, 4.3, BA))
def tibia_ay(b): jambieres(b, 10.2, 3.0, [(9.4, 3.6, 3.7), (18, 3.8, 3.9), (26, 3.9, 4.1), (36.4, 4.7, 4.9)], BANDES)
def pied_ay(b): sabot_(b, 11.2, 3.4)
def cuisse_ry(b):
    fut(b, [(29.6, 5.6, 14.6, -44.4, -35.6, 3), (30.4, 5.2, 14.8, -44.4, -35.4, 3), (34.6, 5.0, 15.4, -44.2, -33.0, 3.2), (39.0, 4.6, 16.6, -43.4, -29.2, 3.6), (50, 3.6, 16.6, -42.4, -27.0, 3.6)], lambda i, j: WA)
def tibia_ry(b):
    with repere(b, (0, 28, -39.8), rot(4, 0, 0)):
        with repere(b, (0, -28, 0)): jambieres(b, 10.2, 0, [(8.8, 3.6, 3.7), (18, 3.8, 3.9), (26, 4.0, 4.2), (31.6, 4.3, 4.4)], ((25.6, 29.2, 5.0, 5.2, BA), (23.6, 25.0, 4.4, 4.6, RF), *BANDES[2:]))
def pied_ry(b): sabot_(b, 11.0, -41.6, 1., 7.2, .6)
QUEUE_Y = [((x*.3, 63.5, -35.0), (x*.6, 67.6, -39.4), (x*.9, 66.4, -45.6), (x*1.05, 59.6, -51.4), (x*1.15+dx*.2, 50.6, -54.0+dz*.5), (x*1.2+dx*.6, 41.0, -55.4+dz), (x*1.05+dx, bas_+7, -54.6+dz), (x*.8+dx, bas_, -52.6+dz)) for x, dx, dz, bas_ in ((0, 0, -1.6, 21), (-2.6, .6, 0, 27), (2.8, -.4, .4, 25), (-4.4, -.8, 1.6, 36), (4.6, 1.0, 1.4, 34), (-1.2, 1.2, 2.6, 30), (1.6, -1.0, 3.0, 40), (0, .4, -3.0, 33))]
def cote_(P, i): x = np.asarray(P)[1:, 0].mean(); s = np.sign(x) if abs(x) > .7 else (1 if i % 2 else -1); return (s, .35, -.35)   # une meche tourne son plat vers le cote ou elle pousse
def queue_(L, l, e, t0, t1, n=(0, .5, -1)):
    def g(b): [flot(b, P, l*(1-.05*(i % 3)), e, cote_(P, i), t0, t1, *((1.2, 5.2) if i % 4 == 0 else (.6, 4.2) if i % 4 < 3 else (.0, 2.8))) for i, P in enumerate(L)]
    return g
PY.os("corps", None, 0, 50, -14)(dos_y); PY.os("bassin", "corps", 0, 72, 0)(haut_(ceinture_)); PY.os("tablier", "bassin", 0, 63+DY, 7)(lambda b: tablier_(b, 1.10, 63.5+DY, 7.2, 10.6)); PY.paire("jupe", "bassin", 6.5, 73.6, 0)(jupe_y)
PY.os("torse", "bassin", 0, 65+DY, 0)(haut_(torse_)); PY.os("tete", "torse", 0, 84.5+DY, 0)(haut_(tete_)); PY.paire("bras", "torse", E1[0], E1[1]+DY, E1[2])(haut_(brasse_)); PY.paire("avant", "bras", C1[0], C1[1]+DY, C1[2])(haut_(avant_))
PY.paire("main", "avant", M1[0], M1[1]+DY, M1[2])(haut_(lambda b: main_au(b, main_))); PY.paire("doigts", "main", M1[0]+.9, M1[1]-3.6+DY, M1[2])(haut_(lambda b: main_au(b, doigts_)))
AY = (4.6, 93.0, -6.6); KY = 1.08; WY = A_(*AY)+rot(0, 42, 0)@A_(12.2*KY, 8*KY, 0)   # l'attache des ailes, leur echelle, leur poignet
PY.paire("aile_a", "torse", *AY)(lambda b: monte_aile(b, AY, KY, 42, False)); PY.paire("aile_b", "aile_a", *WY)(lambda b: monte_aile(b, AY, KY, 42, True))
PY.paire("av_cuisse", "corps", 8.6, 54, 2.4)(cuisse_ay); PY.paire("av_tibia", "av_cuisse", 10.0, 34, 3.0)(tibia_ay); PY.paire("av_pied", "av_tibia", 10.6, 9.6, 3.1)(pied_ay)
PY.paire("ar_cuisse", "corps", 9.0, 52, -34)(cuisse_ry); PY.paire("ar_tibia", "ar_cuisse", 10.0, 30.4, -39.8)(tibia_ry); PY.paire("ar_pied", "ar_tibia", 10.6, 9.4, -41.2)(pied_ry)
PY.os("queue_a", "corps", 0, 64, -35.4)(queue_(QUEUE_Y, 6.6, 4.2, 0, .36)); PY.os("queue_b", "queue_a", 0, 57, -52.4)(queue_(QUEUE_Y, 6.6, 4.2, .36, .66)); PY.os("queue_c", "queue_b", 0, 42, -55.2)(queue_(QUEUE_Y, 6.6, 4.2, .66, 1.01))
# ------------------------------------------------------------------ le pegase tout entier
def reflet(b, g):
    """Dessine la gauche (x > 0), puis son reflet ; b.T n'est qu'une translation."""
    m0 = len(b.q); g(b); t = b.T[1][0]
    for p, uv, mat, c, n, f in b.q[m0:]: q = p.copy(); q[:, 0] = 2*t-q[:, 0]; b.q.append([q[::-1], uv[::-1], mat, c[::-1], n*(-1, 1, 1), f])
def prisme(b, P, hx, mat, ch=.6, arete=AR, c=1., x0=0., k=None):
    """Une silhouette convexe (z, y), epaisse de 2*hx, ses deux aretes cassees ; k : la demi-largeur a chaque point, si elle varie."""
    P = np.asarray(P, float); n = len(P); o = P.mean(0); H = np.full(n, float(hx)) if k is None else np.asarray(k, float); I = o+(P-o)*(1-ch/np.maximum(np.linalg.norm(P-o, axis=1), .1))[:, None]; V = lambda p, x: A_(x0+x, p[1], p[0])
    def f(q, m, d, k_=1.): q = [np.asarray(v) for v in q]; b.face(q if np.cross(q[2]-q[0], q[3]-q[1])@d > 0 else q[::-1], m, c*k_)
    for i in range(n):
        j = (i+1) % n; d = (P[i]+P[j])/2-o; D = A_(0, d[1], d[0]); f([V(P[i], -H[i]+ch), V(P[j], -H[j]+ch), V(P[j], H[j]-ch), V(P[i], H[i]-ch)], mat, D)
        for s in (1, -1): f([V(P[i], s*(H[i]-ch)), V(P[j], s*(H[j]-ch)), V(I[j], s*H[j]), V(I[i], s*H[i])], arete, D+A_(s*np.linalg.norm(d), 0, 0)); f([V(o, s*H.mean()), V(I[i], s*H[i]), V(I[j], s*H[j]), V(I[j], s*H[j])], mat, A_(s, 0, 0))
def corps_c(b):
    corps_long(b, [(35.0, 44, 7.0, 9.0), (32.0, 43.5, 10.5, 12.0), (24, 43, 13.6, 12.6), (10, 42.6, 14.6, 11.6), (-8, 42.8, 14.6, 11.8), (-20, 44.4, 14.8, 12.6), (-30, 45, 13.4, 11.8), (-35, 45.6, 8.5, 9.4)], NU, 12)
    def g(b):
        # l'epaule : quatre lames qui tournent vers le poitrail
        etages(b, ((4.6, 54.0, 32.6), (8.0, 54.0, 31.4), (9.4, 54.0, 28.4), (9.4, 54.0, 17.6)), ((11.0, 27.6, 37.0), (18.0, 27.6, 34.6), (20.6, 27.6, 30.8), (20.6, 27.6, 14.6)), (0, .30, .54, .78, 1.0), 1, 1.2, 2.6, .7, .3, cadres=(2.4, 2.0), via=((8.4, 45.6, 35.0), (14.6, 46.4, 33.4), (16.6, 46.4, 29.6), (16.6, 46.4, 15.6)), lacets=((0, .5), (2, .26), (2, .80)), points=((2, .52, .55), (0, .2, .55)))
        for x, z, y in ((17.6, 34.2, 21.4), (15.0, 35.0, 23.2), (12.6, 35.4, 24.0)): dalle4(b, ((x-1.1, y, z), (x+1.1, y, z-.3), (x+1.1, 29, z-.6), (x-1.1, 29, z-.3)), 1.0, LT, .1)
        dalle4(b, ((19.6, 25.8, 33.0), (19.6, 25.8, 14.8), (19.4, 33, 15.0), (19.4, 33, 32.4)), 1.2, WA, .3); dalle4(b, ((10.4, 25.8, 35.8), (17.6, 25.8, 33.6), (17.4, 33, 33.0), (10.4, 33, 35.2)), 1.2, WA, .3)
        # le flanc : deux grandes lames et la jupe aux vagues ; la croupe : trois lames qui tournent vers la queue
        etages(b, ((1.0, 56.4, 15.2), (1.0, 56.4, -12.6)), ((18.8, 36.6, 13.6), (18.8, 36.6, -13.0)), (0, .46, .75, 1.0), 1, 1.2, 2.8, .7, .3, cadres=(2.6, 2.2), via=((14.2, 56.4, 14.4), (14.2, 56.4, -12.8)), lacets=((0, .24), (0, .76)), points=())
        dalle4(b, ((18.4, 25.6, 12.6), (18.2, 28.2, -13.6), (18.6, 39, -13.0), (18.6, 39, 13.0)), 1.4, WA, .4)
        etages(b, ((.8, 58.6, -12.4), (.8, 58.6, -25.0), (.7, 58.2, -27.6), (.4, 57.4, -29.0)), ((19.8, 33.4, -15.4), (19.8, 33.4, -31.4), (17.2, 33.4, -36.0), (9.8, 33.4, -38.0)), (0, .40, .66, .86, 1.0), 1, 1.2, 2.6, .7, .3, cadres=(2.4, 2.0), montants=(2,), via=((15.0, 58.6, -13.2), (15.0, 58.6, -28.8), (12.8, 57.6, -33.4), (7.0, 56.8, -35.4)), lacets=((0, .24), (0, .80), (2, .5)), points=((0, .5, .5),))
        dalle4(b, ((18.4, 25.6, -17.0), (18.4, 25.8, -32.6), (18.6, 35, -32.0), (18.6, 35, -16.4)), 1.4, WA, .4); dalle4(b, ((17.8, 26.0, -33.6), (11.6, 26.0, -36.4), (11.8, 35, -36.0), (17.8, 35, -33.0)), 1.2, LT, .1); barre(b, ((18.0, 26.8, -33.4), (11.4, 26.8, -36.6)), (.4, 0, -1), 1.7, 1.4)
        barre(b, ((3.0, 55.4, 36.8), (7.6, 56.4, 33.4), (10.0, 58.0, 26.0), (10.4, 59.0, 18.0)), ((.4, .4, 1), (.8, .5, .6), (1, .5, .1), (1, .5, 0)), 2.8, 1.1, RU, .25, RU)
    reflet(b, g)
def tablier_c(b):
    """Le noeud au poitrail, ses quatre pans, et le tablier a l'embleme."""
    bte(b, -1.5, 1.5, 51.6, 56.2, 37.6, 40.4, RU, bis=.4, arete=RU, clair=1.2)
    for s in (-1, 1):
        barre(b, ((s*1.2, 53.8, 38.9), (s*5.0, 54.4, 39.6), (s*8.6, 54.0, 38.4)), (0, 0, 1), (2.2, 3.6, 3.0), 1.3, RU, .25, RU, 1.05); barre(b, ((s*1.2, 52.4, 39.4), (s*3.4, 48.8, 41.4), (s*6.6, 42.6, 42.6)), (0, .1, 1), (2.2, 3.0, 3.6), 1.0, RU, .25, RU); barre(b, ((s*.9, 52.2, 39.4), (s*2.0, 47.6, 41.0), (s*2.6, 42.0, 41.8)), (0, .1, 1), (1.8, 2.4, 2.6), .9, RU, .2, RU, .92)
    tablier_(b, 1.06, 54.6, 37.4, 40.6)
def cou_c(b):
    fut(b, [(48, -9.6, 9.6, 18.0, 37.0, 5), (56, -8.8, 8.8, 20.0, 39.2, 4.6), (66, -7.0, 7.0, 24.0, 39.4, 3.6), (75, -5.6, 5.6, 28.0, 39.4, 2.8), (83, -5.0, 5.0, 30.0, 39.0, 2.4)], NU)
    for y, w, z, c in ((58.6, 7.4, 39.6, 1.0), (65.4, 6.2, 39.8, 1.0), (72.2, 5.0, 39.9, 1.0)): barre(b, ((-w-1.2, y+1.4, z-5.6), (-w, y+.6, z-2.2), (-w*.45, y, z), (w*.45, y, z), (w, y+.6, z-2.2), (w+1.2, y+1.4, z-5.6)), ((-1, 0, .2), (-.8, 0, .6), (-.2, 0, 1), (.2, 0, 1), (.8, 0, .6), (1, 0, .2)), 2.2, 1.0, LA, .3, AR, c*.9)
    def g(b): etages(b, ((4.6, 75.0, 33.6), (5.0, 75.0, 28.0), (2.2, 75.0, 25.4)), ((8.8, 57.4, 34.4), (9.4, 57.4, 21.4), (4.4, 57.4, 17.2)), (0, .34, .68, 1.0), 1, 1.0, 2.2, .5, .3, cadres=(1.9, 1.5), lacets=((0, .30), (0, .86)), points=((0, .55, .5),))
    reflet(b, g)
TE = "pg_tete"
def tete_c(b):
    # le crane, la joue, le chanfrein, le museau : des silhouettes (z, y) epaisses
    prisme(b, ((47.6, 80.0), (44.6, 83.6), (38.0, 84.8), (33.6, 80.6), (33.6, 71.6), (38.6, 67.4), (46.6, 70.4), (50.2, 76.0)), 5.3, TE, .8, LA, 1.0, k=(4.4, 4.4, 4.8, 5.0, 5.2, 5.0, 4.6, 4.2)); prisme(b, ((52.0, 74.6), (56.0, 69.6), (52.0, 62.6), (45.4, 62.8), (40.0, 68.0), (44.0, 77.0)), 4.4, TE, .7, LA, 1.0, k=(3.4, 3.4, 3.4, 3.8, 4.6, 4.4))
    prisme(b, ((55.4, 71.4), (59.0, 66.0), (57.4, 60.4), (51.4, 59.4), (48.4, 64.8), (51.6, 71.0)), 4.6, LA, .7, AR, k=(3.8, 4.2, 4.4, 4.2, 4.0, 3.9)); prisme(b, ((56.4, 60.8), (55.6, 58.4), (50.2, 58.4), (49.4, 61.0)), 3.4, LA, .4, LA, .85)
    # la plaque du front : une lame dressee entre les oreilles, deux arcades froncees au-dessus des yeux
    dalle4(b, ((-3.3, 76.0, 51.6), (3.3, 76.0, 51.6), (3.9, 81.8, 47.4), (-3.9, 81.8, 47.4)), 1.4, BA, .5); dalle4(b, ((-3.9, 81.6, 47.6), (3.9, 81.6, 47.6), (3.6, 85.6, 43.6), (-3.6, 85.6, 43.6)), 1.4, LA, .45); dalle4(b, ((-2.2, 71.4, 55.0), (2.2, 71.4, 55.0), (2.6, 76.2, 51.4), (-2.6, 76.2, 51.4)), .9, LA, .35)
    def g(b):
        dalle4(b, ((4.9, 77.0, 46.8), (5.9, 78.4, 38.6), (5.0, 82.2, 38.6), (3.7, 81.8, 46.2)), 1.5, LA, .4, n=(1, .4, .2)); dalle4(b, ((3.0, 76.2, 50.0), (5.0, 76.8, 46.6), (3.8, 81.6, 46.0), (3.0, 80.8, 48.0)), 1.2, BA, .35, n=(.7, .4, .7))
        F = ((5.35, 74.6, 44.4), (5.75, 75.0, 40.2), (5.8, 77.6, 39.6), (5.25, 77.2, 45.2)); b.face(F, NO); f = lambda d, x: [A_(*q)+(x, 0, 0) for q in d]; b.face(f(((5.4, 74.9, 44.0), (5.75, 75.3, 40.7), (5.75, 77.2, 40.3), (5.3, 76.8, 44.7)), .10), VE[4], 1., fl=LUEUR); b.face(f(((5.45, 75.3, 43.2), (5.65, 75.5, 41.6), (5.65, 76.9, 41.4), (5.4, 76.7, 43.4)), .18), VC, 1., fl=LUEUR); b.face(f(((5.3, 74.0, 45.2), (5.9, 74.4, 39.4), (5.9, 78.2, 38.8), (5.2, 77.8, 46.0)), .5), VI, .35, fl=LUEUR | HALO)
        b.face(((4.36, 63.4, 57.0), (4.40, 63.6, 54.4), (4.3, 66.6, 54.4), (4.24, 66.6, 56.8)), NO, 1.); dalle4(b, ((1.6, 63.0, 58.55), (3.6, 63.2, 58.5), (3.4, 65.4, 59.3), (1.8, 65.4, 59.35)), .3, NO, 0, n=(0, .3, 1))
        # l'oreille, creuse
        o, d, n = A_(4.6, 82.6, 39.4), unit(A_(.36, 1, .30)), unit(A_(.35, -.30, 1)); w = np.cross(d, n); e = lambda u, v, h=0.: o+w*u+d*v+n*h; q = (e(-2.4, 0), e(2.4, 0), e(2.7, 4.6), e(0, 10.6), e(-2.7, 4.6)); D = [p-n*2.8 for p in q[:3]]+[q[3]-n*.8, q[4]-n*2.8]; r = (e(-1.5, .6, -.7), e(1.5, .6, -.7), e(1.6, 4.6, -.7), e(0, 8.6, -.5), e(-1.6, 4.6, -.7)); c = sum(q)/5-n*.8
        def F_(P, m, k=1.): P = [np.asarray(v) for v in P]; b.face(P if np.cross(P[2]-P[0], P[3]-P[1])@(sum(P)/4-c) > 0 else P[::-1], m, k)
        [F_((q[i], q[(i+1) % 5], r[(i+1) % 5], r[i]), LA, 1.05) for i in range(5)]; [F_((q[i], q[(i+1) % 5], D[(i+1) % 5], D[i]), LA, .9) for i in range(5)]; b.face([r[0], r[1], r[2], r[4]], NO); b.face([r[4], r[2], r[3], r[3]], NO); F_((D[0], D[1], D[2], D[4]), LA, .85); F_((D[4], D[2], D[3], D[3]), LA, .85)
        # la bride : la museliere, le montant, ses noeuds verts, la plaque de tempe
        barre(b, ((4.2, 71.6, 52.0), (4.5, 66.4, 49.6), (4.5, 62.2, 46.6)), (1, 0, 0), 2.6, 1.2, BA, .3); barre(b, ((4.7, 66.4, 47.6), (5.2, 70.6, 43.4), (5.9, 75.0, 37.6)), (1, 0, 0), 2.2, 1.0, BA, .3); bte(b, 4.4, 6.2, 64.6, 67.8, 46.0, 49.0, RU, rot(40, 0, 0), .35, arete=RU, clair=1.2); bte(b, 5.2, 6.8, 73.4, 76.4, 36.4, 38.8, RU, rot(40, 0, 0), .35, arete=RU, clair=1.2); bte(b, 4.6, 6.6, 77.6, 80.8, 34.4, 37.6, BA, rot(-10, 0, 0), .4)
        dalle4(b, ((5.7, 68.6, 37.6), (5.9, 69.4, 32.6), (5.5, 79.6, 32.4), (5.7, 78.4, 36.0)), 1.2, LA, .4, n=(1, 0, 0))
    reflet(b, g); barre(b, ((-4.4, 71.9, 52.6), (-2.0, 72.4, 55.4), (2.0, 72.4, 55.4), (4.4, 71.9, 52.6)), ((-.6, .7, .8), (0, .7, .8), (0, .7, .8), (.6, .7, .8)), 2.6, 1.1, BA, .3); barre(b, ((-4.4, 61.8, 46.4), (0, 60.8, 47.4), (4.4, 61.8, 46.4)), (0, -.8, -.6), 2.4, 1.0, BA, .3)
CRIN_H = [((0, 85.6, 41.0), (0, 90.6, 38.0), (.4, 92.6, 31.0), (.8, 89.4, 23.0), (.6, 90.4, 16.0)), ((1.2, 86.0, 37.0), (3.6, 89.0, 32.0), (6.4, 87.0, 25.0), (8.6, 82.6, 18.0), (10.6, 83.6, 12.0)), ((-1.2, 86.0, 37.0), (-3.6, 89.2, 31.0), (-6.6, 86.0, 25.0), (-9.4, 81.0, 19.4), (-11.8, 81.6, 14.0)), ((.6, 85.0, 34.0), (2.4, 86.0, 28.0), (3.0, 82.0, 20.0), (3.6, 79.0, 13.0), (3.0, 80.6, 6.0)), ((-.6, 84.0, 33.0), (-2.6, 83.6, 27.0), (-3.6, 78.6, 20.0), (-4.6, 76.0, 13.6), (-4.4, 77.4, 8.0)), ((2.6, 85.4, 42.0), (3.6, 86.4, 46.4), (4.4, 83.6, 49.6), (6.2, 80.4, 50.4)), ((-2.6, 85.4, 42.0), (-3.4, 86.8, 45.6), (-4.6, 84.4, 48.8), (-6.4, 82.0, 49.2))]
CRIN_B = [((2.0, 80.6, 32.0), (5.6, 79.6, 27.6), (9.6, 74.6, 22.6), (12.4, 70.0, 16.4), (14.6, 71.6, 10.6)), ((-2.0, 80.6, 32.0), (-5.6, 79.2, 27.4), (-9.8, 73.6, 22.0), (-12.8, 69.2, 16.0), (-15.0, 70.4, 10.0)), ((.4, 78.0, 29.0), (1.2, 74.6, 22.6), (1.8, 69.6, 14.6), (1.0, 69.4, 6.4), (.6, 71.6, 1.6)), ((1.6, 73.6, 27.6), (5.4, 69.4, 21.6), (8.6, 64.6, 15.0), (10.4, 63.8, 9.0)), ((-1.6, 73.6, 27.6), (-5.4, 69.0, 21.0), (-8.8, 64.0, 15.0), (-11.0, 63.6, 9.6)), ((-.4, 71.0, 25.6), (-1.0, 66.6, 18.6), (-1.4, 62.6, 12.0), (-1.0, 63.4, 5.6)), ((.8, 66.0, 23.0), (3.4, 62.4, 17.6), (5.0, 59.6, 13.0)), ((-.8, 66.0, 23.0), (-3.4, 62.0, 17.4), (-5.0, 59.2, 12.6))]
QUEUE_C = [((0, 53.0, -32.0), (0, 55.4, -38.0), (.6, 53.4, -45.0), (.4, 46.4, -51.4), (.8, 43.4, -58.6), (.6, 45.0, -64.0)), ((1.4, 52.0, -32.6), (2.6, 51.8, -39.6), (3.6, 44.6, -47.0), (4.2, 36.8, -53.6), (4.8, 34.6, -62.0), (4.6, 34.6, -70.6)), ((-1.4, 51.6, -32.6), (-2.8, 50.4, -39.4), (-3.8, 41.6, -46.0), (-4.2, 31.0, -50.8), (-4.8, 24.0, -58.6), (-4.4, 17.4, -68.0)), ((.6, 50.4, -33.0), (1.2, 47.6, -39.6), (1.6, 36.6, -45.0), (1.2, 25.0, -50.0), (.8, 17.0, -57.6), (1.4, 6.6, -57.0)), ((2.4, 50.0, -33.0), (5.0, 46.0, -39.4), (6.6, 35.0, -44.0), (6.8, 25.6, -47.0), (6.2, 21.0, -52.6)), ((-2.4, 50.0, -33.0), (-5.0, 45.0, -39.0), (-6.8, 34.0, -43.0), (-7.0, 25.0, -45.6), (-6.4, 19.0, -50.6)), ((0, 48.6, -33.0), (-.4, 43.0, -39.0), (-1.0, 32.0, -42.6), (-1.0, 23.6, -46.6)), ((-.6, 52.6, -32.4), (-1.6, 53.4, -39.0), (-1.8, 48.6, -47.0), (-1.4, 40.4, -53.0), (-1.8, 30.6, -58.0), (-1.4, 25.0, -65.4))]
def onde(P, i, a=1.5):
    """Fait onduler une meche : chaque point, tour a tour, un peu plus haut et un peu plus bas."""
    P = [A_(*q) for q in P]; return [q+(0, 0, 0) if k < 2 else q+A_(0, a*(1 if (k+i) % 2 else -1)*min(1, k/3), 0) for k, q in enumerate(P)]
CRIN_H, CRIN_B, QUEUE_C, QUEUE_Y = ([onde(P, i) for i, P in enumerate(L)] for L in (CRIN_H, CRIN_B, QUEUE_C, QUEUE_Y))
def crins(L, l, e, t0, t1, n=(0, 1, -.5)):
    def g(b): [flot(b, P, l*(1-.05*(i % 3))*(.62 if len(P) < 5 else 1), e, cote_(P, i), t0, t1, *((1.2, 5.2) if i % 3 == 0 else (.7, 4.3) if i % 3 == 1 else (.2, 3.4))) for i, P in enumerate(L)]
    return g
def cuisse_ac(b): fut(b, [(18.6, 4.4, 13.0, 19.0, 28.2, 2.6), (28, 4.2, 14.2, 18.4, 29.2, 3), (40, 3.4, 13.6, 17.4, 30.0, 3)], NU)
BC = ((17.0, 20.6, 5.4, 5.6, BA), (8.0, 11.6, 5.3, 5.5, BA))
def tibia_ac(b): jambieres(b, 8.8, 23.4, [(6.6, 4.2, 4.4), (12, 4.0, 4.2), (20.6, 4.3, 4.6)], BC[:1])
def sabot_c(b, xc, zc): jambieres(b, xc, zc, [(6.4, 4.2, 4.4), (8.6, 4.2, 4.4)], BC[1:]); q = lambda y, w, p, d, e=0.: (y, xc-w+e, xc+w+e, zc-p+d, zc+p+d, min(w, p)*.5); b.nappe([cadre8(*c) for c in (q(0, 5.9, 6.4, 1.6, .9), q(5.8, 4.9, 5.0, .4, .3), q(6.4, 4.5, 4.6, .2, .2), q(8.2, 4.3, 4.4, 0))], lambda i, j: (NU, AR, NU)[i], bas=NO, haut=NU, c=np.full((4, 8), 1.25))
def cuisse_rc(b): fut(b, [(18.8, 4.4, 13.2, -33.6, -23.6, 2.6), (26, 4.2, 14.4, -33.6, -17.6, 3.2), (36, 3.4, 14.4, -33.0, -14.6, 3.6), (44, 3.0, 13.0, -32.0, -15.6, 3.4)], NU)
def tibia_rc(b): jambieres(b, 8.8, -28.6, [(6.6, 4.2, 4.4), (12, 4.0, 4.2), (20.6, 4.3, 4.6)], BC[:1])
PC.os("corps", None, 0, 44, 0)(corps_c); PC.os("tablier", "corps", 0, 54, 37)(tablier_c); PC.os("cou", "corps", 0, 54, 27)(cou_c); PC.os("tete", "cou", 0, 80, 35)(tete_c)
PC.os("crin_ha", "tete", 0, 85, 34)(crins(CRIN_H, 7.4, 4.0, 0, .5)); PC.os("crin_hb", "crin_ha", 0, 86, 24)(crins(CRIN_H, 7.4, 4.0, .5, 1.01)); PC.os("crin_ba", "cou", 0, 74, 27)(crins(CRIN_B, 7.4, 4.0, 0, .5)); PC.os("crin_bb", "crin_ba", 0, 69, 18)(crins(CRIN_B, 7.4, 4.0, .5, 1.01))
AC = (8.4, 54.6, 15.6); KC = 1.6; WC = A_(*AC)+rot(0, 46, 0)@A_(12.2*KC, 8*KC, 0)
PC.paire("aile_a", "corps", *AC)(lambda b: monte_aile(b, AC, KC, 46, False)); PC.paire("aile_b", "aile_a", *WC)(lambda b: monte_aile(b, AC, KC, 46, True))
PC.paire("av_cuisse", "corps", 8.6, 36, 23.6)(cuisse_ac); PC.paire("av_tibia", "av_cuisse", 8.8, 19, 23.4)(tibia_ac); PC.paire("av_pied", "av_tibia", 8.8, 8.4, 23.4)(lambda b: sabot_c(b, 8.8, 23.4))
PC.paire("ar_cuisse", "corps", 8.6, 40, -24.0)(cuisse_rc); PC.paire("ar_tibia", "ar_cuisse", 8.8, 19.4, -28.6)(tibia_rc); PC.paire("ar_pied", "ar_tibia", 8.8, 8.4, -28.6)(lambda b: sabot_c(b, 8.8, -28.6))
PC.os("queue_a", "corps", 0, 52, -32.4)(crins(QUEUE_C, 8.4, 4.6, 0, .36, (0, .7, -1))); PC.os("queue_b", "queue_a", 0, 45, -47)(crins(QUEUE_C, 8.4, 4.6, .36, .68, (0, .7, -1))); PC.os("queue_c", "queue_b", 0, 32, -55)(crins(QUEUE_C, 8.4, 4.6, .68, 1.01, (0, .7, -1)))
# ------------------------------------------------------------------ les flammes : des cubes, image par image ; vingt images qui se bouclent
IMAGES = 20
def langues(L, px, graine, creux=None):
    """Des langues de feu en petits cubes. L : (depart, milieu, bout, rayon au depart, phase, vivacite). Rend vingt listes de facettes (en unites). Clair au pied, sombre au bout ; les pointes se detachent et s'envolent."""
    r = np.random.default_rng(graine); S_ = np.linspace(0, 1, 26); lo = np.min([np.min(l[:3], axis=0)-l[3]-2*px for l in L], axis=0); hi = np.max([np.max(l[:3], axis=0)+l[3]+3*px for l in L], axis=0); n = np.ceil((hi-lo)/px).astype(int); I = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing="ij"), -1); V = lo+(I+.5)*px; gr = r.uniform(-1, 1, tuple(n)); out = []
    for f in range(IMAGES):
        t = f/IMAGES; chaud = np.full(tuple(n), -1.)
        for a, m, c, r0, ph, viv in L:
            a, m, c = A_(*a), A_(*m), A_(*c); C = a*(1-S_)[:, None]**2+2*m*(S_*(1-S_))[:, None]+c*(S_**2)[:, None]; H = np.linalg.norm(c-a); o = np.sin(2*np.pi*(t*viv-S_*1.1+ph))*S_*H*.10; q = np.cos(2*np.pi*(t*viv-S_*.9+ph*1.7))*S_*H*.08; C = C+np.stack([o, 0*o, q], 1); R_ = r0*(1-S_)**.75*(1+.22*np.sin(2*np.pi*(t*viv*1-S_*2.0+ph*2.3)))+px*.30
            trou = (S_ > .52) & (((S_*2.3-t*viv+ph) % 1) < .16+.26*S_); R_ = np.where(trou, 0, R_); D = np.abs(V[..., None, :]-C); d = np.maximum(D[..., 0], D[..., 2])*.62+(D[..., 0]+D[..., 2])*.38; ok = (d < R_) & (D[..., 1] < H/50+px*.5); s = np.where(ok, 1-S_*.92-.20*d/np.maximum(r0, px), -1).max(-1); chaud = np.maximum(chaud, s)
        if creux is not None: chaud[creux(V)] = -1
        plein = np.pad(chaud > 0, 1); F = []; niv = np.clip(np.round(chaud*7.2-.9+gr*.55), 0, 6).astype(int)
        for ax in range(3):
            for sg in (0, 1):
                vois = np.roll(plein, -1 if sg else 1, ax)[1:-1, 1:-1, 1:-1]; i, j = (ax+1) % 3, (ax+2) % 3
                for k in np.argwhere((chaud > 0) & ~vois):
                    o = lo+k*px; q = np.zeros((4, 3)); q[:] = o; q[:, ax] += px*sg; q[1:3, i] += px; q[2:, j] += px; q = q if sg else q[::-1]; v = int(np.clip(niv[tuple(k)]+(1 if ax == 1 and sg else -1 if ax == 1 else 0), 0, 6)); F.append((q, VE[v]))
        out.append(F)
    return out
def couronne(r0, h, n, px, y=0., graine=1, r1=None, base=1.5):
    """Un cercle de langues autour d'un membre, plus hautes aux coins."""
    r = np.random.default_rng(graine); L = []
    for i in range(n): a = 2*np.pi*(i+.5)/n; u = A_(np.cos(a), 0, np.sin(a)); H = h*(1.0 if i % 2 else .62)*r.uniform(.85, 1.15); L.append((u*r0+(0, y, 0), u*(r0*1.12)+(0, y+H*.5, 0), u*(r1 or r0)*1.22+(r.uniform(-1, 1), y+H, r.uniform(-1, 1)), base*r.uniform(.85, 1.15), r.random(), int(r.integers(1, 3))))
    return L
FLAMMES = {   # dans le repere de leur attache, le haut vers y
    "tete": (lambda: langues([((1.0, 0, 0), (2.4, 5, -2.6), (6.0, 13.5, -8.6), 3.4, .1, 1), ((4.6, -3.0, -1.8), (7.6, 1.6, -4.4), (9.6, 7.0, -9.4), 2.8, .45, 1), ((5.2, -7, -2.0), (8.4, -5.6, -4.2), (9.8, -.6, -7.6), 2.4, .7, 1), ((-2.4, .6, -1.0), (-2.6, 3.6, -2.6), (-2.2, 6.6, -5.4), 2.0, .3, 2), ((2.6, .6, -3.4), (4.2, 5.6, -6.6), (3.6, 10.0, -11.0), 2.4, .85, 1)], 1.36, 3)),
    "main": (lambda: langues([((0, -2.4, .2), (.4, 1, .2), (-.8, 8.4, -.4), 3.5, .2, 1), ((-2.6, -2, 1.0), (-4.2, 1.6, 1.4), (-4.4, 6.6, 1.0), 1.9, .6, 1), ((2.6, -2, .6), (4.0, 1.4, 1.0), (4.8, 7.6, .2), 1.9, .9, 1), ((.4, -2, -2.4), (.8, 1.2, -4.0), (.6, 6.0, -4.4), 1.9, .4, 1), ((-.6, -2.4, 2.6), (-.4, .6, 4.2), (.2, 4.6, 4.4), 1.8, .1, 1)], 1.30, 5)),
    "cheville": (lambda: langues(couronne(4.7, 7.2, 8, 1.3, 0, 7), 1.30, 7, lambda V: np.maximum(abs(V[..., 0]), abs(V[..., 2])) < 3.4)), "patte": (lambda: langues(couronne(5.6, 8.4, 8, 1.45, 0, 9, None, 1.7), 1.45, 9, lambda V: np.maximum(abs(V[..., 0]), abs(V[..., 2])) < 4.0)),
    "boule": (lambda: langues([((0, 0, 3), (0, 1.0, -4), (0, 3.0, -17), 4.6, .1, 1), ((2.4, 1.4, 1), (4.6, 3.0, -5), (4.4, 6.0, -13), 2.6, .5, 1), ((-2.4, -1.0, 1), (-4.8, .6, -5), (-4.6, 2.0, -14), 2.6, .8, 1), ((.6, -2.4, 0), (1.0, -3.6, -5), (1.6, -3.0, -12), 2.4, .3, 1)], 1.6, 11)),
    "brasier": (lambda: langues([((0, 0, 0), (1, 7, 0), (-1.4, 17, .6), 4.4, .2, 1)]+couronne(4.4, 10.4, 7, 1.7, 0, 13, None, 2.4), 1.7, 13)), "pilier": (lambda: langues([((0, 0, 0), (2, 22, 1), (-3, 54, -2), 9.0, .2, 1), ((5, 0, 2), (9, 14, 5), (6, 38, 3), 5.4, .6, 1), ((-5, 0, -2), (-9, 14, -3), (-7, 36, 1), 5.4, .9, 1), ((1, 0, -6), (2, 12, -9), (0, 32, -8), 5.0, .4, 1)]+couronne(9.6, 15, 9, 2.6, 0, 17, None, 3.4), 2.6, 17)),
}
# ------------------------------------------------------------------ les poses (degres : x, y, z) ; x negatif leve un membre vers l'avant, z ecarte (a droite, z negatif)
def pose(**k):
    """deux_nom=(x, y, z) : les deux cotes a la fois, en miroir ; la jupe s'ecarte devant une cuisse levee."""
    p = {}
    for n, v in k.items():
        if n.startswith("deux_"): p[n[5:]+"_g"] = v; p[n[5:]+"_d"] = (v[0], -v[1], -v[2])
        else: p[n] = v
    for c, sg in (("d", -1), ("g", 1)):
        a = p.get("cuisse_"+c)
        if a and "jupe_"+c not in p: p["jupe_"+c] = (round(min(0, a[0])*.52+max(0, a[0])*.45, 1), 0, round(a[2]*.4+sg*max(0, -a[0]-20)*.12, 1))
    q = [p.get("cuisse_"+c, (0, 0, 0))[0] for c in "dg"]
    if min(q) < -10 and "tablier" not in p: p["tablier"] = (round(min(q)*.34, 1), 0, 0)
    if max(q) > 8 and "jupe_dos" not in p: p["jupe_dos"] = (round(max(q)*.5, 1), 0, 0)
    return p
def miroir(p):
    r = {}
    for n, v in p.items(): r[n if n[0] == "_" else n[:-1]+"dg"[n[-1] == "d"] if n[-2:] in ("_d", "_g") else n] = v if n[0] == "_" else (v[0], -v[1], -v[2])
    return r
AH = dict(deux_aile_a=(0, 0, 30), deux_aile_b=(0, 0, -4)); PAUME = dict(deux_main=(-58, 0, 0), deux_doigts=(0, 0, 0))
def poses():
    H = dict(debout=pose(deux_bras=(2, 0, 2), deux_avant=(-10, 0, 0)))
    H["garde"] = pose(_y=-2.2, bassin=(2, -16, 0), torse=(8, -14, 0), tete=(-6, 28, 0), bras_d=(-16, 0, -14), avant_d=(-84, 0, 0), bras_g=(-52, 0, 10), avant_g=(-58, 0, 0), cuisse_d=(16, 0, -8), tibia_d=(16, 0, 0), pied_d=(-14, 0, 0), cuisse_g=(-22, 0, 6), tibia_g=(24, 0, 0))
    H["arme_d"] = pose(_y=-3.4, _z=-2, bassin=(0, -20, 0), torse=(-2, -32, 0), tete=(2, 48, 0), bras_d=(34, 0, -26), avant_d=(-112, 0, 0), bras_g=(-66, 0, 6), avant_g=(-34, 0, 0), cuisse_d=(22, 0, -8), tibia_d=(20, 0, 0), pied_d=(-18, 0, 0), cuisse_g=(-28, 0, 6), tibia_g=(34, 0, 0), pied_g=(-4, 0, 0))
    H["poing_d"] = pose(_y=-5, _z=7, bassin=(6, 22, 0), torse=(14, 36, 0), tete=(-10, -52, 0), bras_d=(-92, 0, 4), avant_d=(-4, 0, 0), bras_g=(36, 0, 18), avant_g=(-96, 0, 0), cuisse_d=(34, 0, -4), tibia_d=(22, 0, 0), pied_d=(12, 0, 0), cuisse_g=(-44, 0, 6), tibia_g=(48, 0, 0), pied_g=(-4, 0, 0))
    H["arme_g"], H["poing_g"] = miroir(H["arme_d"]), miroir(H["poing_d"])
    H["pied_a"] = pose(_y=-2, bassin=(0, -44, 0), torse=(6, -24, 0), tete=(0, 58, 0), cuisse_d=(-40, 0, -26), tibia_d=(92, 0, 0), cuisse_g=(4, 0, 4), tibia_g=(14, 0, 0), pied_g=(-10, 0, 0), bras_d=(-30, 0, -44), avant_d=(-60, 0, 0), bras_g=(-44, 0, 20), avant_g=(-70, 0, 0))
    H["pied_b"] = pose(_y=-1.4, _z=3, bassin=(-14, 58, 10), torse=(-6, -26, -6), tete=(4, -34, 0), cuisse_d=(-92, 0, -20), tibia_d=(6, 0, 0), pied_d=(24, 0, 0), cuisse_g=(12, 0, -10), tibia_g=(10, 0, 0), bras_d=(24, 0, -58), avant_d=(-30, 0, 0), bras_g=(-30, 0, 46), avant_g=(-60, 0, 0))
    H["trait_a"] = pose(_y=-2.4, bassin=(0, -20, 0), torse=(-10, -26, 0), tete=(4, 44, 0), bras_d=(-146, 0, -26), avant_d=(-52, 0, 0), bras_g=(-72, 0, 8), avant_g=(-8, 0, 0), cuisse_d=(20, 0, -8), tibia_d=(14, 0, 0), pied_d=(-14, 0, 0), cuisse_g=(-20, 0, 6), tibia_g=(24, 0, 0))
    H["trait_b"] = pose(_y=-3.6, _z=4, bassin=(4, 18, 0), torse=(18, 26, 0), tete=(-14, -40, 0), bras_d=(-78, 0, 4), avant_d=(-6, 0, 0), bras_g=(30, 0, 24), avant_g=(-60, 0, 0), cuisse_d=(28, 0, -6), tibia_d=(16, 0, 0), pied_d=(8, 0, 0), cuisse_g=(-34, 0, 6), tibia_g=(40, 0, 0))
    H["trait_c"], H["trait_d"] = miroir(H["trait_a"]), miroir(H["trait_b"])
    H["foulee"] = pose(_y=-9, _z=4, bassin=(26, 0, 0), torse=(30, 0, 0), tete=(-46, 0, 0), deux_bras=(54, 0, 18), deux_avant=(-26, 0, 0), cuisse_d=(-74, 0, -4), tibia_d=(78, 0, 0), cuisse_g=(22, 0, 4), tibia_g=(44, 0, 0), pied_g=(24, 0, 0))
    H["recueil"] = pose(_y=-9, bassin=(16, 0, 0), torse=(34, 0, 0), tete=(22, 0, 0), deux_bras=(-58, 0, -14), deux_avant=(-98, 0, -26), deux_cuisse=(-52, 0, 12), deux_tibia=(66, 0, 0), deux_pied=(-28, 0, 0))
    H["eclate"] = pose(_y=1.5, bassin=(-4, 0, 0), torse=(-20, 0, 0), tete=(-26, 0, 0), deux_bras=(-14, 0, 74), deux_avant=(-26, 0, 14), deux_cuisse=(-6, 0, 12), deux_tibia=(10, 0, 0))
    H["plane"] = pose(bassin=(-4, 0, 0), torse=(-6, 0, 0), tete=(18, 0, 0), deux_bras=(4, 0, 30), deux_avant=(-26, 0, 0), cuisse_d=(-34, 0, -4), tibia_d=(62, 0, 0), pied_d=(26, 0, 0), cuisse_g=(-4, 0, 4), tibia_g=(18, 0, 0), pied_g=(30, 0, 0))
    H["pose_sol"] = pose(_y=-15, bassin=(16, 0, 0), torse=(26, 0, 0), tete=(-24, 0, 0), bras_d=(-46, 0, -4), avant_d=(-8, 0, 0), bras_g=(34, 0, 34), avant_g=(-20, 0, 0), cuisse_d=(-34, 0, -10), tibia_d=(104, 0, 0), pied_d=(20, 0, 0), cuisse_g=(-76, 0, 10), tibia_g=(78, 0, 0), pied_g=(-18, 0, 0))
    H["genou"] = pose(_y=-24, bassin=(6, 0, 0), torse=(26, 0, 0), tete=(26, 0, 0), bras_d=(-24, 0, -6), avant_d=(-22, 0, 0), bras_g=(-58, 0, 6), avant_g=(-40, 0, 0), cuisse_d=(-2, 0, -6), tibia_d=(84, 0, 0), pied_d=(50, 0, 0), cuisse_g=(-88, 0, 8), tibia_g=(82, 0, 0), pied_g=(0, 0, 0))
    # ---------------- l'hybride
    Y = dict(debout=pose(**AH, **PAUME, deux_bras=(2, 0, 10), deux_avant=(-44, 0, 6), ar_cuisse_d=(-14, 0, 0), ar_tibia_d=(4, 0, 0), ar_pied_d=(10, 0, 0)))
    Y["naissance"] = pose(deux_aile_a=(0, -34, 52), deux_aile_b=(0, -20, -60), corps=(8, 0, 0), _y=-2, torse=(24, 0, 0), tete=(20, 0, 0), deux_bras=(-58, 0, -14), deux_avant=(-92, 0, -26), deux_av_cuisse=(-34, 0, 4), deux_av_tibia=(52, 0, 0), deux_av_pied=(-20, 0, 0), deux_ar_cuisse=(-20, 0, 4), deux_ar_tibia=(24, 0, 0), deux_ar_pied=(-10, 0, 0))
    Y["cabre"] = pose(deux_aile_a=(0, 0, 44), deux_aile_b=(0, 0, 10), corps=(-36, 0, 0), _y=12.4, bassin=(14, 0, 0), torse=(6, 0, 0), tete=(10, 0, 0), deux_bras=(-24, 0, 56), deux_avant=(-54, 0, 6), av_cuisse_g=(-52, 0, 4), av_tibia_g=(84, 0, 0), av_pied_g=(20, 0, 0), av_cuisse_d=(-30, 0, -4), av_tibia_d=(96, 0, 0), av_pied_d=(20, 0, 0), deux_ar_cuisse=(32, 0, 3), deux_ar_tibia=(4, 0, 0), queue_a=(26, 0, 0), queue_b=(10, 0, 0))
    Y["abat"] = pose(deux_aile_a=(0, 14, 6), deux_aile_b=(0, 0, -14), corps=(9, 0, 0), _y=-3.4, bassin=(8, 0, 0), torse=(24, 0, 0), tete=(-24, 0, 0), deux_bras=(-34, 0, 24), deux_avant=(-26, 0, 0), deux_av_cuisse=(-34, 0, 5), deux_av_tibia=(60, 0, 0), deux_av_pied=(-32, 0, 0), deux_ar_cuisse=(-12, 0, 0), deux_ar_tibia=(4, 0, 0), queue_a=(-14, 0, 0))
    Y["ailes_haut"] = pose(deux_aile_a=(0, -26, 58), deux_aile_b=(0, -14, 18), torse=(-12, 0, 0), tete=(4, 0, 0), deux_bras=(26, 0, 34), deux_avant=(-54, 0, 0), deux_av_cuisse=(6, 0, 3), deux_ar_cuisse=(6, 0, 0))
    Y["ailes_bas"] = pose(deux_aile_a=(0, 58, 0), deux_aile_b=(0, 36, -14), _y=-1.6, corps=(5, 0, 0), torse=(22, 0, 0), tete=(-20, 0, 0), deux_bras=(-70, 0, 26), deux_avant=(-14, 0, 0), deux_av_cuisse=(-10, 0, 3), deux_av_tibia=(8, 0, 0), deux_ar_cuisse=(-8, 0, 0))
    Y["trait_a"] = pose(**AH, bassin=(0, -14, 0), torse=(-10, -24, 0), tete=(4, 36, 0), bras_d=(-146, 0, -26), avant_d=(-52, 0, 0), bras_g=(-72, 0, 8), avant_g=(-8, 0, 0)); Y["trait_b"] = pose(**AH, bassin=(4, 12, 0), torse=(16, 26, 0), tete=(-12, -34, 0), bras_d=(-78, 0, 4), avant_d=(-6, 0, 0), bras_g=(30, 0, 24), avant_g=(-60, 0, 0)); Y["trait_c"], Y["trait_d"] = miroir(Y["trait_a"]), miroir(Y["trait_b"])
    Y["ruee"] = pose(deux_aile_a=(0, -50, 34), deux_aile_b=(0, -16, -20), bassin=(14, 0, 0), torse=(26, 0, 0), tete=(-34, 0, 0), bras_d=(-80, 0, 2), avant_d=(-20, 0, 0), bras_g=(30, 0, 20), avant_g=(-70, 0, 0))
    Y["recueil"] = pose(deux_aile_a=(0, 40, 26), deux_aile_b=(0, 60, -30), corps=(6, 0, 0), _y=-1.4, bassin=(10, 0, 0), torse=(34, 0, 0), tete=(26, 0, 0), deux_bras=(-58, 0, -14), deux_avant=(-98, 0, -26), deux_av_cuisse=(-28, 0, 4), deux_av_tibia=(46, 0, 0), deux_av_pied=(-18, 0, 0), deux_ar_cuisse=(-18, 0, 4), deux_ar_tibia=(22, 0, 0), deux_ar_pied=(-8, 0, 0))
    Y["genou"] = pose(deux_aile_a=(0, -10, -26), deux_aile_b=(0, 0, -24), corps=(24, 0, 0), _y=-18, bassin=(0, 0, 0), torse=(26, 0, 0), tete=(28, 0, 0), deux_bras=(-30, 0, 10), deux_avant=(-26, 0, 0), av_cuisse_g=(-68, 0, 6), av_tibia_g=(112, 0, 0), av_pied_g=(24, 0, 0), av_cuisse_d=(-54, 0, -6), av_tibia_d=(116, 0, 0), av_pied_d=(30, 0, 0), deux_ar_cuisse=(-42, 0, 4), deux_ar_tibia=(74, 0, 0), deux_ar_pied=(-50, 0, 0))
    # ---------------- le pegase
    C = dict(debout=pose(ar_cuisse_d=(-6, 0, 0), av_cuisse_d=(5, 0, 0)))
    C["naissance"] = pose(deux_aile_a=(0, -40, 50), deux_aile_b=(0, -30, -50), corps=(4, 0, 0), _y=-3.2, cou=(34, 0, 0), tete=(26, 0, 0), deux_av_cuisse=(-40, 0, 4), deux_av_tibia=(76, 0, 0), deux_av_pied=(-34, 0, 0), deux_ar_cuisse=(-34, 0, 4), deux_ar_tibia=(66, 0, 0), deux_ar_pied=(-28, 0, 0))
    C["cabre"] = pose(deux_aile_a=(0, 0, 34), deux_aile_b=(0, 0, 16), corps=(-40, 0, 0), _y=19.6, cou=(16, 0, 0), tete=(16, 0, 0), av_cuisse_g=(-56, 0, 4), av_tibia_g=(80, 0, 0), av_pied_g=(20, 0, 0), av_cuisse_d=(-28, 0, -4), av_tibia_d=(92, 0, 0), av_pied_d=(20, 0, 0), deux_ar_cuisse=(38, 0, 3), queue_a=(30, 0, 0), queue_b=(12, 0, 0))
    C["vol"] = pose(corps=(-6, 0, 0), cou=(4, 0, 0), av_cuisse_g=(-52, 0, 0), av_tibia_g=(84, 0, 0), av_pied_g=(16, 0, 0), av_cuisse_d=(-26, 0, 0), av_tibia_d=(70, 0, 0), av_pied_d=(16, 0, 0), deux_ar_cuisse=(28, 0, 0), deux_ar_tibia=(26, 0, 0), deux_ar_pied=(20, 0, 0))
    C["guette"] = pose(corps=(-26, 0, 0), cou=(30, 0, 0), tete=(26, 0, 0), deux_aile_a=(0, -10, 46), deux_aile_b=(0, 0, 22), deux_av_cuisse=(-62, 0, 0), deux_av_tibia=(104, 0, 0), deux_av_pied=(20, 0, 0), deux_ar_cuisse=(10, 0, 0), deux_ar_tibia=(34, 0, 0), deux_ar_pied=(16, 0, 0))
    C["pique"] = pose(corps=(38, 0, 0), cou=(6, 0, 0), tete=(-18, 0, 0), deux_aile_a=(0, -46, 30), deux_aile_b=(0, -24, -26), av_cuisse_g=(-96, 0, 0), av_tibia_g=(30, 0, 0), av_cuisse_d=(-84, 0, 0), av_tibia_d=(52, 0, 0), deux_ar_cuisse=(44, 0, 0), deux_ar_tibia=(18, 0, 0), deux_ar_pied=(26, 0, 0), queue_a=(-30, 0, 0), queue_b=(-14, 0, 0), crin_ha=(-20, 0, 0), crin_ba=(-20, 0, 0))
    C["ailes_haut"] = pose(corps=(-16, 0, 0), _y=9.4, cou=(6, 0, 0), deux_aile_a=(0, -24, 52), deux_aile_b=(0, -14, 26), deux_av_cuisse=(-20, 0, 2), deux_av_tibia=(52, 0, 0), deux_ar_cuisse=(16, 0, 2)); C["ailes_bas"] = pose(corps=(6, 0, 0), _y=2.6, cou=(12, 0, 0), tete=(-12, 0, 0), deux_aile_a=(0, 52, -16), deux_aile_b=(0, 34, -18), deux_av_cuisse=(-12, 0, 3), deux_ar_cuisse=(-6, 0, 2))
    C["couche"] = pose(_y=-21, corps=(2, 0, 0), cou=(36, 0, 0), tete=(18, 0, 0), deux_aile_a=(0, -16, -14), deux_aile_b=(0, -6, -20), deux_av_cuisse=(-72, 0, 6), deux_av_tibia=(150, 0, 0), deux_av_pied=(26, 0, 0), deux_ar_cuisse=(-66, 0, 8), deux_ar_tibia=(142, 0, 0), deux_ar_pied=(-20, 0, 0), queue_a=(16, 0, 0))
    C["meurt"] = pose(_y=-19, corps=(0, 0, 78), cou=(20, 0, 14), tete=(10, 0, 0), aile_a_g=(0, -20, -10), aile_b_g=(0, 0, -20), aile_a_d=(0, 20, -60), aile_b_d=(0, 0, 10), deux_av_cuisse=(-40, 0, 4), deux_av_tibia=(50, 0, 0), deux_ar_cuisse=(-20, 0, 4), deux_ar_tibia=(40, 0, 0))
    return {"ph_": H, "py_": Y, "pc_": C, "pe_": {}}
POSES = poses()
# les gestes : (tick, pose) ; les durees sont celles de HommePegase.java
GESTES = {"ph_": {"arrive": [(0, "plane"), (44, "plane"), (50, "pose_sol"), (66, "pose_sol"), (84, "garde")], "poings": [(0, "garde"), (6, "arme_d"), (9, "arme_d"), (12, "poing_d"), (15, "poing_d"), (20, "arme_g"), (22, "arme_g"), (25, "poing_g"), (28, "poing_g"), (34, "pied_a"), (37, "pied_a"), (41, "pied_b"), (45, "pied_b"), (54, "garde")],
        "traits": [(0, "garde"), (8, "trait_a"), (11, "trait_a"), (14, "trait_b"), (18, "trait_c"), (21, "trait_c"), (24, "trait_d"), (28, "trait_a"), (31, "trait_a"), (34, "trait_b"), (38, "trait_b"), (48, "garde")], "foulee": [(0, "garde"), (9, "foulee"), (30, "foulee"), (40, "garde")], "change": [(0, "garde"), (14, "recueil"), (40, "recueil"), (46, "eclate"), (60, "eclate")], "lasse": [(0, "garde"), (10, "genou"), (56, "genou"), (70, "garde")]},
    "py_": {"nait": [(0, "naissance"), (10, "naissance"), (20, "cabre"), (34, "cabre"), (44, "debout")], "ruade": [(0, "debout"), (14, "cabre"), (24, "cabre"), (29, "abat"), (42, "abat"), (54, "debout")], "plumes": [(0, "debout"), (12, "ailes_haut"), (18, "ailes_haut"), (22, "ailes_bas"), (30, "ailes_haut"), (34, "ailes_haut"), (38, "ailes_bas"), (46, "ailes_bas"), (58, "debout")],
        "traits": [(0, "debout"), (8, "trait_a"), (11, "trait_a"), (14, "trait_b"), (18, "trait_c"), (21, "trait_c"), (24, "trait_d"), (28, "trait_a"), (31, "trait_a"), (34, "trait_b"), (38, "trait_b"), (48, "debout")], "ruee": [(0, "debout"), (12, "ruee"), (56, "ruee"), (68, "debout")], "change": [(0, "debout"), (14, "recueil"), (40, "recueil"), (46, "cabre"), (60, "cabre")], "lasse": [(0, "debout"), (12, "genou"), (66, "genou"), (82, "debout")]},
    "pc_": {"nait": [(0, "naissance"), (10, "naissance"), (22, "cabre"), (36, "cabre"), (48, "debout")], "pique": [(0, "vol"), (14, "guette"), (26, "guette"), (31, "pique"), (60, "pique")], "souffle": [(0, "debout"), (14, "ailes_haut"), (20, "ailes_haut"), (25, "ailes_bas"), (32, "ailes_haut"), (36, "ailes_haut"), (41, "ailes_bas"), (48, "ailes_haut"), (52, "ailes_haut"), (57, "ailes_bas"), (64, "ailes_bas"), (76, "debout")],
        "ruade": [(0, "debout"), (14, "cabre"), (26, "cabre"), (31, "debout"), (46, "debout")], "lasse": [(0, "debout"), (10, "couche"), (70, "couche"), (88, "debout")], "mort": [(0, "debout"), (20, "cabre"), (34, "cabre"), (56, "meurt"), (120, "meurt")]}}
# ------------------------------------------------------------------ cuisson, assemblage
PE = Corps("pe_")
@PE.os("lame", None, 0, 0, 0)
def lame_plume(b):
    """Ce qu'il laisse : une de ses grandes plumes, montee en sabre ; y vers la pointe, la poignee sous 0."""
    with repere(b, (0, 6, 0), rot(0, 0, 90)): plume(b, (0, 0), 0, 46, 6.4, 0, 1., 1.0); plume(b, (1, 1.4), 4, 34, 3.6, .7, .8, .7); [couverture(b, (0, .3), 0, 22, 4.4, s*.95, .9) for s in (1, -1)]
    piece8(b, b8(-4.4, 4.4, 4.0, 7.0, -1.5, 1.5), OSA, .5); piece8(b, b8(-1.5, 1.5, 3.0, 8.4, -2.0, 2.0), BA, .4)
    for s in (-1, 1):
        P = np.zeros((2, 2, 2, 3))
        for x, (y0, y1, X) in enumerate(((3.8, 7.2, 4.0), (7.4, 10.0, 9.4))):
            for z, h in enumerate((-1.2, 1.2)): P[x, 0, z], P[x, 1, z] = (s*X, y0, h*(1-.3*x)), (s*X, y1, h*(1-.3*x))
        piece8(b, P if s > 0 else P[::-1], OSA, .4)
    fut(b, [(-9, -1.1, 1.1, -1.1, 1.1, .5), (4, -1.2, 1.2, -1.2, 1.2, .5)], NU); [bague(b, y, y+1.1, -1.35, 1.35, -1.35, 1.35, .6, RU, .25, RU) for y in (-7.6, -4.6, -1.6, 1.4)]; piece8(b, b8(-1.7, 1.7, -11.6, -8.6, -1.7, 1.7), BA, .6)
    loque(b, ((0, -9.6, 1.6), (.8, -13, 3.0), (.4, -17.0, 3.2)), (1.6, 1.8), (.6, 1.8, .2), (0, 0, 1), .5); loque(b, ((0, -9.6, 1.4), (-1.2, -12.4, 2.4), (-1.8, -15.4, 2.6)), (1.6, 1.6), (1.4, .4, .1), (0, 0, 1), .5, c=.85)
@PE.os("trait", None, 0, 0, 0)
def plume_trait(b):
    """La plume qu'il lance : la pointe vers y, le bout qui brule."""
    plume(b, (0, -9), 90, 24, 4.6, 0, 1., .9); [couverture(b, (0, -9), 90, 11, 3.0, s*.7, .9) for s in (1, -1)]
FORMES = {"ph_": PH, "py_": PY, "pc_": PC, "pe_": PE}; FICHIER_P = os.path.dirname(os.path.abspath(__file__))+"/pegase.npz"
def adoucir(F, g=.62):
    """Des creux moins noirs que ceux du colosse : son armure est deja sombre."""
    r = []
    for p, uv, t, c, n, f in F: k = 1. if f & LUEUR else (.24+.76*ombre(n))[:, None]; r.append((p, uv, t, c if f & LUEUR else np.clip((c/k), 0, 1)**g*k, n, f))
    return r
def cuire_tout(seuls=None):
    T_.FICHIER_T = SC.FICHIER = FICHIER_P; D = charger() if os.path.exists(FICHIER_P) else {"_icones": {}}
    for f, C in FORMES.items():
        for n in C.OS:
            if seuls and not any((f+n).startswith(q) for q in seuls): continue
            F = adoucir(T_.cuire_(f+n), .95 if n.startswith('aile') else .74 if n == 'tete' else .62); D[f+n] = T_.visibles(F); print(f+n, len(F), len(D[f+n]), end=" | ", flush=True)
    print("\n", {f: sum(len(D.get(f+n, ())) for n in C.OS) for f, C in FORMES.items()}, "facettes"); ranger(D); return D
def charger():
    f = SC.FICHIER; SC.FICHIER = FICHIER_P; D = lire(); SC.FICHIER = f; return D
def matrices(f, p):
    R = {}
    for n, (par, o) in FORMES[f].OS.items():
        A = rot(*p.get(n, (0, 0, 0))); o = np.array(o, float)
        if par is None: R[n] = (A, o+(0, p.get("_y", 0), p.get("_z", 0)))
        else: P, t = R[par]; R[n] = (P@A, P@o+t)
    return R
def assemble(D, f, p={}, sans=()):
    R = matrices(f, p); F = []; K = np.diag((-1, 1, -1))
    for n in FORMES[f].OS:
        if n in sans or f+n not in D: continue
        A, t = R[n]; A_m = K@A@K; tm = K@t/16
        for q, uv, tx, c, nn, fl in D[f+n]:
            if not fl & HALO: F.append(((q-(.5, 0, .5))@A_m.T+tm+(.5, 0, .5), uv, tx, c, nn[0], fl))
    return F
def points():
    """D'ou s'envolent les petits cubes verts : le bout des remiges, des queues et des crinieres, dans le repere de leur os."""
    L = {"ph_": [], "py_": [], "pc_": []}
    for f, C, o, k, a in (("py_", PY, AY, KY, 42), ("pc_", PC, AC, KC, 46)):
        for i, (q, an, l, _, v) in enumerate(REMIGES):
            if v < .5: continue
            n = "aile_b" if i < 5 else "aile_a"; p = A_(*o)+rot(0, a, 0)@(k*A_(q[0]+l*np.cos(np.radians(an))*.97, q[1]+l*np.sin(np.radians(an))*.97, 0)); d = p-C.PIVOT[n+"_g"]; L[f] += [(n+"_g", *d), (n+"_d", -d[0], d[1], d[2])]
    for f, C, S_, n in (("py_", PY, QUEUE_Y, "queue_c"), ("pc_", PC, QUEUE_C, "queue_c"), ("pc_", PC, CRIN_H, "crin_hb"), ("pc_", PC, CRIN_B, "crin_bb")): L[f] += [(n, *(A_(*P[-1])-C.PIVOT[n])) for P in S_]
    return L
def objet_(D):
    """La lame-plume dans le cube d'un objet, dressee le long de y."""
    k = .031; return [(((p-(.5, 0, .5))*(-1, 1, -1)*16*k+(.5, .5-.02*18, .5)), uv, t, c, nn*(-1, 1, -1), 0) for p, uv, t, c, nn, fl in D["pe_lame"]]
def ecrire(dossier):
    """maillages/{ph,py,pc,pf}_*.bin et leurs json ; pf : les flammes, image par image, et les petits cubes ; puis l'objet et son icone."""
    from formes import Forme; from PIL import Image; D = charger(); eclaire = lambda c, nn: np.clip(c/(.24+.76*ombre(nn))[:, None], 0, 1); un = lambda n: n/np.linalg.norm(n, axis=1)[:, None]; pts = points(); total = 0
    def forme(Q, decale): f = Forme(); f.q = [((p-(.5, 0, .5) if decale else p)*((-1, 1, -1) if decale else (1, 1, 1)), uv, t, eclaire(c, un(nn)), np.broadcast_to((0., 1., 0.), (4, 3)) if fl & LUEUR else un(nn)*((-1, 1, -1) if decale else (1, 1, 1)), fl) for p, uv, t, c, nn, fl in Q]; return f
    for pre, C in FORMES.items():
        if pre == "pe_": continue
        L = []
        for n, (par, o) in C.OS.items(): f = forme(D[pre+n], True); open(f"{dossier}/{pre}{n}.bin", "wb").write(f.octets()); L.append(dict(nom=n, parent=par or "", o=[round(float(v)/16, 5) for v in o], images=list(f.textures()))); total += len(f.q)
        json.dump(dict(os=L, poses={k: {n: v if n[0] == "_" else [round(float(x), 2) for x in v] for n, v in p.items()} for k, p in POSES[pre].items()}, gestes=GESTES[pre], points=[[n, *(round(float(v)/16, 4) for v in q)] for n, *q in pts[pre]]), open(f"{dossier}/{pre[:-1]}.json", "w"), separators=(",", ":"))
    L = []; uv = np.array([(.1, .3), (.3, .3), (.3, .1), (.1, .1)]); up = np.broadcast_to((0., 1., 0.), (4, 3)); un_ = np.ones((4, 3))
    def range_(n, F): f = Forme(); f.q = [(q/16, uv, t, un_, up, LUEUR) for q, t in F]; open(f"{dossier}/pf_{n}.bin", "wb").write(f.octets()); L.append(dict(nom=n, parent="", o=[0, 0, 0], images=list(f.textures())))
    for n, g in FLAMMES.items(): [range_(f"{n}_{i}", F) for i, F in enumerate(g())]
    P = b8(-.5, .5, -.5, .5, -.5, .5); cube = [[P[tuple(s if a == ax else u if a == (ax+1) % 3 else v for a in range(3))] for u, v in (((0, 0), (1, 0), (1, 1), (0, 1)) if s else ((0, 1), (1, 1), (1, 0), (0, 0)))] for ax in range(3) for s in (0, 1)]
    for v in range(7): range_(f"cube_{v}", [(np.array(q), VE[max(0, min(6, v+(1 if i == 3 else -1 if i == 2 else 0)))]) for i, q in enumerate(cube)])
    f = forme([(np.stack([p[:, 2], p[:, 0], p[:, 1]], 1), uv_, t, c, np.stack([nn[:, 2], nn[:, 0], nn[:, 1]], 1), fl) for p, uv_, t, c, nn, fl in [((p-(.5, 0, .5))*(-1, 1, -1), a, t, c, nn*(-1, 1, -1), fl) for p, a, t, c, nn, fl in D["pe_trait"]]], False); open(f"{dossier}/pf_plume.bin", "wb").write(f.octets()); L.append(dict(nom="plume", parent="", o=[0, 0, 0], images=list(f.textures())))
    json.dump(dict(os=L, poses={}, gestes={}), open(f"{dossier}/pf.json", "w"), separators=(",", ":"))
    Q = objet_(D); f = forme(Q, False); open(f"{dossier}/lame_pegase.bin", "wb").write(f.octets()); json.dump(dict(images=list(f.textures())), open(f"{dossier}/lame_pegase.json", "w"))
    if os.path.exists("/tmp/ile/vege.so"):
        from voir import vue; from PIL import ImageFilter; a = np.radians(-45); T = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]); V = [((p-.5)@T.T+.5, uv, t, np.clip(c*1.15, 0, 1), (n@T.T)[0], fl) for (p, uv, t, c, n, _), fl in zip(Q, [q[5] for q in D["pe_lame"]])]; P = np.concatenate([p for p, *_ in V]); m = (P.min(0)+P.max(0))/2
        g = Image.fromarray(vue("t", 180, 0, W=30, dist=6, fov=np.degrees(2*np.arctan((P.max(0)-P.min(0))[:2].max()/2*1.04/6)), cible=tuple(m), alpha=True, D={"t": V})); im = Image.new("RGBA", (32, 32)); im.paste(g, (1, 1)); al = im.getchannel("A").point(lambda v: 255 if v > 110 else 0); q = al.filter(ImageFilter.MaxFilter(3)); fond = Image.new("RGBA", (32, 32)); fond.paste((22, 26, 34, 255), (0, 0), q); im.putalpha(al); fond.alpha_composite(im); fond.save("src/main/resources/assets/onepiecemod/textures/item/lame_pegase.png")
    return total
# le jeu eclaire tout : pour retrouver les ombres des dessins, les matieres sombres y sont assombries (mesure sur des photos prises en jeu)
JEU = {"pg_lattes": .60, "pg_nuit": .58, "pg_lame": .72, "pg_barre": .90, "pg_arete": .92, "pg_cheveu": .88, "pg_cheveu_a": .92, "pg_aile": .80, "pg_tete": .66, "pg_vagues": .80, "pg_botte": .62, "pg_noir": .7}
def en_jeu(n, a): a = a.astype(float); a[..., :3] *= JEU.get(n, 1.); return np.clip(a, 0, 255).astype(np.uint8)
if __name__ == "__main__": cuire_tout(sys.argv[1:] or None)
