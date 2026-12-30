"""Elyshimasi, la grande cite : les modeles en relief (tuiles, corniches, portes, lanternes, fontaines, feuillages...).
Charge par ile0_blocs.py apres ile11_blocs.py. « variantes » : plusieurs teintes tirees au hasard par le jeu ; « profil » : la coupe des escaliers."""
from PIL import Image
def pierre_v(c, joint, k, plan=0, grain=.10, biseau=1.):
    """Une pierre biseautee : bord clair en haut a gauche, sombre en bas a droite. plan : 0 = une pierre, 1 = deux assises, 2 = trois pierres."""
    def f(r):
        o = img(c, k*(1-grain/2+grain*soft(r, 4)+.05*(r.random((16, 16))-.5))); B_ = {0: [(0, 0, 16, 16)], 1: [(0, 0, 16, 8), (0, 8, 16, 16)], 2: [(0, 0, 16, 8), (0, 8, 9, 16), (9, 8, 16, 16)], 3: [(0, 0, 6, 16), (6, 0, 16, 16)], 4: [(0, 0, 10, 7), (10, 0, 16, 7), (0, 7, 5, 16), (5, 7, 16, 16)], 5: [(0, 0, 16, 5), (0, 5, 7, 11), (7, 5, 16, 11), (0, 11, 16, 16)]}[plan]
        for a, b, a1, b1 in B_:
            q = 1+.09*(r.random()-.5); o[b:b1, a:a1, :3] *= q; o[b, a:a1, :3] *= 1+.10*biseau; o[b:b1, a, :3] *= 1+.05*biseau; o[b1-1, a:a1, :3] = np.array(joint)*q*(.95+.1*r.random((a1-a, 1))); o[b:b1, a1-1, :3] = np.array(joint)*q*(.95+.1*r.random((b1-b, 1)))
            o[b1-2, a:a1-1, :3] *= 1-.06*biseau
        return np.clip(o, 0, 255)
    return f
def teintes(n, *fs):
    C[n]["tex"] = fs[0]; C[n]["variantes"] = len(fs)
    for i, f in enumerate(fs[1:], 2): add(f"{n}_v{i}", "texture", f, "", "")
CRM_, JCR = (238, 217, 188), (186, 156, 128)
def use_(f, eclats=0, fissure=0, taches=0, mousse=0):
    """La pierre qui a vecu : des coins eclates, une fissure, des coulures, un peu de mousse."""
    def g(r):
        o = f(r)
        for _ in range(eclats): x, y = int(r.choice((0, 13, 5, 9))), int(r.choice((0, 12, 6))); w, h = int(r.integers(2, 5)), int(r.integers(1, 4)); o[y:y+h, x:x+w, :3] *= .84; o[y+h-1:y+h, x:x+w, :3] *= 1.10
        for _ in range(fissure):
            x, y = r.uniform(3, 13), 0.
            for _ in range(int(r.integers(9, 15))): o[int(y) % 16, int(x) % 16, :3] *= .70; y += 1; x += r.uniform(-1.2, 1.2)
        for _ in range(taches): x = int(r.integers(1, 14)); l = int(r.integers(5, 14)); o[1:1+l, x:x+2, :3] *= np.linspace(.86, .98, l)[:, None, None] if l <= 14 else 1
        for _ in range(mousse): x, y = int(r.integers(0, 13)), int(r.integers(9, 15)); q = r.random((3, 4)) < .6; o[y:y+3, x:x+4, :3][q[:o[y:y+3, x:x+4].shape[0], :o[y:y+3, x:x+4].shape[1]]] = (142, 152, 92)
        return np.clip(o, 0, 255)
    return g
ROS, OCR, GRI = (234, 206, 184), (232, 206, 164), (222, 210, 194)
def marbre_v(c, k=1., veines=1, fines=2, or_=0):
    """Du marbre poli, 32 x 32 : un nuage doux, une veine qui serpente et ses filets, aucun joint. Les veines s'effacent au bord : d'un bloc a l'autre rien ne se coupe net."""
    def f(r):
        g = lambda n: (lambda q: np.array(Image.fromarray(np.pad(q, 1, mode="wrap").astype(np.float32)).resize((32+64//n, 32+64//n), Image.BICUBIC))[32//n:32//n+32, 32//n:32//n+32])(r.random((n, n)))
        o = np.zeros((32, 32, 4)); o[..., 3] = 255; o[..., :3] = np.array(c, float)*k*(1+.055*(g(3)-.5)+.03*(g(6)-.5)+.008*(r.random((32, 32))-.5))[..., None]; y, x = np.mgrid[0:32, 0:32]+.5; bord = np.clip(np.minimum(np.minimum(x, 32-x), np.minimum(y, 32-y))/6, 0, 1)
        for i in range(veines+fines+or_):
            t = r.uniform(.35, 1.2)*(1 if r.random() < .72 else -1); d = np.array((np.cos(t), np.sin(t))); n = np.array((-d[1], d[0])); c0 = r.uniform(8, 24, 2); u = (x-c0[0])*d[0]+(y-c0[1])*d[1]; w = (x-c0[0])*n[0]+(y-c0[1])*n[1]; p = r.random(3)*6.28; w = w+2.6*np.sin(u/5.5+p[0])+1.1*np.sin(u/2.3+p[1]); gros = i < veines; L = 1.15 if gros else .62; a = np.clip(1.35-np.abs(w)/L, 0, 1)*(.50 if gros else .30)*np.clip(.65+.5*np.sin(u/7+p[2]), .1, 1)*bord; halo = np.exp(-(w/3.4)**2)*.10*bord if gros else 0
            t_ = np.array((214, 178, 118) if i >= veines+fines else (168, 152, 138), float); o[..., :3] = o[..., :3]*(1-a[..., None])+t_*a[..., None]; o[..., :3] *= 1-np.asarray(halo)[..., None] if gros else 1
        return np.clip(o, 0, 255)
    return f
def marbre_grand(r, L=256, c=(236, 224, 204.)):
    """Une seule grande plaque de marbre de 8 x 8 blocs, qui se raccorde a elle-meme : les veines courent d'un bloc a l'autre (client/Vegetation.java, « continu »)."""
    k = np.fft.fftfreq(L)*L; K = np.hypot(*np.meshgrid(k, k)); K[0, 0] = 1
    def bruit(p, c=0): q = np.fft.ifft2(np.fft.fft2(r.normal(size=(L, L)))*K**-p*np.exp(-(K/60)**2)*(K > c)).real; return q/q.std()
    y, x = np.mgrid[0:L, 0:L]/L*2*np.pi; o = np.zeros((L, L, 4)); o[..., 3] = 255; nu = bruit(1.9); o[..., :3] = np.array(c)*(1+.017*nu+.006*bruit(.9)+.004*(r.random((L, L))-.5))[..., None]; o[..., :3] += np.clip(bruit(2.1), -1.5, 1.5)[..., None]*np.array((-1.2, .2, 2.4))
    def veines(p, q, warp, larg, force, teinte, masque):
        """Les lignes de niveau d'une onde tordue : longues, continues, d'epaisseur changeante."""
        f = p*x+q*y+warp+r.random()*6.28; g = np.hypot(*np.gradient(np.unwrap(np.unwrap(f, axis=0), axis=1)))+1e-6; d = np.abs((f+np.pi) % (2*np.pi)-np.pi)/g; w = larg*np.clip(1+.55*bruit(1.6), .25, 2.2); a = np.clip(1.4-d/w, 0, 1)*force*np.clip(masque, 0, 1); o[..., :3] = o[..., :3]*(1-a[..., None])+np.array(teinte, float)*a[..., None]; return d
    d = veines(1, 2, 1.7*bruit(2.0), 1.5, .46, (172, 156, 142), .62+.5*bruit(1.8)); o[..., :3] *= (1-.055*np.exp(-(d/9)**2))[..., None]
    veines(-1, 2, 2.3*bruit(1.9), .8, .34, (186, 168, 150), .35+.6*bruit(1.7)); veines(2, 3, 2.6*bruit(1.7), .55, .30, (190, 172, 154), .25+.6*bruit(1.7)); veines(3, -2, 3.0*bruit(1.7), .5, .26, (196, 178, 158), .2+.6*bruit(1.7)); veines(2, 1, 2.4*bruit(1.8), .6, .30, (216, 182, 126), .05+.6*bruit(1.8))
    return np.clip(o, 0, 255)
C["pierre_creme"]["tex"] = marbre_v((236, 224, 204), 1., 0, 1); C["pierre_creme"].pop("variantes", None); C["pierre_creme"]["continu"] = 8; add("pierre_creme_grand", "texture", marbre_grand, "", "")
C["marbre"]["tex"] = marbre_v((246, 243, 238), 1., 0, 1); C["marbre"]["continu"] = 8; add("marbre_grand", "texture", lambda r: marbre_grand(r, 256, (246, 243, 238.)), "", "")
RO1, RO2, RO3 = (172, 166, 174), (146, 140, 150), (128, 128, 128)
teintes("falaise_claire", *[pierre_v(c, (130, 124, 136), k, p, .2, .9) for c, k, p in ((RO1, 1., 0), (RO1, .9, 0), ((156, 150, 158), 1., 1), (RO1, .95, 3), ((138, 132, 146), .92, 0))])
teintes("falaise_grise", *[pierre_v(c, (110, 104, 118), k, p, .2, .9) for c, k, p in ((RO2, 1., 0), (RO2, .9, 0), ((126, 120, 134), 1., 1), (RO2, .94, 3))])
add("falaise_ocre", "plein", pierre_v((186, 170, 152), (112, 100, 92), 1., 0, .2, .9), "Calcaire ocré", "Ochre Limestone"); teintes("falaise_ocre", *[pierre_v((186, 170, 152), (112, 100, 92), k, p, .2, .9) for k, p in ((1., 0), (.92, 1), (1.04, 3))])
def moussu(f, dens):
    def g(r): o = f(r); m = (soft(r, 4)+.5*soft(r, 2)+.05*(8-Y)) > 1.05-dens; o[m, :3] = (np.array((98, 136, 48))*(.7+.55*r.random((16, 16)))[..., None])[m]; return o
    return g
teintes("falaise_moussue", *[moussu(pierre_v(RO2, (110, 104, 118), k, p, .2), d) for k, p, d in ((1., 0, .35), (.95, 0, .2), (1., 1, .5))])
def tuile_t(k, dec=0):
    """Quatre rangs de tuiles : le bord bas dans l'ombre, l'arete claire, les joints decales."""
    def f(r):
        o = img((62, 138, 122), k*(.94+.10*soft(r, 4)+.05*r.random((16, 16))))
        for j in range(4):
            s = (dec+(j % 2)*4) % 8; o[j*4, :, :3] *= 1.30; o[j*4+3, :, :3] *= .60
            for i in range(-1, 3): a, b = max(0, i*8+s), min(16, i*8+s+8); b > a and o[j*4:j*4+4, a:b, :3].__imul__(.88+.26*r.random()); 0 <= i*8+s < 16 and o[j*4:j*4+4, i*8+s, :3].__imul__(.62)
        return np.clip(o, 0, 255)
    return f
teintes("tuile_turquoise", tuile_t(1.), tuile_t(.93, 4), tuile_t(1.07, 2)); add("tuile_dessus", "texture", lambda r: img((104, 178, 158), .9+.1*soft(r, 4)+.08*r.random((16, 16))), "", "")
TUILE = [q for i in range(4) for q in ((4*i, 4*i+1, 4*i+.6), (4*i+1, 4*i+4, 4*i-1.6))]; C["tuile_turquoise"]["profil"] = (TUILE, [(0, 8, 8), (8, 16, 0)], "tuile_dessus")
add("moulure", "plein", marbre_v((242, 231, 212), 1., 0, 1), "Moulure crème", "Cream Moulding"); C["moulure"]["continu"] = 8; add("moulure_grand", "texture", lambda r: marbre_grand(r, 256, (242, 231, 212.)), "", ""); C["moulure"]["profil"] = ([(0, 5, -2), (5, 8, 1), (8, 11, 5), (11, 16, 9)], [(0, 4, 11), (4, 7, 8), (7, 10, 4), (10, 13, 1), (13, 16, -2)], None)
add("roche_dallee", "plein", pierre_v((186, 178, 176), (128, 118, 120), 1., 0, .12), "Dalle de granit", "Granite Paving"); teintes("roche_dallee", *[pierre_v(c, (132, 122, 124), k, p, .12) for c, k, p in (((188, 180, 178), 1., 0), ((178, 170, 170), .97, 1), ((196, 186, 182), 1., 3))])
# --- la lumiere : ces matieres brillent d'elles-memes
def ambre(a): return lambda r: (lambda o: (o.__setitem__((..., 3), a), np.clip(o, 0, 255))[1])(img((255, 196, 84), .84+.22*soft(r, 4)+.10*(1-np.hypot(X-7.5, Y-7.5)/10)))
add("lueur", "texture", lambda r: np.clip(np.dstack([np.array((255, 206, 96))[None, None]*(1.12-.05*np.hypot(X-7.5, Y-7.5)*.6)[..., None], np.full((16, 16, 1), 255.)]), 0, 255), "", ""); add("ambre", "texture", ambre(200), "", "")
def eau_t(r): o = img((92, 164, 232), .84+.28*np.kron(r.random((1, 8)), np.ones((16, 2)))+.14*r.random((16, 16))); o[r.random((16, 16)) < .07, :3] = (216, 238, 255); return np.clip(o, 0, 255)
add("eau_vive", "texture", eau_t, "", ""); add("feuillage_a", "texture", feuilles((104, 156, 46), None, .16), "", ""); add("feuillage_b", "texture", feuilles((74, 122, 38), None, .10), "", "")
def fleur_t(c, k=1.): 
    def f(r):
        o = np.zeros((16, 16, 4)); q = r.random((8, 8)); o[..., :3] = np.array(c)*np.kron(.78+.34*q, np.ones((2, 2)))[..., None]*k; o[..., 3] = 255; m = np.kron(r.random((8, 8)) < .10, np.ones((2, 2), bool)); o[m, :3] = (255, 226, 242); return np.clip(o, 0, 255)
    return f
add("grappe_vive", "texture", fleur_t((214, 142, 226)), "", ""); add("grappe_pale", "texture", fleur_t((240, 178, 226)), "", ""); add("rose_vive", "texture", fleur_t((246, 168, 214)), "", ""); add("laiton", "texture", lambda r: img((214, 158, 62), .8+.2*soft(r, 4)+.16*(X % 8 < 2)), "", ""); add("acier_noir", "texture", lambda r: img((58, 44, 36), .85+.25*r.random((16, 16))), "", "")
add("toile_rayee", "texture", lambda r: np.where(((X//4) % 2 == 0)[..., None], img((196, 66, 60), .9+.1*r.random((16, 16))), img((244, 234, 216), .92+.08*r.random((16, 16)))), "", "")
MAT.update(lu="@lueur", am="@ambre", eau="@eau_vive", va="@feuillage_a", vb="@feuillage_b", gv="@grappe_vive", gp="@grappe_pale", rv="@rose_vive", la="@laiton", ac="@acier_noir", ra="@toile_rayee", mo="@moulure", ro="@falaise_grise", td="@tuile_dessus", pd="@roche_dallee"); BRILLE = {"lu", "am"}
# --- lanternes, piliers, rambardes
LANT = "ac 4 {0} 4 12 {1} 12;lu 5 {1} 5 11 {2} 11;"+";".join(f"b {a} {{1}} {b} {a+1.6} {{2}} {b+1.6}" for a in (4, 10.4) for b in (4, 10.4))+";ac 3.4 {2} 3.4 12.6 {3} 12.6;la 5.4 {3} 5.4 10.6 {4} 10.6;la 7 {4} 7 9 {5} 9"
meuble("lanterne_doree", LANT.format(0, 1.6, 9.6, 11, 12.6, 14.4), "Lanterne dorée", "Golden Lantern", "stone", lum=15, bx=[[4, 0, 4, 12, 12, 12]], hard=.5)
meuble("lanterne_pendue", LANT.format(0, 1.6, 9, 10.4, 11.6, 13)+";ac 7.4 13 7.4 8.6 16 8.6", "Lanterne dorée suspendue", "Hanging Golden Lantern", "stone", lum=15, bx=[[4, 0, 4, 12, 16, 12]], hard=.5)
meuble("lanterne_murale", ";".join((lambda q: " ".join([q[0]]+[f"{float(v)+d:.1f}" for v, d in zip(q[1:], (0, 1, 1.5, 0, 1, 1.5))]))(l.split()) for l in LANT.format(0, 1.6, 9, 10.4, 11.6, 12.6).split(";"))+";ac 7 13 8 9 14.6 16;ac 6 9 14.8 10 16 16", "Applique dorée", "Golden Wall Lantern", "stone", True, lum=15, hard=.5)
meuble("pilier_rampe", "a 1.5 0 1.5 14.5 16 14.5;mo 0 0 0 16 4 16;mo 0 12.6 0 16 16 16", "Pilier crème", "Cream Newel Post", "stone", bx=[[0, 0, 0, 16, 16, 16]], tool="pickaxe", hard=1.5)
meuble("rambarde", "b 6.2 0 6 9.8 15 10;f 5.8 15 5.6 10.2 16 10.4;s 0 4 6.6 16 7 9.4;s 0 9.4 6.6 16 12.4 9.4", "Rambarde de bois", "Wooden Railing", bx=[[0, 0, 6, 16, 16, 10]])
meuble("placage", "a 0 0 11 16 16 16", "Placage crème", "Cream Stone Panel", "stone", bx=[[0, 0, 11, 16, 16, 16]], tool="pickaxe", hard=1.5); C["placage"]["uvpos"] = 1
meuble("clef_voute", "mo 3 0 8 13 16 16;mo 2 11 6.6 14 16 16;a 5 3 7 11 9 8.4", "Clef de voûte", "Keystone", "stone", bx=[[3, 0, 8, 13, 16, 16]], tool="pickaxe", hard=1.5)
meuble("chevrons", "f 1.5 9 3 4.5 13 16;f 11.5 9 3 14.5 13 16;s 2 9.6 2.4 4 12.4 3;s 12 9.6 2.4 14 12.4 3;f 0 13 1 16 16 16", "Chevrons de toit", "Rafter Ends", bx=[[0, 9, 3, 16, 16, 16]])
meuble("console_pierre", "mo 4 10 2 12 16 16;mo 4 5 7 12 10 16;mo 5 0 11 11 5 16", "Console de pierre", "Stone Corbel", "stone", bx=[[4, 0, 6, 12, 16, 16]], tool="pickaxe", hard=1.5)
meuble("faitiere", "T 0 0 1.6 16 4 14.4;td 0 4 4.6 16 6.4 11.4;T 0 0 4 16 6 12;td 6.4 5 4 9.6 7.4 12", "Faîtière turquoise", "Turquoise Ridge Cap", "stone", bx=[[0, 0, 2, 16, 6, 14]], tool="pickaxe", hard=1.5)
# --- fenetres et porte
BAR = "f 0 0 6 1.4 16 10;f 14.6 0 6 16 16 10;f 0 0 6.2 16 1.4 9.8;f 0 14.6 6.2 16 16 9.8;f 7.2 0 6.6 8.8 16 9.4;f 0 7.2 6.8 16 8.8 9.2"
meuble("croisee", BAR+";am 1.4 1.4 7.6 14.6 14.6 8.4", "Croisée dorée", "Golden Window", "glass", bx=[[0, 0, 6, 16, 16, 10]], hard=.5, lum=9); C["croisee"]["rendu"] = "minecraft:translucent"
add("ely_door", "porte", bois((112, 70, 40), 4), "Porte d'Elyshimasi", "Elyshimasi Door", "wood", 3, tool="axe")
# --- les feuillages qui debordent
def debord(r, n, bas, mats=("va", "vb"), fl=None, ep=7):
    q = ["vb 0 7 10 16 16 16", "va 1 11 6 15 16 12"]
    for i in range(n): x, w, h = r.uniform(-1, 11), r.uniform(4, 7), r.uniform(4, 9); y = r.uniform(bas, 8); z = 16-r.uniform(3, ep); q.append(f"{mats[i % 2]} {x:.1f} {y:.1f} {z:.1f} {min(17, x+w):.1f} {min(16, y+h):.1f} 16")
    for i in range(6 if fl else 0): x, y = r.uniform(0, 13), r.uniform(bas+4, 14); q.append(f"{fl} {x:.1f} {y:.1f} 5 {x+2.6:.1f} {y+2.6:.1f} 9")
    return ";".join(q)
rr = rng("debord")
for n, k, b, fl, fr, en in (("verdure_a", 6, 0, None, "Verdure tombante", "Trailing Greenery"), ("verdure_b", 6, -8, None, "Longue verdure", "Long Greenery"), ("verdure_fleurie", 5, -2, "rv", "Verdure fleurie", "Flowering Greenery")): meuble(n, debord(rr, k, b, fl=fl), fr, en, "vine", True, tool="hoe", hard=.2)
def glycine(k, r):
    out = ["va 0 10 7 16 16 16", "vb 2 7 10 13 12 16"]
    for x, z, L in ((3, 9, 22), (8, 7, 27), (13, 10, 18), (5.5, 13, 14), (11, 13, 24)):
        y = 12.
        for w in (2.6, 2.2, 1.6, 1.): h = L/4; out.append(f"{k[int(r.random() < .4)]} {x-w:.1f} {max(-16, y-h):.1f} {z-w:.1f} {x+w:.1f} {y:.1f} {z+w:.1f}"); y -= h
    return ";".join(out)
meuble("glycine_cascade", glycine(("gv", "gp"), rr), "Cascade de glycine", "Wisteria Cascade", "vine", True, tool="hoe", hard=.2)
def buisson(r, fl):
    q = ["vb 1 0 1 15 7 15", "va -1 2 3 13 10 12", "va 4 3 -1 16 9 13", "vb 3 6 4 12 13 14"]
    for i in range(9 if fl else 0): x, y, z = r.uniform(-1, 13), r.uniform(6, 12), r.uniform(-1, 13); q.append(f"{fl} {x:.1f} {y:.1f} {z:.1f} {x+3:.1f} {y+2.6:.1f} {z+3:.1f}")
    return ";".join(q)
for n, fl, fr, en in (("buisson_ely", None, "Buisson touffu", "Bushy Shrub"), ("buisson_rose", "rv", "Buisson aux fleurs roses", "Pink Flower Shrub"), ("buisson_blanc", "w", "Buisson aux fleurs blanches", "White Flower Shrub")): meuble(n, buisson(rr, fl), fr, en, "grass", True, tool="hoe", hard=.1)
def cerise(k): return lambda r: (lambda o: (o.__setitem__((np.kron(r.random((8, 8)) < .04, np.ones((2, 2), bool)), 3), 0), o)[1])(fleur_t((252, 178, 224), k)(r))
teintes("feuilles_cerisier_rose", cerise(1.), cerise(.86), cerise(1.08), cerise(.95))
add("feuilles_cerisier_bouquet", "feuilles", cerise(1.04), "Bouquet de cerisier", "Blossom Puff", "grass", .2, tool="hoe"); C["feuilles_cerisier_bouquet"]["bosses"] = [(2, 16, 1, 9, 19, 8), (8, 16, 8, 15, 18, 15), (-3, 3, 4, 0, 11, 12), (16, 6, 2, 19, 14, 9), (3, 2, -3, 11, 10, 0), (5, 7, 16, 14, 15, 19), (4, -3, 5, 12, 0, 13)]
# --- l'eau : les fontaines
def vasque(m, r, y, h, eau=True):
    k = r*.42; o = [f"{m} {8-r} {y} {8-k:.1f} {8+r} {y+h} {8+k:.1f}", f"{m} {8-k:.1f} {y} {8-r} {8+k:.1f} {y+h} {8+r}", f"{m} {8-r*.74:.1f} {y} {8-r*.74:.1f} {8+r*.74:.1f} {y+h-.1} {8+r*.74:.1f}"]
    if eau: e = r-2; k2 = e*.42; o += [f"eau {8-e} {y+h-.8} {8-k2:.1f} {8+e} {y+h+.4} {8+k2:.1f}", f"eau {8-k2:.1f} {y+h-.8} {8-e} {8+k2:.1f} {y+h+.4} {8+e}", f"eau {8-e*.72:.1f} {y+h-.8} {8-e*.72:.1f} {8+e*.72:.1f} {y+h+.3} {8+e*.72:.1f}"]
    return ";".join(o)
def rideau(r, y0, y1, w=2.4, e=1.2): return ";".join(f"eau {a:.1f} {y0} {b:.1f} {c:.1f} {y1} {d:.1f}" for a, b, c, d in ((8-r-e, 8-w, 8-r, 8+w), (8+r, 8-w, 8+r+e, 8+w), (8-w, 8-r-e, 8+w, 8-r), (8-w, 8+r, 8+w, 8+r+e)))
meuble("fontaine_etages", ";".join(("mo 3 -16 3 13 0 13", vasque("mo", 22, -6, 5), rideau(22, -16, 0, 6), "mo 4 -1 4 12 12 12", vasque("mo", 14, 10, 4), rideau(14, -1, 14.6, 4), "mo 5.5 14 5.5 10.5 23 10.5", vasque("mo", 7.5, 21, 3), rideau(7.5, 14, 24.6, 2.4), "eau 6.4 24 6.4 9.6 32 9.6")), "Fontaine à étages", "Tiered Fountain", "stone", bx=[[0, 0, 0, 16, 16, 16]], tool="pickaxe", hard=2)
meuble("fontaine_jet", ";".join(("mo 5 0 5 11 9 11", vasque("mo", 12, 8, 4), rideau(12, 0, 12.6, 4), "eau 6.6 12 6.6 9.4 25 9.4;eau 5 20 5 11 23 11;eau 3 16 7 5 21 9;eau 11 16 7 13 21 9;eau 7 16 3 9 21 5;eau 7 16 11 9 21 13")), "Fontaine à jet", "Jet Fountain", "stone", bx=[[0, 0, 0, 16, 12, 16]], tool="pickaxe", hard=2)
# --- bannieres, cloche, telescope, barque
EMB = ";".join(["w 7 {0} 12.2 9 {1} 13", "w 3 {2} 12.2 13 {3} 13"]+[f"w {8+dx-1.1:.1f} {{{4 if dy > 0 else 5}}} 12.1 {8+dx+1.1:.1f} {{{6 if dy > 0 else 7}}} 13" for dx in (-3.4, 3.4) for dy in (1, -1)])
for n, k, fr, en in (("turquoise", "V", "turquoise", "Turquoise"), ("rose", "e", "rose", "Pink")):
    e = "w 7 -6 12.2 9 6 13;w 2 -1 12.2 14 1 13;w 3.4 2.4 12.1 5.8 4.8 13;w 10.2 2.4 12.1 12.6 4.8 13;w 3.4 -4.8 12.1 5.8 -2.4 13;w 10.2 -4.8 12.1 12.6 -2.4 13"
    meuble("grande_banniere_"+n, f"f -5 13 12 21 15 14.4;la -6 12.4 11.6 -4.6 15.6 14.8;la 20.6 12.4 11.6 22 15.6 14.8;{k} -3 -16 13 19 13 14.2;la -3 11 12.8 19 12 13;ac 7 13.4 14 9 14.6 16;"+e, f"Grande bannière {fr}", f"Great {en} Banner", "wool", True, tool="hoe", hard=.3)
    meuble("grande_banniere_bas_"+n, f"{k} -3 4 13 19 16 14.2;{k} -3 -2 13 4 4 14.2;{k} 12 -2 13 19 4 14.2;{k} -3 -6 13 0 -2 14.2;{k} 16 -6 13 19 -2 14.2;la -3 5 12.8 19 6 13", f"Bas de bannière {fr}", f"{en} Banner Tail", "wool", True, tool="hoe", hard=.3)
meuble("grande_cloche", "la -3 -12 -3 19 -8 19;la -1 -8 -1 17 0 17;la 1 0 1 15 6 15;la 3 6 3 13 9 13;ac 7 9 6 9 16 10;ac 6.6 -16 6.6 9.4 -8 9.4;G -3.4 -10.6 -3.4 19.4 -9.4 19.4", "Grande cloche dorée", "Great Golden Bell", "stone", True, lum=0)
def tube(spec, dy=0):
    """La lunette penche de 22,5 degres ; trois troncons poses en (0, 0), (2, 1) et (-2, -1) ; dy rattrape la pente."""
    return ";".join((lambda q: f"{q[0]} {q[1]} {float(q[2])+dy} {q[3]} {q[4]} {float(q[5])+dy} {q[6]} z 22.5")(l.split()) for l in spec.split(";"))
meuble("lunette_a", tube("a -14 -1 -1 30 17 17;la -9 -2 -2 -5 18 18;la 9 -2 -2 14 18 18"), "Lunette (corps)", "Telescope Body", "stone", bx=[[0, 0, 0, 16, 16, 16]])
meuble("lunette_b", tube("a -16 -1 -1 20 17 17;la 20 -3 -3 30 19 19;la -8 -2 -2 -4 18 18;L 30 -1 -1 31 17 17", -2.4), "Lunette (objectif)", "Telescope Lens", "stone", bx=[[0, 0, 0, 16, 16, 16]])
meuble("lunette_c", tube("la -6 2 2 26 14 14;ac -14 1 1 -6 15 15;a 4 1 1 9 15 15", 2.4), "Lunette (oculaire)", "Telescope Eyepiece", "stone", bx=[[0, 0, 0, 16, 16, 16]])
meuble("lunette_pied", "f 5 0 5 11 16 11;f -8 0 6 24 4 10;f 6 0 -8 10 4 24;f -4 4 6.6 5 9 9.4;f 11 4 6.6 20 9 9.4;f 6.6 4 -4 9.4 9 5;f 6.6 4 11 9.4 9 20;la 3 13 3 13 16 13", "Pied de lunette", "Telescope Stand", bx=[[2, 0, 2, 14, 16, 14]])
meuble("barque_auvent", "b 0 -4 -14 16 -1 30;b -4 -3 -12 0 6 28;b 16 -3 -12 20 6 28;b 0 -3 -16 16 7 -12;b 0 -3 28 16 7 32;f -4.4 6 -13 .4 7.6 29;f 15.6 6 -13 20.4 7.6 29;f 0 7 -16 16 8.6 -12;f 0 7 28 16 8.6 32;f -3 6 -6 -1 22 -4;f 17 6 -6 19 22 -4;f -3 6 18 -1 22 20;f 17 6 18 19 22 20;ra -6 22 -9 22 24 23;ra -4 24 -7 20 26 21;w -6 19.6 -9 22 22 -8;w -6 19.6 22 22 22 23;s 0 2 0 16 4 6;s 0 2 14 16 4 20", "Barque à auvent", "Canopied Boat", bx=[[0, 0, 0, 16, 6, 16]])
meuble("balustre_or", "la 6 0 6 10 1.6 10;la 7 1.6 7 9 5 9;la 5 5 5 11 11 11;la 6 11 6 10 13 10;la 7.2 13 7.2 8.8 18 8.8", "Épi de faîtage doré", "Golden Finial", "stone", bx=[[5, 0, 5, 11, 16, 11]])
meuble("banc_dos", "s 0 6 3 16 8 12;s 0 9 12 16 11 13.4;s 0 12.4 12.4 16 15 13.8;ac 1 0 3.4 3 6 5;ac 13 0 3.4 15 6 5;ac 1 0 10.4 3 16 13;ac 13 0 10.4 15 16 13;ac .6 9 3 2.6 10.4 13;ac 13.4 9 3 15.4 10.4 13", "Banc à dossier", "Garden Bench", bx=[[0, 0, 3, 16, 8, 13], [0, 8, 11, 16, 15, 14]])
meuble("grand_lustre", "ac 7.4 6 7.4 8.6 16 8.6;la 6 2 6 10 6 10;la -6 2.4 7 22 4 9;la 7 2.4 -6 9 4 22;"+";".join(f"lu {a} 4 {b} {a+3} 8 {b+3};la {a-.6} 3.4 {b-.6} {a+3.6} 4.4 {b+3.6}" for a, b in ((-6, 6.5), (19, 6.5), (6.5, -6), (6.5, 19))), "Lustre doré", "Golden Chandelier", "stone", True, lum=15)
meuble("store_raye", ";".join(f"{k} {x} 2 0 {x+4} 5 5.4;{k} {x} 5 5.4 {x+4} 8 10.8;{k} {x} 8 10.8 {x+4} 11 16;{k} {x} {y} -.6 {x+4} 3 .4" for x, k, y in ((0, "r", -1), (4, "w", -.4), (8, "r", -1), (12, "w", -.4))), "Store rayé", "Striped Awning", "wool", True, tool="hoe", hard=.3)
meuble("lambris", "s 0 0 14.6 16 16 16;b 0 0 13.8 16 2.4 16;b 0 14 13.8 16 16 16;b 0 2.4 14 1.6 14 16;b 14.4 2.4 14 16 14 16;b 4 5 14.1 12 11.6 15", "Lambris sculpté", "Carved Panelling", "wood", True, tool="axe")
meuble("lambris_haut", "f 0 11 12.4 16 13 16;f 0 13 11.6 16 14.4 16;b 1 7 13 3.4 11 16;b 12.6 7 13 15 11 16", "Cimaise de bois", "Wooden Wall Rail", "wood", True, tool="axe")
meuble("niche", "a 0 0 13 3 16 16;a 13 0 13 16 16 16;a 3 13 13 13 16 16;a 0 0 10 16 2 16;a 3 11 13 4.6 13 16;a 11.4 11 13 13 13 16;j 6 2 11.4 10 7 14.8;G 6.6 7 12 9.4 9 14.2", "Niche à l'amphore", "Amphora Niche", "stone", True, tool="pickaxe")

# --- la nature : des roches tachetees comme sur les images, et des sols varies
def roche_t(c, taches, k=1., mou=0.):
    """Une pierre naturelle : des taches creme, grises et mauves, sans joints ; mou : la part couverte de mousse."""
    def f(r):
        q = np.kron(r.random((8, 8)), np.ones((2, 2))); o = np.zeros((16, 16, 3))+np.array(c, float); n = soft(r, 4)
        for i, t in enumerate(taches): w = np.clip((np.roll(np.roll(n, 5*i, 0), 3*i, 1)*.7+.45*np.roll(q, 3*i, i % 2)-.62)*3.4, 0, 1)[..., None]*.75; o = o*(1-w)+np.array(t)*w
        o *= (k*(.88+.17*q+.07*r.random((16, 16))))[..., None]
        if mou: m = (soft(r, 4)+.45*soft(r, 2)+.05*(9-Y)) > 1.22-mou; o[m] = (np.array((112, 136, 44))*(.70+.5*r.random((16, 16)))[..., None])[m]
        return np.dstack([np.clip(o, 0, 255), np.full((16, 16), 255.)])
    return f
TA1, TA2 = ((222, 208, 190), (158, 150, 158), (184, 164, 158)), ((186, 176, 172), (118, 112, 124), (146, 130, 130))
teintes("falaise_claire", *[roche_t((192, 184, 179), TA1, k) for k in (1., .94, 1.04, .98, .9)]); teintes("falaise_grise", *[roche_t((152, 145, 148), TA2, k) for k in (1., .93, 1.05, .97)])
teintes("falaise_ocre", *[roche_t((206, 188, 164), ((230, 214, 190), (176, 158, 144), (196, 172, 150)), k) for k in (1., .94, 1.04)]); teintes("falaise_moussue", *[roche_t((150, 143, 145), TA2, k, m) for k, m in ((1., .42), (.95, .28), (1., .6))])
def terre_t(c, grains, k=1.):
    def f(r):
        o = img(c, k*(.84+.20*soft(r, 4)+.12*np.kron(r.random((8, 8)), np.ones((2, 2)))+.06*r.random((16, 16))))
        for g, p in grains: m = r.random((16, 16)) < p; o[m, :3] = (np.array(g)*(.85+.3*r.random((16, 16)))[..., None])[m]
        return np.clip(o, 0, 255)
    return f
def gazon_t(c, k=1., brins=.5, fleurs=(), grains=(), plaques=()):
    """L'herbe vue d'en haut : des brins de deux ou trois pixels, clairs sur sombres, des plaques plus ou moins vertes ; fleurs : des points de couleur ; grains : la terre qui perce."""
    def f(r):
        o = img(c, k*(.84+.24*soft(r, 4)+.05*r.random((16, 16))))
        for g, p in plaques: m = soft(r, 4)+.35*soft(r, 2) > 1.10-p; o[m, :3] = o[m, :3]*.35+np.array(g)*k*.65*(.86+.24*r.random((16, 16)))[m][:, None]
        for q, n in ((1.20, 26), (.76, 26), (1.36, 7)):
            for _ in range(int(n*brins*2)):
                x, y, l, d = r.integers(16), r.integers(16), r.integers(2, 4), r.integers(-1, 2); t = q*r.uniform(.95, 1.05)
                for j in range(l): o[(y+j) % 16, (x+(d if j == l-1 else 0)) % 16, :3] *= t if j else 1+(t-1)*.6
        for g, p in grains: m = r.random((16, 16)) < p; o[m, :3] = (np.array(g)*(.82+.3*r.random((16, 16)))[..., None])[m]
        for g, n in fleurs:
            for _ in range(n): x, y = r.integers(1, 15, 2); o[y, x, :3] = np.array(g)*r.uniform(.92, 1.04); r.random() < .5 and o.__setitem__((y, (x+1) % 16, slice(0, 3)), np.array(g)*.9)
        return np.clip(o, 0, 255)
    return f
def cailloutis(c, tons, n=20, r0=(1.3, 2.7), k=1., jointe=.52):
    """Des galets ronds, poses les uns contre les autres : le haut clair, le bas dans l'ombre."""
    def f(r):
        o = img(np.array(c)*jointe, .9+.2*r.random((16, 16)))
        for _ in range(n*3):
            x, y, a, b = r.uniform(0, 16), r.uniform(0, 16), r.uniform(*r0), r.uniform(.72, 1.); t = np.array(tons[int(r.integers(len(tons)))])*k*r.uniform(.92, 1.06); dx, dy = (X-x+8) % 16-8, (Y-y+8) % 16-8; d = np.sqrt((dx/a)**2+(dy/(a*b))**2); m = d < 1; o[m, :3] = (t*(1.06-.16*(dy/a)-.12*d**2)[..., None])[m]
        return np.clip(o, 0, 255)
    return f
def sol_(n, fr, en, son, *fs): add(n, "plein", None, fr, en, son, .5, tool="shovel"); teintes(n, *fs)
TERRE_, CAIL_ = (134, 102, 68), (172, 162, 152)
sol_("gazon_frais", "Gazon frais", "Fresh Turf", "grass", *[gazon_t((106, 152, 54), k, b, fl, ((TERRE_, .012),), (((88, 134, 48), p),)) for k, b, fl, p in ((1., .55, (), .30), (1.04, .6, (((246, 244, 232), 2),), .2), (.96, .6, (), .45), (1.02, .5, (((250, 214, 82), 1),), .25), (1., .7, (), .15), (.98, .55, (((206, 170, 238), 1),), .35))])
sol_("gazon_sec", "Gazon sec", "Dry Turf", "grass", *[gazon_t((148, 158, 72), k, .6, (), ((TERRE_, g), ((206, 190, 120), .06)), (((178, 168, 92), p),)) for k, g, p in ((1., .03, .35), (1.05, .02, .5), (.95, .05, .2), (1.02, .07, .4))])
sol_("gazon_alpin", "Gazon de montagne", "Mountain Turf", "grass", *[gazon_t((100, 138, 66), k, .6, fl, ((CAIL_, g), (TERRE_, .02)), (((126, 146, 78), p),)) for k, fl, g, p in ((1., (), .02, .3), (1.05, (((236, 240, 250), 1),), .03, .4), (.95, (), .05, .2), (1., (((150, 130, 226), 1),), .02, .3))])
sol_("gazon_ombre", "Gazon d'ombre", "Shaded Turf", "grass", *[gazon_t((80, 124, 46), k, .5, (), ((TERRE_, g), ((96, 82, 48), .04)), (((104, 134, 44), p),)) for k, g, p in ((1., .03, .4), (1.06, .02, .55), (.94, .06, .3), (1.02, .04, .2))])
sol_("mousse_sol", "Sol moussu", "Mossy Ground", "moss", *[gazon_t((110, 138, 42), k, .35, (), (((152, 170, 62), .10), ((78, 104, 34), .10)), (((132, 156, 50), p),)) for k, p in ((1., .5), (1.05, .35), (.94, .4))])
sol_("terre_brune", "Terre brune", "Brown Earth", "rooted_dirt", *[terre_t(TERRE_, (((166, 134, 94), .10), ((100, 74, 48), .12), ((172, 160, 146), g), ((112, 128, 58), h)), k) for k, g, h in ((1., .04, .02), (.94, .08, .05), (1.06, .02, .01), (1., .03, .10))])
sol_("sol_aiguilles", "Sol d'aiguilles", "Needle Litter", "grass", *[gazon_t((132, 98, 58), k, .8, (), (((96, 118, 50), g), ((92, 66, 42), .08)), (((152, 114, 66), p),)) for k, g, p in ((1., .03, .4), (1.06, .06, .3), (.94, .10, .5))])
def sable_t(k=1., rides=0., humide=0.):
    def f(r):
        o = img((226, 208, 162), k*(.93+.09*soft(r, 4)+.05*r.random((16, 16))))
        if rides: o[..., :3] *= (1+rides*np.sin((Y+1.6*np.sin(X/16*6.283)+r.uniform(0, 6))*6.283/5.333))[..., None]
        for g, p in (((246, 236, 208), .05), ((186, 164, 122), .05)): m = r.random((16, 16)) < p; o[m, :3] = np.array(g)*k
        o[..., :3] *= 1-humide*np.array((.22, .24, .24)); return np.clip(o, 0, 255)
    return f
sol_("sable_ely", "Sable blond", "Golden Sand", "sand", sable_t(), sable_t(1.02, .035), sable_t(.98), sable_t(1., .045), sable_t(1.01)); sol_("sable_humide", "Sable humide", "Damp Sand", "sand", sable_t(1., 0, 1), sable_t(1., .04, 1), sable_t(.97, 0, 1.1))
sol_("galets_blancs", "Galets blancs", "White Pebbles", "gravel", *[cailloutis((206, 200, 192), ((246, 242, 234), (236, 230, 220), (224, 218, 210), (240, 232, 218), (214, 208, 202)), n, q, k) for n, q, k in ((18, (1.6, 3.0), 1.), (12, (2.0, 3.9), .985), (28, (1.2, 2.2), 1.01), (16, (1.5, 3.3), .97), (22, (1.4, 2.6), 1.))])
sol_("galets_ely", "Galets ronds", "Rounded Pebbles", "gravel", *[cailloutis((190, 184, 176), ((226, 220, 210), (198, 192, 186), (180, 175, 174), (212, 200, 184), (166, 162, 164)), n, q, k) for n, q, k in ((20, (1.4, 2.8), 1.), (14, (1.8, 3.6), .97), (30, (1.1, 2.), 1.03), (20, (1.3, 2.9), .94))])
sol_("gravier_ely", "Gravier fin", "Fine Gravel", "gravel", *[cailloutis((160, 146, 124), ((186, 170, 146), (162, 148, 128), (138, 126, 112), (196, 182, 160)), n, (.7, 1.5), k, .62) for n, k in ((60, 1.), (52, .95), (66, 1.04))])
def ratisse_t(r): o = img((226, 220, 208), .95+.04*r.random((16, 16))); o[..., :3] *= np.where(Y % 4 == 0, .84, np.where(Y % 4 == 1, 1.05, 1.))[..., None]; return np.clip(o, 0, 255)
sol_("gravier_ratisse", "Gravier ratissé", "Raked Gravel", "sand", ratisse_t)
add("haie_ely", "feuilles", feuilles((86, 126, 46), None, .18), "Haie taillée", "Clipped Hedge", "grass", .2, tool="hoe")
add("terre_profonde", "cube", None, "Terre à racines", "Root-Bound Earth", "rooted_dirt", .5, tool="shovel")
def racines_t(k):
    def f(r):
        o = terre_t((122, 92, 62), (((152, 122, 86), .10), ((90, 66, 44), .12), ((168, 158, 146), .05)), k)(r)
        for _ in range(3):
            x, y = r.uniform(0, 16), 0.
            for _ in range(int(r.integers(9, 22))): o[int(y) % 16, int(x) % 16, :3] = np.array((172, 142, 102))*r.uniform(.85, 1.1); y += .8; x += r.uniform(-.9, .9)
        return np.clip(o, 0, 255)
    return f
teintes("terre_profonde", *[racines_t(k) for k in (1., .94, 1.05, .98)])
add("terre_seche", "plein", None, "Terre sèche", "Dry Earth", "grass", .5, tool="shovel"); teintes("terre_seche", *[terre_t((178, 146, 104), (((214, 190, 146), .08), ((132, 104, 72), .07), ((196, 178, 106), p)), k) for k, p in ((1., .05), (.94, .10), (1.05, .02))])
add("herbe_rase", "plein", None, "Herbe rase", "Short Dry Turf", "grass", .5, tool="shovel"); teintes("herbe_rase", *[gazon_t((128, 160, 66), k, .5, (), ((TERRE_, p), ((172, 180, 92), .08)), (((150, 166, 78), q),)) for k, p, q in ((1., .03, .4), (.95, .06, .3), (1.05, .02, .5), (1., .10, .3))])
add("herbe_petales", "plein", None, "Herbe aux pétales", "Petal Turf", "grass", .5, tool="shovel"); teintes("herbe_petales", *[gazon_t((100, 146, 54), k, .5, (((255, 208, 228), n), ((248, 166, 200), n//2)), ((TERRE_, .02),), (((84, 128, 46), .35),)) for k, n in ((1., 14), (.97, 24), (1.02, 8), (1., 18))])
add("litiere_bambou", "plein", None, "Litière de bambou", "Bamboo Litter", "grass", .5, tool="shovel"); teintes("litiere_bambou", *[terre_t((112, 106, 52), (((168, 154, 84), .20), ((82, 92, 38), .22), ((186, 172, 104), .07)), k) for k in (1., .93, 1.06)])
# --- le vieux marbre des ruines : les memes grandes plaques, tachees, fendues, et gagnees par la mousse
def marbre_ruine(mousse=0., c=(214, 203, 182.), L=128):
    def f(r):
        o = marbre_grand(r, L, c); k = np.fft.fftfreq(L)*L; K = np.hypot(*np.meshgrid(k, k)); K[0, 0] = 1
        def bruit(p): q = np.fft.ifft2(np.fft.fft2(r.normal(size=(L, L)))*K**-p*(K > 1)).real; return q/q.std()
        o[..., :3] *= (1-.13*np.clip(bruit(1.7)-.35, 0, 1.4))[..., None]*np.array((1, .985, .95)); q = np.kron(bruit(1.2)[::2, ::2], np.ones((2, 2))); o[q > 1.7, :3] *= .86
        for _ in range(3):   # des fissures qui courent sur plusieurs blocs
            x, y = r.uniform(0, L, 2); a0 = r.uniform(0, 6.28); vu = set()
            for q_ in range(int(r.integers(60, 110))):
                a = a0+r.normal(0, .75) if q_ % 5 == 0 else a; x += np.cos(a); y += np.sin(a); i, j = int(y) % L, int(x) % L
                if (i, j) not in vu: vu.add((i, j)); o[i, j, :3] *= .70; o[(i+1) % L, j, :3] *= 1.05
        if mousse: m = bruit(1.25)+.35*(r.random((L, L))-.5); m = m > np.quantile(m, 1-mousse); t = np.array([(104, 128, 44), (90, 112, 36), (122, 146, 52), (78, 98, 32)], float)[r.integers(0, 4, (L, L))]; b = np.roll(m, 1, 0) & ~m; o[b, :3] *= .78; o[m, :3] = t[m]
        return np.clip(o, 0, 255)
    return f
def petit_ruine(mousse=0.):
    """Pour les marches et les dalles : une petite image sans dessin reconnaissable, qui se repete sans se voir."""
    base = marbre_v((212, 201, 180), 1., 0, 1)
    def f(r):
        o = base(r); L = 32; k = np.fft.fftfreq(L)*L; K = np.hypot(*np.meshgrid(k, k)); K[0, 0] = 1; bruit = lambda p, c: (lambda q: q/q.std())(np.fft.ifft2(np.fft.fft2(r.normal(size=(L, L)))*K**-p*(K > c)).real); o[..., :3] *= (1-.05*np.clip(bruit(1., 2), -1, 1.5))[..., None]
        if mousse: m = bruit(.55, 3); m = m > np.quantile(m, 1-mousse); b = np.roll(m, 1, 0) & ~m; o[b, :3] *= .82; o[m, :3] = np.array([(104, 128, 44), (90, 112, 36), (122, 146, 52), (78, 98, 32)], float)[r.integers(0, 4, (L, L))][m]
        return np.clip(o, 0, 255)
    return f
for n_, m_, f_, e_ in (("marbre_ancien", 0., "Vieux marbre", "Weathered Marble"), ("marbre_moussu", .36, "Vieux marbre moussu", "Mossy Weathered Marble")): add(n_, "plein", petit_ruine(m_*.8), f_, e_); C[n_]["continu"] = 4; add(n_+"_grand", "texture", marbre_ruine(m_), "", "")
