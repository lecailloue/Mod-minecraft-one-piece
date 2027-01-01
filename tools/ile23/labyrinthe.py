"""Le labyrinthe de grottes, sous la mine d'or : quatre etages de boyaux qui se tordent, se croisent et se perdent, des cavernes qu'on reconnait, un abime qui les traverse tous.
Tout se calcule dans un seul bloc d'espace (x XA..XB, z ZA..ZB, y YB..YH). On ne touche jamais a ce qui est deja creuse : on n'y perce que les entrees. On marche partout sans sauter (des demi-pas).
Hauteurs comptees en demi-blocs : q = deux fois la hauteur ou l'on pose le pied."""
import repaires as RP
from repaires import *
from scipy.spatial import Delaunay, cKDTree
from scipy.interpolate import CubicSpline
XA, XB, ZA, ZB, YB, YH = -440, -190, -406, -248, 6, 120
ETAGES = {1: (79, 23., (-322, -204, -394, -262), 3), 2: (57, 25., (-428, -206, -396, -262), 3), 3: (37, 27., (-414, -214, -390, -268), 3), 4: (17, 29., (-372, -232, -380, -280), 2)}   # le sol, l'ecart entre deux salles, l'etendue (x, x, z, z), de combien le sol varie
MINE_Y = 78   # le sol de la grande caverne
VX, VC, VG = "o:planches_vieux", ob("garde_corps_vieux"), ob("garde_poteau_vieux")
class Salle:
    def __init__(s, n, x, z, f, ax, az, h, et, an=0., genre=None, anneau=False): s.n, s.x, s.z, s.f, s.ax, s.az, s.h, s.et, s.an, s.genre, s.anneau = n, x, z, f, ax, az, h, et, an, genre, anneau
    def e(s, x, z): u, w = x-s.x, z-s.z; c, d = np.cos(s.an), np.sin(s.an); return np.hypot((u*c+w*d)/s.ax, (-u*d+w*c)/s.az)
class Labyrinthe:
    def __init__(s):
        s.r = np.random.default_rng(1951); s.R = V[XA-X0:XB-X0, ZA-Z0:ZB-Z0, YB-Y0:YH-Y0]; s.sh = s.R.shape; s.X, s.Z, s.Y = np.meshgrid(np.arange(XA, XB), np.arange(ZA, ZB), np.arange(YB, YH), indexing="ij"); s.H = H[XA-X0:XB-X0, ZA-Z0:ZB-Z0].astype(int); s.avant = s.R.copy()
        s.air = np.zeros(s.sh, bool); s.eau = np.zeros(s.sh, bool); s.lave = np.zeros(s.sh, bool); s.dalle = np.zeros(s.sh, bool); s.pont = np.zeros(s.sh, bool); s.coeur = np.zeros(s.sh, bool); s.plein = np.zeros(s.sh, bool)
        s.b1, s.b2, s.b3, s.b4 = [s.bruit(k) for k in (1.5, 2.6, 4.2, 7.5)]; s.occ = (s.R != 0) & (s.Y <= s.H[..., None]); s.haut = s.H-6; s.interdit = nd.binary_dilation(s.occ, np.ones((3, 3, 3)), 3) | (s.Y > s.haut[..., None]); s.salles, s.boyaux, s.traces, s.perce, s.seules, s.objets = [], [], [], [], [], []
    def bruit(s, k): g = nd.gaussian_filter(s.r.standard_normal(s.sh).astype(np.float32), k, mode="wrap"); return g/g.std()
    def i(s, x, y, z): return int(round(x))-XA, int(round(z))-ZA, int(y)-YB
    def dans(s, i, j, k): return 0 <= i < s.sh[0] and 0 <= j < s.sh[1] and 0 <= k < s.sh[2]
    def permis(s, x, z, f, r, h, sauf=()):
        """Rien d'interdit dans ce rond, du sol au plafond ?"""
        i, j, k = s.i(x, f-1, z); r = int(np.ceil(r))
        if i-r < 1 or j-r < 1 or i+r >= s.sh[0]-1 or j+r >= s.sh[1]-1 or k < 1 or k+h+2 >= s.sh[2]: return False
        if any(np.hypot(x-a, z-c) < q and abs(f-b) < 9 for a, b, c, q in sauf): return True
        return not s.interdit[i-r:i+r+1, j-r:j+r+1, k:k+int(h)+3].any()
    # ------------------------------------------------------------ les salles
    def pose(s, n, x, z, et, ax, az, h, **k): f = k.pop("f", None); f = ETAGES[et][0]+int(s.r.integers(-ETAGES[et][3], ETAGES[et][3]+1)) if f is None else f; q = Salle(n, x, z, f, ax, az, h, et, **k); s.salles.append(q); return q
    def grille(s):
        """Le reste de l'etage : des salles petites et moyennes, semees au hasard sur une grille tordue."""
        for et, (y, pas, (xa, xb, za, zb), dv) in ETAGES.items():
            nx, nz = int((xb-xa)/pas)+1, int((zb-za)/pas)+1
            for i in range(nx):
                for j in range(nz):
                    for _ in range(14):
                        x, z = xa+(i+.5)*(xb-xa)/nx+s.r.uniform(-.36, .36)*pas, za+(j+.5)*(zb-za)/nz+s.r.uniform(-.36, .36)*pas; g = s.r.random(); a = s.r.uniform(2.6, 3.8) if g < .55 else s.r.uniform(4.2, 6.2) if g < .88 else s.r.uniform(6.6, 8.4); b = a*s.r.uniform(.72, 1.2); h = 3.4+a*s.r.uniform(.55, .95); f = y+int(s.r.integers(-dv, dv+1))
                        if not s.permis(x, z, f, max(a, b)+1, h+1) or any(q.et == et and np.hypot(q.x-x, q.z-z) < max(q.ax, q.az)+max(a, b)+9 or abs(q.f-f) < 14 and q.et != et and q.h > 11 and q.e(x, z) < 1.3 for q in s.salles) or s.dabime(x, z) < 12+a: continue
                        s.pose(f"{et}-{i}{j}", x, z, et, a, b, h, f=f, an=s.r.uniform(0, 3.1)); break
    def dabime(s, x, z): return float(np.hypot(s.AB[:, 0]-x, s.AB[:, 1]-z).min())
    # ------------------------------------------------------------ les boyaux
    def courbe(s, a, b, tors=.22):
        """Une ligne qui serpente de a vers b (points tous les demi-blocs)."""
        a, b = np.array(a, float), np.array(b, float); L = np.hypot(*(b-a)); n = max(1, int(L/11)); t = np.linspace(0, 1, n+2); c = a+(b-a)*t[:, None]; nrm = np.array((-(b-a)[1], (b-a)[0]))/max(L, 1e-6); sg = s.r.choice((-1, 1))
        for i in range(1, n+1): c[i] += nrm*sg*s.r.uniform(.35, 1.)*tors*min(L, 34); sg = -sg if s.r.random() < .7 else sg
        f = CubicSpline(np.r_[0, np.cumsum(np.hypot(*np.diff(c, axis=0).T))], c); u = np.linspace(0, f.x[-1], int(f.x[-1]*2)+2); return f(u)
    def profil(s, L, fa, fb, ra, rb, onde=True):
        """Le sol le long de la ligne : plat dans les salles, en pente douce entre elles."""
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(L, axis=0).T))]; l = max(1e-6, d[-1]-ra-rb); t = np.clip((d-ra)/l, 0, 1); am = min(2.2, max(0, (.34*l-abs(fb-fa))/3.2))*s.r.uniform(.3, 1)*s.r.choice((-1, 1)) if onde else 0; return np.rint(2*(fa+1+(fb-fa)*t+am*np.sin(np.pi*t))).astype(int), abs(fb-fa)/l
    def relie(s, A, B, sauf=(), large=None, genre=None, essais=14, tors=.22, onde=True, pente=.44):
        """Creuse un passage de la salle A a la salle B, si la roche le permet."""
        for k in range(essais):
            L = s.courbe((A.x, A.z), (B.x, B.z), tors*(1-.5*k/essais) if k else tors); ra, rb = [max(C.ax, C.az)*.85+(2.6 if C.genre != "entree" else 0) for C in (A, B)]; q, p = s.profil(L, A.f, B.f, ra, rb, onde)
            if p > pente: continue
            ok = all(s.permis(x, z, v//2-1, 3, 5, sauf) for (x, z), v in zip(L[::4], q[::4])) and not any(C is not A and C is not B and C.et in (A.et, B.et) and (C.e(L[::3, 0], L[::3, 1]) < 1.25).any() and abs(C.f-(A.f+B.f)/2) < 15 for C in s.salles)
            if ok and len(s.traces):
                g = (np.hypot(L[:, 0]-A.x, L[:, 1]-A.z) > max(A.ax, A.az)+5) & (np.hypot(L[:, 0]-B.x, L[:, 1]-B.z) > max(B.ax, B.az)+5); u, v_ = L[g][::2], q[g][::2]; T_ = np.concatenate(s.traces)
                if len(u): dd = np.hypot(u[:, :1]-T_[None, :, 0], u[:, 1:2]-T_[None, :, 1]); dq = np.abs(v_[:, None]-T_[None, :, 2]); ok = not ((dd < 4.6) & (dq > 0) & (dq < 15)).any() and (not ((dd < 4) & (dq == 0)).any() or k > 4)
            if ok: break
        else: return False
        s.traces.append(np.c_[L[::2], q[::2]])
        for C, bout in ((A, slice(None)), (B, slice(None))):   # autour d'un lac, on s'arrete au bord
            if C.anneau: g = C.e(L[:, 0], L[:, 1]) > .86; L, q = L[g], q[g]
        n = len(L); w = large or s.r.uniform(1.7, 2.9); t = np.linspace(0, 1, n); r = w+.8*np.sin(t*s.r.uniform(4, 11)+s.r.uniform(0, 6))*.7+.5*np.sin(t*23+s.r.uniform(0, 6))*.5; h = np.clip(2.2+r*s.r.uniform(.75, 1.25)+.9*np.sin(t*s.r.uniform(5, 13)+s.r.uniform(0, 6)), 3.3, 8); s.boyaux.append(dict(a=A, b=B, L=L, q=q, r=np.maximum(r, 1.5), h=h, genre=genre)); s.fore(s.boyaux[-1]); return True
    def fore(s, B):
        L, m = B["L"], 7; xa, za = np.floor(L.min(0)).astype(int)-m; xb, zb = np.ceil(L.max(0)).astype(int)+m; xa, za, xb, zb = max(xa, XA+1), max(za, ZA+1), min(xb, XB-2), min(zb, ZB-2); x, z = np.meshgrid(np.arange(xa, xb+1), np.arange(za, zb+1), indexing="ij"); d, k = cKDTree(L).query(np.stack([x.ravel(), z.ravel()], 1)); d, k = d.reshape(x.shape), k.reshape(x.shape); Q, R_, H_ = B["q"][k], B["r"][k], B["h"][k]; S_ = (slice(xa-XA, xb-XA+1), slice(za-ZA, zb-ZA+1)); y = s.Y[S_]
        bosse = np.where(d > 1.7, np.rint(2*np.clip(d/np.maximum(R_, .1)-.62, 0, 1)*2.1), 0).astype(int); Qb = Q+bosse; e = d[..., None]-(R_[..., None]+.62*s.b1[S_]+.35*s.b3[S_]); yy = y-Q[..., None]/2; ciel = H_[..., None]*np.sqrt(np.clip(1-(d/(R_+1.4))[..., None]**2, .05, 1))+.55*s.b2[S_]
        a = (e < 0) & (2*y >= Qb[..., None]) & (yy < ciel) | (d[..., None] < 1.35) & (2*y >= Q[..., None]) & (yy < 3.2); s.air[S_] |= a; s.dalle[S_] |= (e < 0) & (2*y+1 == Qb[..., None]); B["d"], B["Q"], B["S"] = d, Q, S_
    def voute(s, C):
        """Une salle : un dome irregulier, le sol qui remonte en gradins au pied des parois."""
        m = int(max(C.ax, C.az)*1.35)+3; i, j, _ = s.i(C.x, 10, C.z); S_ = (slice(max(1, i-m), i+m+1), slice(max(1, j-m), j+m+1)); x, z, y = s.X[S_], s.Z[S_], s.Y[S_]; e = C.e(x, z); Q = 2*(C.f+1); bo = np.rint(2*np.clip((e-(.93 if C.anneau else .74))/.34, 0, 1)*min(3.5, C.h*.3)).astype(int); yy = y-Q/2
        a = (e+.055*s.b3[S_]+.035*s.b1[S_]+.05*(yy/C.h)**2 < 1) & (2*y >= Q+bo) & (yy < C.h*np.sqrt(np.clip(1-e**2*.9, .04, 1))+.7*s.b2[S_]+.5*s.b3[S_]); a &= ~s.interdit[S_]; s.air[S_] |= a; s.dalle[S_] |= (e < .97) & (2*y+1 == Q+bo) & ~s.interdit[S_]
    def abime(s):
        """Une dechirure du haut en bas de la montagne ; l'eau dort au fond."""
        pts = np.stack([s.X[:, :, 0].ravel(), s.Z[:, :, 0].ravel()], 1); d, k = cKDTree(s.AB).query(pts); d, k = d.reshape(s.sh[:2]), k.reshape(s.sh[:2]); t = k/len(s.AB); w = (6.6+1.5*np.sin(t*9)+1.*np.sin(t*21+1))*np.clip(np.minimum(t, 1-t)*9, .25, 1); y = s.Y; g = w[..., None]*(1+.16*np.sin(y*.21+t[..., None]*6)+.10*np.sin(y*.57))+1.25*s.b3+.7*s.b4+.16*s.b1-.55*np.maximum(0, y-84)-.5*np.maximum(0, 20-y)
        s.ab = (d[..., None] < g) & (y >= 14) & (y < np.minimum(97, s.haut)[..., None]) & ~s.interdit; s.air |= s.ab; s.eau |= s.ab & (y <= 17)
    def spirale(s, x, z, fh, fb, sens=1, t0=0., R=11.):
        """Un gouffre ou le chemin descend en tournant contre la paroi. Rend les deux bouts : (x, z) en haut, en bas."""
        m = int(R)+4; i, j, _ = s.i(x, 10, z); S_ = (slice(i-m, i+m+1), slice(j-m, j+m+1)); X_, Z_, y = s.X[S_]-x, s.Z[S_]-z, s.Y[S_]; rr = np.hypot(X_, Z_)+.5*s.b2[S_]; an = (sens*np.arctan2(Z_, X_)-t0) % (2*np.pi); D = fh-fb; tour = 2*np.pi*.90; q = np.rint(2*(fh+1)-2*D*np.clip((an-.10)/tour, 0, 1)).astype(int); q = np.where(rr < R-4.4, 2*(fb+1)-6, q)
        a = (rr < R) & (2*y >= q) & (y < fh+7+.8*s.b2[S_]); s.air[S_] |= a; s.dalle[S_] |= (rr < R) & (rr >= R-4.4) & (2*y+1 == q); s.coeur[S_] |= a & (rr > R-3.6) & (rr < R-1.2) & (2*y < q+7); s.eau[S_] |= (rr < R-4.4) & (y <= fb) & (y >= fb-2); s.plein[S_] |= (rr < R+1.6) & (2*y < q-1) & (y >= fb-4) & ~((rr < R-4.4) & (y >= fb-2)); p = lambda t: (x+np.cos(sens*(t+t0))*(R-2.2), z+np.sin(sens*(t+t0))*(R-2.2)); return p(.02), p(2*np.pi*.985)
    # ------------------------------------------------------------ le plan
    def plan(s):
        s.AB = s.courbe((-284, -378), (-272, -322), .10); s.abime(); P_ = s.pose
        s.mont = dict(doline=P_("doline", -309, -302, 1, 10, 9, 12, f=78, genre="doline", anneau=True), camp=P_("camp", -214, -350, 1, 9, 8, 8, f=80, genre="camp"), cascade=P_("cascade", -228, -296, 1, 11, 9, 11, f=80, genre="cascade", anneau=True),
            champi=P_("champignons", -388, -286, 2, 15, 12, 14, f=57, an=.3, genre="champi"), fossile=P_("fossile", -240, -290, 2, 21, 11, 13, f=57, genre="fossile", anneau=True), nid=P_("nid", -232, -374, 2, 10, 9, 8, f=58, genre="nid"),
            lac=P_("lac", -322, -290, 3, 21, 15, 15, f=37, an=.25, genre="lac", anneau=True), geode=P_("geode", -232, -344, 3, 11, 12, 14, f=37, genre="geode"), temple=P_("temple", -396, -336, 3, 14, 14, 13, f=36, genre="temple"),
            forge=P_("fournaise", -250, -318, 4, 17, 15, 17, f=17, genre="forge", anneau=True), coeur=P_("coeur", -350, -344, 4, 13, 12, 14, f=17, genre="coeur")); s.trous = []
        for et, x, z, sens, t0 in ((1, -272, -282, 1, .4), (1, -238, -326, -1, 2.2), (2, -322, -388, 1, 2.6), (2, -212, -324, -1, 3.4), (3, -308, -356, -1, 1.2), (3, -290, -276, 1, 4.)):
            fh, fb = ETAGES[et][0], ETAGES[et+1][0]; s.permis(x, z, fb-3, 13, fh-fb+13) or print("  gouffre impossible", x, z); s.salles += [Salle("gouffre", x, z, f, 9.4, 9.4, 9, e_, genre="gouffre") for f, e_ in ((fh, et), (fb, et+1))]; u = lambda t: (x+np.cos(t0+sens*t)*12.2, z+np.sin(t0+sens*t)*12.2)
            a, b = s.bout("haut", *u(.12), fh, et), s.bout("bas", *u(5.78), fb, et+1); a.genre = b.genre = "bout"; s.salles += [a, b]; s.trous.append((x, z, fh, fb, sens, sens*t0, a, b))
        s.grille(); print("labyrinthe :", len(s.salles), "salles", {e: sum(q.et == e for q in s.salles) for e in ETAGES})
        for et in ETAGES: s.reseau(et)
        for x, z, fh, fb, sens, t0, a, b in s.trous: s.spirale(x, z, fh, fb, sens, t0); s.boyaux.append(dict(a=a, b=b, L=None))
        s.liens()
    def reseau(s, et):
        """Un vrai labyrinthe : un arbre tire au hasard en profondeur (de longs detours, des culs-de-sac), puis quelques boucles."""
        L = [q for q in s.salles if q.et == et and q.genre != "gouffre"]; P_ = np.array([(q.x, q.z) for q in L]); T_ = Delaunay(P_).simplices; E_ = {tuple(sorted((int(a[i]), int(a[j])))) for a in T_ for i, j in ((0, 1), (1, 2), (0, 2))}; lg = lambda e: float(np.hypot(*(P_[e[0]]-P_[e[1]]))); E_ = sorted((e for e in E_ if lg(e) < 62), key=lg); mort, vois = set(), {i: [] for i in range(len(L))}
        for a, b in E_: vois[a].append(b); vois[b].append(a)
        fait, vu, n = set(), {0}, 0; pile = [0]
        while pile:
            a = pile[-1]; C_ = [b for b in vois[a] if b not in vu and (a, b) not in mort]
            if not C_: pile.pop(); continue
            b = min(C_, key=lambda b: np.hypot(*(P_[a]-P_[b]))*s.r.uniform(.7, 1.6))
            if s.relie(L[a], L[b]): vu.add(b); fait.add(tuple(sorted((a, b)))); pile.append(b)
            else: mort |= {(a, b), (b, a)}
        for e in E_:
            if e not in fait and e not in mort and lg(e) < 50 and s.r.random() < .55 and s.relie(L[e[0]], L[e[1]]): n += 1
        print(f"  etage {et} : {len(vu)} salles reliees sur {len(L)}, {len(fait)} boyaux, {n} boucles"); s.seules = [q for i, q in enumerate(L) if i not in vu]; s.salles = [q for q in s.salles if q not in s.seules]
    # ------------------------------------------------------------ d'un etage a l'autre
    def bout(s, n, x, z, f, et, **k): q = Salle(n, x, z, f, 1.6, 1.6, 4, et, **k); return q
    def vers(s, A, et, dmin, sauf=(), n=1, **k):
        """Relie A a la salle la plus proche de cet etage que la roche permet d'atteindre."""
        ok = []
        for q in sorted((q for q in s.salles if q.et == et and q is not A and q.genre not in ("gouffre", "bout")), key=lambda q: np.hypot(q.x-A.x, q.z-A.z)):
            d = np.hypot(q.x-A.x, q.z-A.z)
            if d < dmin or d > 75: continue
            if s.relie(A, q, sauf, **k): ok.append(q)
            if len(ok) >= n: break
        return ok
    def liens(s):
        # les trois entrees, depuis la mine : la grande bouche de la caverne, la branche condamnee, la galerie noyee
        for n, x, z, f, et, dm, k in (("bouche", -350, -359, MINE_Y, 1, 16, dict(large=3.6, n=2, ray=28.)), ("branche", -349, -327, MINE_Y, 1, 16, dict(large=1.9)), ("noyee", -372, -360, 69, 2, 24, dict(large=2., tors=.5, essais=60, pente=.5, ray=17.))):
            ray = k.pop("ray", 11.); s.perce.append((x, f+2, z, ray)); A = s.bout(n, x, z, f, et); A.genre = "entree"; r = s.vers(A, et, dm, ((x, f, z, ray),), **k); print("  entree", n, "->", [q.n for q in r]); r and s.__dict__.setdefault("entrees", []).append(A)
        # les puits de mine : une echelle, la ou un boyau passe au-dessus d'un autre
        s.puits = []
        for et, n in ((1, 1), (2, 3), (3, 2)):
            H_, B_ = [[(b, k) for b in s.boyaux if b["L"] is not None and b["a"].et == b["b"].et == e_ for k in range(8, len(b["L"])-8, 3) if b["a"].e(*b["L"][k]) > 1.5 and b["b"].e(*b["L"][k]) > 1.5] for e_ in (et, et+1)]; pb = np.array([b["L"][k] for b, k in B_]); ordre = s.r.permutation(len(H_)); c = 0
            for o in ordre:
                b, k = H_[o]; d = np.hypot(*(pb-b["L"][k]).T); j = int(d.argmin())
                if d[j] > 1.6 or c >= n or any(np.hypot(*(b["L"][k]-np.array(w[:2]))) < 40 for w in s.puits): continue
                b2, k2 = B_[j]; s.puits.append((*b["L"][k], int(b["q"][k]), int(b2["q"][k2]), b["L"][k+1]-b["L"][k-1], b2["L"][k2+1]-b2["L"][k2-1])); c += 1; s.boyaux.append(dict(a=b["a"], b=b2["a"], L=None))
        print("  puits", [(round(float(w[0])), round(float(w[1])), w[2]//2, w[3]//2) for w in s.puits])
    # ------------------------------------------------------------ la taille : tout ce qui est calcule passe dans l'ile
    def taille(s):
        roc = np.zeros(65536, bool); roc[[i for i, n in enumerate(PAL) if n in (RG, RS, RM, TM, *PG) or n.startswith(("o:roc_gris_dalle", "o:terre_mine_dalle"))]] = True; roc[:2] = True; perce = np.zeros(s.sh, bool)
        for x, y, z, r in s.perce: perce |= np.hypot(np.hypot(s.X-x, s.Z-z), 1.6*(s.Y-y)) < r
        s.ok = (~s.interdit | perce & roc[s.R]) & (s.Y <= s.haut[..., None]+2); C_ = [q for q in s.salles if q.genre not in ("gouffre", "bout", "entree")]; [s.voute(q) for q in C_]; s.air &= ~s.plein
        ab0 = s.ab & ~s.plein
        # le coeur des passages : trois blocs de haut, un sol sous les pieds ; au-dessus du vide, des planches
        N_ = [b for b in s.boyaux if b["L"] is not None]; K = []
        for b in N_:
            o = (b["S"][0].start, b["S"][1].start); i, j = np.nonzero(b["d"] < 2.75); K.append((b, i+o[0], j+o[1], b["d"][i, j], b["Q"][i, j]))
        for b, i, j, d, q in K:
            m = d < 1.45
            for h in range(4): k = q//2+h-YB; g = m if h < 3 else d < .9; s.air[i[g], j[g], k[g]] = True; s.plein[i[g], j[g], k[g]] = False
        s.pl, s.pd = np.zeros(s.sh, bool), np.zeros(s.sh, bool); s.libre = np.zeros(s.sh, bool)
        for b, i, j, d, q in K:
            k = q//2-1-YB; dessous = lambda n: s.air[i, j, k-n] | s.eau[i, j, k-n]; vide = dessous(0) & dessous(1) & (dessous(2) | s.eau[i, j, k-1]); imp = q % 2 == 1; m = d < 1.45
            g = m & ~vide; s.air[i[g], j[g], k[g]] = False; s.eau[i[g], j[g], k[g]] = False; s.dalle[i[g], j[g], k[g]+1] = imp[g]; h = m & ~vide & (q % 2 == 1)
            if (vide & m).any():   # un pont : cinq de large, des garde-corps
                g = vide & (d < 2.5); s.pl[i[g & ~imp], j[g & ~imp], k[g & ~imp]] = True; s.pd[i[g & imp], j[g & imp], k[g & imp]+1] = True
                for h in range(1, 5): kk = k[g]+h+imp[g]; s.air[i[g], j[g], kk] = True; s.dalle[i[g], j[g], kk] = False
            g = d < 1.9
            for h in range(0, 4): s.libre[i[g], j[g], np.minimum(k[g]+1+h, s.sh[2]-1)] = True
        for (x, z, qh, qb, th, tb) in s.puits: s.puits_(x, z, qh, qb, th, tb)
        s.libre |= s.coeur; s.air &= s.ok; s.eau &= s.ok
        # l'eau et la lave des grandes salles
        for C in C_:
            e = C.e(s.X[:, :, 0], s.Z[:, :, 0]); g = e+.07*s.b2[:, :, C.f-YB]
            if C.genre in ("lac", "doline", "cascade"):
                R0, P_ = dict(lac=(.72, 6), doline=(.50, 4), cascade=(.58, 4))[C.genre]
                for n in range(P_): m = g < R0*np.sqrt(1-(n/P_)**2)-(.02*n); k = C.f-n-YB; m &= ~s.interdit[:, :, k]; s.air[:, :, k] &= ~m; s.eau[:, :, k] |= m
            if C.genre == "forge":
                for n in range(3): m = g < .60*np.sqrt(1-(n/3.4)**2); k = C.f-n-YB; s.lave[:, :, k] |= m
        s.eau &= ~s.pl; s.lave &= ~s.pl; s.air &= ~(s.eau | s.lave); s.dalle &= s.ok & ~(s.eau | s.lave); s.eau &= ~s.pl; s.lave &= ~s.pl
        # la doline s'ouvre sur le ciel
        C = s.mont["doline"]; i, j, _ = s.i(C.x, 10, C.z)
        for a in range(-9, 10):
            for b in range(-9, 10):
                h = s.H[i+a, j+b]; y = np.arange(C.f+6, h+1); g = np.hypot(a, b)+.9*s.b3[i+a, j+b, np.minimum(y-YB, s.sh[2]-1)] < 4.6+.09*(y-C.f-6); s.air[i+a, j+b, y[g]-YB] = True; s.ok[i+a, j+b, y-YB] = True
        I0, J0 = C.x-X0, C.z-Z0
        for a in range(-9, 10):   # rien ne flotte au-dessus du trou
            for b in range(-9, 10):
                if np.hypot(a, b) < 7.6: y = int(H[I0+a, J0+b])+1-Y0; c = V[I0+a, J0+b, y:y+34]; c[c > 1] = 1
        # --- la roche autour
        vide = s.air | s.eau | s.lave; coque = nd.binary_dilation(vide, np.ones((3, 3, 3)), 2) & ~vide & (s.R == 0) & (s.Y <= s.H[..., None]); n = s.b4*.8+s.b2*.5; prof = (62-s.Y)/46.; m = np.where(n > 1.05-np.clip(prof, 0, 1)*.9, 1, np.where((s.b3+.3*s.b1 > 1.15) & (s.Y > 30), 2, 0)); T_ = np.array([pid(RG), pid(RS), pid(RM)])
        s.R[coque] = T_[m[coque]]; s.R[s.air & (s.R != 1)] = 1; s.R[s.eau] = pid("water"); s.R[s.lave] = pid("lava"); s.solide = ~(s.air | s.eau | s.lave)
        # le sol battu, la roche nue par plaques ; les filons
        bas = np.zeros(s.sh, bool); bas[..., :-1] = s.solide[..., :-1] & s.air[..., 1:]; neuf = coque | np.isin(s.R, [pid(RG), pid(RS), pid(RM)]) & ~s.occ; s.sol = bas & neuf; loin = nd.binary_dilation(s.libre, np.ones((3, 3, 1)), 3); s.R[s.sol & (s.b3+.5*s.b2 < .55) & (loin | ~s.ab)] = pid(TM); s.R[s.sol & s.ab & ~loin & (s.b2 > .5)] = pid(RM)
        bord = nd.binary_dilation(s.air) & coque & ~s.sol; w = s.b2+.45*s.b1; g = bord & (w > 1.95); s.R[g] = np.array([pid(q) for q in PG])[s.r.choice(4, int(g.sum()), p=[.38, .24, .24, .14])]
        d = s.dalle & s.air; d[..., 1:] &= s.solide[..., :-1]; u = np.zeros(s.sh, np.int64); u[..., 1:] = s.R[..., :-1]; s.R[d] = np.where(u[d] == pid(TM), pid(dal(TM)), np.where(u[d] == pid(RS), pid(dal(RS)), np.where(u[d] == pid(RM), pid(dal(RM)), pid(dal(RG))))); s.dalle = d
        # les ponts
        s.R[s.pl] = pid(VX); s.R[s.pd] = pid(dal(VX)); tab = s.pl | s.pd; n = 0
        for i, j, k in np.argwhere(tab):
            h = [f for f, (a, b) in (("e", (1, 0)), ("w", (-1, 0)), ("s", (0, 1)), ("n", (0, -1))) if not any(s.solide[i+a, j+b, k+t] or tab[i+a, j+b, k+t] for t in (-1, 0, 1))]; k2 = k+(0 if s.pd[i, j, k] else 1)
            if not h or s.R[i, j, k2] not in (1, pid(dal(VX))): continue
            k2 = k+1; n += 1; coin = len(h) > 1 or (i+j) % 4 == 0; s.R[i, j, k2] = pid(VG if coin else ob("garde_corps_vieux", COTE[h[0]][2])); coin and n % 5 == 0 and s.R[i, j, k2+1] == 1 and s.R.__setitem__((i, j, k2+1), pid(LAN)); s.pd[i, j, k] and s.R.__setitem__((i, j, k), pid(VX))
        print("labyrinthe taille :", int(s.air.sum()), "cases de vide,", int(tab.sum()), "de ponts,", sum(len(b["L"]) for b in N_)//2, "blocs de galeries")
    def puits_(s, x, z, qh, qb, th, tb):
        """Un puits et son echelle, au bord des deux passages."""
        t = np.array(tb)/max(1e-6, np.hypot(*tb)); best = None
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):   # l'echelle est contre la paroi du cote (dx, dz), loin du milieu
            n = abs(dx*t[0]+dz*t[1])+.5*abs((np.array((dx, dz))@np.array(th))/max(1e-6, np.hypot(*th))); best = min(best or (9,), (n, dx, dz))
        _, dx, dz = best; i, j, _ = s.i(x, 10, z); i, j = i+2*dx, j+2*dz; kh, kb = (qh+1)//2-YB, (qb+1)//2-YB; f = {(1, 0): "west", (-1, 0): "east", (0, 1): "north", (0, -1): "south"}[(dx, dz)]; px, pz = abs(dz), abs(dx)
        for k in range(kb, kh+3):
            for u in (-1, 0, 1):
                for v in (0, -1) if k < kb+3 or k >= kh else (0,): s.air[i+u*px+v*dx, j+u*pz+v*dz, k] = True
            s.air[i, j, k] = True; s.plein[i, j, k] = False
            for u in (-1, 0, 1): s.air[i+u*px+dx, j+u*pz+dz, k] = False; s.eau[i+u*px+dx, j+u*pz+dz, k] = False
        for u in (-1, 0, 1):
            for v in (0, -1): s.air[i+u*px+v*dx, j+u*pz+v*dz, kb-1] = False; s.dalle[i+u*px+v*dx, j+u*pz+v*dz, kb] = False
        for u in (-1, 1): s.air[i+u*px, j+u*pz, kh-1] = False; s.dalle[i+u*px, j+u*pz, kh] = False
        for v in (-1, -2, -3): s.air[i+v*dx, j+v*dz, kh-1] = False; s.air[i+v*dx, j+v*dz, kh:kh+3] = True; s.dalle[i+v*dx, j+v*dz, kh] = False; s.dalle[i+v*dx, j+v*dz, kh-1] = False
        s.objets += [(i, k, j, f"ladder[facing={f}]") for k in range(kb, kh+1)]; s.libre[i-2:i+3, j-2:j+3, kb:kb+3] = True; s.libre[i-2:i+3, j-2:j+3, kh-1:kh+3] = True
    # ------------------------------------------------------------ ce qui y pousse, ce qu'on y a laisse
    def met(s, i, j, k, st, sur=(1,)):
        if s.dans(i, j, k) and s.R[i, j, k] in sur and not s.libre[i, j, k]: s.R[i, j, k] = pid(st); return True
        return False
    def zone(s, C, m=1.18): return (C.e(s.X, s.Z) < m) & (s.Y > C.f-4) & (s.Y < C.f+C.h+5)
    def poses(s):   # les cases ou un objet tient debout, celles ou il pend, et la hauteur libre
        vide = s.R == 1; plein = np.isin(s.R, s.ROCS); d = np.zeros(s.sh, bool); d[..., 1:] = plein[..., :-1]; h = np.zeros(s.sh, bool); h[..., :-1] = plein[..., 1:]; return vide & d & s.air & ~s.libre, vide & h & s.air & ~s.libre
    def seme(s, m, L, part, sens=True):
        """Des objets semes sur ces cases. L : (nom, poids)."""
        g = np.argwhere(m & (s.r.random(s.sh) < part)); w = np.array([q for _, q in L], float); t = s.r.choice(len(L), len(g), p=w/w.sum())
        for (i, j, k), u in zip(g, t): n = L[u][0]; s.R[i, j, k] = pid(n if "[" in n or ":" not in n else n+f"[facing={'north' if 'champignon' in n or 'fleurs' in n else NSEW[int(s.r.integers(4))]}]")
    def cone(s, i, j, k, h, r, sens=1, st=None, bout=None):
        """Une grande concretion : des etages de roche qui s'amincissent, une pointe au bout."""
        st = st or RG; der = None
        for t in range(h):
            q = r*(1-t/h)**1.25+.25
            for a in range(-3, 4):
                for b in range(-3, 4):
                    if np.hypot(a, b) <= q and s.dans(i+a, j+b, k+sens*t) and s.R[i+a, j+b, k+sens*t] == 1 and not s.libre[i+a, j+b, k+sens*t]: s.R[i+a, j+b, k+sens*t] = pid(st); der = t
        if der is not None and s.R[i, j, k+sens*(der+1)] == 1: s.met(i, j, k+sens*(der+1), bout or ("o:roc_stalagmite_a[facing=north]" if sens > 0 else "o:roc_stalactite_a[facing=north]"))
    def libre_rond(s, i, j, k, r, h): return not s.libre[max(0, i-r):i+r+1, max(0, j-r):j+r+1, k:k+h].any()
    def places(s, C, n, e0, e1, ecart, r, h=6):
        """Des points du sol d'une salle, a cette distance du milieu, loin les uns des autres et des passages."""
        o = []; m = s.zone(C); m &= (s.R == 1) & s.air; m[..., 1:] &= np.isin(s.R[..., :-1], s.ROCS); e = C.e(s.X, s.Z); g = np.argwhere(m & (e >= e0) & (e <= e1))
        for i, j, k in s.r.permutation(g) if len(g) else ():
            if len(o) >= n: break
            if all(np.hypot(i-a, j-b) >= ecart for a, b, _ in o) and s.libre_rond(i, j, k, r, h): o.append((int(i), int(j), int(k)))
        return o
    def decor(s):
        s.ROCS = [pid(q) for q in (RG, RS, RM, TM, *PG, "o:mousse_sol", "o:mousse_roc", "o:terre_seche", "blackstone", "smooth_basalt", DF, PF, "o:pierre_fort_moussue")]; s.p = P(0, 0, 0, 0); M_ = s.mont; r = s.r
        for n in ("champi", "fossile", "nid", "camp", "geode", "temple", "lac", "cascade", "doline", "forge", "coeur"): getattr(s, "d_"+n)(M_[n])
        s.bois(); s.route(); s.impasses()
        # partout : les concretions, les gravats, un peu de vie
        sol, plafond = s.poses(); hm = np.zeros(s.sh, np.int16)
        for t in range(1, 12): hm[..., :-t] += (s.R[..., t:] == 1) & (hm[..., :-t] == t-1)
        g = np.argwhere(sol & (hm >= 7) & (r.random(s.sh) < .010)); g = g[r.permutation(len(g))][:90]
        for i, j, k in g:
            if s.libre_rond(i, j, k, 2, 5): t = int(r.integers(2, 6)); s.cone(i, j, k, t, r.uniform(.8, 2.)); s.cone(i, j, k+int(hm[i, j, k]), int(r.integers(1, 5)), r.uniform(.6, 1.7), -1)
        sol, plafond = s.poses(); am = s.b3 > .3
        s.seme(plafond, [("o:roc_stalactite_a", 3), ("o:roc_stalactite_b", 4), ("o:roc_stalactite_c", 3)], np.where(am, .15, .035)); s.seme(sol, [("o:roc_stalagmite_a", 2), ("o:roc_stalagmite_b", 4), ("o:roc_stalagmite_c", 3)], np.where(am, .07, .015)); sol, plafond = s.poses()
        s.seme(sol, [("o:gravats_1", 4), ("o:gravats_2", 4), ("o:gravats_3", 4), ("o:pierre_tombee_1", 2), ("o:pierre_tombee_2", 2), ("o:pierre_tombee_3", 2)], .035); sol, plafond = s.poses(); hum = (s.b4 > .9) & (s.Y < 66); s.seme(sol & hum, [("o:champignons_lueur", 5), ("o:grand_champignon_lueur", 1), ("o:champignons_beiges", 2)], .09)
        pres = nd.binary_dilation(np.isin(s.R, [pid(q) for q in PG]), np.ones((3, 3, 3)), 1); sol, plafond = s.poses(); s.seme(sol & pres, [("o:aiguilles_or_c", 4), ("o:aiguilles_or_b", 2)], .10); s.seme(plafond & pres, [("o:aiguilles_or_pend", 1)], .07); s.seme(plafond & (s.Y > 70), [("hanging_roots", 1)], .06)
        for i, k, j, st in s.objets: s.R[i, j, k] = pid(st)
        u = np.zeros(s.sh, np.int64); u[..., 1:] = s.R[..., :-1]   # chaque demi-marche prend la matiere du sol qui la porte
        for a, b in (("o:mousse_sol", "o:mousse_sol"), ("o:mousse_roc", RM), ("o:gazon_feuilles_roc", RM), ("o:terre_seche", "o:terre_seche"), ("blackstone", "blackstone"), ("smooth_basalt", RS), (DF, DF), (PF, PF)): s.R[s.dalle & (u == pid(a)) & np.isin(s.R, [pid(dal(q)) for q in (RG, RS, RM, TM)])] = pid(dal(b))
        import morts
        for C in [q for q in s.salles if q.genre is None and q.et > 1][::7]+[M_["camp"], M_["temple"]]: morts.mort(("ossements", "assis", "recroqueville", "plastron", "accoude", "sanglier")[int(r.integers(6))], int(C.x), C.f+1, int(C.z), None, int(C.ax*.8)+1)
        for C in s.salles:
            if C.genre not in ("gouffre", "entree", "bout"): LOGIS.append(("labyrinthe "+(C.genre or C.n), int(round(C.x)), C.f+1, int(round(C.z)), int(max(C.ax, C.az)*.9) if C.anneau else 3))
    def d_champi(s, C):
        """La foret de champignons : des chapeaux turquoise hauts comme des arbres, un tapis de mousse."""
        z = s.zone(C); g = z & s.sol & np.isin(s.R, [pid(q) for q in (RG, RS, RM, TM)]); s.R[g & (s.r.random(s.sh) < .86)] = pid("o:mousse_sol")
        for i, j, k in s.places(C, 11, 0, .92, 5.2, 1, 3):
            h = int(s.r.integers(3, 9)); n = next((t for t in range(1, 14) if not s.dans(i, j, k+t) or s.R[i, j, k+t] != 1), 14); h = min(h, n-4)
            if h < 3: continue
            R_ = min(4.6, 1.7+h*.36); [s.R.__setitem__((i, j, k+t), pid("o:pied_lueur")) for t in range(h)]
            for a in range(-6, 7):
                for b in range(-6, 7):
                    d = np.hypot(a, b)
                    for y, r0, r1 in ((h-1, R_-.7, R_+.35), (h, 0, R_), (h+1, 0, R_*.74), (h+2, 0, R_*.36)):
                        if r0 <= d <= r1: s.met(i+a, j+b, k+y, "o:chapeau_lueur")
        sol, pl = s.poses(); s.seme(sol & z, [("o:champignons_lueur", 6), ("o:grand_champignon_lueur", 2), ("o:champignons_rouges", 1), ("o:champignons_beiges", 2)], .16); s.seme(pl & z, [("hanging_roots", 2), ("spore_blossom", 1)], .10)
    def d_fossile(s, C):
        """Le squelette d'un monstre des mers, couche la depuis que la montagne etait au fond de l'eau."""
        z = s.zone(C); s.R[z & s.sol & (s.b2 > -.3) & (s.R != 1)] = pid("o:terre_seche"); i0, j0, k0 = int(C.x)-XA, int(C.z)-ZA, C.f+1-YB; os_ = lambda a, b, y, n, f="east": s.R[i0+a, j0+b, k0+y] in (0, pid("water")) or s.R.__setitem__((i0+a, j0+b, k0+y), pid(f"o:monstre_{n}[facing={f}]"))
        for a in range(-16, 17):   # de la place pour lui, et un sol bien plat
            for b in range(-4, 5):
                for y in range(0, 7): s.R[i0+a, j0+b, k0+y] > 1 and y < 1+(abs(b) < 4)*6 and s.R.__setitem__((i0+a, j0+b, k0+y), 1)
        # l'echine : elle monte de la queue, court au-dessus des cotes, et replonge jusqu'au crane
        for t, a in enumerate(range(-16, -11)): os_(a, 0, 0, "queue_b" if t < 2 else "queue_a")
        for t in range(5): os_(-11+t, 0, t, "vertebre_pente", "east")
        for a in range(-6, 7): os_(a, 0, 5, "vertebre")
        for t in range(3): os_(7+t, 0, 4-t, "vertebre_pente", "west")
        for n, a in enumerate((-5, -3, -1, 1, 3, 5)):
            for g, f in ((1, "east"), (-1, "west")):
                if (n, g) == (4, -1): os_(a, g, 4, "cote_brisee", f); continue
                os_(a, g, 4, "cote_haut", f); os_(a, 2*g, 3, "cote_milieu", f); os_(a, 2*g, 1, "cote_bas", f)
        os_(11, 0, 1, "crane"); os_(14, 0, 1, "gueule"); s.libre[i0-17:i0+18, j0-5:j0+6, k0+1:k0+8] = True
        sol, pl = s.poses(); s.seme(sol & z, [("o:ossements", 2), ("o:squelette_ossements[facing=north,tapis=false]", 0), ("o:gravats_2", 3)], .06)
    def d_nid(s, C):
        """Le nid : des toiles du sol au plafond."""
        z = s.zone(C, 1.35); sol, pl = s.poses(); mur = nd.binary_dilation(s.solide, np.ones((3, 3, 3))) & (s.R == 1) & s.air & ~s.libre & z; s.R[mur & (s.b1 > .35) & (s.r.random(s.sh) < .55)] = pid("cobweb")
        for i, j, k in s.places(C, 5, .5, .95, 4, 1, 2): [s.met(i, j, k+t, "cobweb") for t in range(int(s.r.integers(2, 7)))]; s.met(i+1, j, k, "o:ossements[facing=east]")
    def d_camp(s, C):
        """Le camp des perdus : ils ont cherche la sortie longtemps."""
        L = ["o:paillasse[facing=north]", "o:caisse_cassee[facing=east]", "o:tonneau_fort[facing=north]", "o:caisse_fort[facing=south]", "o:table_cassee[facing=west]", "o:journal_mineur[facing=north]", "o:seau_minerai[facing=north]", "o:corde_lovee[facing=north]", "o:pioche_sol[facing=east]", "o:chaise_renversee[facing=south]", "o:tas_charbon[facing=north]", "@mine[facing=south]"]
        for (i, j, k), n in zip(s.places(C, len(L), .15, .8, 2.3, 0, 2), L): s.met(i, j, k, n)
        for i, j, k in s.places(C, 2, .0, .6, 6, 0, 2): s.R[i, j, k] = pid(PF); s.R[i, j, k+1] = pid(LAN)
    def d_geode(s, C):
        """La geode : les parois ne sont plus que de l'or."""
        z = s.zone(C, 1.3); b = z & ~s.sol & nd.binary_dilation(s.air) & np.isin(s.R, [pid(q) for q in (RG, RS, RM)]) & ~s.occ; g = b & (s.b2+.5*s.b1 > -.25); s.R[g] = np.array([pid(q) for q in PG])[s.r.choice(4, int(g.sum()), p=[.16, .24, .28, .32])]
        for i, j, k in s.places(C, 9, .25, .95, 4, 1, 4): s.cone(i, j, k, int(s.r.integers(2, 5)), s.r.uniform(1., 1.9), 1, PG[3], "o:aiguilles_or_a[facing=north]")
        sol, pl = s.poses(); s.seme(sol & z, [("o:aiguilles_or_a", 3), ("o:aiguilles_or_b", 4), ("o:aiguilles_or_c", 4), ("o:tas_or_petit", 1)], .24); s.seme(pl & z, [("o:aiguilles_or_pend", 1)], .34)
    def d_temple(s, C):
        """Un sanctuaire englouti par la montagne, bien avant les mineurs."""
        p, y = s.p, C.f; PK = "o:pierre_fort_moussue"; e = C.e(s.X[:, :, 0], s.Z[:, :, 0]); k = y-YB; m = (e < .82) & np.isin(s.R[:, :, k], s.ROCS) & ((s.b2[:, :, k] > -.9) | (e < .4)); s.R[:, :, k][m] = pid(DF)
        for t in range(8):
            a = t*np.pi/4+.39; x, z = int(round(C.x+np.cos(a)*C.ax*.70)), int(round(C.z+np.sin(a)*C.az*.70)); i, j = x-XA, z-ZA
            if s.libre[i-2:i+3, j-2:j+3, k+1:k+4].any(): continue
            h = next((n for n in range(1, 16) if s.R[i, j, k+n] != 1), 15); RP.pilier(p, x, z, y+1, y+(h if t % 3 else 3+t % 4), 1, t % 3 != 0, PK if t % 2 else PF)
        x, z = int(C.x), int(C.z); g = [(a, b) for a in range(-3, 4) for b in range(-3, 4)]
        for a, b in g: i, j = x+a-XA, z+b-ZA; s.R[i, j, k] = pid(DF); q = max(abs(a), abs(b)); q <= 2 and not s.libre[i, j, k+1] and s.R.__setitem__((i, j, k+1), pid(PF if q < 2 else dal(PF)))
        [s.met(x-XA+a, z-ZA+b, k+2, n) for a, b, n in ((0, 0, "o:coffre_tresor[facing=south]"), (-1, 0, "@mine[facing=south]"), (1, 0, "o:tas_or[facing=north]"))]; [(s.met(x-XA+a, z-ZA+b, k+1, PF), s.met(x-XA+a, z-ZA+b, k+2, LAN)) for a in (-3, 3) for b in (-3, 3)]
        for (i, j, kk), n in zip(s.places(C, 7, .5, .95, 4, 0, 3), ("o:etendard_plante[facing=south]", "o:statue_brisee[facing=east]", "o:etendard_plante_b[facing=west]", "o:statue_brisee[facing=north]", "o:etendard_brise[facing=north]", "o:urne[facing=north]", "o:urne[facing=east]")): s.met(i, j, kk, n)
    def d_lac(s, C):
        """Le lac noir : une ile au milieu, un vieux ponton pour y aller."""
        k = C.f-YB; e = C.e(s.X[:, :, 0], s.Z[:, :, 0])+.05*s.b1[:, :, k]; W = pid("water")
        for n in range(-6, 2): m = e < .21-.05*n-(.06 if n > 0 else 0); m &= np.isin(s.R[:, :, k+n], (W, 1)); s.R[:, :, k+n][m] = pid(RG if n < 1 else TM); s.solide[:, :, k+n] |= m; s.air[:, :, k+n] &= ~m
        x0, z0 = C.x, C.z; best = max(((e_, a) for a in np.arange(0, 6.28, .1) for e_ in [-sum(s.R[int(round(x0+np.cos(a)*u))-XA, int(round(z0+np.sin(a)*u))-ZA, k] == W for u in np.arange(0, 24, .5))]), key=lambda q: q[0]); a = best[1]
        for u in np.arange(2, 24, .4):
            for w in (-.6, .6):
                i, j = int(round(x0+np.cos(a)*u-np.sin(a)*w))-XA, int(round(z0+np.sin(a)*u+np.cos(a)*w))-ZA
                if s.R[i, j, k] == W: s.R[i, j, k] = pid(VX); s.libre[i, j, k+1:k+3] = True
        i, j = int(round(x0))-XA, int(round(z0))-ZA; [s.met(i+u, j+v, k+2, n) for u, v, n in ((0, 0, "@mine[facing=south]"), (1, 0, "o:coffre_tresor[facing=south]"), (-1, 1, "o:tas_or[facing=north]"), (0, -2, "o:roc_stalagmite_a[facing=north]"), (2, 1, "o:champignons_lueur[facing=north]"), (-2, -1, "o:grand_champignon_lueur[facing=north]"))]
        sol, pl = s.poses(); z = s.zone(C); s.seme(sol & z, [("o:champignons_lueur", 4), ("o:grand_champignon_lueur", 1)], .07); g = np.argwhere(pl & z & (C.e(s.X, s.Z) < .8) & (s.r.random(s.sh) < .05)); [s.cone(i, j, kk, int(s.r.integers(2, 6)), s.r.uniform(.8, 1.9), -1) for i, j, kk in g[:26]]
    def chute(s, C, y1, larg=1):
        """Une chute d'eau : elle sort de la paroi, tout en haut, et tombe dans le bassin."""
        k = C.f-YB; W = pid("water"); F_ = pid("water[level=8]")
        for a in s.r.permutation(np.arange(0, 6.28, .15)):
            c, d = np.cos(a), np.sin(a); pas = [(int(round(C.x+c*u))-XA, int(round(C.z+d*u))-ZA) for u in np.arange(0, 20, .5)]; n = next((t for t, (i, j) in enumerate(pas) if s.solide[i, j, y1-YB]), None)
            if n is None or n < 4: continue
            i0, j0 = pas[n-2]; px, pz = int(round(-d)), int(round(c)); L = [(i0+t*px, j0+t*pz) for t in range(-larg, larg+1)]
            if any(s.libre[i, j, k+1:k+4].any() or s.solide[i, j, k+1:y1-YB].any() or s.occ[i-2:i+3, j-2:j+3, y1-YB-1:y1-YB+4].any() for i, j in L): continue
            for i, j in L:
                s.R[i, j, k+1:y1-YB+1] = F_; s.R[i, j, k] = W; u, v = i+int(round(c)), j+int(round(d)); u2, v2 = u+int(round(c)), v+int(round(d)); s.R[u, v, y1-YB] = W; s.R[u, v, y1-YB-1] = pid(RG); s.R[u2, v2, y1-YB-1:y1-YB+2] = pid(RG); s.R[u, v, y1-YB+1] = pid(RG); s.libre[i-1:i+2, j-1:j+2, k+1:y1-YB+2] = True
                for t in np.arange(0, 12, .5):   # le bassin vient jusqu'a elle
                    w = (int(round(i-c*t)), int(round(j-d*t)))
                    if s.R[w[0], w[1], k] == W and t > 1: break
                    if s.solide[w[0], w[1], k] and not s.libre[w[0], w[1], k+1]: s.R[w[0], w[1], k] = W; s.R[w[0], w[1], k+1] in (1,) or s.R.__setitem__((w[0], w[1], k+1), F_ if t < 1 else 1)
            return True
        print("  pas de place pour la chute", C.n); return False
    def d_cascade(s, C):
        s.chute(C, C.f+8, 1); z = s.zone(C); g = z & s.sol & np.isin(s.R, [pid(q) for q in (RG, RM, TM)]) & (s.b2 > -.2); s.R[g] = pid("o:mousse_roc"); sol, pl = s.poses(); s.seme(sol & z, [("o:champignons_beiges", 2), ("o:champignons_rouges", 1), ("fern", 3), ("o:champignons_lueur", 2)], .12); s.seme(pl & z, [("hanging_roots", 3), ("cave_vines[berries=true]", 1)], .14)
    def d_doline(s, C):
        """Le puits de jour : le toit s'est effondre, le ciel entre, l'automne aussi."""
        z = s.zone(C, 1.25); g = z & s.sol & np.isin(s.R, [pid(q) for q in (RG, RM, RS, TM)]); t = s.r.random(s.sh); s.R[g & (t < .55)] = pid("o:mousse_roc"); s.R[g & (t >= .55) & (t < .85)] = pid("o:gazon_feuilles_roc"); s.ROCS += [pid("o:gazon_feuilles_roc")]
        for a, b, n in ((0, 0, 1), (2, -1, 1), (-1, 2, 1), (-2, -2, 0)): RP.rais(s.p, C.x+a, C.z+b, C.f+17, C.f+1)
        for i, j, k in s.places(C, 4, .6, .95, 5, 1, 4): planter("buisson", i+XA, j+ZA, int(s.r.integers(0, 4)), y=k+YB)
        sol, pl = s.poses(); s.seme(sol & z, [("fern", 3), ("o:fleurs_braise", 1), *[(f"o:feuilles_tombees_{q}", 3) for q in (1, 2, 3)]], .34); s.seme(pl & z, [("hanging_roots", 3), ("cave_vines[berries=true]", 1), ("vine[up=true]", 0)], .18)
    def d_forge(s, C):
        """La fournaise : un lac de lave, des orgues de basalte, et l'or qui suinte."""
        z = s.zone(C, 1.3); k = C.f-YB; g = z & np.isin(s.R, [pid(q) for q in (RG, RS, RM, TM)]) & ~s.occ; t = s.b2+.4*s.b1; s.R[g & (t > .35)] = pid("blackstone"); s.R[g & (t < -.5)] = pid("smooth_basalt"); e = C.e(s.X[:, :, 0], s.Z[:, :, 0]); q = s.R[:, :, k]; L_ = pid("lava"); pr = nd.binary_dilation(q == L_) & (q != L_) & (q != 1); q[pr] = pid("blackstone")
        for i, j, kk in s.places(C, 46, .84, 1.15, 1.4, 0, 3): h = int(s.r.integers(1, 7)); [s.met(i, j, kk+t, "basalt[axis=y]") for t in range(h)]
        b = z & ~s.sol & nd.binary_dilation(s.air) & g & (s.b2 > .9); s.R[b] = np.array([pid(q) for q in PG])[s.r.choice(4, int(b.sum()))]
        for a in np.arange(0, 6.28, .9):   # des ilots
            i, j = int(round(C.x+np.cos(a)*C.ax*.34))-XA, int(round(C.z+np.sin(a)*C.az*.34))-ZA; [s.R.__setitem__((i+u, j+v, k), pid("blackstone")) for u in range(-1, 2) for v in range(-1, 2) if s.R[i+u, j+v, k] == L_ and s.r.random() < .8]; h = int(s.r.integers(1, 5)); [s.met(i, j, k+1+t, "basalt[axis=y]") for t in range(h)]
    def d_coeur(s, C):
        """Tout au fond : le coeur de la montagne."""
        z = s.zone(C, 1.25); b = z & ~s.sol & nd.binary_dilation(s.air) & np.isin(s.R, [pid(q) for q in (RG, RS, RM)]) & ~s.occ & (s.b2+.4*s.b1 > .7); s.R[b] = np.array([pid(q) for q in PG])[s.r.choice(4, int(b.sum()))]; i, j, k = int(C.x)-XA, int(C.z)-ZA, C.f+1-YB
        s.libre[i-3:i+4, j-3:j+4, k:k+6] = False; s.cone(i, j, k, 6, 3.1, 1, PG[3], "o:aiguilles_or_a[facing=north]")
        for a in range(8): s.cone(i+int(round(np.cos(a*.79)*4.4)), j+int(round(np.sin(a*.79)*4.4)), k, 1+a % 3, 1.1, 1, PG[2], "o:aiguilles_or_"+"ab"[a % 2]+"[facing=north]")
        for (i, j, kk), n in zip(s.places(C, 7, .55, .95, 4, 0, 2), ("@mine[facing=south]", "o:coffre_tresor[facing=west]", "o:tas_or[facing=north]", "@mine[facing=north]", "o:wagonnet_renverse[facing=east]", "o:tas_or[facing=east]", "o:caisse_lingots[facing=north]")): s.met(i, j, kk, n)
        for i, j, kk in s.places(C, 4, .6, .9, 7, 0, 2): s.met(i, j, kk, PF) and s.met(i, j, kk+1, LAN)
        sol, pl = s.poses(); s.seme(sol & z, [("o:aiguilles_or_b", 2), ("o:aiguilles_or_c", 4), ("o:tas_or_petit", 1)], .10); s.seme(pl & z, [("o:aiguilles_or_pend", 1)], .10)
    def autels(s):
        """Les trois autels du coeur d'or (les memes places que dans world/CoeurMine.java)."""
        for n, (x, y, z, f) in enumerate(((-240, 58, -290, "south"), (-396, 37, -336, "south"), (-346, 18, -344, "east"))): i, j, k = x-XA, z-ZA, y-YB; assert s.R[i, j, k-1] > 1, (x, y, z); s.R[i, j, k] = pid(f"o:autel_coeur[facing={f},lit=true,morceau={n}]"); s.R[i, j, k+1] = 1
    def bois(s):
        """Les vieux cadres des mineurs : serres pres de la mine, de plus en plus rares en descendant."""
        n = 0
        for b in s.boyaux:
            if b["L"] is None: continue
            pr = {1: .75, 2: .28, 3: .12, 4: .05}[b["a"].et] if b["a"].genre != "entree" else 1.; L, q, r_ = b["L"], b["q"], b["r"]; t = 8
            while t < len(L)-8:
                d = L[t+3]-L[t-3]; d = d/max(1e-6, np.hypot(*d)); x, z = np.rint(L[t]).astype(int); y = q[t]//2-1; i, j, k = x-XA, z-ZA, y-YB; ax = "b" if abs(d[1]) > .93 else "a" if abs(d[0]) > .93 else None; w = 3 if r_[t] > 3.1 else 2; u = (1, 0) if ax == "b" else (0, 1)
                if ax and q[t] % 2 == 0 and s.r.random() < pr and all(s.solide[i+g*w*u[0], j+g*w*u[1], k] and s.R[i+g*w*u[0], j+g*w*u[1], k+1] in (0, 1, pid(RG), pid(RS), pid(RM), pid(TM)) for g in (-1, 1)) and not s.occ[i-4:i+5, j-4:j+5, k:k+8].any() and not any(C.e(x, z) < 1.25 and abs(C.f-y) < 6 for C in s.salles):
                    h = 5; RP.RB = s.r; RP.cadre_(s.p, x, z, ax, y, h, w, "vieux", n % 3 == 0, s.r.random() < .4); n += 1; t += int(s.r.integers(12, 20))
                else: t += 2
        print("  cadres", n)
    def route(s):
        """De petits feux, sur une borne, tout le long du plus court chemin de la mine au coeur, et vers les grandes cavernes : qui les suit ne se perd pas."""
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import dijkstra
        N_ = {id(q): i for i, q in enumerate(s.salles+s.entrees)}; E = [(N_[id(b["a"])], N_[id(b["b"])], len(b["L"]) if b["L"] is not None else 40, b) for b in s.boyaux if id(b["a"]) in N_ and id(b["b"]) in N_]; n = len(N_); G = coo_matrix(([e[2] for e in E], ([e[0] for e in E], [e[1] for e in E])), (n, n)); D, pr = dijkstra(G, False, N_[id(s.entrees[0])], return_predecessors=True); ch = set()
        for q in s.mont.values():
            a = N_[id(q)]; np.isfinite(D[a]) or print("  sans chemin :", q.n)
            while pr[a] >= 0: ch.add(tuple(sorted((a, int(pr[a]))))); a = int(pr[a])
        s.dist = D; c = 0
        for a, b, _, B in E:
            if tuple(sorted((a, b))) not in ch or B["L"] is None: continue
            L, q = B["L"], B["q"]
            for t in range(10, len(L)-6, 30):
                d = L[t+2]-L[t-2]; d = d/max(1e-6, np.hypot(*d)); f = False
                for g in (-1, 1):
                    for w in (2.2, 1.9, 2.7):
                        i, j = int(round(L[t][0]-d[1]*w*g))-XA, int(round(L[t][1]+d[0]*w*g))-ZA
                        for k in (q[t]//2-YB, q[t]//2-YB+1):
                            if not f and s.R[i, j, k] in (1, pid(dal(TM)), pid(dal(RG)), pid(dal(RS)), pid(dal(RM))) and s.solide[i, j, k-1] and s.R[i, j, k+1] == 1 and not (B["d"][i-B["S"][0].start, j-B["S"][1].start] < 1.5): s.R[i, j, k] = pid(PF); s.R[i, j, k+1] = pid(LAN); f = True; c += 1
        print("  feux le long du chemin :", c)
    def impasses(s):
        """Au fond des culs-de-sac : un coffre oublie, ou ce qu'il reste de ceux qui s'y sont perdus."""
        deg = {}
        for b in s.boyaux: deg[id(b["a"])] = deg.get(id(b["a"]), 0)+1; deg[id(b["b"])] = deg.get(id(b["b"]), 0)+1
        F_ = [q for q in s.salles if q.genre is None and deg.get(id(q), 0) <= 1]; c = 0
        for n, q in enumerate(F_):
            L = [["@mine[facing=south]", "o:tas_or_petit[facing=north]", "o:ossements[facing=east]"], ["o:wagonnet_renverse[facing=east]", "o:tas_or[facing=north]", "o:pioche_sol[facing=north]"], ["@mine[facing=east]", "o:caisse_cassee[facing=north]", "o:tonneau_casse[facing=north]"], ["o:paillasse[facing=north]", "o:seau[facing=north]", "o:journal_mineur[facing=north]", "o:ossements[facing=north]"]][n % 4]; c += n % 2 == 0
            for (i, j, k), o in zip(s.places(q, len(L), 0, .95, 1.6, 0, 2), L): s.met(i, j, k, o)
        print("  culs-de-sac", len(F_), "coffres", c)
L_ = None
def tout():
    global L_; etat = RP.RB.bit_generator.state; L_ = Labyrinthe(); L_.plan(); L_.taille(); L_.decor(); L_.autels(); RP.RB.bit_generator.state = etat
