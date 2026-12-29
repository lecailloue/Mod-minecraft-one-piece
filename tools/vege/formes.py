"""Un petit atelier de sculpture : des facettes a quatre coins, avec leur image, leur couleur et leur ombrage cuit dans les sommets.
Unite : le bloc ; (0.5, 0, 0.5) est le pied d'une plante. Un modele peut deborder de sa case. Ecrit en .bin, relu par client/Vegetation.java."""
import numpy as np, struct
TINT, LUEUR, DOUBLE = 1, 2, 4
def ombre(n):
    """L'ombrage du jeu (dessus 1, nord-sud .8, est-ouest .62, dessous .5), adouci pour toutes les directions."""
    n = np.asarray(n, float); q = n*n; return q[..., 1]*np.where(n[..., 1] > 0, 1., .52)+q[..., 0]*.64+q[..., 2]*.8
def norme(v): v = np.asarray(v, float); return v/max(1e-9, np.sqrt((v*v).sum(-1, keepdims=True)).max() if v.ndim == 1 else 1)
def unit(v): v = np.asarray(v, float); return v/np.maximum(1e-9, np.sqrt((v*v).sum(-1, keepdims=True)))
class Forme:
    def __init__(s, graine=0): s.q = []; s.R = np.random.default_rng(graine)
    def quad(s, p, uv, tex, c=(1, 1, 1), n=None, fl=DOUBLE, doux=0.):
        """p : 4 coins ; n : une normale, ou quatre (l'ombrage suit les normales, pas la facette) ; c : une couleur ou quatre."""
        p = np.asarray(p, float); n = unit(np.cross(p[1]-p[0], p[2]-p[0]) if n is None else n); n = np.broadcast_to(n, (4, 3)); c = np.broadcast_to(np.asarray(c, float), (4, 3)); s.q.append((p, np.asarray(uv, float), tex, np.clip(c*(doux+(1-doux)*ombre(n))[:, None], 0, 1), n, fl))
    def carte(s, o, u, v, tex, uv=(0, 0, 1, 1), c=(1, 1, 1), n=None, fl=DOUBLE):
        """Un carton : o le centre, u et v les demi-cotes (v vers le haut de l'image)."""
        o, u, v = (np.asarray(q, float) for q in (o, u, v)); s.quad([o-u-v, o+u-v, o+u+v, o-u+v], [(uv[0], uv[3]), (uv[2], uv[3]), (uv[2], uv[1]), (uv[0], uv[1])], tex, c, n, fl)
    def ruban(s, pts, larg, tex, cote=None, c0=(1, 1, 1), c1=(1, 1, 1), uv=(0, 0, 1, 1), n=None, fl=DOUBLE, pointe=True):
        """Une lame qui suit pts, large de larg[i] ; le bas de l'image est au debut. Avec pointe, elle finit presque en pointe."""
        P = np.asarray(pts, float); k = len(P); L = np.broadcast_to(np.asarray(larg, float), (k,)).copy(); d = np.gradient(P, axis=0); w = unit(np.cross(d, (0, 1, 0)) if cote is None else np.broadcast_to(np.asarray(cote, float), d.shape))
        for i in range(k-1):
            a, b = i/(k-1), (i+1)/(k-1); v0, v1 = uv[3]+(uv[1]-uv[3])*a, uv[3]+(uv[1]-uv[3])*b; ca, cb = (np.asarray(c0)*(1-t)+np.asarray(c1)*t for t in (a, b)); s.quad([P[i]-w[i]*L[i], P[i]+w[i]*L[i], P[i+1]+w[i+1]*L[i+1], P[i+1]-w[i+1]*L[i+1]], [(uv[0], v0), (uv[2], v0), (uv[2], v1), (uv[0], v1)], tex, [ca, ca, cb, cb], n, fl)
    def tube(s, pts, r, tex, n=5, c=(1, 1, 1), ferme=True, tint=0, long=1., phase=0.):
        """Une tige ronde ; r : un rayon ou un par point ; ferme : une pointe au bout."""
        P = np.asarray(pts, float); k = len(P); r = np.broadcast_to(np.asarray(r, float), (k,)); d = unit(np.gradient(P, axis=0)); ref = np.array((1., 0, 0)) if abs(d[0][0]) < .8 else np.array((0, 0, 1.)); A = []
        for i in range(k): u = unit(ref-d[i]*(ref@d[i])); w = np.cross(d[i], u); t = np.arange(n)*2*np.pi/n+phase; N_ = np.cos(t)[:, None]*u+np.sin(t)[:, None]*w; A.append((P[i]+N_*r[i], N_))
        L = 0
        for i in range(k-1):
            l = np.linalg.norm(P[i+1]-P[i])*long; v0 = L % 1; v1 = v0+l
            if v1 > 1: v0, v1 = max(0, 1-l), 1
            for j in range(n): m = (j+1) % n; u0 = j/n; s.quad([A[i][0][j], A[i][0][m], A[i+1][0][m], A[i+1][0][j]], [(u0, 1-v0), ((j+1)/n, 1-v0), ((j+1)/n, 1-v1), (u0, 1-v1)], tex, c, [A[i][1][j], A[i][1][m], A[i+1][1][m], A[i+1][1][j]], tint)
            L += l
        if ferme and r[-1] > .012: a, N_ = A[-1]; b = P[-1]+d[-1]*r[-1]*.6; [s.quad([a[j], a[(j+1) % n], b, b], [(.4, .6), (.6, .6), (.5, .5), (.5, .5)], tex, c, [N_[j], N_[(j+1) % n], d[-1], d[-1]], tint) for j in range(n)]
    def caillou(s, o, r, tex, graine, n=7, m=4, c=(1, 1, 1), aplat=.55, mousse=None):
        """Une pierre aux aretes cassees : une boule cabossee, facettee."""
        R = np.random.default_rng(graine); o = np.asarray(o, float); r = np.broadcast_to(np.asarray(r, float), (3,)); G_ = np.zeros((m+1, n, 3))
        for i in range(m+1):
            f = np.pi*(i/m); 
            for j in range(n): t = 2*np.pi*(j+.5*(i % 2)*0)/n+.3; k = 1 if i in (0, m) else R.uniform(.78, 1.12); d = np.array((np.sin(f)*np.cos(t), np.cos(f), np.sin(f)*np.sin(t))); d = np.sign(d)*np.abs(d)**.78; G_[i, j] = o+d*r*k*(1, 1 if d[1] < 0 else aplat/.55, 1)
        G_[0] = G_[0].mean(0)+(0, 0, 0); 
        for i in range(m):
            for j in range(n):
                a, b, e, d = G_[i, j], G_[i, (j+1) % n], G_[i+1, (j+1) % n], G_[i+1, j]; nn = np.cross(e-a, d-b); nn = unit(nn if nn@((a+e)/2-o) > 0 else -nn); haut = mousse and nn[1] > .62; t = mousse if haut else tex; u0, v0 = R.uniform(0, .45), R.uniform(0, .45); w = [(u0, v0), (u0+.5, v0), (u0+.5, v0+.5), (u0, v0+.5)]; p = [d, e, b, a]
                if np.cross(p[1]-p[0], p[2]-p[0])@nn < 0: p = p[::-1]
                s.quad(p, w, t, c, nn, 0)
    def fleur(s, o, n, r, tex, a0=0., c=(1, 1, 1)):
        """Une fleur ouverte, vue de face : un carton legerement creuse. n : sa direction, r : son rayon."""
        o = np.asarray(o, float); n = unit(n); ref = np.array((0, 1., 0)) if abs(n[1]) < .9 else np.array((1., 0, 0)); u = unit(np.cross(ref, n)); w = np.cross(n, u); u, w = u*np.cos(a0)+w*np.sin(a0), w*np.cos(a0)-u*np.sin(a0); s.carte(o, u*r, w*r, "fl_"+tex, c=c, n=unit(n+(0, .5, 0)))
    def face(s, p, k, d, tex, c=(1, 1, 1), quart=0):
        """Une face d'un cube de cote k centre en p. quart : un des quatre motifs 8 x 8 de l'image, ou None pour le dessin en place."""
        p, d = np.asarray(p, float), np.asarray(d, float); u, v = {(1, 0, 0): ((0, 0, -1), (0, 1, 0)), (-1, 0, 0): ((0, 0, 1), (0, 1, 0)), (0, 0, 1): ((1, 0, 0), (0, 1, 0)), (0, 0, -1): ((-1, 0, 0), (0, 1, 0)), (0, 1, 0): ((1, 0, 0), (0, 0, -1)), (0, -1, 0): ((1, 0, 0), (0, 0, 1))}[tuple(int(q) for q in d)]; h = k/2
        if quart is None: m = (p[2] if d[0] else p[0]) % 1, (p[2] if d[1] else -p[1]) % 1; x, y = min(max(0, m[0]-h), 1-k), min(max(0, m[1]-h), 1-k); uv = (x, y, x+k, y+k)
        else: x, y = quart % 2*.5, quart//2*.5; uv = (x, y, x+.5, y+.5)
        s.carte(p+d*h, np.array(u)*h, np.array(v)*h, tex, uv, c, d, 0)
    def boite(s, a, b, tex, c=(1, 1, 1)):
        """Une boite, l'image collee a l'echelle du jeu (16 pixels par bloc)."""
        a, b = np.asarray(a, float), np.asarray(b, float); m, h = (a+b)/2, (b-a)/2
        for d, u, v in (((1, 0, 0), (0, 0, -1), (0, 1, 0)), ((-1, 0, 0), (0, 0, 1), (0, 1, 0)), ((0, 0, 1), (1, 0, 0), (0, 1, 0)), ((0, 0, -1), (-1, 0, 0), (0, 1, 0)), ((0, 1, 0), (1, 0, 0), (0, 0, -1))):
            d, u, v = np.array(d, float), np.array(u, float), np.array(v, float); L, H = 2*abs(u@h), 2*abs(v@h); x0, y0 = ((abs(u)@a) % 1, (abs(v)@a) % 1); x0, y0 = min(x0, max(0, 1-L)), min(y0, max(0, 1-H)); s.carte(m+d*(abs(d)@h), u*L/2, v*H/2, tex, (x0, y0, min(1, x0+L), min(1, y0+H)), c, d, 0)
    # ------------------------------------------------------------ sorties
    def textures(s): return list(dict.fromkeys(q[2] for q in s.q))
    def octets(s):
        tx = s.textures(); o = [struct.pack(">4sii", b"MAIL", len(tx), len(s.q))]
        for p, uv, t, c, n, fl in s.q:
            o.append(struct.pack(">BB", tx.index(t), fl))
            for i in range(4): o.append(struct.pack(">hhhHHBBBbbb", *(int(np.clip(round(v*1024), -32768, 32767)) for v in p[i]), *(int(np.clip(round(v*4096), 0, 4096)) for v in uv[i]), *(int(round(v*255)) for v in c[i]), *(int(round(v*127)) for v in n[i])))
        return b"".join(o)
