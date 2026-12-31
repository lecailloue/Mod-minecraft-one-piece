"""Le colosse du dieu endormi : un geant de marbre veine d'or, epaulieres de samourai lacees de rouge, lauriers au front, une corde sacree a la taille, une fente turquoise dans la poitrine.
Chaque os est taille a part, dans le repere du corps debout (y : le sol a 0, le crane a 120 ; z + : le devant ; sa droite vers x -) ; l'unite vaut un seizieme de bloc. client/ColosseRenderer les assemble et les anime.
Les mesures viennent des images de reference (face, cote, dos, details). Usage : python3 tools/vege/titan.py [os ...]"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sculptures as SC
from sculptures import *
from atelier import TEX, ANIM, G, matiere, CLE
from gardien import dalles, image, laurier_, pave, cadre_, HALO
OS, PIVOT = {}, {}
def os_(nom, parent, x, y, z, fin=9.):
    def f(g):
        P = PIVOT.get(parent, (0, 0, 0)); PIVOT[nom] = (x, y, z); OS[nom] = (parent, (x-P[0], y-P[1], z-P[2]), g)
        def h(b): b.pose(None, (-x, -y, -z)); g(b)
        S["titan_"+nom] = dict(f=h, fr="", en="", fin=fin); return g
    return f
def paire(nom, parent, x, y, z, fin=9.):
    """Un membre de droite (x < 0) et son reflet : g(b, sg) dessine toujours la droite, sg = -1 pour elle, 1 pour la gauche."""
    def f(g):
        for sg, l in ((-1, "_d"), (1, "_g")):
            pa = parent+l if parent+l in PIVOT else parent; P = PIVOT.get(pa, (0, 0, 0)); n = nom+l; PIVOT[n] = (-x*sg, y, z); OS[n] = (pa, (-x*sg-P[0], y-P[1], z-P[2]), g)
            def h(b, sg=sg):
                b.pose(None, (-x, -y, -z)); g(b, sg)
                if sg > 0:
                    for q in b.q: q[0], q[1], q[3], q[4] = (q[0]*(-1, 1, 1))[::-1], q[1][::-1], q[3][::-1], q[4]*(-1, 1, 1)
            S["titan_"+n] = dict(f=h, fr="", en="", fin=fin)
        return g
    return f
# ------------------------------------------------------------------ les matieres : 32 points pour 8 unites, deux dalles de marbre sur deux par image
def net(nom, a): o = np.full((G, G, 4), 255, np.uint8); o[..., :3] = np.clip(a, 0, 255); TEX[nom] = o
def brume(r, k, m): y, x = np.mgrid[0:G, 0:G]/G*2*np.pi; return sum(np.sin(x*int(r.integers(-k, k+1))+y*int(r.integers(-k, k+1))+r.random()*6.28) for _ in range(m))/m**.5
def craquele(r, n, S_=G):
    """Des fissures en reseau : la distance entre les deux germes les plus proches ; l'image se raccorde."""
    y, x = np.mgrid[0:S_, 0:S_]+.5; p = []; e = S_/np.sqrt(n)*.62   # des germes espaces : pas de taches, rien que des fils
    while len(p) < n:
        q = r.random(2)*S_; e *= .995
        if all(np.hypot((q[0]-a+S_/2) % S_-S_/2, (q[1]-c+S_/2) % S_-S_/2) > e for a, c in p): p.append(q)
    p = np.array(p); d = np.sort(np.stack([np.hypot((x-a+S_/2) % S_-S_/2, (y-c+S_/2) % S_-S_/2) for a, c in p], -1), -1); i = np.stack([np.hypot((x-a+S_/2) % S_-S_/2, (y-c+S_/2) % S_-S_/2) for a, c in p], -1).argmin(-1); return d[..., 1]-d[..., 0], i
MB_, VE_, JO_ = np.array((226, 208, 192.)), np.array((192, 118, 56.)), np.array((136, 94, 62.))
def marbre_(nom, base=MB_, joints=16, ve=.80, germes=13, jo=.62, ton=.035, vk=VE_):
    r = rg(nom); a = np.array(base)*(1+.022*brume(r, 2, 5))[..., None]
    if joints: t = r.uniform(1-ton, 1+ton, (G//joints, G//joints)); a *= np.kron(t, np.ones((joints, joints)))[..., None]
    d, _ = craquele(r, germes); m = np.clip(1.15-d/1.1, 0, 1)*np.clip(.55+.75*brume(r, 3, 6), 0, 1)*ve; a = a*(1-m[..., None])+vk*m[..., None]
    d, _ = craquele(r, germes*2); m = np.clip(.9-d, 0, 1)*np.clip(.1+.7*brume(r, 3, 6), 0, 1)*ve*.6; a = a*(1-m[..., None])+vk*m[..., None]
    if joints:
        k = np.arange(G) % joints
        for q, f in ((0, 1.), (1, -.35)):
            for ax in (0, 1):
                w = (k == q)[:, None] if ax == 0 else (k == q)[None, :]; w = np.broadcast_to(w, (G, G)); e = jo*(1+.25*brume(r, 3, 4)) if f > 0 else 0
                if f > 0: e = np.clip(e, .35, 1)*w; a = a*(1-e[..., None])+JO_*e[..., None]
                else: a[w] *= 1.03
    net(nom, a*(1+.018*(2*r.random((G, G, 1))-1)))
MAR = [f"co_marbre_{i}" for i in range(5)]; [marbre_(n) for n in MAR]
LIS = ["co_lisse_0", "co_lisse_1"]; [marbre_(n, (222, 204, 188), 0, .42, 7) for n in LIS]; ARE, FON, PET, SAR, FEN = "co_arete", "co_fond", "co_petit", "co_sarcelle", "co_fente"
marbre_(ARE, (240, 226, 212), 0, .30, 6); marbre_("co_papier", (243, 232, 219), 0, .45, 6); marbre_(FON, (92, 84, 77), 16, .25, 9, .9, .12, np.array((66, 56, 48.))); marbre_(PET, (176, 158, 143), 8, .30, 12, .75, .10)
def roches(nom, tons, joint, n, l=1.4, grain=.05, eclat=None):
    r = rg(nom); d, i = craquele(r, n); T_ = np.array([tons[int(r.integers(len(tons)))] for _ in range(n)], float)*r.uniform(.9, 1.1, (n, 1)); a = T_[i]; m = np.clip(l-d, 0, 1)[..., None]; a = a*(1-m)+np.array(joint, float)*m
    if eclat: q = (d > l+2)[..., None]*np.clip(brume(r, 3, 5), 0, 1)[..., None]*.5; a = a*(1-q)+np.array(eclat, float)*q
    net(nom, a*(1+grain*(2*r.random((G, G, 1))-1)))
roches(SAR, [(30, 104, 110), (38, 128, 132), (26, 82, 92), (52, 96, 100)], (20, 46, 54), 16); roches(FEN, [(38, 206, 202), (24, 170, 176), (60, 226, 218)], (190, 255, 250), 12, 1.6, .03)
ROU, RIB, BRI, PAT, PAA, RIV, COR, ORL, ORC, ORF, MOU, ARD = "co_rouge", "co_ribambelle", "co_brique", "co_patine", "co_patine_a", "co_rivet", "co_corde", "co_or", "co_or_c", "co_or_f", "co_mousse", "co_ardoise"
marbre_(ROU, (176, 76, 62), 0, .55, 9, vk=np.array((124, 48, 42.))); roches(BRI, [(176, 82, 66), (160, 70, 58), (190, 98, 80), (140, 116, 104)], (92, 62, 54), 14, 1.3)
marbre_(PAT, (56, 98, 96), 0, .75, 10, vk=np.array((30, 58, 66.))); a_ = TEX[PAT][..., :3].astype(float); r_ = rg("eclats d'or"); m_ = np.clip(brume(r_, 4, 7)-1.15, 0, .7)[..., None]; net(PAT, a_*(1-m_)+np.array((186, 152, 70))*m_)
marbre_(PAA, (158, 140, 78), 0, .4, 9, vk=np.array((70, 104, 92.))); marbre_(RIV, (226, 172, 72), 0, .3, 6, vk=np.array((160, 104, 40.))); marbre_(ORL, (212, 156, 62), 0, .3, 7, vk=np.array((170, 112, 40.))); marbre_(ORC, (240, 196, 106), 0, .1, 5); marbre_(ORF, (146, 94, 34), 0, .1, 5)
marbre_(ARD, (52, 74, 88), 0, .8, 9, vk=np.array((84, 108, 118.))); roches(MOU, [(126, 146, 34), (104, 126, 28), (150, 166, 50), (88, 108, 26)], (62, 78, 20), 26, 1.0, .08)
def ribambelle():
    r = rg(RIB); x = np.arange(G); k = np.array((.62, .86, 1.0, 1.08, 1.04, .94, .80, .58))[x % 8]; a = np.array((186, 82, 70.))*k[None, :, None]*np.ones((G, 1, 1)); d, _ = craquele(r, 12); m = np.clip(1-d, 0, 1)[..., None]*.35; net(RIB, (a*(1-m)+np.array((110, 42, 38.))*m)*(1+.05*(2*r.random((G, G, 1))-1)))
def cordage():
    """Le brin de la corde : des torons en biais."""
    r = rg(COR); y, x = np.mgrid[0:G, 0:G]; q = ((x*.5+y) % 8)/8; k = .72+.36*np.sin(np.pi*q)**.8; f = 1+.05*np.sin((x-y*.5)*np.pi/2); net(COR, np.array((198, 168, 132.))*(k*f)[..., None]*(1+.05*(2*r.random((G, G, 1))-1)))
ribambelle(); cordage()
SK = 8; HD = {}   # les motifs sont dessines huit fois plus grands ; le jeu recoit 64 points, l'atelier 32
def bruit64(r, k, m): y, x = np.mgrid[0:64, 0:64]/64*2*np.pi; return sum(np.sin(x*int(r.integers(-k, k+1))+y*int(r.integers(-k, k+1))+r.random()*6.28) for _ in range(m))/m**.5
def net64(nom, a): o = np.full((64, 64, 4), 255, np.uint8); o[..., :3] = np.clip(a, 0, 255); HD[nom] = o; TEX[nom] = np.dstack([np.clip(a, 0, 255).reshape(32, 2, 32, 2, 3).mean((1, 3)), np.full((32, 32), 255)]).astype(np.uint8)
def relief(nom, m, fond=(88, 88, 90), dessus=(214, 194, 170)):
    """Un motif taille : m, la part de relief (0..1), en 256 points ; la lumiere vient d'en haut."""
    r = rg(nom); q = m.reshape(64, 4, 64, 4).mean((1, 3)); f = np.array(fond, float)*(1+.08*bruit64(r, 4, 6))[..., None]; t = np.array(dessus, float)*(1+.04*bruit64(r, 4, 6))[..., None]; d, _ = craquele(r, 16, 64); v = (np.clip(1.2-d, 0, 1)*np.clip(.2+bruit64(r, 4, 5), 0, 1)*.6)[..., None]; t = t*(1-v)+VE_*v
    om = np.clip(np.roll(q, 1, 0)-q, 0, 1)[..., None]*.7+np.clip(np.roll(q, 2, 0)-q, 0, 1)[..., None]*.4; lu = np.clip(q-np.roll(q, 1, 0), 0, 1)[..., None]; so = np.clip(q-np.roll(q, -1, 0), 0, 1)[..., None]; a = f*(1-q[..., None])*(1-.45*np.clip(om, 0, 1))+t*q[..., None]*(1+.12*lu)*(1-.16*so); net64(nom, a*(1+.02*(2*r.random((64, 64, 1))-1)))
def motifs():
    N = G*SK; y, x = (np.mgrid[0:N, 0:N]+.5)/SK
    g = np.array([[c == "#" for c in l.ljust(8, ".")] for l in CLE]); m = np.zeros((N, N)); iy, ix = ((y % 16-1)/2).astype(int), ((x % 16)/2).astype(int); ok = (y % 16 >= 1) & (y % 16 < 15); m[ok] = g[np.clip(iy, 0, 6), ix][ok]; relief("co_cle", m)
    m = np.zeros((N, N))   # les vagues en ecailles : chaque rang recouvre celui d'au-dessus
    for j in range(-1, 6):
        for i in range(-1, 6): d = np.hypot(x-(i*16+8*(j % 2)), (y-(j*8+8))*1.0); k = (d < 9.2) & (y < j*8+8.01); m[k] = ((d > 6.7) | (d > 3.5) & (d < 5.7) | (d < 2.3))[k]
    relief("co_vagues", m)
    m = np.zeros((N, N)); seg = lambda a, c: np.hypot(x-(a[0]+(c[0]-a[0])*(t := np.clip(((x-a[0])*(c[0]-a[0])+(y-a[1])*(c[1]-a[1]))/((c[0]-a[0])**2+(c[1]-a[1])**2), 0, 1))), y-(a[1]+(c[1]-a[1])*t))-.10-.44*np.sin(np.pi*t)   # la feuille de chanvre : des etoiles aux branches en fuseau
    for j in range(-1, 3):
        for i in range(-1, 3):
            for dx, dy in ((0, 0), (8, 16)):
                A = (i*16+dx, j*32+dy)
                for B in ((A[0]+16, A[1]), (A[0]+8, A[1]+16), (A[0]-8, A[1]+16)): m[seg(A, B) < 0] = 1
                for T in (((A[0]+16, A[1]), (A[0]+8, A[1]+16)), ((A[0]+8, A[1]+16), (A[0]-8, A[1]+16))):
                    C = ((A[0]+T[0][0]+T[1][0])/3, (A[1]+T[0][1]+T[1][1])/3)
                    for B in (A, *T): m[seg(C, B) < 0] = 1
    relief("co_etoiles", m)
    m = np.zeros((N, N)); e_ = .55   # une grande etoile, pour le tablier
    for A in ((16, 16), (0, 0), (32, 0), (0, 32), (32, 32)):
        s6 = [(A[0]+32, A[1]), (A[0]+16, A[1]+16), (A[0]-16, A[1]+16), (A[0]-32, A[1]), (A[0]-16, A[1]-16), (A[0]+16, A[1]-16)]
        for i in range(6):
            T, U = s6[i], s6[(i+1) % 6]; C = ((A[0]+T[0]+U[0])/3, (A[1]+T[1]+U[1])/3)
            for B in (T, C): t = np.clip(((x-A[0])*(B[0]-A[0])+(y-A[1])*(B[1]-A[1]))/((B[0]-A[0])**2+(B[1]-A[1])**2), 0, 1); m[np.hypot(x-A[0]-(B[0]-A[0])*t, y-A[1]-(B[1]-A[1])*t) < .30+1.05*np.sin(np.pi*t)] = 1
    relief("co_etoile_g", m)
    # la barbe : un carre grave au bout de chaque meche ; la spirale des meches du bord
    base = lambda n: np.kron(TEX[LIS[0]][..., :3], np.ones((2, 2, 1)))*(1+.015*bruit64(rg(n), 2, 4))[..., None]
    def grave(nom, g):
        q = g.reshape(64, 4, 64, 4).mean((1, 3))[..., None]; a = base(nom); bas = np.clip(np.roll(q, 1, 0)-q, 0, 1); a = a*(1-.50*q)*(1+.12*bas); net64(nom, a)
    c = np.maximum(abs(x-16), abs(y-16)); trait = lambda a, l: (abs(c-a) < l)
    grave("co_sceau_a", (trait(8, 1.3) & ~((abs(x-16) < 3) & (y < 12)) | (abs(x-16) < 1.0) & (y < 6.5)).astype(float)); grave("co_sceau_b", trait(7.5, 1.3).astype(float))
    grave("co_sceau_c", ((abs(y-24) < 1.3) & (x > 8) & (x < 25) | (abs(x-9) < 1.3) & (y > 9) & (y < 25) | (abs(y-10) < 1.3) & (x > 8) & (x < 20) | (abs(x-19) < 1.3) & (y > 9) & (y < 18) | (abs(y-17) < 1.3) & (x > 14) & (x < 20)).astype(float))
    m = np.zeros((N, N)); m[(abs(x-16) < 11) & (abs(y-16) < 11) & ~((abs(x-16) < 7) & (abs(y-16) < 7)) & ~((abs(x-16) < 3.5) & (y > 16))] = 1; m[(abs(x-16) < 2) & (y < 21) & (y > 5)] = 1; relief("co_cartouche", m, (70, 78, 84), (214, 196, 172))
def torsade_():
    """La corde vue de loin : quatre torons en biais, un creux sombre entre deux, des fibres."""
    r = rg("co_torsade"); y, x = (np.mgrid[0:64, 0:64]+.5)/64; q = (x*2+y*2) % 1; k = .44+.66*np.sin(np.pi*q)**.55; f = 1+.10*np.sin(2*np.pi*(x*8-y*6)); net64("co_torsade", np.array((198, 168, 132.))*(k*f)[..., None]*(1+.05*(2*r.random((64, 64, 1))-1)))
torsade_(); motifs(); marbre_("co_eclat", (52, 226, 218), 0, .8, 7, vk=np.array((170, 255, 248.)))
y_, x_ = (np.mgrid[0:G, 0:G]+.5)/G; e_ = np.clip(1.25-np.hypot((x_-.45)/.55, (y_-.45)/.62), 0, 1)[..., None]; net("co_oeil", np.array((8, 128, 140.))*(1-e_)+np.array((64, 236, 226.))*e_)
# ------------------------------------------------------------------ les outils
RT = rg("taille")
def coupe_(b, q, mat, tile=3.1, c=1.):
    """Une face couverte de dalles entieres : le joint tombe toujours sur l'arete, quelle que soit la taille."""
    q = np.asarray(q, float); L = lambda i, j: np.linalg.norm(q[j]-q[i]); nu, nv = max(1, round((L(0, 1)+L(3, 2))/2/tile)), max(1, round((L(1, 2)+L(0, 3))/2/tile)); B = lambda u, v: (q[0]*(1-u)+q[1]*u)*(1-v)+(q[3]*(1-u)+q[2]*u)*v; R = b.R
    for a in range(0, nu, 2):
        for d in range(0, nv, 2):
            e, f = min(nu, a+2), min(nv, d+2); u0, v0 = (0, 0) if 1 else (0, 0); u0 = 0 if e-a == 2 else .5*int(R.integers(2)); v0 = 0 if f-d == 2 else .5*int(R.integers(2)); u1, v1 = u0+(e-a)/2, v0+(f-d)/2; m = mat if isinstance(mat, str) else mat[int(R.integers(len(mat)))]
            b.face([B(a/nu, d/nv), B(e/nu, d/nv), B(e/nu, f/nv), B(a/nu, f/nv)], m, c, uv=[(u0, v1), (u1, v1), (u1, v0), (u0, v0)])
def tailler(b, P, mat=None, bis=.34, tile=3.1, c=1., arete=ARE, sans="", mats={}, clair=1.):
    """Une pierre a huit coins quelconques, P[x][y][z] : ses faces en dalles, ses aretes cassees et plus claires. sans : les faces qu'on ne verra jamais (« -y +z »)."""
    P = np.asarray(P, float); mat = mat or MAR; I = np.zeros((2, 2, 2, 3, 3))   # le coin (x, y, z) rentre sur la face d'axe ax
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1):
                k = (x, y, z)
                for ax in range(3):
                    p = P[k].copy()
                    for o in range(3):
                        if o != ax: j = list(k); j[o] ^= 1; d = P[tuple(j)]-P[k]; l = np.linalg.norm(d); p += d/max(l, 1e-6)*min(bis, l*.42)
                    I[k][ax] = p
    ctr = P.mean((0, 1, 2)); C = lambda ax, s, u, v: tuple(s if a == ax else u if a == (ax+1) % 3 else v for a in range(3)); caches = sans.split()
    dehors = lambda q: q if np.cross(np.subtract(q[2], q[0]), np.subtract(q[3], q[1]))@(np.mean(q, 0)-ctr) > 0 else q[::-1]
    nom = lambda ax, s: "-+"[s]+"xyz"[ax]
    for ax in range(3):
        for s in (0, 1):
            if nom(ax, s) in caches: continue
            q = [I[C(ax, s, u, v)][ax] for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]; q = q if s else [q[1], q[0], q[3], q[2]]
            # u a l'horizontale, v vers le haut, tant que la face est debout
            if ax == 0: q = [q[1], q[2], q[3], q[0]] if s else [q[3], q[0], q[1], q[2]]
            m = mats.get(nom(ax, s), mat)
            if isinstance(m, tuple): b.face(q, m[0], c, uv=m[1] if len(m) > 1 else [(0, 1), (1, 1), (1, 0), (0, 0)])
            else: coupe_(b, q, m, tile, c)
    if bis <= 0: return
    for ax in range(3):
        i, j = (ax+1) % 3, (ax+2) % 3
        for si in (0, 1):
            for sj in (0, 1):
                if nom(i, si) in caches or nom(j, sj) in caches: continue
                k0, k1 = [0]*3, [0]*3; k0[ax], k1[ax] = 0, 1; k0[i] = k1[i] = si; k0[j] = k1[j] = sj; k0, k1 = tuple(k0), tuple(k1); b.face(dehors([I[k0][i], I[k1][i], I[k1][j], I[k0][j]]), arete, c*clair)
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1):
                if any(nom(a, s) in caches for a, s in ((0, x), (1, y), (2, z))): continue
                t = I[x, y, z]; q = [t[0], t[1], t[2], t[2]]; n = np.cross(t[1]-t[0], t[2]-t[0]); b.face(q if n@(t.mean(0)-ctr) > 0 else [t[1], t[0], t[2], t[2]], arete, c*clair)
def boite8(x0, x1, y0, y1, z0, z1): return np.array([[[(x, y, z) for z in (z0, z1)] for y in (y0, y1)] for x in (x0, x1)], float)
def pv(b, x0, x1, y0, y1, z0, z1, R=None, jeu=.22, haut=None, **k):
    """Une pierre droite ; jeu : les coins bougent un peu, comme taillee a la main ; haut : (dx, dz) dont le dessus rentre."""
    P = boite8(x0, x1, y0, y1, z0, z1); o = P.mean((0, 1, 2))
    if haut: s = np.sign(P-o); P[:, 1] -= s[:, 1]*A_(haut[0], 0, haut[1])
    P = P+b.R.uniform(-jeu, jeu, P.shape); P = (P-o)@R.T+o if R is not None else P; tailler(b, P, **k)
def f4(b, F, dos, deux=False, **k):
    """Une pierre donnee par sa face de devant (bas-gauche, bas-droite, haut-droite, haut-gauche) et ce qui la suit derriere : un vecteur, ou quatre points. deux : aussi de l'autre cote."""
    F = np.asarray(F, float); D = F+np.asarray(dos, float) if np.ndim(dos) == 1 else np.asarray(dos, float); P = np.zeros((2, 2, 2, 3))
    for i, (x, y) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): P[x, y, 1], P[x, y, 0] = F[i], D[i]
    tailler(b, P, **k)
    if deux: m = A_(-1, 1, 1); f4(b, [F[i]*m for i in (1, 0, 3, 2)], [D[i]*m for i in (1, 0, 3, 2)], **k)
def meche(b, pts, l, e, n=(0, 0, 1), mat=None, bis=.35, bouts=(True, True), c=1., deux=False):
    """Une meche de pierre : une barre large de l, epaisse de e, tournee vers n, qui suit pts ; les angles sont vifs."""
    for sg in ((1, -1) if deux else (1,)):
        P = np.asarray(pts, float)*(sg, 1, 1); k = len(P); l_, e_ = np.broadcast_to(np.asarray(l, float), (k,)), np.broadcast_to(np.asarray(e, float), (k,)); N = np.broadcast_to(np.asarray(n, float), (k, 3))*(sg, 1, 1); d = unit(np.diff(P, axis=0)); A = []; mat_ = mat or LIS[0]
        for i in range(k):
            t = unit(d[max(0, i-1)]+d[min(k-2, i)]); m = unit(N[i]-t*(N[i]@t)); w = np.cross(t, m); f = 1/max(.55, t@d[min(k-2, i)]); a, q = l_[i]/2*f, e_[i]/2; h = min(bis, a*.5, q*.6); A.append([P[i]+w*x+m*z for x, z in ((a, q-h), (a-h, q), (-a+h, q), (-a, q-h), (-a, -q), (a, -q))])
        b.nappe(A, lambda i, j: ARE if j in (0, 2) else mat_, bas=mat_ if bouts[0] else None, haut=mat_ if bouts[1] else None, c=np.full((k, 6), c))
class repere:
    """Travaille un moment dans un autre repere : l'origine o, les axes R (en colonnes)."""
    def __init__(s, b, o, R=None): s.b, s.o, s.R = b, np.asarray(o, float), np.eye(3) if R is None else R
    def __enter__(s): s.T = s.b.T; s.b.T = (s.T[0]@s.R, s.T[0]@s.o+s.T[1])
    def __exit__(s, *a): s.b.T = s.T
def cercle(y, rx, rz, A, cx=0., cz=0., e=2.): c, s = np.cos(A), np.sin(A); r = (abs(c)**e+abs(s)**e)**(-1/e); return np.stack([cx+rx*r*c, np.full(len(A), float(y)), cz+rz*r*s], 1)
def jonc(b, y0, y1, rx, rz, ep, n=14, arc=None, cx=0., cz=0., mat=None, e=2., k=1., r1=None):
    """Une levre de pierre autour d'un membre, dalle par dalle ; arc : (de, a) en degres, sinon tout le tour."""
    ferme = arc is None; A = np.radians(np.linspace(*(arc or (0, 360)), n+1)); h = .32; S_ = [(0, y0), (ep-h, y0), (ep, y0+h), (ep, y1-h), (ep-h, y1), (0, y1)]; r1 = r1 or 0; L = [cercle(y, rx+d+r1*(y-y0)/(y1-y0), rz+d+r1*(y-y0)/(y1-y0), A, cx, cz, e) for d, y in S_]; M = mat or MAR; R = b.R
    for i in range(n):
        for j, m in enumerate((FON if ferme and 0 else None, ARE, None, ARE, None)):
            q = [L[j][i+1], L[j][i], L[j+1][i], L[j+1][i+1]]; N = np.cross(q[2]-q[0], q[3]-q[1]); o = np.mean(q, 0)-(cx, (y0+y1)/2, cz); q = q if N@(o*(1 if j == 2 else 0, 1, 1 if j == 2 else 0)+o*(.05, 0, .05)) > 0 else [q[1], q[0], q[3], q[2]]
            if m: b.face(q, m, k)
            else: u, v = .5*int(R.integers(2)), .5*int(R.integers(2)); b.face(q, M if isinstance(M, str) else M[int(R.integers(len(M)))], k, uv=[(u, v+.5), (u+.5, v+.5), (u+.5, v), (u, v)])
    if not ferme:
        for i, sg in ((0, 1), (n, -1)):
            q = [L[0][i], L[1][i], L[4][i], L[5][i]]; t = L[2][min(i+1, n)]-L[2][max(i-1, 0)]; q = q if np.cross(q[1]-q[0], q[3]-q[0])@t*sg < 0 else q[::-1]; b.face(q, MAR[0], k); q = [L[1][i], L[2][i], L[3][i], L[4][i]]; q = q if np.cross(q[1]-q[0], q[3]-q[0])@t*sg < 0 else q[::-1]; b.face(q, ARE, k)
def manchon(b, y0, y1, r0, r1, mat, n=14, arc=None, cx=0., cz=0., v=(0, 1), pas=.5, e=2., k=1.):
    """La paroi entre deux levres ; r0, r1 : (rx, rz) en bas et en haut ; pas : la part de l'image que prend chaque pan."""
    A = np.radians(np.linspace(*(arc or (0, 360)), n+1)); L0, L1 = cercle(y0, *r0, A, cx, cz, e), cercle(y1, *r1, A, cx, cz, e)
    for i in range(n):
        u = (i*pas) % 1; q = [L0[i+1], L0[i], L1[i], L1[i+1]]; w = [(u+pas, v[1]), (u, v[1]), (u, v[0]), (u+pas, v[0])]; N = np.cross(q[2]-q[0], q[3]-q[1]); o = np.mean(q, 0)-(cx, 0, cz)
        if N@(o*(1, 0, 1)) < 0: q, w = [q[1], q[0], q[3], q[2]], [w[1], w[0], w[3], w[2]]
        m = mat if isinstance(mat, str) else mat[int(b.R.integers(len(mat)))]; b.face(q, m, k, uv=w)
def lien(b, o, bas, n, L=4.6, l=.95, k=1.):
    """Un lacet rouge : deux brins cote a cote, qui se croisent en bas."""
    o, d = np.asarray(o, float), unit(bas); n = np.asarray(n, float); n = unit(n-d*(n@d)); w = np.cross(d, n)
    for s in (-1, 1): b.latte(o+w*s*l*.55, o+w*s*l*.60+d*L*.56, l, .75, n, ROU, 0, c=k); b.latte(o+w*s*l*.75+d*L*.50+n*(.12 if s > 0 else 0), o-w*s*l*.95+d*L+n*(.12 if s > 0 else 0), l*.95, .75, n, ROU, 0, c=k*(1 if s > 0 else .92))
def gland(b, o, L=11., r=2.9, n=11, perle=True):
    """Un gros gland rouge : une perle de corde, une tete cotelee et sa bague, une jupe de fils en cannelures."""
    o = np.asarray(o, float); y = 0
    with repere(b, o):
        b.latte((-.45, 1.6, 0), (-.45, -1.2, .1), .8, .8, (0, 0, 1), ROU, .2); b.latte((.45, 1.6, 0), (.45, -1.2, .1), .8, .8, (0, 0, 1), ROU, .2)
        if perle: b.nappe([ov_(-.6, r*.22), ov_(-1.1, r*.42), ov_(-2.0, r*.46), ov_(-2.6, r*.24)], COR, bas=COR); y = -2.3
        A = np.arange(2*n)*np.pi/n; et = lambda h, R, c: np.stack([R*(1+c*(np.arange(2*n) % 2*2-1))*np.cos(A), np.full(2*n, h), R*(1+c*(np.arange(2*n) % 2*2-1))*np.sin(A)], 1)
        b.nappe([et(y-2.0, r*.60, .05), et(y-1.2, r*.72, .06), et(y-.3, r*.60, .05), et(y+.1, r*.30, .05)][::-1], RIB, bas=RIB); b.nappe([ov_(y-1.9, r*.62, 10), ov_(y-2.1, r*.78, 10), ov_(y-2.9, r*.78, 10), ov_(y-3.1, r*.62, 10)], ROU)
        b.nappe([et(y-3.0, r*.60, .04), et(y-3.0-(L-3)*.45, r*.84, .07), et(y-L, r*1.0, .09)], ROU, haut=ROU, c=np.tile([.80, 1.06], (3, n)))
def torsade(b, P, R_=1.55, r=1.75, pas=9.5, n=7, pr=8, ferme=True, haut=(0, 1, 0)):
    """Deux torons l'un autour de l'autre, le long de P ; ce qui regarde le coeur de la corde n'est pas taille."""
    P = np.asarray(P, float); Q = np.r_[P, P[:1]] if ferme else P; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; T_ = max(1, round(s[-1]/pas)) if ferme else s[-1]/pas; m = int(np.ceil(T_*pr)); t = np.linspace(0, s[-1], m+1); C = np.stack([np.interp(t, s, Q[:, k]) for k in range(3)], 1); d = unit(np.gradient(C, axis=0))
    if ferme: d[0] = d[-1] = unit(C[1]-C[-2])
    h = np.array(haut, float); u = unit(h-d*(d@h)[:, None]); w = np.cross(d, u); a = 2*np.pi*T_*t/s[-1]; dv = 2*np.pi*R_/pas
    for k in (0, np.pi):
        O = np.cos(a+k)[:, None]*u+np.sin(a+k)[:, None]*w; X = C+R_*O; e = unit(d+dv*(-np.sin(a+k)[:, None]*u+np.cos(a+k)[:, None]*w)); f = np.arange(n)*2*np.pi/n; A = np.stack([X[i]+r*(np.cos(f)[:, None]*O[i]+np.sin(f)[:, None]*np.cross(e[i], O[i])) for i in range(m+1)]); L = np.linalg.norm(X[1]-X[0])
        for i in range(m):
            for j in range(n):
                g = (j+1) % n; c_ = np.cos((j+.5)*2*np.pi/n)
                if c_ < -.55: continue
                q = [A[i][j], A[i][g], A[i+1][g], A[i+1][j]]; q_ = q if np.cross(q[2]-q[0], q[3]-q[1])@(np.mean(q, 0)-(X[i]+X[i+1])/2) > 0 else None; v0 = (i % 4)*.25; w_ = [(j/n, v0), ((j+1)/n, v0), ((j+1)/n, v0+.25), (j/n, v0+.25)]; ombre_ = .58+.46*np.clip(c_+.55, 0, 1)
                b.face(q if q_ else [q[1], q[0], q[3], q[2]], COR, ombre_, uv=w_ if q_ else [w_[1], w_[0], w_[3], w_[2]])
def surface(b, p, n):
    """Ou un rayon venu du dehors, le long de -n, touche ce qui est deja taille ; sinon p."""
    if not hasattr(b, "tri") or b.tri[0] != len(b.q): Q = np.array([q[0] for q in b.q]); b.tri = (len(b.q), np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]))
    M, t = b.T; o, d = M@(p+n*7)+t, -M@n; T_ = b.tri[1]; e1, e2 = T_[:, 1]-T_[:, 0], T_[:, 2]-T_[:, 0]; h = np.cross(d, e2); a = (e1*h).sum(1); bon = abs(a) > 1e-4; a = np.where(bon, a, 1); s = o-T_[:, 0]; u = (s*h).sum(1)/a; q = np.cross(s, e1); v = (q@d)/a; l = (e2*q).sum(1)/a; ok = bon & (u > -.01) & (v > -.01) & (u+v < 1.01) & (l > 0) & (l < 14); return p+n*(7-l[ok].min()) if ok.any() else None
def mousse(b, o, u, v, n, L, H, k=1.12, dens=None):
    """Une touffe de mousse : de petits cubes serres, chacun pose sur la pierre ; o : le milieu, u et v ses deux directions, n vers le dehors."""
    o, u, v, n = np.asarray(o, float), unit(u), unit(v), unit(n); u = unit(u-n*(u@n)); v = unit(v-n*(v@n)); r = b.R; k = k*.92; N = dens or max(6, int(L*H/k/k*1.55)); R = np.stack([u, v, n], 1); L_ = []
    for _ in range(N):
        x, y = r.uniform(-.5, .5), r.uniform(-.5, .5)
        if (abs(x)*2)**2.2+(abs(y)*2)**2.2 > 1.0: continue
        p = surface(b, o+u*x*L+v*y*H, n); p is not None and L_.append(p)
    for p in L_:
        s = k*r.uniform(.66, 1.15)
        with repere(b, p+n*r.uniform(-.1, .15), R): b.boite((-s/2, -s/2, -.3), (s/2, s/2, s*.5), MOU, rot(r.uniform(-14, 14), r.uniform(-14, 14), r.uniform(-20, 20)), None, 0, mats={"z-": None}, c=r.uniform(.82, 1.18))
# ------------------------------------------------------------------ le bassin : la ceinture, la corde et son noeud
AN = lambda n: np.arange(n)*2*np.pi/n
ovale = lambda y, rx, rz, n=40, cz=0.: np.stack([rx*np.cos(AN(n)), np.full(n, float(y)) if np.ndim(y) == 0 else y, cz-rz*np.sin(AN(n))], 1)
def rivet(b, x, y, z, r=.62):
    """Un clou d'or bombe."""
    A = AN(7); b.nappe([np.stack([x+q*np.cos(A), y+q*np.sin(A), np.full(7, z+h)], 1) for q, h in ((r, 0), (r*.85, .32), (r*.35, .52))], RIV, haut=RIV)
def plaque_p(b, x0, x1, y0, y1, z, e=.9, bis=.25, mat=PAT): pv(b, x0, x1, y0, y1, z-e, z, mat=mat, arete=PAA, bis=bis, jeu=.05, sans="-z", tile=8.)
def panneau(b, x0, x1, y0, y1, z, mat, pas=8., k=1.04):
    """Un fond plat a motif : l'image se repete tous les pas."""
    nu, nv = max(1, int(np.ceil((x1-x0)/pas-.01))), max(1, int(np.ceil((y1-y0)/pas-.01)))
    for i in range(nu):
        for j in range(nv):
            a, c = x0+i*pas, min(x1, x0+(i+1)*pas); t, d = y1-j*pas, max(y0, y1-(j+1)*pas); b.face([(a, d, z), (c, d, z), (c, t, z), (a, t, z)], mat, k, uv=[(0, (t-d)/pas), ((c-a)/pas, (t-d)/pas), ((c-a)/pas, 0), (0, 0)])
def cadre_p(b, x0, x1, y0, y1, z, l=1.3, e=.9, **k):
    """Quatre baguettes de marbre autour d'un panneau."""
    for q in ((x0, x1, y1-l, y1), (x0, x1, y0, y0+l), (x0, x0+l, y0+l, y1-l), (x1-l, x1, y0+l, y1-l)): pv(b, *q, z-e*.6, z+e*.4, jeu=.05, bis=.26, sans="-z", tile=3.6, **k)
@os_("bassin", None, 0, 52, -1)
def bassin(b):
    pave(b, [(39, 7.5, 6, 0, -1), (46, 11.0, 7.8, 0, -1), (60, 11.4, 8.6, 0, -1), (71, 11.6, 8.8, 0, -.5)], FON, 2.4); jonc(b, 71.3, 74.4, 12.4, 9.6, 1.5, 18, mat=BRI, cz=-.3, e=2.5); b.nappe([cercle(74.3, 13.6, 10.8, AN(18), 0, -.3, 2.5), cercle(74.5, 8, 6, AN(18), 0, -.3, 2.5)], FON)
    pv(b, -4.9, 4.9, 70.2, 75.3, 9.6, 11.8, jeu=.05, sans="-z", tile=3.4); panneau(b, -3.6, 3.6, 71.2, 74.2, 11.95, ARD); cadre_p(b, -4.9, 4.9, 70.2, 75.3, 12.0, 1.15, .7); b.boite((-1.9, 73.0, 11.9), (1.9, 73.9, 12.5), RIV, bis=.15); b.boite((-.7, 71.2, 11.9), (.7, 73.2, 12.45), RIV, bis=.15)
    a = AN(40); torsade(b, ovale(69.4, 16.0, 12.8, cz=.2), 1.55, 1.95, 11.6); o_ = ovale(65.0+.3*np.cos(2*a+.6), 16.6, 13.2, cz=.3); torsade(b, np.r_[o_[18:], o_[:3]], 1.2, 1.5, 9.4, 6, 7, ferme=False)
    # le noeud : deux boucles prises l'une dans l'autre
    def brin(P, r=1.75, n=8):
        P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; m = int(L[-1]/1.7); t = np.linspace(0, L[-1], m+1); Q = np.stack([np.interp(t, L, P[:, k]) for k in range(3)], 1); d = unit(np.gradient(Q, axis=0)); u = unit(A_(0, 0, 1)-d*d[:, 2:]); w = np.cross(d, u); T_ = lambda i, j: Q[i]+r*(np.cos(j*2*np.pi/n)*u[i]+np.sin(j*2*np.pi/n)*w[i])   # deux torons serres
        for i in range(m):
            for j in range(n):
                q = [T_(i, j), T_(i, j+1), T_(i+1, j+1), T_(i+1, j)]; q_ = np.cross(q[2]-q[0], q[3]-q[1])@(np.mean(q, 0)-(Q[i]+Q[i+1])/2) > 0; v0 = (i % 3)/3; w_ = [(j/n, v0), ((j+1)/n, v0), ((j+1)/n, v0+1/3), (j/n, v0+1/3)]; b.face(q if q_ else [q[1], q[0], q[3], q[2]], "co_torsade", 1.08, uv=w_ if q_ else [w_[1], w_[0], w_[3], w_[2]])
    t = np.linspace(0, 1, 40); B = lambda x, y, rx, ry, z0, a0, dz, p0: [(x+rx*np.cos(a0+2*np.pi*q), y+ry*np.sin(a0+2*np.pi*q), z0+dz*np.sin(2*np.pi*q+p0)) for q in t]
    brin(B(.9, 64.8, 4.0, 4.2, 17.6, 0, 1.3, 1.6)); brin(B(8.0, 65.8, 3.7, 3.8, 17.6, 0, 1.3, -1.5)); brin(courbe([(-4.6, 70.0, 14.4), (-.6, 69.8, 17.0), (3.2, 68.6, 18.4), (4.8, 65.0, 17.6), (6.2, 61.8, 18.4), (9.6, 61.6, 17.4), (13.0, 64.0, 14.4)], t), 1.65)
@os_("gland", "bassin", 6.6, 62.6, 18.4)
def gland_c(b): gland(b, (6.6, 61.6, 18.6), 13.4, 3.8, 12)
def papier(b, C, sg, z, L=6.9, l=3.7):
    """Les papiers sacres : des plaques en zigzag, chacune en biais."""
    for i, (x, y) in enumerate(C): d = unit(A_(sg*.60, -.80, .05)); o = A_(x, y, z+i*.3); w = A_(-d[1], d[0], 0)*l/2; f4(b, [o+d*L/2-w, o+d*L/2+w, o-d*L/2+w, o-d*L/2-w], (0, 0, -1.2), mat=("co_papier",), arete="co_papier", bis=.24, tile=6.) if sg > 0 else f4(b, [o+d*L/2-w, o+d*L/2+w, o-d*L/2+w, o-d*L/2-w], (0, 0, -1.2), mat=("co_papier",), arete="co_papier", bis=.24, tile=6.)
@os_("papier_d", "bassin", -8, 67.4, 15.6)
def papier_d(b): papier(b, ((-7.6, 65.2), (-7.4, 60.5), (-7.0, 55.7), (-6.5, 51.0)), -1, 17.5)
@os_("papier_g", "bassin", 14, 66.6, 14.6)
def papier_g(b): papier(b, ((13.4, 63.8), (13.9, 59.0), (14.3, 54.2)), 1, 16.7)
# ------------------------------------------------------------------ la jupe : le tablier brode, les pans etages et laces, le panneau du dos
@os_("tablier", "bassin", 0, 67, 11.4)
def tablier(b):
    with repere(b, (0, 67.5, 12.4), rot(-6.5)):
        for x, y0, y1, h in ((4.5, -5.8, 0, 0), (5.4, -12.6, -5.4, .5)): pv(b, -x, x, y0, y1, h-1.6, h, jeu=.05, sans="-z"); panneau(b, -x+1.3, x-1.3, y0+1.3, y1-1.2, h+.06, "co_cartouche", 2*x-2.6); cadre_p(b, -x, x, y0, y1, h+.35, 1.35, .9); b.latte((0, y1+.2, h+.9), (0, y0+2.2, h+.9), .95, .7, (0, 0, 1), ROU, .18); [b.latte((s*.25, y0+3.0, h+.9), (s*.95, y0+1.7, h+.9), .7, .6, (0, 0, 1), ROU, .15) for s in (-1, 1)]
        h = 1.0; pv(b, -7.4, 7.4, -28.0, -12.0, h-1.8, h, jeu=.05, sans="-z"); panneau(b, -6.0, 6.0, -22.2, -13.2, h+.06, "co_etoile_g", 12.); panneau(b, -6.0, 6.0, -26.8, -22.2, h+.06, "co_vagues", 8.6); cadre_p(b, -7.4, 7.4, -28.0, -12.0, h+.4, 1.4, .95)
        plaque_p(b, -8.7, 8.7, -31.6, -27.6, h+1.0, 1.8); [rivet(b, x, -29.6, h+1.0, .95) for x in (-6.2, 6.2)]; [rivet(b, x, -29.2, h+1.0, .4) for x in (-3.6, 1.4)]
        pv(b, -7.6, 7.6, -36.6, -31.0, h-2.0, h+.2, jeu=.08, tile=3.8); [lien(b, (x, -30.9, h+.6), (0, -1, 0), (0, 0, 1), 4.4, .95) for x in (-4.6, 4.6)]
RX, RZ = lambda y: np.interp(y, (34, 44, 54, 67), (26.0, 25.4, 21.0, 13.4)), lambda y: np.interp(y, (34, 44, 54, 67), (17.6, 16.8, 14.2, 10.2))
def pan_(b, phi, larg, etages, dr=0., fin="", lac=2, jeu=.10, cz=-.6):
    """Un pan de la jupe, a l'angle phi autour des hanches : des plaques qui se recouvrent, chacune sa levre ; etages : les hauteurs du haut en bas."""
    f = np.radians(phi); d, u = A_(np.sin(f), 0, np.cos(f)), A_(np.cos(f), 0, -np.sin(f)); pt = lambda y: A_(RX(y)*np.sin(f), y, cz+RZ(y)*np.cos(f))+d*dr; w = lambda y: larg*np.interp(y, (40, 67), (1.0, .66))
    for i, (a, c) in enumerate(zip(etages[:-1], etages[1:])):
        A, C = pt(a), pt(c); v = unit(A-C); n = unit(np.cross(u, v)); H = np.linalg.norm(A-C); w0, w1 = w(a), w(c); bas = i == len(etages)-2
        with repere(b, C, np.stack([u, v, n], 1)):
            Q = lambda x0, x1, y0, y1, z0, z1, **k: tailler(b, np.array([[[(x*(w1+(w0-w1)*y/H)/2, y, z) for z in (z0, z1)] for y in (y0, y1)] for x in (x0, x1)]), **k)
            if bas and fin == "vagues":
                Q(-1, 1, .6, H+.8, -1.4, .3, sans="-z +y", mat=MAR); x = w1/2-1.5; panneau(b, -x, x, 1.2, H-.6, .42, "co_vagues", 7.4); Q(-1, 1, H-1.3, H, 0, 1.0, sans="-z"); [Q(s*1.-(.0 if s > 0 else 0), s*(1-3./w1), 1.0, H-1.3, 0, .95, sans="-z") if s < 0 else Q(1-3./w1, 1., 1.0, H-1.3, 0, .95, sans="-z") for s in (-1, 1)]
                plaque_p(b, -w1/2-.7, w1/2+.7, -2.6, 1.3, 1.5, 2.2); [rivet(b, x*w1, -.65, 1.5, .7) for x in (-.36, 0, .36)]
            else:
                Q(-1, 1, 1.6, H+1.0, -1.5, .35, mat=PET, arete=PET, bis=.2, sans="-z +y", tile=4.4, c=1.06); Q(-1.03, 1.03, 0, 2.3, -1.7, 1.0, tile=3.3)
                if lac:
                    for x in ((-.5, .5) if lac == 2 else (0,)): lien(b, (x*w1*.62, H+.4, .45), (0, -1, 0), (0, 0, 1), H-1.0, .60) if not bas else lien(b, (x*w1*.62, H+.3, .45), (0, -1, 0), (0, 0, 1), H-2.0, .60)
                    [b.latte((x*w1*.62-.55, 2.6, .6), (x*w1*.62-.55, -.2, 1.35), .8, .6, (0, .3, 1), ROU, 0) for x in ((-.5, .5) if lac == 2 else (0,)) if not bas]
@paire("jupe", "bassin", -9, 66, 0)
def jupe(b, sg):
    pan_(b, -17, 6.0, (66, 59.5, 53, 46.5, 40), -1.5, lac=0); pan_(b, -57, 6.0, (66, 59, 52, 45, 39), -1.4, lac=0); pan_(b, -99, 6.4, (66, 59, 52, 45, 39.5), -1.4, lac=0)
    pan_(b, -37, 13.0, (66.5, 61.0, 55.6, 50.4, 44.6), .2, "vagues"); pan_(b, -37, 12.0, (43.6, 36.8), -1.6, lac=1); pan_(b, -78, 14.0, (66.5, 60.6, 54.8, 49.0, 43.2), .2); pan_(b, -78, 13.0, (43.4, 37.6), -1.8, lac=0); pan_(b, -119, 13.0, (66.5, 60.6, 54.8, 49.0, 43.2), .2)
@os_("jupe_dos", "bassin", 0, 67, -10.5)
def jupe_dos(b):
    pan_(b, 180, 14, (44.6, 37.4), -1.6, lac=0); [pan_(b, s*150, 7.6, (66, 59, 51.5, 44, 38.5), -.6, lac=1) for s in (-1, 1)]
    for y0, y1, dz in ((56.0, 67.0, .3), (43.4, 56.6, .9)):
        A, C = A_(0, y1, -10.6-(67-y1)*.27), A_(0, y0, -10.6-(67-y0)*.27); v = unit(A-C); u = A_(-1, 0, 0)
        with repere(b, C, np.stack([u, v, np.cross(u, v)], 1)): H = np.linalg.norm(A-C); x = 6.2 if y0 > 50 else 6.9; pv(b, -x, x, 0, H, dz-1.6, dz, jeu=.05, sans="-z"); panneau(b, -x+1.2, x-1.2, 1.4, H-1.0, dz+.06, "co_vagues", 7.6); cadre_p(b, -x, x, 0, H, dz+.4, 1.3, .95); [plaque_p(b, s*x-(.2 if s > 0 else 2.2), s*x+(2.2 if s < 0 else .2), -.2, 2.0, dz+.95, 1.1) if 0 else plaque_p(b, min(s*(x-2.2), s*(x+.2)), max(s*(x-2.2), s*(x+.2)), -.2, 2.0, dz+.95, 1.1) for s in (-1, 1)]; [rivet(b, s*(x-1), .9, dz+.95, .6) for s in (-1, 1)]
# ------------------------------------------------------------------ le torse : des pierres disjointes, la fente au milieu
CREUX = [(3.0, 96.2), (2.7, 94.6), (3.3, 93.6), (1.9, 91.8), (2.3, 90.8), (.6, 89.6), (1.5, 88.3), (.9, 87.2), (1.7, 86.2), (.1, 84.6), (.5, 83.6), (-1.0, 82.2), (.7, 80.9), (.1, 79.8), (1.3, 78.6), (0, 77.2), (.9, 75.8), (.2, 73.8)]
def bombe(b, x0, x1, y0, y1, Z, ep=5., k=.024, dz=0., dos=False, **q):
    """Une pierre du buste : sa face suit l'arrondi ; dos : la meme, derriere."""
    x0, x1, y0, y1 = x0-.16, x1+.16, y0-.16, y1+.12; f = lambda x, y: Z-k*x*x+dz*((y-y0)/(y1-y0)-.5); P = np.zeros((2, 2, 2, 3)); r = b.R.uniform(-.16, .16, (2, 2, 2, 3))
    for i, x in enumerate((x0, x1)):
        for j, y in enumerate((y0, y1)): P[i, j, 1], P[i, j, 0] = ((x, y, f(x, y)), (x, y, f(x, y)-ep)) if not dos else ((x, y, -f(x, y)+ep), (x, y, -f(x, y)))
    tailler(b, P+r, **q)
@os_("torse", "bassin", 0, 74, 0)
def torse(b):
    pave(b, [(72, 9.0, 7.6), (78, 9.8, 8.4), (85, 11.2, 9.6), (92, 12.4, 10.4), (98, 12.4, 9.4), (102.5, 9.0, 7.4)], FON, 2.6)
    # la fente : des roches turquoise, puis la lumiere, en zigzag
    Zf = lambda y: np.interp(y, (74, 80, 86, 92, 97), (9.2, 9.9, 10.9, 11.5, 11.0))
    def ruban_(P, l, dz, mat, fl=0):
        P = [A_(x, y, Zf(y)+dz) for x, y in P]
        for i, (p, q) in enumerate(zip(P[:-1], P[1:])): w0, w1 = l[i], l[i+1]; b.face([q-A_(w1, 0, 0), q+A_(w1, 0, 0), p+A_(w0, 0, 0), p-A_(w0, 0, 0)], mat, fl=fl, uv=[(.5-min(.5, w1/8), 1), (.5+min(.5, w1/8), 1), (.5+min(.5, w0/8), .3), (.5-min(.5, w0/8), .3)])
    ruban_([(3.0, 97), (2.4, 92), (1.0, 87), (.2, 82), (.6, 78), (.6, 73.5)], (3.0, 3.8, 3.8, 3.8, 3.6, 3.6), 0, SAR); L_ = b.R.uniform(.42, .74, len(CREUX)); ruban_(CREUX, L_, .55, "co_eclat", LUEUR); ruban_(CREUX, L_+1.0, .68, "co_eclat", LUEUR | HALO)
    for x, y, r in ((-1.5, 90.6, 1.1), (4.0, 91.4, 1.0), (2.9, 87.8, 1.0), (-1.0, 85.4, 1.0), (2.0, 83.6, 1.1), (-2.2, 80.6, .9), (2.4, 80.2, 1.0), (-1.4, 78.4, 1.0), (2.2, 76.2, .9), (-1.3, 75.2, .9), (3.9, 94.9, .8)): bombe(b, x-r, x+r, y-r*.8, y+r*.8, Zf(y)+.75, 1.6, k=0, mat=SAR, arete=SAR, bis=.4, tile=8.)   # les rocs de part et d'autre
    for P in ([(.6, 89.6), (-1.7, 90.1), (-2.6, 89.7)], [(1.5, 88.3), (3.4, 88.6)], [(-1.0, 82.2), (-3.0, 82.6)], [(.7, 80.9), (2.9, 81.3)], [(0, 77.2), (-2.2, 76.6)], [(1.9, 91.8), (.3, 92.6)]):
        for a, c in zip(P[:-1], P[1:]): a, c = (A_(x, y, Zf(y)+.57) for x, y in (a, c)); w = A_(0, .38, 0); q = [a-w, c-w*.6, c+w*.6, a+w]; b.face(q if np.cross(q[1]-q[0], q[3]-q[0])[2] > 0 else [q[1], q[0], q[3], q[2]], "co_eclat", fl=LUEUR)
    for x0, x1, y0, y1, Z in ((-9.6, -6.8, 81.3, 83.6, 9.8), (6.4, 9.2, 80.6, 82.4, 9.8), (-9.2, -6.4, 76.2, 77.6, 9), (5.4, 8.6, 76.2, 77.4, 9), (-6.9, -5.4, 96.4, 98.6, 10.4), (5.2, 6.9, 96.4, 98.6, 10.4), (-10.8, -8.4, 89.2, 90.6, 10.4), (8.6, 10.6, 88.4, 90, 10.2)): bombe(b, x0, x1, y0, y1, Z, 2, mat=SAR, arete=SAR, bis=.2, tile=8.)
    # devant : les pierres du cou, les pectoraux, les cotes, le ventre
    for x0, x1, y0, y1, Z, ep, dz in ((-10.6, -6.0, 98.8, 101.4, 9.6, 5, 0), (6.0, 10.6, 98.8, 101.4, 9.6, 5, 0), (-11.2, -6.9, 95.4, 98.9, 12.2, 5, -.6), (-5.9, -3.2, 96.1, 99.8, 11.8, 4, -.6), (-3.1, -.6, 96.1, 98.7, 12.0, 4, -.5), (.6, 2.9, 96.0, 98.8, 11.8, 4, -.5), (3.0, 5.6, 95.7, 99.8, 12.0, 4, -.6), (6.9, 11.2, 95.4, 98.9, 12.2, 5, -.6),
            (-10.6, -.8, 94.5, 96.6, 13.0, 5, -.5), (4.6, 11.0, 94.4, 96.6, 13.0, 5, -.5), (-11.9, -1.7, 90.3, 94.8, 15.4, 6, -.9), (-1.6, 1.0, 91.6, 95.6, 14.0, 4, -.5), (4.6, 12.4, 89.9, 94.7, 15.4, 6, -.9),
            (-12.6, -8.7, 84.9, 89.7, 12.7, 5, 0), (-8.6, -.9, 86.9, 90.2, 14.1, 5, -.4), (3.2, 9.0, 86.6, 89.8, 14.1, 5, -.4), (9.1, 12.8, 84.7, 89.3, 12.7, 5, 0), (-8.9, -2.0, 82.9, 86.8, 14.5, 5, -.5), (2.5, 9.1, 82.6, 86.5, 14.5, 5, -.5),
            (-11.4, -7.0, 80.0, 84.3, 12.2, 5, 0), (7.0, 11.2, 80.2, 84.5, 12.2, 5, 0), (-8.0, -5.4, 76.4, 81.0, 11.9, 4, 0), (-5.4, -1.8, 77.3, 81.8, 13.4, 4, -.4), (2.6, 6.6, 77.0, 81.7, 13.4, 4, -.4), (6.6, 8.6, 76.5, 80.6, 11.8, 4, 0),
            (-10.2, -7.7, 73.9, 77.2, 10.9, 4, 0), (-7.0, -5.2, 74, 75.6, 10.4, 3, 0), (-4.8, -1.0, 73.9, 76.9, 12.0, 4, 0), (2.2, 6.0, 73.9, 76.8, 12.0, 4, 0), (6.4, 7.8, 74, 75.4, 10.4, 3, 0), (8.0, 10.2, 73.9, 77.2, 10.9, 4, 0)): bombe(b, x0, x1, y0, y1, Z, ep, dz=dz, sans="-z")
    # les flancs, puis la masse qui porte les epaules
    for y0, y1, x in ((74, 77.8, 10.6), (77.9, 82.2, 11.9), (82.3, 86.8, 13.0), (86.9, 91.4, 13.8), (91.5, 96.2, 13.8)):
        for s in (-1, 1):
            for z0, z1 in ((-8.4, -2.9), (-2.7, 2.6), (2.8, 7.6)): e = b.R.uniform(-.7, .5); pv(b, *sorted((s*(x-4), s*(x+e))), y0, y1, z0, z1, sans="+x" if s < 0 else "-x", c=.96)
    for s in (-1, 1):
        for x0, x1, y0, y1, z0, z1 in ((12.4, 17.8, 98.2, 104.8, -6.4, 6.8), (12.0, 17.2, 92.0, 98.0, -6.8, 7.4), (12.2, 16.2, 86.4, 91.8, -6.0, 6.2), (8.6, 12.6, 98.4, 102.4, -7.6, 4.8)): pv(b, *sorted((s*x0, s*x1)), y0, y1, z0, z1)
    pv(b, -18.4, -13.2, 104.4, 108.0, -4.4, 4.6, haut=(.5, .7)); pv(b, 13.6, 18.2, 104.4, 106.6, -4.6, 3.6, haut=(.6, .8)); mousse(b, (-15.6, 105.6, 5.6), (1, 0, 0), (0, 1, 0), (0, .3, 1), 7.4, 5.4); mousse(b, (-15.8, 108.0, 2.4), (1, 0, 0), (0, 0, -1), (0, 1, 0), 5, 4.4); mousse(b, (16.4, 105.0, 4.8), (1, 0, 0), (0, 1, 0), (0, .3, 1), 5.4, 3.6)
    # le dos
    for x0, x1, y0, y1, Z in ((-8.4, 8.4, 99.6, 103.0, 8.8), (-10.9, -1.0, 90.6, 99.4, 13.2), (1.0, 10.9, 90.6, 99.4, 13.2), (-.9, .9, 95.8, 99.4, 11.2), (-2.4, 2.4, 87.4, 95.6, 11.0), (-12.6, -10.0, 85.2, 90.4, 10.6), (-9.9, -3.2, 84.2, 90.2, 12.2), (3.2, 9.9, 84.2, 90.2, 12.2), (10.0, 12.6, 85.2, 90.4, 10.6), (-3.1, 3.1, 80.4, 87.2, 11.8), (-13.4, -8.2, 80.4, 85.0, 11.0), (8.2, 13.4, 80.4, 85.0, 11.0), (-8.1, -3.2, 80.4, 84.0, 10.8), (3.2, 8.1, 80.4, 84.0, 10.8), (-9.2, -1.0, 76.4, 80.2, 11.4), (1.0, 9.2, 76.4, 80.2, 11.4), (-9.4, 9.4, 73.8, 76.2, 9.4)): bombe(b, x0, x1, y0, y1, Z, 4.5, dos=True, sans="+z")
    # le cou : des colonnes serrees, dans l'ombre
    for x, w, z in ((-6.0, 2.6, 2.6), (-2.6, 2.4, 4.4), (.6, 3.0, 5.2), (3.6, 2.2, 4.4), (6.4, 2.4, 2.6)): pv(b, x-w/2, x+w/2, 97.5, 106, z-4, z, c=.80, sans="-y +y")
    pave(b, [(99, 7.6, 6.2, 0, -1.2), (107, 6.8, 5.8, 0, -.6)], FON, 2.0)
# ------------------------------------------------------------------ l'epauliere et le bras
LAMES = [(101.0, -24.8, 11.2, 11.8), (94.8, -28.0, 12.3, 12.7), (88.6, -30.6, 12.4, 13.0), (82.4, -32.7, 12.2, 13.1), (76.1, -34.8, 11.6, 12.9)]; CZ_ = -5.6
def blason(b, z, R_=5.35):
    """Trois virgules dans un cercle, en relief."""
    n = 28; A = np.linspace(0, 2*np.pi, n+1); e = .5; P = lambda r, a, h: A_(r*np.cos(a), r*np.sin(a), z+h)
    for a, c in zip(A[:-1], A[1:]): b.face([P(R_-.46, a, e), P(R_, a, e), P(R_, c, e), P(R_-.46, c, e)], ROU); b.face([P(R_, a, 0), P(R_, c, 0), P(R_, c, e), P(R_, a, e)], ROU, .9); b.face([P(R_-.46, c, 0), P(R_-.46, a, 0), P(R_-.46, a, e), P(R_-.46, c, e)], ROU, .8)
    C0 = A_((0, 0), (-.10, .29), (-.33, .47), (-.64, .45), (-.86, .17), (-.90, -.14), (-.80, -.44), (-.62, -.68))*R_; W0 = np.array((.20, .215, .215, .185, .125, .075, .045, .012))*R_
    for k in range(3):   # du coeur, la tete ronde s'ecarte, puis la queue file le long du cercle
        a = np.radians(120*k); Rk = np.array(((np.cos(a), -np.sin(a)), (np.sin(a), np.cos(a)))); t = np.linspace(0, 1, 17); C = courbe(C0, t)@Rk.T; w = np.interp(t, np.linspace(0, 1, 8), W0); d = unit(np.gradient(C, axis=0)); N = np.stack([-d[:, 1], d[:, 0]], 1); L, D = C+N*w[:, None], C-N*w[:, None]; q3 = lambda p, h: A_(*p, z+h); h = e+.10+.03*k
        for i in range(16):
            for q, c in (([q3(D[i], h), q3(D[i+1], h), q3(L[i+1], h), q3(L[i], h)], 1.04), ([q3(D[i], 0), q3(D[i+1], 0), q3(D[i+1], h), q3(D[i], h)], .82), ([q3(L[i+1], 0), q3(L[i], 0), q3(L[i], h), q3(L[i+1], h)], .92)): b.face(q, ROU, c)
def equerre(b, x, y, sx, sy, z, l=3.9, h=3.0, e=1.0):
    """Une ferrure d'angle en bronze, ses clous d'or."""
    plaque_p(b, *sorted((x+sx*.25, x-sx*l)), *sorted((y+sy*.25, y-sy*h)), z, e)
@paire("bras", "torse", -24, 97, -3)
def bras(b, sg):
    # le bras de pierre, sous l'epauliere
    b.tube([(-26, 98, -4.4), (-31, 86, -4.6), (-36.2, 72, -4.0)], (6.4, 6.8, 6.6), FON, 9, bas=FON, haut=FON)
    for i, (y, cx, rx, rz) in enumerate(LAMES):
        arc = (97, 304) if sg < 0 and i < 4 else (56, 304); N_ = 12 if arc[0] > 100 else 15; jonc(b, y, y+2.6, rx, rz, 1.5, N_, arc, cx, CZ_, e=2.1, r1=-.30)
        if i:
            y1, c1, r1, s1 = LAMES[i-1]; n = 14; A = np.radians(np.linspace(56, 304, n+1)); L0, L1 = cercle(y+2.4, rx+.62, rz+.62, A, cx, CZ_, 2.1), cercle(y1+.4, r1+.7, s1+.7, A, c1, CZ_, 2.1)
            for k in range(n): u = (k*.5) % 1; q = [L0[k], L0[k+1], L1[k+1], L1[k]]; o = np.mean(q, 0)-(cx, 0, CZ_); w = [(u, .48), (u+.5, .48), (u+.5, 0), (u, 0)]; ok = np.cross(q[2]-q[0], q[3]-q[1])@(o*(1, 0, 1)) > 0; b.face(q if ok else [q[1], q[0], q[3], q[2]], MAR[(k+i) % 5], 1.02, uv=w if ok else [w[1], w[0], w[3], w[2]])
            P0, P1, Q0, Q1 = L0[0]-(0, 2.4, 0), L0[-1]-(0, 2.4, 0), L1[0]+(0, 2.4, 0), L1[-1]+(0, 2.4, 0)   # le cote du corps
            for k in range(3):
                g, h_ = k/3, (k+1)/3; e_ = b.R.uniform(0, .9); F = [P1+(P0-P1)*g, P1+(P0-P1)*h_, Q1+(Q0-Q1)*h_, Q1+(Q0-Q1)*g]; F = np.array(F)+(e_, 0, 0); P = np.zeros((2, 2, 2, 3))
                for (y_, z_), p in zip(((0, 0), (0, 1), (1, 1), (1, 0)), F): P[1, y_, z_], P[0, y_, z_] = p, p-(2.4, 0, 0)
                tailler(b, P, sans="-x", c=.94)
            for a in ((70, 98, 126, 154, 182, 210, 238, 268) if i > 3 or sg > 0 else (126, 154, 182, 210, 238, 268)):
                f = np.radians(a+(6 if i % 2 else 0)); p = lambda yy, cc, rr, ss, g: A_(cc+(rr+g)*np.cos(f)*(abs(np.cos(f))**2.1+abs(np.sin(f))**2.1)**(-1/2.1), yy, CZ_+(ss+g)*np.sin(f)*(abs(np.cos(f))**2.1+abs(np.sin(f))**2.1)**(-1/2.1)); h0, h1 = p(y1+.4, c1, r1, s1, .9), p(y+2.5, cx, rx, rz, 1.0); lien(b, h0+(h1-h0)*.10, h1-h0, A_(np.cos(f), .1, np.sin(f)), 3.7, .62)
        else:   # le dessus : des pierres posees en couronne
            A = np.radians(np.linspace(*arc, N_+1)); L0, L1 = cercle(y+2.6, rx-.4, rz-.4, A, cx, CZ_, 2.1), cercle(y+3.4, rx-3.4, rz-3.4, A, cx+.8, CZ_, 2.1)
            for k in range(N_): q = [L0[k], L0[k+1], L1[k+1], L1[k]]; ok = np.cross(q[2]-q[0], q[3]-q[1])[1] > 0; b.face(q if ok else [q[1], q[0], q[3], q[2]], MAR[k % 5], uv=[(0, .5), (.5, .5), (.5, 0), (0, 0)])
    for x0, x1, y1, z0, z1, h in ((-35.6, -30.6, 105.2, -11.5, -3.5, (1.4, 1.2)), (-35.0, -30.4, 105.0, -3.2, 3.6, (1.5, 1.4)), (-30.4, -24.6, 107.0, -5.0, 2.6, (.9, 1.0)), (-30.2, -24.4, 106.2, -12.8, -5.2, (.8, 1.4)), (-29.6, -24.4, 105.4, 2.8, 6.0, (.6, 1.0)), (-24.4, -19.2, 105.6, -13.0, -4.4, (.5, 1.2)), (-24.4, -19.0, 106.2, -4.2, 4.8, (.6, 1.0))): pv(b, x0, x1, 102.6, y1-(.9 if sg > 0 else 0), z0, z1, haut=h, sans="-y")
    mousse(b, (-21.4, 105.6, 5.2), (1, -.1, 0), (0, 1, -.2), (0, .3, 1), 7, 3.4); mousse(b, (-21, 105.4, -13.4), (1, 0, 0), (0, 1, 0), (0, .3, -1), 7.5, 3.6)
    # le dessous, dans l'ombre
    A = np.radians(np.linspace(56, 304, 13)); y, cx, rx, rz = LAMES[-1]; C = cercle(y+1.4, rx-.2, rz-.2, A, cx, CZ_, 2.1); o = (C[0]+C[-1])/2; [b.face([o, C[i], C[i+1], C[i+1]] if np.cross(C[i]-o, C[i+1]-o)[1] < 0 else [o, C[i+1], C[i], C[i]], FON, .9) for i in range(12)]
    if sg < 0:   # la grande plaque au blason, devant l'epaule droite
        u = unit(A_(.955, -.150, .255)); v = A_(.215, .960, -.180); v = unit(v-u*(u@v))
        with repere(b, (-23.7, 91.7, 10.6), np.stack([u, v, np.cross(u, v)], 1)):
            X, Y = 9.9, 10.4; pv(b, -X, X, -Y, Y, -1.4, 0, jeu=.05); cadre_p(b, -X, X, -Y, Y, .3, 1.75, 1.15); cadre_p(b, -X+1.85, X-1.85, -Y+1.85, Y-1.85, .15, .62, .8, mat=LIS); panneau(b, -7.5, 7.5, -2.6, 8.0, .08, ARD); pv(b, -7.6, 7.6, -3.5, -2.6, 0, .55, jeu=.03, bis=.2, sans="-z", mat=LIS); panneau(b, -7.5, 7.5, -8.0, -3.4, .08, "co_vagues", 8.8)
            with repere(b, (.2, 2.75, 0)): blason(b, .1)
            z = 1.35; equerre(b, -X, Y, -1, 1, z); plaque_p(b, -X-.25, -X+2.3, Y-5.6, Y-3.2, z); equerre(b, X, Y, 1, 1, z, 2.8, 3.8); equerre(b, -X, -Y, -1, -1, z, 4.6, 2.2); equerre(b, X, -Y, 1, -1, z, 4.2, 2.2); [rivet(b, x, y, z, r) for x, y, r in ((-X+2.2, Y-1.3, .75), (-X+1.0, Y-4.3, .7), (X-1.3, Y-1.7, .75), (-X+1.2, -Y+1.0, .55), (-X+3.2, -Y+1.0, .5), (X-1.1, -Y+1.0, .6), (X-3.0, -Y+1.0, .45))]
            [mousse(b, q[:3], (1, 0, 0), (0, 1, 0), (0, 0, 1), *q[3:]) for q in ((-X+3.9, Y-3.6, .7, 2.0, 3.4, 1.1), (-X+1.2, Y-2.7, 1.2, 2.6, 1.6, 1.0), (X-2.6, Y-4.6, .9, 1.6, 3.0, 1.0))]
    else:   # la gauche : une plaque etroite, tournee vers le bras
        u = unit(A_(.86, -.10, .50)); v = A_(.20, .97, -.14); v = unit(v-u*(u@v))
        with repere(b, (-17.6, 94.6, 9.4), np.stack([u, v, np.cross(u, v)], 1)): X, Y = 4.2, 8.4; pv(b, -X, X, -Y, Y, -1.4, 0, jeu=.05); cadre_p(b, -X, X, -Y, Y, .3, 1.6, 1.1); panneau(b, -X+1.5, X-1.5, -Y+1.5, Y-1.5, .1, PET); equerre(b, X, Y, 1, 1, 1.3, 4.0, 3.2); rivet(b, X-1.6, Y-1.5, 1.3, .8); equerre(b, X, -Y, 1, -1, 1.3, 3.4, 2.2); rivet(b, X-1.6, -Y+1.0, 1.3, .55); mousse(b, (1.0, Y-1.0, .9), (1, 0, 0), (0, 1, 0), (0, 0, 1), 4.6, 2.2, 1.2)
    # la plaque du dos
    u = unit(A_(-.93, .10, .36)); v = A_(-.12, .97, .18)*(-1, 1, 1); v = unit(v-u*(u@v)); n = np.cross(u, v); n = n if n[2] < 0 else -n; u = np.cross(v, n)
    with repere(b, (-17.0, 94.4, -17.2), np.stack([u, v, n], 1)): X, Y = 4.6, 8.4; pv(b, -X, X, -Y, Y, -1.4, 0, jeu=.05); cadre_p(b, -X, X, -Y, Y, .3, 1.5, 1.0); panneau(b, -X+1.4, X-1.4, -Y+1.4, Y-1.4, .1, PET); equerre(b, -X, Y, -1, 1, 1.3, 3.8, 3.4); rivet(b, -X+1.7, Y-1.6, 1.3, .8)
@paire("pend_a", "bras", -20.6, 82.6, 10.6)
def pend_a(b, sg): gland(b, (-20.6, 81.6 if sg < 0 else 86.0, 11.0), 9.8, 2.15, 9)
@paire("pend_b", "bras", -18.6, 85.4, -17.6)
def pend_b(b, sg): gland(b, (-18.6, 84.6, -18.2), 9.8, 2.15, 9)
@paire("pend_c", "bras", -45.4, 77.0, 1.6)
def pend_c(b, sg): gland(b, (-45.6, 75.4, 2.2), 7.4, 1.8, 8)
# ------------------------------------------------------------------ l'avant-bras : quatre bandes gravees entre cinq levres
COUDE, POIGNET = A_(-36.2, 72.0, -4.0), A_(-40.5, 47.7, -.4); v_ = unit(COUDE-POIGNET); u_ = unit(A_(1, 0, 0)-v_*v_[0]); RA = np.stack([u_, v_, np.cross(u_, v_)], 1)
@paire("avant", "bras", *COUDE)
def avant(b, sg):
    with repere(b, COUDE, RA):
        b.tube([(0, 3.2, 0), (0, -4, 0)], (6.3, 6.8), FON, 9, haut=FON, bas=FON); jonc(b, -4.2, 1.7, 7.0, 7.6, 1.2, 9, e=2.3, r1=-.4); [pv(b, x-1.7, x+1.7, .6, 3.6, z-1.6, z+1.6, c=.95) for x, z in ((-4.6, 4.8), (.6, 6.6), (4.8, 4.4), (-6.2, -1.6), (-3.4, -5.6), (3.6, -5.6))]
        L = ((-5.5, -3.7, 9.2, 10.0), (-10.9, -9.2, 9.0, 9.8), (-16.1, -14.9, 8.5, 9.2), (-21.1, -19.9, 8.4, 9.1), (-25.1, -23.5, 8.3, 9.0)); n = 14
        for y0, y1, rx, rz in L: jonc(b, y0, y1, rx, rz, 1.15 if y0 < -20 else 1.3, n, e=2.3)
        for (y1, _, r1, s1), (_, y0, r0, s0), m, v in zip(L[:-1], L[1:], ("co_cle", "co_vagues", "co_etoiles", "co_cle"), ((0, .5), (0, .5), (0, .5), (0, .5))): manchon(b, y0-.1, y1+.1, (r0+.85, s0+.85), (r1+.85, s1+.85), m, n, v=v, pas=.5, e=2.3, k=1.06)
        b.tube([(0, -23, 0), (0, -26.2, 0)], (7.6, 7.0), FON, 8, haut=FON, bas=FON)
        mousse(b, (-3.0, -4.6, 10.4), (1, 0, 0), (0, 1, 0), (-.2, 0, 1), 6.0, 6.4) if sg < 0 else None; mousse(b, (-9.9, -4.2, -.5), (0, 0, 1), (0, 1, 0), (-1, 0, 0), 7.0, 6.0)
def main_os(p): return COUDE+RA@A_(*p)-RA@A_(0, 0, 0)
K0 = -25.0   # le poignet, le long de l'avant-bras
@paire("main", "avant", *(COUDE+RA@A_(0, K0, 0)))
def main(b, sg):
    with repere(b, COUDE+RA@A_(0, K0, 0), RA):
        pv(b, -7.0, 2.0, -13.4, .4, -6.6, 9.4, mat=FON, arete=FON, sans="+y")
        for i, z in DOIGTS: d = (0, .5, .1, -.5)[i]; f4(b, [(-8.9+.35*i, -9.0-d, z+2.15), (3.6, -9.0-d, z+2.15), (3.6, .5, z+2.05), (-7.6+.3*i, .5, z+2.05)], (0, 0, -4.35), sans="+y")
        # le pouce : trois pierres qui se referment devant les doigts
        f4(b, [(2.6, -4.6, 11.4), (9.4, -6.2, 11.2), (7.0, .4, 10.4), (2.8, .7, 10.4)], (0, 0, -6.4)); f4(b, [(5.4, -10.8, 12.4), (11.3, -10.2, 11.8), (9.7, -5.6, 11.6), (3.6, -4.2, 12.2)], (0, 0, -6.2)); f4(b, [(3.4, -14.2, 12.6), (8.8, -14.8, 12.0), (11.3, -9.9, 11.9), (5.6, -9.4, 12.6)], (0, 0, -5.8))
DOIGTS = tuple(enumerate((8.0, 3.6, -.8, -5.0)))
@paire("doigts", "main", *(COUDE+RA@A_(-5.6, K0-9.0, 1.6)))
def doigts(b, sg):
    with repere(b, COUDE+RA@A_(0, K0, 0), RA):
        for i, z in DOIGTS: d, o = (0, .8, .2, -.7)[i], (0, .5, .1, -.3)[i]; f4(b, [(-6.6-o, -15.6-d, z+2.15), (-1.3, -15.0-d, z+2.15), (-1.2, -9.1-d, z+2.2), (-9.3-o, -9.3-d, z+2.2)], (0, 0, -4.4))
@paire("bouts", "doigts", *(COUDE+RA@A_(-2.4, K0-13.2, 1.6)))
def bouts(b, sg):
    with repere(b, COUDE+RA@A_(0, K0, 0), RA):
        for i, z in DOIGTS: d = (0, .5, .1, -.6)[i]; f4(b, [(-4.8, -16.3-d, z+2.25), (1.9, -16.9-d, z+2.25), (2.4, -9.6-d, z+2.25), (-1.0, -9.3-d, z+2.25)], (0, 0, -4.4)); f4(b, [(2.0, -16.8-d, z+2.1), (6.8, -14.2-d, z+2.1), (6.4, -8.2-d, z+2.1), (2.5, -8.6-d, z+2.1)], (0, 0, -4.2))
# ------------------------------------------------------------------ les jambes
@paire("cuisse", "bassin", -12.5, 50, -1)
def cuisse(b, sg):
    pave(b, [(27, 6.2, 5.8, -16.4, -.6), (34, 6.8, 6.4, -16.2, -.6), (44, 6.8, 6.8, -15.4, -.8), (52, 5.6, 6.0, -12.8, -.8)], FON, 2.2)
    for x0, x1, y0, y1, z0, z1 in ((-22.8, -16.3, 31.4, 41.6, 2.6, 8.4), (-16.1, -9.6, 32.4, 41.2, 2.8, 8.0), (-17.4, -13.0, 29.2, 33.4, 3.0, 8.6), (-27.2, -21.6, 29.4, 38.0, -3.4, 5.0), (-25.8, -21.4, 31.4, 40.4, -9.2, -3.6), (-10.9, -6.0, 27.6, 34.6, -3.2, 5.0), (-10.8, -7.6, 34.8, 42, -4, 4.4), (-10.8, -7.0, 30.0, 40, -9.0, -3.4), (-22.0, -15.6, 30.4, 39.4, -10.4, -5.4), (-15.4, -9.8, 31.4, 39.8, -10.2, -5.4), (-22.0, -10.0, 41.8, 50, 1.6, 7.0), (-21.4, -10.0, 41.0, 49, -9.6, -4.4), (-22.6, -18.6, 41.0, 49, -4.2, 3.4)): pv(b, x0, x1, y0, y1, z0, z1)
JX, JZ = -18.8, -1.4
@paire("tibia", "cuisse", -16.6, 31, -.6)
def tibia(b, sg):
    pave(b, [(18.5, 7.8, 8.0, -18, -1.6), (24, 7.2, 7.2, -17.4, -1.4), (33, 5.8, 5.6, -16.4, -.8)], SAR, 2.2)
    for x0, x1, y0, y1, z0, z1 in ((-26.4, -20.0, 20.8, 26.4, 1.4, 7.0), (-19.8, -13.8, 20.8, 27.0, 2.2, 8.0), (-13.6, -8.6, 20.8, 25.6, 1.2, 6.8), (-26.6, -21.8, 20.8, 26.6, -6.6, 1.2), (-26.0, -21.0, 20.8, 25.6, -12.6, -6.8), (-20.8, -14.6, 20.8, 26.6, -13.4, -8.0), (-14.4, -8.8, 20.8, 25.4, -12.4, -7.6), (-12.6, -8.2, 20.8, 26.0, -7.2, 1.0),
            (-25.4, -20.4, 26.6, 31.6, -.6, 5.6), (-18.6, -13.2, 27.2, 31.0, 2.6, 6.8), (-24.0, -20.6, 26.4, 30.6, -9.6, -3.4), (-12.4, -9.4, 26.0, 30.4, -4.4, 1.4), (-18.6, -13.8, 26.8, 31.0, -9.6, -5.2)): pv(b, x0, x1, y0, y1, z0, z1)
    # la rotule : une pierre a huit pans, un peu en dedans
    A = AN(8)+np.pi/8; o, n = A_(-10.4, 31.2, 6.2), unit(A_(.80, .02, 1)); u = unit(np.cross((0, 1, 0), n)); w = np.cross(n, u); R_ = lambda r, h: np.stack([o+n*h+r*(np.cos(a)*u*.92+np.sin(a)*w) for a in A]); b.nappe([R_(3.2, -3.4), R_(3.9, -.6), R_(3.9, .9)], MAR[1]); b.nappe([R_(3.9, .9), R_(3.5, 1.3)], ARE); q = R_(3.5, 1.3); c = q.mean(0); [b.face([c, q[i], q[(i+1) % 8], q[(i+1) % 8]], MAR[2], uv=[(.5, .5), (.5+.45*np.cos(A[i]), .5-.45*np.sin(A[i])), (.5+.45*np.cos(A[(i+1) % 8]), .5-.45*np.sin(A[(i+1) % 8])), (.5+.45*np.cos(A[(i+1) % 8]), .5-.45*np.sin(A[(i+1) % 8]))]) for i in range(8)]
    for q in ((-29.2, 23.6, -2.6, 6.0, 7.4), (-27.8, 28.4, -3.4, 4.6, 5.0)): mousse(b, (q[0]+2.4, q[1], q[2]), (0, 0, 1), (0, 1, 0), (-1, 0, 0), q[3], q[4])
@paire("pied", "tibia", -18, 20.4, -1.4)
def pied(b, sg):
    pave(b, [(.4, 14.0, 15.4, -20.2, -.6), (8, 13.0, 14.2, -20.0, -1.0), (12.6, 11.6, 12.8, -19.2, -1.4)], FON, 3.0)
    pave(b, [(12.4, 11.2, 12.4, -18.8, -1.4), (21.0, 9.6, 10.4, -18.6, -1.4)], FON, 3.0)
    e = 3.6; n = 16; jonc(b, 19.4, 21.2, 10.6, 11.2, 1.2, n, cx=JX, cz=JZ, e=e); jonc(b, 18.0, 19.3, 11.2, 12.0, 1.2, n, cx=JX, cz=JZ, e=e); manchon(b, 13.8, 18.2, (12.3, 13.5), (11.5, 12.3), "co_cle", n, cx=JX, cz=JZ, v=(0, .5), e=e, k=1.04); jonc(b, 12.7, 13.9, 12.2, 13.4, 1.0, n, cx=JX, cz=JZ, e=e)
    mousse(b, (-30.6, 18.0, -4.0), (0, 0, 1), (0, 1, 0), (-1, 0, 0), 4.6, 6.0); mousse(b, (-9.8, 17.6, 12.0), (1, 0, 0), (0, 1, 0), (.3, 0, 1), 3.4, 4.4) if sg < 0 else None
    # le cou-de-pied : des pierres en pente
    for x0, x1 in ((-29.6, -24.2), (-23.9, -18.3), (-18.0, -12.8)): f4(b, [(x0-.6, 8.4, 16.2), (x1+.2, 8.4, 16.4), (x1-.2, 12.6, 11.6), (x0+.2, 12.6, 11.4)], (0, 0, -9), sans="-z")
    f4(b, [(-34.6, 8.3, 11.4), (-29.9, 8.4, 14.2), (-29.6, 12.6, 10.4), (-32.4, 12.6, 8.4)], (0, 0, -8), sans="-z"); f4(b, [(-12.6, 8.4, 14.2), (-6.0, 8.3, 11.6), (-7.6, 12.6, 8.6), (-12.8, 12.6, 10.6)], (0, 0, -8), sans="-z")
    for s, X, x1 in ((-1, -34.8, -28.0), (1, -5.4, -12.0)):
        for z0, z1 in ((-5.6, 3.2), (-14.6, -5.8)): P = boite8(*sorted((X, x1)), 8.4, 12.6, z0, z1); k = 0 if s < 0 else 1; P[k, 1, :, 0] -= s*2.2; tailler(b, P+b.R.uniform(-.15, .15, P.shape))
    for x0, x1 in ((-31.4, -24.6), (-24.4, -16.0), (-15.8, -8.4)): P = boite8(x0, x1, 8.4, 12.6, -17.2, -8.0); P[:, 1, 0, 2] += 1.8; tailler(b, P)
    # les orteils et le tour du pied, chacun sur sa semelle sombre
    def bloc_(x0, x1, y1, z0, z1, h, dev=None):
        P = boite8(x0, x1, 1.0, y1, z0, z1); o = P.mean((0, 1, 2)); P[:, 1, :, 0] -= np.sign(P[:, 1, :, 0]-o[0])*h[0]; P[:, 1, 1, 2] -= h[1]; P[:, 1, 0, 2] += h[2]; tailler(b, P+b.R.uniform(-.14, .14, P.shape), tile=3.9, sans="-y"); pv(b, x0-.05, x1+.05, 0, 1.0, z0-.05, z1+.05, bis=.12, jeu=0, c=.66, sans="+y")
    for x0, x1, y1, z1 in ((-30.3, -24.0, 8.6, 18.4), (-23.4, -16.8, 8.6, 19.2), (-16.2, -9.6, 8.5, 18.6)): bloc_(x0, x1, y1, 7.0, z1, (.35, 1.5, 0))
    for x0, x1, z0, z1, h in ((-36.8, -30.8, 4.6, 15.0, (.6, 1.5, 0)), (-9.1, -3.6, 4.8, 15.0, (.5, 1.5, 0)), (-36.6, -29.0, -4.6, 4.2, (1.0, .1, .1)), (-36.0, -29.0, -13.4, -5.0, (1.0, .1, .1)), (-11.6, -3.8, -4.6, 4.4, (1.0, .1, .1)), (-11.4, -4.4, -13.4, -5.0, (1.0, .1, .1)), (-34.6, -25.8, -19.4, -9.8, (.8, 0, 1.4)), (-25.2, -15.4, -19.8, -9.8, (.6, 0, 1.4)), (-14.8, -5.6, -19.2, -9.8, (.8, 0, 1.4))): bloc_(x0, x1, 8.3, z0, z1, h)
    for o, u, n, L, H in (((-35.8, 5.0, -4.6), (0, 0, 1), (-1, .15, 0), 7.4, 9.0), ((-34.4, 10.4, -2.0), (0, 0, 1), (-1, .4, 0), 9.0, 4.4), ((-30.6, 10.6, 12.6), (1, 0, 0), (-.2, .6, 1), 4.2, 3.6), ((-9.0, 10.4, 12.8), (1, 0, 0), (.2, .6, 1), 4.6, 4.0), ((-8.9, 4.0, 14.0), (1, 0, 0), (.2, 0, 1), 2.4, 7.4), ((-23.2, 2.0, 18.0), (1, 0, 0), (0, 0, 1), 3.4, 3.4), ((-30.4, 5.2, 14.0), (1, 0, 0), (-.3, 0, 1), 2.0, 7.0), ((-29.6, 5.0, -19.6), (1, 0, 0), (0, .1, -1), 3.0, 7.6), ((-14.6, 6.2, -19.4), (1, 0, 0), (0, .1, -1), 3.4, 6.4), ((-4.4, 6.0, -5.0), (0, 0, 1), (1, .1, 0), 5.4, 6.4)): mousse(b, o, u, (0, 1, 0), n, L, H)
# ------------------------------------------------------------------ la tete
@os_("tete", "torse", 0, 101, 0)
def tete(b):
    m = LIS; D = lambda *q: [A_(*p) for p in q]
    b.nappe([cadre_(y, hx, hz, 2.4, 0, cz) for y, hx, hz, cz in ((100.6, 5.8, 5.0, 2.4), (104, 6.8, 6.6, 2.2), (109, 7.4, 8.0, 2.4), (114, 7.4, 8.4, 2.6), (117, 6.4, 7.6, 2.8), (118.8, 3.8, 5.4, 3.4))], m[1], bas=FON, haut=m[1], c=np.full((6, 8), .86))
    # le front, sous la meche du milieu ; le haut du crane
    f4(b, D((-5.2, 111.4, 11.6), (5.2, 111.4, 11.6), (4.6, 116.4, 11.8), (-4.6, 116.4, 11.8)), (0, 0, -5), tile=3.2, sans="-z"); f4(b, D((5.0, 110.8, 11.4), (7.2, 110.8, 8.6), (6.8, 116.2, 8.6), (4.6, 116.2, 11.6)), (-2, 0, -4), True, tile=3.2, sans="-z")
    f4(b, D((-1.05, 115.6, 14.3), (1.05, 115.6, 14.3), (1.05, 119.6, 11.4), (-1.05, 119.6, 11.4)), (0, 0, -8), mat=m); f4(b, D((1.1, 116.2, 13.9), (3.1, 116.4, 12.9), (2.6, 118.4, 10.8), (1.1, 119.2, 11.2)), (0, 0, -7), True, mat=m); f4(b, D((1.5, 114.8, 13.6), (3.5, 115.2, 12.6), (3.3, 117.2, 12.2), (1.5, 117.2, 13.2)), (0, 0, -4), True, mat=m)
    f4(b, D((0, 113.5, 15.0), (1.85, 115.1, 14.3), (2.0, 116.7, 14.1), (0, 115.3, 14.9)), (0, 0, -3.5), True, mat=m, bis=.32)
    [meche(b, P, l, 2.2, N, bis=.5, deux=x_) for P, l, N, x_ in ((((0, 119.2, 9), (0, 119.7, 4.4), (0, 118.6, -1.4), (0, 115.6, -5.4), (0, 112.6, -6.6)), 3.6, ((0, .8, .6), (0, 1, 0), (0, .9, -.5), (0, .4, -1), (0, 0, -1)), False), (((3.3, 117.8, 9.4), (3.4, 118.9, 4.4), (3.6, 117.8, -1.0), (3.6, 114.8, -4.9), (3.8, 111.8, -6.0)), 2.9, ((.3, .8, .5), (.3, 1, 0), (.3, .9, -.5), (.3, .4, -1), (.3, 0, -1)), True), (((5.4, 116.4, 9.4), (6.1, 117.2, 4.4), (6.2, 116.0, -.6), (6.2, 113.2, -4.2)), 2.8, ((.6, .7, .5), (.7, .8, 0), (.7, .7, -.4), (.7, .3, -.8)), True))]
    # les arcades, froncees : epaisses vers le nez, cassees vers la tempe
    f4(b, D((-.8, 110.2, 13.3), (.8, 110.2, 13.3), (.8, 112.4, 12.9), (-.8, 112.4, 12.9)), (0, 0, -4), mat=m, bis=.3)
    f4(b, D((.75, 110.0, 14.1), (3.9, 110.9, 13.6), (3.2, 113.5, 13.4), (.75, 112.3, 13.9)), (0, 0, -4), True, mat=m, bis=.45); f4(b, D((3.9, 110.95, 13.55), (5.4, 112.2, 12.4), (5.3, 114.1, 12.0), (3.2, 113.45, 13.35)), (0, 0, -4), True, mat=m, bis=.4); f4(b, D((5.4, 112.2, 12.4), (6.9, 110.9, 10.6), (7.0, 112.5, 10.0), (5.3, 114.1, 12.0)), (-1, 0, -3.5), True, mat=m, bis=.4)
    [meche(b, P, .28, .4, (0, 0, 1), "sc_dore", .05, deux=True, c=.95) for P in (((1.2, 112.0, 13.98), (2.6, 112.7, 13.6), (4.4, 113.2, 13.0)), ((1.3, 110.9, 14.0), (2.4, 111.6, 13.9), (3.6, 111.9, 13.55)))] if 0 else None
    for s in (-1, 1):   # l'orbite, et l'oeil turquoise qui luit dedans
        q = lambda P: [A_(s*x, y, z) for x, y, z in P][::s]; b.face(q(((.8, 109.0, 11.0), (6.2, 109.2, 9.2), (6.2, 112, 9.4), (.8, 111.2, 11.2))), "sc_ebene"); b.face(q(((1.9, 109.45, 11.45), (4.9, 109.75, 10.75), (5.1, 111.3, 10.75), (1.7, 110.7, 11.45))), SAR, .55, uv=[(.1, .3), (.3, .3), (.3, .1), (.1, .1)])
        b.face(q(((2.4, 109.8, 11.62), (3.6, 109.85, 11.40), (4.15, 110.85, 11.28), (2.2, 110.3, 11.65))), "co_oeil", 1., fl=LUEUR, uv=[(0, 1), (1, 1), (1, 0), (0, 0)][::s]); b.face(q(((1.5, 109.2, 11.8), (4.6, 109.4, 11.5), (5.2, 111.3, 11.3), (1.4, 110.8, 11.85))), "sc_fil", .55, fl=LUEUR | HALO)
    # le nez et les pommettes
    f4(b, D((-1.0, 108.0, 15.1), (1.0, 108.0, 15.1), (.78, 111.0, 13.5), (-.78, 111.0, 13.5)), (0, 0, -5), mat=m, bis=.32); f4(b, D((.85, 107.6, 13.9), (1.85, 107.7, 13.0), (1.7, 109.0, 12.8), (.85, 109.3, 13.6)), (0, 0, -4), True, mat=m, bis=.34); f4(b, D((-1.0, 107.55, 14.5), (1.0, 107.55, 14.5), (1.0, 108.1, 15.05), (-1.0, 108.1, 15.05)), (0, 0, -3), mat=m, bis=.15)
    f4(b, D((1.7, 106.8, 12.4), (5.6, 107.0, 10.2), (6.3, 109.7, 9.6), (1.5, 109.5, 12.0)), (0, 0, -5), True, mat=m, bis=.35); f4(b, D((3.0, 104.8, 11.4), (5.4, 104.8, 9.6), (5.7, 107.1, 10.1), (1.9, 106.9, 12.3)), (0, 0, -5), True, mat=m, bis=.3)
    # la moustache : un toit qui tombe de part et d'autre de la bouche et se retrousse
    meche(b, ((-3.2, 106.75, 12.6), (0, 107.05, 13.3), (3.2, 106.75, 12.6)), 1.9, 3.0, (0, 0, 1), bis=.42, bouts=(False, False)); meche(b, ((2.9, 106.8, 12.65), (4.0, 106.0, 12.1), (4.6, 104.0, 11.6), (5.0, 103.35, 11.4), (6.4, 102.7, 10.6)), (1.9, 1.85, 1.6, 1.5, 1.3), 2.9, ((0, 0, 1), (.2, 0, 1), (.35, 0, 1), (.4, 0, 1), (.6, 0, 1)), bis=.4, deux=True)
    pv(b, -3.0, 3.0, 105.2, 106.4, 8, 11.6, mat="sc_ebene", arete="sc_ebene", bis=.1); f4(b, D((-2.9, 104.7, 13.0), (2.9, 104.7, 13.0), (2.6, 105.85, 12.7), (-2.6, 105.85, 12.7)), (0, 0, -4), mat=m, bis=.35)
    # la barbe : des cannelures qui s'ouvrent, un bloc grave au bout de chacune
    f4(b, D((-1.95, 102.5, 14.7), (1.95, 102.5, 14.7), (1.25, 104.9, 12.7), (-1.25, 104.9, 12.7)), (0, 0, -6), mat=m, bis=.25, sans="-y"); f4(b, D((2.05, 102.5, 14.4), (4.2, 102.5, 13.2), (3.0, 104.9, 11.9), (1.3, 104.9, 12.6)), (0, 0, -6), True, mat=m, bis=.25, sans="-y"); f4(b, D((4.25, 102.5, 13.1), (6.0, 102.6, 11.4), (4.4, 104.9, 10.8), (3.05, 104.9, 11.8)), (0, 0, -6), True, mat=m, bis=.25, sans="-y")
    f4(b, D((-2.15, 98.3, 15.1), (2.15, 98.3, 15.1), (2.05, 102.8, 15.6), (-2.05, 102.8, 15.6)), (0, 0, -6.5), mat=m, bis=.45, mats={"+z": ("co_sceau_a",)}); f4(b, D((2.25, 98.9, 14.7), (5.1, 99.3, 13.0), (5.2, 103.0, 13.4), (2.2, 102.7, 15.1)), (-1, 0, -6.5), True, mat=m, bis=.42, mats={"+z": ("co_sceau_b",)}); f4(b, D((5.15, 99.4, 12.9), (6.6, 100.0, 10.6), (6.8, 103.2, 10.8), (5.25, 103.0, 13.2)), (-2, 0, -5), True, mat=m, bis=.35)
    f4(b, D((5.5, 103.2, 11.0), (8.8, 102.9, 8.6), (7.0, 107.0, 8.6), (4.8, 106.9, 10.4)), (-1.5, 0, -4), True, mat=m, bis=.4); f4(b, D((5.9, 99.8, 11.6), (9.0, 100.3, 8.3), (9.3, 103.6, 8.5), (6.0, 103.5, 11.8)), (-2, 0, -4.4), True, mat=m, bis=.45, mats={"+z": ("co_sceau_c",)})
    meche(b, ((6.3, 112.0, 9.2), (6.4, 108.6, 8.9), (5.9, 105.6, 9.0)), 1.6, 3.4, (.6, 0, 1), bis=.35, deux=True); meche(b, ((7.3, 111.6, 7.8), (7.5, 108.2, 7.4), (7.3, 105.0, 7.0)), 1.7, 3.4, (.8, 0, .8), bis=.35, deux=True); meche(b, ((7.4, 108.0, 6.4), (8.2, 105.6, 6.2), (9.3, 103.6, 5.8), (8.9, 101.4, 5.4)), (2.0, 2.4, 2.8, 2.2), 3.2, (.75, .1, .75), bis=.45, deux=True); meche(b, ((7.8, 111.0, 5.4), (8.1, 108.0, 4.8), (8.0, 105.0, 4.4)), 2.2, 2.6, (1, 0, .3), bis=.35, deux=True)
    # la grande meche brisee des tempes, puis les pierres de la chevelure, en ecailles vers la nuque
    meche(b, ((5.8, 113.6, 11.0), (7.2, 112.1, 9.8), (9.2, 109.8, 7.2), (9.3, 107.9, 7.4), (8.2, 107.3, 8.6)), (2.0, 2.5, 2.7, 2.3, 1.7), 2.6, ((.4, .3, 1), (.6, .25, .8), (.8, .1, .6), (.8, 0, .6), (.6, 0, .8)), bis=.5, deux=True); meche(b, ((8.4, 109.6, 4.2), (10.1, 107.6, 3.2), (9.8, 105.6, 4.0), (8.6, 105.2, 5.2)), (2.0, 2.4, 2.1, 1.5), 2.4, ((.9, .1, .5), (1, 0, .4), (1, 0, .4), (.8, 0, .6)), bis=.45, deux=True)
    for s in (-1, 1):
        for z0, z1, y0, y1, X in ((1.0, 3.6, 107.6, 111.0, 9.3), (-1.0, 1.4, 107.8, 110.6, 9.0), (-4.0, -.6, 106.0, 109.3, 9.7), (-6.8, -3.2, 109.6, 112.8, 7.7), (-6.9, -3.4, 106.6, 109.9, 8.3), (-1.0, 1.9, 104.9, 107.6, 9.0), (-4.8, -1.1, 103.4, 106.1, 9.5), (.4, 3.6, 103.0, 106.0, 8.3), (-6.6, -3.6, 102.6, 105.6, 7.9), (-3.4, .5, 100.6, 103.5, 8.0), (.6, 4.8, 100.2, 103.0, 7.3), (-5.4, -3.2, 99.4, 102.3, 6.6)): pv(b, *sorted((s*(X-3.4), s*X)), y0, y1, z0, z1, rot(-20, 0, 0), mat=MAR, tile=3.2, bis=.45)
    for y0, y1, X, z in ((106.6, 111.2, (-6.0, -2.0, 2.0, 6.0), -8.0), (102.6, 107.0, (-6.4, -2.2, 2.2, 6.4), -7.4), (99.4, 103.0, (-4.4, 0, 4.4), -5.4)):
        for x0, x1 in zip(X[:-1], X[1:]): pv(b, x0+.1, x1-.1, y0, y1, z, z+3.6, rot(8, 0, 0), mat=MAR, tile=3.4, bis=.6)
    for s in (-1, 1): [pv(b, *sorted((s*6.2, s*8.2)), y, y+4, z, z+3, rot(6, 0, 0), mat=MAR, tile=3.4, bis=.5) for y, z in ((106.4, -7.0),)]
    # les lauriers d'or, feuille a feuille, noues derriere
    F = [((6.2, 115.0, 11.4), (1.8, 117.2, 14.8), 1.0, (.3, .5, .9)), ((7.7, 115.2, 10.0), (5.3, 119.3, 11.8), .98, (.6, .2, .8)), ((7.9, 113.5, 10.6), (4.2, 114.9, 13.6), 1.0, (.5, .25, .9)), ((8.9, 113.8, 7.6), (9.0, 117.5, 9.0), .80, (.95, 0, .35)), ((8.5, 112.1, 9.4), (6.6, 113.0, 12.0), .78, (.6, -.1, .85)), ((9.1, 112.4, 7.0), (10.5, 114.8, 8.0), .64, (.8, .2, .5)), ((8.9, 111.9, 5.6), (10.6, 111.7, 7.4), .62, (.7, .3, .6)), ((8.8, 112.4, 6.4), (9.3, 110.0, 8.0), .60, (.9, 0, .5)),
        ((8.0, 115.2, 4.4), (6.3, 119.2, 7.6), .92, (.9, .4, .1)), ((8.9, 114.4, 4.4), (8.9, 115.8, 8.8), .92, (1, .2, 0)), ((8.4, 114.8, 1.8), (7.4, 118.6, 4.4), .90, (.95, .4, 0)), ((9.2, 113.4, 1.8), (9.2, 114.0, 6.0), .90, (1, .1, 0)), ((9.0, 113.4, -.8), (8.9, 115.8, 2.6), .82, (1, .2, 0)), ((8.6, 114.2, -.8), (8.0, 117.2, -.2), .76, (.95, .4, -.1)), ((9.2, 112.6, .4), (9.5, 111.8, 3.6), .72, (1, 0, 0)), ((8.7, 113.0, -1.4), (7.6, 116.0, -2.4), .74, (.9, .4, -.3)),
        ((9.0, 112.6, -.8), (8.7, 110.6, -4.0), .86, (.95, .1, -.4)), ((8.8, 113.2, -1.6), (7.7, 113.8, -5.6), .84, (.85, .3, -.6)), ((6.6, 112.4, -5.4), (8.6, 115.0, -4.4), .78, (.6, .3, -.8)), ((5.4, 111.4, -7.2), (8.0, 111.9, -6.4), .82, (.4, .1, -1)), ((4.4, 112.2, -7.4), (6.3, 115.0, -6.4), .80, (.3, .3, -1)), ((3.0, 111.0, -8.4), (5.6, 110.2, -8.0), .80, (.2, 0, -1)), ((2.4, 111.8, -8.4), (3.9, 114.4, -7.6), .78, (.2, .2, -1)), ((.6, 111.2, -9.0), (3.2, 111.8, -8.8), .74, (0, .1, -1))]
    def feuille_(o, c, l, n, k, nerv):
        """Une feuille de laurier epaisse : deux pans autour d'une arete, le bord clair, la nervure gravee."""
        l *= 1.14; d = unit(c-o); L = np.linalg.norm(c-o)*1.0; n = unit(n-d*(n@d)); w = np.cross(d, n); e = .46*l; C = ((0, .10), (.22, .74), (.50, 1.), (.78, .64), (1., 0)); B_ = lambda sg, h, f=1.: [o+d*L*a+w*sg*l*c*f+n*h for a, c in C]; M = [o+d*L*a+n*(e+h) for a, h in ((0, .1), (.22, .34*l), (.50, .42*l), (.78, .26*l), (1., -.1))]; F_ = lambda q, m, k_, h: b.face(q if np.cross(q[2]-q[0], q[3]-q[1])@h > 0 else [q[1], q[0], q[3], q[2]], m, k_)
        for sg in (1, -1):
            T, U = B_(sg, e*.55), B_(sg, -e*.6)
            for i in range(4): F_([T[i], T[i+1], M[i+1], M[i]], ORL, k*(1.10 if sg*w[1] > 0 else .92), n); F_([U[i], U[i+1], T[i+1], T[i]], ORC, k*.96, (T[i]+T[i+1])/2-(M[i]+M[i+1])/2)
            if nerv: [F_([M[i]*.55+T[i]*.45+n*.05+d*(-.16*l), M[i]*.55+T[i]*.45+n*.05, M[i]*.94+T[i]*.06+n*.05-d*.9*l, M[i]*.94+T[i]*.06+n*.05-d*1.06*l], ORF, 1.1, n) for i in (2, 3)]
        U0, U1 = B_(1, -e*.6), B_(-1, -e*.6); [F_([U0[i], U0[i+1], U1[i+1], U1[i]], ORL, k*.7, -n) for i in range(4)]
        if nerv: [F_([M[i]-w*.10*l+n*.04, M[i+1]-w*.08*l+n*.04, M[i+1]+w*.08*l+n*.04, M[i]+w*.10*l+n*.04], ORF, 1.1, n) for i in range(4)]
    for i, (a, c, l, n) in enumerate(F):
        for s in (-1, 1): feuille_(A_(*a)*(s, 1, 1), A_(*c)*(s, 1, 1), l, A_(*n)*(s, 1, 1), .96+.06*(i % 3), i < 5 or i in (8, 9, 10, 11, 16, 17))
    for i, (x, y, z) in enumerate(((8.6, 113.0, 8.4), (9.1, 113.0, 1.0), (4.4, 111.6, -7.8))): [b.boite((s*x-.6, y-.6, z-.6), (s*x+.6, y+.6, z+.6), ORL, rot(20, 30, 45), None, .2, ORC) for s in (-1, 1)]
    b.boite((-1.2, 110.4, -9.8), (1.2, 112.4, -8.4), ORL, rot(0, 0, 45), None, .4, ORC)
PEND = ("gland", "papier_d", "papier_g", "pend_a_d", "pend_a_g", "pend_b_d", "pend_b_g", "pend_c_d", "pend_c_g")   # ce qui pend tout droit, quoi que fasse le reste
# ------------------------------------------------------------------ les poses (degres : x, y, z) ; les pieds et les poings vont ou on leur dit d'aller
def matrices(p):
    R = {}
    for n, (par, o, _) in OS.items():
        A = rot(*p.get(n, (0, 0, 0))); o = np.array(o, float)
        if par is None: R[n] = (A, o+(0, p.get("_y", 0), p.get("_z", 0)))
        else: P, t = R[par]; R[n] = (np.eye(3) if n in PEND else P@A, P@o+t)
    return R
def cherche(p, os_l, libres, but, repos=.004):
    """Moindres carres : tourne les os libres [(os, axe), ...] jusqu'a ce que but(matrices) soit nul ; repos : ils s'eloignent le moins possible du depart."""
    v0 = np.array([p.get(n, (0, 0, 0))[a] for n, a in libres], float); v = v0.copy()
    def e(v):
        for (n, a), x in zip(libres, v): q = list(p.get(n, (0, 0, 0))); q[a] = float(x); p[n] = tuple(q)
        return np.r_[but(matrices(p)), (v-v0)*repos]
    l = 1.
    for _ in range(60):
        r = e(v); J = np.stack([(e(v+np.eye(len(v))[i]*.5)-r)/.5 for i in range(len(v))], 1); d = np.linalg.solve(J.T@J+l*np.eye(len(v))*.02, -J.T@r); d = np.clip(d, -25, 25); v2 = v+d
        if (e(v2)**2).sum() < (r**2).sum(): v = v2; l = max(l*.4, 1e-3)
        else: l *= 4
        if abs(d).max() < .02: break
    e(v); return p
def pied_a(p, c, x, z, y=0., lacet=0., pointe=0., pli=40., ouvre=0.):
    """Pose la plante du pied (c : d ou g) en (x, z), a plat ou sur la pointe, tournee de lacet."""
    s = -1 if c == "d" else 1; p.setdefault("cuisse_"+c, (-pli*.6, s*ouvre, 0)); p.setdefault("tibia_"+c, (pli, 0, 0)); R0 = rot(pointe, lacet, 0); S_ = A_(s*20., 0, 0)-PIVOT["pied_"+c]; av = A_(s*20., 0, 14.)-PIVOT["pied_"+c]
    def but(M): A, t = M["pied_"+c]; return np.r_[A@S_+t-A_(x, y, z), (A@av+t-(A@S_+t)-R0@A_(0, 0, 14.))*.8, (A@A_(1, 0, 0)-R0@A_(1, 0, 0))*8, max(0, -p["tibia_"+c][0])*.5]
    return cherche(p, None, [("cuisse_"+c, 0), ("cuisse_"+c, 1), ("cuisse_"+c, 2), ("tibia_"+c, 0), ("pied_"+c, 0), ("pied_"+c, 1), ("pied_"+c, 2)], but)
def poing_a(p, c, x, y, z, depart=((-40, 0, 0), (-40, 0, 0)), vers=None):
    """Amene le poing en ce point ; depart : la pose d'ou l'on cherche (elle choisit le cote du coude) ; vers : ou pointent les phalanges."""
    s = -1 if c == "d" else 1; f = lambda q: (q[0], -s*q[1], -s*q[2]); p["bras_"+c], p["avant_"+c] = f(depart[0]), f(depart[1]); P_ = COUDE+RA@A_(-.6, K0-9.0, 1.6); P_ = P_*A_(-s, 1, 1)-PIVOT["main_"+c]; W = (COUDE+RA@A_(-.6, K0-16., 1.6))*A_(-s, 1, 1)-PIVOT["main_"+c]
    def but(M): A, t = M["main_"+c]; q = A@P_+t; return np.r_[q-A_(x, y, z), () if vers is None else (unit(A@(W-P_))-unit(vers))*5]
    L = [("bras_"+c, 0), ("bras_"+c, 1), ("bras_"+c, 2), ("avant_"+c, 0), ("avant_"+c, 1)]+([("main_"+c, 0), ("main_"+c, 2)] if vers is not None else []); return cherche(p, None, L, but, .012)
def suit(p, k=.75):
    """La jupe s'ecarte devant les cuisses levees."""
    for c, s in (("d", -1), ("g", 1)): a = p.get("cuisse_"+c, (0, 0, 0)); p.setdefault("jupe_"+c, (min(0, a[0])*k*.62+max(0, a[0])*.4, 0, a[2]*.4+s*max(0, -a[0]-20)*.10))
    m = min(p.get("cuisse_d", (0, 0, 0))[0], p.get("cuisse_g", (0, 0, 0))[0]); M = max(p.get("cuisse_d", (0, 0, 0))[0], p.get("cuisse_g", (0, 0, 0))[0]); p.setdefault("tablier", (min(0, m)*.30-6*(m < -20), 0, 0)); p.setdefault("jupe_dos", (max(0, M)*.55+4, 0, 0)); return p
def P_(pieds, poings=(), **k):
    p = dict(k); [pied_a(p, *q[:3], **(q[3] if len(q) > 3 else {})) for q in pieds]; [poing_a(p, *q) for q in poings]; return suit(p)
OUV = dict(doigts_g=(0, 0, 20), bouts_g=(0, 0, 62)); large = lambda e=6., z=0., **k: (("d", -20-e, z), ("g", 20+e, z))
def poses():
    haut, devant, bas_ = ((-165, 0, 12), (-35, 0, 0)), ((-70, 0, 0), (-30, 0, 0)), ((-35, 0, 0), (-10, 0, 0)); O = {}
    O["debout"] = P_(large(1.5), bassin=(0, 0, 0), _y=-.4, bras_d=(-2, 0, 0), bras_g=(-2, 0, 0), avant_d=(-6, 0, 0), avant_g=(-6, 0, 0))
    # a genoux, le poing droit au sol, l'avant-bras gauche sur le genou (la premiere image)
    G_ = lambda **k: P_((("d", -21, -30, dict(pointe=66, y=9, pli=95)), ("g", 24, 20, dict(lacet=10, pli=70))), (("d", -30, 9.5, 24, ((-50, 0, -4), (-6, 0, 0)), (0, -1, .1)), ("g", 24, 36, 33, ((-40, 0, 0), (-70, 0, 0)))), _y=-27.5, _z=-4, **k)
    O["genou"] = G_(bassin=(8, 6, -5), torse=(20, 6, -7), tete=(20, -10, 6)); O["genou_tete"] = G_(bassin=(8, 6, -5), torse=(16, 4, -6), tete=(-14, -6, 4))
    O["leve"] = P_((("d", -23, -24, dict(pointe=60, y=8, pli=80)), ("g", 25, 18, dict(lacet=10, pli=50))), (("d", -48, 40, 14, ((-10, 0, -16), (-30, 0, 0))), ("g", 50, 38, 16, ((-10, 0, -16), (-30, 0, 0)))), _y=-20, _z=-2, bassin=(4, 4, 0), torse=(-4, 4, 0), tete=(-4, -4, 0))
    # les poings : l'elan, le coup
    for c, s in (("d", 1), ("g", -1)):
        a, b_ = ("d", "g") if s > 0 else ("g", "d"); m = -s   # a : le bras qui frappe ; m : son cote
        O["arme_"+c] = P_(((a, m*33, -10, dict(lacet=m*22)), (b_, -m*33, 9, dict(lacet=-m*14))), ((a, m*60, 106, -16, ((-60, 0, -70), (-95, 0, 0))), (b_, -m*42, 58, 46, ((-60, 0, 0), (-30, 0, 0)))), _y=-14, _z=-2, bassin=(0, -s*8, 0), torse=(-4, -s*24, s*4), tete=(4, s*30, 0))
        O["poing_"+c] = P_(((a, m*30, -20, dict(pointe=20, y=1.5, lacet=m*14)), (b_, -m*30, 16, dict(lacet=-m*10))), ((a, m*1, 46, 84, ((-80, 0, 0), (-10, 0, 0)), (0, -.25, 1)), (b_, -m*46, 62, -16, ((10, 0, -16), (-70, 0, 0)))), _y=-13, _z=11, bassin=(12, s*16, 0), torse=(20, s*34, 0), tete=(-14, -s*42, 0))
    # la main a plat sur le sol, l'autre bras rejete en arriere (la derniere image)
    O["frappe"] = P_((("d", -23, -30, dict(pointe=62, y=8.5, pli=80)), ("g", 28, 20, dict(lacet=12, pli=60))), (("d", -26, 7.5, 32, ((-50, 0, 0), (-6, 0, 0)), (0, -1, .15)), ("g", 74, 84, 2, ((0, 0, -70), (-10, 0, 0)))), _y=-25, _z=0, bassin=(12, 4, -8), torse=(26, 8, -14), tete=(-26, -8, 14), **OUV)
    O["leve_poings"] = P_((("d", -26, -4, dict(lacet=-10)), ("g", 26, -4, dict(lacet=10))), (("d", -15, 146, -8, haut), ("g", 15, 146, -8, haut)), _y=-3, _z=-2, bassin=(-6, 0, 0), torse=(-20, 0, 0), tete=(-6, 0, 0))
    O["abat_poings"] = P_((("d", -27, -10, dict(lacet=-10, pli=70)), ("g", 27, -10, dict(lacet=10, pli=70))), (("d", -14, 8.5, 48, bas_, (0, -1, .2)), ("g", 14, 8.5, 48, bas_, (0, -1, .2))), _y=-24, _z=-12, bassin=(30, 0, 0), torse=(38, 0, 0), tete=(-40, 0, 0))
    # le rocher : il l'arrache, le leve, le lance
    O["arrache"] = P_((("d", -27, -10, dict(lacet=-10, pli=70)), ("g", 27, -10, dict(lacet=10, pli=70))), (("d", -20, 13, 42, bas_), ("g", 20, 13, 42, bas_)), _y=-25, _z=-10, bassin=(26, 0, 0), torse=(36, 0, 0), tete=(-26, 0, 0), doigts_d=(0, 0, 10), doigts_g=(0, 0, -10) if 0 else (0, 0, 10))
    O["brandit"] = P_((("d", -26, -8, dict(lacet=-10)), ("g", 26, 4, dict(lacet=10))), (("d", -19, 137, 4, haut), ("g", 19, 137, 4, haut)), _y=-4, _z=-3, bassin=(-5, 0, 0), torse=(-14, 0, 0), tete=(6, 0, 0))
    O["lance"] = P_((("d", -26, -18, dict(pointe=20, y=1, lacet=-10)), ("g", 26, 16, dict(lacet=10))), (("d", -17, 88, 54, devant), ("g", 17, 88, 54, devant)), _y=-9, _z=9, bassin=(14, 0, 0), torse=(26, 0, 0), tete=(-24, 0, 0))
    # la charge, epaule droite en avant ; le bond
    O["ramasse"] = P_((("d", -25, -20, dict(pointe=20, y=1, lacet=-14)), ("g", 25, 14, dict(lacet=6, pli=60))), (("d", -30, 60, 40, ((-50, 0, 0), (-95, 0, 0))), ("g", 46, 50, -20, ((26, 0, -8), (-40, 0, 0)))), _y=-15, _z=-2, bassin=(16, 24, 0), torse=(24, 34, 0), tete=(-24, -44, 0))
    O["tapi"] = P_((("d", -25, -5, dict(lacet=-14, pli=90)), ("g", 25, -5, dict(lacet=14, pli=90))), (("d", -44, 30, -24, ((30, 0, -10), (-20, 0, 0))), ("g", 44, 30, -24, ((30, 0, -10), (-20, 0, 0)))), _y=-24, _z=-6, bassin=(24, 0, 0), torse=(26, 0, 0), tete=(-32, 0, 0))
    O["vole"] = P_((), (("d", -18, 140, 2, haut), ("g", 18, 140, 2, haut)), bassin=(4, 0, 0), torse=(-22, 0, 0), tete=(10, 0, 0), cuisse_d=(-58, 0, -6), tibia_d=(88, 0, 0), pied_d=(16, 0, 0), cuisse_g=(-34, 0, 6), tibia_g=(70, 0, 0), pied_g=(18, 0, 0))
    # sans force, puis la chute
    O["lasse"] = P_((("d", -23, -25, dict(pointe=62, y=8, pli=95)), ("g", 23, -25, dict(pointe=62, y=8, pli=95))), (("d", -25, 8.5, 31, bas_, (0, -1, 0)), ("g", 25, 8.5, 31, bas_, (0, -1, 0))), _y=-29, _z=-3, bassin=(22, 0, 0), torse=(26, 0, 5), tete=(26, 0, 6))
    O["meurt"] = P_((("d", -23, -25, dict(pointe=62, y=8, pli=95)), ("g", 23, -25, dict(pointe=62, y=8, pli=95))), (("d", -50, 24, 6, ((0, 0, -10), (-10, 0, 0))), ("g", 50, 24, 6, ((0, 0, -10), (-10, 0, 0)))), _y=-29, _z=-3, bassin=(2, 0, 0), torse=(-16, 0, 0), tete=(-34, 0, 8), **{k: v for k, v in OUV.items()}, doigts_d=(0, 0, 0))
    for q in O.values(): q.update({k: tuple(round(float(x), 2) for x in v) for k, v in q.items() if not k.startswith("_")})
    return O
POSES = poses()
# les gestes : (tick, pose) ; les durees sont celles de ColosseDieu.java
ANIMS = {"eveil": [(0, "genou"), (64, "genou"), (80, "genou_tete"), (94, "genou_tete"), (110, "leve"), (134, "debout")],
    "poings": [(0, "debout"), (11, "arme_d"), (15, "arme_d"), (19, "poing_d"), (24, "poing_d"), (33, "arme_g"), (36, "arme_g"), (40, "poing_g"), (45, "poing_g"), (56, "debout")],
    "frappe": [(0, "debout"), (13, "arme_d"), (18, "arme_d"), (23, "frappe"), (40, "frappe"), (58, "debout")], "seisme": [(0, "debout"), (16, "leve_poings"), (24, "leve_poings"), (29, "abat_poings"), (46, "abat_poings"), (64, "debout")],
    "rocher": [(0, "debout"), (14, "arrache"), (24, "arrache"), (38, "brandit"), (46, "brandit"), (51, "lance"), (60, "lance"), (74, "debout")], "charge": [(0, "debout"), (13, "ramasse"), (58, "ramasse"), (72, "debout")],
    "bond": [(0, "debout"), (12, "tapi"), (18, "tapi"), (24, "vole"), (38, "vole"), (43, "abat_poings"), (56, "abat_poings"), (74, "debout")], "lasse": [(0, "debout"), (12, "lasse"), (66, "lasse"), (84, "debout")], "mort": [(0, "debout"), (16, "meurt"), (46, "meurt"), (58, "lasse"), (110, "lasse")]}
@os_("roche", None, 0, 0, 0)
def roche(b):
    """Le quartier de roc qu'il arrache et lance ; en petit, les pierres que ses coups font sauter du sol."""
    for x0, x1, y0, y1, z0, z1, R_ in ((-8, 6, -6, 7, -7, 6, (12, 20, 8)), (-3, 10, -9, 3, -4, 9, (-14, 38, 16)), (-10, 2, -8, 2, -9, 3, (24, -18, -12)), (-4, 7, 1, 10, -8, 3, (-10, 62, 20)), (0, 9, -4, 6, 2, 10, (30, 10, -24))): pv(b, x0, x1, y0, y1, z0, z1, rot(*R_), jeu=1.1, bis=.6, tile=4.2)
    for x, y, z, k in ((-5.5, -7, 5, 3), (7, 5.5, -4, 2.6), (3, -7.6, -6, 2.8)): pv(b, x-k, x+k, y-k*.7, y+k*.7, z-k, z+k, rot(20*k, 33*k, 11*k), jeu=.6, mat=FON, arete=FON)
# ------------------------------------------------------------------ cuisson, assemblage, ecriture (comme le gardien et la Sibylle)
FICHIER_T = os.path.dirname(os.path.abspath(__file__))+"/titan.npz"
def cuire_(nom, rays=40, R=9.):
    """La cuisson de sculptures.py, avec des creux plus sombres : la pierre taillee de l'image vit de ses ombres."""
    import ctypes
    b = Bloc(nom); S[nom]["f"](b); affiner(b, S[nom]["fin"]); P = np.array([q[0] for q in b.q], np.float32); N_ = np.array([q[4] for q in b.q], np.float32); fl = np.array([q[5] for q in b.q]); so = ctypes.CDLL("/tmp/ile/occ.so"); g = lambda a: a.ctypes.data_as(ctypes.c_void_p); T_ = np.minimum(np.linalg.norm(P[:, 1]-P[:, 0], axis=1), np.linalg.norm(P[:, 2]-P[:, 1], axis=1)); w = np.clip(.06+.09*T_, .06, .40)[:, None, None].astype(np.float32); C = P*(1-w)+P.mean(1, keepdims=True)*w; nn = np.ascontiguousarray(np.repeat(N_, 4, 0)); pts = np.ascontiguousarray(C.reshape(-1, 3)+nn*.14); m = np.ascontiguousarray(P[(fl & HALO) == 0]); O = []
    for r_ in (R, 2.6): o = np.zeros(len(pts), np.float32); so.occ(g(m), ctypes.c_long(len(m)), g(pts), g(nn), ctypes.c_long(len(pts)), rays, ctypes.c_float(r_), g(o)); O.append(np.clip(o.reshape(-1, 4), 0, 1))
    F = []; nv = {}; cle = lambda v: tuple(np.round(v, 2))   # ce qui est rond : la normale de chaque coin est celle de ses voisines
    for p, uv, t, c, n, f in b.q:
        if t in (COR, 'co_torsade'): [nv.__setitem__(cle(v), nv.get(cle(v), 0)+n) for v in p]
    for i, (p, uv, t, c, n, f) in enumerate(b.q):
        n = np.stack([unit(nv[cle(v)]) for v in p]) if t in (COR, 'co_torsade') else np.broadcast_to(n, (4, 3)); k = np.ones(4) if f & LUEUR else (.24+.76*np.clip(O[0][i]*1.10, 0, 1))*(.66+.34*O[1][i])*(.24+.76*ombre(n)); F.append((np.stack([-p[:, 0]/16+.5, p[:, 1]/16, -p[:, 2]/16+.5], 1), uv, t, np.clip(c*k[:, None], 0, 1), n*(-1, 1, -1), f))
    return F
def visibles(F, rays=40):
    """Retire les facettes enfouies : aucun rayon n'en sort, dans l'os lui-meme (tools/vege/vis.c)."""
    import ctypes
    if not os.path.exists("/tmp/ile/vis.so"): return F
    so = ctypes.CDLL("/tmp/ile/vis.so"); g = lambda a: a.ctypes.data_as(ctypes.c_void_p); P = np.array([q[0] for q in F], np.float32)*16; N_ = np.ascontiguousarray(unit(np.cross(P[:, 2]-P[:, 0], P[:, 3]-P[:, 1])), np.float32); U_ = [(u, v) for u in (.08, .36, .64, .92) for v in (.08, .36, .64, .92)]; pts = np.ascontiguousarray(np.stack([(P[:, 0]*(1-u)+P[:, 1]*u)*(1-v)+(P[:, 3]*(1-u)+P[:, 2]*u)*v for u, v in U_], 1), np.float32); K = np.array([not q[5] & HALO for q in F]); T_ = np.ascontiguousarray(np.concatenate([P[K][:, [0, 1, 2]], P[K][:, [0, 2, 3]]]), np.float32); o = np.zeros(len(F), np.int32); so.voir(g(pts), g(N_), ctypes.c_long(len(F)), 16, g(T_), ctypes.c_long(len(T_)), rays, g(o)); return [q for q, k in zip(F, o) if k or q[5] & LUEUR]
def cuire_tout(seuls=None):
    SC.FICHIER, D = FICHIER_T, (charger() if seuls else {"_icones": {}})
    for n in seuls or OS: F = cuire_("titan_"+n); D["titan_"+n] = visibles(F); print(n, len(F), len(D["titan_"+n]), end=" | ", flush=True)
    print("\n", sum(len(D["titan_"+n]) for n in OS), "facettes"); ranger(D); return D
def charger():
    f = SC.FICHIER; SC.FICHIER = FICHIER_T; D = lire(); SC.FICHIER = f; return D
def assemble(D, pose, sans=("roche",)):
    R = matrices(POSES[pose] if isinstance(pose, str) else pose); F = []; K = np.diag((-1, 1, -1))
    for n in OS:
        if n in sans: continue
        A, t = R[n]; A_m = K@A@K; tm = K@t/16
        for p, uv, tx, c, nn, fl in D["titan_"+n]:
            if not fl & HALO: F.append(((p-(.5, 0, .5))@A_m.T+tm+(.5, 0, .5), uv, tx, c, nn[0], fl))
    return F
GANT = ("avant_d", "main_d", "doigts_d", "bouts_d")
def gantelet(D):
    """L'objet qu'il laisse : son avant-bras et son poing, tailles d'un seul tenant, dresses le long de y."""
    M = matrices({}); O, r = COUDE+RA@A_(0, K0*.62, 0), []; K = np.diag((-1., 1, -1))
    for n in GANT:
        for p, uv, t, c, nn, fl in D["titan_"+n]:
            if fl & HALO or t == MOU: continue
            q = (((p-(.5, 0, .5))@K*16+M[n][1]-O)@RA)@K*.40/16+(.5, .5, .5); r.append((q, uv, t, c, nn@K@RA@K, 0))
    return r
def icone():
    """L'icone du gantelet, au pixel : le poing ferme, vu de face, au-dessus du brassard grave."""
    from PIL import Image; I = np.zeros((32, 32, 4), np.uint8); al = np.random.default_rng(5)
    B, C, M, F, O, V, N, G = (246, 226, 204), (222, 194, 168), (190, 158, 134), (150, 116, 98), (78, 54, 46), (206, 126, 58), (58, 62, 74), (232, 184, 84)
    def r(x0, y0, x1, y1, c): I[y0:y1, x0:x1] = (*c, 255)
    r(7, 5, 26, 17, C)
    for k, (x, y) in enumerate(((7, 5), (12, 3), (17, 3), (22, 5))):   # quatre doigts replies
        r(x, y, x+4, 16, C); r(x, y, x+4, y+1, B); r(x, y, x+1, 11, B); r(x+3, y+1, x+4, 16, M); r(x, 9+(k in (0, 3)), x+4, 10+(k in (0, 3)), F); r(x, 10+(k in (0, 3)), x+3, 11+(k in (0, 3)), B); r(x+4, 5 if k in (0, 2) else 4, x+5, 16, O) if k < 3 else None
    r(12, 12, 26, 16, C); r(12, 12, 25, 13, B); r(12, 15, 26, 16, M); r(11, 12, 12, 16, O); r(12, 11, 25, 12, O); r(17, 13, 18, 15, M)   # le pouce, par-dessus
    for x, y in ((8, 6), (9, 7), (9, 8), (18, 5), (19, 6), (14, 11), (21, 13), (22, 14), (23, 7), (24, 8), (13, 6), (8, 13), (9, 14)): I[y, x, :3] = V
    r(8, 16, 25, 18, F); r(9, 16, 24, 17, M)   # le poignet
    r(6, 18, 27, 19, B); r(6, 19, 27, 21, N); r(6, 21, 27, 22, C); r(6, 22, 27, 25, N); r(6, 25, 27, 26, B); r(7, 26, 26, 28, C); r(9, 28, 24, 30, M)
    for x in range(7, 26, 4): r(x, 19, x+3, 20, C); r(x+2, 20, x+3, 21, C); r(x, 20, x+1, 21, C)
    for x in range(6, 27, 4): I[22, x:x+1, :3] = B; I[23, max(6, x-1):x+2, :3] = B; I[24, x:x+1, :3] = B; I[23, x, :3] = G
    for x in range(9, 25, 5): r(x, 27, x+1, 29, V)
    a = I[..., 3] > 0; ombre_ = np.linspace(1.04, .74, 32)[None, :, None]; I[..., :3] = np.clip(I[..., :3]*np.where((np.arange(32) > 21)[None, :, None], ombre_, 1), 0, 255); q = np.pad(a, 1); bord = (q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]) & ~a; I[bord] = (*O, 255)
    return Image.fromarray(I)
def ecrire(dossier):
    """maillages/titan_*.bin et titan.json ; puis le gantelet et son icone."""
    from formes import Forme; from PIL import Image; D = charger(); L = []; eclaire = lambda c, nn: np.clip(c/(.24+.76*ombre(nn))[:, None], 0, 1)
    D = {k: [(p, uv, t, c, nn/np.linalg.norm(nn, axis=1)[:, None], fl) for p, uv, t, c, nn, fl in Q] for k, Q in D.items()}   # les touffes de mousse, penchees, n'ont pas tout a fait des normales de longueur 1
    def forme(Q, decale): f = Forme(); f.q = [((p-(.5, 0, .5) if decale else p)*((-1, 1, -1) if decale else (1, 1, 1)), uv, t, eclaire(c, nn), np.broadcast_to((0., 1., 0.), (4, 3)) if fl & LUEUR else nn*((-1, 1, -1) if decale else (1, 1, 1)), fl) for p, uv, t, c, nn, fl in Q]; return f
    for n in ("papier_d", "papier_g"): D["titan_"+n] = [(p, uv, t, np.clip(c*1.4+.1, 0, 1), nn, fl) for p, uv, t, c, nn, fl in D["titan_"+n]]   # du papier : plus blanc que le marbre
    D["titan_roche"] = [(p, uv, t, np.clip(c*1.3, 0, 1), nn, fl) for p, uv, t, c, nn, fl in D["titan_roche"]]
    for n, (par, o, _) in OS.items(): f = forme(D["titan_"+n], True); open(f"{dossier}/titan_{n}.bin", "wb").write(f.octets()); L.append(dict(nom=n, parent=par or "", o=[round(v/16, 5) for v in o], images=list(f.textures())))
    Q = gantelet(D); f = forme(Q, False); open(f"{dossier}/gantelet_colosse.bin", "wb").write(f.octets()); noms = list(f.textures())
    icone().save("src/main/resources/assets/onepiecemod/textures/item/gantelet_colosse.png")
    json.dump(dict(os=L, poses=POSES, gestes=ANIMS, pend=PEND, gantelet=noms), open(f"{dossier}/titan.json", "w"), separators=(",", ":")); return sum(len(D["titan_"+n]) for n in OS)
if __name__ == "__main__": cuire_tout(sys.argv[1:] or None)
