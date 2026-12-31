"""Les habitants d'Elyshimasi : l'atelier. Un personnage est fait de nappes (des anneaux empiles), de draps epais, de boites et de tubes ; chaque piece recoit son morceau d'image, peint au pinceau (matiere, puis motifs), et l'ombre des creux.
Unites : le personnage fait 64 unites du talon au sommet du crane ; il regarde z+, sa droite est vers x-. Les personnages eux-memes sont dans habitants_gens.py."""
import ctypes, os, sys, zlib, numpy as np; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from PIL import Image, ImageDraw
from atelier import rot
SO = "/tmp/hab/hab.so"; g_ = lambda a: a.ctypes.data_as(ctypes.c_void_p)
def lib():
    if not hasattr(lib, "so"):
        if not os.path.exists(SO): os.makedirs("/tmp/hab", exist_ok=True); os.system(f"g++ -O3 -march=native -fopenmp -shared -fPIC -o {SO} {os.path.dirname(os.path.abspath(__file__))}/hab.cpp")
        lib.so = ctypes.CDLL(SO)
    return lib.so
V3 = lambda *p: np.array(p, float)
def un(v): v = np.asarray(v, float); return v/np.maximum(1e-9, np.linalg.norm(v, axis=-1, keepdims=True))
def C_(h): return np.array([int(h[i:i+2], 16) for i in (0, 2, 4)], float)
# ------------------------------------------------------------------ les surfaces du corps
class Profil:
    """Une surface autour de y : a chaque hauteur, une superellipse (demi-largeur, demi-profondeur, arrondi, decalage en z). f va de -1 (dos) par sa droite (-.5), devant (0), sa gauche (.5), au dos (1)."""
    def __init__(s, *L):
        L = sorted(L); s.y = np.array([l[0] for l in L], float); s.c = np.array([[*l[1:], *(0,)*(5-len(l))] if len(l) < 5 else l[1:] for l in L], float); m = s.c.mean(0); th = np.linspace(0, np.pi, 400); x, z = s._pt(th, *m[:3]); l = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(z)))]; s.th, s.l = th, l/l[-1]; s.tour = 2*l[-1]
    @staticmethod
    def _pt(th, hx, hz, p): a, b = np.sin(th), np.cos(th); r = (np.abs(a/hx)**p+np.abs(b/hz)**p)**(-1/p); return r*a, r*b
    def pt(s, y, f, d=0.):
        y, f, d = np.broadcast_arrays(np.asarray(y, float), np.asarray(f, float), np.asarray(d, float)); f = (f+1) % 2-1 if (np.abs(f) > 1).any() else f; c = [np.interp(y, s.y, s.c[:, k]) for k in range(4)]; th = np.sign(f)*np.interp(np.abs(f), s.l, s.th); x, z = s._pt(th, *c[:3]); nx, nz = np.sign(x)*np.abs(x/c[0])**(c[2]-1)/c[0], np.sign(z)*np.abs(z/c[1])**(c[2]-1)/c[1]; n = np.hypot(nx, nz)+1e-9; return np.stack([x+d*nx/n, y, z+d*nz/n+c[3]], -1)
# ------------------------------------------------------------------ la peinture
class S_: pass
def ondes(S, k=4., n=7, g=0):
    """Un bruit doux, de taille k unites."""
    r = np.random.default_rng(S.graine+g*97); o = 0
    for i in range(n): a = r.uniform(0, 6.28); w = 6.28/k*r.uniform(.5, 1.5); o = o+np.sin(S.a*np.cos(a)*w+S.b*np.sin(a)*w+r.uniform(0, 6.28))
    return o/np.sqrt(n/2)
def grain(S, g=0): return np.random.default_rng(S.graine+g*131+7).normal(size=S.a.shape)
def lum(c, k): return np.asarray(c, float)*k
def melange(a, b, k): k = np.asarray(k)[..., None]; return a*(1-k)+np.asarray(b, float)*k
def base(S, c): return np.broadcast_to(np.asarray(c, float), S.a.shape+(3,)).copy()
def fini(S, o, bord=.10): return o*(1+bord*np.clip(1.3-S.bd, 0, 1))[..., None] if bord else o
def peint(*L):
    """Une matiere, puis des motifs par-dessus : chacun recoit l'image et la rend."""
    def f(S):
        o = L[0](S)
        for m in L[1:]: o = m(S, o)
        return o
    return f
def etoffe(c, u=.030, ourlet=0, bord=.06, use=.0, raye=.0):
    """Un tissu : la trame, des nuances, un ourlet au bas (en unites), un peu d'usure."""
    c = np.asarray(c, float)
    def f(S):
        o = base(S, c)*(1+u*ondes(S, 7.)*.6+u*ondes(S, 2.6, g=1)*.45+.009*grain(S))[..., None]; o *= (1+.010*np.sign(np.sin(S.a*6.28/1.0))*np.sign(np.sin(S.b*6.28/1.0)))[..., None]
        if raye: o *= (1-raye*(np.abs(((S.a/1.9) % 1)-.5) < .13))[..., None]
        if use: o = melange(o, c*.6+90, np.clip((ondes(S, 1.7, g=3)+.5*ondes(S, .8, g=4)-1.7)*use*2, 0, .35))
        if ourlet: o = o*(1-.13*np.exp(-((S.b-ourlet)/.28)**2))[..., None]*(1+.05*(S.b < ourlet))[..., None]
        return fini(S, o, bord)
    return f
def peau(c):
    c = np.asarray(c, float); return lambda S: fini(S, base(S, c)*(1+.014*ondes(S, 6.)+.010*grain(S)+.03*np.clip((S.b/max(S.h, 1e-6)-.5), -.5, .5))[..., None]*np.array((1, .99, .98)), .07)
def cuir(c, bord=.20): c = np.asarray(c, float); return lambda S: fini(S, base(S, c)*(1+.07*ondes(S, 4.)*.6+.04*ondes(S, 1.6, g=1)+.02*grain(S))[..., None], bord)
def bois(c, sens="a", lattes=0., bord=.16):
    c = np.asarray(c, float)
    def f(S):
        u, v = (S.a, S.b) if sens == "a" else (S.b, S.a); r = np.random.default_rng(S.graine); o = base(S, c)*(1+.10*np.sin(v*5.2+1.3*np.sin(u*.5+S.graine % 7)+.6*ondes(S, 9.))*.5+.03*grain(S)+.05*ondes(S, 6., g=2)*.5)[..., None]
        if lattes: k = np.floor(v/lattes); o *= (1+.09*np.sin(k*12.9+S.graine % 11))[..., None]*(1-.42*((v/lattes) % 1 < .16))[..., None]
        return fini(S, o, bord)
    return f
def metal(c, bord=.30, rel=.16): c = np.asarray(c, float); return lambda S: fini(S, base(S, c)*(1+rel*ondes(S, 5.)*.6+.03*grain(S)+.16*(S.b/max(S.h, 1e-6)-.5))[..., None], bord)
def osier(c, pa=1.7, pb=1.15, creux=.55, bord=.10, quinconce=False):
    """Un tressage : des brins couches, des montants, le noir entre."""
    c = np.asarray(c, float)
    def f(S): k = np.floor(S.b/pb); q = S.a/pa+.5*(k % 2)*quinconce; i = np.floor(q); m = (np.abs(S.b/pb-k-.5) > .36) | (np.abs(q-i-.5) > .42); o = base(S, c)*(1+.10*np.sin(i*7.3+k*3.1)+.16*(.5-np.abs(S.b/pb-k-.5))+.03*grain(S))[..., None]; return fini(S, np.where(m[..., None], o*creux, o), bord)
    return f
def poil(c, bord=None, sens="b"):
    """Des cheveux : des meches paralleles, le bord accroche la lumiere."""
    c = np.asarray(c, float); bord = bord if bord is not None else .26 if c.mean() < 130 else .07; am = .13 if c.mean() < 130 else .06; return lambda S: fini(S, base(S, c)*(1+am*np.sin((S.a if sens == "b" else S.b)*3.1+.8*ondes(S, 6.)+S.graine % 9)*.6+.04*grain(S)+.10*ondes(S, 5., g=1)*.4)[..., None], bord)
def uni(c): c = np.asarray(c, float); return lambda S: base(S, c)*(1+.02*grain(S))[..., None]
# ------------------------------------------------------------------ les motifs : dessines une fois en grand, puis poses
K_ = 24; GARDE = {}
def motif(cle, w, h, f):
    """Un dessin de w x h unites, l'origine au milieu en bas ; f(d, P) dessine, P passe des unites aux points."""
    if cle not in GARDE:
        im = Image.new("RGBA", (int(w*K_), int(h*K_)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); P = lambda *q: [((x+w/2)*K_, (h-y)*K_) for x, y in (q if len(q) > 1 or not isinstance(q[0], list) else q[0])]; f(d, P); a = np.asarray(im).astype(float)/255; a[..., :3] *= a[..., 3:]; b = 4; H, W = a.shape[0]//b*b, a.shape[1]//b*b; GARDE[cle] = (a[:H, :W].reshape(H//b, b, W//b, b, 4).mean((1, 3)), w, h)
    return GARDE[cle]
def pose(m, a, b, ech=1., r=0., miroir=False, op=1., rep=None):
    """Pose un motif : son pied en (a, b) (a : de cote depuis le milieu, b : du bas). rep=(pas, n) le repete."""
    I, w, h = m
    def f(S, o):
        A, B = S.a-a, S.b-b
        if rep: k = np.clip(np.round(A/rep[0]), -(rep[1]//2), rep[1]//2); A = A-k*rep[0]
        c, s = np.cos(np.radians(r)), np.sin(np.radians(r)); x, y = (A*c+B*s)/ech, (-A*s+B*c)/ech; x = -x if miroir else x; X, Y = (x+w/2)*K_/4-.5, (h-y)*K_/4-.5; H, W = I.shape[:2]; i, j = np.floor(Y).astype(int), np.floor(X).astype(int); u, v = (Y-i)[..., None], (X-j)[..., None]
        def e(i, j): ok = (i >= 0) & (i < H) & (j >= 0) & (j < W); return I[np.clip(i, 0, H-1), np.clip(j, 0, W-1)]*ok[..., None]
        q = (e(i, j)*(1-u)+e(i+1, j)*u)*(1-v)+(e(i, j+1)*(1-u)+e(i+1, j+1)*u)*v; al = q[..., 3:]*op; t = (o.mean(-1, keepdims=True)/max(1, o.mean()))**.5; return o*(1-al)+q[..., :3]*op*255*t
    return f
hx = lambda c: tuple(int(v) for v in c)
def meandre(n, h, c, cadre=True, fond=None):
    """n cles grecques de hauteur h entre deux filets."""
    p = h*1.02
    def f(d, P):
        e = max(1, int(h*.115*K_)); L = n*p
        if fond is not None: d.rectangle([P((-L/2, h))[0], P((L/2, 0))[0]], fill=hx(fond))
        if cadre: [d.line(P((-L/2, y), (L/2, y)), fill=hx(c), width=e) for y in (h*.055, h*.945)]
        for i in range(n): x = -L/2+i*p; q = [(.10, .20), (.10, .80), (.80, .80), (.80, .36), (.42, .36), (.42, .58)]; d.line(P([(x+u*p, v*h) for u, v in q]), fill=hx(c), width=e, joint="curve"); [d.ellipse([a-e/2, b-e/2, a+e/2, b+e/2], fill=hx(c)) for a, b in P([(x+u*p, v*h) for u, v in q])]; d.line(P((x+.10*p, .20*h), (x-.20*p if i else x+.1*p, .20*h)), fill=hx(c), width=e)
    return motif(("me", n, h, hx(c), cadre, fond is not None and hx(fond)), n*p+.4, h+.1, f)
def vagues(rangs, R, c, fond, trait=.16):
    """Des vagues en ecailles, en pyramide : rangs = combien d'arcs par rang, de haut en bas ; ou (n, decalage)."""
    m = max((r if isinstance(r, int) else r[0]) for r in rangs); w, h = 2*R*(m+1), R*(1+.56*(len(rangs)-1))+.2
    def f(d, P):
        for k, r in enumerate(rangs):
            n, dx = (r, 0) if isinstance(r, int) else r; y = (len(rangs)-1-k)*R*.56
            for i in range(n):
                x = (i-(n-1)/2+dx)*2*R
                for q, col in ((1., fond), (.96, c), (.96-trait, fond), (.66, c), (.66-trait, fond), (.36, c), (.36-trait, fond)): d.pieslice([*P((x-R*q, y+R*q))[0], *P((x+R*q, y-R*q))[0]], 180, 360, fill=hx(col))
    return motif(("va", str(rangs), R, hx(c), hx(fond), trait), w, h, f)
def fleur_(d, P, x, y, r, c, coeur=(236, 176, 74), a0=90., trait=None):
    for i in range(5):
        a = np.radians(a0+i*72); u = np.array((np.cos(a), np.sin(a))); v = np.array((-u[1], u[0])); q = [np.array((x, y))+u*r*s+v*r*t for s, t in ((.08, 0), (.30, .26), (.62, .40), (.92, .30), (1.0, .14), (.86, 0), (1.0, -.14), (.92, -.30), (.62, -.40), (.30, -.26))]; d.polygon(P(q), fill=hx(c)); trait is not None and d.line(P([q[0], q[5]]), fill=hx(trait), width=max(1, int(r*.09*K_)))
    e = r*.20; d.ellipse([*P((x-e, y+e))[0], *P((x+e, y-e))[0]], fill=hx(coeur))
def fleur(r, c, coeur=(236, 176, 74), trait=None): return motif(("fl", r, hx(c), hx(coeur), trait is not None and hx(trait)), 2.3*r, 2.3*r, lambda d, P: fleur_(d, P, 0, 1.15*r, r, c, coeur, 90., trait))
def feuille_(d, P, x, y, a, L, l, c, nerv=None):
    a = np.radians(a); u, v = np.array((np.cos(a), np.sin(a))), np.array((-np.sin(a), np.cos(a))); q = [np.array((x, y))+u*L*s+v*l*t for s, t in ((0, 0), (.25, .42), (.55, .5), (.8, .3), (1, 0), (.8, -.3), (.55, -.5), (.25, -.42))]; d.polygon(P(q), fill=hx(c)); nerv is not None and d.line(P([q[0], q[4]]), fill=hx(nerv), width=max(1, int(.10*K_)))
def branche(w, h, bois_, rose, clair, graine=1, n=13):
    """Un rameau de cerisier en fleurs, qui monte de travers."""
    def f(d, P):
        r = np.random.default_rng(graine); T = [(-.30, .02), (-.16, .24), (-.05, .42), (.10, .62), (.22, .92)]; q = [(x*w, y*h) for x, y in T]; d.line(P(q), fill=hx(bois_), width=max(1, int(w*.045*K_)), joint="curve"); B = [((-.05, .42), (-.34, .66)), ((.10, .62), (.38, .72)), ((-.16, .24), (.18, .34)), ((-.05, .42), (-.12, .86))]; [d.line(P([(a[0]*w, a[1]*h), (b[0]*w, b[1]*h)]), fill=hx(bois_), width=max(1, int(w*.03*K_))) for a, b in B]
        L = [b for _, b in B]+[T[-1], (.30, .40), (-.40, .52), (.04, .74), (-.26, .80), (.44, .60), (.30, .82), (-.02, .56), (.12, .22), (-.38, .34), (.24, .56)]
        for i, (x, y) in enumerate(L[:n]): fleur_(d, P, x*w*.96+r.normal()*.02*w, np.clip(y*h*.94, 0, h*.9)+r.normal()*.02*h, w*(.15 if i % 3 else .19), (rose, clair)[i % 2], (214, 120, 110), r.uniform(0, 72))
    return motif(("br", w, h, hx(rose), hx(clair), graine, n), w*1.12, h*1.08, f)
def rameau(w, h, c, n=4, tige=None, nerv=None, epi=False):
    """Une tige et ses feuilles par paires (ou un epi)."""
    def f(d, P):
        d.line(P((0, 0), (0, h*.9)), fill=hx(tige if tige is not None else c), width=max(1, int(w*.05*K_)))
        for i in range(n): y = h*((.34 if epi else .16)+.56*i/n); [feuille_(d, P, 0, y, 90-s*(38 if epi else 46), w*(.42 if epi else .58)*(1-.12*i), w*(.20 if epi else .22), c, nerv) for s in (-1, 1)]
        feuille_(d, P, 0, h*.72, 90, h*.28, w*.22, c, nerv)
    return motif(("ra", w, h, hx(c), n, epi), w*1.2, h*1.02, f)
def libre(cle, w, h, f): return motif(("li", cle), w, h, f)
def zone(f, c):
    """Peint d'une couleur (ou d'une matiere) la ou f(S) est vrai (0 a 1)."""
    return lambda S, o: melange(o, c(S) if callable(c) else np.broadcast_to(np.asarray(c, float), o.shape), np.clip(f(S), 0, 1)) if not callable(c) else o*(1-np.clip(f(S), 0, 1))[..., None]+c(S)*np.clip(f(S), 0, 1)[..., None]
def galon(b0, b1, c): return lambda S, o: o*(1-(m := (np.clip((S.b-b0)*3, 0, 1)*np.clip((b1-S.b)*3, 0, 1))[..., None]))+np.asarray(c, float)*m*(o.mean(-1, keepdims=True)/max(1., o.mean()))**.5
def taches(c, seuil=.9, k=2.6, op=.8, ou=None): return lambda S, o: melange(o, c, np.clip((ondes(S, k, g=11)+.35*ondes(S, k*.35, g=12)-seuil)*5, 0, op)*(1 if ou is None else np.clip(ou(S), 0, 1)))
# ------------------------------------------------------------------ le personnage
OS = {"bassin": (None, (0, 34, 0)), "torse": ("bassin", (0, 35, 0)), "tete": ("torse", (0, 49.4, 0)), "bras_d": ("torse", (-10.2, 46.0, 0)), "bras_g": ("torse", (10.2, 46.0, 0)), "avant_d": ("bras_d", (-11.2, 35.6, 0)), "avant_g": ("bras_g", (11.2, 35.6, 0)), "jambe_d": ("bassin", (-5.6, 24, 0)), "jambe_g": ("bassin", (5.6, 24, 0))}
COU, TASSE = 2.4, .89   # la tete est modelee trop haute et un peu bas : on la tasse et on la remonte, le cou se voit
class Perso:
    def __init__(s, nom, **pose_): s.nom, s.Q, s.R, s.pose, s.r = nom, [], [], pose_, np.random.default_rng(zlib.crc32(nom.encode())); s.res = 3.0; s._os = "torse"; s._monde = False; s.M = s.matrices(pose_)
    @staticmethod
    def matrices(p):
        M = {}
        for n, (par, o) in OS.items():
            A = rot(*p.get(n, (0, 0, 0))); o = np.array(o, float)
            if par is None: M[n] = (A, o+(0, p.get("_y", 0), 0)-A@o)
            else: P, t = M[par]; M[n] = (P@A, P@(o-A@o+(0, COU*(n == "tete"), 0))+t)
        return M   # monde = R p + t, p dans la pose droite (bras le long du corps)
    def os(s, n, monde=False): s._os, s._monde = n, monde; return s
    def _loc(s, P):
        P = np.asarray(P, float)
        if s._monde: R, t = s.M[s._os]; return (P-t)@R
        return P
    def _image(s, P, ua, vb, mat, res, a0=None, graine=None):
        """Une piece : la grille P (rangs, colonnes), ses abscisses ua et ses hauteurs vb. Rend le numero de l'image."""
        w, h = max(1, int(np.ceil(ua[-1]*res-1e-6))), max(1, int(np.ceil(vb[-1]*res-1e-6))); x = (np.arange(w)+.5)/w*ua[-1]; y = vb[-1]-(np.arange(h)+.5)/h*vb[-1]; j = np.clip(np.searchsorted(ua, x, "right")-1, 0, len(ua)-2); i = np.clip(np.searchsorted(vb, y, "right")-1, 0, len(vb)-2); fx, fy = ((x-ua[j])/np.maximum(1e-9, ua[j+1]-ua[j]))[None, :, None], ((y-vb[i])/np.maximum(1e-9, vb[i+1]-vb[i]))[:, None, None]
        A, B, C, D = P[i][:, j], P[i][:, j+1], P[i+1][:, j], P[i+1][:, j+1]; X = (A*(1-fx)+B*fx)*(1-fy)+(C*(1-fx)+D*fx)*fy; N = un(np.cross((B-A)+(D-C), (C-A)+(D-B)))
        S = S_(); S.a, S.b = np.meshgrid(x-(ua[-1]/2 if a0 is None else a0), y); S.w, S.h, S.X, S.N, S.graine = ua[-1], vb[-1], X, N, int(s.r.integers(1 << 30)) if graine is None else graine; yy, xx = np.mgrid[0:h, 0:w]; S.bd = np.minimum(np.minimum(xx, w-1-xx), np.minimum(yy, h-1-yy)).astype(float) if min(w, h) > 2 else np.full((h, w), 9.)
        o = np.clip(mat(S), 0, 255); s.R.append(dict(im=o[..., :3], al=o[..., 3] if o.shape[-1] == 4 else None, X=X, N=N, os=s._os, w=w, h=h)); return len(s.R)-1
    def nappe(s, P, mat, ferme=True, res=None, bas=None, haut=None, a0=None, envers=False, lisse=False):
        """P : (rangs de bas en haut, colonnes de gauche a droite vues du dehors, 3)."""
        P = s._loc(P); res = res or s.res; bouts = P[0].copy(), P[-1].copy(); P = np.concatenate([P, P[:, :1]], 1) if ferme else P; P = P[:, ::-1] if envers else P; ua = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=-1).mean(0))]; vb = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=-1).mean(1))]; k = s._image(P, ua, vb, mat, res, a0); w, h = s.R[k]["w"], s.R[k]["h"]; u, v = ua/ua[-1]*w, h-vb/vb[-1]*h
        for i in range(len(P)-1):
            for j in range(P.shape[1]-1): s.Q.append((s._os, P[i:i+2, j:j+2].reshape(4, 3)[[0, 1, 3, 2]], k, np.array([(u[j], v[i]), (u[j+1], v[i]), (u[j+1], v[i+1]), (u[j], v[i+1])])))
        m, s_ = s._monde, s
        if ferme:
            s._monde = False
            if bas is not None: s.bouchon(bouts[0][::-1], bas, res)
            if haut is not None: s.bouchon(bouts[1], haut, res)
            s._monde = m
        return s
    def bouchon(s, r, mat, res=None):
        """Ferme un anneau (convexe) par des bandes ; vu du dehors, r tourne dans le sens inverse des aiguilles."""
        r = s._loc(r); n = len(r); res = res or s.res; c = r.mean(0); N = un(sum(np.cross(r[i]-c, r[(i+1) % n]-c) for i in range(n))); h = V3(0, 0, -1) if abs(N[1]) > .7 else V3(0, 1, 0); v = un(h-N*(h@N)); u = np.cross(v, N); a, b = (r-c)@u, (r-c)@v; w, H = a.max()-a.min(), b.max()-b.min(); W_, H_ = max(1, int(np.ceil(w*res))), max(1, int(np.ceil(H*res))); o = c+u*a.min()+v*b.min(); P = np.stack([np.stack([o, o+u*w]), np.stack([o+v*H, o+u*w+v*H])]); k = s._image(P, np.array((0, w)), np.array((0, H)), mat, res); uv = np.stack([(a-a.min())/w*W_, H_-(b-b.min())/H*H_], 1)
        for i in range(n//2-1+(n % 2)): q = [i, i+1, n-2-i, n-1-i]; s.Q.append((s._os, r[q], k, uv[q]))
        return s
    def plan(s, A, B, C, D, mat, res=None): return s.nappe(np.array([[A, B], [D, C]], float), mat, False, res)
    def boite(s, c, d, mat, R=None, res=None, mats={}, sans=""):
        """Un pave : centre, dimensions, tourne de R. mats : une matiere a part pour une face (h b g d a r : haut, bas, sa gauche, sa droite, avant, arriere)."""
        c, d = np.array(c, float), np.array(d, float)/2; R = np.eye(3) if R is None else rot(*R) if np.ndim(R) == 1 else R; p = lambda x, y, z: c+R@(d*(x, y, z))
        for k, q in dict(a=((-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)), r=((1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1)), g=((1, -1, 1), (1, -1, -1), (1, 1, -1), (1, 1, 1)), d=((-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)), h=((-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1)), b=((-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1))).items():
            if k not in sans: s.plan(*[p(*e) for e in q], mats.get(k, mat), res)
        return s
    def drap(s, P, mat, e=.6, dedans=None, tranche=None, res=None, haut=False, a0=None):
        """Une piece de tissu epaisse : l'endroit, l'envers, et sa tranche (bas et cotes ; haut si demande)."""
        P = s._loc(P); m_, s._monde = s._monde, False; du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0); N = un(np.cross(du, dv)); I = P-N*e; s.nappe(P, mat, False, res, a0=a0); s.nappe(I, dedans or mat, False, res, envers=True); t = tranche or mat
        s.nappe(np.stack([I[0], P[0]]), t, False, res); s.nappe(np.stack([P[:, 0], I[:, 0]]), t, False, res) if 0 else s.nappe(np.stack([I[:, 0], P[:, 0]], 1), t, False, res); s.nappe(np.stack([P[:, -1], I[:, -1]], 1), t, False, res)
        if haut: s.nappe(np.stack([P[-1], I[-1]]), t, False, res)
        s._monde = m_; return s
    def tube(s, pts, r, mat, n=6, res=None, bouts=True, ferme=False, plat=1.):
        """Une corde, une tige : r un rayon, ou un par point."""
        P = np.array(pts, float); m = len(P); r = np.broadcast_to(np.asarray(r, float), (m,)); T = un(np.gradient(P, axis=0)) if not ferme else un(np.roll(P, -1, 0)-np.roll(P, 1, 0)); u = un(np.cross(T[0], (0, 0, 1) if abs(T[0][2]) < .9 else (0, 1, 0))); L = []
        for i in range(m): u = un(u-T[i]*(u@T[i])); v = np.cross(T[i], u); a = np.arange(n)/n*2*np.pi; L.append(P[i]+r[i]*(np.cos(a)[:, None]*u+np.sin(a)[:, None]*v*plat))
        L = np.array(L+([L[0]] if ferme else [])); return s.nappe(L, mat, True, res, bas=mat if bouts and not ferme else None, haut=mat if bouts and not ferme else None)
    def tour(s, c, L, mat, n=12, R=None, res=None, bas=True, haut=True, matb=None):
        """Un objet tourne : L = (y, rayon) de bas en haut."""
        a = np.linspace(-np.pi, np.pi, n, endpoint=False); R = np.eye(3) if R is None else rot(*R) if np.ndim(R) == 1 else R; c = np.array(c, float); P = np.array([[c+R@V3(r*np.sin(t), y, r*np.cos(t)) for t in a] for y, r in L]); return s.nappe(P, mat, True, res, bas=(matb or mat) if bas else None, haut=(matb or mat) if haut else None)
    # ---------------- la fin : l'ombre, l'atlas
    def monde(s, os_, P): R, t = s.M[os_]; return np.asarray(P)@R.T+t
    def fini(s, W=512, ombre=.72):
        s.ombre_(ombre); return s.range_(W)
    def creux(s, M=None, R=11., nr=40):
        """Pour chaque point de chaque image, la part de ciel qu'il voit (0 : enfoui)."""
        M = M or s.M; P_ = lambda o, p: np.asarray(p)@M[o][0].T+M[o][1]; n = len(s.Q); q = np.array([P_(o, p) for o, p, *_ in s.Q], np.float32).reshape(n, 12); sol = np.array([[-60, -.05, -60, -60, -.05, 60, 60, -.05, 60, 60, -.05, -60]], np.float32); q = np.concatenate([q, sol]); X = np.ascontiguousarray(np.concatenate([P_(r["os"], r["X"]).reshape(-1, 3) for r in s.R]).astype(np.float32)); N = np.ascontiguousarray(np.concatenate([(r["N"]@M[r["os"]][0].T).reshape(-1, 3) for r in s.R]).astype(np.float32)); o = np.zeros(len(X), np.float32); lib().ao(g_(q), ctypes.c_long(len(q)), g_(X), g_(N), ctypes.c_long(len(X)), nr, ctypes.c_float(R), g_(o)); L = []; k = 0
        for r in s.R: L.append(o[k:k+r["w"]*r["h"]].reshape(r["h"], r["w"])); k += L[-1].size
        return L
    def ombre_(s, ombre=.72):
        tz = lambda P: np.stack([P[..., 0], 49.4+(P[..., 1]-49.4)*TASSE, P[..., 2]], -1); s.Q = [(o, tz(np.asarray(p, float)) if o == "tete" else np.asarray(p, float), k, np.nan_to_num(u)) for o, p, k, u in s.Q if np.isfinite(p).all()]
        for r in s.R:
            if r["os"] == "tete": r["X"] = tz(r["X"]); r["N"] = un(r["N"]*(1, 1/TASSE, 1))
        s.vu = s.creux()
        for r, a in zip(s.R, s.vu): a = np.clip(deterre(a)*1.12, 0, 1); r["fin"] = r["im"]*((1-ombre)+ombre*a)[..., None]*(1-.10*(1-a)[..., None]*np.array((0, .3, .1)))
    def epure(s, *poses):
        """Retire les facettes que personne ne peut voir : enfouies dans la pose de base et dans celles-ci aussi."""
        D = [(slice(None, None, 2) if r["h"] > 5 else slice(None), slice(None, None, 2) if r["w"] > 5 else slice(None)) for r in s.R]; f = np.zeros(sum(r["X"][d].shape[0]*r["X"][d].shape[1] for r, d in zip(s.R, D)), np.uint8)
        for M in [s.M]+[s.matrices({**s.pose, **{k: tuple(np.add(s.pose.get(k, (0, 0, 0)), v)) for k, v in p.items()}}) for p in poses]:
            q = np.array([np.asarray(p)@M[o][0].T+M[o][1] for o, p, *_ in s.Q], np.float32).reshape(len(s.Q), 12); X = np.ascontiguousarray(np.concatenate([(r["X"][d]@M[r["os"]][0].T+M[r["os"]][1]).reshape(-1, 3) for r, d in zip(s.R, D)]).astype(np.float32)); N = np.ascontiguousarray(np.concatenate([(r["N"][d]@M[r["os"]][0].T).reshape(-1, 3) for r, d in zip(s.R, D)]).astype(np.float32)); lib().voit(g_(q), ctypes.c_long(len(q)), g_(X), g_(N), ctypes.c_long(len(X)), 40, ctypes.c_float(90), g_(f))
        k = 0; F = []
        for r, d in zip(s.R, D): h, w = r["X"][d].shape[:2]; F.append(f[k:k+h*w].reshape(h, w)); k += h*w
        G = []
        for q in s.Q:
            u, a, (di, dj) = q[3], F[q[2]], D[q[2]]; i, j = di.step or 1, dj.step or 1; a = a[max(0, int(u[:, 1].min()/i)):int(np.ceil(u[:, 1].max()/i))+1, max(0, int(u[:, 0].min()/j)):int(np.ceil(u[:, 0].max()/j))+1]
            if a.size == 0 or a.any(): G.append(q)
        n = len(s.Q); s.Q = G; return n-len(G)
    def range_(s, W=512):
        """Les images cote a cote dans l'atlas ; entre elles, la teinte de la plus proche (de loin, l'image se reduit sans bavure)."""
        ordre = sorted({q[2] for q in s.Q}, key=lambda i: (-s.R[i]["h"], -s.R[i]["w"])); x = y = hl = 0; place = {}
        for i in ordre:
            r = s.R[i]; w, h = r["w"]+2, r["h"]+2
            if w > W: raise ValueError(f"{s.nom} : une piece de {w} points est trop large")
            if x+w > W: x, y, hl = 0, y+hl, 0
            place[i] = (x+1, y+1); x += w; hl = max(hl, h)
        H = (y+hl+31)//32*32; A = np.zeros((H, W, 4), np.uint8); P = np.zeros((H, W), bool)
        for i, (x, y) in place.items(): r = s.R[i]; c = (slice(y-1, y+r["h"]+1), slice(x-1, x+r["w"]+1)); P[c] = True; A[c] = np.dstack([np.pad(r["fin"], ((1, 1), (1, 1), (0, 0)), "edge"), np.full((r["h"]+2, r["w"]+2), 255) if r["al"] is None else np.pad(r["al"], 1, "edge")]).clip(0, 255).astype(np.uint8)
        from scipy.ndimage import distance_transform_edt as loin; j = loin(~P, return_distances=False, return_indices=True); A = np.where(P[..., None], A, A[j[0], j[1]]*np.array((1, 1, 1, 0), np.uint8)+np.array((0, 0, 0, 255), np.uint8))
        s.atlas = A; s.quads = [(o, p, uv+place[k]) for o, p, k, uv in s.Q]; return s
def deterre(a, s=.17, n=4):
    """Les points caches dans une autre piece sont noirs : ils prennent la lumiere de leurs voisins, sinon ils bordent les coutures de dents noires."""
    a = a.copy()
    for _ in range(n):
        m = a < s
        if not m.any() or m.all(): break
        q = np.pad(np.where(m, 0, a), 1); c = np.pad((~m).astype(float), 1); S = sum(q[1+i:q.shape[0]-1+i, 1+j:q.shape[1]-1+j] for i in (-1, 0, 1) for j in (-1, 0, 1)); N = sum(c[1+i:c.shape[0]-1+i, 1+j:c.shape[1]-1+j] for i in (-1, 0, 1) for j in (-1, 0, 1)); f = m & (N > 0); a[f] = np.maximum(s+.01, S[f]/N[f])
    return a
def vue(L, W=600, H=811, az=37., el=6., fov=16., dist=None, cible=(1.2, 35.2), ss=3, ecart=30.):
    """L'apercu d'un ou plusieurs personnages finis, dans la lumiere du jeu. az : de combien la camera tourne vers sa droite."""
    if not isinstance(L, (list, tuple)): L = [L]
    HT = max(p.atlas.shape[0] for p in L); A = np.zeros((HT, 512*len(L), 4), np.uint8); q, uv, no = [], [], []; a, e = np.radians((az, el)); dr = V3(np.cos(a), 0, np.sin(a))
    for i, p in enumerate(L):
        A[:p.atlas.shape[0], 512*i:512*i+512] = p.atlas; d = dr*(i-(len(L)-1)/2)*ecart
        for o, P, u in p.quads: P = p.monde(o, P)+d; q.append(P); uv.append(u+(512*i, 0)); c1, c2 = np.cross(P[1]-P[0], P[2]-P[0]), np.cross(P[2]-P[0], P[3]-P[0]); no.append(un(c1+c2))
    q, uv, no = [np.ascontiguousarray(np.array(v, np.float32)) for v in (q, uv, no)]; D = dist or 74.5/2/np.tan(np.radians(fov/2)); c = np.array((0, cible[1], 0), float)+dr*cible[0]; o = c+D*V3(-np.sin(a)*np.cos(e), np.sin(e), np.cos(a)*np.cos(e)); cam = np.array([*o, *c], np.float32); out = np.zeros((H, W, 3), np.uint8); A = np.ascontiguousarray(A)
    lib().rendu(g_(q), g_(uv), g_(no), ctypes.c_long(len(q)), g_(A), A.shape[1], A.shape[0], g_(cam), W, H, ctypes.c_float(fov), ss, ctypes.c_float(0.), g_(out)); return Image.fromarray(out)
