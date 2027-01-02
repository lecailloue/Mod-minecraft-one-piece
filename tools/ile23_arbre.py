"""L'interieur de l'arbre colossal (tools/ile23/arbre.py) : le bois et la seve du vieil arbre, ses champignons d'ambre, les maisons du petit peuple, leurs affaires, le nid et son gland d'or (world/NidGland.java). Charge a la fin de ile23_vie.py."""
# ------------------------------------------------------------------ les matieres : les memes bois que sur le boss (tools/vege/ancetre.py)
def bois_anc(c, fentes=3, n=32, cases=1):
    def f(r):
        N = n*cases; l = np.repeat(np.repeat(r.random((1, N//2)), 2, 1), N, 0); l = .6*l+.4*np.roll(l, 1, 1); k = .74+.20*dou(r, 8, N)+.10*dou(r, 4, N)+.24*l; o = im2(c, k, N)
        for _ in range(fentes*cases*cases):
            x, y, h = int(r.integers(N)), int(r.integers(N)), int(r.integers(8, 22))
            for j in range(h): a = (x+int(round(1.3*np.sin(j*.45+x)))) % N; o[(y+j) % N, a, :3] *= .62; o[(y+j) % N, (a+1) % N, :3] *= 1.16
        return np.clip(o, 0, 255)
    return f
def seve_t(r): q = .6*dou(r, 8)+.4*dou(r, 4); o = im2((255, 176, 52), .84+.26*q); o[q > .66, :3] = (255, 226, 130); return np.clip(o, 0, 255)
def feuille_t(c, c2):
    def f(r): o = im2(c, .72+.34*dou(r, 4)+.16*r.random((32, 32))); m = r.random((32, 32)) < .16; o[m, :3] = np.array(c2)*(.9+.2*r.random((32, 32)))[m][:, None]; o[::8, :, :3] *= .84; return np.clip(o, 0, 255)
    return f
for n_, c_, k_ in (("bois_ancetre", (136, 82, 56), 3), ("bois_ancetre_clair", (168, 108, 75), 2), ("bois_ancetre_sombre", (92, 56, 41), 3)): add(n_, "texture", bois_anc(c_, k_), "", "")
add("seve_mat", "texture", seve_t, "", ""); add("feuille_rouge_mat", "texture", feuille_t((176, 34, 48), (214, 60, 50)), "", ""); add("feuille_dor_mat", "texture", feuille_t((224, 158, 44), (248, 200, 84)), "", ""); add("feuille_mousse_mat", "texture", feuille_t((112, 116, 48), (150, 148, 62)), "", ""); add("champi_ambre_mat", "texture", lueur_t((240, 142, 44), (255, 236, 160), .09), "", ""); add("pied_champi_ambre", "texture", lueur_t((226, 204, 166), (250, 236, 204), .05), "", ""); add("coque_gland", "texture", lambda r: im2((176, 112, 54), .86+.2*dou(r, 4)+.10*(X2 % 4 == 0)), "", "")
MAT.update(w1="@bois_ancetre", w2="@bois_ancetre_sombre", w3="@bois_ancetre_clair", sv="@seve_mat", f1="@feuille_rouge_mat", f2="@feuille_dor_mat", f3="@feuille_mousse_mat", c8="@champi_ambre_mat", p8="@pied_champi_ambre", cg="@coque_gland", g8="@or_vif"); BRILLE |= {"sv", "c8", "g8"}
# ------------------------------------------------------------------ de petits paves, droits ou tournes d'un quart de quart
class Paves:
    def __init__(s, graine=1): s.L, s.T, s.r = [], [], np.random.default_rng(graine)
    def b(s, m, x0, y0, z0, x1, y1, z1, ax="y", an=0., o=None):
        q = [round(float(v), 2) for v in (min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1))]; q = [min(32., max(-16., v)) for v in q]
        if min(q[i+3]-q[i] for i in range(3)) < .05: return s
        s.L.append(f"{m} "+" ".join(f"{v:g}" for v in q)); s.T.append((ax, float(an), tuple(round(min(32., max(-16., float(v))), 2) for v in (o or [(q[i]+q[i+3])/2 for i in range(3)])))); return s
    def c(s, m, x, y, z, w, h, d, ax="y", an=0., o=None): return s.b(m, x-w/2, y-h/2, z-d/2, x+w/2, y+h/2, z+d/2, ax, an, o)
    def spec(s, t): [s.b(q[0], *map(float, q[1:7])) for q in (l.split() for l in t.split(";") if l)]; return s
    def baton(s, a, b, w, m, w2=None):
        """Un baton de a vers b : le pave tourne qui s'en approche le plus."""
        a, b = np.array(a, float), np.array(b, float); d = b-a; L = np.linalg.norm(d); d /= max(L, 1e-6); best = None; c = (a+b)/2; w2 = w2 or w
        for ax in range(3):
            for an in (-45., -22.5, 0., 22.5, 45.):
                t = np.radians(an); R = np.eye(3); i, j = (ax+1) % 3, (ax+2) % 3; R[i, i] = R[j, j] = np.cos(t); R[i, j] = -np.sin(t); R[j, i] = np.sin(t)
                for e in range(3):
                    k = abs(R[:, e]@d)
                    if best is None or k > best[0]+1e-6: best = (k, "xyz"[ax], an, e)
        k, ax, an, e = best; h = [w/2, w2/2, w/2]; e != 1 or h.__setitem__(1, w/2); h[e] = L*max(k, .8)/2+w*.28
        for _ in range(4):
            if all(-16 <= c[i]-h[i] and c[i]+h[i] <= 32 for i in range(3)): break
            h = [min(h[i], c[i]+16, 32-c[i]) for i in range(3)]
        return s.b(m, *(c-h), *(c+h), ax, an, tuple(c))
    def racine(s, P, w0, w1, M=("w1", "w3", "w2"), seve=False):
        n = len(P)-1
        for i in range(n):
            w = w0+(w1-w0)*(i+.5)/n; s.baton(P[i], P[i+1], w, M[i % len(M)])
            if seve: a, b = np.array(P[i], float), np.array(P[i+1], float); s.baton(a+(0, w*.36, 0), b+(0, w*.36, 0), w*.42, "sv")
        return s
    def feuille(s, x, y, z, t, m="f1", ax=None, an=None): ax = ax or ("x", "z", "y")[int(s.r.integers(3))]; an = an if an is not None else float(s.r.choice((-45, -22.5, 22.5, 45))); return s.c(m, x, y, z, t, .7, t*.72, ax, an)
    def touffe(s, x, y, z, R, n, t=4.4, M=("f1", "f1", "f1", "f2")):
        for i in range(n): u = s.r.normal(size=3); u /= np.linalg.norm(u); u[1] = abs(u[1])*.9-.15; s.feuille(x+u[0]*R, y+u[1]*R*.75, z+u[2]*R, t*s.r.uniform(.8, 1.15), M[int(s.r.integers(len(M)))])
        return s
    def champi(s, x, z, h, r, m="c8", y=0., pied=1.1):
        e = r*.44; s.c("p8" if m == "c8" else "CB", x, y+h/2, z, pied*2, h, pied*2); [s.b(m, x-r*a, y+h+e*p, z-r*b, x+r*a, y+h+e*q, z+r*b) for a, b, p, q in ((1, .7, 0, 1), (.7, 1, 0, 1), (.9, .9, .03, .97), (.66, .66, 1, 1.7), (.34, .34, 1.7, 2.2))]
        if m != "c8": [s.c("CB", x+r*a, y+h+e*q, z+r*b, 1.3, .8, 1.3) for a, b, q in ((.5, .3, 1.6), (-.45, -.3, 1.6), (.1, -.5, 1.7), (-.8, .4, 1.), (.75, -.5, 1.))]
        return s
    def gland(s, x, y, z, k, or_=False, tete=True):
        """Un gland debout sur sa pointe : la coque, et son chapeau d'ecailles."""
        a, c = ("g8", "g8") if or_ else ("cg", "w2"); [s.c(a, x, y+h*k, z, w*k, t*k, d*k) for h, w, t, d in ((.7, 1.6, 1.4, 1.6), (2.0, 3.0, 1.6, 3.0), (4.2, 4.4, 3.6, 3.6), (4.2, 3.6, 3.6, 4.4))]; tete and [s.c(c if not or_ else "w3", x, y+h*k, z, w*k, t*k, d*k) for h, w, t, d in ((6.3, 5.2, 1.5, 4.4), (6.3, 4.4, 1.5, 5.2), (7.4, 3.8, 1.0, 3.8), (8.5, .9, 1.6, .9))]; return s
    def pose(s, n, fr, en, sound="wood", mur=False, bx=None, hard=.5, lum=0, tool="axe", **k): meuble(n, ";".join(s.L), fr, en, sound, mur, bx=bx, hard=hard, lum=lum, tool=tool); C[n].update(penche=s.T, **k); return s
porte_ = lambda s, x, y, z, w, h, m="w1": s.b("w2", x-w/2-1, y, z-.4, x+w/2+1, y+h*.8, z+.6).b("w2", x-w/2+.2, y+h*.8, z-.4, x+w/2-.2, y+h+.8, z+.6).b(m, x-w/2, y, z-.9, x+w/2, y+h*.78, z).b(m, x-w/2+1, y+h*.78, z-.9, x+w/2-1, y+h, z).b("w3", x-.25, y, z-1.1, x+.25, y+h, z-.2).b("g8", x+w*.26, y+h*.42, z-1.5, x+w*.26+.9, y+h*.42+.9, z-.8)
oeil_ = lambda s, x, y, z, r: s.b("w2", x-r-.7, y-r*.6, z-.5, x+r+.7, y+r*.6, z+.5).b("w2", x-r*.6, y-r-.7, z-.5, x+r*.6, y+r+.7, z+.5).b("sv", x-r, y-r*.55, z-.8, x+r, y+r*.55, z).b("sv", x-r*.55, y-r, z-.8, x+r*.55, y+r, z).b("w2", x-.3, y-r, z-1, x+.3, y+r, z-.2).b("w2", x-r, y-.3, z-1, x+r, y+.3, z-.2)
# ------------------------------------------------------------------ les sols : la terre pleine de racines, la seve qui court dedans, l'eau d'or du bassin
def sol_g(seve):
    def f(r, c=8):
        N = 32*c; k = .78+.22*dou(r, 16, N)+.16*dou(r, 4, N); o = im2((92, 62, 42) if not seve else (104, 64, 45), k, N); m = r.random((N, N)); o[m < .05, :3] *= .66; o[m > .965, :3] *= 1.3; yy, xx = np.mgrid[-9:10, -9:10]
        def trace(n, l0, l1, w0, w1, peint, vire=.055):
            for i in range(n):
                x, y, a, w = r.random()*N, r.random()*N, r.random()*6.283, r.uniform(w0, w1); l = int(r.uniform(l0, l1)); P = []
                for t in range(l): a += r.normal()*vire; x += np.cos(a); y += np.sin(a); P.append((x, y, w*(1-.55*t/l), t))
                for passe in (0, 1, 2):
                    for x_, y_, q, t in P:
                        fx, fy = x_-np.floor(x_), y_-np.floor(y_); d = np.hypot(xx-fx, yy-fy); peint(passe, d, q, (yy+int(np.floor(y_))) % N, (xx+int(np.floor(x_))) % N, yy, xx, t, i)
        def racine(passe, d, q, I_, J_, yy, xx, t, i):   # le trait sombre autour, puis le bois, rond, clair dessus
            if passe == 0: m = d <= q+1.; o[I_[m], J_[m], :3] = o[I_[m], J_[m], :3]*.6+np.array((26, 17, 13))
            elif passe == 1: m = d <= q; e = (yy*.8+xx*.3)/max(q, 1); cc = np.array(((136, 82, 56), (112, 68, 48), (158, 102, 72))[i % 3], float); o[I_[m], J_[m], :3] = cc*(1.02-.24*e+.10*np.sin(t*.5+d))[m][:, None]
        def veine(passe, d, q, I_, J_, yy, xx, t, i):   # la seve : un halo, un bord d'ambre, un coeur d'or
            if passe == 0: m = d <= q+3.2; g = np.clip(1-(d[m]-q)/3.2, 0, 1)[:, None]*.16; o[I_[m], J_[m], :3] = o[I_[m], J_[m], :3]*(1-g)+np.array((226, 132, 44))*g
            elif passe == 1: m = d <= q; o[I_[m], J_[m], :3] = (222, 132, 40)
            else: m = d <= q*.55; o[I_[m], J_[m], :3] = np.array((255, 214, 112))*(.96+.05*np.sin(t*.3))
        trace(34 if not seve else 30, 60, 190, 1.6, 4.6, racine)
        if seve: trace(15, 110, 250, 1.3, 2.6, veine, .09)
        return np.clip(o, 0, 255)
    return f
for n_, sv_, fr_, en_, l_ in (("sol_racines", False, "Terre pleine de racines", "Root-Woven Soil", 0), ("racine_seve", True, "Racines gonflées de sève", "Sap-Veined Roots", 9)):
    im_ = sol_g(sv_)(rng(n_)); add(n_+"_grand", "texture", (lambda q: lambda r: q)(im_), "", ""); add(n_, "plein", (lambda q: lambda r: q[:32, :32])(im_), fr_, en_, "rooted_dirt" if not sv_ else "wood", .8, light=l_, tool="shovel" if not sv_ else "axe", continu=8)
def coeur_g(r, L=256):   # le bois du dedans : clair, de longs plis doux, des fils d'ambre
    x = np.arange(L); y = np.arange(L)[:, None]; w = np.zeros((L, L))
    for k, a in ((1, 9.), (2, 5.), (4, 2.)): w += a*np.sin(2*np.pi*(k*y/L)+r.random()*6.28)*np.cos(2*np.pi*(int(r.integers(1, 3))*x/L)+r.random()*6.28)
    c = np.sort(r.choice(np.arange(0, L, 7), 17, replace=False)); u = (x[None, :]+w) % L; e = (u[..., None]-c+L/2) % L-L/2; q = np.argmin(np.abs(e), -1); s_ = np.take_along_axis(e, q[..., None], -1)[..., 0]; d = np.abs(s_)
    lon = np.repeat(r.random((L//16, L//2)), 16, 0).repeat(2, 1); k = .78+.26*np.clip(d/7., 0, 1)+.05*(s_ < 0); k = k*(.90+.20*lon)+.04*(r.random((L, L))-.5); k = np.where(d < 1.2, .58, np.where((d < 2.4) & (s_ < 0), k*1.1, k))
    for _ in range(46): a, b, h = int(r.integers(L)), int(r.integers(L)), int(r.integers(5, 16)); I_ = [(b+j) % L for j in range(h)]; k[I_, a] *= .76; k[I_, (a+1) % L] *= 1.1
    k = np.kron(k[::2, ::2], np.ones((2, 2))); o = im2((152, 100, 68), np.clip(k, .4, 1.3), L); m = (dou(r, 32, L)*.5+dou(r, 8, L)*.5); o[m > .74, :3] = o[m > .74, :3]*.72+np.array((120, 112, 46))*.30; f = np.isin(q, (3, 8, 13)) & (d >= 1.2) & (d < 2.6) & (s_ > 0) & (lon > .35); o[f, :3] = o[f, :3]*.35+np.array((236, 158, 62))*.65; return np.clip(o, 0, 255)
BC_ = coeur_g(rng("bois_coeur")); BCH_ = np.rot90(BC_).copy(); add("bois_coeur_grand", "texture", lambda r: BC_, "", ""); add("bois_coeur_couche_grand", "texture", lambda r: BCH_, "", "")
for suf, ax_, im_, fr_, en_ in (("", "y", BC_, "Bois de cœur", "Heartwood"), ("_x", "x", BCH_, "Bois de cœur couché (est-ouest)", "Lying Heartwood (East-West)"), ("_z", "z", BC_, "Bois de cœur couché (nord-sud)", "Lying Heartwood (North-South)")): add("bois_coeur"+suf, "plein", (lambda q: lambda r: q[:32, :32])(im_), fr_, en_, "wood", 2., tool="axe", ecorce=ax_, image="bois_coeur", relief=.5)
def seve_g(r):   # le meme, la seve remonte dans ses plis
    o = BC_.copy(); L = 256; yy = np.arange(L)
    for i in range(9):
        x0, p0, p1, w, a = i*28.4+r.uniform(-4, 4), r.random()*6.28, r.random()*6.28, r.uniform(1.6, 3.2), r.uniform(5, 10); xs = x0+a*np.sin(2*np.pi*yy/L*(1+i % 2)+p0)+2.4*np.sin(2*np.pi*yy/L*5+p1); on = (np.sin(2*np.pi*yy/L*(2+i % 3)+p1) > -.72)
        d = np.abs((np.arange(L)[None]-xs[:, None]+L/2) % L-L/2); g = np.clip(1-(d-w)/5, 0, 1)*.22; g = np.where(on[:, None], g, 0)[..., None]; o[..., :3] = o[..., :3]*(1-g)+np.array((236, 140, 46))*g; m = (d < w) & on[:, None]; o[m, :3] = (226, 136, 40); m = (d < w*.5) & on[:, None]; o[m, :3] = (255, 216, 116)
    return o
SV_ = seve_g(rng("bois_seve")); SVH_ = np.rot90(SV_).copy(); add("bois_seve_grand", "texture", lambda r: SV_, "", ""); add("bois_seve_couche_grand", "texture", lambda r: SVH_, "", ""); add("bois_seve", "plein", lambda r: SV_[:32, :32], "Bois gonflé de sève", "Sap-Filled Wood", "wood", 2., light=10, tool="axe", ecorce="y", image="bois_seve", relief=.5)
def lisse_g(r): o = BCH_.copy(); y = np.arange(256)[:, None] % 32; o[..., :3] *= np.where(y < 1, .80, np.where(y < 2, 1.06, 1.))[..., None]; return np.clip(o*np.array((1.04, 1.02, 1., 1.)), 0, 255)   # le meme, use par les pas
BL_ = lisse_g(None); add("bois_coeur_lisse_grand", "texture", lambda r: BL_, "", ""); add("bois_coeur_lisse", "plein", lambda r: BL_[:32, :32], "Bois de cœur usé par les pas", "Worn Heartwood", "wood", 2., tool="axe", continu=8)
def coule_(r, n=16, chute=False):
    """Seize images de seve qui coule ; elles se suivent sans accroc."""
    a, b = dou(r, 8), dou(r, 16); O_ = []
    if chute:   # des filets, longs, qui laissent voir entre eux
        col = np.convolve(np.tile(r.random(32), 3), (.25, .5, .25), "same")[32:64]; lon = np.repeat(r.random((4, 32)), 8, 0); lon = .5*lon+.25*np.roll(lon, 3, 0)+.25*np.roll(lon, -3, 0)
        for i in range(n): u = int(i/n*32); q = .62*col[None]+.38*np.roll(lon, u, 0); o = im2((240, 142, 30), .78+.40*q); o[q > .56, :3] = (255, 190, 66); o[q > .70, :3] = (255, 234, 150); o[..., 3] = np.where(q < .30, 0, np.where(q < .40, 150, 236)); O_.append(o)
        return np.clip(np.concatenate(O_), 0, 255)
    for i in range(n):
        u = i/n; q = .5*np.roll(a, int(u*32), 0)+.5*np.roll(b, int(u*32) if chute else -int(u*32), 0 if chute else 1); o = im2((246, 150, 30), .82+.34*q); o[q > .60, :3] = (255, 200, 78); o[q > .72, :3] = (255, 236, 160); o[..., 3] = 236 if chute else 255; O_.append(o)
    return np.clip(np.concatenate(O_), 0, 255)
add("seve", "cube", lambda r: coule_(r), "Sève d'or", "Golden Sap", "moss", .6, light=13, tool="shovel")
add("cascade_seve", "draperie", None, "Cascade de sève", "Sapfall", "moss", .2, light=12, tool="hoe", png={"cascade_seve": coule_(rng("cascade_seve"), chute=True)}, tx={"t": ID+"block/ville/cascade_seve", "particle": ID+"block/ville/cascade_seve"}, bx=[[0, 0, 12, 16, 16, 16]], ao=False, rendu="minecraft:translucent",
    els=[{"from": [0, 0, 12.6], "to": [16, 16, 13], "faces": {f: {"texture": "#t"} for f in ("north", "south")}, "neoforge_data": {"block_light": 15, "sky_light": 15}}, {"from": [3, 0, 10.6], "to": [11, 16, 11], "faces": {f: {"texture": "#t", "uv": [3, 0, 11, 16]} for f in ("north", "south")}, "neoforge_data": {"block_light": 15, "sky_light": 15}}])
C["seve"]["anim"] = 4; C["cascade_seve"]["anim"] = 2
# ------------------------------------------------------------------ ce qui pousse : champignons d'ambre, racines qui pendent, cocons
Paves(1).champi(5, 5, 7, 4).champi(11.6, 10.6, 4.6, 3.2).champi(4.2, 12.6, 2.6, 2.1).champi(12.6, 4, 3, 1.8).pose("champi_ambre", "Champignons d'ambre", "Amber Mushrooms", "grass", bx=[[2, 0, 2, 14, 10, 14]], hard=.2, lum=10)
Paves(2).champi(8, 8, 18, 10, pied=2.2).champi(1.6, 13, 7, 3.4).champi(14, 2.4, 4.6, 2.4).pose("grand_champi_ambre", "Grand champignon d'ambre", "Great Amber Mushroom", "grass", bx=[[4, 0, 4, 12, 16, 12]], hard=.3, lum=13)
P_ = Paves(3)
for x, y, r_ in ((5, 3, 4.6), (11.4, 8.4, 3.8), (4.4, 12.4, 3.2), (12.6, 1, 2.2)): P_.b("c8", x-r_, y, 16-r_*.9, x+r_, y+1.5, 16).b("c8", x-r_*.7, y+.1, 16-r_*1.3, x+r_*.7, y+1.3, 16).b("p8", x-r_*.5, y-.9, 16-r_*.7, x+r_*.5, y, 16).b("c8", x-r_*.6, y+1.5, 16-r_*.7, x+r_*.6, y+2.3, 16)
P_.pose("champi_mural_ambre", "Champignons d'ambre (au mur)", "Amber Wall Mushrooms", "grass", True, hard=.1, lum=8)
for v_, (L_, n_) in enumerate((([(3, 4, 22, 2.2), (9, 12, 28, 2.6), (13, 3.6, 16, 1.8), (6.6, 8.4, 12, 1.5)], 0), ([(8, 8, 30, 3.0), (3, 12.6, 14, 1.8), (13, 5, 19, 2.0)], 1), ([(4, 8, 26, 2.4), (11, 4, 20, 2.0), (12, 12, 30, 2.4), (8, 9, 10, 1.4)], 2))):
    P_ = Paves(20+v_)
    for x, z, l, w in L_:
        q = [(x, 16.4, z)]; n_s = max(2, int(l/6)); [q.append((x+P_.r.uniform(-1.6, 1.6), 16-l*(i+1)/n_s, z+P_.r.uniform(-1.6, 1.6))) for i in range(n_s)]; P_.racine(q, w, w*.45)
        if l > 18: P_.c("sv", q[-1][0], q[-1][1]-.9, q[-1][2], 1.9, 2.6, 1.9).c("sv", q[-1][0], q[-1][1]-2.4, q[-1][2], 1.1, 1.2, 1.1)
    P_.pose(f"racines_pendantes_{'abc'[v_]}", "Racines pendantes", "Hanging Roots of the Old Tree", "wood", True, bx=[[3, 0, 3, 13, 16, 13]], hard=.1, lum=6)
P_ = Paves(31).racine([(8, 16.5, 8), (8.4, 10, 8)], 1.4, 1.2).c("sv", 8, 0, 8, 6, 9, 6)   # un cocon de feuilles : quelqu'un dort dedans
for i in range(3):
    for j in range(7): a_ = j/7*6.283+i*.4; R_ = (4.6, 6.0, 5.0)[i]; P_.c(("f1", "f1", "f2")[(i+j) % 3], 8+np.cos(a_)*R_, (5.6, 0, -5.4)[i], 8+np.sin(a_)*R_, 4.4 if abs(np.sin(a_)) > .6 else .9, 6.6, .9 if abs(np.sin(a_)) > .6 else 4.4, "x" if abs(np.sin(a_)) > .6 else "z", (22.5, 0, -22.5)[i]*(1 if (np.sin(a_) if abs(np.sin(a_)) > .6 else -np.cos(a_)) < 0 else -1)*-1)
P_.touffe(8, 9, 8, 3, 8).c("w2", 8, -9, 8, 2, 2.4, 2).pose("cocon_feuilles", "Cocon de feuilles", "Leaf Cocoon", "grass", True, bx=[[2, -8, 2, 14, 12, 14]], hard=.2, lum=9)
# la guirlande de feuilles et de glands, sous les bords
P_ = Paves(33); q = [(-.6, 15, 14.4), (4, 11.4, 14.4), (8, 10.2, 14.4), (12, 11.4, 14.4), (16.6, 15, 14.4)]; P_.racine(q, 1.1, 1.1, ("w2",))
for i in range(13): u = i/12; x = u*16; y = 10.2+4.8*(2*u-1)**2; P_.feuille(x, y-1.0-(i % 2)*.8, 14.2+(i % 3-1)*.5, 3.6, ("f1", "f2", "f1", "f3")[i % 4], "x", (45, 22.5, -45)[i % 3])
P_.gland(8, 3.6, 14.2, .58).gland(3.4, 6.4, 14.2, .42).gland(12.8, 6.4, 14.2, .42).pose("guirlande_glands", "Guirlande de feuilles et de glands", "Leaf and Acorn Garland", "grass", True, bx=[[0, 4, 12, 16, 16, 16]], hard=.1)
# ------------------------------------------------------------------ la balustrade de racines : un cote, ou deux (le coin)
def barre_(P, seed):   # le long du nord (z = 1.5)
    r = np.random.default_rng(seed); z = 2.2; P.racine([(-.4, 12.4, z), (4, 13.6, z), (8, 12.6, z), (12, 13.8, z), (16.4, 12.4, z)], 2.6, 2.6, ("w3", "w1")); P.racine([(-.4, 5, z), (5, 7, z), (11, 4.4, z), (16.4, 5, z)], 1.7, 1.7, ("w2", "w1"))
    for x, t in ((1.4, 1.2), (5.6, -1.2), (10.4, 1.4), (14.4, -.8)): P.baton((x, -.4, z), (x+t, 13, z), 1.9, "w1" if t > 0 else "w2")
    P.baton((3.6, 0, z), (9, 12, z), 1.3, "w3"); P.baton((12.6, 0, z), (7, 12, z), 1.3, "w2")
barre_(P_ := Paves(40), 1); P_.touffe(4, 14.6, 2.2, 1.6, 5, 3.4).touffe(13, 14.4, 2.2, 1.2, 3, 3.2, ("f2", "f1")).pose("balustrade_racine", "Balustrade de racines", "Root Balustrade", bx=[[0, 0, 0, 16, 16, 4]], hard=.8)
barre_(P_ := Paves(41), 1); k_ = len(P_.L); Q_ = Paves(42); barre_(Q_, 2)   # le second cote : le meme, tourne d'un quart (vers l'est)
for l_, (ax_, an_, o_) in zip(Q_.L, Q_.T): m_, *v_ = l_.split(); x0, y0, z0, x1, y1, z1 = map(float, v_); P_.b(m_, 16-z1, y0, x0, 16-z0, y1, x1, {"z": "x", "x": "z", "y": "y"}[ax_], an_ if ax_ != "x" else -an_, (16-o_[2], o_[1], o_[0]))
P_.touffe(13.6, 14.8, 2.4, 2.2, 7, 3.6).pose("balustrade_racine_coin", "Balustrade de racines (le coin)", "Root Balustrade Corner", bx=[[0, 0, 0, 16, 16, 4], [12, 0, 0, 16, 16, 16]], hard=.8)
# ------------------------------------------------------------------ les maisons du petit peuple
P_ = Paves(50)   # le champignon rouge : sa porte, ses fenetres, sa cheminee, son perron
[P_.c("CB", 8, 7.5, 8, w, 15, d) for w, d in ((11, 8), (8, 11), (9.8, 9.8))]; P_.c("CB", 8, 1, 8, 13, 2, 11).c("CB", 8, 1, 8, 11, 2, 13); porte_(P_, 7, 0, 2.5, 4.4, 9); oeil_(P_, 11.4, 7.4, 3.2, 1.7)
[P_.b("CR", 8-a, 14+p, 8-b, 8+a, 14+q, 8+b) for a, b, p, q in ((13, 9.4, 0, 4), (9.4, 13, 0, 4), (11.8, 11.8, .1, 3.9), (10.4, 8, 4, 7), (8, 10.4, 4, 7), (9.4, 9.4, 4, 6.9), (6.6, 6.6, 7, 9.4), (3.6, 3.6, 9.4, 11))]; P_.b("p8", -3, 13.3, -3, 19, 14.1, 19)
[P_.c("CB", 8+x, 14+y, 8+z, *t) for x, y, z, t in ((-6, 7, -4, (2.6, .9, 2.6)), (5.4, 7, 3.4, (3, .9, 3)), (1, 9.5, -4.4, (2.2, .9, 2.2)), (-3.4, 9.5, 4.4, (2, .9, 2)), (-7, 2, -13, (2.8, 2.6, .8)), (2, 2.2, -13, (2.2, 2, .8)), (9, 1.6, -9.5, (2.4, 2.2, .8)), (13, 2, 3, (.8, 2.6, 2.6)), (-13, 2, -3, (.8, 2.4, 2.8)), (-13, 1.6, 5, (.8, 1.8, 1.8)))]
P_.c("w2", 12.6, 24, 11, 3, 7, 3).c("w3", 12.6, 27.6, 11, 4, 1.2, 4).b("w3", 3.6, 0, -1.6, 10.4, 1.2, 2.6).b("w2", 4.4, 0, -3.6, 9.6, .7, -1.2).champi(14.6, .6, 3, 2, "CR").touffe(1.4, 1.2, 2.6, 1.4, 4, 3.4, ("f3", "f2")).pose("maison_champi", "Maison champignon", "Mushroom House", "wood", bx=[[2, 0, 2, 14, 16, 14]], lum=9, hard=.8)
P_ = Paves(51)   # le gland : une coque ronde, son chapeau d'ecailles, trois racines dessous
[P_.c("cg", 8, y, 8, w, h, d) for y, h, w, d in ((3, 3, 9, 7), (3, 3, 7, 9), (9.6, 10.6, 13, 10), (9.6, 10.6, 10, 13), (9.6, 10.6, 11.8, 11.8))]; [P_.c(m, 8, y, 8, w, h, d) for m, y, h, w, d in (("w2", 16, 3, 16, 12), ("w2", 16, 3, 12, 16), ("w2", 16, 2.9, 14.4, 14.4), ("w1", 18.6, 2.6, 13, 9.6), ("w1", 18.6, 2.6, 9.6, 13), ("w1", 18.6, 2.5, 11.6, 11.6), ("w2", 20.8, 2, 8.4, 8.4), ("w3", 24, 5, 2.2, 2.2))]
[P_.c("w3", 8+np.cos(a)*7.4, 15.2+(i % 2)*1.5, 8+np.sin(a)*7.4, 2.4, 1.4, 2.4) for i, a in enumerate(np.arange(14)/14*6.283)]; P_.racine([(8, 3, 8), (2, 1.6, 4), (-2.4, .6, 2)], 3, 2).racine([(8, 3, 8), (14, 1.6, 5), (18, .6, 3.4)], 3, 2).racine([(8, 3, 8), (8, 1.6, 14), (7, .6, 18)], 3, 2)
porte_(P_, 8, 2.6, 1.5, 4.4, 8.4, "w3"); oeil_(P_, 3.5, 9.4, 2.6, 1.4); oeil_(P_, 12.6, 9.4, 2.6, 1.4); P_.b("w3", 5, 0, -3.4, 11, 1, 2).b("w2", 5.4, 1, -1.4, 10.6, 2, 2.6).feuille(9.4, 26.4, 8, 6, "f1", "z", 22.5).feuille(6.4, 25.6, 8.6, 5, "f2", "z", -22.5).pose("maison_gland", "Maison gland", "Acorn House", "wood", bx=[[2, 0, 2, 14, 16, 14]], lum=9, hard=.8)
P_ = Paves(52)   # la vieille souche : deux etages, un toit de feuilles, une echelle
[P_.c("w1", 8, 7, 8, w, 14, d) for w, d in ((13, 9.6), (9.6, 13), (11.6, 11.6))]; [P_.b("w3" if i % 2 else "w2", 8+np.cos(a)*6.3-.9, 0, 8+np.sin(a)*6.3-.9, 8+np.cos(a)*6.3+.9, 13+(i*5) % 4, 8+np.sin(a)*6.3+.9) for i, a in enumerate(np.arange(16)/16*6.283) if not 4.2 < a < 5.2]; P_.c("w3", 8, 14, 8, 14.4, 1, 14.4)
[P_.c("w1", 8, 18, 9, w, 7.4, d) for w, d in ((8.6, 6.4), (6.4, 8.6), (7.8, 7.8))]; porte_(P_, 6.6, 0, 1.3, 4.2, 8.6, "w2"); oeil_(P_, 11, 8.6, 2, 1.5); oeil_(P_, 8, 18.2, 4.6, 1.5)
for i, (y, R_, n_) in enumerate(((21.4, 6.2, 12), (23.4, 4.4, 9), (25.2, 2.2, 6))): [P_.c(("f1", "f2", "f1", "f1")[(j+i) % 4], 8+np.cos(a)*R_, y, 9+np.sin(a)*R_, 4.6, .8, 4.2, "z" if abs(np.cos(a)) > .7 else "x", (22.5 if np.cos(a) < 0 else -22.5) if abs(np.cos(a)) > .7 else (-22.5 if np.sin(a) < 0 else 22.5)) for j, a in enumerate(np.arange(n_)/n_*6.283+i*.3)]
P_.c("w2", 8, 26.4, 9, 1.4, 3, 1.4); [P_.b("w3", x, 14, 1.9, x+.7, 22, 2.6) for x in (12.2, 14.8)]; P_.spec(";".join(f"w1 12.2 {y} 1.8 15.5 {y+.6} 2.4" for y in (15, 16.8, 18.6, 20.4))).champi(.6, 3, 4, 2.4, "CR").racine([(3, 1.4, 4), (-1.6, .8, -.6), (-5, .2, -2)], 2.6, 1.6).racine([(13, 1.4, 12), (17, .8, 15), (20, .2, 16)], 2.6, 1.6).pose("maison_souche", "Maison souche", "Stump House", "wood", bx=[[1, 0, 1, 15, 15, 15]], lum=9, hard=.8)
porte_(P_ := Paves(53), 8, 0, 14.8, 7, 12.6); P_.b("w3", 2.6, 0, 11, 13.4, 1, 15.4).c("w2", 8, 14.6, 13.6, 13, 1, 3.4, "x", -22.5).touffe(8, 15.2, 13.8, 2.2, 7, 3.6).champi(14.4, 13.6, 3.4, 1.8, "CR").pose("petite_porte", "Petite porte du peuple de l'arbre", "Little Folk Door", "wood", True, bx=[[3, 0, 13, 13, 14, 16]], hard=.4)
oeil_(P_ := Paves(54), 8, 8, 15.2, 4.6); P_.b("w3", 2, 1.6, 12.6, 14, 2.8, 15.6).touffe(4.6, 3.4, 13.4, 1.2, 4, 3.0).touffe(11, 3.4, 13.4, 1.4, 4, 3.0, ("f2", "f3")).pose("petite_fenetre", "Petite fenêtre du peuple de l'arbre", "Little Folk Window", "wood", True, bx=[[2, 1, 13, 14, 14, 16]], lum=8, hard=.4)
# ------------------------------------------------------------------ leurs affaires
Paves(60).spec("w2 3 0 3 13 1.6 13;w1 1.6 0 5 14.4 1.4 11;w1 5 0 1.6 11 1.4 14.4").racine([(8, 1, 8), (7, 4, 8), (8.6, 8, 8)], 4.6, 3.6).spec("w3 .6 8.4 3 15.4 10.4 13;w3 3 8.4 .6 13 10.4 15.4;w3 1.6 8.5 1.6 14.4 10.3 14.4;w2 4 10.3 4 12 10.6 12").pose("table_souche", "Table en souche", "Stump Table", bx=[[1, 0, 1, 15, 10, 15]])
Paves(61).champi(8, 8, 5, 5.4, "CR", pied=2).pose("tabouret_champi", "Tabouret champignon", "Mushroom Stool", bx=[[3, 0, 3, 13, 9, 13]])
P_ = Paves(62); [P_.feuille(8+np.cos(a)*R_, .8+i*.5, 8+np.sin(a)*R_, 6, ("f1", "f2", "f3", "f1")[j % 4], "x" if abs(np.sin(a)) > .7 else "z", (22.5 if (np.sin(a) > 0) else -22.5) if abs(np.sin(a)) > .7 else (-22.5 if np.cos(a) > 0 else 22.5)) for i, (R_, n_) in enumerate(((7.6, 11), (5.4, 8))) for j, a in enumerate(np.arange(n_)/n_*6.283+i*.3)]
P_.spec("f3 3 .4 3 13 2 13;f2 4 2 4 12 2.8 12;ec 4.6 2.8 9 11.4 4.6 12.6;f1 4 2.8 3.4 12 3.8 8.6").pose("lit_feuilles", "Lit de feuilles", "Leaf Bed", "grass", bx=[[1, 0, 1, 15, 4, 15]], hard=.3)
P_ = Paves(63); [P_.baton((x, -.3, 8+s*1.6), (x+s*.3, 15.6, 8), 1.7, "w1") for x in (-13, 29) for s in (-1, 1)]; q = [(-13, 13.6, 8), (-7, 9, 8), (0, 6, 8), (8, 5, 8), (16, 6, 8), (23, 9, 8), (29, 13.6, 8)]
for (x0, y0, _), (x1, y1, _), m_ in zip(q, q[1:], ("w3", "f2", "f1", "f1", "f2", "w3")): large = .9 if m_ == "w3" else 8.6; c_ = ((x0+x1)/2, (y0+y1)/2, 8); l_ = np.hypot(x1-x0, y1-y0)+.8; an_ = np.degrees(np.arctan2(y1-y0, x1-x0)); P_.b(m_, c_[0]-l_/2, c_[1]-.5, 8-large/2, c_[0]+l_/2, c_[1]+.4, 8+large/2, "z", min((-45, -22.5, 0, 22.5, 45), key=lambda v: abs(v-an_)), c_)
P_.b("ec", 17, 7, 5.4, 21.6, 9.6, 10.6).touffe(8, 5.4, 4, 1.6, 4, 3.2).pose("hamac_feuilles", "Hamac de feuilles", "Leaf Hammock", "wool", True, bx=[[0, 3, 4, 16, 9, 12]], hard=.3)
Paves(64).spec("cg 3.4 0 4.6 12.6 7 11.4;cg 4.6 0 3.4 11.4 7 12.6;cg 4 .1 4 12 6.9 12;w2 2.8 6.4 4.4 13.2 7.8 11.6;w2 4.4 6.4 2.8 11.6 7.8 13.2;w2 3.6 6.4 3.6 12.4 7.7 12.4").gland(6, 6.6, 6, .62).gland(10.2, 6.8, 7.4, .6).gland(7.4, 6.8, 10.4, .62).gland(8.4, 8.6, 8, .56).baton((2.8, 7, 8), (4, 14, 8), 1, "w3").baton((13.2, 7, 8), (12, 14, 8), 1, "w3").b("w3", 4, 13.6, 7.5, 12, 14.6, 8.5).pose("panier_glands", "Panier de glands", "Basket of Acorns", bx=[[3, 0, 3, 13, 9, 13]], hard=.3)
Paves(65).spec("sv 4 1 5 12 9.4 11;sv 5 1 4 11 9.4 12;VC 3.6 .6 4.6 12.4 10 11.4;w2 4 0 4 12 1 12;w2 5 9.6 5 11 11.4 11;w3 4.6 11.2 4.6 11.4 12.6 11.4;w3 7.4 12.6 7.4 8.6 14 8.6").pose("jarre_seve", "Jarre de sève", "Jar of Sap", "glass", bx=[[4, 0, 4, 12, 13, 12]], lum=10, hard=.3) if 0 else Paves(65).spec("sv 4.4 1 5.4 11.6 9.4 10.6;sv 5.4 1 4.4 10.6 9.4 11.6;w1 3.4 0 4.6 12.6 2 11.4;w1 4.6 0 3.4 11.4 2 12.6;w2 3.6 4.6 5 12.4 5.6 11;w2 5 4.6 3.6 11 5.6 12.4;w1 3.8 9 5 12.2 10.4 11;w1 5 9 3.8 11 10.4 12.2;w3 5 10.4 5 11 12 11;w3 7.2 12 7.2 8.8 14 8.8").pose("jarre_seve", "Jarre de sève", "Jar of Sap", "wood", bx=[[4, 0, 4, 12, 13, 12]], lum=10, hard=.3)
P_ = Paves(66); [P_.racine([(-.4, y, 12), (5, y-.7, 11.4), (11, y+.3, 11.6), (16.4, y, 12)], 1.8, 1.8).b("w2", 0, y-.4, 10.4, 16, y+.9, 15.8) for y in (2, 9)]   # l'etagere aux fioles
[(P_.b(m, x-w/2, y+.9, 11.6, x+w/2, y+.9+h, 11.6+w), P_.b("w3", x-w*.2, y+.9+h, 11.6+w*.3, x+w*.2, y+1.9+h, 11.6+w*.7)) for x, y, w, h, m in ((2.4, 2, 2.6, 3.4, "sv"), (6, 2, 2.0, 2.6, "c8"), (9.4, 2, 2.8, 3.0, "f1"), (13.2, 2, 2.4, 3.8, "sv"), (3, 9, 2.4, 3.0, "f3"), (7, 9, 3.0, 2.6, "sv"), (11, 9, 2.0, 3.6, "c8"), (14, 9, 1.8, 2.4, "f2"))]; P_.touffe(1.6, 15, 14, 1.2, 4, 3, ("f3", "f2")).pose("etagere_fioles_seve", "Étagère aux fioles de sève", "Shelf of Sap Vials", mur=True, bx=[[0, 0, 10, 16, 16, 16]], lum=7)
P_ = Paves(67); [P_.b("w2", 0, y-.4, 9.6, 16, y+.9, 15.8) for y in (1, 8.4, 15.4)]; [P_.b("w1", x, 0, 9.8, x+1.2, 16, 15.8) for x in (0, 7.4, 14.8)]   # les rouleaux d'ecorce
for i, (x, y) in enumerate([(a, b) for b in (1.9, 9.3) for a in (1.4, 3.9, 8.8, 11.4)]+[(2.6, 4.2), (10, 4.2), (2.4, 11.6), (12.4, 11.6)]): P_.b(("EB" if i % 3 else "ec"), x, y, 10.2+(i % 3)*.5, x+2.3, y+2.3, 15.4).b(("f1", "f2", "f3")[i % 3], x-.15, y-.1, 12, x+2.45, y+2.4, 12.8)
P_.pose("rouleaux_ecorce", "Étagère aux rouleaux d'écorce", "Shelf of Bark Scrolls", mur=True, bx=[[0, 0, 9, 16, 16, 16]])
Paves(68).racine([(8, 0, 9), (7.4, 5, 8.6), (8.4, 10, 8)], 3.6, 2.6).racine([(8, .8, 9), (3, .6, 5)], 2.4, 1.6).racine([(8, .8, 9), (13, .6, 5)], 2.4, 1.6).racine([(8, .8, 9), (8, .6, 14.6)], 2.4, 1.6).c("w2", 8, 11.6, 7.6, 13, 1.2, 9, "x", 22.5, (8, 11.6, 7.6)).c("EB", 4.9, 12.7, 7.4, 5.8, .9, 7.6, "x", 22.5, (8, 11.6, 7.6)).c("EB", 11.1, 12.7, 7.4, 5.8, .9, 7.6, "x", 22.5, (8, 11.6, 7.6)).c("sv", 4.9, 13.2, 7.4, 2.6, .5, 2.6, "x", 22.5, (8, 11.6, 7.6)).feuille(13.4, 13.4, 9.6, 4, "f1", "x", 22.5).pose("pupitre_ancetre", "Pupitre du vieux livre", "Lectern of the Old Book", bx=[[2, 0, 2, 14, 14, 14]], lum=3)
P_ = Paves(69).spec("NO 3 4 4.4 13 11 11.6;NO 4.4 4 3 11.6 11 13;NO 3.6 4.1 3.6 12.4 10.9 12.4;NO 2.4 10 4 13.6 11.4 12;NO 4 10 2.4 12 11.4 13.6;sv 4 10.4 4 12 11.8 12;sv 5 11.6 5.4 7.4 12.8 7.8;sv 8.6 11.6 8.4 10.2 12.5 10"); [P_.baton((8+s*5, 5, 8+t*5), (8+s*6.4, -.3, 8+t*6.4), 1.8, "w2") for s in (-1, 1) for t in (-1, 1)]; [P_.b("BZ" if i % 2 else "w2", 8+x-1, 0, 8+z-2.4, 8+x+1, 1.8, 8+z+2.4, "y", a) for i, (x, z, a) in enumerate(((0, 0, 22.5), (2, 1, -45), (-2, -1, 45), (0, 2, 0)))]; P_.pose("chaudron_seve", "Chaudron de sève", "Cauldron of Sap", "stone", bx=[[2, 0, 2, 14, 12, 14]], lum=13, tool="pickaxe")
P_ = Paves(70); [P_.racine([(x, -.3, 8), (x+t*.5, 8, 8.4), (x+t, 17, 8)], 2.2, 1.6) for x, t in ((1.4, 1), (14.6, -1))]; P_.racine([(-.6, 16, 8), (8, 17, 8), (16.6, 16, 8)], 2, 2, ("w3",)).b("w2", 2, 2.2, 7.4, 14, 3.4, 8.8); [P_.b(("f1", "f2", "f1", "f3", "f2", "f1")[i], 2.8+i*1.75, 3.4, 7.7+(i % 2)*.3, 4.5+i*1.75, 9+(i*3) % 5, 8.2+(i % 2)*.3) for i in range(6)]; [P_.b("ec", 3.2+i*1.1, 9, 7.9, 3.4+i*1.1, 16, 8.1) for i in range(10)]; P_.b("w3", 1.6, 11, 7, 14.4, 11.8, 7.6).pose("metier_feuilles", "Métier à tisser les feuilles", "Leaf Loom", bx=[[1, 0, 6, 15, 16, 10]])
P_ = Paves(71).racine([(1, 15.4, 8), (8, 14.6, 8), (15, 15.4, 8)], 1.6, 1.6); [(P_.b("ec", x-.15, 15-l, 7.85, x+.15, 15, 8.15), P_.c(m, x, 15-l-h/2, 8, 1.3, h, 1.3)) for x, l, h, m in ((2.4, 3, 6, "w3"), (5, 4, 7.6, "w1"), (8, 5, 9, "g8"), (11, 4, 7.6, "w3"), (13.6, 3, 6, "w1"))]; P_.feuille(8, .4, 8, 3.6, "f1", "x", 45).pose("carillon_bois", "Carillon de bois", "Wooden Chime", mur=True, bx=[[1, 2, 6, 15, 16, 10]], hard=.1)
P_ = Paves(72).spec("w2 5 0 5 11 1 11;w1 4 .8 4 12 2 12;TE 4.4 2 4.4 11.6 6.4 11.6;TE 3.6 6 3.6 12.4 7.6 12.4;d 4.4 7 4.4 11.6 7.9 11.6").c("w1", 8, 10.2, 8, 5, 5.4, 4.6).c("w3", 6.9, 10.4, 5.6, 1, 4.4, .5).c("w2", 9.4, 10, 5.6, 1, 4, .5); [P_.b("w2", 8+s*1.3-.8, 10.6, 5.1, 8+s*1.3+.8, 11, 5.5) for s in (-1, 1)]   # une pousse qui dort dans son pot, les yeux fermes
P_.baton((8, 12.6, 8), (7.2, 16, 8), 1, "w2").feuille(5, 16.4, 8, 4.4, "f1", "z", -22.5).feuille(9.8, 16.6, 8, 4.4, "f2", "z", 22.5).feuille(7.2, 18, 8, 3.2, "f1", "z", 45).pose("pousse_endormie", "Pousse endormie", "Sleeping Sapling", bx=[[3, 0, 3, 13, 14, 13]], hard=.3, lum=3)
P_ = Paves(73); [P_.feuille(8+x, .6, 8+z, 7, m, "x", 22.5*s) for x, z, m, s in ((-3, -2, "f1", 1), (3.4, 2, "f2", -1), (1, -4, "f3", 1), (-2, 4, "f1", -1))]; P_.gland(5, 1, 6, .7).gland(10.4, 1, 10.4, .6).spec("cg 8.4 .8 3.4 13 2.6 8;BA 9 2.2 4 10.8 3.8 5.8;BA 10.8 2.2 5.4 12.4 3.6 7;BA 9.4 2.2 6 11 3.4 7.4;EB 3 .8 10 4.6 4 11.6;FL 3.5 4.4 10.5 4.1 5.8 11.1;EB 6 .8 12 7.4 2.8 13.4;FL 6.4 3.2 12.4 7 4.4 13").pose("offrandes_arbre", "Offrandes au vieil arbre", "Offerings to the Old Tree", "grass", True, bx=[[1, 0, 1, 15, 6, 15]], lum=6, hard=.1)
# ------------------------------------------------------------------ l'ancetre : sa rune, son visage, son autel, le tertre et le nid
RUN_ = ((-5.5, 7.1), (5.6, 7.1), (5.6, -4.9), (1.1, -4.9), (1.1, -6.8), (-2.2, -6.8), (-2.2, -.8), (2.7, -.8), (2.7, 4.1), (-2.6, 4.1), (-2.6, .9))
def rune_(P, x, y, z, k=1., w=1.5, d=.7):   # la spirale d'or de sa poitrine
    for (a, b), (a2, b2) in zip(RUN_, RUN_[1:]): P.b("sv", x+min(-a, -a2)*k-w*k/2, y+min(b, b2)*k-w*k/2, z-d, x+max(-a, -a2)*k+w*k/2, y+max(b, b2)*k+w*k/2, z+.2)
    return P
P_ = Paves(80); [P_.b(("w1", "w2", "w3", "w1")[i], x0, 0, 6+(i % 2)*.6, x1, h, 11-(i % 2)*.5) for i, (x0, x1, h) in enumerate(((1, 5, 25), (4.6, 8.4, 28.6), (8.2, 12, 27), (11.6, 15, 23)))]; P_.c("w2", 8, 15.6, 6.2, 13.4, 16.6, 1); rune_(P_, 8, 15.6, 5.9, .92); P_.racine([(3, 2, 7), (-1, 1, 5), (-4, .4, 5)], 3, 1.8).racine([(13, 2, 8), (17, 1, 10), (20, .4, 10)], 3, 1.8).touffe(8, 28, 8.4, 3.6, 10, 4.6).touffe(2, 24, 8, 1.6, 4, 3.6, ("f2", "f3")).champi(13.6, 4.6, 2.6, 1.8).pose("stele_ancetre", "Stèle de la rune", "Rune Stele", bx=[[1, 0, 5, 15, 16, 12]], lum=9, hard=1.2)
P_ = Paves(81); [P_.c("w1", 8, 13, 8, w, 26, d) for w, d in ((12, 9), (9, 12), (11, 11))]; [P_.b(("w3", "w2")[i % 2], 8+np.cos(a)*5.8-1, 0, 8+np.sin(a)*5.8-1, 8+np.cos(a)*5.8+1, 20+(i*7) % 7, 8+np.sin(a)*5.8+1) for i, a in enumerate(np.arange(12)/12*6.283) if not 4.1 < a < 5.4]   # le totem : son visage
[(P_.c("w2", 8+s*2.9, 19.6, 2.4, 4.4, 3.2, 1.2), P_.c("sv", 8+s*2.9, 19.5, 1.9, 2.6, 1.3, .7, "z", s*22.5), P_.c("w3", 8+s*3.1, 21.6, 1.8, 5.2, 1.5, 2.2, "z", s*22.5)) for s in (-1, 1)]; P_.c("w3", 8, 17, 1.6, 2, 5, 2.2).c("w2", 8, 13.2, 2.2, 6, 1.4, 1); [P_.b(m, 8+x-.8, y, 1.2, 8+x+.8, 13, 2.8) for x, y, m in ((-3.6, 8, "w1"), (-1.8, 5.6, "w3"), (0, 4, "w1"), (1.8, 6.2, "w2"), (3.6, 8.6, "w3"))]
P_.racine([(5, 25, 8), (1, 28, 8), (-3, 28.6, 8), (-5, 31.4, 8)], 2.6, 1.6).racine([(11, 25, 8), (15, 27.4, 8), (18, 27, 8), (21, 31, 8)], 2.6, 1.6).touffe(8, 26.6, 8, 4, 10, 4.8).touffe(-4, 30, 8, 1.8, 5, 3.6).touffe(20, 30, 8, 1.8, 5, 3.6, ("f2", "f1")).racine([(4, 1.4, 4), (-.6, .8, 1)], 3, 2).racine([(12, 1.4, 4), (16.6, .8, 1.4)], 3, 2).pose("totem_ancetre", "Totem du vieil arbre", "Totem of the Old Tree", bx=[[2, 0, 2, 14, 16, 14]], lum=7, hard=1.2)
P_ = Paves(82); [P_.racine([(8+np.cos(a)*7.6, -.2, 8+np.sin(a)*7.6), (8+np.cos(a+.5)*4.4, 4, 8+np.sin(a+.5)*4.4), (8+np.cos(a+1.1)*3.0, 8.6, 8+np.sin(a+1.1)*3.0), (8+np.cos(a+1.6)*6, 13, 8+np.sin(a+1.6)*6)], 3, 2.4) for a in np.arange(5)/5*6.283]; P_.spec("w2 3 11 4.4 13 13 11.6;w2 4.4 11 3 11.6 13 13;w3 2 13 3.6 14 15 12.4;w3 3.6 13 2 12.4 15 14;sv 3.2 13.6 4.4 12.8 15.4 11.6;sv 4.4 13.6 3.2 11.6 15.4 12.8").touffe(1.8, 14.6, 4, 1.4, 4, 3.4).touffe(14, 14.8, 11.6, 1.4, 4, 3.4, ("f2", "f1")).pose("autel_seve", "Vasque de sève", "Sap Basin", bx=[[2, 0, 2, 14, 15, 14]], lum=13, hard=1.2)
P_ = Paves(83)   # le tertre : la terre ou l'on plante le gland
for i in range(20): a, R_ = i*2.399, 2+i*.72; P_.c(("d", "w2", "d")[i % 3], 8+np.cos(a)*R_, .9-R_*.03, 8+np.sin(a)*R_, 6.6-R_*.16, 2.4-R_*.10, 6.2-R_*.14, "y", (0, 22.5, 45, -22.5)[i % 4])
for j in range(6): a0 = j/6*6.283; P_.racine([(8+np.cos(a0+u*1.1)*(4+u*15), 2.6-u*2.2, 8+np.sin(a0+u*1.1)*(4+u*15)) for u in (0, .34, .67, 1)], 3.0, 1.6, seve=True)
P_.c("w2", 8, 1.6, 8, 6.4, 3, 6.4).c("NO", 8, 2.9, 8, 4, .5, 4).c("NO", 8, 2.9, 8, 4, .52, 4, "y", 45); [P_.c("sv", 8+np.cos(a)*3.4, 3.1, 8+np.sin(a)*3.4, 1.2, .6, 1.2) for a in np.arange(8)/8*6.283]; P_.pose("tertre_gland", "Tertre du gland", "Acorn Mound", "rooted_dirt", True, bx=[[0, 0, 0, 16, 3, 16]], lum=11, tool="shovel", hard=.8)
P_ = Paves(85)   # le coeur de seve : une grande goutte d'ambre que des racines serrent, pendue dans la cheminee
for y, h, w in ((-12, 5, 5), (-7.5, 6, 11), (-1, 9, 18), (8, 11, 23), (16.6, 8, 20), (22.4, 5, 12)): [P_.c("sv", 8, y, 8, w*a, h, w*b) for a, b in ((1, .62), (.62, 1), (.86, .86))]
for j in range(5): a0 = j/5*6.283; P_.racine([(8+np.cos(a0+u*2.4)*R_, y, 8+np.sin(a0+u*2.4)*R_) for u, R_, y in ((0, 1.5, -15.6), (.16, 5.6, -9), (.36, 9.8, -1), (.56, 12.2, 8), (.74, 10.8, 16.6), (.88, 6.2, 23), (1, 3.4, 31.6))], 2.2, 3.6)
P_.touffe(8, 27, 8, 5, 9, 5).pose("coeur_seve", "Cœur de sève", "Heart of Sap", "wood", bx=[[0, 0, 0, 16, 16, 16]], lum=15, hard=3)
def nid_():
    P = Paves(84); r = P.r
    for i in range(44): a, R = i*.62+r.uniform(-.1, .1), 14.5+r.uniform(-2.4, 2.6); y = 1+(i % 5)*1.5+r.uniform(-.4, .6); t = a+1.57+r.uniform(-.25, .25); l = r.uniform(5, 8); c = (8+np.cos(a)*R, y, 8+np.sin(a)*R); P.baton((c[0]-np.cos(t)*l, y-.6, c[2]-np.sin(t)*l), (c[0]+np.cos(t)*l, y+.8, c[2]+np.sin(t)*l), r.uniform(1.4, 2.4), ("w1", "w2", "w3")[i % 3])
    for i in range(26): a, R = i*2.399, 2.6*np.sqrt(i); P.feuille(8+np.cos(a)*R, .9+.04*R, 8+np.sin(a)*R, 6, ("f2", "f1", "f3", "f2")[i % 4], "xz"[i % 2], (22.5, -22.5)[i // 2 % 2])
    return P
P_ = nid_(); n0_ = len(P_.L); P_.gland(8, 2.6, 8, 1.9, True); add("nid_gland", "nid", None, "Nid du gland d'or", "Nest of the Golden Acorn", "wood", -1, light=14, tool="axe", el=";".join(P_.L), penche=P_.T, garde=n0_, bx=[[0, 0, 0, 16, 12, 16]])
loque("loque_arbre", 3, 7, (168, 40, 46), None, 2, .10, sy=.36, fr="Bannière du peuple de l'arbre", en="Banner of the Tree Folk", trous=2, lamb=.34) if 0 else None
# ------------------------------------------------------------------ les objets : le baton du vieil arbre (le meme que sur le boss), le gland d'or
def baton_obj():
    k = .435; q = lambda x, y, z=0.: (8+x*k, 9+y*k, 8+z*k); P = Paves(90); w = 7*k; P.c("w1", *q(0, -15.5), w, 81*k, w*.72).c("w1", *q(0, -15.5), w*.72, 81*k, w)
    for x, z, a, d, y0, y1, m in ((1.6, 3.2, 2.4, 1.2, -50, -14, "w3"), (-1.9, 3.1, 2.0, 1.2, -36, 6, "w2"), (3.3, .4, 1.1, 2.6, -48, -6, "w2"), (-3.3, -.6, 1.1, 2.8, -54, -20, "w3"), (.4, -3.3, 3.0, 1.1, -44, 2, "w3")): P.c(m, *q(x, (y0+y1)/2, z), a*k, (y1-y0)*k, d*k)
    [P.c("w3", *q(0, y), a*k, h*k, a*k) for y, h, a in ((12.4, 2.6, 9), (9.4, 2, 8.4), (-12.4, 2.4, 8.8))]; CR = ((0, 25.5), (-10.6, 34.4), (-10.6, 43.2), (-4.8, 49.4), (3.6, 49.4), (9.4, 43.6), (9.4, 36.6), (5.2, 31.2))
    for i in range(len(CR)-1): P.baton(q(*CR[i]), q(*CR[i+1]), 6.5*k, ("w3", "w1")[i % 2])
    P.c("w2", *q(-1, 45), 1.0*k, 5*k, 1.0*k).c("sv", *q(-1, 38.6), 5.2*k, 4.9*k, 5.2*k); [P.c("OS", *q(-1, 38.6+s*2.9), 6.4*k, 1.1*k, 6.4*k) for s in (-1, 1)]; [P.c("OS", *q(-1+x*2.8, 38.6, z*2.8), 1.0*k, 5.6*k, 1.0*k) for x in (-1, 1) for z in (-1, 1)]
    for i, (x, y, z, m) in enumerate(((-4.6, 22.6, 2.0, "f2"), (-3.4, 19.4, 2.8, "f1"), (4.4, 18.2, 1.6, "f1"), (1.0, 15.6, 4.2, "f2"), (3.8, -20, 2.2, "f2"), (-2.8, -27.6, 3.6, "f2"), (3.2, -44.6, 3.0, "f1"), (-3.6, -48, 2.8, "f1"))): [P.feuille(*q(x+(j-.5)*2.4, y+j*1.6, z), 2.3, m) for j in range(2)]
    return P
def gland_obj(): return Paves(91).gland(8, 1.2, 8, 1.35, True).feuille(11.6, 13.4, 8, 5, "f1", "z", 22.5).feuille(5.2, 13, 8.6, 4.4, "f2", "z", -22.5)
IC_ = dict(m=(96, 58, 42), M=(150, 92, 62), r=(196, 40, 52), o=(196, 128, 40), Y=(255, 226, 120), a=(255, 226, 130), b=(250, 184, 58), c=(206, 126, 34), R=(255, 250, 214), n=(112, 68, 46), N=(166, 106, 70))
ICONES_ = {"baton_arbre": ("......mMMm......", ".....mM..MMm....", ".....m.r...Mm...", "......o....Mm...", ".....oYo...Mm...", ".....oYo..Mm....", "......o.r.Mm....", ".........Mm.....", ".........Mmr....", "........Mm......", ".......Mm.......", ".....r.Mm.......", "......Mm........", ".....Mm.........", "....Mm..........", "....m..........."),
           "gland_or": (".......mm.......", "...rr..mm.......", "..rrr.nNNn......", "....nNnNnNnn....", "...NnNnNnNnNn...", "...nNnNnNnNnN...", "....aabbbbcc....", "....aRbbbbbc....", "...aaRbbbbbcc...", "...aabbbbbbcc...", "...aabbbbbbcc...", "....abbbbbcc....", "....aabbbbcc....", ".....abbbcc.....", "......bbcc......", ".......bc.......")}
def objets_(elements, dump):
    for n, P, disp in (("baton_arbre", baton_obj(), {**{"thirdperson_"+h: {"rotation": [0, -90 if h[0] == "r" else 90, 8 if h[0] == "r" else -8], "translation": [0, 7, 0], "scale": [1.05, 1.05, 1.05]} for h in ("righthand", "lefthand")}, "firstperson_righthand": {"rotation": [0, -70, -10], "translation": [2.6, 2.2, -1.4], "scale": [.42, .42, .42]}, "firstperson_lefthand": {"rotation": [0, 110, 10], "translation": [2.6, 2.2, -1.4], "scale": [.42, .42, .42]}, "ground": {"translation": [0, 3, 0], "scale": [.5, .5, .5]}, "fixed": {"rotation": [0, 180, -45], "scale": [.6, .6, .6]}, "head": {"translation": [0, 12, 0]}}),
                       ("gland_or", gland_obj(), {**{"thirdperson_"+h: {"rotation": [70, 0, 0], "translation": [0, 2.6, 1.2], "scale": [.42, .42, .42]} for h in ("righthand", "lefthand")}, **{"firstperson_"+h: {"rotation": [0, 30, 0], "translation": [1, 2.6, 0], "scale": [.46, .46, .46]} for h in ("righthand", "lefthand")}, "ground": {"translation": [0, 2, 0], "scale": [.5, .5, .5]}, "fixed": {"rotation": [0, 180, 0], "scale": [.8, .8, .8]}})):
        tx, E = {}, []; elements({"el": ";".join(P.L), "leger": False}, tx, E); [e.update(rotation={"origin": list(o_), "axis": ax_, "angle": an_}) for e, (ax_, an_, o_) in zip(E, P.T)]; tx["particle"] = mat("w1"); dump(A+f"models/item/{n}_main.json", {"gui_light": "side", "textures": tx, "elements": E, "display": disp})
        dump(A+f"models/item/{n}.json", {"loader": "neoforge:separate_transforms", "parent": "neoforge:item/default", "gui_light": "front", "base": {"parent": ID+f"item/{n}_main"}, "perspectives": {"gui": {"parent": "minecraft:item/generated", "textures": {"layer0": ID+f"item/{n}"}}}})
        im = np.zeros((16, 16, 4), np.uint8); [im.__setitem__((y, x), (*IC_[c], 255)) for y, l in enumerate(ICONES_[n]) for x, c in enumerate(l) if c != "."]; Image.fromarray(im).save(A+f"textures/item/{n}.png")
    for n in ("vieil_arbre", "sylvestre"): dump(A+f"models/item/{n}_spawn_egg.json", {"parent": "minecraft:item/template_spawn_egg"})
SUITE.append(objets_)
