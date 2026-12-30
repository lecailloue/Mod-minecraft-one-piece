"""Les deux grandes grottes d'Elyshimasi. La grotte de cristal traverse la montagne : on y entre derriere la grande chute, on en sort au-dessus de la cote nord.
La grotte bleue passe sous la crete de la crique blanche ; son toit s'est effondre au-dessus du lac. Dans chaque colonne le vide n'a qu'un sol et qu'un plafond."""
from ruines import *
from noise3 import bruit
RG_ = np.random.default_rng(2301); LIEUX_G = {}
DALLES = {n: pid(dal(n)) for n in ("o:falaise_grise", "o:falaise_claire")}
class Grotte:
    def __init__(s, x0, z0, x1, z1, g):
        s.x0, s.z0, s.g = x0, z0, g; s.s = (slice(x0-X0, x1-X0), slice(z0-Z0, z1-Z0)); s.X, s.Z = X[s.s], Z[s.s]; f = s.X.shape; s.F = np.full(f, 1e3); s.C = np.full(f, -1e3); s.M = np.zeros(f, bool); s.PAS = np.zeros(f, bool); s.LAC = np.zeros(f, bool); s.yl = -99
        s.n1 = noise(s.X/6.5, s.Z/6.5, g)+.45*noise(s.X/2.8, s.Z/2.8, g+1); s.n2 = noise(s.X/13., s.Z/13., g+2)
    def salle(s, x, z, rx, rz, y, haut):
        """Une salle : son contour ondule, son plafond en voute."""
        d = np.hypot((s.X-x)/rx, (s.Z-z)/rz)*(1+.13*s.n2+.07*s.n1); m = d < 1; k = np.sqrt(np.clip(1-d*d, 0, 1)); s.F = np.where(m, np.minimum(s.F, y+1.1*s.n1+2.6*np.clip(d-.72, 0, 1)*6*(s.n2+.35)), s.F); s.C = np.where(m, np.maximum(s.C, y+3.5+(haut-3.5)*k**.8+2.4*s.n1), s.C); s.M |= m; return d
    def lac(s, x, z, rx, rz, yl, prof):
        """Un lac : l'eau a la hauteur yl, le fond en cuvette."""
        d = np.hypot((s.X-x)/rx, (s.Z-z)/rz)*(1+.16*s.n2+.09*s.n1); m = s.M & (d < 1); s.F = np.where(m, yl-.6-prof*np.sqrt(np.clip(1-d, 0, 1))+.5*s.n1, np.where(s.M & (d < 1.35), np.maximum(s.F, yl+.6+(d-1)*4), s.F)); s.LAC |= m; s.yl = yl
    def galerie(s, pts, w=2.6, haut=6.5, marche=1.7):
        """Une galerie le long de points (x, z, y) ; au milieu, un chemin qui monte par demi-marches ; il passe aussi au travers des salles."""
        from scipy.spatial import cKDTree
        P_ = np.array(pts, float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(P_[:, :2], axis=0).T))]; t = np.arange(0, l[-1]+.01, .5); C = np.stack([np.interp(t, l, P_[:, i]) for i in range(3)], 1); q = np.pad(C, ((30, 30), (0, 0)), "reflect", reflect_type="odd"); C = np.stack([nd.gaussian_filter1d(q[:, i], 5) for i in range(3)], 1)[30:-30]
        d, j = cKDTree(C[:, :2]).query(np.stack([s.X, s.Z], -1)); y = C[j, 2]; yp = np.rint(y*2)/2; e = d/(w*(1+.28*s.n2+.16*s.n1)+.6); m = (e < 1) | (d < marche+.3); k = np.sqrt(np.clip(1-e*e, 0, 1)); pas = d < marche+.35*s.n1
        s.C = np.where(m, np.maximum(s.C, yp+3.2+(haut-3.2)*k**.7*(1+.22*s.n2)+.9*s.n1*(k > .3)), s.C); f = np.clip((d-marche)/4., 0, 1); f = f*f*(3-2*f); dedans = s.M & ~s.LAC; s.F = np.where(pas, yp, np.where(m & ~s.M, y+.4+.9*np.clip(e, 0, 1)*(s.n1+.4), np.where(dedans & (d < marche+4), yp*(1-f)+s.F*f, s.F))); s.M |= m; s.PAS |= pas & m; s.LAC &= ~pas; s.C = np.where(pas, np.maximum(s.C, yp+3.6), s.C)
    def tailler(s, roches, sols, sol_lac, puits=None, ciel=2):
        """Creuse le vide, habille les parois de pierres melangees. puits : (x, z, rayon) ou le toit est ouvert jusqu'au ciel. Une colonne dont le plafond affleure (a moins de « ciel » blocs) s'ouvre."""
        h = H[s.s]; v = V[s.s]; f = np.rint(s.F*2)/2; bas = np.floor(f).astype(int); demi = (f % 1 > 0) & s.PAS; haut = np.minimum(np.rint(s.C).astype(int), h); M_ = s.M & (haut > bas)
        s.ouvert = M_ & (np.rint(s.C) >= h-ciel); s.jour = np.zeros_like(M_)
        for x, z, r in ([puits] if puits and np.isscalar(puits[0]) else puits or ()): s.jour |= M_ & (np.hypot(s.X-x, s.Z-z)*(1+.16*s.n2+.12*s.n1) < r); s.ouvert |= s.jour
        s.bas, s.haut = bas, haut; plein = np.zeros(v.shape, bool); ny = np.arange(NY)+Y0; vide = M_[..., None] & (ny > bas[..., None]) & (ny <= np.where(s.ouvert, np.maximum(h+3, haut), haut)[..., None]); coque = nd.binary_dilation(vide, iterations=3) & ~vide & (ny <= h[..., None]) & (v == 0); i, k, y = np.nonzero(coque)
        b = bruit((i+s.x0)/5.5, y/3.6, (k+s.z0)/5.5, s.g)+.45*bruit((i+s.x0)/2.3, y/2., (k+s.z0)/2.3, s.g+3); R_ = np.array([pid(o) for o in roches]); v[i, k, y] = R_[np.clip((b*.62+.5)*len(R_), 0, len(R_)-1).astype(int)]; s.coque = coque
        v[vide] = 1; eau = vide & s.LAC[..., None] & (ny <= s.yl); v[eau] = 2; i, k = np.nonzero(M_); S_ = np.array([pid(o) for o in sols]); L_ = np.array([pid(o) for o in sol_lac]); q = s.n1[i, k]*.5+.5+.18*(rnd[s.s][i, k]-.5); so = np.where(s.LAC[i, k], L_[np.clip(q*len(L_), 0, len(L_)-1).astype(int)], S_[np.clip(q*len(S_), 0, len(S_)-1).astype(int)]); v[i, k, bas[i, k]-Y0] = so
        a, c = np.nonzero(demi & M_); v[a, c, bas[a, c]+1-Y0] = DALLES["o:falaise_grise"]; pas = s.PAS & M_ & ~demi; a, c = np.nonzero(pas); v[a, c, bas[a, c]-Y0] = np.where(rnd[s.s][a, c] < .72, pid("o:falaise_grise"), pid("o:gravier_ely")); s.V, s.vide, s.M = v, vide, M_
        a, c = np.nonzero(s.ouvert); a_ = h.copy(); nou = bas[a, c]; H[s.s][a, c] = nou; T[s.s][a, c] = v[a, c, bas[a, c]-Y0]; DEMI[s.s][a, c] = False; USED[s.s][a, c] = True; NUL[s.s][a, c] = True; U[s.s][a, c] = pid(roches[0]); NUL[s.s] |= nd.binary_dilation(s.ouvert, iterations=3); v[a, c, nou-Y0] = 0
        print("  grotte", s.g, "colonnes", int(M_.sum()), "cases vides", int(vide.sum()), "a ciel ouvert", int(s.ouvert.sum()))
    # ---- ce qu'on met dedans
    def ij(s, x, z): return int(round(x))-s.x0, int(round(z))-s.z0
    def sol(s, x, z): i, k = s.ij(x, z); return int(s.bas[i, k])
    def mets(s, x, y, z, bloc, force=False):
        i, k = s.ij(x, z); j = int(y)-Y0
        if 0 <= i < s.M.shape[0] and 0 <= k < s.M.shape[1] and 0 < j < NY and (force or s.V[i, k, j] in (1, 2)): s.V[i, k, j] = pid(bloc) if isinstance(bloc, str) else bloc; return True
        return False
    def geant(s, x, y, z, d, L, r, c):
        """Un cristal geant : un fut a six pans qui part de (x, y, z) dans la direction d, longueur L, et finit en pointe ; les bords en demi-blocs."""
        d = np.array(d, float); d /= np.linalg.norm(d); a = np.cross(d, (0, 1, .2)); a /= np.linalg.norm(a); b = np.cross(d, a); e, da, db, dt = pid(f"o:cristal_{c}"), pid(f"o:cristal_{c}_dalle[type=bottom]"), pid(f"o:cristal_{c}_dalle[type=top]"), None; m = int(L+r+3); o = np.array((x, y, z), float); g = np.arange(-m, m+1); A_, B_, C_2 = np.meshgrid(g, g, g, indexing="ij"); Q = np.stack([A_, B_, C_2], -1).reshape(-1, 3)
        def dans(p):
            t = p@d; u, w = np.abs(p@a), np.abs(p@b); rr = r*np.clip((L-t)/(L*.30), 0, 1); return (t > -3) & (t < L) & (np.maximum(u, u*.5+w*.866) < np.maximum(rr, .3))
        f0 = np.floor(o); bas_, haut_ = dans(Q+f0+(.0, -.25, 0)-o), dans(Q+f0+(0., .25, 0)-o)
        for q, u, w in zip(Q[bas_ | haut_], bas_[bas_ | haut_], haut_[bas_ | haut_]):
            X_, Y_, Z_ = (q+f0).astype(int); i, k = s.ij(X_, Z_)
            if 2 <= i < s.M.shape[0]-2 and 2 <= k < s.M.shape[1]-2 and not (s.PAS[i-1:i+2, k-1:k+2].any() and Y_ < s.bas[i, k]+5) and (s.vide[i, k, Y_-Y0] or s.coque[i, k, Y_-Y0]): s.V[i, k, Y_-Y0] = e if u and w else da if u else db
    def grappes(s, x, z, r, dens, coul, bas=True):
        """Des bouquets de cristal au sol et au plafond autour de (x, z)."""
        for i, k in zip(*np.nonzero(s.M & ~s.PAS & ~s.LAC & (np.hypot(s.X-x, s.Z-z) < r))):
            if RG_.random() < dens*(1.6 if s.bord[i, k] else .7) and s.V[i, k, s.bas[i, k]+1-Y0] == 1: s.V[i, k, s.bas[i, k]+1-Y0] = pid(N_(f"grappe_{coul[int(RG_.integers(len(coul)))]}_{'abcc'[int(RG_.integers(4))]}", NSEW[int(RG_.integers(4))]))
        for i, k in zip(*np.nonzero(s.M & ~s.ouvert & (np.hypot(s.X-x, s.Z-z) < r))):
            if RG_.random() < dens*.6 and s.haut[i, k]-s.bas[i, k] > 5 and s.V[i, k, s.haut[i, k]-Y0] == 1: s.V[i, k, s.haut[i, k]-Y0] = pid(N_(f"grappe_{coul[int(RG_.integers(len(coul)))]}_pend", NSEW[int(RG_.integers(4))]))
    def veines(s, coul, seuil=.62, pres=None):
        """Des taches de cristal prises dans la roche des parois."""
        i, k, y = np.nonzero(s.coque & ~np.roll(s.vide, -1, 2)); b = bruit((i+s.x0)/7., y/5., (k+s.z0)/7., s.g+9); m = b > seuil
        if pres: x, z, r = pres; m &= np.hypot(i+s.x0-x, k+s.z0-z) < r
        q = bruit(i/17., y/17., k/17., s.g+11); c = np.array([pid(f"o:cristal_{n}") for n in coul])[np.clip((q*.6+.5)*len(coul), 0, len(coul)-1).astype(int)]; s.V[i[m], k[m], y[m]] = c[m]
    def pointes(s, n, dens=.02, eau_ok=True, gros=True):
        """Des stalactites : de grands cones de roche au plafond des salles, avec leur pendant au sol ; de petites partout."""
        c = np.argwhere(s.M & ~s.PAS & ~s.ouvert & (s.haut-s.bas > 11)); c = c[RG_.permutation(len(c))]; faits = []
        for i, k in c:
            if len(faits) >= n: break
            if any(np.hypot(i-a, k-b) < 7 for a, b in faits) or nd_near(s.PAS, i, k, 4): continue
            faits.append((i, k)); g = int(s.haut[i, k]); L = int(RG_.uniform(.25, .55)*(s.haut[i, k]-s.bas[i, k])); r = RG_.uniform(1.4, 2.9); s.cone(i, k, g+3, -1, L+3, r)
            if RG_.random() < .6 and not s.LAC[i, k]: s.cone(i, k, int(s.bas[i, k]), 1, int(L*.55), r*.9)
        for i, k in zip(*np.nonzero(s.M & ~s.ouvert)):
            if RG_.random() < dens and s.haut[i, k]-s.bas[i, k] > 4 and s.V[i, k, s.haut[i, k]-Y0] == 1: s.V[i, k, s.haut[i, k]-Y0] = pid(N_("stalactite_"+"abc"[int(RG_.integers(3))]))
            elif RG_.random() < dens*.7 and s.bord[i, k] and not s.PAS[i, k] and s.V[i, k, s.bas[i, k]+1-Y0] == 1: s.V[i, k, s.bas[i, k]+1-Y0] = pid(N_("stalagmite_"+"abc"[int(RG_.integers(3))]))
    def cone(s, i, k, y, sens, L, r):
        m = [pid(o) for o in ("o:falaise_grise", "stone", "o:falaise_claire", "andesite")]
        for q in range(L):
            e = r*(1-q/L)**.8
            for a in range(-4, 5):
                for b in range(-4, 5):
                    if a*a+b*b <= e*e+.15 and 0 <= i+a < s.M.shape[0] and 0 <= k+b < s.M.shape[1] and s.V[i+a, k+b, y+sens*q-Y0] in (1, 2) and not s.PAS[i+a, k+b]: s.V[i+a, k+b, y+sens*q-Y0] = m[int((q//2+a+b) % 4)]
    def lianes(s, dens, x, z, r, L=(2, 7), baies=.4):
        """Des lianes a baies lumineuses qui pendent du plafond."""
        for i, k in zip(*np.nonzero(s.M & ~s.PAS & ~s.ouvert & (np.hypot(s.X-x, s.Z-z) < r))):
            if RG_.random() > dens: continue
            y = int(s.haut[i, k]); n = int(RG_.integers(*L)); n = min(n, y-s.bas[i, k]-3)
            for q in range(n):
                if s.V[i, k, y-q-Y0] != 1: break
                s.V[i, k, y-q-Y0] = pid(f"cave_vines{'' if q == n-1 else '_plant'}[{'age=25,' if q == n-1 else ''}berries={'true' if RG_.random() < baies else 'false'}]")
    @property
    def bord(s):
        if not hasattr(s, "_b"): s._b = s.M & (nd.distance_transform_edt(s.M) < 3.2)
        return s._b
def nd_near(m, i, k, r): return m[max(0, i-r):i+r+1, max(0, k-r):k+r+1].any()
def chute_grotte(s, x, z, haut):
    """Un filet d'eau tombe de la paroi dans le lac."""
    i, k = s.ij(x, z)
    for y in range(s.yl+1, haut+1):
        for a in (0, 1): s.mets(x+a, y, z, "water[level=8]")
def cristal():
    """Derriere la grande chute, la galerie descend vers la salle des cristaux, puis vers le lac sous la montagne ; un puits de lumiere tombe du sommet dans l'eau ; la sortie donne au-dessus de la cote nord."""
    import cite_eteinte as ce; s = Grotte(-116, -560, 84, -280, 2310); s.salle(-6, -360, 25, 22, 117, 25); s.salle(26, -430, 38, 30, 108, 31); s.lac(32, -432, 28, 21, 106, 7)
    s.galerie([(21, -288, 130), (21, -296, 130), (16, -308, 127), (3, -322, 124), (-6, -336, 120), (-9, -350, 117.5), (-2, -364, 117), (10, -376, 115.5), (18, -390, 112.5), (12, -404, 110), (0, -414, 108.5), (-5, -430, 108), (0, -446, 108), (10, -458, 107.5), (18, -470, 106.5), (20, -484, 105), (12, -500, 103.5), (12, -516, 102.5), (20, -530, 101.5), (24, -546, 101)]); ce.relief(s)
    s.tailler(("deepslate", "tuff", "tuff", "o:falaise_grise", "stone", "andesite", "o:falaise_grise", "stone", "tuff"), ("tuff", "o:gravier_ely", "stone", "tuff", "o:falaise_moussue", "o:mousse_sol"), ("o:sable_luisant", "o:galets_ely", "o:gravier_ely", "o:sable_luisant", "o:galets_ely"), ((34, -432, 4.2), (ce.CX, ce.CZ, 3.3), (-35, -335, 4.)))
    p = P(28, 130, -279); [p.box(a, 1, b, a, 3, b, "air") for a in (-8, -7, -6) for b in range(-15, -11)]; p.box(-6, 1, -9, -6, 6, -9, "air")   # la breche au fond de la petite grotte
    s.veines(("azur", "azur", "lilas", "rose"), .60, (-6, -360, 34)); s.veines(("azur", "lilas"), .74); L = "azur", "lilas", "rose"
    for x, z, d, l, r, c, dy in ((-23, -370, (.42, 1., .12), 23, 2.5, "azur", -2), (-20, -374, (.15, 1., .3), 16, 1.9, "lilas", -1), (-25, -364, (.75, 1, -.15), 14, 1.6, "azur", -1), (-19, -367, (.9, .9, .5), 10, 1.3, "rose", -1), (12, -346, (-.4, 1., -.25), 20, 2.2, "rose", -2), (15, -350, (-.15, 1., .1), 14, 1.7, "azur", -1), (9, -342, (-.7, 1., -.35), 11, 1.4, "lilas", -1), (-14, -378, (.1, 1., .45), 15, 1.8, "lilas", -1), (-9, -380, (.35, 1., .6), 10, 1.3, "azur", -1), (-22, -347, (.45, 1., -.5), 13, 1.6, "azur", -1)): s.geant(x, s.sol(x, z)+dy if s.M[s.ij(x, z)] else 118+dy, z, d, l, r, c)
    for x, z, d, l, r, c in ((2, -356, (.25, -1, .1), 11, 1.8, "azur"), (-14, -362, (-.2, -1, -.25), 9, 1.5, "lilas"), (8, -366, (.35, -1, -.2), 8, 1.4, "rose")): i, k = s.ij(x, z); s.geant(x, int(s.haut[i, k])+2, z, d, l, r, c)
    ce.cite(s); ce.cristal_vainqueur(s)
    # l'ilot du lac et sa couronne de cristaux, sous le puits de lumiere
    for i, k in zip(*np.nonzero(s.LAC & (np.hypot(s.X-46, s.Z+438)*(1+.2*s.n1) < 6))): y = s.yl+int(np.hypot(s.X[i, k]-46, s.Z[i, k]+438) < 3.6); s.V[i, k, s.bas[i, k]-Y0:y+1-Y0] = [pid(("o:falaise_grise", "tuff", "stone")[int(q)]) for q in RG_.integers(0, 3, y+1-s.bas[i, k])]; s.V[i, k, y-Y0] = pid("o:mousse_sol"); s.bas[i, k] = y; s.LAC[i, k] = False
    for d, l, r, c in (((.12, 1, .06), 20, 2.4, "azur"), ((-.5, 1., .2), 14, 1.8, "lilas"), ((.5, 1., -.4), 13, 1.6, "rose"), ((-.15, 1., -.55), 11, 1.5, "azur"), ((.8, .9, .45), 9, 1.3, "azur")): s.geant(46, 106, -438, d, l, r, c)
    for x, z, d, l, r, c in ((57, -417, (-.4, 1., -.15), 17, 1.9, "lilas"), (54, -413, (-.7, 1., -.4), 11, 1.3, "azur"), (59, -445, (-.5, 1., .15), 15, 1.7, "azur"), (20, -456, (.05, 1., .4), 12, 1.5, "rose"), (23, -458, (.4, 1., .3), 8, 1.2, "lilas")): s.geant(x, 105, z, d, l, r, c)
    s.mets(47, s.yl+3, -435, "@coffre|ruine|south") or print("  pas de coffre sur l'ilot"); s.pointes(15, .022); s.grappes(-6, -360, 30, .13, L); s.grappes(26, -430, 44, .05, L); s.grappes(12, -470, 90, .012, L); s.grappes(8, -310, 30, .03, ("azur", "azur", "lilas")); s.lianes(.035, 26, -430, 44); s.lianes(.05, 14, -490, 45, (1, 4)); chute_grotte(s, 40, -456, 124); CHUTES_SON.append([40, 106, -456, 18])
    # un camp oublie au bord du lac
    g = lambda x, z, o, dy=1: s.mets(x, s.sol(x, z)+dy, z, o); [g(x, z, o) for x, z, o in ((-9, -443, "@coffre|ruine|south"), (-8, -444, N_("tonneau_ferre")), (-10, -441, N_("caisse_croix")), (-9, -440, N_("rouleau_corde")), (-6, -442, N_("brasero")), (-7, -440, N_("coussin")), (-5, -444, N_("coussin")))]; i, k = s.ij(8, -432); s.LAC[i, k] and s.mets(8, 107, -432, N_("barque", "east"))
    for x, z in ((19, -299), (6, -318), (-4, -336), (12, -388), (18, -478), (15, -507)): i, k = min(((a, b) for a in range(-5, 6) for b in range(-5, 6) if s.M[s.ij(x+a, z+b)] and not s.PAS[s.ij(x+a, z+b)]), key=lambda q: abs(np.hypot(*q)-2.6), default=(0, 0)); s.mets(x+i, s.sol(x+i, z+k)+1, z+k, N_("grappe_azur_a"))
    LIEUX_G.update({"entree de la grotte de cristal": (21, 131, -290, 3), "salle des cristaux": (-3, 118, -362, 3), "lac sous la montagne": (-5, 109, -430, 3), "sortie nord de la grotte": (23, 102, -541, 4), "plage au nord de la grotte": (26, 63, -630, 5), "cite eteinte": (-49, 109, -433, 3), "terrasse haute de la cite": (-58, 117, -456, 3), "terrasse ouest de la cite": (-85, 113, -433, 3), "parvis de la necropole": (-62, 113, -405, 2), "nef de la necropole": (-62, 113, -380, 2), "chambre du roi": (-62, 113, -359, 2), "devant le roi": (-63, 118, -331, 2), "mosaique du roi": (-62, 116, -340, 2)}); return s
def bleue():
    """La grotte bleue : un lac d'eau de mer sous la crete ; le toit s'est ouvert, le jour tombe droit sur le sable qui luit."""
    s = Grotte(556, 294, 662, 372, 2360); s.salle(621, 332, 22, 21, 63, 15); s.lac(621, 329, 16.5, 14, 62, 8)
    s.galerie([(560, 336, 67), (572, 334, 67), (584, 333, 66), (592, 336, 64.5), (600, 341, 63.5), (609, 348, 63), (620, 350, 63), (631, 347, 63), (638, 341, 63), (648, 338, 62), (656, 340, 62)], 2.8, 6.5)
    s.tailler(("o:falaise_ocre", "o:falaise_claire", "calcite", "o:falaise_claire", "o:roche_blanche", "o:falaise_claire", "o:falaise_grise", "o:falaise_claire"), ("o:sable_ely", "o:gravier_ely", "o:sable_ely", "o:falaise_claire", "o:mousse_sol"), ("o:sable_luisant", "o:sable_ely", "o:sable_luisant", "o:galets_blancs", "o:sable_luisant"), (622, 327, 8.5), 1)
    for x, z, d, l, r, c in ((601, 324, (.9, .55, .1), 9, 1.5, "azur"), (640, 321, (-.8, .7, .2), 9, 1.5, "azur"), (612, 313, (.2, .8, .6), 8, 1.3, "lilas")): s.geant(x, 62, z, d, l, r, c)
    s.pointes(9, .03); s.grappes(615, 333, 30, .035, ("azur", "azur", "azur", "lilas")); s.lianes(.05, 615, 333, 34, (2, 6), .3); s.veines(("azur",), .80)
    # au bord de l'eau, des marches usees, un petit autel de la mer et une barque
    y = s.sol(620, 351); g = lambda x, z, o, dy=1: s.mets(x, s.sol(x, z)+dy, z, o); i, k = s.ij(609, 337); s.mets(609, 63, 337, N_("barque", "east")) if s.LAC[i, k] else None
    for x, z, o in ((603, 351, N_("brasero")), (627, 353, N_("brasero")), (612, 353, N_("jarre")), (613, 354, N_("amphore")), (611, 354, N_("trio_amphores")), (624, 354, N_("rouleau_corde")), (623, 355, N_("panier_osier")), (614, 354, "@coffre|ruine|north")): g(x, z, o)
    # des colonnes tombees dans le lac, sous le jour
    for nom, x, z, t in (("souche", 617, 324, 0), ("basse", 625, 322, 1), ("tambour", 621, 331, 0), ("tombee_a", 624, 328, 1)): s.jour[s.ij(x, z)] and au_sol(nom, x, z, t)
    # les bords du trou : lierres, glycines et fougeres qui debordent
    o = s.jour; e = nd.binary_dilation(o, iterations=1) & ~o & ~s.ouvert
    for i, k in zip(*np.nonzero(e)):
        for f, (dx, dz) in D4.items():
            a, b = i+dx, k+dz
            if not (0 <= a < o.shape[0] and 0 <= b < o.shape[1]) or not o[a, b]: continue
            h = int(H[s.s][i, k]); n = int(RG_.integers(2, 10)) if RG_.random() < .72 else 0; m = ("lierre_long", "glycine_mur", "lierre_ely")[int(RG_.integers(3))]
            for q in range(n):
                if s.V[a, b, h-q-Y0] == 1 and (s.V[i, k, h-q-Y0] != 1): s.V[a, b, h-q-Y0] = pid(N_(m if q < n-1 or m[0] == "g" else "racines_mur", f))
    LIEUX_G.update({"grotte bleue": (620, 64, 351, 3), "entree ouest de la grotte bleue": (572, 68, 334, 4), "entree de la crique blanche": (648, 63, 338, 4)}); return s
def dehors():
    """Les chemins qui menent aux grottes : de la sortie nord a la plage, et du vallon a la grotte bleue."""
    if dedans_(24, -580, 60): Rue([(24, -548), (34, -556), (54, -560), (72, -566), (76, -580), (60, -590), (44, -600), (36, -612), (28, -624), (26, -632)], 1.6, "terre", niv=((0, 102),), bord=False, lampes=0)
    if dedans_(556, 330, 20): Rue([(560, 336), (556, 350), (556, 372), (560, 396), (566, 420), (560, 440), (556, 456)][:7], 1.6, "terre", niv=((0, 68),), bord=False, lampes=0)
def grottes():
    if dedans_(12, -420, 142): cristal()
    if dedans_(609, 333, 58): bleue()
    dehors()
