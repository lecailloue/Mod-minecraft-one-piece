"""Le gardien du dernier roi : un colosse d'os et de pierre noire, en armure de laque rouge et d'or, les lauriers au front, une cape de marbre en lambeaux ou court une branche en fleurs, un grand sabre au fil turquoise.
Chaque os est taille a part (atelier.py) autour de son articulation ; l'unite vaut un seizieme de bloc, le devant est vers z +, sa droite vers x -. client/GardienRenderer les assemble et les anime.
Usage : python3 tools/vege/gardien.py [vue]"""
import json, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sculptures as SC
from sculptures import *
from atelier import TEX, ANIM, G, matiere, CLE
# ------------------------------------------------------------------ les matieres : des pierres taillees, chacune son ton, un joint sombre, des paillettes d'or
def dalles(nom, base, lh, lw, joint, ecart=.07, clair=1.12, veine=None, nv=0, taches=None, grain=.03):
    """Des dalles irregulieres (hauteurs lh, largeurs lw, en points) ; veine : la couleur des fissures ; taches : (couleur, part) de petits eclats."""
    r = rg(nom); a = np.zeros((G, G, 3)); y = 0
    while y < G:
        h = min(int(r.integers(*lh)), G-y); h = G-y if G-y-h < 5 else h; x = 0; d = int(r.integers(G))
        while x < G:
            w = min(int(r.integers(*lw)), G-x); w = G-x if G-x-w < 5 else w; t = np.array(base, float)*(1+ecart*(2*r.random()-1)); p = np.broadcast_to(t, (h, w, 3)).copy(); p[0] *= clair; p[:, 0] *= (1+clair)/2; p[-1] = np.array(joint, float); p[:, -1] = p[:, -1]*.35+np.array(joint, float)*.65; a[np.ix_(np.arange(y, y+h), (np.arange(x, x+w)+d) % G)] = p; x += w
        y += h
    if taches:
        for _ in range(int(G*G*taches[1]/3)): i, j = r.integers(G, size=2); q = [(i, j), (i, (j+1) % G), ((i+1) % G, j)][:int(r.integers(1, 4))]; [a.__setitem__(k, np.array(taches[0])*r.uniform(.85, 1.1)) for k in q]
    for _ in range(nv):
        i, j = r.integers(G, size=2); di = int(r.choice((-1, 1)))
        for k in range(int(r.integers(8, 20))): a[i % G, j % G] = a[i % G, j % G]*.45+np.array(veine)*.55; j += 1 if r.random() < .55 else 0; i += di if r.random() < .6 else 0
    a *= 1+grain*(2*r.random((G, G, 1))-1); o = np.full((G, G, 4), 255, np.uint8); o[..., :3] = np.clip(a, 0, 255); TEX[nom] = o
dalles("sc_noire", (74, 69, 67), (7, 11), (8, 14), (40, 37, 37), .10, 1.18, (150, 104, 58), 2, ((160, 112, 62), .012)); dalles("sc_grise", (138, 128, 119), (8, 12), (9, 15), (86, 78, 73), .10, 1.12, (150, 116, 84), 2)
dalles("sc_osseux", (228, 211, 185), (10, 15), (11, 17), (192, 174, 146), .045, 1.05, (196, 146, 84), 6); dalles("sc_drape", (228, 208, 182), (9, 15), (10, 17), (204, 182, 152), .04, 1.04, (196, 138, 74), 7, ((202, 148, 84), .006))
matiere("sc_laque", (134, 60, 50), .08, .05, 0, ((108, 46, 40), .22)); matiere("sc_laque_c", (168, 88, 72), .05, .05); matiere("sc_cordon", (122, 54, 48), .06, .08, .12); matiere("sc_toge", (230, 211, 184), .035, .02, .04, ((208, 160, 104), .06)); matiere("sc_petale", (166, 72, 70), .07, .05, 0, ((190, 98, 92), .25)); matiere("sc_rameau", (74, 54, 48), .08, .07, .08)
matiere("sc_fil", (74, 226, 212), .10, .05, .12, ((150, 250, 240), .25)); matiere("sc_or_v", (198, 146, 78), .05, .04, 0, ((160, 110, 58), .14))
def image(nom, fond, dessins):
    """Une image dessinee point par point : fond (couleur, ou tableau), puis (x, y, lignes, couleur)."""
    r = rg(nom); a = np.array(fond, float)*np.ones((G, G, 1)) if np.ndim(fond) == 1 else np.array(fond, float)
    for x, y, L, k in dessins:
        for j, l in enumerate(L):
            for i, c in enumerate(l): c == "#" and y+j < G and x+i < G and a.__setitem__((y+j, x+i), np.array(k, float)*r.uniform(.93, 1.07))
    o = np.full((G, G, 4), 255, np.uint8); o[..., :3] = np.clip(a*(1+.03*(2*r.random((G, G, 1))-1)), 0, 255); TEX[nom] = o
def plaque_(nom, dessins):
    """Une plaque de laque : le cadre rouge en relief, le fond noir, ses restes d'or."""
    r = rg(nom); a = np.array(TEX["sc_noire"][..., :3], float); a[:] = a*.92; b = 4
    for q in range(b): k = np.array((152, 72, 58) if q in (1, 2) else (112, 48, 42) if q == 3 else (130, 58, 48), float); a[q, q:G-q] = k*1.10; a[q:G-q, q] = k*1.04; a[G-1-q, q:G-q] = k*.90; a[q:G-q, G-1-q] = k*.94
    a[b, b:G-b] *= .55; a[b:G-b, b] *= .65; image(nom, a, dessins)
OR_T, OR_B = (208, 156, 80), (160, 112, 60)
plaque_("sc_plaque", [(7, 20, ["###..##", ".####..", "..##..."], OR_T), (18, 8, ["##...", "####.", ".#.##"], OR_B), (20, 22, [".##", "###"], OR_T)]); plaque_("sc_plaque_b", [(8, 8, ["..###", ".##..", "##..."], OR_T), (16, 19, ["#..##..", "#######", ".##..##"], OR_T), (7, 23, ["##", "#."], OR_B)])
FLEUR_ = ["......##......", ".....####.....", ".....####.....", ".###..##..###.", "#####.##.#####", ".#####..#####.", "...##.##.##...", "....######....", "..####..####..", ".####.##.####.", ".###..##..###.", "......##......"]
plaque_("sc_plaque_f", [(9, 10, FLEUR_, OR_T), (15, 15, ["##", "##"], (240, 200, 120))])
cle_ = [l*4 for l in CLE]; f_ = np.zeros((G, G, 3)); f_[:16] = (58, 52, 50); f_[16:] = (226, 212, 186); image("sc_bande", f_, [(0, 1, cle_, (214, 164, 88)), (0, 8, ["#"*32], (120, 84, 48)), (0, 0, ["#"*32], (96, 70, 46)), (0, 17, cle_, (112, 92, 76)), (0, 25, ["#"*32], (150, 128, 104))])
def flammes(n=16):
    """Le feu du sabre : il part du fil, presque blanc, passe au turquoise et se fond dans la lame noire ; des langues montent et se tordent. Tout se raccorde, en long comme dans le temps.
    sc_flamme : le plat de la lame, en haut l'ame noire, en bas le fil. sc_halo : la meme flamme seule sur du noir, pour la lueur qui s'ajoute autour."""
    r = rg("flammes"); x, y = np.meshgrid((np.arange(G)+.5)/G, (np.arange(G)+.5)/G); d = 1-y; W2 = 2*np.pi; ph = r.random(12)*W2; lisse = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1))
    k = np.fft.fftfreq(G)*G; K = np.hypot(k[None]*1.0, k[:, None]*2.2); g = np.fft.ifft2(np.fft.fft2(r.normal(size=(G, G)))*np.exp(-(K/5.)**2)).real; g /= np.abs(g).max()
    pal = np.array([(56, 52, 52), (44, 62, 64), (26, 104, 104), (40, 172, 164), (92, 232, 218), (190, 252, 244), (238, 255, 252)], float); pos = np.array((0, .14, .34, .56, .84, .97, 1.1)); lum = np.array([(0, 0, 0), (2, 14, 14), (8, 52, 50), (22, 110, 104), (54, 176, 166), (110, 214, 204), (140, 226, 216)], float); A, B = [], []; pierre = np.array(TEX["sc_noire"][..., :3], float); pierre = pierre/pierre.mean((0, 1))
    for f in range(n):
        t = f/n; xx = x+.035*np.sin(W2*(1.5*d*1-t)+ph[0])*d+.02*np.sin(W2*(3*d+2*t)+ph[1])*d; onde = lambda a, b, q: np.sin(W2*(a*xx+b*t)+ph[q]); h = .72+.13*onde(2, 1, 2)+.13*onde(3, -1, 3)+.10*onde(5, 2, 4)+.07*onde(8, -3, 5)
        m = np.roll(g, -int(round(f*G/n)), 0); I = lisse((h-d)/.62+.10)*(1-.30*d)+.20*m*np.clip(1-abs(d-.4)/.45, 0, 1); I = np.clip(np.maximum(I*.97, .80*np.exp(-(d/.24)**2))+.16*np.exp(-(d/.07)**2), 0, 1)
        q = np.stack([np.interp(I, pos, pal[:, c]) for c in range(3)], -1); q = q*(1+(pierre-1)*np.clip(1-I/.35, 0, 1)[..., None]*.9); o = np.full((G, G, 4), 255, np.uint8); o[..., :3] = np.clip(q, 0, 255); A.append(o)
        I2 = np.clip(lisse((h*1.02-d)/.75)*(1-d)**.7, 0, 1); q = np.stack([np.interp(I2, pos, lum[:, c]) for c in range(3)], -1); o = np.full((G, G, 4), 255, np.uint8); o[..., :3] = np.clip(q, 0, 255); B.append(o)
    ANIM["sc_flamme"], ANIM["sc_halo"] = (A, 2), (B, 2); TEX["sc_flamme"], TEX["sc_halo"] = A[0], B[0]
flammes(); HALO = 8   # une face qui n'est que lumiere : client/GardienRenderer l'ajoute par-dessus
OS = {}   # nom -> (parent, articulation dans le repere du parent, fonction)
def os_(nom, parent, x, y, z, fin=6.):
    def f(g): OS[nom] = (parent, (x, y, z), g); S["gardien_"+nom] = dict(f=g, fr="", en="", fin=fin); return g
    return f
NO, GR, OSS, DR, LA, LC, CO, OV = "sc_noire", "sc_grise", "sc_osseux", "sc_drape", "sc_laque", "sc_laque_c", "sc_cordon", "sc_or_v"
# ------------------------------------------------------------------ les outils
def cadre_(y, hx, hz, ch=1.4, cx=0., cz=0.):
    """Un rectangle a coins coupes, a la hauteur y."""
    return np.array([(cx+hx, y, cz-hz+ch), (cx+hx-ch, y, cz-hz), (cx-hx+ch, y, cz-hz), (cx-hx, y, cz-hz+ch), (cx-hx, y, cz+hz-ch), (cx-hx+ch, y, cz+hz), (cx+hx-ch, y, cz+hz), (cx+hx, y, cz+hz-ch)], float)
def pave(b, L, mat, ch=1.4, bas=1, haut=1): b.nappe([cadre_(y, hx, hz, ch, *c) for y, hx, hz, *c in L], mat, bas=mat if bas else None, haut=mat if haut else None)
def bande(b, y0, y1, hx, hz, ch=1.4, cx=0., cz=0., lev=.7, cle=0., hx1=None, hz1=None):
    """Un bracelet d'or : deux levres en relief, la frise grecque entre elles, tout autour."""
    hx1, hz1 = hx1 or hx, hz1 or hz; h = y1-y0; le = min(1.05, h*.24); f = lambda y: ((hx+(hx1-hx)*(y-y0)/h), (hz+(hz1-hz)*(y-y0)/h))
    for a, c in ((y0, y0+le), (y1-le, y1)): b.nappe([cadre_(a, *f(a), ch, cx, cz), cadre_(a+.15, *(np.array(f(a))+lev), ch, cx, cz), cadre_(c-.15, *(np.array(f(c))+lev), ch, cx, cz), cadre_(c, *f(c), ch, cx, cz)], OV, bas=OV, haut=OV)
    P, Q = cadre_(y0+le-.1, *(np.array(f(y0+le))+.12), ch, cx, cz), cadre_(y1-le+.1, *(np.array(f(y1-le))+.12), ch, cx, cz)
    for i in range(8):
        k = (i+1) % 8; p = [P[i], P[k], Q[k], Q[i]]; n = np.cross(p[1]-p[0], p[3]-p[0]); o = (P[i]+P[k])/2-P.mean(0); p = p if n@o > 0 else [P[k], P[i], Q[i], Q[k]]; w = np.linalg.norm(p[1]-p[0])/16; b.face(p, "sc_bande", uv=[(0, .28), (min(1, w), .28), (min(1, w), .0), (0, .0)])
def pan(b, a, c, w0, w1, n, e, mat, k=1., bis=0., fond=True):
    """Un pan de a a c, large de w0 puis w1, epais de e, tourne vers n."""
    a, c = np.array(a, float), np.array(c, float); d = unit(c-a); n = np.array(n, float); n = unit(n-d*(n@d)); w = np.cross(d, n); R = lambda o, l: [o-w*l/2-n*e/2, o+w*l/2-n*e/2, o+w*l/2+n*e/2, o-w*l/2+n*e/2]; q0, q1 = R(a, w0), R(c, w1); C = np.full((2, 4), k)
    b.nappe([q0, q1], mat, bas=mat, haut=mat, c=C, axe=d)
def plaque(b, o, u, v, w, h, e, mat="sc_plaque", cote=LA):
    """Une plaque de laque de w sur h, son centre en o, u vers la droite, v vers le haut ; l'image dessus, la tranche rouge."""
    o, u, v = np.array(o, float), unit(np.array(u, float)), np.array(v, float); v = unit(v-u*(u@v)); n = np.cross(u, v); q = lambda l, m, z: [o-u*l-v*m+n*z, o+u*l-v*m+n*z, o+u*l+v*m+n*z, o-u*l+v*m+n*z]; A, B_ = q(w/2, h/2, -e/2), q(w/2-.35, h/2-.35, e/2); b.face(B_, mat, uv=[(0, 1), (1, 1), (1, 0), (0, 0)]); b.face(A[::-1], cote)
    for i in range(4): k = (i+1) % 4; b.face([A[i], A[k], B_[k], B_[i]], cote if i % 2 else LC)
def corde(b, P, r, pas=1.3, mat=CO):
    """Une corde torsadee : un boyau a six pans ou deux rouges alternent en biais, renfle a chaque tour."""
    P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(2, int(L[-1]/pas*1.4)); t = np.linspace(0, L[-1], n+1); Q = np.stack([np.interp(t, L, P[:, k]) for k in range(3)], 1); b.tube(Q, r*(1.06+.12*(np.arange(n+1) % 2)), lambda i, j: LC if (i+j) % 3 == 0 else mat, 6, haut=mat, bas=mat)
def gland_(b, o, L=6., r=1.5, d=(0, -1, 0)):
    """Un gland : une bague d'or, des fils taches qui s'ecartent."""
    o, d = np.array(o, float), unit(np.array(d, float)); T = b.T; u = unit(np.cross(d, A_(.1, .2, 1))); b.T = (T[0]@np.stack([u, -d, np.cross(u, -d)], 1), T[0]@o+T[1]); b.boite((-r*.8, -1.6, -r*.8), (r*.8, 0, r*.8), LA, bis=.35); b.boite((-r*.95, -2.3, -r*.95), (r*.95, -1.5, r*.95), OV, bis=.25)
    for x in (-1, 0, 1):
        for z in (-1, 0, 1): b.boite((x*r*.62-r*.33, -2.2-L*(1-.06*abs(x*z)-.05*((x+2*z) % 3)), z*r*.62-r*.33), (x*r*.62+r*.33, -2.2, z*r*.62+r*.33), CO, c=.92+.08*((x+z) % 3))
    b.T = T
def laurier_(b, o, d, n, L, l, mat=OV, k=1., veines=True, bord="sc_or"):
    """Une feuille de laurier : une plaque epaisse, taillee en pointe, sa nervure et ses veines gravees."""
    o, d = np.array(o, float), unit(np.array(d, float)); n = np.array(n, float); n = unit(n-d*(n@d)); w = np.cross(d, n); C = [(0, 0), (.20, .62), (.52, 1.), (1., 0), (.52, -1.), (.20, -.62)]; e = .42*min(1., l/1.3); a_ = .40*min(1., l/1.3); P = [o+d*L*a+w*l*c for a, c in C]; T, U = [p+n*e for p in P], [p-n*e for p in P]; m0, m1 = o+d*L*.20+n*(e+a_), o+d*L*.55+n*(e+a_)
    def f(q, m, k_, dehors):
        q = np.array(q, float); v = np.cross(q[1]-q[0], q[2]-q[0]); b.face(q if v@dehors > 0 else q[::-1], m, k_)
    for sg, (i, j) in ((1, (1, 2)), (-1, (5, 4))): c = k*(1.07 if sg > 0 else .95); f([T[0], T[i], m0, m0], mat, c, n); f([T[i], T[j], m1, m0], mat, c, n); f([T[j], T[3], m1, m1], mat, c, n); f([U[0], U[i], U[j], U[3]], mat, k*.85, -n)
    for i in range(6): j = (i+1) % 6; f([T[i], T[j], U[j], U[i]], bord, k*1.12, (P[i]+P[j])/2-(o+d*L*.5))
    if not veines: return
    b.latte(o+d*L*.08+n*(e+.30), o+d*L*.86+n*(e+.22), .34, .35, n, "sc_dore", c=.8); [b.latte(o+d*L*a+n*(e+.33), o+d*L*(a+.17)+w*sg*l*.62+n*(e+.12), .24, .3, n, "sc_dore", c=.8) for a in (.26, .46) for sg in (1, -1)]
# ------------------------------------------------------------------ le bassin, la ceinture, les plaques de la jupe
def rangs(b, phis, rayon, y0=9.6, H_=(5.4, 5.6, 6.2, 8.6), nb=(2, 2, 3, 3), fleur=True, larg=1.03):
    """Des plaques en quatre rangs, qui se recouvrent comme des tuiles, sur les pans d'un cone : phis, les angles (0 : devant, + : vers sa gauche) et la largeur de chaque pan."""
    for i, (phi, da) in enumerate(phis):
        y = y0
        for j, h in enumerate(H_):
            f = np.radians(phi); r0, r1 = rayon(phi, y), rayon(phi, y-h); d = A_(np.sin(f), 0, np.cos(f)); u = A_(np.cos(f), 0, -np.sin(f)); v = unit(d*(r0-r1)+A_(0, h, 0)); w = 2*(r0+r1)/2*np.tan(np.radians(da)/2)*larg*.985; n = nb[j]; o = d*((r0+r1)/2+.55+.10*j)+A_(0, y-h/2, 0)
            derniere = j == len(H_)-1; m = (["sc_plaque_f"] if derniere and fleur else ["sc_plaque", "sc_plaque_b"]); derniere = derniere and i % 2 == 0; m = ["sc_plaque_f"] if derniere and fleur else ["sc_plaque", "sc_plaque_b"]
            for k in range(n): plaque(b, o+u*(k-(n-1)/2)*w/n-A_(0, .5, 0), u, v, w/n-.12, h+1.3, 1.5, m[(k+j+i) % len(m)])
            y -= h
RJ = lambda phi, y: np.interp(y, (-17, 10), (14.6, 8.6))*(1 if abs(phi) < 150 else .96)
@os_("bassin", None, 0, 48, 0)
def bassin(b):
    pave(b, [(-7, 6.4, 5.0), (0, 8.0, 5.8), (6, 8.0, 5.6), (11, 7.8, 5.4)], NO); bande(b, 9.0, 12.6, 8.8, 6.6, 1.8)
    a = np.linspace(.12, 2*np.pi+.12, 26); [corde(b, [A_(10.2*np.sin(q), y+.25*np.sin(3*q+y), 8.1*np.cos(q)) for q in a], .95, 1.6) for y in (10.4, 8.5)]
    # le noeud, ses deux brins et leurs glands
    [corde(b, L_, 1.0, 1.4) for L_ in ([(-3.4, 10.4, 8.4), (-1.6, 11.6, 10.4), (1.2, 9.6, 11.4), (2.2, 7.4, 10.8)], [(3.4, 10.4, 8.4), (1.8, 11.4, 10.4), (-1.0, 9.4, 11.8), (-1.6, 7.4, 11.2)], [(-1.8, 9.2, 11.2), (0, 10.6, 12.2), (1.8, 9.2, 11.2)])]
    for x0, x1, L in ((-1.0, -1.6, 9.6), (1.6, 2.8, 7.0)): corde(b, [(x0, 8, 11.4), (x0*1.2, 4, 12.4), (x1, 8-L, 13.2)], .8, 1.4); gland_(b, (x1, 8.2-L, 13.3), 5.2, 1.35, (0, -1, .16))
    rangs(b, ((180, 48),), RJ, nb=(2, 2, 3, 3), fleur=False); rangs(b, ((0, 26),), lambda p, y: RJ(p, y)-.6, H_=(5.4, 5.4, 6.0, 9.6), nb=(1, 1, 1, 1), fleur=False)
@os_("jupe_g", "bassin", 6.2, 2, 0)
def jupe_g(b): b.pose(None, (-6.2, -2, 0)); rangs(b, ((30, 36), (66, 38), (103, 38), (140, 38)), RJ, nb=(1, 1, 2, 1)); b.pose()
@os_("jupe_d", "bassin", -6.2, 2, 0)
def jupe_d(b):
    b.pose(None, (6.2, -2, 0)); rangs(b, ((-30, 36), (-66, 38), (-103, 38), (-140, 38)), RJ, nb=(1, 1, 2, 1))
    # le pan de marbre noue a la ceinture, qui tombe sur la hanche droite : deux epaisseurs, la frise au bord
    def tombe(n, hx, hz, cx, cz, L0, L1, y0, e, cle_y, r0):
        for i in range(n):
            t = (i+.5)/n; a, c = A_(hx[0]+(hx[1]-hx[0])*t, y0, hz[0]+(hz[1]-hz[0])*t), A_(cx[0]+(cx[1]-cx[0])*t, L0+(L1-L0)*t, cz[0]+(cz[1]-cz[0])*t); m = (a+c)/2+A_(-.2, 0, .9); nn = A_(-.55*(1-t)-.1, .12, 1); pl = .16*(1 if i % 2 else -1); w0, w1 = abs(hx[1]-hx[0])/n*1.6, abs(cx[1]-cx[0])/n*1.22
            for (p, q, u, v) in ((a, m, w0, (w0+w1)/2), (m, c, (w0+w1)/2, w1)): pan(b, p+unit(nn)*pl, q+unit(nn)*pl, u, v, nn, e, DR, .95+.07*(i % 2))
            d = unit(c-m); p, q = c-d*5.0+unit(nn)*(pl+e/2+.08), c-d*1.4+unit(nn)*(pl+e/2+.08); w = np.cross(d, unit(nn-d*(nn@d))); w = w if w[0] > 0 else -w; b.face([q-w*w1/2, q+w*w1/2, p+w*w1/2, p-w*w1/2], "sc_bande", uv=[((i % 4)*.25, .80), ((i % 4)*.25+.25, .80), ((i % 4)*.25+.25, .50), ((i % 4)*.25, .50)]) if cle_y else None
    tombe(7, (-7.4, -.6), (8.2, 10.6), (-18.0, -4.6), (9.4, 16.2), -16.5, -13.0, 9.6, 1.3, True, 0); tombe(6, (-5.6, .8), (10.0, 11.6), (-11.4, -.4), (14.6, 16.8), -9.8, -4.6, 9.4, 1.2, True, 0); b.pose()
# ------------------------------------------------------------------ le torse
@os_("torse", "bassin", 0, 3, 0)
def torse(b):
    pave(b, [(6, 7.4, 5.0), (12, 8.6, 5.9), (17, 9.2, 6.6), (22, 9.9, 6.8), (25.6, 9.4, 6.2), (28, 6.0, 4.8)], NO, 2.0)
    for y in (11.7, 13.5): b.nappe([cadre_(y-.55, 8.6, 6.1, 2.0), cadre_(y-.45, 9.4, 6.9, 2.0), cadre_(y+.45, 9.4, 6.9, 2.0), cadre_(y+.55, 8.6, 6.1, 2.0)], OV, bas=OV, haut=OV)
    pave(b, [(11.8, 8.9, 6.4), (13.4, 8.9, 6.4)], "sc_dore", 2.0); [b.boite((x-.7, 11.6, 6.2), (x+.7, 13.6, 7.2), OV, bis=.25) for x in (-5.6, 0, 5.6)]
    # le plastron : ses pans, la grande frise en chevron, le laurier
    for sg in (1, -1): b.nappe([[(0, 13.6, 7.3), (sg*7.0, 13.4, 6.8), (sg*7.0, 13.4, 5), (0, 13.6, 5)][::sg], [(0, 18.5, 8.6), (sg*8.4, 18.0, 7.3), (sg*8.4, 18.0, 5), (0, 18.5, 5)][::sg], [(0, 24, 8.0), (sg*8.6, 22.0, 7.2), (sg*8.6, 22.0, 5), (0, 24, 5)][::sg]], NO, bas=NO, haut=NO)
    for sg in (1, -1):
        a, c = A_(0, 23.4, 8.8), A_(sg*9.6, 21.0, 7.7); d = unit(c-a); up = unit(np.cross(A_(0, 0, 1), d)*sg); n = unit(np.cross(d, up)*sg); h = 1.75
        for q, l in ((h, 1.0), (-h, 1.0)): b.latte(a+up*q-d*.3, c+up*q, l, 1.3, n, OV, .3)
        p = [a-up*h+n*.15, c-up*h+n*.15, c+up*h+n*.15, a+up*h+n*.15]; p = p if sg > 0 else [p[1], p[0], p[3], p[2]]; b.face(p, "sc_bande", uv=[(0, .28), (.62, .28), (.62, 0), (0, 0)]); b.latte(c+up*2.2, c-up*2.2, 1.2, 1.4, n, OV, .3)
        e = A_(sg*9.8, 21, 7.0); b.latte(e, (sg*10.0, 20.6, -6.6), 3.6, 1.0, (sg, 0, 0), OV, .3); b.latte((sg*7.6, 26.8, 5.6), (sg*8.2, 27.4, -5.0), 3.4, 1.6, (0, 1, 0), NO, .4, OV)
        b.motif(["#..", "##.", ".##"], (sg*6.6-(1.2 if sg < 0 else 0), 16.0, 7.55), (1, 0, 0), (0, 1, 0), .5, .3, OV)
    pave(b, [(24.8, 8.2, 6.0), (26.6, 8.4, 6.2), (28.0, 6.6, 5.2), (27.6, 5.6, 4.4)], OV, 1.8, haut=0)
    for sg in (1, -1):   # le laurier du plastron, feuille a feuille, et le fer de lance au milieu
        P = courbe([(sg*.6, 13.9, 8.1), (sg*3.6, 15.0, 8.35), (sg*4.6, 17.6, 8.45), (sg*3.4, 20.2, 8.7)], np.linspace(0, 1, 6)); [b.latte(u, v, .55, .5, (0, 0, 1), OV) for u, v in zip(P[:-1], P[1:])]
        for i in range(5): d = unit(P[i+1]-P[i]); [b.feuille(P[i]+(0, 0, .25), unit(d+k*A_(d[1], -d[0], 0)*.95), (0, 0, 1), 2.5, .62, OV, 1.05) for k in (-1, 1)]
    b.latte((0, 15.4, 8.5), (0, 20.0, 9.0), .55, .6, (0, 0, 1), OV); b.nappe([[A_(-k, y, 8.7+.02*(y-18)), A_(0, y, 9.3+.02*(y-18)), A_(k, y, 8.7+.02*(y-18)), A_(0, y, 8.3)] for k, y in ((.3, 18.6), (.9, 19.6), (.05, 21.6))], "sc_or", haut="sc_or")
    # les cordons rouges des epaules
    for x, y, z, L in ((-10.2, 23.6, 7.0, 3.6), (7.4, 22.6, 9.0, 2.8)): b.boite((x-1.3, y-1.2, z-1.0), (x+1.3, y+1.4, z+1.2), CO, rot(az=20), None, .5); corde(b, [(x, y, z+.6), (x-.5, y-1.8, z+1.2), (x-.2, y-3.0, z+1.0)], .6, 1.1); gland_(b, (x-.2, y-2.8, z+1.0), L, 1.0)
    # le haut de la cape : de gros plis, serres sur la poitrine et a l'epaule droite, qui s'ouvrent en passant sur l'epaule gauche
    r = rg("drape"); N = 5
    for i in range(N):
        t = i/(N-1); P = courbe([(2.6+3.4*t, 26.2-3.8*t, 8.0+1.0*t), (8.6+5.0*t, 28.6-4.6*t, 9.0+2.8*t), (15.0+7.4*t, 28.4-7.6*t, 3.4+1.4*t), (13.4+8.0*t, 28.6-9.4*t, -6.0-3.0*t), (4.6+5.0*t, 29.0-10.0*t, -10.0-4.4*t), (-4.0+.6*t, 28.6-6.2*t, -9.6-3.4*t), (-10.2, 27.0-1.6*t, -5.8-1.0*t)], np.linspace(0, 1, 15)); q = np.interp(np.linspace(0, 1, 15), (0, .2, .5, .8, 1), (1.1, 1.75, 2.15, 1.95, 1.1))*r.uniform(.94, 1.08); b.tube(P, q, "sc_toge", 6, haut="sc_toge", bas="sc_toge", phase=r.uniform(0, .8), c=None)
# ------------------------------------------------------------------ la cape : des pans etroits qui s'evasent, le bas en lambeaux, la branche en fleurs
NC = 25; RC = rg("cape 2"); PHI = np.linspace(38, 226, NC)+np.r_[0, RC.uniform(-1.6, 1.6, NC-2), 0]; LP = np.gradient(PHI)
HAUT = np.interp(PHI, (30, 60, 90, 130, 180, 226), (23, 23, 22, 21, 22, 25))
BAS_ = np.interp(PHI, (38, 50, 63, 78, 94, 110, 126, 140, 152, 162, 172, 186, 204, 226), (-38, -43, -40, -33, -27, -33, -38, -42, -36, -23, -13, -20, -31, -24))+RC.uniform(-3.0, 3.0, NC)
def peau_(phi, y):
    """Le point de la cape a cet angle et a cette hauteur (repere du torse) : au large du bras gauche, puis evasee vers le bas."""
    f = np.radians(phi); t = np.clip((25-y)/62., 0, 1); A = (30, 60, 90, 140, 180, 226); rx = np.interp(phi, A, (15, 20, 21, 17.5, 13.5, 12.5))+np.interp(phi, A, (12, 17, 19, 16, 10, 5.5))*t; rz = np.interp(phi, A, (13.5, 17, 15, 11.5, 12.6, 11.0))+np.interp(phi, A, (-7, 3, 8, 11, 12, 8))*t; return A_(1.6*(1-abs(phi-120)/120)+rx*np.sin(f), y, rz*np.cos(f))
def dehors_(phi, y): u, v = peau_(phi+2, y)-peau_(phi-2, y), peau_(phi, y+1)-peau_(phi, y-1); n = np.cross(u, v); n = unit(n); return n if n@(peau_(phi, y)*(1, 0, 1)) > 0 else -n
COUPE, PART = -2., 84   # la ou la cape plie ; ce qui est devant cet angle suit le bras gauche
FUIT = lambda phi, y: phi+.34*(226-phi)*np.clip((phi-96)/40, 0, 1)*np.clip((y+12)/36, 0, 1)   # les plis du dos rayonnent depuis l'epaule droite
def cape_(b, haut, pose, devant=False):
    r = rg("pans"+str(haut)); b.pose(None, -np.array(pose, float)); da = PHI[1]-PHI[0]; ici = lambda phi: (phi < PART) == devant
    for i, phi in enumerate(PHI):
        y0, y1 = (HAUT[i], max(BAS_[i], COUPE)) if haut else (COUPE+1.6, BAS_[i])
        if y1 >= y0-1 or not ici(phi): continue
        Y = np.linspace(y0, y1, max(2, int((y0-y1)/8.5)+1)); pli = (.62 if i % 2 else -.42)-(0 if haut else .3); d_ = LP[i]; F = FUIT; l = lambda y: np.linalg.norm(peau_(F(phi+d_/2, y), y)-peau_(F(phi-d_/2, y), y))*1.14
        for a, c in zip(Y[:-1], Y[1:]): n0, n1 = dehors_(F(phi, a), a), dehors_(F(phi, c), c); pan(b, peau_(F(phi, a), a)+n0*pli, peau_(F(phi, c), c)+n1*pli, l(a), l(c), (n0+n1)/2, 1.15, DR, .97+.05*(i % 2))
        if BAS_[i] < COUPE and not haut or BAS_[i] >= COUPE and haut:   # le lambeau : deux dents inegales
            y = BAS_[i]; n = dehors_(phi, y); L_ = l(y)*.96; w = unit(peau_(phi+da/2, y)-peau_(phi-da/2, y)); o = peau_(phi, y)+n*pli
            for k, L in ((-1, r.uniform(1.2, 5.0)), (1, r.uniform(.2, 3.2))): pan(b, o+w*k*L_/4+A_(0, .1, 0), o+w*k*L_/4+A_(0, -L, 0), L_*.46, L_*.42, n, 1.1, DR, .98); L > 2.4 and pan(b, o+w*(k*L_/4+.35)+A_(0, -L+.1, 0), o+w*(k*L_/4+.35)+A_(0, -L-1.8, 0), L_*.24, L_*.2, n, 1.0, DR, .95)
    # la frise au bas du dos, a droite
    for i, phi in enumerate(PHI):
        if phi > 188 and not devant:
            y = BAS_[NC-3]+6.5+.10*(phi-188)
            if (y < COUPE) == haut or y-4 < BAS_[i]: continue
            n = dehors_(phi, y); da = LP[i]; p = lambda q, h: peau_(q, y+h)+n*(1.32 if i % 2 else .28); b.face([p(phi-da*.55, -2.2), p(phi+da*.55, -2.2), p(phi+da*.55, 2.2), p(phi-da*.55, 2.2)], "sc_bande", uv=[((i % 4)*.25, .80), ((i % 4)*.25+.25, .80), ((i % 4)*.25+.25, .50), ((i % 4)*.25, .50)])
    # la branche : elle monte du flanc gauche vers le dos, et une autre sur le pan de devant
    S_ = lambda q: peau_(*q)+dehors_(*q)*1.6; dans = lambda y, phi: (y >= COUPE) == haut and ici(phi)
    for B, F in ((((96, -24), (106, -18), (114, -16), (124, -9), (136, -4), (146, 0), (156, 4), (166, 9), (172, 14)), ()), (((114, -16), (110, -10), (104, -6)), ()), (((136, -4), (134, 3), (140, 8)), ()), (((156, 4), (168, 3), (176, 5)), ()), (((62, -26), (66, -18), (70, -12), (64, -5), (62, 2)), ()), (((70, -12), (78, -8), (80, -2)), ()), (((66, -18), (57, -14), (54, -9)), ())):
        for u, v in zip(B[:-1], B[1:]):
            for k in range(2): a, c = np.array(u)+(np.array(v)-u)*k/2, np.array(u)+(np.array(v)-u)*(k+1)/2; dans((a[1]+c[1])/2, (a[0]+c[0])/2) and b.latte(S_(a), S_(c), 1.15 if len(B) > 4 else .85, .9, dehors_(*((a+c)/2)), "sc_rameau", .2)
    for phi, y, k in ((96, -25, 1.), (103, -17, 1.15), (110, -9.5, .95), (104, -5, 1.05), (122, -12, 1.), (129, -4, 1.2), (134, 4, .9), (141, 9, 1.05), (147, -4, 1.), (158, 7, 1.15), (165, 1, .85), (177, 6, 1.05), (173, 15, 1.2), (116, -19, .8), (62, -27, 1.), (68, -22, 1.1), (56, -8, 1.05), (57, -15, .8), (63, 3, 1.15), (70, -5, .85), (80, -1, 1.1), (78, -9, .95)):
        if not dans(y, phi): continue
        o, n = S_((phi, y))+dehors_(phi, y)*.35, dehors_(phi, y); u = unit(np.cross(A_(0, 1, 0), n)); v = np.cross(n, u); a0 = r.uniform(0, 72)
        for q in range(5): a = np.radians(a0+72*q); d = u*np.cos(a)+v*np.sin(a); b.latte(o+d*.45*k, o+d*2.35*k, 1.75*k, .9, unit(n+d*.18), "sc_petale", 0, c=.92+.06*(q % 3))
        b.latte(o-v*.55*k+n*.35, o+v*.55*k+n*.35, 1.1*k, .9, n, "sc_laque", 0)
    b.pose()
@os_("cape_a", "torse", 3, 24, -7, fin=10.)
def cape_a(b): cape_(b, True, (3, 24, -7))
@os_("cape_b", "cape_a", 0, COUPE-24, -4, fin=10.)
def cape_b(b): cape_(b, False, (3, COUPE, -11))
@os_("cape_c", "torse", 14, 23, 0, fin=10.)
def cape_c(b): cape_(b, True, (14, 23, 0), True)
@os_("cape_d", "cape_c", 4, COUPE-23, 3, fin=10.)
def cape_d(b): cape_(b, False, (18, COUPE, 3), True)
# ------------------------------------------------------------------ la tete : un crane taille, des meches de marbre, les lauriers d'or
@os_("tete", "torse", 0, 30.6, .8, fin=9.)
def tete_(b):
    m = OSS; pave(b, [(-5.4, 4.2, 4.0, 0, -.8), (3.5, 3.6, 3.6, 0, -.8)], NO, 1.0); [b.latte((sg*2.6, -5.0, 3.0), (sg*2.4, 1.4, 2.8), .8, .7, (0, 0, 1), OV) for sg in (1, -1)]; b.boite((-6.0, 4.4, -6.6), (6.0, 17.4, 5.2), m, bis=1.0)
    # le front, les tempes qui descendent sur les joues, les orbites profondes
    b.boite((-3.3, 11.3, 4.4), (3.5, 15.8, 7.5), m, bis=.45); b.boite((-6.7, 11.5, 3.6), (-3.0, 15.6, 7.1), m, bis=.45); b.boite((3.2, 11.0, 3.6), (6.7, 15.7, 7.2), m, bis=.45); b.boite((-6.0, 7.4, 4.6), (6.0, 11.6, 5.35), "sc_ebene")
    for sg in (1, -1): b.boite((sg*5.4, 4.4, .6), (sg*7.0, 12.6, 6.3), m, bis=.45); b.boite((sg*3.3, 3.4, 2.4), (sg*6.3, 7.7, 6.7), m, bis=.5); b.boite((sg*4.6, -.6, -2.0), (sg*6.3, 5.4, 4.4), m, bis=.5)
    # le nez et la machoire du haut, d'un seul bloc ; la bouche entrouverte ; la machoire du bas
    b.boite((-1.7, 7.0, 5.0), (1.7, 11.5, 7.6), m, bis=.4); b.boite((-3.9, 3.7, 4.0), (3.9, 8.3, 8.3), m, bis=.5); z = 8.36; b.face([(-.95, 5.9, z), (.95, 5.9, z), (.12, 7.7, z), (-.12, 7.7, z)], "sc_ebene"); b.boite((-4.4, 2.4, 3.0), (4.4, 3.9, 7.3), "sc_ebene"); b.boite((-5.2, -1.6, .8), (5.2, 2.5, 7.9), m, bis=.55); [b.boite((sg*3.0, 2.3, 5.5), (sg*5.1, 3.5, 7.8), m, bis=.3) for sg in (1, -1)]
    [b.boite((x-.09, 3.8, 7.6), (x+.09, 4.9, 8.36), "sc_ebene") for x in (-2.4, -.8, .8, 2.4)]; [b.boite((x-.55, 2.4, 6.6), (x+.55, 3.0, 7.75), m, bis=.15) for x in (-1.6, 0, 1.6)]
    # le bandeau noir au filet d'or, la calotte, les meches : des barres epaisses de longueurs inegales, qui s'ecartent en tombant
    r = rg("meches"); b.nappe([ov_(14.8, 6.6, 7.2, -.4), ov_(14.8, 7.5, 8.1, -.4), ov_(17.4, 7.4, 8.0, -.4), ov_(17.4, 6.4, 7.0, -.4)], NO); b.nappe([ov_(17.2, 7.2, 7.8, -.4), ov_(17.2, 7.8, 8.4, -.4), ov_(18.0, 7.7, 8.3, -.4), ov_(18.0, 6.8, 7.4, -.4)], OV); O = A_(0, 0, -.6); N = 16; ton = lambda a: GR if r.random() < np.interp(-np.cos(a), (-1, -.2, .5, 1), (0, .12, .75, .95)) else m
    for i in range(N):
        a = 2*np.pi*(i+.5)/N; d = A_(np.sin(a), 0, np.cos(a)); k = r.uniform(.92, 1.04); t_ = m if np.cos(a) > .60 else ton(a); E = d*(1, 1, 1.09); z = r.uniform(-.2, .35)
        for (q0, y0, q1, y1, w0, w1) in ((.6, 20.0, 4.4, 19.3, .7, 2.0), (4.2, 19.4, 7.0, 17.6, 2.0, 2.9)): pan(b, O+E*q0+A_(0, y0+z, 0), O+E*q1+A_(0, y1+z, 0), w0, w1, d+A_(0, 2-(q0 > 3)*1.2, 0), 1.4, t_, k)
    def meche(a, r0, r1, y0, y1, l, e, t_, k): d = A_(np.sin(a), 0, np.cos(a)); E = d*(1, 1, 1.07); A, C = O+E*r0+A_(0, y0, 0), O+E*r1+A_(0, y1, 0); b.latte(A, C, l, e, d+A_(0, .15, 0), t_, .3, c=k)
    for i in range(15): t = i/14; a = np.radians(58+244*t); meche(a, 7.5, 9.5, 15.0, 15.0-r.uniform(11.5, 15.5)*(1 if .1 < t < .9 else .88), 2.9, 2.0, ton(a), r.uniform(.88, 1.0))
    for i in range(12): t = i/11; a = np.radians(50+260*t+r.uniform(-3, 3)); meche(a, 8.3, 10.6, 15.2, 15.2-r.uniform(5.5, 11.0), 2.6, 1.9, ton(a), r.uniform(.96, 1.08))
    # les lauriers : deux rameaux noues derriere, qui remontent le long du crane jusqu'au-dessus des tempes
    for sg in (1, -1):
        Q_ = lambda t: A_(sg*9.2*np.sin(np.radians(170-134*t)), 11.4+7.6*t, -.6+9.7*np.cos(np.radians(170-134*t))); P = [Q_(t) for t in np.linspace(0, 1, 9)]; [b.latte(u, v, 1.1, 1.0, (u+v)/2*(1, 0, 1), OV, .25) for u, v in zip(P[:-1], P[1:])]
        for i, t in enumerate(np.linspace(.04, .94, 6)):
            o = Q_(t); dv = unit(Q_(t+.02)-Q_(t-.02)); de = unit(o*(1, 0, 1)); up = unit(np.cross(de, dv)); up = up if up[1] > 0 else -up; L = np.interp(t, (0, .4, 1), (5.4, 7.4, 8.8)); laurier_(b, o+de*.5, dv*.78+up*.62+de*.24, de-up*.10, L, 1.85, OV, r.uniform(.97, 1.08)); laurier_(b, o+de*.7, dv*.86-up*.46+de*.30, de+up*.10, L*.74, 1.6, OV, r.uniform(.94, 1.04))
        o = Q_(1.); dv = unit(o-Q_(.97)); laurier_(b, o, dv+A_(0, .35, 0), unit(o*(1, 0, 1)), 7.2, 1.8, OV, 1.06); laurier_(b, (sg*.9, 11.6, -10.6), (sg*.7, -.75, -.25), (0, .2, -1), 5.0, 1.4); laurier_(b, (sg*.9, 12.2, -10.6), (sg*.95, .30, -.2), (0, .2, -1), 4.6, 1.4)
    b.boite((-1.5, 10.4, -11.6), (1.5, 13.2, -9.6), "sc_or", bis=.5)
ov_ = lambda y, rx, rz, z=0.: anneau(y, 0, z, rx, rz, 16, 2.8, t0=np.pi/16)
@os_("yeux", "tete", 0, 0, 0)
def yeux(b):
    for sg in (1, -1): b.boite((sg*2.3, 8.9, 5.2), (sg*4.6, 10.3, 5.75), "sc_fil")
    b.boite((-2.6, 3.05, 6.8), (2.6, 3.35, 7.36), "sc_fil")
    for q in b.q: q[5] |= LUEUR
# ------------------------------------------------------------------ les bras : pierre grise, brassard d'or ; l'epauliere de laque a droite
def bras_(b, sg):
    pave(b, [(3.0, 3.6, 3.8), (0, 4.6, 4.8), (-8, 4.3, 4.5), (-15.5, 3.8, 4.0)], GR if sg < 0 else NO, 1.2); pave(b, [(-13.6, 4.2, 4.4), (-16.4, 4.0, 4.2)], NO, 1.2)
@os_("bras_d", "torse", -14.2, 22.0, 0)
def bras_d(b):
    bras_(b, -1); y = 6.4   # trois rangs de plaques, du cou vers le dehors
    for j, (h, r0, r1, n) in enumerate(((5.0, 3.6, 7.2, 4), (5.6, 7.0, 8.4, 5), (6.2, 8.2, 9.8, 5))):
        for k in range(n):
            f = np.radians(-90+(k-(n-1)/2)*(168/n)); d = A_(np.sin(f)*.94, 0, np.cos(f)); u = A_(np.cos(f)*.94, 0, -np.sin(f)); v = unit(-d*(r1-r0)+A_(0, h, 0)); w = 2*(r0+r1)/2*np.tan(np.radians(168/n)/2)*1.04; plaque(b, d*((r0+r1)/2+.2*j)+A_(1.0, y-h/2-.5, 0), u, v, w-.1, np.hypot(h, r1-r0)+1.2, 1.7, ("sc_plaque", "sc_plaque_b")[(k+j) % 2])
        y -= h-.3
    b.boite((-2.2, 5.6, -5.0), (4.6, 7.4, 5.0), LA, rot(az=14), None, .6, LC); corde(b, [(4.6, 5.4, 6.0), (4.4, 1.4, 7.6), (4.6, -2.0, 7.8)], .7, 1.1)
@os_("bras_g", "torse", 14.2, 22.0, 0)
def bras_g(b): bras_(b, 1)
def avant_(b, sg):
    pave(b, [(1.2, 3.6, 3.8), (-1, 4.5, 4.7), (-7, 4.2, 4.5), (-13, 3.5, 3.8)], NO, 1.2); bande(b, -5.0, -.8, 4.5, 4.8, 1.3, hx1=4.8, hz1=5.0); bande(b, -13.0, -10.4, 3.9, 4.2, 1.2); [b.latte((sg*4.3, -5, z), (sg*4.0, -10.6, z*.9), .9, .6, (sg, 0, 0), OV) for z in (-2.6, 2.6)]
    # la main : une paume, quatre doigts et le pouce serres autour d'une poignee qui file en z
    b.boite((-3.1, -18.0, -3.3), (3.1, -13.2, 3.3), GR, bis=.7); b.boite((-3.5, -15.6, -3.7), (3.5, -13.4, 3.7), GR, bis=.5, arete=OV)
    for i in range(4): z = -2.7+1.8*i; b.boite((sg*-3.0-1.0, -20.4, z-.85), (sg*-3.0+1.6, -16.0, z+.85), NO, bis=.35); b.boite((-3.0, -22.2, z-.85), (3.2, -20.0, z+.85), NO, bis=.4); b.boite((sg*3.0-1.4, -21.6, z-.85), (sg*3.0+.7, -17.8, z+.85), NO, bis=.4)
    b.boite((sg*-2.0-1.1, -19.2, 2.8), (sg*-2.0+2.2, -16.8, 5.0), NO, bis=.5)
@os_("avant_d", "bras_d", 0, -15.5, 0)
def avant_d(b): avant_(b, -1)
@os_("avant_g", "bras_g", 0, -15.5, 0)
def avant_g(b): avant_(b, 1)
# ------------------------------------------------------------------ le sabre : la poignee tressee, la garde a la grecque, la lame noire au fil turquoise
SAB = lambda z: 7.4*np.clip((z-14)/60., 0, 1)**2.1   # la courbure, vers le dos de la lame
@os_("sabre", "avant_d", 0, -19, 0)
def sabre(b):
    """La lame file en z, le fil vers y -."""
    b.nappe([cadre_(0, 1.5, 1.9, .5)[:, (0, 2, 1)]*(1, 1, 0)+(0, 0, z) for z in np.linspace(-9.5, 7, 5)], LA, bas=LA, haut=LA)
    for i in range(9):
        z = -8.6+1.75*i
        for sg in (1, -1): b.latte((sg*1.62, -2.0, z), (sg*1.62, 2.0, z+1.5*(1 if i % 2 else -1)), 1.0, .5, (sg, 0, 0), CO, .15, c=1.12); b.latte((-1.6, sg*2.0, z), (1.6, sg*2.0, z), 1.1, .5, (0, sg, 0), CO, .15)
    def bloc_(z0, z1, hx, hy, ch, cle=True):   # une piece d'or, sa frise sur les cotes
        b.nappe([cadre_(0, a, c, ch)[:, (0, 2, 1)]*(1, 1, 0)+(0, 0, z) for a, c, z in ((hx-.4, hy-.4, z0), (hx, hy, z0+.35), (hx, hy, z1-.35), (hx-.4, hy-.4, z1))], OV, bas=OV, haut=OV)
    bloc_(-13.4, -9.3, 2.4, 2.8, .7); [b.face([(sg*2.45, -2.0, -11.4-sg*1.4), (sg*2.45, -2.0, -11.4+sg*-1.4*-1), (sg*2.45, 2.0, -11.4+sg*1.4), (sg*2.45, 2.0, -11.4-sg*1.4)][::1], "sc_bande", uv=[(0, .28), (.25, .28), (.25, 0), (0, 0)]) for sg in ()]
    [b.motif(["#####", "#...#", "#.#.#", "#.###"], (sg*2.4, 1.5, -11.4+sg*1.25), (0, 0, -sg), (0, 1, 0), (.5, .75), .3, "sc_ebene") for sg in (1, -1)]
    bloc_(6.4, 7.6, 3.4, 4.4, 1.2); bloc_(7.4, 9.6, 5.4, 7.0, 2.4); bloc_(9.4, 10.6, 3.2, 4.2, 1.0)
    for sg, z in ((1, 9.62), (-1, 7.38)): [b.motif(CLE, (q*3.0-1.4*sg, 6.3 if h > 0 else -4.0, z), (sg, 0, 0), (0, 1, 0), (.36, .34), .3, "sc_ebene") for q in (-1, 0, 1) for h in (1, -1) if q == 0] ; [b.motif(CLE, (q*4.0-1.2*sg, 1.4, z), (sg, 0, 0), (0, 1, 0), (.32, .4), .3, "sc_ebene") for q in (-1, 1)]
    bloc_(10.4, 14.6, 1.7, 3.6, .7); b.motif(CLE, (1.7, 1.6, 14.0), (0, 0, -1), (0, 1, 0), (.42, .46), .25, "sc_ebene"); b.motif(CLE, (-1.7, 1.6, 11.0), (0, 0, 1), (0, 1, 0), (.42, .46), .25, "sc_ebene")
    # la lame : le dos d'ivoire et d'or, puis le plat, noir en haut, que le feu du fil gagne peu a peu ; des signes d'or pres de la garde
    Z, dos, mi, fil, k = lame_(); b.nappe([[(-a*.55, d+.25, z), (a*.55, d+.25, z), (a*1.15, m+.05, z), (-a*1.15, m+.05, z)] for z, d, m, a in zip(Z, dos, mi, k)], lambda i, j: OV if (i % 3 == 2 and i < 13) else OSS, bas=OV, haut=OSS); d0 = len(b.q)
    for i in range(len(Z)-1):
        u0 = (Z[i]-14) % 8/8; u1 = u0+(Z[i+1]-Z[i])/8; v0, v1 = (np.interp(z, (14, 20, 44), (.34, .50, 1.)) for z in (Z[i], Z[i+1]))
        for sg in (1, -1): q = [(sg*k[i], mi[i]+.2, Z[i]), (sg*k[i]*.08, fil[i], Z[i]), (sg*k[i+1]*.08, fil[i+1], Z[i+1]), (sg*k[i+1], mi[i+1]+.2, Z[i+1])]; w = [(u0, 0), (u0, v0), (u1, v1), (u1, 0)]; q, w = (q, w) if sg > 0 else (q[::-1], w[::-1]); n = np.cross(np.subtract(q[2], q[0]), np.subtract(q[3], q[1])); q, w = (q, w) if n[0]*sg > 0 else (q[::-1], w[::-1]); b.face(q, "sc_flamme", uv=w, fl=LUEUR)
    RUN = [["###", "#..", "#.#", "###"], ["#.#", "###", "..#", "###"], ["###", "#.#", "#..", "##."], [".##", "##.", "#..", "###"]]
    for i in range(6):
        z = 16.5+4.1*i; t = .16; y = np.interp(z+1, Z, mi)*(1-t)+np.interp(z+1, Z, fil)*t+.1; a = np.interp(z, Z, k)*(1-t*1.35); b.motif(RUN[i % 4], (a*.86, y, z+2.2), (0, 0, -1), (0, 1, 0), (.62, .40), .36, OV); b.motif(RUN[i % 4], (-a*.86, y, z), (0, 0, 1), (0, 1, 0), (.62, .40), .36, OV)
def lame_():
    """Le profil de la lame, tous les quatre pas : z, le dos, le bas du dos, le fil, la demi-epaisseur ; elle s'elargit puis s'affine en pointe."""
    Z = np.r_[np.arange(14, 67, 4.), 70, 74, 78, 80]; h = np.interp(Z, (14, 40, 60, 66, 70, 74, 78, 80), (2.9, 3.2, 3.5, 3.45, 2.9, 2.0, .8, .1)); dos = SAB(Z)+np.interp(Z, (14, 60, 80), (2.9, 3.1, 3.2)); return Z, dos, dos-h*.42, dos-2*h, np.interp(Z, (14, 66, 80), (1.0, .8, .12))
@os_("aura", "sabre", 0, 0, 0)
def aura(b):
    """La lueur du fil : des flammes de pure lumiere, au ras de la lame et au-dela du tranchant."""
    Z, dos, mi, fil, k = lame_(); L = np.interp(Z, (14, 24, 44, 66, 80), (.2, 1.6, 4.6, 5.0, 2.6)); fl = LUEUR | HALO
    for i in range(len(Z)-1):
        u0 = (Z[i]-14) % 8/8; u1 = u0+(Z[i+1]-Z[i])/8
        for x, biais, l, dy in ((0, 0, 1., .9), (0, .34, .8, .7), (0, -.34, .8, .7)):   # dehors, trois nappes en eventail
            q = [(x, fil[i]+dy, Z[i]), (x, fil[i+1]+dy, Z[i+1]), (x+biais*L[i+1], fil[i+1]-L[i+1]*l, Z[i+1]-1.2), (x+biais*L[i], fil[i]-L[i]*l, Z[i]-1.2)]; w = [(u0, 1), (u1, 1), (u1, 0), (u0, 0)]; b.face(q, "sc_halo", uv=w, fl=fl); b.face(q[::-1], "sc_halo", uv=w[::-1], fl=fl)
        for sg in (1, -1): q = [(sg*(k[i]*.1+.12), fil[i], Z[i]), (sg*(k[i+1]*.1+.12), fil[i+1], Z[i+1]), (sg*(k[i+1]+.22), mi[i+1]+.6, Z[i+1]), (sg*(k[i]+.22), mi[i]+.6, Z[i])]; f_ = np.interp(Z[i], (14, 44), (.45, 0)); w = [(u0, 1-f_), (u1, 1-f_), (u1, 0), (u0, 0)]; n = np.cross(np.subtract(q[2], q[0]), np.subtract(q[3], q[1])); q, w = (q, w) if n[0]*sg > 0 else (q[::-1], w[::-1]); b.face(q, "sc_halo", uv=w, fl=fl)
@os_("gland", "sabre", 0, -1.6, -12.2)
def gland(b): corde(b, [(0, 0, 0), (.3, -5, .2), (0, -11, 0)], .55, 1.0); b.boite((-1.0, -12.4, -1.0), (1.0, -10.6, 1.0), CO, bis=.4); gland_(b, (0, -12, 0), 6.6, 1.5)
# ------------------------------------------------------------------ les jambes
def cuisse_(b, sg): pave(b, [(2, 5.0, 5.2), (-6, 5.2, 5.6), (-14, 4.6, 5.0), (-20, 4.2, 4.6)], NO, 1.4)
@os_("cuisse_d", "bassin", -6.2, -3, 0)
def cuisse_d(b): cuisse_(b, -1)
@os_("cuisse_g", "bassin", 6.2, -3, 0)
def cuisse_g(b): cuisse_(b, 1)
def tibia_(b, sg):
    pave(b, [(2.6, 4.4, 4.8), (-3.5, 4.9, 5.2), (-10, 4.5, 4.9, 0, -.3), (-17.5, 3.8, 4.4, 0, -.2)], NO, 1.5); bande(b, -2.8, 2.8, 5.2, 5.6, 1.7, hx1=5.7, hz1=6.1); bande(b, -17.6, -14.9, 4.3, 4.9, 1.4)
    b.latte((0, -2.4, 5.6), (0, -15.4, 5.1), 1.9, 1.1, (0, 0, 1), OV, .3); b.latte((0, -2.4, -5.6), (0, -15.4, -5.1), 1.5, .8, (0, 0, -1), OV, .2); [b.latte((s_*5.0, -2.6, .5), (s_*4.3, -15.2, .3), 1.5, .8, (s_, 0, 0), OV, .2) for s_ in (-1, 1)]; [b.motif(["##.", ".##", "..#"], (s_*2.6-.6, -11.6, 5.0), (1, 0, 0), (0, 1, 0), .5, .3, OV) for s_ in (-1, 1)]
    # le pied : des blocs de pierre, la semelle, trois orteils
    pave(b, [(-20.4, 4.4, 4.8, 0, -.4), (-17.2, 3.9, 4.3, 0, -.2)], GR, 1.2); b.boite((-5.6, -25.2, -6.4), (5.6, -22.6, 11.4), NO, bis=.6); b.boite((-5.2, -22.7, -6.0), (5.2, -20.2, 4.0), GR, bis=.6); b.boite((-4.6, -20.6, -2.0), (4.6, -18.6, 5.6), GR, rot(ax=16), None, .6)
    for i, x in enumerate((-3.45, 0, 3.45)): b.boite((x-1.68, -22.8, 3.6), (x+1.68, -20.4+.3*(i == 1), 8.2), GR, rot(ax=6), None, .5); b.boite((x-1.68, -23.2, 7.6), (x+1.68, -21.4, 11.2+.5*(i == 1)), GR, rot(ax=8), None, .5)
@os_("tibia_d", "cuisse_d", 0, -20, 0)
def tibia_d(b): tibia_(b, -1)
@os_("tibia_g", "cuisse_g", 0, -20, 0)
def tibia_g(b): tibia_(b, 1)
# ------------------------------------------------------------------ les poses (degres : x, y, z), pour les apercus et pour le jeu (GardienPoses)
DEBOUT = dict(torse=(1, 0, 0), tete=(3, 0, 0), bras_d=(-6, 0, -10), avant_d=(-16, 0, 0), sabre=(34, 0, 0), bras_g=(2, 0, 6), avant_g=(-10, 0, 0), cuisse_d=(-2, 8, -5), cuisse_g=(-2, -8, 5), tibia_d=(4, 0, 0), tibia_g=(4, 0, 0))
GARDE = {**DEBOUT, "torse": (6, -14, 0), "tete": (0, 14, 0), "bras_d": (-34, 8, -14), "avant_d": (-50, 0, 0), "sabre": (50, 0, 0), "bras_g": (-14, 0, 12), "avant_g": (-34, -10, 0), "cuisse_d": (12, 8, -7), "cuisse_g": (-26, -8, 6), "tibia_d": (16, 0, 0), "tibia_g": (26, 0, 0)}
g_ = lambda **k: {**GARDE, **k}
GENOU = dict(cuisse_d=(4, 8, -5), cuisse_g=(-92, -8, 3), tibia_d=(101, 0, 0), tibia_g=(92, 0, 0), _y=-20.0, cape_a=(-4, 0, 0), cape_b=(17, 0, 0), cape_c=(-10, 0, 0), cape_d=(20, 0, 0))   # un genou a terre, la cape etalee derriere
POSES = {
    "debout": DEBOUT, "garde": GARDE,
    "endormi": {**GENOU, "torse": (16, 0, 0), "tete": (30, 0, 0), "bras_d": (-64, 26, 0), "avant_d": (-26, 0, 0), "sabre": (164, 0, 0), "bras_g": (-22, -20, 8), "avant_g": (-52, -10, 0)},
    "leve_tete": {**GENOU, "torse": (10, 0, 0), "tete": (-8, 0, 0), "bras_d": (-60, 26, 0), "avant_d": (-28, 0, 0), "sabre": (168, 0, 0), "bras_g": (-20, -20, 8), "avant_g": (-52, -10, 0)},
    "pousse": dict(torse=(24, 0, 0), tete=(-12, 0, 0), bras_d=(-56, 22, -4), avant_d=(-20, 0, 0), sabre=(142, 0, 0), bras_g=(-10, -10, 24), avant_g=(-40, -10, 0), cuisse_d=(-16, 8, -5), cuisse_g=(-70, -8, 5), tibia_d=(62, 0, 0), tibia_g=(66, 0, 0), _y=-10.5, cape_b=(12, 0, 0)),
    "rugit": dict(torse=(-14, 0, 0), tete=(-20, 0, 0), bras_d=(-34, 0, -62), avant_d=(-36, 0, 0), sabre=(40, 0, 0), bras_g=(-26, 0, 58), avant_g=(-46, 0, 0), cuisse_d=(-10, 12, -10), cuisse_g=(-10, -12, 10), tibia_d=(14, 0, 0), tibia_g=(14, 0, 0)),
    "arme": g_(torse=(-6, -34, 0), tete=(4, 32, 0), bras_d=(-158, 0, -22), avant_d=(-46, 0, 0), sabre=(6, 0, 0), bras_g=(-54, 0, 10), avant_g=(-40, -20, 0), cuisse_d=(18, 10, -8), cuisse_g=(-30, -8, 6), tibia_d=(20, 0, 0)),
    "pique": g_(torse=(26, 36, 0), tete=(-12, -30, 0), bras_d=(-62, 26, 4), avant_d=(-12, 0, 0), sabre=(76, 0, 0), bras_g=(14, 0, 28), avant_g=(-30, 0, 0), cuisse_d=(-4, 6, -6), cuisse_g=(-50, -8, 6), tibia_d=(30, 0, 0), tibia_g=(48, 0, 0)),
    "arme2": g_(torse=(8, 48, 0), tete=(0, -40, 0), bras_d=(-84, 62, 0), avant_d=(-66, 0, 0), sabre=(70, 0, 0), bras_g=(16, 0, 34), cuisse_d=(-26, 6, -6), cuisse_g=(4, -8, 6), tibia_d=(28, 0, 0), tibia_g=(18, 0, 0)),
    "pique2": g_(torse=(14, -40, 0), tete=(-4, 36, 0), bras_d=(-94, -24, -6), avant_d=(-8, 0, 0), sabre=(84, 0, 0), bras_g=(-30, 0, 30), avant_g=(-40, 0, 0), cuisse_d=(-48, 6, -6), cuisse_g=(18, -8, 6), tibia_d=(46, 0, 0), tibia_g=(24, 0, 0)),
    "large": g_(torse=(6, -78, 0), tete=(0, 56, 0), bras_d=(-86, -58, -4), avant_d=(-24, 0, 0), sabre=(88, 0, 0), bras_g=(-60, 20, 0), avant_g=(-70, 0, 0), cuisse_d=(6, -14, -8), cuisse_g=(-26, -30, 8)),
    "balaye": g_(torse=(14, 84, 0), tete=(0, -52, 0), bras_d=(-86, 34, 4), avant_d=(-6, 0, 0), sabre=(88, 0, 0), bras_g=(30, 0, 44), avant_g=(-30, 0, 0), cuisse_d=(-34, 22, -8), cuisse_g=(10, 12, 10), tibia_d=(34, 0, 0), tibia_g=(22, 0, 0)),
    "brandit": g_(torse=(-20, 0, 0), tete=(8, 0, 0), bras_d=(-170, 6, 6), avant_d=(-28, 0, 0), sabre=(4, 0, 0), bras_g=(-164, -6, -8), avant_g=(-40, 0, 0), cuisse_d=(-20, 6, -6), cuisse_g=(-34, -8, 6), tibia_d=(44, 0, 0), tibia_g=(50, 0, 0), _y=6.0, cape_c=(-20, 0, 0), cape_d=(10, 0, 0)),
    "fracasse": g_(torse=(46, 0, 0), tete=(-22, 0, 0), bras_d=(-84, 14, 6), avant_d=(-14, 0, 0), sabre=(89, 0, 0), bras_g=(-80, -16, -6), avant_g=(-30, 0, 0), cuisse_d=(-62, 8, -8), cuisse_g=(-84, -8, 8), tibia_d=(80, 0, 0), tibia_g=(84, 0, 0), _y=-15.0, cape_c=(-24, 0, 0), cape_d=(20, 0, 0), cape_a=(-4, 0, 0), cape_b=(-10, 0, 0)),
    "fonce": g_(torse=(32, 0, 0), tete=(-20, 0, 0), bras_d=(26, 0, -16), avant_d=(-92, 0, 0), sabre=(48, 0, 0), bras_g=(-70, -20, 4), avant_g=(-50, -20, 0), cape_a=(20, 0, 0), cape_b=(26, 0, 0), cape_c=(6, 0, 0), cape_d=(30, 0, 0)),
    "ploie": {**GENOU, "cape_a": (-14, 0, 0), "cape_b": (6, 0, 0), "torse": (36, 0, 6), "tete": (36, 0, 8), "bras_d": (-74, 22, 0), "avant_d": (-8, 0, 0), "sabre": (132, 0, 0), "bras_g": (-20, -10, 14), "avant_g": (-20, -10, 0)}}
# les gestes : (tick, pose) ; le jeu passe de l'une a l'autre
ANIMS = {"reveil": [(0, "endormi"), (14, "leve_tete"), (22, "leve_tete"), (40, "pousse"), (54, "debout"), (62, "rugit"), (80, "rugit"), (90, "garde")],
    "estoc": [(0, "garde"), (8, "arme"), (11, "pique"), (16, "pique"), (22, "arme2"), (25, "pique2"), (30, "pique2"), (38, "large"), (43, "balaye"), (50, "balaye"), (60, "garde")],
    "fracas": [(0, "garde"), (14, "brandit"), (18, "brandit"), (22, "fracasse"), (36, "fracasse"), (48, "garde")],
    "charge": [(0, "garde"), (10, "fonce")], "mort": [(0, "garde"), (16, "ploie"), (30, "ploie")]}
def suite(p):
    """Ce qui suit le corps : les plaques de la jupe derriere les cuisses, la cape quand le dos se penche (client/GardienRenderer y ajoute la marche et le vent)."""
    q = dict(p); tx = p.get("torse", (0, 0, 0))[0]
    for c in "dg": x, _, z = p.get("cuisse_"+c, (0, 0, 0)); q.setdefault("jupe_"+c, (round(x*(.60 if x < 0 else .22), 1), 0, round(z*.5, 1)))
    q.setdefault("cape_a", (round(4+(-tx*.9 if tx < 0 else -tx*.10), 1), 0, 0)); q.setdefault("cape_b", (round(3-tx*.12, 1), 0, 0)); x, y, z = p.get("bras_g", (0, 0, 0)); q.setdefault("cape_c", (round(min(4, 4+(x+4)*.8), 1), round(y*.6, 1), round(max(0, z-8)*.8, 1))); q.setdefault("cape_d", (round(max(0, -x-10)*.45+2, 1), 0, 0)); return q
def matrices(p, y0=48.):
    """Les reperes de chaque os dans le monde, pour une pose."""
    R = {}; p = suite(p)
    for n, (par, o, _) in OS.items():
        A = rot(*p.get(n, (0, 0, 0))); o = np.array(o, float)
        if par is None: R[n] = (A, o+(0, p.get("_y", 0), 0))
        else: P, t = R[par]; R[n] = (np.eye(3) if n == "gland" else P@A, P@o+t)
    return R
FICHIER_G = os.path.dirname(os.path.abspath(__file__))+"/gardien.npz"
def cuire_tout():
    SC.FICHIER, D = FICHIER_G, {"_icones": {}}
    for n in OS: D["gardien_"+n] = cuire("gardien_"+n, 40, 7.); print(n, len(D["gardien_"+n]), "facettes")
    ranger(D); return D
def charger():
    f = SC.FICHIER; SC.FICHIER = FICHIER_G; D = lire(); SC.FICHIER = f; return D
def ecrire(dossier):
    """maillages/gardien_*.bin (le format des sculptures, centre sur l'articulation, le devant vers z +) et gardien.json : les os, leurs parents, leurs images."""
    from formes import Forme; D = charger(); L = []; sol = {}
    for n, q in POSES.items(): h = bas(D, n); sol[n] = {**suite(q), "_y": round(q.get("_y", 0)-(min(h["tibia_d"], h["tibia_g"]) if n != "brandit" else 0), 2)}   # les pieds au sol
    for n, (par, o, _) in OS.items():
        f = Forme(); f.q = [((p-(.5, 0, .5))*(-1, 1, -1), uv, t, np.clip(c/(.24+.76*ombre(nn)), 0, 1), np.broadcast_to(nn, (4, 3))*(-1, 1, -1), fl) for p, uv, t, c, nn, fl in D["gardien_"+n]]; open(f"{dossier}/gardien_{n}.bin", "wb").write(f.octets()); L.append(dict(nom=n, parent=par or "", o=[v/16 for v in o], images=list(f.textures())))
    # l'objet : le meme trident, la lame debout, 2,2 blocs de haut
    f = Forme(); T = np.array(((1, 0, 0), (0, 0, 1), (0, -1, 0)), float); f.q = [(((p-(.5, 0, .5))*(-1, 1, -1))@T.T*.38+(.5, .28, .5), uv, t, np.clip(c/(.24+.76*ombre(nn)), 0, 1), np.broadcast_to((0., 1., 0.) if fl & LUEUR else T@(nn*(-1, 1, -1)), (4, 3)), fl) for p, uv, t, c, nn, fl in D["gardien_sabre"]]; open(f"{dossier}/trident_gardien.bin", "wb").write(f.octets())
    if os.path.exists('/tmp/ile/vege.so'):   # son icone : la tete du trident, en travers de la case
        import sys as _s; _s.path[:0] = ['tools/ile0']; from voir import vue; from PIL import Image
        c_, s_ = np.cos(np.pi/4), np.sin(np.pi/4); R_ = np.array(((c_, s_, 0), (-s_, c_, 0), (0, 0, 1)))@np.array(((0, 0, -1), (0, 1, 0), (1, 0, 0))); Q = [(((p-(.5, .5, .5)))@R_.T+(.5, 0, .5), uv, t, np.clip(c*1.25, 0, 1), n[0]@R_.T, fl) for p, uv, t, c, n, fl in f.q if p[:, 1].mean() > -.1]; a = vue('t', 180, 0, W=32, z=.74, alpha=True, D={'t': Q}); Image.fromarray(a).save('src/main/resources/assets/onepiecemod/textures/item/trident_gardien.png')
    json.dump(dict(os=L, poses=sol, gestes=ANIMS), open(f"{dossier}/gardien.json", "w"), separators=(",", ":")); return sum(len(D["gardien_"+n]) for n in OS)
def assemble(D, pose, eveille=True):
    """Le gardien entier dans une pose, en facettes pour voir.vue."""
    R = matrices(POSES[pose] if isinstance(pose, str) else pose); F = []
    for n in OS:
        if n == "aura" or n == "yeux" and not eveille: continue
        A, t = R[n]; K = np.diag((-1, 1, -1)); A_m = K@A@K; tm = K@t/16
        for p, uv, tx, c, nn, fl in D["gardien_"+n]: F.append(((p-(.5, 0, .5))@A_m.T+tm+(.5, 0, .5), uv, tx, c, A_m@nn, fl))
    return F
def bas(D, pose):
    """Le point le plus bas de chaque os, pour poser les pieds et la hampe sur le sol."""
    R = matrices(POSES[pose] if isinstance(pose, str) else pose); K = np.array((-1, 1, -1)); return {n: round(float(min(((np.concatenate([q[0] for q in D["gardien_"+n]])-(.5, 0, .5))*K*16@R[n][0].T+R[n][1])[:, 1])), 1) for n in OS if n in ("sabre", "tibia_d", "tibia_g", "cape_b", "avant_g")}
if __name__ == "__main__":
    D = cuire_tout()
