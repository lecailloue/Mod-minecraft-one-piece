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
def texture(nom, f): r = rg(nom); TEX[nom] = f(r)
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
def etoile(L, w):  # la feuille d'erable : cinq pointes
    o = []
    for i, (t, l) in enumerate(((-1.9, .55), (-.95, .8), (0, 1.), (.95, .8), (1.9, .55))): o += [(L*.42+np.cos(t-.42)*L*.2, np.sin(t-.42)*L*.2), (L*.42+np.cos(t)*L*.58*l, np.sin(t)*L*.58*l)]
    return o+[(L*.42+np.cos(2.35)*L*.2, np.sin(2.35)*L*.2), (0, .3), (0, -.3)]
def lobes(L, w):  # la feuille de figuier
    o = [(0, -.4)]
    for t, l in ((-1.7, .55), (-.85, .8), (0, 1.), (.85, .8), (1.7, .55)): o += [(L*.4+np.cos(t-.30)*L*.55*l, np.sin(t-.30)*L*.55*l), (L*.4+np.cos(t+.30)*L*.55*l, np.sin(t+.30)*L*.55*l), (L*.4+np.cos(t+.44)*L*.27, np.sin(t+.44)*L*.27)]
    return o+[(0, .4)]
for i in (1, 2, 3): texture(f"cerisier_{i}", bouquet_fleurs)
for i in (1, 2): texture(f"olivier_{i}", bouquet_feuilles((186, 198, 162), 7.2, 1.25, 40, (120, 104, 84), 13.4, 2.5, .42, extra=olives if i == 2 else None))
def aiguilles(c, n=150, L=(4, 7.5), l=.42):
    def f(r):
        im, d = toile()
        for _ in range(n): t, k = r.random()*6.28, np.sqrt(r.random())*10.5; a = t+r.uniform(-.9, .9); q = r.uniform(.62, 1.18); pol(d, 16+np.cos(t)*k, 16+np.sin(t)*k, a, [(0, -l), (r.uniform(*L), 0), (0, l)], nu(c, q))
        return reduit(im, .36, .06, r)
    return f
texture("pin_1", aiguilles((92, 132, 62), 210)); texture("pin_2", aiguilles((92, 132, 62), 170, (5, 8.5)))
def rameau_cypres(r):
    im, d = toile()
    for _ in range(120): x, y = r.uniform(4, 28), r.uniform(4, 31); k = r.uniform(.55, 1.12); a = -np.pi/2+(x-16)*.03+r.uniform(-.28, .28); pol(d, x, y+2, a, [(0, -1.1), (r.uniform(4, 8), -.5), (r.uniform(6, 10), 0), (r.uniform(4, 8), .5), (0, 1.1)], nu((74, 112, 62), k))
    return reduit(im, .42, .07, r)
for i in (1, 2): texture(f"cypres_{i}", rameau_cypres)
for i in (1, 2): texture(f"erable_{i}", bouquet_feuilles((236, 232, 222), 8.6, 1, 26, (110, 76, 60), 12.6, 3.5, .34, etoile))
texture("figuier_1", bouquet_feuilles((94, 142, 66), 12.5, 1, 12, (120, 104, 84), 10.5, 5.2, .34, lobes)); texture("laurier_1", bouquet_feuilles((70, 112, 54), 8.4, 2., 30, (86, 72, 48), 12.8, 3., .5)); texture("azalee_1", bouquet_feuilles((104, 146, 58), 6.2, 1.9, 38, (92, 74, 50), 13., 2.4, .46))
texture("bosquet_1", bouquet_feuilles((112, 142, 66), 6.6, 2.1, 36, (92, 74, 50), 13., 2.6, .5)); texture("bosquet_2", bouquet_feuilles((112, 142, 66), 5.4, 1.8, 46, (92, 74, 50), 13.2, 2.2, .5)); texture("lierre_1", bouquet_feuilles((86, 134, 50), 7.6, 1, 30, (86, 72, 48), 14., 3., .5, etoile))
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
def ecorce(c, f=1., raye=0., plaque=0.):
    """Des fibres en long, des fissures sombres, des plaques ou des anneaux selon l'essence."""
    def g(r):
        k = .78+.30*lisse(r, 8, 1)+.20*lisse(r, 16, 2)*f+.10*(np.kron(r.random((G//4, G)), np.ones((4, 1)))-.5); fis = lisse(r, 8, 1)*.7+lisse(r, 16, 2)*.3; k[fis < .36] *= .66; k[(fis > .36) & (fis < .42)] *= .84
        if raye: q = lisse(r, 3, 16); k[q > .74] *= 1+raye
        if plaque: q = lisse(r, 5, 5); k[(np.abs(q-np.roll(q, 1, 0)) > .10) | (np.abs(q-np.roll(q, 1, 1)) > .10)] *= .7; k[q > .6] *= 1+plaque
        return plein(c, k)
    return g
texture("ecorce_cerisier", ecorce((104, 74, 60), 1., .22)); texture("ecorce_olivier", ecorce((148, 122, 94), 1.3)); texture("ecorce_pin", ecorce((124, 86, 60), .9, .10)); texture("ecorce_cypres", ecorce((122, 92, 68), 1.2)); texture("ecorce_erable", ecorce((112, 94, 78), .7, .1)); texture("ecorce_figuier", ecorce((156, 142, 122), .5))
def bambou(r):
    k = .86+.18*lisse(r, 8, 1)+.06*lisse(r, 16, 8); o = plein((132, 172, 58), k).astype(float); o[0:2, :, :3] = np.array((206, 196, 140)); o[2:4, :, :3] *= .74; o[4:7, :, :3] = o[4:7, :, :3]*.5+np.array((190, 198, 120))*.5; o[-1:, :, :3] *= .8; return np.clip(o, 0, 255).astype(np.uint8)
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
    for n, a in TEX.items(): Image.fromarray(a).save(DOSSIER+n+".png", optimize=True)
    l = list(TEX); o = Image.new("RGBA", (10*132, ((len(l)+9)//10)*132), (60, 90, 120, 255))
    for i, n in enumerate(l): im = Image.fromarray(TEX[n]).resize((128, 128), 0); o.paste(im, (i % 10*132, i//10*132), im)
    o.convert("RGB").save("/tmp/ile/tex.png"); print(len(l), "textures")
