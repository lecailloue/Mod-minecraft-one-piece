"""Les arbres d'Elyshimasi, dessines un par un : troncs qui se tordent, branches qui se divisent, feuillages en nuages irreguliers.
Chaque forme est une fonction ; FORMES en tire plusieurs exemplaires. Rien n'est symetrique."""
import numpy as np
from moteur import pid
from relief import noise
R = np.random.default_rng(1191); U_ = R.uniform; FE = lambda n: f"o:feuilles_{n}[persistent=true]"
CE, CB, BC = "o:feuilles_cerisier_rose[persistent=true]", "o:feuilles_cerisier_bouquet[persistent=true]", "cherry_wood[axis=y]"
class Arbre:
    def __init__(s): s.d = {}; s.g = float(U_(0, 999))
    def bloc(s, x, y, z, n, sur=False):
        k = (int(round(x)), int(round(y)), int(round(z)))
        if sur or k not in s.d: s.d[k] = pid(n)
    def bois(s, pts, r0, r1, n):
        """Un membre courbe passant par pts, de l'epaisseur r0 a r1."""
        pts = np.array(pts, float); q = np.linspace(0, len(pts)-1, max(2, int(np.abs(np.diff(pts, axis=0)).sum()*1.5))); c = np.stack([np.interp(q, range(len(pts)), pts[:, i]) for i in range(3)], 1)
        if len(pts) > 2: c[1:-1] = (c[:-2]+2*c[1:-1]+c[2:])/4
        for i, p in enumerate(c):
            r = r0+(r1-r0)*i/(len(c)-1); e = int(np.ceil(r))
            for a in range(-e, e+1):
                for b in range(-e, e+1):
                    for d in range(-e, e+1):
                        if a*a+b*b+d*d <= r*r*(1+.25*np.sin(a*2.1+b*1.7+d*2.6+i*.7))+.12: s.bloc(p[0]+a, p[1]+b, p[2]+d, n, True)
        return c[-1]
    def membre(s, p, a, L, montee, r, n, mou=.5):
        """Une branche qui part de p dans la direction a, ondule et rend son bout."""
        pts = [np.array(p, float)]; k = max(2, int(L/2))
        for i in range(k): a += U_(-mou, mou); st = L/k; pts.append(pts[-1]+(np.cos(a)*st, montee*st*(1.25-.7*i/k)+U_(-.3, .3), np.sin(a)*st))
        s.bois(pts, r, .3, n); return pts[-1], a
    def nuage(s, c, rx, ry, n, n2=None, pend=0., plat=.35, trou=.10):
        """Un feuillage : une grappe de boules decalees, bombee dessus, creusee dessous, qui retombe par endroits."""
        c = np.array(c, float); B = [(c, rx*.72, ry*.8)]+[(c+(np.cos(a)*rx*U_(.4, .72), U_(-.35, .4)*ry, np.sin(a)*rx*U_(.4, .72)), rx*U_(.36, .56), ry*U_(.45, .75)) for a in U_(0, 6.28)+np.arange(int(3+rx))*6.28/int(3+rx)+U_(-.4, .4, int(3+rx))]
        for q, a, b in B:
            a = max(a, 1.1); b = max(b, .9); e, f = int(np.ceil(a))+1, int(np.ceil(b))+1
            for x in range(-e, e+1):
                for y in range(-f, f+1):
                    if y < -plat*b-.4: continue
                    for z in range(-e, e+1):
                        d = (x*x+z*z)/a/a+(y/b)**2; d += .30*(R.random()-.5)+.22*np.sin((q[0]+x)*1.3+s.g)*np.sin((q[2]+z)*1.1+q[1]+y)
                        if d < 1 and (d < .5 or R.random() > trou): s.bloc(q[0]+x, q[1]+y, q[2]+z, n2 if n2 and d > .45 and R.random() < .22 else n)
        for _ in range(int(pend*rx*6)):
            a, k = U_(0, 6.28), rx*np.sqrt(U_(.15, 1.05)); x, z = c[0]+np.cos(a)*k, c[2]+np.sin(a)*k; y0 = c[1]-ry*.4; [s.bloc(x, y0-j, z, n) for j in range(int(U_(1, 2+3*pend)))]
    def racines(s, n, L, r, bois):
        for a in U_(0, 1)+np.arange(n)*6.28/n+U_(-.35, .35, n): l = L*U_(.6, 1.15); s.bois([(0, 1.6, 0), (np.cos(a)*l*.45, .6, np.sin(a)*l*.45), (np.cos(a+.25)*l*.8, -.3, np.sin(a+.25)*l*.8), (np.cos(a+.3)*l, -1.6, np.sin(a+.3)*l)], r, .35, bois)
    def fini(s): k = np.array(list(s.d)); s.p, s.v = k, np.array(list(s.d.values()), np.uint16); s.r = int(np.abs(k[:, [0, 2]]).max()); s.d = None; return s
def tordu(h, d, n=5, a=None):
    """Un tronc : la suite de ses points, qui penche de d en se tordant."""
    a = U_(0, 6.28) if a is None else a; return [(np.cos(a+.9*np.sin(i*1.7))*d*(i/n)**1.2+U_(-.5, .5)*(i > 0), h*i/n, np.sin(a+.9*np.sin(i*1.7))*d*(i/n)**1.2+U_(-.5, .5)*(i > 0)) for i in range(n+1)]
# ---------------------------------------------------------------- les cerisiers : dix formes
def houppe(t, p, n, L, m, r, q, pend=.3, a0=None, ry=.55):
    """n branches autour de p, chacune avec son nuage et souvent une fourche."""
    a0 = U_(0, 6.28) if a0 is None else a0
    for i in range(n):
        a = a0+6.28*i/n+U_(-.5, .5); e, a = t.membre(p, a, L*U_(.65, 1.2), m*U_(.5, 1.4), r, BC); k = q*U_(.75, 1.2); t.nuage(e+(0, .6, 0), k, k*ry, CE, CB, pend)
        if R.random() < .6: f, _ = t.membre(e, a+U_(.6, 1.2)*(1 if R.random() < .5 else -1), L*.5, m*.7, .3, BC); t.nuage(f+(0, .4, 0), k*.72, k*.45, CE, CB, pend)
def c_jeune(): t = Arbre(); h = U_(3, 4.5); p = t.bois(tordu(h, U_(.4, 1.4), 3), .45, .35, BC); t.nuage(p+(0, .8, 0), U_(2.2, 2.9), 1.9, CE, CB, .2); e, _ = t.membre(p-(0, 1, 0), U_(0, 6.28), 2.4, .5, .3, BC); t.nuage(e, 1.7, 1.2, CE, CB, .2); return t.fini()
def c_boule(): t = Arbre(); h = U_(4, 5.5); p = t.bois(tordu(h, U_(.8, 2)), .8, .5, BC); t.racines(4, 2, .4, BC); houppe(t, p, 4, 3.2, .55, .4, 2.7); t.nuage(p+(0, 3, 0), 3, 1.9, CE, CB); return t.fini()
def c_parasol(): t = Arbre(); h = U_(6, 8); p = t.bois(tordu(h, U_(1.5, 3)), 1., .6, BC); t.racines(5, 2.6, .5, BC); houppe(t, p, 6, 5.2, .28, .5, 3., .5, ry=.42); t.nuage(p+(0, 2.4, 0), 4, 1.7, CE, CB); return t.fini()
def c_penche(): t = Arbre(); a = U_(0, 6.28); h = U_(5, 7); p = t.bois(tordu(h, U_(4.5, 6.5), 6, a), 1.1, .6, BC); t.racines(5, 3, .5, BC); houppe(t, p, 3, 3.6, .4, .45, 3., .5, a-1); e, _ = t.membre((np.cos(a)*1.2, h*.45, np.sin(a)*1.2), a+2.6, 3.6, .55, .4, BC); t.nuage(e, 2.5, 1.6, CE, CB, .4); return t.fini()
def c_double():
    t = Arbre(); a = U_(0, 6.28); t.racines(5, 2.6, .5, BC)
    for k, d in ((0, 1.), (1, .78)): p = t.bois(tordu(U_(5.5, 7.5)*d, 3.4, 5, a+3.1*k), .9, .5, BC); houppe(t, p, 3, 3.2, .45, .4, 2.8*d, .4)
    return t.fini()
def c_etage():
    t = Arbre(); h = U_(9, 12); pts = tordu(h, U_(1.5, 3), 6); p = t.bois(pts, 1.1, .4, BC); t.racines(5, 3, .5, BC)
    for i in (2, 3, 4, 5): e, _ = t.membre(pts[i], i*2.3+U_(-.5, .5), U_(3.4, 5.4)*(1.15-.1*i), .28, .45, BC); k = U_(2.2, 3.2); t.nuage(e+(0, .5, 0), k, k*.48, CE, CB, .5)
    t.nuage(p+(0, .6, 0), 3.2, 2.2, CE, CB, .3); return t.fini()
def c_pleureur():
    t = Arbre(); h = U_(7, 9); p = t.bois(tordu(h, 1.8), 1.2, .6, BC); t.racines(6, 3, .5, BC); t.nuage(p+(0, 1, 0), 3.6, 2., CE, CB)
    for i in range(9):
        a = 6.28*i/9+U_(-.3, .3); L = U_(3.4, 5.6); e = p+(np.cos(a)*L, U_(-.6, 1.6), np.sin(a)*L); t.bois([p, (p+e)/2+(0, 1.4, 0), e], .4, .3, BC); t.nuage(e, 1.7, 1., CE, CB)
        for _ in range(6): x, z = e[0]+U_(-1.7, 1.7), e[2]+U_(-1.7, 1.7); [t.bloc(x, e[1]-j, z, CE) for j in range(int(U_(2, h*.75)))]
    return t.fini()
def c_ancien():
    t = Arbre(); h = U_(8, 10); a = U_(0, 6.28); pts = tordu(h*.62, 2.4, 5, a); p = t.bois(pts, 2.5, 1.7, BC); t.bois([(1.2, 0, -1), (pts[2][0]+1.6, h*.25, pts[2][2]-.8), p], 1.3, 1., BC); t.racines(8, 6.5, .95, BC)
    for i in range(5):
        b = a+6.28*i/5+U_(-.4, .4); e, b = t.membre(p, b, U_(6, 9.5), U_(.2, .6), 1.15, BC, .45); k = U_(3.4, 4.6); t.nuage(e+(0, 1, 0), k, k*.52, CE, CB, .6)
        for s_ in (-1, 1): f, _ = t.membre(e-(np.cos(b)*2, 0, np.sin(b)*2), b+s_*U_(.6, 1.2), U_(3, 5), .5, .5, BC); k = U_(2.4, 3.4); t.nuage(f+(0, .6, 0), k, k*.55, CE, CB, .5)
    t.nuage(p+(0, 4.4, 0), 5, 2.8, CE, CB, .2); return t.fini()
def c_rampant():
    """Un vieil arbre couche dont une longue branche court presque au ras du sol."""
    t = Arbre(); a = U_(0, 6.28); p = t.bois(tordu(4.4, 3.4, 5, a), 1.9, 1.2, BC); t.racines(7, 5, .8, BC); e, b = t.membre(p, a, 9, .06, 1., BC, .35); t.nuage(e+(0, 1, 0), 3.8, 2., CE, CB, .6); f, _ = t.membre(p, a+2.5, 6, .6, .8, BC); t.nuage(f+(0, .8, 0), 4., 2.3, CE, CB, .5); m = (p+e)/2; g, _ = t.membre(m, a+1., 4, .7, .5, BC); t.nuage(g, 3., 1.8, CE, CB, .5); g, _ = t.membre(m, a-1.1, 4, .5, .5, BC); t.nuage(g, 2.8, 1.6, CE, CB, .5); g, _ = t.membre(p, a+1.2, 4.5, 1.1, .7, BC); t.nuage(g+(0, .6, 0), 3.6, 2.2, CE, CB, .3); return t.fini()
def c_vase():
    t = Arbre(); t.racines(4, 2.2, .45, BC); a = U_(0, 6.28); p = t.bois(tordu(2.6, .5, 2), .9, .8, BC)
    for i in range(4): e, b = t.membre(p, a+1.57*i+U_(-.3, .3), U_(3.6, 5.2), 1.15, .5, BC, .3); k = U_(2.4, 3.2); t.nuage(e, k, k*.62, CE, CB, .3)
    return t.fini()
# ---------------------------------------------------------------- oliviers, pins, cypres, erables
def olivier(g=1.):
    t = Arbre(); B_ = "o:tronc_olivier[axis=y]"; h = U_(3.2, 4.6)*g; a = U_(0, 6.28); w = .9*g
    for k in range(3): pts = [(np.cos(a+2.09*k+i*.75)*w*(1-.12*i), h*i/5, np.sin(a+2.09*k+i*.75)*w*(1-.12*i)) for i in range(6)]; p = t.bois(pts, .62*g, .45*g, B_)   # trois brins enroules
    t.racines(6, 2.9*g, .5*g, B_); p = np.array((0, h, 0)); n = int(U_(4, 6.9))
    for i in range(n): e, b = t.membre(p, a+6.28*i/n+U_(-.4, .4), U_(2.2, 4.2)*g, U_(.35, 1.), .45*g, B_, .7); k = U_(1.5, 2.5)*g**.7; t.nuage(e+(0, .5, 0), k, k*.75, FE("olivier"), None, .15, .5, .24)
    t.nuage(p+(U_(-1, 1), 2.6*g, U_(-1, 1)), 2.3*g**.7, 1.6*g**.7, FE("olivier"), None, .1, .5, .24); return t.fini()
def pin(h):
    """Un pin japonais : le tronc zigzague, chaque branche porte son plateau d'aiguilles bombe."""
    t = Arbre(); B_ = "o:tronc_pin[axis=y]"; a = U_(0, 6.28); n = max(3, int(h/2.6)); pts = [np.array((0., 0., 0.))]
    for i in range(n): a += U_(1.5, 3.4); d = U_(.7, 2.1)*(1.2-.6*i/n); pts.append(pts[-1]+(np.cos(a)*d, h/n*U_(.75, 1.25), np.sin(a)*d))
    t.bois(pts, .5+h*.055, .4, B_); t.racines(5, 1.8+h*.14, .45, B_)
    for i in range(1, n+1):
        q = 1-i/n
        for s_ in range(1 if i == n or R.random() < .35 else 2):
            if i == n: e = pts[-1]
            else: e, _ = t.membre(pts[i], a+i*2.4+s_*U_(2, 3.6), U_(1.8, 3.2)+h*.22*q, U_(-.05, .25), .42, B_, .35)
            k = U_(1.7, 2.5)+h*.10*q; x = U_(.8, 1.3); t.nuage(e+(0, .9, 0), k*x, U_(1.0, 1.5), FE("pin"), None, .12, .2, .07)
            if R.random() < .5: t.nuage(e+(U_(-k, k), .3, U_(-k, k)), k*.6, .9, FE("pin"), None, 0, .2, .07)
    return t.fini()
def cypres(h, w=1.7, double=False, casse=False):
    t = Arbre(); B_ = "o:tronc_pin[axis=y]"; t.racines(3, 1.4, .3, B_)
    for k in range(2 if double else 1):
        H_ = h*(1 if k == 0 else U_(.6, .8)); ox, oz = (0, 0) if k == 0 else (U_(1.4, 2.2), U_(-1.6, 1.6)); a, d = U_(0, 6.28), U_(0, h*.09); f = lambda y: (ox+np.cos(a)*d*(y/H_)**2, oz+np.sin(a)*d*(y/H_)**2)
        for y in range(0, int(H_)+1):
            x, z = f(y); q = y/H_; y < H_-2 and t.bloc(x, y, z, B_, True)
            if y < 2: continue
            r = w*(1-.35*k)*(np.sin(min(1, q*1.5+.18)*np.pi/2) if q < .45 else max(0, 1-((q-.45)/.56)**1.7)); r *= 1+.20*np.sin(y*1.9+t.g)+.12*np.sin(y*.8+t.g*2)
            if casse and .5 < q < .62: r *= .45
            for i in range(-4, 5):
                for j in range(-4, 5):
                    if np.hypot(i, j)*(1+.16*np.sin(np.arctan2(j, i)*3+y*.55+t.g)) <= r+.25*R.random()-.05: t.bloc(x+i, y, z+j, FE("cypres"))
    return t.fini()
def pin_couche(h): t = Arbre(); B_ = "o:tronc_pin[axis=y]"; a = U_(0, 6.28); p = t.bois([(0, 0, 0), (np.cos(a)*2, h*.25, np.sin(a)*2), (np.cos(a+.3)*5, h*.42, np.sin(a+.3)*5), (np.cos(a+.2)*8, h*.72, np.sin(a+.2)*8)], 1., .5, B_); t.racines(5, 3, .5, B_); t.nuage(p+(0, 1, 0), 3.4, 1.6, FE("pin"), None, .1, .2, .07); [t.nuage(t.membre((np.cos(a+.3)*l, h*.08*l, np.sin(a+.3)*l), a+s_, 3.2, .3, .4, B_)[0]+(0, .8, 0), 2.4, 1.2, FE("pin"), None, .1, .2, .07) for l, s_ in ((3.4, 1.4), (5, -1.3), (6.4, 1.1))]; return t.fini()
