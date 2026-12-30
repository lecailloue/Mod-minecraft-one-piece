"""Elyshimasi : ce qu'a laisse le peuple d'en bas (tools/ile11/cite_eteinte.py). Sa pierre, ses signes graves, sa grande fresque, et tous ses feux, eteints.
Charge par ile0_blocs.py apres ile11_blocs3.py."""
from PIL import ImageDraw
def pierre_antique(k=1., fente=0, mousse=0., use=.10):
    """De grandes pierres taillees, sans joints de briques : un grain doux, une arete usee, des fentes, des eclats, un peu de poussiere claire en haut."""
    def f(r):
        L = 32; y, x = np.mgrid[0:L, 0:L]; o = np.ones((L, L, 4))*255; g = np.kron(r.random((16, 16)), np.ones((2, 2))); G_ = np.kron(soft(r, 4), np.ones((2, 2)))
        o[..., :3] = np.array((226, 215, 194))*k*(.88+.18*G_+.06*g)[..., None]; o[y < 2, :3] *= 1.07; o[y > 29, :3] *= .84; o[x < 2, :3] *= 1.02; o[x > 29, :3] *= .91
        q = np.kron(r.random((16, 16)) < use*.35, np.ones((2, 2), bool)); o[q, :3] *= .80; o[np.roll(q, 1, 0) & ~q, :3] *= 1.07
        for _ in range(1+int(r.integers(0, 2))):   # des veines ocre
            a, b = r.uniform(0, 32), r.uniform(0, 14)
            for _ in range(int(r.integers(12, 26))): o[int(b) % L, int(a) % L, :3] = np.array((190, 164, 126))*k*r.uniform(.94, 1.06); b += .8; a += r.uniform(-1.3, 1.5)
        for _ in range(fente):
            a, b = r.uniform(4, 28), r.uniform(0, 8)
            for _ in range(int(r.integers(14, 34))): i, j = int(b) % L, int(a) % L; o[i, j, :3] = np.array((92, 82, 70))*k; o[i, (j+1) % L, :3] *= 1.05; b += .8; a += r.uniform(-1.2, 1.2)
        if mousse:
            q = np.fft.fftfreq(L)*L; K = np.hypot(*np.meshgrid(q, q)); K[0, 0] = 1; m = np.fft.ifft2(np.fft.fft2(r.normal(size=(L, L)))*K**-1.*(K > 1)).real; m = np.kron(m[::2, ::2], np.ones((2, 2))); m = m > np.quantile(m, 1-mousse); o[np.roll(m, 1, 0) & ~m, :3] *= .82; o[m, :3] = np.array([(104, 118, 72), (90, 104, 62), (118, 130, 82), (80, 94, 56)], float)[np.kron(r.integers(0, 4, (16, 16)), np.ones((2, 2), int))][m]
        return np.clip(o, 0, 255)
    return f
add("pierre_antique", "plein", None, "Pierre antique", "Ancient Stone"); teintes("pierre_antique", pierre_antique(), pierre_antique(.96, 1), pierre_antique(1.03), pierre_antique(.93, 0, 0., .3), pierre_antique(.98, 2))
add("pierre_antique_moussue", "plein", None, "Pierre antique moussue", "Mossy Ancient Stone"); teintes("pierre_antique_moussue", pierre_antique(.96, 0, .3), pierre_antique(.94, 1, .45), pierre_antique(.98, 0, .2))
def dalle_t(k, fente=0):
    def f(r):
        o = pierre_antique(k*.90, fente)(r); y, x = np.mgrid[0:32, 0:32]; b = np.minimum(np.minimum(x, 31-x), np.minimum(y, 31-y)); o[b < 1, :3] *= .66; o[(b >= 3) & (b < 4), :3] *= .86; return np.clip(o, 0, 255)
    return f
add("dallage_antique", "plein", None, "Dallage antique", "Ancient Paving"); teintes("dallage_antique", dalle_t(1.), dalle_t(.95, 1), dalle_t(1.04), dalle_t(.98, 2))
SIGNES = {"soleil": ("Soleil", "Sun", ["......##......", "..#...##...#..", "...#......#...", ".....####.....", "....#....#....", "#..#..##..#..#", "...#.####.#...", "...#.####.#...", "#..#..##..#..#", "....#....#....", ".....####.....", "...#......#...", "..#...##...#..", "......##......"]),
    "vague": ("Vague", "Wave", ["..............", "....####......", "...#....#.....", "..#..##..#....", "..#.#..#.#...#", "#.#.#.##.#..#.", ".#...#...#.#..", "....#...#.#...", "..............", "..##...##...##", "##..#.#..#.#..", ".....#....#...", "##############", ".............."]),
    "poisson": ("Poisson", "Fish", ["..............", "..............", "....#####.....", "..##.....##..#", ".#..#......##.", "#..###..#...#.", "#...#...#...#.", ".#......#..##.", "..##.....##..#", "....#####.....", "..............", ".#..#..#..#..#", "#.##.##.##.##.", ".............."]),
    "porteur": ("Porteur de feu", "Fire Bearer", ["..#.......#...", ".##......##...", ".###.....###..", "..#..###..#...", "..#..###..#...", "..##..#..##...", "...#######....", "....#####.....", ".....###......", ".....###......", "....##.##.....", "....#...#.....", "...##...##....", ".............."]),
    "barque": ("Barque", "Boat", ["......#.......", "......##......", "......####....", "......#####...", "......####....", "......#.......", ".#....#.....#.", ".##########.#.", "..##########..", "...########...", "..............", "#.##.##.##.##.", ".#..#..#..#..#", ".............."]),
    "cristal": ("Cristal", "Crystal", ["......##......", ".....#..#.....", "....#.##.#....", "....#.##.#....", ".#..#.##.#..#.", "#.#.#.##.#.#.#", "#.#.#.##.#.#.#", "#.#.#.##.#.#.#", "#.###.##.###.#", "#...#.##.#...#", ".#..#.##.#..#.", "..#.#....#.#..", "...########...", ".............."]),
    "flamme": ("Flamme", "Flame", [".......#......", "......##......", "......###.....", ".....####.....", "...#.##.##....", "..##.#..##.#..", "..####...###..", ".###..#...##..", ".##..###..###.", ".##..###...##.", "..##..#...##..", "...##....##...", "....######....", ".............."]),
    "oeil": ("Oeil de la montagne", "Eye of the Mountain", ["......##......", ".....#..#.....", "....#....#....", "...#......#...", "..#..####..#..", ".#..#....#..#.", "#..#..##..#..#", "#..#..##..#..#", ".#..#....#..#.", "..#..####..#..", "..............", "#.#.#.##.#.#.#", ".#.#.#..#.#.#.", ".............."])}
def grave(L, k):
    G_ = np.zeros((16, 16), bool); G_[1:15, 1:15] = np.array([[c == "#" for c in l] for l in L]); G_ = np.kron(G_, np.ones((2, 2), bool))
    def f(r):
        o = pierre_antique(k)(r); m = G_ & ~np.kron(r.random((16, 16)) < .05, np.ones((2, 2), bool)); o[m, :3] = o[m, :3]*.52; e = np.roll(m, 1, 0) & ~m; o[e, :3] = np.minimum(255, o[e, :3]*1.12); h = m & ~np.roll(m, 1, 0); o[h, :3] *= .80; return o
    return f
for n, (fr, en, L) in SIGNES.items(): add(f"pierre_gravee_{n}", "cube", None, f"Pierre gravée : {fr.lower()}", f"Carved Stone: {en}"); teintes(f"pierre_gravee_{n}", grave(L, 1.), grave(L, .95))
# ---- la grande fresque : 9 blocs de long, 3 de haut. Ils arrivent par la mer ; ils portent le feu sous la montagne ; la ville vit ; le cristal pousse et les feux meurent.
def fresque():
    W, Hh = 144, 48; r = np.random.default_rng(77); im = Image.new("RGB", (W, Hh), (206, 186, 148)); d = ImageDraw.Draw(im); BRUN, ROUGE, OCRE, BLEU, NOIR, BLANC, LILAS = (112, 70, 44), (172, 70, 44), (212, 148, 52), (62, 128, 138), (58, 46, 42), (232, 222, 198), (142, 112, 176)
    for x in range(0, W, 8): d.rectangle((x, 0, x+3, 1), fill=ROUGE); d.rectangle((x+4, 1, x+7, 2), fill=ROUGE); d.rectangle((x, 45, x+3, 46), fill=ROUGE); d.rectangle((x+4, 46, x+7, 47), fill=ROUGE)
    def homme(x, y, feu=0, c=BRUN, couche=False):
        if couche: d.rectangle((x, y-1, x+7, y), fill=c); d.rectangle((x+8, y-2, x+9, y-1), fill=c); return
        d.rectangle((x+1, y-9, x+2, y-8), fill=c); d.polygon([(x, y-7), (x+3, y-7), (x+4, y-2), (x-1, y-2)], fill=c); d.line((x, y-1, x, y), fill=c); d.line((x+3, y-1, x+3, y), fill=c)
        if feu: d.line((x+4, y-6, x+6, y-8), fill=c); d.line((x+6, y-10, x+6, y-7), fill=NOIR); flamme(x+6, y-11, feu)
    def flamme(x, y, k):
        if k == 1: d.rectangle((x-1, y-2, x+1, y), fill=ROUGE); d.rectangle((x, y-3, x, y-1), fill=OCRE)
        else: d.point((x, y), fill=NOIR); d.point([(x+1, y-2), (x, y-4)], fill=(150, 140, 124))
    d.rectangle((0, 34, 40, 44), fill=BLEU)   # 1 : la mer et les barques
    for y in (35, 38, 41): [d.arc((x, y, x+5, y+4), 180, 360, fill=BLANC) for x in range(-2+(y % 2)*3, 38, 6)]
    for x, y in ((3, 33), (22, 30)): d.polygon([(x, y), (x+15, y), (x+12, y+4), (x+3, y+4)], fill=BRUN); d.line((x+7, y-16, x+7, y), fill=NOIR); d.polygon([(x+8, y-15), (x+14, y-5), (x+8, y-3)], fill=BLANC); d.rectangle((x+8, y-10, x+11, y-9), fill=ROUGE); [d.rectangle((x+q, y-3, x+q+1, y-1), fill=BRUN) for q in (2, 5, 10)]
    d.ellipse((13, 5, 21, 13), fill=OCRE); [d.line((17+int(7*np.cos(a)), 9+int(7*np.sin(a)), 17+int(5.4*np.cos(a)), 9+int(5.4*np.sin(a))), fill=OCRE) for a in np.arange(0, 6.28, .785)]
    d.polygon([(38, 44), (50, 14), (58, 6), (68, 12), (78, 6), (92, 5), (140, 5), (143, 12), (143, 44)], fill=(150, 122, 88)); d.polygon([(46, 44), (52, 26), (62, 16), (90, 11), (134, 11), (140, 20), (140, 44)], fill=(226, 206, 166))   # 2 : la montagne, creuse
    for q, x in enumerate((44, 52, 60)): homme(x, 43, 1)
    d.line((40, 44, 140, 44), fill=BRUN)
    for x, h in ((68, 12), (77, 18), (87, 13)): d.rectangle((x, 43-h, x+7, 43), fill=BLANC); d.rectangle((x-1, 42-h, x+8, 43-h), fill=ROUGE); d.rectangle((x+3, 39, x+4, 43), fill=NOIR); [d.point((x+a, 43-h+b), fill=NOIR) for a in (1, 6) for b in range(4, h-4, 4)]; flamme(x+3, 41-h, 1)   # 3 : la ville
    for x, h, c in ((97, 20, BLEU), (102, 27, LILAS), (108, 16, BLEU), (113, 23, LILAS)): d.polygon([(x, 43), (x+5, 43), (x+6, 43-h+4), (x+3, 43-h), (x-1, 43-h+5)], fill=c); d.line((x+2, 41, x+2, 43-h+4), fill=BLANC)   # 4 : le cristal
    homme(119, 43, 2, (128, 104, 82)); [homme(128, y, 0, NOIR, True) for y in (42, 36, 30)]; [d.line((126, y+1, 139, y+1), fill=BRUN) for y in (42, 36, 30)]; flamme(133, 22, 2); d.arc((128, 16, 138, 24), 180, 360, fill=NOIR)
    o = np.asarray(im, float); b = np.kron(r.random((Hh//2, W//2)), np.ones((2, 2))); q = np.fft.fftfreq(W)*W; p = np.fft.fftfreq(Hh)*Hh; K = np.hypot(*np.meshgrid(q, p)); K[0, 0] = 1; m = np.fft.ifft2(np.fft.fft2(r.normal(size=(Hh, W)))*K**-1.3*(K > 1)).real; m /= m.std(); pl = np.array((206, 188, 154.)); o = o*.80+pl*.20; o *= (.93+.10*b)[..., None]; o[m > 1.35] = (186, 176, 156); o[(m > 1.22) & (m <= 1.35)] *= .72; o[m < -1.7] *= .82
    return np.clip(o, 0, 255)
FR_ = fresque()
def coupe(i, j): return lambda r: np.dstack([FR_[j*16:j*16+16, i*16:i*16+16], np.full((16, 16), 255.)])
for i in range(9):
    for j in range(3): add(f"fresque_{i}{j}", "cube", None, "Fresque du peuple d'en bas", "Mural of the People Below"); teintes(f"fresque_{i}{j}", coupe(i, j))
# ---- la mosaique et la peinture du tombeau du roi : un point = deux pixels ; une branche de cerisier en fleurs, des vagues en ecailles, un cadre a la grecque
SARC, SARC2, ROSE_, ROSE2, BOIS_, FOND = (46, 104, 108), (74, 138, 138), (196, 92, 104), (226, 138, 142), (92, 60, 52), (222, 206, 176)
def grec(im, x0, y0, n, sens, c=SARC):
    """Une bande de grecques, sept points de haut, un motif tous les huit points ; sens : h ou v."""
    L = ["#######.", "#.....#.", "#.###.#.", "#.#...#.", "#.#####.", "#.......", "########"]
    for k in range(n):
        for j in range(7): x, y = (x0+k, y0+j) if sens == "h" else (x0+j, y0+k); L[j][k % 8] == "#" and 0 <= x < im.width and 0 <= y < im.height and im.putpixel((x, y), c)
def branche(im, P_, r, fleurs, graine):
    """Une branche qui serpente, ses rameaux, des fleurs a cinq petales."""
    d = ImageDraw.Draw(im); g = np.random.default_rng(graine)
    for a, b, w in P_: d.line([a, b], fill=BOIS_, width=w)
    for x, y in fleurs:
        for dx, dy in ((0, -2), (2, 0), (-2, 0), (1, 2), (-1, 2)): d.rectangle((x+dx, y+dy, x+dx+1, y+dy+1), fill=ROSE_ if g.random() < .55 else ROSE2)
        d.rectangle((x, y, x+1, y+1), fill=(238, 196, 120))
def ondes(im, x0, y0, x1, y1, r, monte=None):
    """Des vagues en ecailles ; monte(x) : la hauteur du flot."""
    d = ImageDraw.Draw(im)
    for n in range(0, 40):
        y = y0+n*r//2; 
        if y > y1+r: break
        for k in range(-1, (x1-x0)//(2*r)+2):
            x = x0+k*2*r+(n % 2)*r
            if monte and y-r//2 < monte(x): continue
            for q, c in ((r, SARC), (r-1, FOND), (r-3, SARC2), (r-4, FOND), (r-6, SARC), (r-7, FOND)): q > 0 and d.pieslice((x-q, y-q, x+q, y+q), 180, 360, fill=c)
def vieillir(im, graine, fente=()):
    """Les tesselles : un joint entre les points, des tons qui varient, des manques, une fente."""
    W, Hh = im.size; r = np.random.default_rng(graine); o = np.kron(np.asarray(im, float), np.ones((2, 2, 1))); t = np.kron(r.random((Hh, W)), np.ones((2, 2))); o *= (.88+.18*t)[..., None]; y, x = np.mgrid[0:Hh*2, 0:W*2]; o[(x % 8 == 7) | (y % 8 == 7)] *= .90
    q = np.fft.fftfreq(W)*W; p = np.fft.fftfreq(Hh)*Hh; K = np.hypot(*np.meshgrid(q, p)); K[0, 0] = 1; m = np.fft.ifft2(np.fft.fft2(r.normal(size=(Hh, W)))*K**-1.2*(K > 1)).real; m = np.kron(m/m.std(), np.ones((2, 2))); o[m > 1.75] = np.array((176, 164, 142))*(.9+.14*t)[m > 1.75][:, None]; o[(m > 1.6) & (m <= 1.75)] *= .74; v = m < -1.9; o[v] = o[v]*.5+np.array((96, 116, 60))*.5
    for a, b in fente:
        n = int(max(abs(b[0]-a[0]), abs(b[1]-a[1])))*2
        for k in range(n+1): xx, yy = int(2*(a[0]+(b[0]-a[0])*k/n))+int(r.integers(-1, 2)), int(2*(a[1]+(b[1]-a[1])*k/n))+int(r.integers(-1, 2)); o[max(0, yy-1):yy+2, max(0, xx-1):xx+2] = (58, 50, 44)
    return np.clip(o, 0, 255)
def mosaique():
    """Le sol du tombeau : seize blocs sur neuf."""
    im = Image.new("RGB", (128, 72), FOND); d = ImageDraw.Draw(im); d.rectangle((0, 0, 127, 71), outline=SARC); [grec(im, 2, y, 124, "h") for y in (2, 63)]; [grec(im, x, 11, 50, "v") for x in (2, 119)]; d.rectangle((10, 10, 117, 61), outline=SARC)
    ondes(im, 12, 40, 62, 60, 9, lambda x: 58-15*np.exp(-((x-30)/15.)**2)); d.rectangle((0, 62, 127, 71), fill=FOND); d.rectangle((1, 11, 9, 61), fill=FOND); d.rectangle((10, 11, 10, 61), fill=SARC); d.rectangle((11, 61, 116, 61), fill=SARC); grec(im, 2, 63, 124, "h"); grec(im, 2, 11, 50, "v"); d.line((0, 0, 0, 71), fill=SARC); d.line((0, 71, 127, 71), fill=SARC)
    branche(im, [((116, 44), (98, 40), 3), ((98, 40), (84, 32), 3), ((84, 32), (66, 30), 2), ((66, 30), (48, 22), 2), ((48, 22), (38, 24), 1), ((84, 32), (78, 20), 2), ((78, 20), (68, 15), 1), ((98, 40), (92, 52), 2), ((92, 52), (80, 55), 1), ((66, 30), (58, 38), 1), ((106, 42), (108, 28), 2), ((108, 28), (100, 18), 1)], 3, [(38, 22), (46, 18), (54, 26), (60, 38), (68, 14), (76, 20), (72, 32), (84, 26), (90, 34), (100, 18), (108, 26), (80, 54), (90, 48), (104, 36), (62, 24)], 5); return vieillir(im, 31, [((70, 71), (78, 60)), ((78, 60), (92, 56)), ((92, 56), (108, 58)), ((108, 58), (127, 50)), ((92, 56), (98, 46))])
def peinture():
    """Le mur derriere le roi : seize blocs sur sept ; a gauche la branche dans son cadre, a droite le grand flot."""
    im = Image.new("RGB", (128, 56), FOND); d = ImageDraw.Draw(im); grec(im, 0, 1, 128, "h"); d.rectangle((0, 9, 127, 9), fill=SARC); d.rectangle((42, 9, 44, 55), fill=SARC); d.rectangle((43, 9, 43, 55), fill=FOND); d.rectangle((0, 9, 1, 55), fill=SARC); d.rectangle((126, 9, 127, 55), fill=SARC)
    ondes(im, 46, 16, 126, 56, 11, lambda x: 40-26*np.exp(-((x-94)/20.)**2)-6*np.exp(-((x-58)/9.)**2)); d.rectangle((42, 10, 44, 55), fill=SARC); d.rectangle((43, 10, 43, 55), fill=FOND); d.rectangle((126, 9, 127, 55), fill=SARC); d.rectangle((0, 9, 41, 55), fill=FOND); d.rectangle((0, 9, 1, 55), fill=SARC)
    branche(im, [((4, 46), (14, 38), 3), ((14, 38), (22, 28), 2), ((22, 28), (34, 20), 2), ((14, 38), (28, 40), 2), ((28, 40), (38, 34), 1), ((22, 28), (18, 18), 1), ((28, 40), (34, 48), 1)], 3, [(34, 18), (28, 24), (20, 16), (38, 32), (30, 36), (34, 48), (14, 32), (22, 42), (10, 40)], 9); return vieillir(im, 47, [((100, 9), (104, 22)), ((104, 22), (98, 34))])
MO_, PE_ = mosaique(), peinture()
def morceau(A_, i, j): return lambda r: np.dstack([A_[j*16:j*16+16, i*16:i*16+16], np.full((16, 16), 255.)])
for nom_, A_, w_, h_, fr_, en_ in (("mosaique", MO_, 16, 9, "Mosaïque du tombeau", "Tomb Mosaic"), ("peinture", PE_, 16, 7, "Peinture du tombeau", "Tomb Painting")):
    for i in range(w_):
        for j in range(h_): n = f"{nom_}_{i:02d}{j}"; add(n, "cube", None, fr_, en_, cache=True); teintes(n, morceau(A_, i, j))
# ---- les matieres des feux morts
def tache(c, k=.16): return lambda r: img(c, 1-k/2+k*soft(r, 4)+.10*(r.random((16, 16))-.5))
def vieux_bronze(r): o = img((122, 92, 58), .82+.24*soft(r, 4)+.10*r.random((16, 16))); v = soft(r, 4) > .52; o[v, :3] = np.array((94, 142, 122))*(.84+.26*r.random((16, 16)))[v][:, None]; return o
def cendre(r): o = img((132, 126, 120), .78+.34*r.random((16, 16))); q = r.random((16, 16)); o[q < .12, :3] = (62, 58, 56); o[q > .93, :3] = (190, 184, 176); return o
def charbon(r): o = img((52, 46, 44), .8+.4*r.random((16, 16))); o[:, ::4, :3] *= .7; q = r.random((16, 16)); o[q > .95, :3] = (122, 114, 108); return o
for n, t in (("vieux_bronze", vieux_bronze), ("cendre_mat", cendre), ("charbon_mat", charbon), ("os_mat", tache((222, 212, 186))), ("suie_mat", tache((82, 74, 66), .3)), ("tissu_use", tache((126, 98, 82), .3)), ("bois_mort", bois((112, 96, 80), 3)), ("terre_cuite_usee", tache((168, 108, 78), .3)), ("pierre_antique_mat", pierre_antique(.98))): add(n, "texture", t, "", "")
MAT.update(vz="@vieux_bronze", ce="@cendre_mat", ch="@charbon_mat", oz="@os_mat", su="@suie_mat", tu="@tissu_use", bm="@bois_mort", tc="@terre_cuite_usee", pq="@pierre_antique_mat")
MAT.update(BR="&sc_braise")
FLAMMES = {"brasero_eteint": [(8, 10, 8, 1.05, 1.0)], "grand_brasero_eteint": [(8, 14.6, 8, 1.6, 1.15)], "torchere_eteinte": [(8.2, 10.6, 8, .62, .72)], "torche_eteinte": [(8, 11.6, 8, .56, .66)], "vasque_eteinte": [(8, 4.6, 8, 1.0, .85)],
    "vasque_pendue_eteinte": [(8, 4.4, 8, .78, .60)], "foyer_eteint": [(8, 1.2, 8, .95, .82)], "lampe_huile": [(8, 4.2, 2.8, .26, .32)], "feu_ancien": [(8, -1, 8, 2.3, 1.75)]}   # ou nait la flamme : x, y, z, largeur et hauteur d'un cube
def feu(n, spec, fr, en, lum=14, mur=False, bx=None): add(n, "feu", None, fr, en, "stone", .8, light=lum, tool="pickaxe", el=spec, mur=mur, **({"bx": bx} if bx else {}))
def flamme_els(n):
    """La flamme de cubes d'Elyshimasi (tools/vege/atelier.py : sc_feu_x, sc_feu_z), en paves plats pour un modele de bloc."""
    E = []; L = {"block_light": 15, "sky_light": 15}
    for cx, y, cz, ex, ey in FLAMMES[n]:
        for k in (range(8) if ex > 1.4 else (1, 3, 4, 6)):
            u, v = (k % 4)*4, (k//4)*8; h = min(32, y+14*ey); vb = v+7*(h-y)/(14*ey)
            for sg in (0, 1):
                q = round(cz-4*ex+(k+sg)*ex, 3); E.append({"from": [cx-4*ex, y, q], "to": [cx+4*ex, h, q], "shade": False, "neoforge_data": L, "faces": {"south" if sg else "north": {"texture": "#fz", "uv": [u, v, u+4, vb] if sg else [u+4, v, u, vb]}}})
                q = round(cx-4*ex+(k+sg)*ex, 3); E.append({"from": [q, y, cz-4*ex], "to": [q, h, cz+4*ex], "shade": False, "neoforge_data": L, "faces": {"east" if sg else "west": {"texture": "#fx", "uv": [u+4, v, u, vb] if sg else [u, v, u+4, vb]}}})
    return E
eteint = lambda n, spec, fr, en, **k: meuble(n, spec, fr, en, "stone", tool="pickaxe", **k)
feu("brasero_eteint", "vz 6 0 6 10 2 10;vz 7 2 7 9 7 9;vz 3 7 3 13 9 13;vz 1.6 9 1.6 14.4 11.4 3;vz 1.6 9 13 14.4 11.4 14.4;vz 1.6 9 3 3 11.4 13;vz 13 9 3 14.4 11.4 13;ce 3 9 3 13 10.4 13;ch 4 10 5 11 11.8 7 y 22.5;ch 7 10.2 6 9 12.4 13 y -22.5", "Brasero antique", "Ancient Brazier", 14, bx=[[2, 0, 2, 14, 12, 14]])
feu("grand_brasero_eteint", "vz 1 0 1 4.4 1.6 4.4;vz 11.6 0 1 15 1.6 4.4;vz 6.4 0 12 9.6 1.6 15.4;vz 1.6 1.6 1.6 4 9 4 z -22.5;vz 12 1.6 1.6 14.4 9 4 z 22.5;vz 6.8 1.6 11 9.2 9 13.6;vz 3 9 3 13 11 13;vz 0 11 0 16 15 16;vz -1 15 -1 17 18 1;vz -1 15 15 17 18 17;vz -1 15 1 1 18 15;vz 15 15 1 17 18 15;vz -4 12 7 -1 13.4 9;vz -2.6 13 7 -1 16.4 9;vz 17 12 7 20 13.4 9;vz 17 13 7 18.6 16.4 9;ce 1 15 1 15 16.8 15;ch 2 16.4 4 14 18.8 6.6 y 22.5;ch 5 16.6 2 7.6 19.4 14 y -22.5;ch 9 16.4 6 11 21 8 z 22.5;ce 10 16.8 10 14 18 14", "Grand brasero antique", "Great Ancient Brazier", 15, bx=[[0, 0, 0, 16, 16, 16]])
feu("torchere_eteinte", "vz 6 3 14.6 10 11 16;vz 7 6 10 9 7.6 15;vz 5.6 7 7 10.4 9 11.6;vz 4.8 9 6.2 11.2 11 12.4;ch 6.6 9 7.6 9.4 13.4 10.4 x -22.5;ch 7.4 13 7.6 8.8 15 9.2 x -22.5;su 5 11 15.4 11 16 16", "Torchère antique", "Ancient Wall Torch", 13, mur=True)
feu("torche_eteinte", "pq 5.6 0 5.6 10.4 1.4 10.4;bm 7 1.4 7 9 11 9;vz 6.4 9 6.4 9.6 11 9.6;ch 6.6 11 6.6 9.4 14 9.4;ch 7.4 14 7.2 8.8 15.6 8.6", "Torche antique", "Ancient Torch", 13, bx=[[6, 0, 6, 10, 15, 10]])
feu("vasque_eteinte", "vz 5 0 5 11 1.6 11;vz 3 1.6 3 13 3.6 13;vz 1.4 3.6 1.4 14.6 6.4 3;vz 1.4 3.6 13 14.6 6.4 14.6;vz 1.4 3.6 3 3 6.4 13;vz 13 3.6 3 14.6 6.4 13;ce 3 3.6 3 13 5.2 13;ch 5 5 6 12 6.6 8 y 22.5;ch 6 5 8 8 7.4 12", "Vasque antique", "Ancient Fire Bowl", 14, bx=[[2, 0, 2, 14, 6, 14]])
feu("vasque_pendue_eteinte", "vz 7.4 13 7.4 8.6 16 8.6;vz 4 12.4 7.6 12 13.2 8.4;vz 3.6 4 7.6 4.4 13 8.4;vz 11.6 4 7.6 12.4 13 8.4;vz 5 0 5 11 1.6 11;vz 3 1.6 3 13 4.4 13;ce 4 4.4 4 12 5 12;ch 5 5 7 11 6.2 9 y 22.5", "Vasque pendue antique", "Ancient Hanging Bowl", 14, bx=[[3, 0, 3, 13, 14, 13]])
feu("foyer_eteint", "pq 1 0 3 4 4 7;pq .6 0 8 3.6 3.2 12;pq 3 0 12 7.6 3.8 15.2;pq 8.6 0 12.4 12.4 3 15.6;pq 12.4 0 8 15.4 4 12.4;pq 12 0 3.4 15 3.2 7.2;pq 7.6 0 .8 12 3.8 3.8;pq 3.4 0 .4 7 3 3.4;ce 3 0 3 13 1.4 13;ch 4 1 6.6 13 3 8.6 y 22.5;ch 6.6 1.4 3.6 8.8 3.6 12.6 y 22.5;su 5 1.2 9 9 2 12", "Foyer antique", "Ancient Hearth", 14, bx=[[1, 0, 1, 15, 4, 15]])
feu("lampe_huile", "tc 5 0 5 11 1 11;tc 4 1 4.6 12 4 11.4;tc 6 1.6 1.6 10 3.6 4.6;tc 7 3 12 9 7 13.6;ch 7.2 3.6 2 8.8 4.8 3.4", "Lampe à huile antique", "Ancient Oil Lamp", 9, bx=[[4, 0, 2, 12, 5, 13]])
eteint("cendres", "ce 1 0 2 14 .8 13;ce 3 0 4 11 1.6 12;ch 5 .8 6 7 2.4 7.6;ch 9 .6 9 11.6 1.8 10.6", "Tas de cendres", "Ash Pile", bx=[[1, 0, 2, 14, 2, 13]], hard=.1)
eteint("ossements", "oz 3 0 4 12 1.4 5.4 y 22.5;oz 2 0 9 11 1.2 10.2 y -22.5;oz 9 0 8 13.4 4 12.4;su 9.8 1.6 7.8 10.8 2.8 8.4;su 11.6 1.6 7.8 12.6 2.8 8.4;oz 5 0 11.6 6 3 14;oz 7 0 12 8 2.6 14", "Ossements", "Old Bones", bx=[[2, 0, 3, 14, 3, 14]], hard=.2)
eteint("urne", "tc 5 0 5 11 1.4 11;tc 3.4 1.4 3.4 12.6 9 12.6;tc 4.6 9 4.6 11.4 11 11.4;tc 5.6 11 5.6 10.4 12.6 10.4;pq 4.8 12.6 4.8 11.2 13.8 11.2;pq 7 13.8 7 9 15.4 9;su 3.2 4 3.2 12.8 5.4 12.8", "Urne funéraire", "Funeral Urn", bx=[[3, 0, 3, 13, 14, 13]], hard=.4)
eteint("jarre_brisee", "tc 4 0 4 12 1.4 12;tc 2.6 1.4 2.6 13.4 7 4;tc 2.6 1.4 4 4 5 13.4;tc 12 1.4 4 13.4 9 13.4;tc 4 1.4 12 12 3.6 13.4;tc 12 9 6 13.4 11 11;ce 4 1.4 4 12 2 12;tc 0 0 9 2.6 1 13 y 22.5;tc 1 0 14 6 .9 16;tc 13.6 0 1 16 1.2 4", "Jarre brisée", "Broken Jar", bx=[[2, 0, 2, 14, 8, 14]], hard=.3)
eteint("tessons", "tc 2 0 3 6 .8 6 y 22.5;tc 8 0 2 11 1.4 4;tc 10 0 8 14 .7 11 y -22.5;tc 4 0 10 7 1.8 11.4;tc 7 0 7 9 .6 9;tc 12 0 13 14 1 15", "Tessons", "Potsherds", bx=[[2, 0, 2, 14, 1, 14]], hard=0)
eteint("offrandes", "pq 3 0 3 13 1.6 13;pq 2 1.6 2 14 3 14;tc 4 3 4 8 5 8;su 5 4.6 5 7 5.4 7;oz 9 3 4 12 4 7;vz 9 3 9 12.4 6 12.4;ch 4.6 3 10 7 4.4 12", "Offrandes oubliées", "Forgotten Offerings", bx=[[2, 0, 2, 14, 5, 14]])
eteint("lit_antique_tete", "pq 0 0 0 16 6 16;bm 1 6 0 15 7.4 15;tu 1.4 7.4 0 14.6 8.6 14.6;tu 3 8.4 9 13 10.4 13.6;pq 0 6 14.6 16 12 16", "Lit de pierre (tête)", "Stone Bed (Head)", bx=[[0, 0, 0, 16, 9, 16]])
eteint("lit_antique_pied", "pq 0 0 0 16 6 16;bm 1 6 1 15 7.4 16;tu 1.4 7.4 4 11 8.6 16;tu 9 7.4 8 14.6 8.4 16;tu 13 3 2 16.4 8 7", "Lit de pierre (pied)", "Stone Bed (Foot)", bx=[[0, 0, 0, 16, 9, 16]])
eteint("table_antique", "pq 3 0 5 6 10 11;pq 10.4 0 5 13 10 11;pq 0 10 1 16 12.6 15;tc 3 12.6 4 7 14 8;su 4 13.6 5 6 14.2 7;tc 10 12.6 9 12.4 16 11.4;vz 9 12.6 4 14 13.2 5", "Table de pierre", "Stone Table", bx=[[0, 0, 1, 16, 13, 15]])
eteint("tabouret_antique", "pq 3 0 3 13 2 13;pq 4.6 2 4.6 11.4 7 11.4;pq 3 7 3 13 9 13;tu 4 9 4 12 9.6 12", "Tabouret de pierre", "Stone Stool", bx=[[3, 0, 3, 13, 9, 13]])
eteint("metier_brise", "bm 0 0 6 2 16 8;bm 14 0 6 16 11 8;bm 0 14 6.4 10 16 7.6 z -22.5;bm 1 1 6.2 15 2.4 7.8;tu 2.4 5 6.8 9 14 7.2;tu 9 8 6.8 11 13 7.2;tu 3 2 4 9 2.6 7;bm 10 0 9 11.4 1.4 16 y 22.5", "Métier à tisser brisé", "Broken Loom", bx=[[0, 0, 5, 16, 16, 9]])
eteint("outils_abandonnes", "bm 4 0 10 5.4 15 11.4 z 22.5;vz 1 12.6 9.8 11 14.6 11.6 z 22.5;bm 10 0 9 11.2 13 10.2 z -22.5;vz 7.4 0 7 12 2 9;pq 2 0 4 6 3 7;ch 12 0 3 15 1.4 5", "Outils abandonnés", "Abandoned Tools", bx=[[2, 0, 4, 14, 14, 12]])
eteint("etagere_antique", "pq 0 0 11 2 16 16;pq 14 0 11 16 16 16;pq 2 5 11 14 6.4 16;pq 2 12 11 14 13.4 16;tc 3 6.4 12 6.4 10 15;tc 8 6.4 12.4 10 9 14.6;tc 10.6 13.4 12 13.6 16 15;tc 3 0 12 7 3.6 15.4;tu 8 0 12 13 2.4 15.6;vz 4 13.4 12.6 7 14.4 14.6", "Étagère de pierre", "Stone Shelf", bx=[[0, 0, 11, 16, 16, 16]])
feu("feu_ancien", "", "Grand feu antique", "Great Ancient Fire", 15, bx=[[2, 0, 2, 14, 4, 14]])   # dans les vasques taillees de la chambre du roi : rien a voir tant qu'il est mort
# ---- le sanctuaire des abysses : le verre de la coupole, le grand rond de mosaique autour du puits
def verre_abysses(r):
    """Un verre epais, a peine teinte : quelques bulles, de longs reflets."""
    o = np.zeros((16, 16, 4)); o[...] = (168, 226, 228, 26); y, x = np.mgrid[0:16, 0:16]; o[(x+y) % 23 == 5] = (226, 250, 250, 60); o[(x+y) % 23 == 6] = (210, 244, 246, 44)
    for _ in range(3): a, b = r.integers(1, 14, 2); o[b:b+2, a:a+2] = (232, 252, 252, 78); o[b+1, a+1] = (150, 214, 220, 40)
    return o
add("verre_abysses", "plein", None, "Verre des abysses", "Abyssal Glass", "glass", 1., light=0, clair=True); teintes("verre_abysses", verre_abysses)
def bronze_marin(r):
    """Le bronze qui a dormi sous la mer : vert-de-gris, des aretes encore dorees, des rivets."""
    y, x = np.mgrid[0:16, 0:16]; o = np.zeros((16, 16, 3)); o[...] = (52, 122, 112); o += r.normal(0, 7, (16, 16, 1)); m = r.random((16, 16)) < .16; o[m] = (92, 160, 142); m = r.random((16, 16)) < .10; o[m] = (150, 112, 60); b = (x == 0) | (y == 0) | (x == 15) | (y == 15); o[b] = np.array((176, 134, 70))+r.normal(0, 12, (int(b.sum()), 1)); b2 = ~b & ((x == 1) | (y == 1) | (x == 14) | (y == 14)); o[b2] = np.array((34, 84, 80))+r.normal(0, 5, (int(b2.sum()), 1))
    for a in (3, 12):
        for c in (3, 12): o[c, a] = (214, 172, 96); o[c+1, a] = (92, 68, 40)
    return np.dstack([np.clip(o, 0, 255), np.full((16, 16), 255)])
add("bronze_marin", "plein", None, "Bronze marin", "Sea Bronze", "copper", 3.); teintes("bronze_marin", bronze_marin)
def rond_marin(n=15):
    """Quinze blocs de cote, huit tesselles par bloc : la grecque au bord, quatre dauphins qui tournent, des ecailles, une etoile de mer autour de l'eau."""
    W = n*8; c = (W-1)/2; im = Image.new("RGB", (W, W), FOND); d = ImageDraw.Draw(im); y, x = np.mgrid[0:W, 0:W]; r = np.hypot(x-c, y-c); a = np.degrees(np.arctan2(y-c, x-c)) % 360; o = np.asarray(im).copy(); BL, CL, OR_, RO = (44, 74, 120), (120, 178, 176), (206, 156, 78), (190, 96, 72)
    an = lambda r0, r1, k: o.__setitem__((r >= r0) & (r < r1), k)
    an(57, 60, SARC); G_ = ["#######.", "#.....#.", "#.###.#.", "#.#...#.", "#.#####.", "#.......", "########"]; an(47, 57, FOND); m = (r >= 48.5) & (r < 55.5); K = 40; u = (a/360*K*8).astype(int) % 8; v = np.clip((55.5-r).astype(int), 0, 6); g = np.array([[q == "#" for q in l] for l in G_]); o[m & g[v, u]] = SARC; an(45, 47, SARC); an(43.6, 45, OR_)
    vag = 27.0+1.6*np.sin(np.radians(a*16)); o[(r < 43.6) & (r >= vag)] = (206, 224, 214); o[(r < vag+1.6) & (r >= vag)] = BL; o[(r < vag) & (r >= 14)] = CL
    e = (r < vag) & (r >= 16); s_ = np.sin(np.radians(a*20))*np.cos((r-16)*1.25); o[e & (np.abs(s_) < .22)] = SARC; an(14, 16, OR_); an(11.5, 14, BL)
    DA_ = ["............##..............", "...........####.............", ".......##########...........", ".....###############........", "...###################......", "..####o################.....", "##################..#####...", "####ooooooooooo##.....####.#", "...ooooooooo##..........####", ".......###...............###", "......###...............####", "......##................##.."]
    B = np.array([[ord(k) for k in l] for l in DA_])
    for q, R_ in enumerate((0, 1, 2, 3)):   # quatre dauphins, un de chaque cote, qui sautent en tournant autour de l'eau
        Z = np.zeros((W, W), int); y0, x0 = int(c-42), int(c-13.5); Z[y0:y0+12, x0:x0+28] = B; Z = np.rot90(Z, R_); o[(Z == 35)] = BL; o[(Z == 111)] = (214, 206, 176)
    for q in range(4):
        th = np.radians(45+90*q); px, py = int(round(c+36*np.cos(th))), int(round(c+36*np.sin(th)))
        for k in range(5):
            f = np.radians(-90+72*k)
            for L in np.arange(0, 5.6, .3): w_ = 1.5*(1-L/6); m = np.hypot(x-(px+L*np.cos(f)), y-(py+L*np.sin(f))) < w_; o[m] = RO
        o[py-1:py+2, px-1:px+2] = OR_
    return vieillir(Image.fromarray(o.astype(np.uint8)), 63, [((20, 80), (33, 92)), ((33, 92), (37, 104)), ((92, 22), (100, 40))])
RM_ = rond_marin()
for i in range(15):
    for j in range(15):
        if np.hypot(i-7, j-7) < 7.9: n = f"rond_marin_{i:02d}{j:02d}"; add(n, "cube", None, "Mosaïque des abysses", "Abyssal Mosaic", cache=True); teintes(n, morceau(RM_, i, j))
# ---- les mosaiques des murs : neuf scenes de cinq blocs sur quatre (tools/ile11_mosaiques.py)
import ile11_mosaiques as MM_
for nom_, f_, fr_, en_ in MM_.SCENES:
    A_ = MM_.cuite(nom_, f_).astype(float)
    for i in range(5):
        for j in range(4): n = f"scene_{nom_}_{i}{j}"; add(n, "cube", None, fr_, en_, cache=True); teintes(n, (lambda A, i, j: lambda r: np.dstack([A[j*32:j*32+32, i*32:i*32+32], np.full((32, 32), 255.)]))(A_, i, j))
