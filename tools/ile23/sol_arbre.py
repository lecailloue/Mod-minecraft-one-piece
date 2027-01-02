"""Le sol du creux de l'arbre colossal, en un seul dessin de 44 blocs sur 44 : les racines partent du tertre et vont jusqu'aux parois sans jamais etre coupees, la terre se perd sous les feuilles mortes.
Ecrit tools/ile23/sol_arbre.png, que tools/ile23_arbre.py donne aux deux blocs du sol (sol_racines, et racine_seve qui eclaire). A relancer seulement si le dessin change. Repere : celui d'arbre.py (a vers l'est, b vers le sud)."""
import sys, numpy as np
from scipy import ndimage as nd
from PIL import Image
A = "src/main/resources/assets/onepiecemod/textures/block/ville/"; C, P = 44, 32; N = C*P; r = np.random.default_rng(1457); yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); ax, az = (xx+.5)/P-22, (yy+.5)/P-22; rr = np.hypot(ax, az)
def brou(m, n=N):   # un bruit doux, qui se referme
    g = r.random((n//m, n//m)); g = np.pad(g, 2, mode="wrap"); return nd.zoom(g, m, order=3)[2*m:2*m+n, 2*m:2*m+n]
def gros(a): return np.kron(a[::2, ::2], np.ones((2, 2)))
def mele(a, b, m): return a*(1-m[..., None])+b*m[..., None]
# ------------------------------------------------------------------ la terre, et le tapis brun sous les feuilles
k = .74+.22*brou(64)+.16*gros(brou(8))+.10*gros(r.random((N, N))); O = np.array((96, 65, 44))*k[..., None]; m = gros(r.random((N, N))); O[m < .025] *= .74; O[m > .985] *= 1.22
tapis = np.array((112, 78, 36))*(.72+.2*brou(32)+.16*gros(brou(8))+.2*gros(r.random((N, N))))[..., None]; bord = np.clip((rr-13.5-5.5*(brou(88)-.5)-2.4*(brou(16)-.5))/3.2, 0, 1); O = mele(O, tapis, (gros(r.random((N, N)))*.55+.22 < bord).astype(float))
# ------------------------------------------------------------------ une racine : on cherche, pour chaque point, la place la plus proche sur son chemin
def racine(Q, w, teinte, veine=0., on=None, ombre=.55, grain=.13):
    """Q : le chemin, en points ; w : sa demi-largeur tout du long ; veine : la demi-largeur de la seve, par rapport a w."""
    Q = np.array(Q); n = len(Q); w = np.broadcast_to(w, n); R = int(w.max())+12; x0, y0 = np.maximum(0, np.floor(Q.min(0)).astype(int)-R); x1, y1 = np.minimum(N, np.ceil(Q.max(0)).astype(int)+R)
    if x1 <= x0 or y1 <= y0: return
    D = np.full((y1-y0, x1-x0), 1e9, np.float32); J = np.zeros(D.shape, int)
    for i in range(0, n):
        q = int(w[i])+12; cx, cy = Q[i]; a0, a1, b0, b1 = max(x0, int(cx)-q), min(x1, int(cx)+q+1), max(y0, int(cy)-q), min(y1, int(cy)+q+1)
        if a1 <= a0 or b1 <= b0: continue
        d = (xx[b0:b1, a0:a1]-cx)**2+(yy[b0:b1, a0:a1]-cy)**2; s = np.s_[b0-y0:b1-y0, a0-x0:a1-x0]; m = d < D[s]; D[s][m] = d[m]; J[s][m] = i
    T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]+1e-6; D = np.sqrt(D); W = w[J]; dx, dy = xx[y0:y1, x0:x1]-Q[J, 0], yy[y0:y1, x0:x1]-Q[J, 1]; cote = T[J, 0]*dy-T[J, 1]*dx; V = O[y0:y1, x0:x1]
    f = np.clip(1-(D-W)/(2.5+.35*W), 0, 1)*(D > W)*ombre*np.clip(W/3, 0, 1); V *= (1-f*(.75+.25*np.sign(dy+.4*dx)))[..., None]   # l'ombre qu'elle fait sur la terre
    e = np.clip(cote/np.maximum(W, .5), -1, 1); nx, ny = -T[J, 1]*e, T[J, 0]*e; lum = .98-.34*(ny*.8+nx*.35)-.20*e**4   # ronde, le jour vient du nord
    fil = r.random(23); lum = lum*(1-grain+2*grain*fil[(np.round((e+1)*min(9, 2+w.max()*.55)).astype(int)*5+J//17*3) % 23]) if w.max() > 2 else lum
    lum = np.where((w.max() > 7) & ((np.round((e+1)*6).astype(int) % 4 == 1) & ((J//23+np.round((e+1)*6).astype(int)*3) % 5 < 2)), lum*.74, lum); m = D <= W; V[m] = (np.array(teinte)*lum[..., None])[m]
    if veine:
        ou = on[J] if on is not None else np.ones(J.shape, bool); s = np.arange(n); ecart = (.24*np.sin(s*.035+r.random()*6)+.16*np.sin(s*.09+r.random()*6))*w; l = np.maximum(1.1, veine*w)*(1+.25*np.sin(s*.06+r.random()*6)); d = np.abs(cote-ecart[J]); d = np.where(ou & (D < W+8), d, 99); l = l[J]
        h = np.clip(1-(d-l)/(3+l*1.6), 0, 1)*.34; V[:] = V*(1-h[..., None])+np.array((240, 142, 46))*h[..., None]; V[d <= l] = (216, 128, 38); V[d <= l*.72] = (246, 176, 66); c = d <= l*.40; V[c] = (255, 222, 124)
eff = lambda w0, w1, n: np.linspace(w0, w1, n)*np.clip(np.arange(n)/(.16*n)+.16, 0, 1)**.6   # effilee des deux bouts
TE = ((136, 84, 58), (116, 72, 51), (156, 102, 73), (126, 78, 54))
n_ang = brou(176)
def pousse(x, y, l, ecart=1.1, depart=None, vire=.05):
    a = np.arctan2(y-N/2, x-N/2)+(r.normal()*.55 if depart is None else depart); L = [(x, y)]; g = r.normal()*.4
    for i in range(int(l)):
        cible = np.arctan2(y-N/2, x-N/2)+(n_ang[int(y) % N, int(x) % N]-.5)*2*ecart+g; a += .03*((cible-a+np.pi) % (2*np.pi)-np.pi)+r.normal()*vire; x += np.cos(a); y += np.sin(a); L.append((x, y))
    return L
def au_hasard(R0, R1): q = np.sqrt(r.uniform(R0*R0, R1*R1))*P; t = r.random()*2*np.pi; return N/2+np.cos(t)*q, N/2+np.sin(t)*q
# ------------------------------------------------------------------ les petites, puis les moyennes, puis les dix qui portent l'arbre
for i in range(620): l = r.uniform(40, 130); L = pousse(*au_hasard(.5, 22), l); racine(L, eff(r.uniform(1.0, 2.4), .5, len(L)), np.array(TE[i % 4])*.90)
for i in range(190): l = r.uniform(110, 260); L = pousse(*au_hasard(1, 19), l, .9); racine(L, eff(r.uniform(3, 6.4), .8, len(L)), TE[i % 4], .26 if i % 5 == 0 else 0)
t = np.linspace(.52, .52+2*np.pi, 1700)   # il se referme sous une grosse racine
f = lambda g: 8.2+.32*np.sin(3*t+g)+.22*np.sin(7*t+2*g)+.12*np.sin(13*t+g)   # l'anneau tresse
for g, w, tt in ((.4, 5.2, 1), (1.9, 6.0, 0), (3.4, 4.6, 2)): q = f(g)*P; L = np.stack((N/2+np.cos(t)*q, N/2+np.sin(t)*q), 1); racine(L, w, TE[tt], .30 if tt < 2 else 0, np.sin(np.arange(1700)*.011+g) > -.75)
RAC = [-2.72, -2.30, -1.90, -1.30, -.88, -.42, .52, .98, 2.06, 2.58]   # les memes que dans arbre.py : elles montent ensuite aux parois
def chemin(k, q, b=False): tk = RAC[k]+.16*np.sin(q*.34+k*1.7)*np.minimum(1, q/8)+(.021*(q-9) if b else 0); return np.stack((N/2+np.cos(tk)*q*P-.5, N/2+np.sin(tk)*q*P-.5), 1)
for k in range(10):
    for i in range(7):   # leurs rameaux
        q = r.uniform(4, 17); x, y = chemin(k, np.array([q]))[0]; L = pousse(x, y, r.uniform(70, 170), .7, (1 if i % 2 else -1)*r.uniform(.6, 1.0)); racine(L, np.linspace(r.uniform(4, 6.5), .8, len(L)), TE[(k+i) % 4], .30 if i < 4 else 0)
for k in range(1, 10, 2): q = np.arange(9, 23.4, 1/P); racine(chemin(k, q, True), np.linspace(13, 8, len(q)), TE[2 if k % 4 == 1 else 0], .20)
for k in range(10): q = np.arange(.9, 23.4, 1/P); racine(chemin(k, q), 9+11*np.exp(-q/7)+1.2*np.sin(q*2.3+k), TE[(0, 2, 3)[k % 3]], .17)
# ------------------------------------------------------------------ autour du bassin, la seve a deborde
ca, cb = np.meshgrid(np.arange(-22, 22), np.arange(-22, 22)); bassin = np.kron(((ca/4.6)**2+((cb+18.)/3.)**2 < 1).astype(float), np.ones((P, P))) > .5
d = nd.distance_transform_edt(~bassin)/P; l = .30+.75*brou(32)*brou(16)+.25*(brou(8)-.5); ton = np.array((246, 156, 38))*(.86+.3*brou(16))[..., None]; m = d < l+.10; O[m] *= .5; m = d < l; O[m] = ton[m]; O[(d < l) & (d > l-.07)] = (255, 222, 118); O[(d < l-.1) & (brou(16) > .66)] = (255, 204, 88)
# ------------------------------------------------------------------ les feuilles mortes : les memes que celles du dehors, une a une
F = []
for i in (1, 2, 3):
    im = np.array(Image.open(A+f"feuilles_tombees_{i}.png").convert("RGBA")); im = np.tile(im, (2, 2, 1)); lab, n = nd.label(im[..., 3] > 0, np.ones((3, 3)))
    for j, s in enumerate(nd.find_objects(lab)):
        h, w = s[0].stop-s[0].start, s[1].stop-s[1].start
        if 5 <= h <= 9 and 5 <= w <= 9 and 0 < s[0].start and 0 < s[1].start and s[0].stop < 64 and s[1].stop < 64: q = im[s].copy(); q[lab[s] != j+1] = 0; F.append(q)
den = np.clip((rr-9.5-5*(brou(88)-.5)-3*(brou(32)-.5))/10, 0, 1)**1.5; n = 0
for i in range(150000):
    x, y = int(r.integers(N-10)), int(r.integers(N-10))
    if r.random() > den[y, x]*.42+.0013 or bassin[y:y+9, x:x+9].any(): continue
    q = F[int(r.integers(len(F)))]; q = np.rot90(q, int(r.integers(4))); m = q[..., 3] > 0; V = O[y:y+q.shape[0], x:x+q.shape[1]]; S = O[y+1:y+1+q.shape[0], x+1:x+1+q.shape[1]]; S[m[:S.shape[0], :S.shape[1]]] *= .62; V[m] = (q[..., :3]*r.uniform(.80, 1.04))[m]; n += 1
# ------------------------------------------------------------------ tout au bord, le sol du dehors reprend, sans ligne droite
import pickle, os
RIM = os.environ.get("RIM", "/tmp/arb/rim.pkl"); T, H, V_, U, PAL = pickle.load(open(RIM, "rb")); D_ = np.zeros_like(O)
for i in range(C):
    for j in range(C):
        nom = PAL[T[i+2, j+2]].replace("o:", "").split("[")[0]; f = A+nom+".png"
        if os.path.exists(f): D_[j*P:j*P+P, i*P:i*P+P] = np.array(Image.open(f).convert("RGB").resize((P, P), 0))
m = rr > 21.0+1.5*(brou(32)-.5)+1.2*(brou(8)-.5); O[m] = D_[m]
O = np.clip(O, 0, 255).astype(np.uint8); print("sol :", n, "feuilles"); Image.fromarray(O).save("/tmp/arb/sol_droit.png")
dx, dz = (6496+444-22) % C, (-12992-132-22-1) % C   # la place de chaque case du monde dans l'image (client/Vegetation.Continu)
Image.fromarray(np.roll(np.roll(O, dz*P, 0), dx*P, 1)).quantize(255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save("tools/ile23/sol_arbre.png", optimize=True)
