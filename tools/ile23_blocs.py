"""Les blocs de l'ile d'automne (2.3) : toits d'or, colombages sombres, pierre de fort, feuillages rouges, orange et or, sols de feuilles mortes.
Images de 32 points par bloc. Charge par ile0_blocs.py (add, MAT, rng...). Les objets en relief sont dans ile23_objets.py."""
Y2, X2 = np.mgrid[0:32, 0:32]
def dou(r, cell, n=32):
    """Un bruit doux qui se raccorde d'un bloc a l'autre."""
    m = n//cell; g = np.pad(r.random((m, m)), (0, 1), mode="wrap"); y, x = np.mgrid[0:n, 0:n]/cell; i, j = y.astype(int), x.astype(int); a, b = y-i, x-j; a, b = a*a*(3-2*a), b*b*(3-2*b)
    return (g[i, j]*(1-b)+g[i, j+1]*b)*(1-a)+(g[i+1, j]*(1-b)+g[i+1, j+1]*b)*a
def im2(c, k, n=32): o = np.zeros((n, n, 4)); o[..., :3] = np.clip(np.array(c, float)*np.broadcast_to(k, (n, n))[..., None], 0, 255); o[..., 3] = 255; return o
def melange(o, m, c, k=1.): m = np.clip(m, 0, 1)[..., None]; o[..., :3] = o[..., :3]*(1-m)+np.array(c, float)*np.broadcast_to(k, o.shape[:2])[..., None]*m; return o
def biseau(o, y0, y1, x0, x1, clair=1.25, sombre=.62, l=2, n=32):
    """Le bord d'une brique : clair en haut et a gauche, sombre en bas et a droite."""
    h, w = y1-y0, x1-x0
    for i in range(l):
        a = 1-i/l*.55; X_ = [(x0+j) % n for j in range(w)]; Y_ = [(y0+j) % n for j in range(h)]; o[np.ix_([(y0+i) % n], X_)][..., :3]
        o[(y0+i) % n, X_[i:w-i], :3] *= 1+(clair-1)*a; o[Y_[i:h-i], (x0+i) % n, :3] *= 1+(clair-1)*a*.6; o[(y1-1-i) % n, X_[i:w-i], :3] *= 1+(sombre-1)*a; o[Y_[i:h-i], (x1-1-i) % n, :3] *= 1+(sombre-1)*a*.85
def appareil(c, larg=(16, 16), haut=16, joint=None, vary=.09, grain=.10, clair=1.22, sombre=.58, dec=8, rayures=0, l=2):
    """Des briques biseautees, a rangs decales."""
    def f(r):
        o = im2(c, .95+grain*(dou(r, 8)-.5)+grain*.8*(dou(r, 4)-.5)+.05*(r.random((32, 32))-.5))
        for i in range(32//haut):
            x = (i % 2)*dec
            for w in larg:
                k = 1+vary*(r.random()*2-1); o[i*haut:(i+1)*haut][:, [(x+j) % 32 for j in range(w)], :3] *= k
                for _ in range(rayures): a, b, q = int(r.integers(2, w-5)), int(r.integers(3, haut-3)), int(r.integers(2, 5)); o[i*haut+b, [(x+a+j) % 32 for j in range(q)], :3] *= .80
                biseau(o, i*haut, (i+1)*haut, x, x+w, clair, sombre, l); x += w
        if joint: 0
        return np.clip(o, 0, 255)
    return f
def mousse_(f, part=.30, c=(112, 116, 40), g=0):
    """De la mousse d'automne qui coule du haut des pierres."""
    def h(r): o = f(r); q = dou(r, 8)*.55+dou(r, 4)*.45-(Y2 % 16)/16*.12; m = q > np.quantile(q, 1-part); o[m, :3] = (np.array(c)*(.66+.62*r.random((32, 32)))[..., None])[m]; e = m & ~np.roll(m, 1, 0); o[e, :3] = np.minimum(255, o[e, :3]*1.32); return np.clip(o, 0, 255)
    return h
PIERRE, OR_, SOMBRE, MIEL = (138, 137, 151), (252, 176, 42), (80, 54, 39), (172, 112, 56)
fort = appareil(PIERRE, (16, 16), 16, vary=.08, rayures=1)
add("tuile_or", "plein", appareil(OR_, (17, 15), 16, vary=.08, grain=.10, clair=1.20, sombre=.60, rayures=2), "Tuiles d'or", "Golden Roof Tiles", variantes=3)
# ------------------------------------------------------------------ le mur de vraies pierres : des blocs de toutes les tailles, ebreches, les uns plus sortis que les autres (client/Vegetation.java, « pierres »)
def flou_(r, e, L): return dou(r, e, 32) if L == 32 else dou(r, e, L)
def appareil_libre(r, L=256, mousse=0., T_=((138, 137, 151), (150, 147, 154), (121, 123, 141), (147, 141, 139), (129, 131, 143)), rangs=(10, 12, 14, 16, 16, 18, 20, 24), larges=(24, 9, 10, 46), crans=(.28, .22, .18, .14, .11, .07), joint=(131, 129, 142.), fendu=.22):
    """Une image de L de cote qui se raccorde a elle-meme ; rend l'image et ses pierres (x0, y0, x1, y1, de combien de crans elle sort)."""
    o = np.zeros((L, L, 4)); o[..., 3] = 255; y_, x_ = np.mgrid[0:L, 0:L]; gros, moyen, fin = flou_(r, 16, L), flou_(r, 8, L), flou_(r, 4, L); g = r.random((L, L)); o[..., :3] = np.array(joint)*(.90+.14*fin+.08*g)[..., None]   # le mortier, au fond
    H_ = [16, 16] if L == 32 else []
    while L != 32 and sum(H_) < L: H_.append(int(r.choice(rangs)))
    if L != 32:
        while sum(H_) > L: k = int(r.integers(len(H_))); H_[k] -= H_[k] > 9
    P_ = []; y = 0
    for h in H_:   # rang par rang
        x0 = int(r.integers(0, 24)); x = 0
        while x < L:
            w = int(r.integers(11, 20)) if L == 32 else int(np.clip(r.normal(*larges[:2]), *larges[2:])); w = L-x if L-x-w < 9 else w
            if h >= 16 and w >= 22 and r.random() < fendu and L != 32: c = int(w*r.uniform(.36, .64)); P_ += [(x+x0, y, w, h//2), (x+x0, y+h//2, c, h-h//2), (x+x0+c, y+h//2, w-c, h-h//2)]   # une longue sur deux courtes
            else: P_.append((x+x0, y, w, h))
            x += w
        y += h
    T_ = np.array(T_, float); pt_ = np.array([.38, .2, .18, .12, .12])[:len(T_)]; S_ = []; Z_ = np.full((L, L), -.9)   # Z_ : de combien chaque point sort
    for x, y, w, h in P_:
        t = T_[int(r.choice(len(T_), p=pt_/pt_.sum()))]*r.uniform(.94, 1.06); X_, Y_ = (np.arange(w)+x) % L, np.arange(h)+y; a, b = np.meshgrid(np.arange(w), np.arange(h)); q = np.ix_(Y_, X_)
        d = np.minimum(np.minimum(a, w-1-a), np.minimum(b, h-1-b)).astype(float); coin = np.minimum(np.minimum(a+b, w-1-a+b), np.minimum(a+h-1-b, w-1-a+h-1-b)); creux_ = (fin[q]-.5)*2.2; dedans = (d+creux_*.6 >= .6) & (coin+creux_*1.6 > 1.6)   # un joint d'un point, des coins ronges
        k = .90+.17*gros[q]+.14*moyen[q]+.12*fin[q]+.06*(g[q]-.5); k = k*np.where(b < 2, 1.06, 1)*np.where(b == h-2, .94, 1)*np.where(b >= h-1, .89, 1)*np.where(a < 2, 1.03, 1)*np.where(a >= w-2, .94, 1); c = t*k[..., None]
        for _ in range(int(r.integers(0, 3))):   # un eclat
            i, j, u, v = int(r.integers(2, max(3, w-4))), int(r.integers(2, max(3, h-3))), int(r.integers(2, 6)), int(r.integers(1, 3)); c[j:j+v, i:i+u] *= .80; c[j+v:j+v+1, i:i+u] *= 1.14
        if r.random() < .14 and w > 16:   # une fente fine
            i = int(r.integers(4, w-5)); 
            for j in range(h): i = int(np.clip(i+r.integers(-1, 2), 1, w-2)); c[j, i] *= .72
        Z_[q] = np.where(dedans, 0, Z_[q]); z = o[q]; z[..., :3] = np.where(dedans[..., None], c, z[..., :3]*np.where(b < 2, .96, 1)[..., None]); o[q] = z
        if w > 9 and h > 6:
            n_ = int(r.choice(6, p=crans)); Z_[q] = np.where(dedans, n_, Z_[q])
            if n_: S_ += [(u0+1, y+1, u1-1, y+h-1, n_) for u0, u1 in (((x % L), min(L, x % L+w)),)+(((0, x % L+w-L),) if x % L+w > L else ()) if u1-u0 > 4]
    if max(crans[1:]):   # chaque pierre qui sort est plus claire et porte une ombre sur ses voisines du dessous
        s_ = np.zeros((L, L)); [np.maximum(s_, np.roll(Z_, (k, k//2), (0, 1))-Z_-k*.8, out=s_) for k in range(1, 6)]; o[..., :3] *= ((.96+.02*np.maximum(Z_, 0))*(1-.055*np.clip(s_, 0, 3.4))*np.where(Z_ > np.roll(Z_, 1, 0)+1.5, 1.05, 1))[..., None]
    dx, dy = (flou_(r, 16, L)-.5)*4.4+(flou_(r, 4, L)-.5)*2, (flou_(r, 16, L)-.5)*4.4+(flou_(r, 4, L)-.5)*2; o = o[(y_+np.rint(dy).astype(int)) % L, (x_+np.rint(dx).astype(int)) % L]   # rien n'est tout a fait droit
    o[..., :3] *= (1-.16*np.clip(flou_(r, 8, L)*.5+gros*.5-.52, 0, 1)*2)[..., None]   # des coulures, des suies
    if mousse: q = moyen*.45+fin*.35+gros*.35; m = q > np.quantile(q, 1-mousse); o[m, :3] = (np.array((112, 116, 40))*(.62+.62*g)[..., None])[m]; e = m & ~np.roll(m, 1, 0); o[e, :3] = np.minimum(255, o[e, :3]*1.30); e = np.roll(m, 1, 0) & ~m; o[e, :3] *= .72
    return np.clip(o, 0, 255), S_
MUR_, PIERRES_ = appareil_libre(rng("mur_fort")); MURM_, PIERRESM_ = appareil_libre(rng("mur_fort"), 256, .17); add("mur_fort_grand", "texture", lambda r: MUR_, "", ""); add("mur_fort_moussu_grand", "texture", lambda r: MURM_, "", "")
petit_ = lambda m, **k: lambda r: appareil_libre(r, 32, m, **k)[0]
TAILLE_ = dict(T_=((176, 173, 168), (168, 166, 165), (184, 180, 171), (160, 160, 163), (174, 168, 158)), joint=(160, 157, 153.)); TAI_, PTAI_ = appareil_libre(rng("taillee"), 128, 0., rangs=(16, 16, 32, 16), larges=(30, 6, 18, 44), crans=(.5, .25, .15, .1, 0, 0), fendu=0, **TAILLE_); add("pierre_taillee_grand", "texture", lambda r: TAI_, "", "")
add("pierre_taillee", "plein", petit_(0, **TAILLE_), "Pierre taillée", "Dressed Stone", variantes=3, mur=("pierre_taillee_grand", PTAI_, 4)); add("pierre_fort_sombre", "plein", lambda r: (lambda o: (o.__setitem__((..., slice(0, 3)), o[..., :3]*(.50, .50, .56)), o)[1])(petit_(0)(r)), "Pierre de fort sombre", "Dark Fort Stone", variantes=2, mur=("mur_fort_grand", PIERRES_, 8, .52))
SOL_, _ = appareil_libre(rng("sol_fort"), 192, 0., T_=((126, 122, 134), (136, 131, 138), (116, 114, 128), (134, 127, 128)), rangs=(20, 24, 28, 32), larges=(34, 9, 18, 54), crans=(1, 0, 0, 0, 0, 0), joint=(118, 114, 125.), fendu=.34); add("dallage_fort_grand", "texture", lambda r: SOL_, "", "")
add("pierre_fort", "plein", petit_(0), "Pierre de fort", "Fort Stone", variantes=3, mur=("mur_fort_grand", PIERRES_)); add("pierre_fort_moussue", "plein", petit_(.22), "Pierre de fort moussue", "Mossy Fort Stone", variantes=3, mur=("mur_fort_moussu_grand", PIERRESM_))
def dalles_(r):   # un sol de grandes dalles
    o = appareil((128, 124, 138), (20, 12), 16, vary=.07, clair=1.12, sombre=.66, dec=11, rayures=2)(r); return o
add("dallage_fort", "plein", petit_(0, T_=((126, 122, 134), (136, 131, 138), (116, 114, 128), (134, 127, 128)), joint=(118, 114, 125.), crans=(1, 0, 0, 0, 0, 0)), "Dallage de fort", "Fort Flagstones", variantes=2, mur=("dallage_fort_grand", [], 6))
def planches2(c, n=4, vert=False, bord=.55, clous=False):
    def f(r):
        h = 32//n; g = np.repeat(r.random((32, 8)), 4, 1)*.10+np.repeat(r.random((32, 16)), 2, 1)*.06; o = im2(c, .92+g)
        for i in range(n):
            o[i*h:(i+1)*h, :, :3] *= .90+.18*r.random(); o[i*h, :, :3] *= 1.18; o[(i+1)*h-1, :, :3] *= bord; o[(i+1)*h-2, :, :3] *= .86; j = int(r.integers(4, 28)); o[i*h+1:(i+1)*h-1, j, :3] *= .66
            for _ in range(2): a, b, q = int(r.integers(0, 26)), int(r.integers(2, h-2)), int(r.integers(3, 8)); o[i*h+b, a:a+q, :3] *= .80
        if vert: o = o.transpose(1, 0, 2).copy()
        return np.clip(o, 0, 255)
    return f
def poutre2(c, cernes=True):
    """Une piece de charpente : fil vertical, fentes, aretes sombres."""
    def f(r):
        g = np.repeat(r.random((8, 32)), 4, 0)*.16+np.repeat(r.random((4, 16)), 8, 0).repeat(2, 1)*.12; o = im2(c, .86+g)
        for _ in range(5): a, b, q = int(r.integers(4, 28)), int(r.integers(0, 20)), int(r.integers(8, 22)); o[b:b+q, a, :3] *= .62; o[b:b+q, min(31, a+1), :3] *= 1.18
        for x, k in ((0, .52), (1, .80), (2, 1.16), (29, 1.0), (30, .74), (31, .46)): o[:, x, :3] *= k
        for y in (10, 21): o[y, 3:29, :3] *= .86
        return np.clip(o, 0, 255)
    return f
def bout2(c):
    def f(r): d = np.maximum(np.abs(X2-15.5), np.abs(Y2-15.5)); o = im2(c, .98+.10*r.random((32, 32))); o[(d.astype(int) % 4) == 1, :3] *= .74; o[d > 13.5, :3] *= .60; return o
    return f
add("planches_sombres", "plein", planches2(SOMBRE), "Planches sombres", "Dark Planks", "wood", 1.5, tool="axe", variantes=2); add("planches_miel", "plein", planches2(MIEL), "Planches miel", "Honey Planks", "wood", 1.5, tool="axe", variantes=2)
add("lattes_sombres", "plein", planches2((86, 58, 41), 4, True), "Lattes sombres", "Dark Boards", "wood", 1.5, tool="axe")
for n, c, b, fr, en in (("poutre_sombre", SOMBRE, (124, 86, 54), "Poutre sombre", "Dark Beam"), ("poutre_miel", MIEL, (206, 154, 90), "Poutre miel", "Honey Beam")): add(n, "tronc", poutre2(c), fr, en, "wood", 2, tool="axe", bout=bout2(b))
def torchis(r):
    o = im2((229, 210, 184), .97+.07*(dou(r, 8)-.5)+.05*(dou(r, 4)-.5)+.03*(r.random((32, 32))-.5))
    for _ in range(4):
        a, b = int(r.integers(3, 29)), int(r.integers(0, 24))
        for j in range(int(r.integers(4, 12))): o[min(31, b+j), a, :3] *= .84; a = min(30, max(1, a+int(r.integers(-1, 2))*(r.random() < .3)))
    o[0, :, :3] *= .93; o[31, :, :3] *= .86; o[:, 31, :3] *= .90; return np.clip(o, 0, 255)
add("platre_creme", "plein", torchis, "Torchis crème", "Cream Daub", variantes=3)
def toile2(c):
    def f(r): o = im2(c, .96+.05*((X2//2+Y2//2) % 2)*.5+.09*(dou(r, 8)-.5)); o[0:2, :, :3] *= 1.08; o[30:, :, :3] *= .74; o[:, 0, :3] *= .86; o[:, 31, :3] *= .80; return np.clip(o, 0, 255)
    return f
RUBIS, ECRU = (190, 28, 42), (238, 224, 206)
add("toile_rubis", "plein", toile2(RUBIS), "Toile rubis", "Ruby Canvas", "wool", .6, tool="hoe"); add("toile_ecrue", "plein", toile2(ECRU), "Toile écrue", "Ecru Canvas", "wool", .6, tool="hoe")
# ------------------------------------------------------------------ la roche : de gros cubes fendus, coiffes de mousse
def roc2(c, fissures=4):
    def f(r):
        o = im2(c, .94+.16*(dou(r, 8)-.5)+.10*(dou(r, 4)-.5)+.05*(r.random((32, 32))-.5)); p = r.random((fissures, 2))*32; d = np.stack([np.hypot((X2-a+16) % 32-16, (Y2-b+16) % 32-16) for a, b in p]); q = np.sort(d, 0); lab = np.argmin(d, 0)
        o[..., :3] *= (1+.10*(r.random(fissures)-.5))[lab][..., None]; e = q[1]-q[0]; g = dou(r, 8) > .42; o[(e < 1.1) & g, :3] *= .74; o[(e >= 1.1) & (e < 2.2) & g, :3] *= 1.08; biseau(o, 0, 32, 0, 32, 1.22, .55, 2); return np.clip(o, 0, 255)
    return f
ROC = (138, 136, 149)
from scipy import ndimage as nd
def roche_grande(r, L=192):
    """Une paroi de douze blocs de cote, sans couture et sans carreaux, en gros pixels : des facettes anguleuses eclairees d'en haut, des fentes qui s'interrompent, des coulees sombres, un peu de mousse."""
    Y_, X_ = np.mgrid[0:L, 0:L].astype(float)
    def champ(c, g):   # un bruit doux qui se referme
        n = L//c; t = g.random((n, n)); u, v = X_/c, Y_/c; i, j = np.floor(u).astype(int), np.floor(v).astype(int); fu, fv = u-i, v-j; fu, fv = fu*fu*(3-2*fu), fv*fv*(3-2*fv); q = lambda a, b: t[b % n, a % n]; return (q(i, j)*(1-fu)+q(i+1, j)*fu)*(1-fv)+(q(i, j+1)*(1-fu)+q(i+1, j+1)*fu)*fv
    def facettes(n, g, ex=1., w=5.):
        p = g.random((n, 2))*L; w1, w2 = (champ(16, g)-.5)*w, (champ(16, g)-.5)*w; d1 = np.full((L, L), 1e9); d2 = d1.copy(); la = np.zeros((L, L), int); tou = lambda v: (v+L/2) % L-L/2
        for k, (a, b) in enumerate(p): u, v = np.abs(tou(X_+w1-a))*ex, np.abs(tou(Y_+w2-b)); d = np.maximum(u, v)*.62+(u+v)*.38; m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); la[m] = k; d1 = np.where(m, d, d1)
        t = g.uniform(-1, 1, (n, 2)); return la, d2-d1, sum(t[la][..., k]*tou((X_ if k == 0 else Y_)-p[la][..., k]) for k in (0, 1)), g.random(n)[la]
    la, e, pente, c = facettes(84, r, .70); lb, e2, pente2, c2 = facettes(430, r, .74, 3.); k = 1+.22*(c-.5)+np.clip(pente/85, -.13, .13)+.12*(c2-.5)+np.clip(pente2/40, -.06, .06)
    k += .12*(champ(48, r)-.5)+.07*(champ(12, r)-.5)+.07*(r.random((L, L))-.5); coul = champ(24, r)*.6+champ(8, r)*.4; bord = (la != np.roll(la, 1, 0)); k = np.where(bord, k*1.035, k)
    ombre = np.clip((champ(32, r)*.65+champ(8, r)*.35-.56)*3.2, 0, 1); k *= 1-.17*ombre; o = np.zeros((L, L, 4)); o[..., :3] = np.array(ROC)*k[..., None]; o[..., 3] = 255
    m = champ(24, r)*.45+champ(8, r)*.35+champ(4, r)*.20; q = m > np.quantile(m, .935); o[q, :3] = o[q, :3]*.40+np.array((98, 106, 44))*(.60*(.66+.6*r.random((L, L))))[..., None][q]; o = np.kron(np.clip(o, 0, 255), np.ones((2, 2, 1)))
    g = np.kron(la, np.ones((2, 2), int)); fil = (g != np.roll(g, 1, 0)) | (g != np.roll(g, 1, 1)); force = np.clip((np.kron(coul, np.ones((2, 2)))-.53)*4, 0, 1)*fil; o[..., :3] *= (1-.21*force)[..., None]; return o   # les fissures : un trait d'un seul pixel, pale, qui s'efface
def terre_grande(r, L=192):
    """Le sol battu de la mine, douze blocs sans couture : la terre tassee, les cailloux enfonces, les flaques sombres, de la poussiere d'or."""
    Y_, X_ = np.mgrid[0:L, 0:L].astype(float)
    def champ(c, g):   # un bruit doux qui se referme
        n = L//c; t = g.random((n, n)); u, v = X_/c, Y_/c; i, j = np.floor(u).astype(int), np.floor(v).astype(int); fu, fv = u-i, v-j; fu, fv = fu*fu*(3-2*fu), fv*fv*(3-2*fv); q = lambda a, b: t[b % n, a % n]; return (q(i, j)*(1-fu)+q(i+1, j)*fu)*(1-fv)+(q(i, j+1)*(1-fu)+q(i+1, j+1)*fu)*fv
    k = .82+.34*(champ(48, r)-.5)+.30*(champ(16, r)-.5)+.16*(champ(6, r)-.5)+.10*(r.random((L, L))-.5); o = np.zeros((L, L, 4)); tei = champ(24, r)[..., None]; o[..., :3] = (np.array((112, 90, 74))*(1-tei)+np.array((98, 86, 80))*tei)*k[..., None]; o[..., 3] = 255; tou = lambda v: (v+L/2) % L-L/2; dense = champ(32, r)
    for _ in range(620):   # les cailloux
        x, y = r.integers(0, L, 2); q = dense[y, x]
        if r.random() > q*1.5-.25: continue
        u, v = r.uniform(.9, 3.1), r.uniform(.8, 2.3); d = np.maximum(np.abs(tou(X_-x))/u, np.abs(tou(Y_-y))/v)*.7+(np.abs(tou(X_-x))/u+np.abs(tou(Y_-y))/v)*.3; m = d < 1; om = (np.roll(np.roll(m, 1, 0), 1, 1)) & ~m; o[om, :3] *= .74; c = np.array(ROC)*r.uniform(.72, 1.0); o[m, :3] = c*(1+.10*(r.random((L, L))[m][:, None]-.5)); h_ = m & ~np.roll(m, 1, 0); o[h_, :3] *= 1.13
    for _ in range(70): x, y = r.integers(0, L, 2); o[y, x, :3] = (232, 180, 62) if r.random() < .6 else (190, 130, 36)
    return np.kron(np.clip(o, 0, 255), np.ones((2, 2, 1)))
ROCHE_ = roche_grande(rng("roche_grande")); add("roche_grand", "texture", lambda r: ROCHE_, "", "")
def roc2(c, fissures=4): return lambda r: (lambda a, b: ROCHE_[a:a+32, b:b+32]*np.array([*(np.array(c)/np.array(ROC)), 1.]))(int(r.integers(0, 11))*32, int(r.integers(0, 11))*32).copy()
for n, fr, en in (("roc_gris", "Roc gris", "Grey Rock"), ("roc_sombre", "Roc sombre", "Dark Rock"), ("roc_moussu", "Roc moussu", "Mossy Rock")): add(n, "plein", lambda r: ROCHE_[64:96, 32:64], fr, en); C[n]["roche"] = 0   # les trois partagent la meme paroi : plus de couture d'un bloc a l'autre (client/Vegetation.java, « feuillage », style roche)
TERRE_ = terre_grande(rng("terre_grande")); add("terre_mine_grand", "texture", lambda r: TERRE_, "", ""); add("terre_mine", "plein", lambda r: TERRE_[64:96, 32:64], "Terre battue de la mine", "Trodden Mine Floor"); C["terre_mine"].update(roche=0, relief=.3, image="terre_mine_grand")
# ------------------------------------------------------------------ les sols
FM = ((214, 74, 24), (232, 122, 30), (198, 40, 28), (236, 164, 44))   # les feuilles tombees
ERABLES = [np.array([[q == "#" for q in l] for l in p.split("|")]) for p in ("...#...|.#.#.#.|.#####.|##.#.##|..###..|.##.##.|...#...", "..#...|.###.#|######|.####.|##.#..|...#..", "...#...|#.###.#|.#####.|..###..|.##.##.|...#...|...#...")]
def feuille_pixel(o, r, c, x, y, s=1.):
    if s > .95:   # les plus grandes ont la forme d'une feuille d'erable
        m = np.rot90(ERABLES[int(r.integers(3))], int(r.integers(4)))
        for j, i in np.argwhere(m): k = 1.2 if i == m.shape[1]//2 else .84 if j > m.shape[0]*.6 else 1.; o[(y+j) % 32, (x+i) % 32] = (*np.minimum(255, np.array(c)*k), 255)
        return
    feuille_simple(o, r, c, x, y, s)
def feuille_simple(o, r, c, x, y, s=1.):
    """Une petite feuille tombee, dentelee, de quelques points."""
    a = r.random()*6.28; dx, dy = np.cos(a), np.sin(a)
    for i in range(-3, 4):
        for j in range(-3, 4):
            u, v = i*dx+j*dy, -i*dy+j*dx
            if abs(u)/(3.1*s)+abs(v)/(1.9*s) < 1: k = 1.18 if abs(v) < .5 else .86 if v > .8 else 1.; o[(y+j) % 32, (x+i) % 32] = (*np.minimum(255, np.array(c)*k), 255)
def jonche(f, n, coul=FM):
    def g(r):
        o = f(r)
        for _ in range(n): x, y = r.integers(0, 32, 2); feuille_pixel(o, r, np.array(coul[int(r.integers(len(coul)))])*(.8+.3*r.random()), int(x), int(y), .8+.4*r.random())
        return o
    return g
def pave2(cs, n=9):
    """De grandes pierres plates, irregulieres, aux joints sombres."""
    def f(r):
        p = r.random((n, 2))*32
        for _ in range(6): d = np.stack([np.hypot((X2-a+16) % 32-16, (Y2-b+16) % 32-16) for a, b in p]); l = np.argmin(d, 0); p = np.array([[(a+((X2-a+16) % 32-16)[l == i].mean()) % 32, (b+((Y2-b+16) % 32-16)[l == i].mean()) % 32] if (l == i).any() else (a, b) for i, (a, b) in enumerate(p)])
        d = np.stack([np.maximum(np.abs((X2-a+16) % 32-16), np.abs((Y2-b+16) % 32-16)*1.15)*.6+np.hypot((X2-a+16) % 32-16, (Y2-b+16) % 32-16)*.4 for a, b in p]); q = np.sort(d, 0); lab = np.argmin(d, 0); e = q[1]-q[0]
        col = np.array([np.array(cs[int(r.integers(len(cs)))], float)*(.90+.18*r.random()) for _ in range(n)]); o = im2((255, 255, 255), 1.); o[..., :3] = col[lab]*(.95+.10*(dou(r, 4)-.5)+.05*(r.random((32, 32))-.5))[..., None]; o[e < 1.5, :3] = (74, 66, 72); h = (e >= 1.5) & (e < 3); up = (np.roll(e, -2, 0) > e); o[h & up, :3] *= 1.13; o[h & ~up, :3] *= .84; return np.clip(o, 0, 255)
    return f
GP2 = ((146, 138, 148), (132, 126, 138), (156, 146, 150), (124, 116, 128)); add("pave_automne", "plein", pave2(GP2), "Pavés d'automne", "Autumn Cobbles", variantes=3); add("pave_feuilles", "plein", jonche(pave2(GP2), 9), "Pavés couverts de feuilles", "Leaf-strewn Cobbles", variantes=4)
def herbe2(c, c2, n=70):
    def f(r):
        o = im2(c, .84+.24*(dou(r, 8)-.3)+.20*(r.random((32, 32))-.5))
        for _ in range(n): x, y, q = int(r.integers(32)), int(r.integers(32)), int(r.integers(2, 6)); k = .8+.5*r.random(); cc = np.array(c2 if r.random() < .5 else c)*k; [o.__setitem__(((y-j) % 32, (x+(j > 2 and r.random() < .5)) % 32, slice(0, 3)), np.clip(cc*(1+.08*j), 0, 255)) for j in range(q)]
        return np.clip(o, 0, 255)
    return f
G1, G2 = herbe2((110, 112, 42), (164, 154, 58)), herbe2((150, 134, 50), (204, 176, 72)); TERRE_A = lambda r: im2((112, 78, 52), .88+.26*(dou(r, 8)-.3)+.16*(dou(r, 4)-.5)+.12*(r.random((32, 32))-.5))
for n, f, fr, en, v in (("herbe_automne", G1, "Herbe d'automne", "Autumn Grass", 3), ("herbe_feuilles", jonche(G1, 8), "Herbe et feuilles mortes", "Leafy Grass", 4), ("herbe_or", G2, "Herbe dorée", "Golden Turf", 3), ("litiere_rouge", jonche(jonche(herbe2((122, 70, 34), (150, 92, 40)), 22, ((178, 32, 28), (150, 24, 26), (206, 54, 30))), 12, FM), "Litière de feuilles rouges", "Red Leaf Litter", 4), ("litiere_orange", jonche(jonche(herbe2((130, 92, 38), (170, 124, 46)), 22, ((222, 112, 28), (204, 84, 24), (232, 150, 40))), 12, FM), "Litière de feuilles orange", "Orange Leaf Litter", 4), ("terre_automne", jonche(TERRE_A, 4), "Terre d'automne", "Autumn Dirt", 3)): add(n, "plein", f, fr, en, "grass", .6, tool="shovel", variantes=v)
def galets2(r):
    o = pave2(((150, 144, 152), (128, 122, 134), (168, 160, 162), (112, 108, 120)), 22)(r); return o
add("galets_automne", "plein", galets2, "Galets gris", "Grey Pebbles", "gravel", .6, tool="shovel", variantes=3)
add("sable_roux", "plein", lambda r: im2((226, 184, 122), .95+.10*(dou(r, 8)-.5)+.09*(r.random((32, 32))-.5)*np.where(r.random((32, 32)) < .1, 2.4, 1)), "Sable roux", "Tawny Sand", "sand", .6, tool="shovel", variantes=2); add("sable_roux_humide", "plein", lambda r: im2((186, 140, 90), .95+.10*(dou(r, 8)-.5)+.07*(r.random((32, 32))-.5)), "Sable roux humide", "Wet Tawny Sand", "sand", .6, tool="shovel")
# ------------------------------------------------------------------ les arbres : de gros feuillages pleins, des troncs francs
def feuillage(c, clair, ombre, trous=.05, n=46, lf=4.6, S=32):
    """De grandes feuilles pointues qui se recouvrent, claires dessus, presque noires entre elles."""
    def f(r):
        o = im2(ombre, .85+.4*r.random((S, S)), S); vide = np.ones((S, S), bool)
        for i in range(n):
            x, y = r.random(2)*S; a = 1.57+(r.random()-.5)*2.6; L = lf*(.8+.45*r.random()); w = L*.52; t = i/n; cc = (np.array(c)*(1-t)+np.array(clair)*t)*(.72+.34*t+.14*r.random()); dx, dy = np.cos(a), np.sin(a)
            for jy in range(-7, 8):
                for jx in range(-7, 8):
                    u, v = jx*dx+jy*dy, -jx*dy+jy*dx; s = u/L
                    if -1 < s < 1:
                        g = w*(1-abs(s+.25)**1.6) if s > -.25 else w*(1-(abs(s+.25)/.75)**2)
                        if abs(v) < g: k = 1.0 if v < 0 else .80; k *= 1.16 if abs(v) < .55 and s < .7 else 1; k *= .70 if g-abs(v) < .9 and v > 0 else 1; p = (int(y+jy) % S, int(x+jx) % S); o[p] = (*np.clip(cc*k, 0, 255), 255); vide[p] = False
        m = vide & (dou(r, 4, S) > 1-trous*7) & (trous > 0); o[m] = (*(np.array(ombre)*.8), 0); return o
    return f
FEUI = {"rubis": ((206, 20, 36), (255, 62, 66), (92, 8, 22), "Feuillage rubis", "Ruby Leaves"), "grenat": ((172, 16, 38), (226, 40, 56), (72, 8, 22), "Feuillage grenat", "Garnet Leaves"), "ambre": ((230, 100, 18), (255, 152, 44), (122, 42, 10), "Feuillage ambre", "Amber Leaves"), "or": ((240, 164, 20), (255, 214, 62), (142, 84, 12), "Feuillage d'or", "Golden Leaves"), "olive": ((98, 96, 34), (150, 142, 52), (44, 44, 18), "Feuillage olive", "Olive Leaves")}
def touffes_(r, faces):   # des touffes qui depassent du cube : la silhouette n'est jamais lisse
    return [(f, round(r.uniform(0, 8), 1), round(r.uniform(0, 8), 1), round(r.uniform(5, 8), 1), round(r.uniform(5, 8), 1), round(r.uniform(1.6, 3.4), 1)) for f in faces]
for n, (c, cl, om, fr, en) in FEUI.items(): add("feuilles_"+n, "feuilles", feuillage(c, cl, om, .012), fr, en, "grass", .2, tool="hoe"); C["feuilles_"+n]["touffes"] = True; add(f"feuilles_{n}_grand", "texture", feuillage(c, cl, om, 0, 46*16, 4.9, 128), "", "")   # une image de 4 x 4 blocs, sans couture (client/Vegetation.java, « feuillage »)
# ------------------------------------------------------------------ l'herbe et la mousse qui coiffent la roche : le dessus de verdure, les flancs de pierre
def frange(f, coul, bas=9):
    def g(r):
        o = f(r); h = bas*.45+np.repeat(r.random(16), 2)*bas*.8; h = h+np.where(np.repeat(r.random(8), 4) < .3, bas*.6, 0); m = Y2 < h[None, :]; k = (.70+.5*r.random((32, 32)))*(1.12-.35*Y2/np.maximum(h, 1)[None, :]); o[m, :3] = (np.array(coul)*k[..., None])[m]; e = np.roll(m, 1, 0) & ~m; e[0] = False; o[e, :3] *= .62; return np.clip(o, 0, 255)
    return g
def mousse_haut(r):
    o = roc2(ROC)(r); q = dou(r, 16)*.6+dou(r, 8)*.4; m = q > np.quantile(q, .42); o[m, :3] = (np.array((120, 122, 42))*(.70+.55*r.random((32, 32)))[..., None])[m]; e = m & ~np.roll(m, -1, 0); o[e, :3] *= .7; return jonche(lambda r_: o, 3)(r)
for n, f, c, fr, en in (("gazon_roc", G1, (124, 124, 46), "Roc coiffé d'herbe", "Grass-capped Rock"), ("gazon_feuilles_roc", jonche(G1, 8), (128, 122, 44), "Roc coiffé d'herbe et de feuilles", "Leafy Grass-capped Rock"), ("gazon_or_roc", jonche(G2, 3), (166, 146, 52), "Roc coiffé d'herbe dorée", "Golden Grass-capped Rock"), ("litiere_rouge_roc", C["litiere_rouge"]["tex"], (140, 52, 32), "Roc coiffé de feuilles rouges", "Red Leaf-capped Rock"), ("litiere_orange_roc", C["litiere_orange"]["tex"], (166, 98, 34), "Roc coiffé de feuilles orange", "Orange Leaf-capped Rock"), ("mousse_roc", mousse_haut, (118, 120, 42), "Roc coiffé de mousse", "Moss-capped Rock")):
    add(n, "caisse", f, fr, en, "grass" if n[0] != "m" else "stone", .9, tool="shovel" if n[0] != "m" else "pickaxe", variantes=4, cote=n+"_flanc", fond="roc_gris"); add(n+"_flanc", "texture", frange(roc2(ROC), c, 9 if n[0] != "m" else 12), "", ""); [add(f"{n}_flanc_v{i}", "texture", frange(roc2(ROC), c, 9 if n[0] != "m" else 12), "", "") for i in (2, 3, 4)]
def ecorce_bouleau(r):
    o = im2((226, 222, 228), .95+.07*(dou(r, 8)-.5)+.05*np.repeat(r.random((32, 4)), 8, 1)); o[:, 0:2, :3] *= .80; o[:, 30:, :3] *= .72
    for _ in range(9):
        x, y, w = int(r.integers(0, 32)), int(r.integers(1, 31)), int(r.integers(3, 9)); h = 2 if w > 4 else 1
        for j in range(-h, h+1):
            q = max(1, w-abs(j)*3)
            for i in range(q): o[(y+j) % 32, (x+i-q//2) % 32, :3] = np.array((44, 38, 46))*(1+.4*r.random())
    for _ in range(14): x, y, q = int(r.integers(0, 28)), int(r.integers(32)), int(r.integers(2, 6)); o[y, x:x+q, :3] *= .84
    return np.clip(o, 0, 255)
add("tronc_bouleau", "tronc", ecorce_bouleau, "Tronc de bouleau blanc", "White Birch Trunk", "wood", 2, tool="axe", bout=bout2((226, 196, 146)))
def ecorce_sombre(r):
    o = im2((82, 54, 38), .80+.34*np.repeat(r.random((4, 32)), 8, 0)+.12*(dou(r, 4)-.5))
    for _ in range(9):
        a, b = int(r.integers(1, 31)), int(r.integers(0, 32))
        for j in range(int(r.integers(8, 24))): o[(b+j) % 32, a, :3] *= .56; o[(b+j) % 32, (a+1) % 32, :3] *= 1.22; a = (a+int(r.integers(-1, 2))*(r.random() < .15)) % 32
    return np.clip(o, 0, 255)
add("tronc_sombre", "tronc", ecorce_sombre, "Tronc sombre", "Dark Trunk", "wood", 2, tool="axe", bout=bout2((150, 104, 64)))
exec(open("tools/ile23_objets.py", encoding="utf-8").read())
for q in [q for q in list(C.values())]:   # les variantes : la meme matiere, tiree autrement
    if q.get("variantes") and callable(q["tex"]) and q["name"]+"_v2" not in C:
        for i in range(2, q["variantes"]+1): add(f"{q['name']}_v{i}", "texture", q["tex"], "", "")
