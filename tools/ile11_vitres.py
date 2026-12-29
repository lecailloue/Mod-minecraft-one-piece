"""Les fenetres d'Elyshimasi. Chaque baie est un seul dessin decoupe en blocs : un cadre de bois en relief qui suit l'ouverture, de fins croisillons,
un verre transparent a peine dore, des rideaux, une lanterne ou un pot derriere certaines ; et quatre grands vitraux peints a la main.
Charge par ile0_blocs.py ; l'ile choisit les morceaux dans tools/ile11/vitres.py. Repere : x de gauche a droite vu du nord-ouest du bloc (0 = ouest), dehors est au nord."""
VX, VY = np.meshgrid(np.arange(16), np.arange(16)); BOIS_F, BOIS_C = "minecraft:block/dark_oak_planks", ID+"block/ville/chene_lisse"
def chene_lisse(r): o = img((92, 62, 38), .90+.10*soft(r, 4)+.05*r.random((16, 16))); o[:, ::5, :3] *= .9; return o
add("chene_lisse", "texture", chene_lisse, "", "")
def cintre_(w):
    if w <= 2: return [0]*w
    if w == 3: return [1, 0, 1]
    r = w/2; return [int(round(r-np.sqrt(max(0, r*r-(r-.5-i)**2)))) for i in range(w)]
def rects(m, pas=1):
    """Decoupe un masque en rectangles : le moins de paves possible."""
    m = m.copy(); o = []
    for y in range(0, m.shape[0]):
        for x in range(0, m.shape[1]):
            if not m[y, x]: continue
            w = 1
            while x+w < m.shape[1] and m[y, x+w]: w += 1
            h = 1
            while y+h < m.shape[0] and m[y+h, x:x+w].all(): h += 1
            m[y:y+h, x:x+w] = False; o.append((x, y, w, h))
    return o
def pave_v(x0, y0, z0, x1, y1, z1, t, lum=0):
    """Un pave dont les textures suivent la position : les morceaux voisins se raccordent."""
    x0, y0, z0, x1, y1, z1 = (float(v) for v in (x0, y0, z0, x1, y1, z1)); b = lambda v: round(min(16, max(0, v)), 2); q = {"north": (x1, 16-y1, x0, 16-y0), "south": (x0, 16-y1, x1, 16-y0), "east": (z1, 16-y1, z0, 16-y0), "west": (z0, 16-y1, z1, 16-y0), "up": (x0, z0, x1, z1), "down": (x0, z1, x1, z0)}
    return {"from": [round(x0, 2), round(y0, 2), round(z0, 2)], "to": [round(x1, 2), round(y1, 2), round(z1, 2)], "faces": {f: {"texture": t, "uv": [b(v) for v in uv]} for f, uv in q.items()}, **({"neoforge_data": {"block_light": int(lum), "sky_light": int(lum)}} if lum else {})}
def vitre_(nom, cadre, verre, fins=(), plus=(), lum=9, tex=None, bois=BOIS_F, eclat=0, pierre=None):
    """cadre : masque 16 x 16 (ligne 0 en haut) du bois epais ; fins : paves (x0, y0, x1, y1) des croisillons ; verre : une image RGBA ; plus : des paves en couleurs."""
    E = [pave_v(x, 16-y-h, 5, x+w, 16-y, 11, "#f") for x, y, w, h in rects(cadre if pierre is None else cadre & ~pierre)]+([pave_v(x, 16-y-h, 1.5, x+w, 16-y, 14.5, "#s") for x, y, w, h in rects(pierre)] if pierre is not None else [])+[pave_v(x0, y0, 6.9, x1, y1, 9.1, "#c") for x0, y0, x1, y1 in fins]; g = {"from": [0, 0, 8], "to": [16, 16, 8], "shade": False, "faces": {"north": {"texture": "#v", "uv": [16, 0, 0, 16]}, "south": {"texture": "#v", "uv": [0, 0, 16, 16]}}}
    if eclat: g["neoforge_data"] = {"block_light": eclat, "sky_light": 0}
    if verre is not None and (verre[..., 3] > 0).any(): E.append(g)
    tx = {"f": bois, "c": BOIS_C, **({"s": ID+"block/ville/pierre_creme"} if pierre is not None and pierre.any() else {}), "v": tex or ID+"block/ville/"+nom, "particle": bois}
    for x0, y0, z0, x1, y1, z1, t, l in plus: k = t.split("/")[-1].replace(":", "_"); tx[k] = t; E.append(pave_v(x0, y0, z0, x1, y1, z1, "#"+k, l))
    C[nom] = dict(name=nom, kind="verriere", tex=None, png={} if tex or verre is None else {nom: verre}, fr="Fenêtre d'Elyshimasi", en="Elyshimasi Window", sound="glass", hard=.5, light=lum, tool="pickaxe", bx=[[0, 0, 5, 16, 16, 11]], els=E, tx=tx, cache=nom != "vitre_15", solid=True)
def clair_(r):
    """Le verre : un voile dore, plus dense en bas, deux reflets obliques."""
    o = np.zeros((16, 16, 4)); o[..., :3] = (255, 214, 150); o[..., 3] = 34+VY*1.6; k = (VX+VY) % 16; b = (k == 4) | (k == 5) & (VY > 3); o[b & (VY < 11)] = (236, 248, 252, 96); o[(k == 9) & (VY > 5) & (VY < 13)] = (236, 248, 252, 66); return o
add("verre_clair", "texture", clair_, "", ""); VERRE = ID+"block/ville/verre_clair"
G_, D_V, H_V, B_V = 1, 2, 4, 8     # les cotes ou la baie s'arrete : gauche (x = 0), droite, haut, bas
def corps_v(m, large=False):
    c = np.zeros((16, 16), bool); m & G_ and c.__setitem__((slice(None), slice(0, 2)), True); m & D_V and c.__setitem__((slice(None), slice(14, 16)), True); m & H_V and c.__setitem__((slice(0, 2), slice(None)), True); m & B_V and c.__setitem__((slice(14, 16), slice(None)), True)
    x0, x1, y0, y1 = 2*bool(m & G_), 16-2*bool(m & D_V), 2*bool(m & B_V), 16-2*bool(m & H_V); f = []
    m & G_ or f.append((0, y0, 1, y1)); m & D_V or f.append((15, y0, 16, y1)); m & B_V or f.append((x0, 0, x1, .9))
    large or f.append((7.55, y0, 8.45, y1)); return c, f
TERRE_P, ROSE_P, VERT_P = "minecraft:block/terracotta", "minecraft:block/pink_wool", "minecraft:block/moss_block"
def rideau_(m, c):
    """Un rideau tire de chaque cote de la baie, plus ample en haut, retenu par une embrasse."""
    o = []; h, b = 16-2*bool(m & H_V), 2*bool(m & B_V); et = ID+"block/ville/"+c
    for cote in (G_, D_V):
        if not m & cote: continue
        larg = [(5.5, 6.5, h), (4.5, 2.5, 6.5), (3.5, b, 2.5)] if m & H_V and m & B_V else [(6.5, 9, h), (5.5, 3, 9), (4.5, 0, 3)] if m & H_V else [(3.6, 9, 16), (4.4, b, 9)] if m & B_V else [(4.2, 0, 16)]
        for w, y0, y1 in larg: a = (1.6, 1.6+w) if cote == G_ else (14.4-w, 14.4); o.append((a[0], y0, 9.6, a[1], y1, 10.6, et, 0)); [o.append((a[0]+k, y0, 9.2, a[0]+k+.9, y1, 9.6, et, 0)) for k in np.arange(.4, w-.8, 2)]
        if m & B_V and not m & H_V: a = (1.6, 5.6) if cote == G_ else (10.4, 14.4); o.append((a[0], 8.4, 9.1, a[1], 9.6, 10.8, "minecraft:block/gold_block", 0))
    m & H_V and o.append((0 if not m & G_ else 1.6, 13, 9.4, 16 if not m & D_V else 14.4, 14.2, 11, BOIS_C, 0)); return o
def lampe_v(m): y = 14*bool(m & H_V)+16*(not m & H_V); c = 8 if m & G_ and m & D_V else 11 if m & G_ else 5; return [(c-.4, y-4, 11, c+.4, y, 11.8, ID+"block/ville/acier_noir", 0), (c-2, y-5, 9.6, c+2, y-4, 13.4, ID+"block/ville/acier_noir", 0), (c-1.5, y-9, 10.1, c+1.5, y-5, 12.9, ID+"block/ville/lueur", 15), (c-2, y-10, 9.6, c+2, y-9, 13.4, ID+"block/ville/acier_noir", 0)]
def pot_v(m): c = 8 if m & G_ and m & D_V else 10 if m & G_ else 6; return [(c-2, 2, 9.6, c+2, 5, 13.4, TERRE_P, 0), (c-2.8, 5, 9, c+2.8, 8, 14, VERT_P, 0), (c-2.2, 8, 10, c-.2, 9.6, 12, ROSE_P, 0), (c+.4, 7.6, 9.4, c+2.4, 9.4, 11.4, ROSE_P, 0), (c-1, 6, 8.6, c+.6, 7.6, 9.2, ROSE_P, 0)]
def _tout():
    v = clair_(None)
    for m in range(16):
        c, f = corps_v(m); vitre_(f"vitre_{m}", c, v, f, tex=VERRE); c, f = corps_v(m, True); vitre_(f"vitre_g_{m}", c, v, f, tex=VERRE)
        if m & 3:
            c, f = corps_v(m); [vitre_(f"vitre_r{k}_{m}", c, v, f, rideau_(m, e), tex=VERRE) for k, e in enumerate(("etoffe_creme", "etoffe_rose", "etoffe_turquoise"))]
            if m & H_V: vitre_(f"vitre_l_{m}", c, v, f, lampe_v(m), lum=14, tex=VERRE)
            if m & B_V: vitre_(f"vitre_p_{m}", c, v, f, pot_v(m), tex=VERRE)
_tout()
def ouverture(w, h):
    """Le masque (16 h x 16 w, ligne 0 en haut) de l'ouverture en arc, arrondie par pas de deux pixels, et sa partie vitree."""
    d = cintre_(w); R_ = max(d)+1; o = np.zeros((h*16, w*16), bool); [o.__setitem__((slice(d[i]*16, None), slice(i*16, i*16+16)), True) for i in range(w)]
    a, b = w/2, min(w/2, R_); x = (np.arange(w*8)+.5)/8-a; y = b-(np.arange(h*8)+.5)/8; XX, YY = np.meshgrid(x, y); e = (YY <= 0) | ((XX/a)**2+(YY/b)**2 <= 1.0); e = np.repeat(np.repeat(e, 2, 0), 2, 1); dedans = o & e
    p = np.pad(dedans, 2); v = dedans.copy()
    for i in range(-2, 3):
        for j in range(-2, 3): v &= p[2+i:p.shape[0]-2+i, 2+j:p.shape[1]-2+j]
    v[-2:] = False; ouverture.pierre = o & ~dedans; return o, v, R_, b
def arcs(w):
    """Le haut arrondi d'une baie de w blocs : des rayons partent du milieu ; les grandes ont un eventail de verres teintes."""
    h = max(cintre_(w))+2; o, v, R_, b = ouverture(w, h); pi = ouverture.pierre; n = R_; Y_, X_ = np.mgrid[0:h*16, 0:w*16]; cx, cy = w*8-.5, b*16; r = np.hypot(X_-cx, (Y_-cy)*w/2/b); a = np.degrees(np.arctan2(cy-Y_, X_-cx)); im = np.zeros((h*16, w*16, 4)); base = np.tile(clair_(None), (h, w, 1)); im[v] = base[v]; haut = Y_ < cy
    if w >= 5:
        k = np.clip((a/22.5).astype(int), 0, 7); S_ = np.array([(74, 178, 166, 150), (246, 214, 150, 120), (238, 146, 178, 150), (246, 236, 214, 110)]); q = v & haut & (r > w*4.4); im[q] = S_[k % 4][q]; q2 = v & haut & (r > w*2.0) & (r <= w*4.4); im[q2] = np.array([(250, 226, 170, 90), (190, 226, 224, 96)])[(k//2) % 2][q2]
        t = np.abs((a+11.25) % 22.5-11.25)*np.pi/180*r; L_ = v & haut & (((t < .8) & (r > w*2.0)) | (np.abs(r-w*4.4) < .8) | (np.abs(r-w*2.0) < .8)); im[L_] = (66, 44, 28, 255)
    for c in range(w):
        for l in range(n):
            s = (slice(l*16, l*16+16), slice(c*16, c*16+16)); cad = o[s] & ~v[s]; f = []; X0_ = c*16; bas = Y_[s] >= cy
            # les montants, coupes par la courbe
            for x0, x1 in (((0, 1),) if c else ())+(((15, 16),) if c < w-1 else ()):
                col = v[s][:, x0:x1].all(1) & (bas[:, 0] | (w < 5)); ys = np.flatnonzero(col); ys.size and f.append((x0, 15-ys.max(), x1, 16-ys.min()))
            if w < 5: col = v[s][:, 7:9].all(1); ys = np.flatnonzero(col); ys.size and f.append((7.55, 15-ys.max(), 8.45, 16-ys.min()))
            if int(cy) in range(l*16, l*16+16) and w >= 5 or l*16+16 == int(cy): y0 = max(0, min(15, 16-(int(cy)-l*16))); row = v[s][min(15, max(0, 15-y0))]; xs = np.flatnonzero(row); xs.size and f.append((int(xs.min()), y0, int(xs.max())+1, y0+1.2))
            t = im[s].copy()
            if o[s].any(): vitre_(f"vitre_a{w}_{c}_{l}", cad, t, f, pierre=pi[s])
for _w in range(3, 9): arcs(_w)
# ------------------------------------------------------------------ les vitraux
def peint(w, h, f):
    """f(X, Y) rend (etiquettes, couleurs) : une piece de verre par etiquette, un plomb entre deux pieces."""
    o, v, _, _ = ouverture(w, h); Y_, X_ = np.mgrid[0:h*16, 0:w*16]; lab, coul = f(X_.astype(float), Y_.astype(float)); im = np.zeros((h*16, w*16, 4)); im[..., :3] = coul; r = np.random.default_rng(w*31+h); g = r.random(int(lab.max())+1)*.22+.89; im[..., :3] *= g[lab][..., None]; im[..., :3] *= (.96+.08*r.random((h*16, w*16)))[..., None]; im[..., 3] = 178
    p = (lab != np.roll(lab, -1, 1)) | (lab != np.roll(lab, -1, 0)); im[p] = (48, 38, 40, 255); im[~v] = 0; return o, v, np.clip(im, 0, 255)
def vitrail_(nom, w, h, f):
    o, v, im = peint(w, h, f); pi = ouverture.pierre
    for c in range(w):
        for l in range(h):
            s = (slice(l*16, l*16+16), slice(c*16, c*16+16))
            if o[s].any(): vitre_(f"vitrail_{nom}_{c}_{l}", o[s] & ~v[s], im[s], [(0, 0, 16, .9)] if l % 3 == 2 and l < h-1 and v[s].any() else [], lum=11, eclat=11, pierre=pi[s])
class Verre:
    """Une toile de verre : on pose des formes, chacune avec son etiquette et sa couleur."""
    def __init__(s, X_, Y_): s.X, s.Y = X_, Y_; s.lab = np.zeros(X_.shape, int); s.c = np.zeros(X_.shape+(3,)); s.n = 0
    def met(s, m, c, piece=None): p = np.zeros(m.shape, int) if piece is None else piece.astype(int); p = p-p.min(); s.lab[m] = s.n+1+p[m]; s.n += int(p.max())+2; s.c[m] = np.array(c)[p % len(c)][m] if isinstance(c, list) else c
    def fond(s, cs, w=20, h=22): k = np.floor(s.Y/h); i = np.floor((s.X+(k % 2)*w/2)/w); s.met(np.ones(s.X.shape, bool), cs, (k*17+i*5).astype(int))
    def disque(s, x, y, r, c): s.met(np.hypot(s.X-x, s.Y-y) <= r, c)
    def rayons(s, x, y, r0, r1, n, cs): d = np.hypot(s.X-x, s.Y-y); s.met((d > r0) & (d <= r1), cs, np.floor((np.arctan2(s.Y-y, s.X-x)/np.pi/2+.5)*n).astype(int) % n)
    def trait(s, pts, e0, e1, c):
        P_ = np.array(pts, float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(P_, axis=0).T))]; t = np.linspace(0, l[-1], 160); q = np.stack([np.interp(t, l, P_[:, i]) for i in range(2)], 1); m = np.zeros(s.X.shape, bool)
        for i, (x, y) in enumerate(q): m |= np.hypot(s.X-x, s.Y-y) <= e0+(e1-e0)*i/159
        s.met(m, c)
    def fleurs(s, pts, r, cs):
        for i, (x, y) in enumerate(pts): s.met(np.hypot(s.X-x, (s.Y-y)*1.12) <= r[i % len(r)], cs[i % len(cs)])
    def vagues(s, y0, r, cs):
        """Des vagues en ecailles : des arcs emboites, un rang sur deux decale."""
        k = 0
        for j, yc in enumerate(np.arange(y0+r, s.Y.max()+r*1.6, r*.62)):
            for i, xc in enumerate(np.arange(-r+(j % 2)*r, s.X.max()+2*r, 2*r)):
                d = np.hypot(s.X-xc, s.Y-yc); [s.met((d <= r*q) & (s.Y <= yc+1), cs[e]) for e, q in enumerate((1., .72, .42))]
    def bord(s, e, cs, pas=8): X_, Y_ = s.X, s.Y; W_, H_ = X_.max(), Y_.max(); m = (X_ < e+2) | (X_ > W_-e-2) | (Y_ > H_-e-2); s.met(m, cs, (np.floor(np.where((X_ < e+2) | (X_ > W_-e-2), Y_, X_)/pas)).astype(int)+100*((Y_ > H_-e-2).astype(int)))
TU, TF, TC, RO, RF, RP, OR_, AM, CRM, BR, NU, VI = (58, 168, 158), (24, 104, 104), (150, 216, 206), (240, 140, 176), (214, 92, 140), (252, 200, 218), (246, 190, 82), (252, 214, 130), (250, 238, 212), (92, 58, 44), (60, 74, 128), (132, 112, 176)
def d_palais(X_, Y_):
    g = Verre(X_, Y_); g.fond([TC, (176, 224, 222), CRM, (196, 230, 226)], 26, 24); g.rayons(64, 84, 34, 66, 16, [AM, CRM]); g.disque(64, 84, 35, OR_); g.disque(64, 84, 28, AM); g.disque(64, 84, 15, CRM)
    g.trait([(40, 196), (46, 168), (38, 146), (50, 122), (44, 100)], 8, 4, BR); g.trait([(48, 126), (66, 108), (86, 104), (104, 90)], 4, 2, BR); g.trait([(42, 144), (26, 126), (20, 108)], 3.4, 2, BR); g.trait([(44, 102), (56, 78), (78, 62)], 3.4, 1.8, BR); g.trait([(45, 104), (32, 82), (30, 62)], 3, 1.8, BR)
    r = np.random.default_rng(5); P_ = [(x+r.uniform(-9, 9), y+r.uniform(-8, 8)) for x, y in ((104, 88), (94, 98), (110, 100), (84, 104), (20, 104), (14, 114), (28, 112), (78, 60), (88, 66), (68, 56), (92, 54), (30, 58), (22, 66), (40, 52), (34, 72), (52, 60), (100, 78), (12, 98), (58, 48), (74, 44)) for _ in (0, 1)]; g.fleurs(P_, (8, 6.5, 9, 5.5), (RO, RP, RF, RP, RO))
    g.vagues(170, 15, (TF, TU, CRM)); g.bord(4, [TU, CRM, RO, CRM], 12); return g.lab, g.c
def d_savoir(X_, Y_):
    g = Verre(X_, Y_); k = np.floor((X_+Y_)/16)*50+np.floor((X_-Y_)/16); g.met(np.ones(X_.shape, bool), [AM, CRM, (252, 226, 170), CRM, (240, 206, 150)], k.astype(int)); cx, cy = 64, 82; r = np.hypot(X_-cx, Y_-cy); a = np.degrees(np.arctan2(Y_-cy, X_-cx)); g.rayons(cx, cy, 46, 54, 24, [TU, CRM]); g.disque(cx, cy, 46, TC); g.rayons(cx, cy, 30, 40, 16, [RP, CRM])
    for n, R0, dec, c1, c2 in ((4, 40, 45, RO, RF), (4, 54, 0, TU, TF)):
        for i in range(n): t = np.radians(i*90+dec); u, v = (X_-cx)*np.cos(t)+(Y_-cy)*np.sin(t), -(X_-cx)*np.sin(t)+(Y_-cy)*np.cos(t); l = np.minimum(u*.9, (R0-u)*.32); g.met((u > 0) & (v >= 0) & (v <= l), c1); g.met((u > 0) & (v < 0) & (-v <= l), c2)
    g.disque(cx, cy, 9, OR_); g.disque(cx, cy, 5, CRM)
    for s_ in (-1, 1): m = ((X_-64)*s_ > 0) & ((X_-64)*s_ < 42) & (Y_ > 164-7*np.sin(np.clip((X_-64)*s_/42, 0, 1)*np.pi)) & (Y_ < 186-7*np.sin(np.clip((X_-64)*s_/42, 0, 1)*np.pi)); g.met(m, [CRM, (240, 224, 190)], np.floor((Y_+7*np.sin(np.clip((X_-64)*s_/42, 0, 1)*np.pi))/5).astype(int)); m2 = ((X_-64)*s_ >= 0) & ((X_-64)*s_ < 46) & (np.abs(Y_-190+7*np.sin(np.clip((X_-64)*s_/46, 0, 1)*np.pi)) < 3.4); g.met(m2, RF)
    g.fleurs([(18, 28), (110, 28), (20, 146), (108, 146), (64, 148)], (6,), (OR_, OR_, RO, RO, TU)); g.bord(4, [TU, CRM, OR_, CRM], 13); return g.lab, g.c
def d_lune(X_, Y_):
    g = Verre(X_, Y_); g.fond([(92, 120, 176), (112, 140, 190), VI, (120, 156, 196)], 22, 18); g.rayons(46, 42, 24, 34, 12, [(170, 190, 220), (200, 212, 232)]); g.disque(46, 42, 25, CRM); g.disque(46, 42, 19, (252, 246, 226)); g.trait([(8, 104), (18, 82), (14, 62), (30, 44), (52, 38), (66, 26)], 4, 1.8, BR); g.trait([(18, 80), (36, 74), (56, 72)], 2.6, 1.6, BR)
    r = np.random.default_rng(8); g.fleurs([(x+r.uniform(-5, 5), y+r.uniform(-5, 5)) for x, y in ((66, 26), (58, 32), (52, 40), (30, 42), (22, 50), (14, 60), (56, 70), (48, 76), (62, 76), (36, 72), (12, 74), (38, 34)) for _ in (0, 1)], (5.6, 4.6, 6.4), (RO, RP, RF, RP)); g.vagues(92, 11, (TF, TU, CRM)); g.bord(3, [TU, CRM], 10); return g.lab, g.c
def d_eventail(X_, Y_):
    g = Verre(X_, Y_); g.fond([CRM, (252, 228, 180)], 20, 16); g.rayons(40, 70, 40, 60, 18, [RO, CRM, TU, CRM]); g.rayons(40, 70, 22, 40, 18, [RP, TC]); g.rayons(40, 70, 8, 22, 18, [AM, OR_]); g.disque(40, 70, 8, RF); g.met(Y_ > 71, [TU, TF, CRM], np.floor(X_/9).astype(int)); return g.lab, g.c
vitrail_("palais", 8, 14, d_palais); vitrail_("savoir", 8, 13, d_savoir); vitrail_("lune", 5, 8, d_lune); vitrail_("eventail", 5, 5, d_eventail)
