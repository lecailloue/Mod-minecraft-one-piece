"""L'atelier de sculpture : statues, fontaine de bambou, braseros... Des solides tailles (boites a aretes vives, nappes de tissu, tubes) couverts de petites pierres.
Unite : 1/16 de bloc ; y vers le haut, l'avant de la sculpture est vers +z, le pied au centre du bloc. Voir sculptures.py."""
import numpy as np
from formes import ombre, unit, LUEUR, DOUBLE
from textures import TEX, G
ANIM = {}   # nom -> (images, duree) : les textures qui bougent
def rg(n): return np.random.default_rng(sum(ord(c)*(i*13+7) for i, c in enumerate(n)))
# ------------------------------------------------------------------ les matieres : une mosaique de petites pierres, chacune son ton
def mosaique(nom, tons, tailles=((5, 8), (4, 6)), joint=.86, grain=.05, clair=1.07, sens=0, taches=None):
    r = rg(nom); a = np.zeros((G, G, 3)); y = 0
    while y < G:
        h = min(int(r.integers(*tailles[1])), G-y); h = G-y if G-y-h < 3 else h; x = 0; d = int(r.integers(0, G))
        while x < G:
            w = min(int(r.integers(*tailles[0])), G-x); w = G-x if G-x-w < 3 else w; t = np.array(tons[int(r.integers(len(tons)))], float)*r.uniform(.955, 1.045)
            if taches and r.random() < taches[1]: t = np.array(taches[0][int(r.integers(len(taches[0])))], float)*r.uniform(.93, 1.07)
            p = np.broadcast_to(t, (h, w, 3)).copy(); p[0] *= clair; p[:, 0] *= (1+clair)/2; p[-1] *= joint; p[:, -1] *= (1+joint)/2; xs = (np.arange(x, x+w)+d) % G; a[np.ix_(np.arange(y, y+h), xs)] = p; x += w
        y += h
    a *= 1+grain*(r.random((G, G, 1))*2-1); a = a.transpose(1, 0, 2) if sens else a; o = np.full((G, G, 4), 255, np.uint8); o[..., :3] = np.clip(a, 0, 255); TEX[nom] = o
M_ = [(232, 218, 194), (227, 212, 187), (236, 223, 201), (223, 207, 182), (230, 215, 191)]
def marbre(nom, base, veine, n=4, force=1., nuage=.035):
    """Du marbre poli : un nuage tres doux et quelques veines fines qui serpentent ; l'image se raccorde a elle-meme, sans aucun joint."""
    r = rg(nom); y, x = np.mgrid[0:G, 0:G]/G*2*np.pi
    def onde(k, m): s_ = np.zeros((G, G)); [s_.__iadd__(np.sin(x*int(r.integers(-k, k+1))+y*int(r.integers(-k, k+1))+r.random()*6.28)*r.uniform(.5, 1)) for _ in range(m)]; return s_/m**.5
    a = np.array(base, float)*(1+nuage*onde(2, 5)+.008*onde(4, 5))[..., None]; w = onde(1, 3)
    for i in range(n):
        p, q = [(1, 1), (1, -2), (2, 1), (1, 0), (-1, 2)][i % 5]; v = np.abs(np.sin((x*p+y*q)/2*2+1.1*w*(1 if i % 2 else -1)+.45*onde(2, 3)+r.random()*6.28)); k = np.clip(1.25-v/(.16 if i else .24), 0, 1)*force*(.5 if i else .8)*np.clip(.45+.6*onde(1, 2), 0, 1); a = a*(1-k[..., None])+np.array(veine, float)*k[..., None]
    o = np.full((G, G, 4), 255, np.uint8); o[..., :3] = np.clip(a*(1+.006*(r.random((G, G, 1))*2-1)), 0, 255); TEX[nom] = o
marbre("sc_marbre", (232, 221, 203), (196, 182, 162), 3); marbre("sc_marbre_l", (232, 221, 203), (206, 193, 174), 2, .35, .02); marbre("sc_marbre_b", (220, 208, 188), (186, 171, 150), 3); marbre("sc_creux", (170, 149, 123), (146, 126, 102), 3, .6)
def matiere(nom, base, nuage=.05, grain=.03, stries=0., taches=None, k=3, trait=None):
    """Une matiere unie et douce : des nuances larges, un grain fin, des fibres (stries, le long de l'axe), des taches a bord irregulier (couleur, part)."""
    r = rg(nom); y, x = np.mgrid[0:G, 0:G]/G*2*np.pi; onde = lambda k, m: sum(np.sin(x*int(r.integers(-k, k+1))+y*int(r.integers(-k, k+1))+r.random()*6.28) for _ in range(m))/m**.5
    a = np.array(base, float)*np.ones((G, G, 1)); g = r.random((G//2, G//2)); g = np.kron(g, np.ones((2, 2)))
    if taches:
        w = onde(3, 7)+1.1*(g-.5); t = np.quantile(w, 1-taches[1]); m = np.clip((w-t)/.35, 0, 1)[..., None]; a = a*(1-m)+np.array(taches[0], float)*m
    a = a*(1+nuage*onde(k, 6)+grain*(2*g-1))[..., None]
    if stries: c = r.random((G, 1)); c = (c+np.roll(c, 1))/2; a = a*(1+stries*(2*np.broadcast_to(c.T, (G, G))-1)+stries*.5*(2*np.kron(r.random((4, G)), np.ones((8, 1)))-1))[..., None]
    o = np.full((G, G, 4), 255, np.uint8); o[..., :3] = np.clip(a, 0, 255); TEX[nom] = o
matiere("sc_etoffe", (28, 84, 82), .05, .03, .10); matiere("sc_or", (206, 152, 64), .05, .03, .05); matiere("sc_dore", (180, 126, 60), .05, .04, 0, ((112, 82, 50), .16)); matiere("sc_bronze", (110, 78, 48), .06, .04, 0, ((58, 92, 80), .26)); matiere("sc_patine", (40, 78, 72), .06, .04, 0, ((98, 72, 46), .20))
matiere("sc_feuille", (58, 88, 36), .07, .05); matiere("sc_tige", (88, 78, 36), .06, .05, .10); matiere("sc_canne", (108, 140, 40), .05, .025, .13, ((132, 156, 54), .16)); matiere("sc_noeud", (166, 172, 78), .05, .03, .05); matiere("sc_coeur", (228, 184, 114), .03, .02, .08); matiere("sc_corde", (208, 164, 100), .05, .05, .12); matiere("sc_bois", (82, 53, 37), .06, .03, .18); matiere("sc_bout", (208, 150, 82), .04, .02, .10)
matiere("sc_pierre", (200, 190, 174), .035, .03, 0, ((184, 174, 158), .3)); matiere("sc_pierre_b", (178, 169, 156), .04, .03, 0, ((160, 152, 140), .3)); mosaique("sc_mousse", [(112, 136, 40), (100, 124, 36), (124, 148, 48), (90, 112, 34)], ((3, 5), (3, 5)), .88, .06, 1.04); matiere("sc_bleu", (40, 70, 110), .05, .03, 0, ((32, 58, 96), .3))
mosaique("sc_braise", [(255, 120, 24), (255, 164, 40), (220, 70, 16), (120, 40, 18)], ((2, 5), (2, 5)), .7); matiere("sc_ebene", (48, 40, 38), .08, .06); matiere("sc_nacre", (248, 218, 192), .03, .02); matiere("sc_coeur_fl", (214, 132, 78), .04, .03)
matiere("sc_toile", (236, 224, 200), .025, .025, .05); matiere("sc_coussin", (62, 138, 158), .04, .03, .04); matiere("sc_osier", (178, 128, 74), .04, .05, .10); matiere("sc_bois_mort", (104, 72, 50), .07, .05, .20); matiere("sc_aubier", (176, 132, 88), .05, .04, .10)
matiere("sc_nacre_rose", (246, 196, 186), .03, .02, .06); matiere("sc_nacre_blanc", (250, 240, 226), .02, .02, .05); matiere("sc_etoile", (214, 66, 36), .05, .05); matiere("sc_ocre", (214, 158, 104), .05, .04, .06)
matiere("sc_bordage", (186, 136, 88), .05, .03, .13); matiere("sc_bordage_f", (150, 104, 66), .05, .03, .14); matiere("sc_pin", (214, 170, 116), .04, .03, .10); matiere("sc_peint", (46, 122, 124), .05, .04, .08); matiere("sc_creme", (238, 226, 200), .03, .03, .06); matiere("sc_goudron", (44, 34, 30), .10, .06, .06); matiere("sc_fer", (92, 96, 104), .06, .06); matiere("sc_sable", (226, 200, 148), .04, .06); matiere("sc_ecaille", (150, 178, 196), .06, .06, .05); matiere("sc_pierre_feu", (128, 122, 122), .08, .06); matiere("sc_rouge", (190, 62, 48), .05, .04)
marbre("sc_antique_d", (220, 209, 189), (200, 187, 166), 2, .5, .035); marbre("sc_antique", (216, 205, 184), (168, 152, 130), 4, .9, .06); matiere("sc_antique_c", (200, 186, 162), .07, .07, 0, ((170, 154, 130), .3))   # le marbre des ruines, et le coeur mis a nu par la cassure
def moussu(nom, sur, part, tons=((104, 128, 44), (90, 112, 36), (122, 146, 52), (78, 98, 32))):
    """La mousse gagne la pierre : des taches a bord dechiquete, la matiere se voit entre elles."""
    r = rg(nom); y, x = np.mgrid[0:G, 0:G]/G*2*np.pi; w = sum(np.sin(x*int(r.integers(-5, 6))+y*int(r.integers(-5, 6))+r.random()*6.28) for _ in range(14))/14**.5+1.0*(np.kron(r.random((G//2, G//2)), np.ones((2, 2)))-.5); m = w > np.quantile(w, 1-part); a = TEX[sur].copy(); t = np.array(tons, float)[r.integers(0, len(tons), (G, G))]*(.94+.12*r.random((G, G, 1))); a[m, :3] = np.clip(t, 0, 255)[m]; b = m & ~np.roll(m, -1, 0); a[np.roll(b, 1, 0) & ~m, :3] = (a[np.roll(b, 1, 0) & ~m, :3]*.80).astype(np.uint8); TEX[nom] = a
moussu("sc_antique_m", "sc_antique", .66); moussu("sc_antique_l", "sc_antique", .24); matiere("sc_antique_n", (118, 100, 82), .05, .05); matiere("sc_or_vieux", (188, 146, 74), .05, .05, 0, ((96, 104, 74), .22))
def filet():
    """Le filet de peche : des mailles nouees, sombres."""
    y, x = np.mgrid[0:G, 0:G]; m = ((x+y) % 8 < 1) | ((x-y) % 8 < 1); a = np.zeros((G, G, 4), np.uint8); a[..., :3] = (96, 116, 110); a[..., 3] = np.where(m, 255, 0); TEX["sc_filet"] = a
filet()
def macrame():
    """Le bord ajoure des voiles : un filet de losanges, puis des franges."""
    a = TEX["sc_toile"].copy(); y, x = np.mgrid[0:G, 0:G]; filet = (np.abs((x % 8)-4+(y % 8)-4) % 8 < 2) | (np.abs((x % 8)-(y % 8)) < 1.5) | (y % 16 < 2); a[..., 3] = np.where(filet, 255, 0); TEX["sc_macrame"] = a; b = TEX["sc_toile"].copy(); l = rg("frange").integers(12, 30, 8); b[..., 3] = np.where((x % 4 < 2) & (y < l[x//4]), 255, 0); TEX["sc_frange"] = b
macrame()
# ------------------------------------------------------------------ l'eau et le feu : des images qui se suivent
def eau_qui_tombe():
    r = rg("chute"); H = 32; base = np.zeros((H, G, 4)); s = np.array([(118, 168, 222), (88, 138, 204), (160, 202, 240), (214, 234, 252), (70, 116, 186)], float)
    for x in range(0, G, 4):
        y = 0; d = int(r.integers(H))
        while y < H: h = min(int(r.integers(3, 9)), H-y); k = r.choice(5, p=[.3, .26, .2, .14, .1]); base[(np.arange(y, y+h)+d) % H, x:x+4, :3] = np.minimum(255, s[k]*r.uniform(.96, 1.04)); base[(np.arange(y, y+h)+d) % H, x:x+4, 3] = 255; y += h
    ANIM["sc_chute"] = ([np.roll(base, 4*i, 0).astype(np.uint8) for i in range(8)], 2); TEX["sc_chute"] = ANIM["sc_chute"][0][0]
    F = []; n = 16; g = r.random((8, 8, 3)); ph = r.random((8, 8))
    for f in range(n):
        a = np.zeros((8, 8, 3)); v = .5+.5*np.sin(2*np.pi*(f/n+ph)); c0, c1, c2 = np.array((30, 62, 88.)), np.array((52, 96, 126.)), np.array((132, 178, 200.)); a = c0+(c1-c0)*v[..., None]; m = v > .97; a[m] = c2; o = np.full((G, G, 4), 255, np.uint8); o[..., :3] = np.kron(a, np.ones((4, 4, 1))); F.append(o)
    ANIM["sc_onde"] = (F, 3); TEX["sc_onde"] = F[0]
FL = (8, 14)   # la flamme : 8 x 8 x 14 cubes
def feu(n=16):
    """La flamme est un petit volume de cubes qui se tord : chaque tranche devient une image animee."""
    X, Z = FL[0], FL[0]; Y = FL[1]; r = rg("feu"); x, y, z = np.meshgrid(np.arange(X)-3.5, np.arange(Y), np.arange(Z)-3.5, indexing="ij"); pal = np.array([(255, 246, 150), (255, 222, 84), (255, 178, 38), (252, 128, 20), (228, 82, 14)], float); V = []
    P_ = r.random((8, 4)); H_ = r.random((X, Y, Z)); lang = [(-.4, 0, 10.4, 1.), (-2.4, 1.4, 6.2, .3), (2.4, -1.2, 7.4, .62), (1.4, 2.5, 5.2, .1), (-1.6, -2.4, 6, .8), (3.1, 2, 4, .45), (-3, -1, 4.2, .2)]
    for f in range(n):
        t = 2*np.pi*f/n; d = np.full(x.shape, -9.)
        for i, (lx, lz, h, p) in enumerate(lang):
            hh = h*(1+.16*np.sin(t+6.28*p)+.10*np.sin(2*t+9*p)); w = .55*np.sin(t-y*.55+6.28*P_[i, 0])*y/6; wz = .5*np.cos(t-y*.5+6.28*P_[i, 1])*y/6; k = np.clip(1-y/hh, -1, 1); R_ = (3.0 if i == 0 else 1.9)*np.where(k > 0, np.sqrt(np.maximum(k, 0)), 0)+.12; d = np.maximum(d, np.where(k > 0, 1-np.hypot(x-lx*(1-y*.02)-w, z-lz-wz)/R_, -9))
        on = d > 0; base = (y == 0) & (np.hypot(x, z) < 4.6); on |= base; q = np.clip(y/Y*4.4+np.hypot(x, z)*.42-.55+(H_[x.astype(int), (y+f) % Y, z.astype(int)]-.5)*1.7, 0, 4)
        for k in range(3):   # des etincelles qui montent
            yy = (f/n*Y+k*Y/3) % Y; sx, sz = int(3.5+2.6*np.sin(k*2.1+1)), int(3.5+2.6*np.cos(k*2.7)); j = int(yy)
            if j > 6: on[sx, j, sz] = True; q[sx, j, sz] = 3
        V.append((on, q))
    def img(cou):
        F = []
        for on, q in V:
            o = np.zeros((G, G, 4), np.uint8); o[..., :3] = (255, 150, 30)
            for i, (m, c) in enumerate(cou(on, q)): b = o[(i//4)*16:(i//4)*16+m.shape[0], (i % 4)*8:(i % 4)*8+m.shape[1]]; c = pal[np.clip(np.round(c).astype(int), 0, 4)]; b[m] = np.concatenate([c[m], np.full((m.sum(), 1), 255)], 1).astype(np.uint8)
            F.append(o)
        return F
    ANIM["sc_feu_z"] = (img(lambda on, q: [(on[:, ::-1, k].T, q[:, ::-1, k].T) for k in range(8)]), 2); ANIM["sc_feu_x"] = (img(lambda on, q: [(on[k, ::-1, :], q[k, ::-1, :]) for k in range(8)]), 2)
    ANIM["sc_feu_y"] = (img(lambda on, q: [(on[:, k, :].T, q[:, k, :].T) for k in range(0, 8)]), 2); ANIM["sc_feu_h"] = (img(lambda on, q: [(on[:, k, :].T, q[:, k, :].T) for k in range(8, 14)]), 2)
    for k in ("z", "x", "y", "h"): TEX["sc_feu_"+k] = ANIM["sc_feu_"+k][0][0]
eau_qui_tombe(); feu()
def chute_blanche(n=16):
    """Les filets blancs d'une cascade, qui filent vers le bas ; l'eau se voit entre eux."""
    r = rg("chute_blanche"); a = np.zeros((G, G, 4), np.uint8); a[..., :3] = (236, 249, 252)
    for x in range(G):
        y = int(r.integers(G)); f = .30+.42*(np.sin(x*.9)+np.sin(x*.37+1) > .2); t = 0
        while t < G:
            h = int(r.integers(4, 14)); on = r.random() < f; q = (np.arange(t, min(G, t+h))+y) % G
            if on: a[q, x, 3] = 255; a[q, x, :3] = ((253, 254, 255), (226, 245, 250), (200, 234, 242))[int(r.integers(3))]
            t += h
    ANIM["chute_blanche"] = ([np.roll(a, 2*i, 0) for i in range(n)], 1); TEX["chute_blanche"] = a
    F = []; ph = r.random((8, 8)); s = r.random((8, 8))   # les bouillons du pied : des carres blancs qui clignotent
    for f in range(8): v = np.sin(2*np.pi*(f/8+ph)); o = np.zeros((8, 8, 4), np.uint8); o[..., :3] = np.where(s[..., None] < .5, (253, 254, 255), (222, 243, 248)); o[..., 3] = np.where(v > -.35, 255, 0); F.append(np.kron(o, np.ones((4, 4, 1), np.uint8)))
    ANIM["bouillon"] = (F, 2); TEX["bouillon"] = F[0]
chute_blanche()
def ecume(n=32, L=64):
    """L'ecume du rivage. En travers : quatre blocs le long de la greve ; de haut en bas : de 1,2 bloc sur le sable a 3,6 blocs au large. La vague monte, se dechire et se retire."""
    r = rg("ecume"); u = np.arange(L)/L*2*np.pi; per = lambda k: sum(r.normal()*np.sin(u*j+r.random()*6.28)/j**.7 for j in range(1, k)); b0, b1, b2, b3 = (per(k)/2.2 for k in (5, 6, 9, 9)); d = (np.arange(L)+.5)/L*4.8-1.2; F = []; k = np.fft.fftfreq(L)*L; K = np.hypot(*np.meshgrid(k, k)); bul = lambda c, w: (lambda q: q/q.std())(np.fft.ifft2(np.fft.fft2(r.normal(size=(L, L)))*np.exp(-((K-c)/w)**2)).real); B1, B2 = bul(9, 3), bul(6, 2.5)
    for t in range(n):
        a = 2*np.pi*t/n; o = np.zeros((L, L, 4), np.uint8); o[..., :3] = (240, 250, 252); D = d[:, None]; f = .10-.52*np.sin(a)+.20*b0+.07*b2; monte = .5+.5*np.sin(a+.5); q = D-f[None]
        plein = (q > 0) & (q < .30+.22*monte+.10*b1[None]); dentelle = (q >= 0) & (q < 1.05+.5*monte+.2*b1[None]) & (np.roll(B1, t*2, 1)*.35+np.roll(B1, int(round(5*np.sin(a))), 0) > .25+1.15*q)
        f2 = 1.95-.45*np.sin(a+2.1)+.28*b1+.10*b3; q2 = D-f2[None]; ligne = (np.abs(q2) < .10+.05*np.sin(u*3+a)[None]) | (q2 > 0) & (q2 < .55) & (np.roll(B2, t*2, 0) > 1.0+q2*1.2); f3 = 2.95-.30*np.sin(a+3.6)+.25*b0+.12*b2; ligne3 = (np.abs(D-f3[None]) < .06) & (np.roll(B2, 9, 1) > -.1); m = plein | dentelle | ligne | ligne3; bord = ((D > 3.5) | (D < -1.12)); m &= ~bord
        o[..., 3] = np.where(m, 255, 0); o[plein, :3] = (253, 254, 255); o[ligne & ~plein, :3] = (222, 243, 247); o[ligne3 & ~plein & ~ligne, :3] = (196, 231, 239); F.append(o)
    ANIM["ecume"] = (F, 3); TEX["ecume"] = F[4][::2, ::2].copy()
ecume()
# ------------------------------------------------------------------ les solides
def rot(ax=0., ay=0., az=0.):
    """Degres : autour de z, puis x, puis y."""
    a, b, c = np.radians((ax, ay, az)); X = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); Y = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]]); Z = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]]); return Y@X@Z
class Bloc:
    def __init__(s, nom): s.nom = nom; s.q = []; s.R = rg(nom); s.T = (np.eye(3), np.zeros(3)); s.var = .035
    def pose(s, R=None, t=(0, 0, 0)): s.T = (np.eye(3) if R is None else R, np.array(t, float)); return s
    def face(s, p, mat, c=1., uv=None, fl=0, axe=None):
        """Quatre coins, dans le sens inverse des aiguilles vus de dehors. L'image suit la face ; une grande face est coupee."""
        p = np.asarray(p, float); n = np.cross(p[2]-p[0], p[3]-p[1]); l = np.linalg.norm(n)
        if l < 1e-6: return
        if uv is None:
            for a, b in ((0, 1), (1, 2)):
                L = max(np.linalg.norm(p[b]-p[a]), np.linalg.norm(p[(b+2) % 4]-p[(a+2) % 4]))
                if L > 16.01:
                    k = max(2, int(np.ceil(L/16-.001))); i, j = (0, 1) if a == 0 else (1, 2); o, m = (3, 2) if a == 0 else (0, 3); C = np.broadcast_to(np.asarray(c, float), (4,)) if np.ndim(c) < 2 else c
                    for t in range(k): f0, f1 = t/k, (t+1)/k; q = np.empty((4, 3)); q[i] = p[i]+(p[j]-p[i])*f0; q[j] = p[i]+(p[j]-p[i])*f1; q[o] = p[o]+(p[m]-p[o])*f0; q[m] = p[o]+(p[m]-p[o])*f1; s.face(q, mat, c, None, fl, axe)
                    return
            n = n/l; e = np.array((0, 1., 0)) if axe is None else np.asarray(axe, float); e = e-n*(e@n)
            if np.linalg.norm(e) < .35: e = np.array((0, 0, 1.))-n*n[2]; e = e if np.linalg.norm(e) > .3 else np.array((1., 0, 0))-n*n[0]
            e = e/np.linalg.norm(e); u = np.cross(e, n); uv = np.stack([p@u, -(p@e)], 1)/16; lo = uv.min(0); d = np.floor(lo); uv = uv-d; hi = uv.max(0); uv = uv-np.maximum(0, hi-1); uv = np.clip(uv, 0, 1)
        else: n = n/l; uv = np.asarray(uv, float)
        c = np.asarray(c, float); c = np.broadcast_to(c[..., None] if c.ndim == 1 and len(c) == 4 else c, (4, 3)).astype(float); R, t = s.T; s.q.append([p@R.T+t, uv, mat, c*(1+s.var*(s.R.random()*2-1) if not fl & LUEUR else 1), R@n, fl])
    def boite(s, a, b, mat, R=None, pivot=None, bis=0., arete=None, mats={}, c=1., clair=1.13, axe=None):
        """Une boite de a a b ; bis : l'arete est cassee, et plus claire (matiere « arete »)."""
        a, b = np.minimum(a, b).astype(float), np.maximum(a, b).astype(float); R = np.eye(3) if R is None else R; pv = (a+b)/2 if pivot is None else np.asarray(pivot, float); W = lambda q: (np.asarray(q, float)-pv)@R.T+pv; arete = arete or mat; bis = min(bis, (b-a).min()*.45)
        for ax in range(3):
            for sg in (0, 1):
                i, j = (ax+1) % 3, (ax+2) % 3; q = np.zeros((4, 3)); q[:, ax] = (a, b)[sg][ax]; q[:, i] = np.array((a[i]+bis, b[i]-bis, b[i]-bis, a[i]+bis)); q[:, j] = np.array((a[j]+bis, a[j]+bis, b[j]-bis, b[j]-bis)); q = q if sg else q[::-1]; k = "xyz"[ax]+"-+"[sg]
                if mats.get(k, mat): s.face(W(q), mats.get(k, mat), c, axe=axe)
        if bis:
            for ax in range(3):   # douze aretes, huit coins
                i, j = (ax+1) % 3, (ax+2) % 3
                for si in (0, 1):
                    for sj in (0, 1):
                        e = lambda v, d: (a[d]+bis if v == 0 else b[d]-bis); f = lambda v, d: (a, b)[v][d]; q = np.zeros((4, 3)); q[:, ax] = (a[ax]+bis, b[ax]-bis, b[ax]-bis, a[ax]+bis); q[:, i] = (f(si, i), f(si, i), e(si, i), e(si, i)); q[:, j] = (e(sj, j), e(sj, j), f(sj, j), f(sj, j)); n = np.cross(q[1]-q[0], q[2]-q[0]); q = q if n[i]*(si*2-1)+n[j]*(sj*2-1) > 0 else q[::-1]; s.face(W(q), arete, c*clair)
            for sx in (0, 1):
                for sy in (0, 1):
                    for sz in (0, 1):
                        S = (sx, sy, sz); q = np.array([[((a, b)[S[d]][d] if d == k else (a[d]+bis if S[d] == 0 else b[d]-bis)) for d in range(3)] for k in range(3)]); n = np.cross(q[1]-q[0], q[2]-q[0]); q = q if n@(np.array(S)*2-1) > 0 else q[::-1]; s.face(W([q[0], q[1], q[2], q[2]]), arete, c*clair*1.04)
    def nappe(s, P, mat, bas=None, haut=None, c=None, ferme=True, fl=0, axe=None, sens=True):
        """Une suite d'anneaux P[i, j] (sens inverse des aiguilles vus d'en haut quand ils montent). mat : une matiere, ou f(i, j)."""
        P = np.asarray(P, float); m, n = P.shape[:2]; f = mat if callable(mat) else lambda i, j: mat
        if ferme and m > 1 and sens:   # toujours tournee vers le dehors
            a, b_, d = P[:-1], np.roll(P[:-1], -1, 1), P[1:]; e = np.roll(P[1:], -1, 1); N = np.cross(e-a, d-b_); o = (a+b_+d+e)/4-(P[:-1].mean(1)+P[1:].mean(1))[:, None]/2
            if (N*o).sum() < 0: P = P[:, ::-1]; f_ = f; f = lambda i, j: f_(i, (n-2-j) % n)
        for i in range(m-1):
            for j in range(n if ferme else n-1):
                k = (j+1) % n; t = f(i, j)
                if t: s.face([P[i, j], P[i, k], P[i+1, k], P[i+1, j]], t, 1. if c is None else (c[i, j], c[i, k], c[i+1, k], c[i+1, j]), fl=fl, axe=axe)
        for r, t, sg in ((P[0], bas, -1), (P[-1], haut, 1)):
            if t:
                o = r.mean(0); ax = P[-1].mean(0)-P[0].mean(0); ax = ax if np.linalg.norm(ax) > 1e-6 else np.array((0, 1., 0)); N = sum(np.cross(r[j]-o, r[(j+1) % n]-o) for j in range(n)); k = sg*(N@ax) > 0
                for j in range(n): s.face([o, r[j], r[(j+1) % n], r[(j+1) % n]] if k else [o, r[(j+1) % n], r[j], r[j]], t, fl=fl)
    def tube(s, pts, r, mat, n=6, haut=None, bas=None, phase=0., aplat=1., axe=None, c=None):
        P = np.asarray(pts, float); k = len(P); r = np.broadcast_to(np.asarray(r, float), (k,)); d = unit(np.gradient(P, axis=0)); A = []; ref = np.array((0, 0, 1.)) if abs(d[0][2]) < .8 else np.array((1., 0, 0)); u = unit(ref-d[0]*(ref@d[0]))
        for i in range(k): u = unit(u-d[i]*(u@d[i])); w = np.cross(d[i], u); t = -(np.arange(n)*2*np.pi/n+phase); A.append(P[i]+(np.cos(t)[:, None]*u*aplat-np.sin(t)[:, None]*w*-1*-1)*r[i])
        A = np.array(A); s.nappe(A, mat, bas, haut, axe=axe, c=c); return A
    def motif(s, lignes, o, u, v, px, ep, mat, c=1., cote=None):
        """Un dessin en relief : chaque # devient un cube de px, saillant de ep ; o : le coin en haut a gauche, u vers la droite, v vers le haut."""
        o, u, v = (np.asarray(q, float) for q in (o, u, v)); n = np.cross(u, v); g = np.array([[ch == "#" for ch in l] for l in lignes]); H, W = g.shape; px = px if np.ndim(px) else (px, px); cote = cote or mat; h_ = lambda y, x: 0 <= y < H and 0 <= x < W and g[y, x]
        Q = lambda x, y, z: o+u*x*px[0]-v*y*px[1]+n*z*ep; vu = np.zeros_like(g)
        for y in range(H):
            for x in range(W):
                if g[y, x] and not vu[y, x]:
                    x1 = x
                    while x1+1 < W and g[y, x1+1] and not vu[y, x1+1]: x1 += 1
                    y1 = y
                    while y1+1 < H and g[y1+1, x:x1+1].all() and not vu[y1+1, x:x1+1].any(): y1 += 1
                    vu[y:y1+1, x:x1+1] = True; a, b, d, e = x, x1+1, y, y1+1; s.face([Q(a, e, 1), Q(b, e, 1), Q(b, d, 1), Q(a, d, 1)], mat, c)
        for y in range(H):   # les flancs, d'un seul tenant
            for k, sg in ((-1, 1), (1, -1)):
                x = 0
                while x < W:
                    if h_(y, x) and not h_(y+k, x):
                        a = x
                        while x < W and h_(y, x) and not h_(y+k, x): x += 1
                        d = y if k < 0 else y+1; q = [Q(a, d, 1), Q(x, d, 1), Q(x, d, 0), Q(a, d, 0)]; s.face(q if k < 0 else q[::-1], cote, c*(1.06 if k < 0 else .82))
                    else: x += 1
        for x in range(W):
            for k in (-1, 1):
                y = 0
                while y < H:
                    if h_(y, x) and not h_(y, x+k):
                        a = y
                        while y < H and h_(y, x) and not h_(y, x+k): y += 1
                        d = x if k < 0 else x+1; q = [Q(d, y, 0), Q(d, y, 1), Q(d, a, 1), Q(d, a, 0)]; s.face(q if k < 0 else q[::-1], cote, c*.92)
                    else: y += 1
    def feuille(s, o, d, n, L, l, mat="sc_feuille", c=1.):
        """Une feuille taillee : quatre pans autour d'une nervure, epaisse au milieu. d : vers la pointe ; n : le dessus."""
        o, d = np.asarray(o, float), unit(d); n = np.asarray(n, float); n = unit(n-d*(n@d)); w = np.cross(d, n); p = [o, o+d*L*.24+w*l*.8, o+d*L*.58+w*l, o+d*L-n*l*.15, o+d*L*.58-w*l, o+d*L*.24-w*l*.8]; H = [(o+d*L*.24+n*l*sg*.34, o+d*L*.60+n*l*sg*.38) for sg in (1, -1)]
        for (m0, m1), sg, k in ((H[0], 1, c*1.12), (H[1], -1, c*.78)):
            for q, cote in (([p[0], p[1], m0, m0], 1), ([p[1], p[2], m1, m0], 1), ([p[2], p[3], m1, m1], 1), ([p[0], p[5], m0, m0], -1), ([p[5], p[4], m1, m0], -1), ([p[4], p[3], m1, m1], -1)): v = np.cross(q[2]-q[0], q[3]-q[1])@n*sg; s.face(q if v > 0 else [q[1], q[0], q[3], q[2]], mat, k*(1.06 if cote > 0 else .92))
    def latte(s, a, b, larg, ep, n, mat, bis=0., arete=None, c=1.):
        """Une bande epaisse de a a b, large de larg, tournee vers n."""
        a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b-a); n = np.asarray(n, float); n = unit(n-d*(n@d)); w = np.cross(d, n); L = np.linalg.norm(b-a); T = s.T; R = np.stack([w, d, n], 1); s.T = (T[0]@R, T[0]@a+T[1]); s.boite((-larg/2, 0, -ep/2), (larg/2, L, ep/2), mat, bis=bis, arete=arete, c=c); s.T = T
CLE = ["#######.", "#.....#.", "#.###.#.", "#.#...#.", "#.#####.", "#.......", "########"]
def frise(n, m=CLE): return [l*n for l in m]
