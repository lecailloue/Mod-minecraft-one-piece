"""Les images de la nature d'Elyshimasi, 32 x 32 : fleurs, feuilles, ecorces, brins. Dessinees en grand puis reduites, pour garder des bords nets."""
import numpy as np
from PIL import Image, ImageDraw
G, K = 32, 8; DOSSIER = "src/main/resources/assets/onepiecemod/textures/block/nature/"; TEX = {}
def rg(n): return np.random.default_rng(sum(ord(c)*(i*13+7) for i, c in enumerate(n)))
def toile(): im = Image.new("RGBA", (G*K, G*K), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def reduit(im, seuil=110, grain=.05, r=None):
    a = np.array(im, float).reshape(G, K, G, K, 4).transpose(0, 2, 1, 3, 4).reshape(G, G, K*K, 4); p = a[..., 3:]; s = p.sum(2); c = (a[..., :3]*p).sum(2)/np.maximum(s, 1); al = s[..., 0]/(K*K)
    if r is not None: c *= 1+grain*(r.random((G, G, 1))*2-1)
    o = np.zeros((G, G, 4), np.uint8); o[..., :3] = np.clip(c, 0, 255); o[..., 3] = (al > seuil)*255; v = o[..., 3] == 0   # la couleur deborde sous le transparent : pas de lisere noir de loin
    if (~v).any(): o[v, :3] = o[~v, :3].mean(0)
    return o
def pol(d, x, y, a, pts, c): ca, sa = np.cos(a), np.sin(a); d.polygon([((x+u*ca-v*sa)*K, (y+u*sa+v*ca)*K) for u, v in pts], fill=tuple(int(min(255, max(0, q))) for q in c)+(255,))
def nu(c, k): return tuple(q*k for q in c)
FEUILLE = lambda L, w, p=.45: [(0, 0), (L*.18, -w*.7), (L*p, -w), (L*.8, -w*.5), (L, 0), (L*.8, w*.5), (L*p, w), (L*.18, w*.7)]
def fleur5(d, x, y, r, a, c, coeur=(226, 90, 130), jaune=(255, 226, 120), ecr=1.):
    for i in range(5):
        t = a+i*2*np.pi/5; k = 1+.05*np.cos(t-2.2)
        pol(d, x, y, t, [(0, -r*.10), (r*.45, -r*.42*ecr), (r*.88, -r*.34*ecr), (r*.98, -r*.10), (r*.86, 0), (r*.98, r*.10), (r*.88, r*.34*ecr), (r*.45, r*.42*ecr), (0, r*.10)], nu(c, k)); pol(d, x, y, t, [(0, -r*.09), (r*.42, 0), (0, r*.09)], coeur)
    e = r*.17; d.ellipse([(x-e)*K, (y-e)*K, (x+e)*K, (y+e)*K], fill=jaune+(255,))
def pixel(a, n):
    """Ramene une image a n x n vrais pixels, comme les images du jeu."""
    k = len(a)//n; q = a.astype(float).reshape(n, k, n, k, 4).transpose(0, 2, 1, 3, 4).reshape(n, n, k*k, 4); p = q[..., 3:]; s = p.sum(2); o = np.zeros((n, n, 4), np.uint8); o[..., :3] = np.clip((q[..., :3]*p).sum(2)/np.maximum(s, 1), 0, 255); v = s[..., 0]/(k*k) > 105; o[..., 3] = v*255
    if v.any() and not v.all(): o[~v, :3] = o[v, :3].mean(0)
    return o
def texture(nom, f): r = rg(nom); a = f(r); TEX[nom] = a if len(a) == 16 else np.kron(pixel(a, 8), np.ones((2, 2, 1), np.uint8)) if nom[:3] == "fl_" else pixel(a, 16)
# ---------------------------------------------------------------- les feuillages : des bouquets sur fond vide
def bouquet_fleurs(r):
    """De grandes fleurs a cinq petales bien lisibles, par-dessus un fond de petales plus soutenus et quelques brindilles."""
    im, d = toile(); q = []
    for i in range(4): t = i*1.57+r.uniform(-.4, .4); pol(d, 16, 16, t, [(0, -.6), (14, -.35), (14, .35), (0, .6)], (104, 62, 66))
    for i in range(26): t, k = r.random()*6.28, np.sqrt(r.random())*11.5; pol(d, 16+np.cos(t)*k, 16+np.sin(t)*k, r.random()*6.28, [(0, 0), (2.2, -2.2), (4.6, -1.5), (4.6, 1.5), (2.2, 2.2)], (244*r.uniform(.88, 1), 196*r.uniform(.88, 1), 216*r.uniform(.9, 1)))
    for _ in range(900):
        t, k = r.random()*6.28, np.sqrt(r.random())*11.4; x, y = 16+np.cos(t)*k, 16+np.sin(t)*k
        if all(np.hypot(x-a, y-b) > 6.1 for a, b in q): q.append((x, y))
    for x, y in q:
        k, a, e = r.uniform(.93, 1.02), r.random()*6.28, r.uniform(4.6, 5.9); fleur5(d, x+.35, y+.5, e*1.12, a, (232, 158, 190), (216, 128, 166), (216, 128, 166)); fleur5(d, x, y, e, a, (255*k, 246*k, 250*k), (232, 116, 158), (255, 214, 96), .84)
    return reduit(im, .42, .03, r)
def bouquet_feuilles(c, L, w, n, tige=(96, 80, 60), rayon=13., ecart=2.6, var=.3, forme=None, extra=None, nerv=True):
    def f(r):
        im, d = toile(); q = []
        for _ in range(3000):
            t, k = r.random()*6.28, np.sqrt(r.random())*rayon; x, y = 16+np.cos(t)*k, 16+np.sin(t)*k
            if len(q) < n and all(np.hypot(x-a, y-b) > ecart for a, b in q): q.append((x, y))
        for i in range(5): t = i*1.26+r.uniform(-.3, .3); pol(d, 16, 16, t, [(0, -.45), (rayon*.95, -.25), (rayon*.95, .25), (0, .45)], tige)
        for x, y in q:
            a = np.arctan2(y-16, x-16)+r.uniform(-.8, .8); k = 1-var/2+var*r.random(); l = L*r.uniform(.8, 1.15); x -= np.cos(a)*l*.5; y -= np.sin(a)*l*.5
            pol(d, x, y, a, (forme or FEUILLE)(l, w), nu(c, k)); nerv and pol(d, x, y, a, [(0, -.22), (l*.8, 0), (0, .22)], nu(c, k*1.25))
        extra and extra(d, r, q); return reduit(im, .40, .05, r)
    return f
def olives(d, r, q):
    for x, y in q[:5]: c = [(74, 62, 40), (92, 104, 44), (58, 44, 52)][int(r.integers(3))]; d.ellipse([(x-1.5)*K, (y-1.1)*K, (x+1.5)*K, (y+2.3)*K], fill=c+(255,)); d.ellipse([(x-.9)*K, (y-.6)*K, (x)*K, (y+.3)*K], fill=tuple(min(255, int(v*1.6)) for v in c)+(255,))
def rameau_gris(r):
    im, d = toile()
    for _ in range(70): x, y = r.uniform(5, 27), r.uniform(6, 31); k = r.uniform(.7, 1.15); pol(d, x, y+2, -np.pi/2+(x-16)*.04+r.uniform(-.3, .3), [(0, -1.2), (r.uniform(6, 11), -.6), (r.uniform(7, 12), .4), (0, 1.2)], nu((110, 136, 104), k))
    return reduit(im, .4, .05, r)
def etoile(L, w):  # la feuille d'erable : cinq pointes
    o = []
    for i, (t, l) in enumerate(((-1.9, .55), (-.95, .8), (0, 1.), (.95, .8), (1.9, .55))): o += [(L*.42+np.cos(t-.42)*L*.2, np.sin(t-.42)*L*.2), (L*.42+np.cos(t)*L*.58*l, np.sin(t)*L*.58*l)]
    return o+[(L*.42+np.cos(2.35)*L*.2, np.sin(2.35)*L*.2), (0, .3), (0, -.3)]
def lobes(L, w):  # la feuille de figuier
    o = [(0, -.4)]
    for t, l in ((-1.7, .55), (-.85, .8), (0, 1.), (.85, .8), (1.7, .55)): o += [(L*.4+np.cos(t-.30)*L*.55*l, np.sin(t-.30)*L*.55*l), (L*.4+np.cos(t+.30)*L*.55*l, np.sin(t+.30)*L*.55*l), (L*.4+np.cos(t+.44)*L*.27, np.sin(t+.44)*L*.27)]
    return o+[(0, .4)]
def cubes(f):
    """Quatre faces de cube de 8 x 8 pixels dans une image. Les pixels a moins que zero sont vides : on voit au travers, comme dans les feuilles du jeu."""
    def g(r):
        o = np.zeros((16, 16, 4), np.uint8); a = np.concatenate([np.concatenate([f(r, 0), f(r, 1)], 1), np.concatenate([f(r, 2), f(r, 3)], 1)], 0); v = a[..., 0] < 0; o[..., :3] = np.clip(a, 0, 255); o[v, :3] = np.clip(a[~v].mean(0), 0, 255); o[..., 3] = np.where(v, 0, 255); return o
    return g
def trous(r, part, n=8):
    """Des vides par petits paquets de deux a quatre pixels."""
    b = np.kron(r.random((n//2, n//2)), np.ones((2, 2)))*.55+r.random((n, n))*.45; return b < np.quantile(b, part)
FLEUR = ["...ww...", "..wwww..", "wwwppwww", "wwpyypww", ".wpyypw.", ".wwppww.", "wwww.www", ".ww...ww"]; FLEUR2 = ["..ww....", ".wwww.ww", ".wwpwwww", "..ppyww.", "wwwyyp..", "wwwwpwww", ".ww.wwww", "....www."]
def f_cerisier(r, q):
    k = .84+.16*r.random((8, 8)); o = np.array((255, 214, 230))*k[..., None]; m = np.kron(r.random((4, 4)), np.ones((2, 2))) < .30; o[m] = np.array((255, 238, 246))*k[m][:, None]; m = np.roll(np.kron(r.random((4, 4)), np.ones((2, 2))), 1, 0) < .18; o[m] = np.array((244, 172, 204))*k[m][:, None]
    o[trous(r, .36)] = -1
    if q < 2: 
        for y, l in enumerate([FLEUR, FLEUR2][q]):
            for x, c in enumerate(l): c != "." and o.__setitem__((y, x), {"w": np.array((255, 246, 250))*r.uniform(.95, 1), "p": (252, 176, 206), "y": (255, 226, 140)}[c])
    return o
def f_brins(c0, c1, c2, sens="diag", dens=.5, extra=None, vide=.52):
    """Des petites feuilles en traits de deux ou trois pixels, claires sur sombres."""
    def f(r, q):
        o = np.zeros((8, 8, 3))+np.array(c0)*(.85+.25*r.random((8, 8)))[..., None]; o[trous(r, vide)] = -1
        for _ in range(int(16*dens*2)):
            x, y = r.integers(0, 8, 2); c = np.array(c1 if r.random() < .6 else c2)*r.uniform(.88, 1.1); d = {"diag": [(1, -1), (1, 1), (0, 1)][int(r.integers(3))], "haut": (0, 1), "plat": [(1, 0), (0, 1)][int(r.integers(2))]}[sens]
            for t in range(int(r.integers(2, 4))): o[(y+d[1]*t) % 8, (x+d[0]*t) % 8] = c*(1.08-.10*t)
        extra and r.random() < .7 and [o.__setitem__((int(b), int(a)), e) for a, b, e in extra(r)]; return o
    return f
def olive_px(r): x, y = r.integers(1, 6, 2); c = [(92, 96, 50), (104, 116, 48), (86, 78, 66)][int(r.integers(3))]; return [(x, y, c), (x, y+1, np.array(c)*.85)] if r.random() < .5 else []
texture("cube_cerisier", cubes(f_cerisier)); texture("cube_olivier", cubes(f_brins((126, 140, 104), (190, 202, 166), (158, 174, 134), "diag", .62, olive_px))); texture("cube_pin", cubes(f_brins((72, 104, 40), (134, 172, 62), (100, 138, 50), "haut", .62, vide=.42))); texture("cube_cypres", cubes(f_brins((60, 94, 42), (116, 158, 64), (84, 124, 52), "haut", .62, vide=.40)))
texture("cube_erable", cubes(f_brins((176, 172, 164), (255, 250, 236), (214, 208, 198), "plat", .6))); texture("cube_erable_vert", cubes(f_brins((160, 158, 150), (255, 250, 236), (206, 202, 190), "plat", .6))); texture("cube_figuier", cubes(f_brins((76, 116, 50), (126, 168, 74), (98, 142, 60), "plat", .55))); texture("cube_laurier", cubes(f_brins((58, 96, 44), (108, 152, 66), (80, 122, 54), "diag", .55))); texture("cube_bosquet", cubes(f_brins((96, 126, 56), (150, 180, 84), (120, 152, 68), "diag", .58))); texture("cube_azalee", cubes(f_brins((82, 118, 44), (140, 174, 70), (110, 146, 56), "plat", .55)))
texture("lierre_1", bouquet_feuilles((86, 134, 50), 9.6, 1, 22, (86, 72, 48), 14., 4., .5, etoile)); texture("cypres_1", rameau_cypres) if 0 else None; texture("azalee_1", bouquet_feuilles((104, 146, 58), 8.2, 2.5, 26, (92, 74, 50), 13., 3.2, .46)); texture("rameau_romarin", lambda r: rameau_gris(r)); texture("feuille_morte", bouquet_feuilles((236, 232, 222), 13, 1, 1, (110, 76, 60), 1., 3.5, .1, etoile))
# ---------------------------------------------------------------- les organes seuls : la texture entiere est une feuille, un petale
def organe(c, bord=1., nerv=1.2, pts=None, raies=0, pointe=1.):
    """Une feuille debout qui remplit la case : la base en bas, la pointe en haut."""
    def f(r):
        im, d = toile(); h = pts or [(0, 0), (.32, -.7), (.6, -1), (.86, -.55), (1, 0)]; P_ = [(u, v) for u, v in h]+[(u, -v) for u, v in reversed(h[1:-1])]
        pol(d, 16, 32, -np.pi/2, [(u*32, v*15.6) for u, v in P_], c); pol(d, 16, 32, -np.pi/2, [(u*32, max(v, 0)*15.6) for u, v in P_], nu(c, .88)); pol(d, 16, 32, -np.pi/2, [(0, -1.3), (30, 0), (0, 1.3)], nu(c, nerv))
        for i in range(raies): t = (i+1)/(raies+1); [pol(d, 16, 32-32*t*.9, -np.pi/2+s*.75, [(0, -.5), (12*np.sin(np.pi*min(1, t+.15)), 0), (0, .5)], nu(c, 1.13)) for s in (-1, 1)]
        return reduit(im, .45, .06, r)
    return f
texture("feuille_longue", organe((150, 182, 78), pts=[(0, -.25), (.25, -.9), (.5, -1), (.8, -.5), (1, 0)])); texture("feuille_large", organe((98, 144, 60), raies=4)); texture("petale_lotus", organe((250, 178, 206), nerv=.95, pts=[(0, -.35), (.4, -.95), (.65, -1), (.88, -.5), (1, 0)]))
def degrade(c0, c1, n=1.):
    def f(r): y = np.linspace(1, 0, G)[:, None, None]; o = np.zeros((G, G, 4), np.uint8); q = np.array(c0)*(1-y)+np.array(c1)*y; q = np.broadcast_to(q, (G, G, 3))*(1+.12*(np.kron(r.random((G//2, G//2)), np.ones((2, 2)))[..., None]-.5)*n); o[..., :3] = np.clip(q, 0, 255); o[..., 3] = 255; return o
    return f
texture("brin_vert", degrade((86, 124, 46), (164, 190, 86))); texture("brin_dore", degrade((172, 140, 72), (238, 206, 122))); texture("brin_dune", degrade((112, 132, 72), (192, 196, 128))); texture("brin_gris", degrade((104, 122, 96), (166, 182, 150))); texture("tige", degrade((84, 112, 52), (120, 152, 66)))
texture("bois_brindille", degrade((92, 70, 50), (122, 96, 70))); texture("petale_rose", degrade((232, 92, 146), (255, 150, 192))); texture("petale_pale", degrade((244, 170, 200), (255, 226, 238))); texture("petale_blanc", degrade((232, 226, 214), (255, 253, 246))); texture("petale_jaune", degrade((226, 160, 26), (255, 222, 74))); texture("petale_mauve", degrade((150, 92, 196), (206, 156, 238)))
texture("petale_rouge", degrade((176, 26, 30), (232, 62, 46))); texture("coeur_jaune", degrade((216, 142, 30), (255, 214, 84))); texture("lavande", degrade((104, 70, 176), (166, 126, 232))); texture("glycine", degrade((150, 104, 206), (232, 196, 252))); texture("sedum", degrade((104, 150, 128), (186, 206, 170))); texture("sedum_bout", degrade((150, 170, 146), (210, 140, 140))); texture("lotus_tige", degrade((62, 96, 50), (96, 138, 62)))
def nenuphar(r):
    im, d = toile(); P_ = [(16*K, 16*K)]
    for i in range(41): t = .28+i*(6.283-.56)/40; k = 15.4+.5*np.sin(t*9); P_.append(((16+np.cos(t)*k)*K, (16+np.sin(t)*k)*K))
    d.polygon(P_, fill=(116, 162, 58, 255))
    for i in range(12): t = .28+(i+.5)*(6.283-.56)/12; pol(d, 16, 16, t, [(0, -.5), (14.2, -.2), (14.2, .2), (0, .5)], (164, 196, 92)); pol(d, 16, 16, t+.24, [(4, -1.4), (14.4, -2.6), (14.4, 2.6), (4, 1.4)], (104, 150, 50))
    return reduit(im, .5, .05, r)
texture("nenuphar", nenuphar)
def epi(c0, c1, l=2.6):  # un plumet de roseau
    def f(r):
        im, d = toile()
        for i in range(150): y = r.uniform(1, 31); w = l+7*np.sin(np.pi*min(1, (y+1)/33))**.8; s = 1 if r.random() < .5 else -1; t = y/32; pol(d, 16+s*r.uniform(0, 2), y+2, -np.pi/2+s*r.uniform(.25, .75), [(0, -.55), (w*.8, 0), (0, .55)], nu(np.array(c0)*(1-t)+np.array(c1)*t, r.uniform(.85, 1.1)))
        return reduit(im, .32, .05, r)
    return f
texture("plumet", epi((250, 232, 190), (206, 170, 112))); texture("epi_dore", epi((250, 220, 136), (206, 158, 74), 1.2))
def penne(c):  # une fronde de fougere, base en bas
    def f(r):
        im, d = toile(); pol(d, 16, 32, -np.pi/2, [(0, -.7), (31, -.2), (31, .2), (0, .7)], nu(c, .8))
        for i in range(9): t = i/9; y = 30.5-29.5*t; l = 15.4*np.sin(np.pi*(.2+.8*t))**.8; [pol(d, 16, y, -np.pi/2+s*1.05, [(0, -.4), (l*.35, -.8), (l*.8, -.5), (l, 0), (l*.8, .5), (l*.35, .8), (0, .4)], nu(c, r.uniform(.84, 1.14))) for s in (-1, 1)]
        return reduit(im, .40, .05, r)
    return f
texture("fronde", penne((126, 170, 62))); texture("fronde_sombre", penne((88, 134, 56)))
# ---------------------------------------------------------------- les fleurs vues de face : une image par espece
def fleur_face(k, c, larg=.42, coeur=(255, 214, 84), r0=15., rc=2.6, fonce=.80, rangs=1, etam=0, tache=None, pt=.9):
    def f(r):
        im, d = toile()
        for g in range(rangs):
            R_ = r0*(1-.30*g)
            for i in range(k):
                t = i*2*np.pi/k+g*np.pi/k+.3; q = 1+.06*np.cos(t-2)+.10*g; l = R_*larg
                pol(d, 16, 16, t, [(0, -l*.3), (R_*.45, -l*1.06), (R_*.86, -l*.86), (R_, 0), (R_*.86, l*.86), (R_*.45, l*1.06), (0, l*.3)], nu(c, fonce*q)); pol(d, 16, 16, t, [(0, -l*.2), (R_*.45, -l*.86), (R_*.82, -l*.66), (R_*pt, 0), (R_*.82, l*.66), (R_*.45, l*.86), (0, l*.2)], nu(c, q)); pol(d, 16, 16, t, [(0, -l*.16), (R_*.6, 0), (0, l*.16)], nu(tache or c, .78 if tache is None else 1))
        for i in range(etam): t = i*2*np.pi/etam+.2; pol(d, 16, 16, t, [(0, -.35), (r0*.42, -.3), (r0*.42, .3), (0, .35)], nu(coeur, .92)); x, y = 16+np.cos(t)*r0*.42, 16+np.sin(t)*r0*.42; d.ellipse([(x-.9)*K, (y-.9)*K, (x+.9)*K, (y+.9)*K], fill=coeur+(255,))
        rc and d.ellipse([(16-rc)*K, (16-rc)*K, (16+rc)*K, (16+rc)*K], fill=tuple(int(v*.86) for v in coeur)+(255,)); rc and d.ellipse([(16-rc*.7)*K, (16-rc*.9)*K, (16+rc*.6)*K, (16+rc*.4)*K], fill=coeur+(255,)); return reduit(im, .42, .04, r)
    return f
for n, a in dict(petale_rose=(5, (250, 116, 172), .46, (255, 206, 96), 15, 1.6, .78, 1, 5, (206, 50, 112)), petale_pale=(5, (255, 206, 226), .46, (255, 220, 120), 15, 1.8, .84, 1, 5, (240, 130, 170)), petale_rouge=(5, (222, 44, 50), .56, (255, 206, 80), 15, 3.2, .70, 2), petale_blanc=(9, (255, 253, 246), .20, (255, 200, 52), 15, 4.2, .84), petale_jaune=(5, (255, 210, 48), .48, (236, 150, 24), 15, 3.2, .80),
    petale_mauve=(4, (190, 132, 232), .52, (250, 240, 200), 15, 2.2, .76), glycine=(5, (176, 134, 240), .44, (255, 246, 210), 15, 2.4, .76), coquelicot=(4, (228, 50, 38), .70, (46, 32, 38), 15, 3.6, .74), lys=(6, (255, 252, 244), .30, (238, 170, 40), 15.5, 1.2, .84, 1, 6, (226, 232, 190)), oeillet=(9, (244, 104, 160), .34, (214, 60, 120), 15, 1.6, .74, 2)).items(): texture("fl_"+n, fleur_face(*a))
def touffe_t(c0, c1, n=11, h=(7, 15), courbe=1., epi=None, gros=.35):
    """Une gerbe de brins d'un pixel de large, le pied au milieu en bas, comme les herbes du jeu."""
    def f(r):
        o = np.zeros((16, 16, 4), np.uint8); c0_, c1_ = np.array(c0, float), np.array(c1, float)
        for i in sorted(range(n), key=lambda i: r.random()):
            q = (i+.5)/n*2-1; H = int(r.integers(h[0], h[1]+1)); H = max(4, int(H*(1-.32*q*q))); x0 = 7.5+q*3.6+r.uniform(-.4, .4); dx = q*r.uniform(1.6, 4.2)*courbe; k = r.uniform(.80, 1.12); g = r.random() < gros
            for y in range(H):
                t = y/max(1, H-1); x = int(round(x0+dx*t**2.1)); c = (c0_*(1-t)+c1_*t)*k
                for e in ((0, 1) if g and t < .55 else (0,)):
                    if 0 <= x+e < 16: o[15-y, x+e] = (*np.clip(c*(1 if e == 0 else .84), 0, 255), 255)
            if epi and H > h[0]:
                for y in range(4):
                    for e in ((0,) if y in (0, 3) else (0, 1)):
                        a, b = 15-(H-1)-1+y, x+e*(1 if q > 0 else -1); 0 <= a < 16 and 0 <= b < 16 and o.__setitem__((a, b), (*np.clip(np.array(epi)*r.uniform(.82, 1.12), 0, 255), 255))
        return o
    return f
for i in (1, 2, 3): texture(f"touffe_verte_{i}", touffe_t((66, 104, 36), (150, 186, 74))); texture(f"touffe_doree_{i}", touffe_t((150, 126, 62), (236, 208, 122), 11, (8, 15), 1.1)); texture(f"touffe_epis_{i}", touffe_t((150, 134, 66), (222, 188, 104), 8, (10, 15), .8, (242, 210, 126), .1))
texture("touffe_dune", touffe_t((92, 116, 58), (186, 196, 118), 10, (9, 15), 1.3)); texture("tiges_fines", touffe_t((70, 110, 42), (130, 168, 66), 7, (10, 15), .8, None, .1)); texture("tiges_grises", touffe_t((96, 116, 86), (158, 178, 138), 11, (8, 15), 1.1))
def f_glycine(r, q):
    o = np.array((176, 120, 226))*(.78+.34*r.random((8, 8)))[..., None]
    o[trous(r, .34)] = -1
    for _ in range(3): y, x = r.integers(0, 7, 2); o[y:y+2, x:x+2] = np.array((224, 184, 252))*r.uniform(.94, 1.05); o[y+1, x+1] = (250, 232, 255)
    return o
texture("cube_glycine", cubes(f_glycine))
def f_glycine_pleine(r, q):
    """La glycine serree des treilles : des petales pleins, clairs sur le dessus des cubes."""
    o = np.array((158, 104, 214))*(.80+.36*r.random((8, 8)))[..., None]
    for _ in range(4): y, x = r.integers(0, 7, 2); o[y:y+2, x:x+2] = np.array(((206, 164, 246), (184, 136, 236), (226, 196, 252))[int(r.integers(3))])*r.uniform(.95, 1.04)
    return o
texture("cube_glycine_pleine", cubes(f_glycine_pleine))
def eventail(bas, n):
    """Un bouquet de longues feuilles de bambou en vrais pixels : en etoile vue de dessus, ou qui retombe."""
    def f(r):
        o = np.zeros((16, 16, 4), np.uint8); cx, cy = 7.5, (2. if bas else 7.5)
        for i in sorted(range(n), key=lambda i: r.random()):
            a = (.25+2.65*(i+.5)/n if bas else i*6.283/n)+r.uniform(-.16, .16); L = r.uniform(7.5, 9.5) if not bas else r.uniform(9, 13); k = r.uniform(.82, 1.14)
            for t in np.arange(.6, L, .4):
                q = t/L; x, y = cx+np.cos(a)*t, cy+np.sin(a)*t+(2.2*q*q if bas else 0); w = 1 if .12 < q < .62 else 0
                for e in range(w+1):
                    xx, yy = int(round(x-np.sin(a)*e)), int(round(y+np.cos(a)*e))
                    if 0 <= xx < 16 and 0 <= yy < 16: o[yy, xx] = (*np.clip(np.array((150, 196, 60) if e == 0 else (112, 160, 46))*k*(.80+.32*q), 0, 255), 255)
        return o
    return f
texture("etoile_bambou", eventail(False, 7)); texture("chute_bambou", eventail(True, 6))
# ---------------------------------------------------------------- ce qui couvre le sol, vu d'en haut, en vrais pixels
def semis_px(motifs, n, couleurs, bord=.0, ecart=0):
    """n petits motifs (listes de pixels (x, y, indice de couleur)) jetes sur une image vide, avec leurs quarts de tour ; bord : la part de vide au bord, pour des taches."""
    def f(r):
        o = np.zeros((16, 16, 4), np.uint8); c0 = r.uniform(5, 11, 2); pris = []
        for _ in range(n*3):
            x, y = r.integers(0, 16, 2)
            if len(pris) >= n: break
            if bord and np.hypot(x-c0[0], y-c0[1]) > 9.5-bord*r.uniform(0, 7): continue
            if ecart and any(abs(x-a)+abs(y-b) < ecart for a, b in pris): continue
            pris.append((x, y)); m = motifs[int(r.integers(len(motifs)))]; t = int(r.integers(4)); k = r.uniform(.84, 1.12)
            for a, b, c in m:
                for _ in range(t): a, b = -b, a
                if 0 <= x+a < 16 and 0 <= y+b < 16: q = couleurs[c][int(r.integers(len(couleurs[c])))]; o[y+b, x+a] = (*np.clip(np.array(q)*k*r.uniform(.94, 1.06), 0, 255), 255)
        v = o[..., 3] > 0; o[~v, :3] = o[v, :3].mean(0) if v.any() else 0; return o
    return f
VERT, VERTS = [(96, 144, 46), (118, 166, 58), (82, 126, 40)], [(132, 178, 66), (150, 192, 78)]
BRIN = [[(0, 0, 0), (0, -1, 0), (0, -2, 1)], [(0, 0, 0), (1, -1, 0), (1, -2, 1)], [(0, 0, 0), (1, 0, 0), (2, -1, 1)], [(0, 0, 0), (0, -1, 1)]]
TREFLE = [[(0, 0, 0), (1, 0, 1), (0, 1, 1), (-1, 0, 1), (0, -1, 0)], [(0, 0, 1), (1, 0, 0), (0, -1, 1), (1, -1, 0)], [(0, 0, 1), (1, 0, 1), (0, 1, 0)]]
for i in (1, 2, 3): texture(f"sol_brins_{i}", semis_px(BRIN, 26+6*i, [VERT, VERTS])); texture(f"sol_trefles_{i}", semis_px(TREFLE+[[(0, 0, 2), (1, 0, 2), (0, 1, 2)]], 19, [VERT, VERTS, [(244, 240, 232), (236, 214, 230)]], .8)); texture(f"sol_seche_{i}", semis_px(BRIN, 22, [[(186, 166, 92), (160, 142, 78)], [(222, 200, 122), (206, 186, 108)]]))
FL5 = [(0, 0, 1), (1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)]
for n, c in (("blanc", [(250, 248, 240), (240, 236, 226)]), ("jaune", [(252, 214, 70), (244, 194, 50)]), ("mauve", [(190, 140, 236), (164, 116, 218)]), ("rose", [(250, 170, 202), (240, 140, 182)])): texture("sol_fleurs_"+n, semis_px([FL5, [(0, 0, 0), (1, 0, 0), (0, 1, 1)], [(0, 0, 2), (0, -1, 2)], [(0, 0, 2), (1, 0, 2)]], 15, [c, [(250, 206, 80)] if n != "jaune" else [(222, 150, 40)], VERT], .4, 3))
for i in (1, 2, 3): texture(f"sol_mousse_{i}", semis_px([[(a, b, int((a+b) % 2 == 0)) for a in range(-1, 2) for b in range(-1, 2) if abs(a)+abs(b) < 2+(i % 2)]], 24, [[(104, 132, 40), (88, 114, 36)], [(134, 160, 54), (150, 174, 64)]], 1.))
for i in (1, 2, 3): texture(f"sol_petales_{i}", semis_px([[(0, 0, 0)], [(0, 0, 0), (1, 0, 1)], [(0, 0, 0), (1, 0, 1), (0, 1, 1)]], 16+8*i, [[(255, 224, 236), (255, 206, 226)], [(250, 178, 208), (240, 150, 190)]]))
FEUILLE_ = [[(0, 0, 0), (1, 0, 1), (1, -1, 0)], [(0, 0, 0), (1, 0, 0), (2, 0, 1), (1, 1, 1)], [(0, 0, 1), (0, 1, 0)]]
texture("sol_feuilles_1", semis_px(FEUILLE_, 17, [[(178, 96, 44), (150, 74, 38), (196, 124, 56)], [(208, 146, 70), (134, 62, 36)]], .3, 2)); texture("sol_feuilles_2", semis_px(FEUILLE_, 19, [[(212, 72, 40), (182, 46, 40), (232, 116, 52)], [(236, 142, 64), (150, 36, 38)]], .3, 2)); texture("sol_feuilles_3", semis_px([[(0, 0, 0), (1, 0, 1)], [(0, 0, 0), (1, 0, 0), (2, 0, 1)], [(0, 0, 2)]], 20, [[(126, 140, 96), (150, 162, 118)], [(176, 186, 146)], [(74, 62, 60), (96, 104, 48)]], .3, 2)); texture("sol_feuilles_4", semis_px([[(0, 0, 0), (1, 0, 0), (2, 0, 1), (3, 0, 1)], [(0, 0, 0), (1, 1, 0), (2, 2, 1)]], 15, [[(182, 168, 92), (156, 146, 74)], [(208, 196, 122), (132, 150, 60)]], .2, 2))
BRINDILLE = [[(k, 0, k % 2) for k in range(6)]+[(2, 1, 0), (3, 2, 1)], [(k, k//2, k % 2) for k in range(7)], [(0, 0, 0), (1, 0, 1), (2, 1, 0), (3, 1, 0), (2, 0, 1), (3, -1, 1)]]
for i in (1, 2): texture(f"sol_brindilles_{i}", semis_px(BRINDILLE, 4+i, [[(112, 82, 56), (92, 66, 46)], [(142, 108, 76)]], 0, 4))
texture("sol_aiguilles_1", semis_px([[(0, 0, 0), (1, 0, 0), (2, 0, 1)], [(0, 0, 0), (1, 1, 1)], [(0, 0, 0), (0, 1, 0), (1, 2, 1)]], 34, [[(168, 118, 62), (140, 96, 52)], [(190, 142, 78), (114, 92, 48)]]))
def caillou_px(tons, n, r0, r1, bord=0.):
    def f(r):
        o = np.zeros((16, 16, 4)); Y, X = np.mgrid[0:16, 0:16]
        for _ in range(n):
            x, y, a = r.uniform(1.5, 14.5), r.uniform(1.5, 14.5), r.uniform(r0, r1); d = np.hypot((X-x)/a, (Y-y)/(a*r.uniform(.7, 1))); m = d < 1; t = np.array(tons[int(r.integers(len(tons)))])*r.uniform(.94, 1.06); s = (d < 1.35) & ~m & (Y > y) & (o[..., 3] == 0); o[s] = (*(t*.42), 255); o[m, :3] = (t*(1.05-.17*(Y-y)/a)[..., None])[m]; o[m, 3] = 255
        v = o[..., 3] > 0; o[~v, :3] = o[v, :3].mean(0); return np.clip(o, 0, 255).astype(np.uint8)
    return f
for i in (1, 2, 3): texture(f"sol_cailloux_{i}", caillou_px([(196, 188, 180), (168, 160, 160), (210, 196, 176), (148, 142, 146)], 5+3*i, 1., 2.5-.3*i))
def laisse(r):
    """La laisse de mer : algues brunes, coquillages, petits bouts de bois."""
    a = semis_px([[(0, 0, 0), (1, 0, 0), (1, 1, 1), (2, 1, 0), (3, 2, 1)], [(0, 0, 0), (0, 1, 1), (1, 2, 0), (1, 3, 0)], [(0, 0, 2), (1, 0, 2)], [(0, 0, 3)]], 17, [[(92, 84, 38), (70, 66, 34)], [(116, 104, 46), (104, 72, 44)], [(250, 238, 224), (244, 200, 186)], [(222, 214, 200)]])(r); return a
for i in (1, 2): texture(f"sol_laisse_{i}", laisse)
for i in (1, 2): texture(f"sol_coquilles_{i}", semis_px([[(0, 0, 0), (1, 0, 0), (0, 1, 1), (1, 1, 1)], [(0, 0, 0), (1, 0, 1), (2, 0, 0), (1, 1, 1)], [(0, 0, 1)], FL5[:1]+[(1, 0, 2), (-1, 0, 2), (0, 1, 2), (0, -1, 2), (2, 1, 2)]], 6, [[(252, 240, 226), (246, 210, 194)], [(220, 176, 160), (232, 222, 206)], [(232, 124, 70), (240, 148, 92)]], 0, 4))
def touffe_basse(c0, c1, n=9, h=(3, 7)): return touffe_t(c0, c1, n, h, 1.6, None, .2)
for i in (1, 2): texture(f"touffe_lavande_{i}", touffe_t((104, 122, 92), (140, 156, 122), 10, (10, 15), 1.2, (150, 106, 224), .1))
for i in (1, 2): texture(f"touffe_rase_{i}", touffe_basse((78, 118, 40), (146, 184, 70))); texture(f"touffe_rase_seche_{i}", touffe_basse((150, 134, 68), (214, 196, 112)))
def epi_lavande(r):
    im, d = toile(); pol(d, 16, 32, -np.pi/2, [(0, -.8), (30, -.4), (30, .4), (0, .8)], (112, 124, 92))
    for i in range(9):
        y = 25-i*2.7; w = 6.4*(1-.062*i)
        for x in np.linspace(-1, 1, 5): c = nu((142, 100, 214), r.uniform(.72, 1.22)); pol(d, 16+x*w*.55, y+1.5, -np.pi/2+x*.7, [(0, -1.3), (2.6, -1.5), (4.2, 0), (2.6, 1.5), (0, 1.3)], c)
        r.random() < .6 and pol(d, 16+r.uniform(-3, 3), y, -1.57, [(0, -.6), (1.6, 0), (0, .6)], (206, 176, 250))
    return reduit(im, .4, .04, r)
texture("epi_lavande", epi_lavande)
# ---------------------------------------------------------------- les surfaces pleines : ecorces, pierre, mousse
def lisse(r, nx, ny): g = r.random((ny+1, nx+1)); g[-1] = g[0]; g[:, -1] = g[:, 0]; y, x = np.mgrid[0:G, 0:G]; y = y*ny/G; x = x*nx/G; i, j = y.astype(int), x.astype(int); a, b = y-i, x-j; a = a*a*(3-2*a); b = b*b*(3-2*b); return (g[i, j]*(1-b)+g[i, j+1]*b)*(1-a)+(g[i+1, j]*(1-b)+g[i+1, j+1]*b)*a
def plein(c, k): o = np.zeros((G, G, 4), np.uint8); o[..., :3] = np.clip(np.array(c)*np.asarray(k)[..., None], 0, 255); o[..., 3] = 255; return o
def ecorce(c, f=1., raye=0.):
    """Des fibres en long, des fentes sombres, des paves de tons differents : 16 vrais pixels."""
    def g(r):
        y, x = np.mgrid[0:16, 0:16]; col = r.random(16); k = .80+.16*np.kron(r.random((4, 4)), np.ones((4, 4)))+.16*col[None, :]+.10*r.random((16, 16))
        for _ in range(int(9*f)): a, b, l = int(r.integers(16)), int(r.integers(16)), int(r.integers(3, 8)); k[np.arange(b, b+l) % 16, a] *= .66
        for _ in range(int(6*f)): a, b, l = int(r.integers(16)), int(r.integers(16)), int(r.integers(2, 6)); k[np.arange(b, b+l) % 16, a] *= 1.18
        if raye:
            for _ in range(5): a, b = int(r.integers(13)), int(r.integers(16)); k[b, a:a+int(r.integers(2, 5))] *= 1+raye
        o = np.zeros((16, 16, 4), np.uint8); o[..., :3] = np.clip(np.array(c)*k[..., None], 0, 255); o[..., 3] = 255; return o
    return g
texture("ecorce_cerisier", ecorce((102, 74, 58), 1., .30)); texture("ecorce_olivier", ecorce((146, 120, 90), 1.3)); texture("ecorce_pin", ecorce((104, 76, 56), 1.1)); texture("ecorce_cypres", ecorce((120, 90, 66), 1.2)); texture("ecorce_erable", ecorce((112, 94, 78), .8, .12)); texture("ecorce_chene", ecorce((112, 94, 74), 1.2)); texture("ecorce_figuier", ecorce((158, 144, 122), .7))
def bambou(r):
    k = .86+.18*lisse(r, 8, 1)+.06*lisse(r, 16, 8); o = plein((132, 172, 58), k).astype(float); o[0:2, :, :3] = np.array((206, 196, 140)); o[2:4, :, :3] *= .74; o[4:7, :, :3] = o[4:7, :, :3]*.5+np.array((190, 198, 120))*.5; o[-1:, :, :3] *= .8; o = np.repeat(np.repeat(o[::2], 2, 0), 1, 1); return np.clip(o, 0, 255).astype(np.uint8)
texture("canne", bambou)
def mousse(c):
    def f(r): k = .66+.34*lisse(r, 8, 8)+.42*np.kron(r.random((G//2, G//2)), np.ones((2, 2)))*lisse(r, 4, 4)+.16*r.random((G, G)); return plein(c, k)
    return f
texture("mousse", mousse((124, 150, 44)))
def mousse_bord(r):
    o = mousse((120, 146, 44))(r); h = 15+9*lisse(r, 5, 1)[0]+5*r.random(G); y = np.arange(G)[:, None]; o[y > h[None, :], 3] = 0; return o
texture("mousse_bord", mousse_bord)
def pierre(c, tach=((214, 200, 184), (150, 142, 150), (176, 158, 152))):
    """La pierre des images : des taches creme, grises et mauves, sans joints."""
    def f(r):
        q = np.kron(r.random((G//2, G//2)), np.ones((2, 2))); n = lisse(r, 6, 6); o = np.zeros((G, G, 3))+np.array(c); m = np.kron(r.random((G//4, G//4)), np.ones((4, 4))); m = np.roll(m, 1, 0)*.5+m*.5
        for i, t in enumerate(tach): w = np.clip((np.roll(np.roll(n, 9*i, 0), 5*i, 1)+.35*np.roll(m, i, 1)-.72)*4, 0, 1)[..., None]*.7; o = o*(1-w)+np.array(t)*w
        o *= (.90+.16*q+.06*r.random((G, G)))[..., None]; return np.dstack([np.clip(o, 0, 255), np.full((G, G), 255)]).astype(np.uint8)
    return f
texture("pierre", pierre((184, 176, 172)))
if __name__ == "__main__":
    import os; os.makedirs(DOSSIER, exist_ok=True)
    
    l = list(TEX); o = Image.new("RGBA", (10*132, ((len(l)+9)//10)*132), (60, 90, 120, 255))
    for i, n in enumerate(l): im = Image.fromarray(TEX[n]).resize((128, 128), 0); o.paste(im, (i % 10*132, i//10*132), im)
    o.convert("RGB").save("/tmp/ile/tex.png"); print(len(l), "textures")
def pierre_statue():
    """Le marbre du colosse : des cubes d'un demi-bloc, une arete claire en haut, un joint discret, une veine ocre de loin en loin."""
    r = np.random.default_rng(909); a = np.ones((G, G, 4))*255; y, x = np.mgrid[0:G, 0:G]; g = np.kron(r.random((G//2, G//2)), np.ones((2, 2)))
    for i in range(2):
        for j in range(2):
            q = (slice(16*i, 16*i+16), slice(16*j, 16*j+16)); a[q][..., :3] = np.array((255, 249, 238))*(1-.03*r.random())
    a[..., :3] *= (1-.04*g+.015*np.sin(x*.4+y*.2))[..., None]; b = (x % 16 == 0) | (x % 16 == 15); a[b, :3] *= .955; a[(y % 16 == 0), :3] *= 1.02; a[(y % 16 == 15), :3] *= .90
    return np.clip(a, 0, 255).astype(np.uint8)
TEX["cube_statue"] = pierre_statue()
def cubes_unis(nom, base, tons=.10, veine=0.):
    """Quatre cubes d'un demi-bloc, d'une seule matiere : du bois peint, des tuiles."""
    r = np.random.default_rng(sum(ord(c) for c in nom)); a = np.ones((G, G, 4))*255; y, x = np.mgrid[0:G, 0:G]
    for i in range(2):
        for j in range(2): a[16*i:16*i+16, 16*j:16*j+16, :3] = np.array(base, float)*(1+tons*(r.random()-.5))
    a[..., :3] *= (1-.06*np.kron(r.random((G//2, G//2)), np.ones((2, 2)))+veine*np.sin(x*1.1+np.sin(y*.3)))[..., None]; a[(x % 16 == 15) | (y % 16 == 15), :3] *= .80; a[(y % 16 == 0), :3] *= 1.08; return np.clip(a, 0, 255).astype(np.uint8)
TEX["cube_tuile"] = cubes_unis("cube_tuile", (92, 196, 176)); TEX["cube_poutre"] = cubes_unis("cube_poutre", (168, 88, 58), .10, .05)
for n_, c_, t_, v_ in (("cube_sarcelle", (52, 122, 122), .16, 0.), ("cube_charbon", (58, 54, 56), .5, 0.), ("cube_noir", (54, 44, 42), .2, 0.), ("cube_poterie", (196, 104, 68), .12, .03), ("cube_racine", (150, 86, 48), .16, .10)): TEX[n_] = cubes_unis(n_, c_, t_, v_)
def bronze_vieux():
    """Du bronze verdi : un fond brun dore, de grandes plages vert-de-gris en gros pixels."""
    r = np.random.default_rng(77); a = cubes_unis("cube_bronze", (156, 122, 74), .16).astype(float); q = np.kron(r.random((G//4, G//4)), np.ones((4, 4))); q = (q+np.roll(q, 2, 0)+np.roll(q, 3, 1))/3; m = q > .44; f = np.kron(r.random((G//2, G//2)), np.ones((2, 2))); a[m, :3] = np.array((96, 160, 138))*(.82+.32*f)[m][:, None]; return np.clip(a, 0, 255).astype(np.uint8)
TEX["cube_bronze"] = bronze_vieux()
