"""Le vieux bois et le vieux fer de la prison : des poutres grises, fendues, piquees de vers, dont les fibres se soulevent ; des planches dechaussees ; des barreaux piques, tordus, casses. Charge a la fin de ile23_vie.py.
Les grandes images sont posees d'apres la place du bloc, et leurs eclats sortent pour de bon (client/Vegetation.java, « pierres »)."""
def lisse_(r, h, w, eh, ew):   # un bruit doux, etire, qui se raccorde a lui-meme
    a, b = h//eh, w//ew; g = np.pad(r.random((a, b)), (0, 1), mode="wrap"); y, x = np.mgrid[0:h, 0:w]; y, x = y/eh, x/ew; i, j = y.astype(int), x.astype(int); u, v = y-i, x-j; u, v = u*u*(3-2*u), v*v*(3-2*v)
    return (g[i, j]*(1-v)+g[i, j+1]*v)*(1-u)+(g[i+1, j]*(1-v)+g[i+1, j+1]*v)*u
GRIS_, BRUN_, CLAIR_, CREUX_ = (np.array(c, float) for c in ((122, 104, 88), (98, 70, 50), (148, 126, 104), (46, 34, 27)))
def fibre_(r, h, w, brun=.5):
    """Le bois nu, le fil dans le sens de la hauteur : gris la ou l'air l'a pris, brun ailleurs."""
    pl = lisse_(r, h, w, 32, 16)*.6+lisse_(r, h, w, 16, 8)*.4; f = lisse_(r, h, w, 32, 1)*.45+lisse_(r, h, w, 16, 2)*.35+lisse_(r, h, w, 8, 1)*.2; t = np.clip((pl-.5)*2.6+brun, 0, 1)[..., None]
    return (GRIS_*(1-t)+BRUN_*t)*(.70+.56*f+.05*(r.random((h, w))-.5))[..., None], pl
def fente_(r, c, x, y, L, e=1):
    h, w = c.shape[:2]
    for j in range(int(L)):
        x += r.choice([-.35, 0, 0, 0, .35]); q = min(j, L-j)
        for k in range(e+(q > 7)*(e > 1)): c[int(y+j) % h, int(x+k) % w] = CREUX_*(.85+.3*r.random())
        q > 2 and c[int(y+j) % h].__setitem__(int(x+e+(q > 7)*(e > 1)) % w, np.minimum(255, c[int(y+j) % h, int(x+e+1) % w]*1.16))
def noeud_(r, c, x, y, a):
    h, w = c.shape[:2]
    for j in range(-int(a*2.2), int(a*2.2)+1):
        for i in range(-int(a*1.5), int(a*1.5)+1):
            d = np.hypot(i/a, j/(a*1.45)); p = (int(y+j) % h, int(x+i) % w)
            if d < .45: c[p] = CREUX_*1.25
            elif d < 1.2: c[p] = c[p]*.45+BRUN_*(.62 if int(d*a*1.6) % 2 else 1.02)*.55
def ombrer_(c, Z_):   # ce qui sort est plus clair, et fait de l'ombre a droite et dessous
    s = np.zeros(Z_.shape); [np.maximum(s, np.roll(Z_, d, (0, 1))-Z_-.7*k, out=s) for k, d in ((1, (1, 0)), (1, (0, 1)), (2, (1, 1)), (3, (2, 1)))]; return c*((.97+.035*Z_)*(1-.16*np.clip(s, 0, 2.4)))[..., None]
def finir_(r, c, mousse=.02):
    h, w = c.shape[:2]; q = lisse_(r, h, w, 16, 8)*.6+lisse_(r, h, w, 4, 4)*.4; c = c*(1-.34*np.clip((lisse_(r, h, w, 32, 8)-.62)*3, 0, 1))[..., None]; m = q > np.quantile(q, 1-mousse); c[m] = np.array((104, 108, 46))*(.62+.55*r.random((h, w)))[m][:, None]
    for _ in range(w*h//1400): x, y = r.integers(0, w), r.integers(0, h); [c.__setitem__((int(y+r.normal(0, 3.5)) % h, int(x+r.normal(0, 2)) % w), CREUX_*.9) for _ in range(int(r.integers(2, 7)))]   # les vers
    o = np.zeros((h, w, 4)); o[..., :3] = c; o[..., 3] = 255; return np.clip(o, 0, 255)
def poutre_vieux_(r, L=128):
    """Quatre blocs sur quatre ; les aretes de la poutre tombent tous les trente-deux points, elles sont emoussees et ebrechees."""
    c, pl = fibre_(r, L, L); Z_ = np.zeros((L, L)); S_ = []
    for col in range(L//32):
        x = col*32+int(r.integers(1, 5))
        while x < col*32+27:
            l = int(r.integers(4, 11)); l = min(l, col*32+31-x); y = int(r.integers(0, 24))
            while y < L-14 and l > 3:
                h = int(r.integers(14, 52)); h = min(h, L-y); k = int(r.choice(4, p=[.42, .27, .20, .11]))
                if k: Z_[y:y+h, x:x+l] = k; S_.append((x, y, x+l, y+h, k)); c[y:y+h, x:x+l] *= r.uniform(.93, 1.10); b = r.integers(0, 3, l); [c.__setitem__((slice(y+h-1-int(b[i]), y+h), x+i), c[y+h-1-int(b[i]):y+h, x+i]*.66) for i in range(l)]
                y += h+int(r.integers(2, 26))
            x += l+int(r.integers(1, 5))
    c = ombrer_(c, Z_)
    for _ in range(L//7): fente_(r, c, r.integers(3, L), r.integers(0, L), r.integers(14, 60), 1+(r.random() < .35))
    for _ in range(L//32+1): noeud_(r, c, int(r.integers(0, L//32))*32+r.uniform(9, 23), r.integers(0, L), r.uniform(2.4, 3.8))
    for col in range(L//32):   # les aretes
        for x, s in ((col*32, 1), (col*32+31, -1)):
            e = lisse_(r, L, 2, 8, 1)[:, 0]*.6+r.random(L)*.4
            for y in range(L):
                if e[y] > .60: c[y, x] *= .58; c[y, x+s] *= 1.10
                if e[y] > .74: c[y, x+s] = c[y, x+s]*.3+CLAIR_*.62; c[y, x+2*s] *= .72
    return finir_(r, c), S_
def planches_vieux_(r, L=128):
    """Des planches couchees, jamais de la meme largeur, disjointes ; certaines depassent, d'autres ont le bout casse."""
    H_ = []
    while sum(H_) < L: H_.append(int(r.choice([8, 9, 10, 11, 12, 14])))
    while sum(H_) > L: k = int(r.integers(len(H_))); H_[k] -= H_[k] > 7
    c = np.zeros((L, L, 3)); Z_ = np.full((L, L), -1.); S_ = []; y = 0
    for h in H_:
        x0 = int(r.integers(0, L)); x = 0
        while x < L:
            w = int(r.integers(34, 84)); w = L-x if L-x-w < 24 else w; f, _ = fibre_(r, 128, 16, r.uniform(.15, .8)); p = f[:w, :h].transpose(1, 0, 2).copy()*r.uniform(.86, 1.10); k = int(r.choice(4, p=[.38, .30, .20, .12])); xs = (np.arange(w)+x+x0) % L
            p[0] *= 1.10; p[-1] *= .70; p[:, 0] *= .72; p[:, -1] *= .66; z = np.full((h, w), float(k))
            if r.random() < .34:   # le bout a casse
                for j in range(h): n = int(r.integers(1, 7)); p[j, w-n:] = CREUX_*(.8+.3*r.random()); z[j, w-n:] = -1
            for xn in (3, w-5):   # un clou, et sa rouille qui a coule
                for yn in ((h//2,) if h < 10 else (2, h-4)): p[yn:yn+2, xn:xn+2] = (62, 50, 46); p[yn+2:min(h, yn+2+int(r.integers(1, 5))), xn:xn+1] = p[yn+2:min(h, yn+2+int(r.integers(1, 5))), xn:xn+1].mean(0, keepdims=True)*.55+np.array((120, 66, 38))*.45 if yn+2 < h else 0
            c[np.ix_(np.arange(y, y+h), xs)] = p; Z_[np.ix_(np.arange(y, y+h), xs)] = z
            if k: a = (x+x0) % L; S_ += [(u0, y, u1, y+h, k) for u0, u1 in ((a, min(L, a+w)), (0, a+w-L)) if u1-u0 > 4]
            x += w
        y += h
    c = ombrer_(c, Z_); ct = c.transpose(1, 0, 2).copy()
    for _ in range(L//6): fente_(r, ct, r.integers(0, L), r.integers(0, L), r.integers(10, 44), 1)
    for _ in range(L//24): noeud_(r, ct, r.integers(0, L), r.integers(0, L), r.uniform(1.6, 2.6))
    return finir_(r, ct.transpose(1, 0, 2).copy(), .03), S_
POV_, EPO_ = poutre_vieux_(rng("poutre_vieux")); PLV_, EPL_ = planches_vieux_(rng("planches_vieux")); add("poutre_vieux_grand", "texture", lambda r: POV_, "", ""); add("poutre_vieux_couche_grand", "texture", lambda r: POV_.transpose(1, 0, 2), "", ""); add("planches_vieux_grand", "texture", lambda r: PLV_, "", "")
def bout_vieux(r):   # le bout d'une poutre : des cernes, et de grandes fentes qui partent du coeur
    d = np.hypot(X2-15+2*r.random(), Y2-16)+2.2*dou(r, 8); o = im2((120, 98, 78), .80+.22*dou(r, 8)+.10*r.random((32, 32))); o[(d.astype(int) % 3) == 1, :3] *= .76
    for t in r.uniform(0, 6.28, 5): [o.__setitem__((int(np.clip(16+np.sin(t)*q+r.normal(0, .3), 0, 31)), int(np.clip(15+np.cos(t)*q+r.normal(0, .3), 0, 31)), slice(0, 3)), CREUX_) for q in np.arange(0, r.uniform(9, 17), .5)]
    e = np.minimum(np.minimum(X2, 31-X2), np.minimum(Y2, 31-Y2)); o[(e < 1) | (e < 3) & (r.random((32, 32)) < .25), :3] *= .62; return np.clip(o, 0, 255)
add("poutre_vieux", "tronc", lambda r: POV_[40:72, 32:64], "Vieille poutre", "Weathered Beam", "wood", 2, tool="axe", bout=bout_vieux, vieux=("poutre_vieux", EPO_, 4)); add("planches_vieux", "plein", lambda r: (lambda a: PLV_[a:a+32, a:a+32])(int(r.integers(0, 90))), "Vieilles planches", "Weathered Planks", "wood", 1.5, tool="axe", variantes=3, mur=("planches_vieux_grand", EPL_, 4))
MAT.update(pv="@poutre_vieux"); m = "pv"
meuble("poutre_ferree_vieux", "pv 0 0 0 16 16 16;FR -.5 4 -.5 16.5 12 16.5;FR -.8 3.2 -.8 16.8 4.6 16.8;FR -.7 11.4 -.7 16.7 12.6 16.7;"+";".join(f"FR {x} {y} -1.1 {x+1.5} {y+1.5} -.5;FR {x} {y} 16.5 {x+1.5} {y+1.5} 17.1;FR -1.1 {y} {x} -.5 {y+1.5} {x+1.5};FR 16.5 {y} {x} 17.1 {y+1.5} {x+1.5}" for x, y in ((1.7, 6), (12.9, 8.6), (7.2, 7.4))), "Vieille poutre ferrée", "Iron-bound Weathered Beam", bx=[[0, 0, 0, 16, 16, 16]])
meuble("contrefiche_vieux", "pv 4.6 4.4 -3.4 11.4 11.6 19.4;pv 4.2 6 -1 5 10 9;pv 11 5 6 11.7 9.4 17;pv 6 11.2 2 10 12 12", "Vieille contrefiche", "Weathered Brace", mur=True, bx=[[4, 0, 0, 12, 16, 16]]); C["contrefiche_vieux"]["penche"] = [("x", 45, (8, 8, 8))]*4
GCV_ = "pv 0 4.2 6.5 16 7.2 9.5;pv 0 11.8 6 9 15.2 10;pv 9 11.4 6.2 16 14.8 10.2;pv 6.8 0 6.8 9.2 11.8 9.2"; GCC_ = "pv 0 4 6.6 7 7 9.4;pv 7 4.3 6.9 9.6 6 8.8;pv 13.6 4.6 7 16 6.9 9.2;pv 0 11.7 6.2 16 15 10;pv 6.6 0 6.6 9 11.7 9"   # entier, ou la lisse du bas cassee
meuble("garde_corps_vieux", GCV_, "Vieux garde-corps", "Weathered Railing", bx=[[0, 0, 6, 16, 22, 10]]); C["garde_corps_vieux"]["formes"] = [(GCV_, 3), (GCC_, 1)]
meuble("garde_poteau_vieux", "pv 4.2 0 4.2 11.8 17 11.8;pv 3.2 17 3.4 12.6 19.6 12.8;pv 4.8 19.4 5 9 20.4 11;FR 3.6 9 3.6 12.4 11 12.4;FR 3.3 9.5 6.6 3.7 10.5 7.6;FR 12.3 9.5 8 12.7 10.5 9", "Vieux poteau de garde-corps", "Weathered Railing Post", bx=[[4, 0, 4, 12, 22, 12]])
for n in ("poutre_ferree_vieux", "garde_poteau_vieux"): C[n]["rouille"] = n
# ------------------------------------------------------------------ les barreaux : entiers, tordus, ou casses entre les deux traverses
def fer_use(r):
    """Un fer clair (sa couleur vient du modele : gris en haut, rouille en bas), pique, raye, qui s'ecaille."""
    g, m, fin = dou(r, 8), dou(r, 4), r.random((32, 32)); o = im2((236, 236, 236), .74+.17*g+.14*m+.08*fin); q = .55*g+.37*m+.08*r.random((32, 32)); k = q > np.quantile(q, .74); o[k, :3] *= np.array((.94, .84, .77)); b = k & ~np.roll(k, 1, 0); o[b, :3] *= .84; b = np.roll(k, 1, 0) & ~k; o[b, :3] *= 1.07
    for _ in range(30): x, y = r.integers(0, 32, 2); o[y, x, :3] *= .66; r.random() < .4 and o[(y+1) % 32].__setitem__((x, slice(0, 3)), o[(y+1) % 32, x, :3]*.78)
    for _ in range(8): a, b_, q_ = int(r.integers(0, 32)), int(r.integers(0, 24)), int(r.integers(3, 8)); o[b_:b_+q_, a, :3] *= 1.10
    return np.clip(o, 0, 255)
C["fer_use"]["tex"] = fer_use
def barreaux_(forme):
    """forme : pour chacun des quatre barreaux, droit (d), tordu (t, T : de l'autre cote) ou casse (c)."""
    L = []
    for i, (x, f) in enumerate(zip((1, 5.2, 9.4, 13.6), forme)):
        e = (1.8, 1.65, 1.9, 1.7)[i]; u = (.0, .12, -.1, .08)[i]; z = 7+(.0, .1, -.1, .05)[i]
        if f == "d": L += [(x+u, 0, z, x+u+e, 7.6, z+2), (x+u+.14, 7.6, z+.1, x+u+e-.06, 16, z+1.9)]
        elif f in "tT": s = 1 if f == "t" else -1; L += [(x, 0, 7, x+e, 5.2, 9), (x+.45*s, 5.2, 7+.5*s, x+e+.45*s, 7.4, 9+.5*s), (x+.95*s, 7.4, 7+1.0*s, x+e+.95*s, 9.4, 9+1.0*s), (x+.45*s, 9.4, 7+.5*s, x+e+.45*s, 11.6, 9+.5*s), (x, 11.6, 7, x+e, 16, 9)]
        else: L += [(x, 0, 7, x+e, 5.6, 9), (x+.2, 5.6, 7.2, x+e-.5, 6.9, 8.6), (x+.3, 6.9, 7.3, x+.95, 7.7, 8.1), (x, 11.2, 7, x+e, 16, 9), (x+.5, 10.2, 7.4, x+e-.2, 11.2, 8.9)]
    L += [(0, 2.6, 6.4, 7.4, 4.8, 9.6), (7.4, 2.75, 6.5, 16, 4.7, 9.5), (0, 11.7, 6.5, 9.8, 13.7, 9.5), (9.8, 11.6, 6.4, 16, 13.8, 9.6)]+[(x+.2, y, z, x+1.5, y+1.3, z+.6) for x, y, z in ((1, 3.1, 5.9), (9.4, 12, 5.9), (5.2, 3, 9.5), (13.6, 12.1, 9.5))]+[(2.9, 3.6, 6.1, 4.7, 4.95, 6.6), (11.4, 11.4, 9.4, 13, 12.6, 9.9), (6.9, 13.1, 6.1, 8.8, 14, 6.6)]
    return ";".join("FR "+" ".join(str(round(v, 2)) for v in q) for q in L)
SER_ = ";FR 8.6 4 5.6 16 13 10.4;FR 10.4 6 5 13.4 10.6 5.8;OS 11.2 7 4.6 12.6 9.4 5.2;FR 10.4 6 10.2 13.4 10.6 11"
for n, fin, F_ in (("grille_prison", "", (("dddd", 7), ("dtdd", 2), ("ddTd", 2), ("tddd", 1), ("ddcd", 2), ("cddt", 1))), ("grille_serrure", SER_, (("dddd", 3), ("dtdd", 2), ("Tddd", 1)))): C[n]["el"] = barreaux_("dddd")+fin; C[n]["formes"] = [(barreaux_(f)+fin, p) for f, p in F_]
