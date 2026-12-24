"""Le phenix en cubes : dessine le modele, ses trois poses et sa texture. Ecrit les .bbmodel (Blockbench) dans le dossier courant et,
avec "python3 tools/phoenix.py src/main/resources", le modele lu par le jeu. Avant = -Z, droite de la creature = +X, 16 unites = 1 bloc.
"""
import json, math, uuid, base64, io, sys, random, zlib
import numpy as np
from PIL import Image

NS = uuid.UUID("12345678-1234-5678-1234-567812345678")
def uid(s): return str(uuid.uuid5(NS, s))
rad, deg = math.radians, math.degrees
def Rx(a): c, s = math.cos(rad(a)), math.sin(rad(a)); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Ry(a): c, s = math.cos(rad(a)), math.sin(rad(a)); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rz(a): c, s = math.cos(rad(a)), math.sin(rad(a)); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def euler(R):  # R = Rz Ry Rx
    ry = math.asin(max(-1, min(1, -R[2,0])))
    if abs(R[2,0]) < 0.99999: return [deg(math.atan2(R[2,1],R[2,2])), deg(ry), deg(math.atan2(R[1,0],R[0,0]))]
    return [deg(math.atan2(-R[1,2],R[1,1])), deg(ry), 0.0]
def unit(v): v = np.array(v, float); return v/np.linalg.norm(v)

# ------------------------------------------------------------------ couleurs
T = np.array([(18,92,132),(26,114,152),(36,136,170),(48,156,184),(64,174,196),(88,194,206),(118,212,214),(158,232,222)], float)
CREAM = (206,200,148); PURPLE = (50,40,118); PURPLE2 = (66,52,138)
GOLD = [(176,136,66),(198,158,82),(216,180,102),(232,202,128)]
CHAIN = [(178,124,44),(206,152,62),(230,180,84),(246,206,116)]
CLAW = [(128,120,150),(152,146,174),(180,176,200)]
MAROON = [(92,34,38),(112,44,46)]
FL = [(236,112,24),(247,150,38),(252,190,58),(254,222,100),(254,246,170)]
def h(*k):
    n = 1469598103
    for v in k:
        n = ((n ^ (int(v) & 0xffffffff)) * 16777619) & 0xffffffff
        n ^= n >> 13
    n = (n * 2654435761) & 0xffffffff
    return ((n >> 8) & 0xffff) / 65535
def teal(v):
    v = max(0, min(7, v)); return tuple(int(c) for c in T[int(round(v))])
def patch(a, b, s):  # taches facon Minecraft : petits rectangles irreguliers
    return 1.5*h(a//2, b//2+3*(a//4), s) + 1.1*h(a//3+7, b, s+1) + 0.7*h(a, b, s+2) - 1.65

# ------------------------------------------------------------------ modele
class Bone:
    def __init__(s, name, parent, pivot):
        s.name, s.parent, s.pivot, s.rot, s.items = name, parent, np.array(pivot, float), [0,0,0], []
        if parent: parent.items.append(s)
    def G(s): return (s.parent.G() if s.parent else np.eye(3)) @ (Rz(s.rot[2]) @ Ry(s.rot[1]) @ Rx(s.rot[0]))
    def aim(s, R): s.rot = euler((s.parent.G() if s.parent else np.eye(3)).T @ R)
FACES = ["north","south","east","west","up","down"]
CUBES, TILES = [], {}
def cube(bone, name, fr, to, paint, rot=(0,0,0), origin=None, tile=None, inflate=0, mirror=False, faces=None):
    """paint(face, a, b, na, nb, p) -> (r,g,b[,a]) ou None ; p = position locale (0..1) du texel dans le cube."""
    fr, to = np.array(fr, float), np.array(to, float)
    c = dict(name=name, fr=fr, to=to, rot=list(rot), origin=list(origin if origin is not None else (fr+to)/2), inflate=inflate,
             tile=tile or name+str(len(CUBES)), mirror=mirror, faces=faces or FACES, bone=bone)
    if c["tile"] not in TILES:
        d = to-fr; t = {}
        # coin 0, axe s, axe t (comme Blockbench)
        ax = {"north":((1,1,0),(0,-1),(1,-1)),"south":((0,1,1),(0,1),(1,-1)),"east":((1,1,1),(2,-1),(1,-1)),"west":((0,1,0),(2,1),(1,-1)),
              "up":((0,1,0),(0,1),(2,1)),"down":((0,0,1),(0,1),(2,-1))}
        for f in c["faces"]:
            o,(sa,sd),(ta,td) = ax[f]
            na, nb = max(1,int(math.ceil(d[sa]-0.3))), max(1,int(math.ceil(d[ta]-0.3)))
            if d[sa] < 0.01 or d[ta] < 0.01: continue
            img = np.zeros((nb,na,4), np.uint8)
            for b in range(nb):
                for a in range(na):
                    p = np.array(o, float); p[sa] += sd*(a+.5)/na; p[ta] += td*(b+.5)/nb
                    q = paint(f, a, b, na, nb, p)
                    if q is not None: img[b,a] = tuple(int(x) for x in q[:3])+((q[3] if len(q)>3 else 255),)
            t[f] = img
        TILES[c["tile"]] = t
    CUBES.append(c); bone.items.append(c); return c

# ------------------------------------------------------------------ pinceaux
def burst(cx, cy, r, seed):
    """Eclat de flamme peint : centre clair, bord orange dechiquete."""
    def f(x, y, rx=1.0, ry=1.0):
        dx, dy = (x-cx)/rx, (y-cy)/ry
        d = math.hypot(dx, dy)/r + 0.55*h(math.floor(x), math.floor(y), seed) - 0.25
        if d > 1.0: return None
        return FL[4] if d < .22 else FL[3] if d < .45 else FL[2] if d < .65 else FL[1] if d < .84 else FL[0]
    return f
def body_paint(size, seed, base=4.0, extra=None, grad=0.0):
    sx, sy, sz = size
    def f(face, a, b, na, nb, p):
        x, y, z = p[0]*sx, p[1]*sy, p[2]*sz
        if extra:
            q = extra(face, a, b, na, nb, x, y, z)
            if q is not None: return q
        v = base + grad*(p[1]-.5) + patch(a, b, seed+FACES.index(face)*17)
        if face == "up": v += .5
        if face == "down": v -= .8
        if b == 0 and face not in ("up","down"): v += .8
        return teal(v)
    return f
def feather_paint(L, seed, long, axis=0):
    """plume allongee selon x (0 = racine) : fonce a la racine, clair au bout, stries dans la longueur, reflets creme."""
    def f(face, a, b, na, nb, p):
        s = p[0]*L; k = s/L
        row = int(p[1]*4) if face in ("north","south") else 5+int(p[2]*2)
        v = (.9 + 4.6*k) if long else (1.9 + 3.6*k)
        v += 1.5*h(int(s+3*h(row,seed))//4, row, seed) - .75 + .6*h(int(s)//2, row, seed+5) - .3
        if face == "up": v += .8
        if face == "down": v -= .6
        if long and k > .52 and face in ("north","south","up") and h(int(s+2*row)//3, row, seed+9) > .80: return CREAM
        return teal(v)
    return f
def gold_paint(seed, bands=0, pal=GOLD, axis=1, n=1):
    def f(face, a, b, na, nb, p):
        if bands:
            i = 2 if int(p[axis]*n) % 2 else 1
            i += (1 if face == "up" else 0) + (1 if h(a,b,seed) > .85 else 0)
        else:
            i = 1.5 + 1.4*h(a//2, b//2, seed) - .3 + (.6 if face == "up" else 0) - (.8 if face == "down" else 0)
        return pal[max(0, min(len(pal)-1, int(round(i))))]
    return f
IMAGES = 12                                                             # images d'une boucle de feu (une seconde environ)
MX, MT, HA = 1, 3, 3                                                    # marges : sur les cotes, au-dessus (la flamme monte), autour (le halo)
FLAMES = {}                                                             # tuile -> douze images ; elles vont dans une bande a part de l'atlas
def flame_sprite(w, hh, tongues, seed, sparks=4):
    """langues : (x0, largeur, hauteur, penchant). Douze images d'un feu qui bouge, en boucle : les langues montent et ondulent, le grain
    remonte, des etincelles s'envolent. Base en bas. Avec chaque image, son halo : une legere couche transparente autour de la flamme."""
    W_, H_ = w+2*MX, hh+MT; out = []; top = max(t[2] for t in tongues)
    for f in range(IMAGES):
        ph = 2*math.pi*f/IMAGES; g = np.zeros((H_, W_, 4), np.uint8)
        for j in range(H_):
            for i in range(W_):
                best = 0
                for n, (x0, tw, th, lean) in enumerate(tongues):
                    k = 1+n%2; q = 2.4*n+seed; T_ = th*(1+.20*math.sin(k*ph+q)+.09*math.sin((k+1)*ph+2*q))+.5
                    if j >= T_: continue
                    t = j/T_; dx = abs(i+.5-MX-(x0+lean*j+(.3+1.1*t)*math.sin(j*.75+x0-k*ph))); hw = tw/2*(1-t)**.75+.3
                    if dx < hw: best = max(best, .18+(1-t)*.62+(1-dx/hw)*.42*(1-t*.6))
                if best > 0:
                    best += .30*h(i, ((j-f)%IMAGES)//2, seed)-.14-(.08 if j == 0 else 0)
                    g[H_-1-j, i] = (FL[4] if best > 1.02 else FL[3] if best > .84 else FL[2] if best > .62 else FL[1] if best > .38 else FL[0])+(255,)
        for k in range(sparks):
            a_ = (f+int(IMAGES*h(k,seed,7)))%IMAGES; i = int(h(k,seed,1)*w+MX+1.2*math.sin(a_*.8+k)); j = int(top*.40+a_*.9)
            if a_ < 9 and 0 <= i < W_ and 0 <= j < H_ and g[H_-1-j, i, 3] == 0: g[H_-1-j, i] = FL[3 if a_ < 3 else 2 if a_ < 6 else 1]+(255,)
        # le halo : plus la flamme est loin, plus il s'efface
        m = np.pad(g[..., 3] > 0, HA); yy, xx = np.nonzero(m); D_ = np.full(m.shape, 99.); L_ = np.zeros(m.shape+(4,), np.uint8)
        for y in range(m.shape[0]):
            for x in range(m.shape[1]): D_[y, x] = math.sqrt(((yy-y)**2+(xx-x)**2).min()) if len(yy) else 99.
        al = np.where(D_ < .5, .34, np.clip(.42*(1-D_/(HA+.6)), 0, 1)); al = np.where(al < .11, 0, al); L_[..., :3] = np.where((D_ < 1.5)[..., None], (255, 196, 84), (250, 142, 44)); L_[..., 3] = (al*255).astype(np.uint8); L_[al == 0] = 0
        out.append((g, L_))
    return out
def plane(bone, name, c, w, hh, sprite, rot=(0,0,0), origin=None, flip=False, tile=None, mirror=False):
    """flamme plate, base centree en c, debout (+Y), face avant/arriere ; et son halo, un peu plus grand"""
    c = np.array(c, float); FLAMES.setdefault(tile, [q[0] for q in sprite]); FLAMES.setdefault(tile+"_halo", [q[1] for q in sprite]); o = origin if origin is not None else c; x = w/2+MX
    def add(n, fr, to, t): k = dict(name=n, fr=fr, to=to, rot=list(rot), origin=list(o), inflate=0, tile=t, mirror=mirror, faces=["north", "south"], bone=bone); CUBES.append(k); bone.items.append(k)
    add(name, c-[x,0,0], c+[x,hh+MT,0], tile); add("halo_"+name, c+[-x-HA,-HA,.2], c+[x+HA,hh+MT+HA,.2], tile+"_halo")

# ================================================================== construction
root = Bone("phenix", None, (0,0,0))
body = Bone("corps", root, (0,0,0))

EMB = ["#........#",
       "##..##..##",
       "###.##.###",
       ".########.",
       "..######..",
       "...####...",
       "....##....",
       "...#..#...",
       "..#....#.."]
sb1, sb2 = burst(1.5, 6.5, 4.6, 3), burst(1.5, 6.5, 4.6, 4)
def torso_x(face, a, b, na, nb, x, y, z):
    if face == "north":
        i, j = a-1, b-2
        if 0 <= j < 9 and 0 <= i < 10 and EMB[j][i] == "#": return PURPLE2 if h(i,j,5) > .72 else PURPLE
        if y > 10.8 or (y < 3.2 and h(a//2,b,77) > .4): return teal(6)
        if y < 1.2: return teal(5+h(a,b,3)*2)
    if face in ("east","west"): return sb1(z, y, 1.0, 1.0)
    if face == "south":
        q = burst(6, 8, 4.2, 9)(x, y, .75, 1.5); return q
    if face == "up":
        q = burst(6, 9.5, 4.5, 12)(x, z, .8, 1) if z > 5 else None
        return q or teal(3.4+patch(a, b, 31))
cube(body, "torse", (-6,0,-5), (6,12,5), body_paint((12,12,10), 11, 4.9, torso_x, 1.4))
def pelvis_x(face, a, b, na, nb, x, y, z):
    if face == "south": return burst(5, 3, 4, 19)(x, y, .7, 1.4)
cube(body, "bassin", (-5,-7,-3.4), (5,0,4.4), body_paint((10,7,7.8), 12, 3.4, pelvis_x, 1.0))
# flammes des flancs
S_SIDE = flame_sprite(8, 8, [(4,7,5,0),(2.3,2.6,7,-.12),(5.7,2.6,8,.15)], 21, 3)
S_NECK = flame_sprite(8, 9, [(3.6,4.6,5,.1),(2.6,2.2,7.5,-.08),(4.6,2,8.5,.3)], 22, 4)
S_BACK = flame_sprite(14, 7, [(2.6,4.4,4.5,.1),(6.6,4.6,6.2,.1),(10.8,4.2,4.2,.1),(9,2.4,6.8,.2)], 23, 3)
S_HEAD = flame_sprite(12, 13, [(3.6,6,6.5,.05),(7.5,5.5,6,.12),(5.2,3.6,11.5,.3),(9.6,2.6,7.5,.12)], 24, 4)
S_HEAD2 = flame_sprite(8, 10, [(4,6,6,0),(2.8,3,9.5,.1),(5.6,2.4,7,.05)], 25, 3)
S_WING = flame_sprite(9, 10, [(4.5,6,5,0),(4.2,3.4,9.5,.02),(6.6,2.4,6,.1),(2.2,2.4,4.5,-.1)], 26, 4)
S_WING2 = flame_sprite(7, 6, [(3.5,4.6,3,0),(4,2.6,5.6,0),(1.8,2,3.4,-.05)], 27, 2)
S_WISP = flame_sprite(6, 8, [(3,4.6,5,0),(3,2.6,7.5,0)], 28, 2)
S_WISP2 = flame_sprite(7, 10, [(3.5,4.6,5,0),(3,2.6,9.5,.05),(5.2,2,6,.1)], 29, 3)
S_TAIL = flame_sprite(10, 7, [(5,8,4,0),(4,3,6.5,.1),(7,3,5,.15)], 30, 3)
FBONES, WFB = [], []
for sx, m in ((1,False),(-1,True)):
    n = "_d" if sx > 0 else "_g"
    s = body
    plane(s, "flamme_flanc"+n, (sx*6, 6.4, -4.4), 8, 8, S_SIDE, (0, sx*14, -sx*84), None, tile="fside", mirror=m)
    fb = Bone("flammes_epaule"+n, body, (sx*3.6, 11.4, 1.0)); FBONES.append((fb, sx))
    plane(fb, "flamme_epaule"+n, (sx*3.6, 11.4, 1.0), 8, 9, S_NECK, (0,0,0), None, tile="fneck", mirror=m)
    plane(fb, "flamme_epaule2"+n, (sx*3.6, 11.4, 1.0), 8, 9, S_NECK, (0,90,0), None, tile="fneck", mirror=not m)
    # crete dorsale : base sur le dos, pointe vers l'arriere
    plane(s, "flamme_dos"+n, (sx*1.2, 6, 4.9), 14, 7, S_BACK, (90, 0, 90-sx*16), None, tile="fback", mirror=m)
plane(body, "flamme_reins", (0, -2.5, 4.3), 10, 7, S_TAIL, (90, 0, 90), None, tile="ftail")

# ---- cou, tete
neck1 = Bone("cou_bas", body, (0,11.6,-2.4))
cube(neck1, "cou_bas", (-2.6,10.6,-5), (2.6,19.6,0.2), body_paint((5.2,9,5.2), 13, 3.9))
neck2 = Bone("cou_haut", neck1, (0,18.8,-2.4))
cube(neck2, "cou_haut", (-2.4,17.6,-4.8), (2.4,26,0), body_paint((4.8,8.4,4.8), 14, 4.3))
plane(neck1, "flamme_cou", (0,14.5,0.1), 10, 7, S_TAIL, (90,0,90), None, tile="ftail")
head = Bone("tete", neck2, (0,25.2,-2.4))
HF = ["........","pp....pp","..p..p..","wkppppkw","........","pp....pp","........"]
HS = ["........","pp..p...","..pp....","wwpp....","..p.....","pp......","........"]  # col 0 = avant
def head_x(face, a, b, na, nb, x, y, z):
    k = None
    if face == "north": k = HF[b][a]
    if face == "east": k = HS[b][na-1-a]
    if face == "west": k = HS[b][a]
    if face == "up": return burst(4, 4, 3.6, 41)(x, z, .8, 1)
    if k == "p": return PURPLE2 if h(a,b,8) > .7 else PURPLE
    if k == "w": return (232,238,236) if a % 2 == 0 or face == "north" else (206,218,206)
    if k == "k": return (14,16,26)
cube(head, "tete", (-4,24.6,-8), (4,31.6,0), body_paint((8,7,8), 15, 4.4, head_x))
def mask_paint(face, a, b, na, nb, p):
    if face in ("up","down"): return None
    k = HF[b][a] if face == "north" else HS[b][na-1-a] if face == "east" else HS[b][a] if face == "west" else "."
    if k == "p": return PURPLE2 if h(a,b,8) > .7 else PURPLE
cube(head, "masque", (-4,24.6,-8), (4,31.6,0), mask_paint, inflate=.22, faces=["north","east","west"])
beak = Bone("bec_haut", head, (0,26.8,-8))
cube(beak, "bec", (-1.8,24.9,-15), (1.8,27.9,-8), gold_paint(51))
cube(beak, "bec_crochet", (-1.8,23,-15), (1.8,24.9,-12.8), gold_paint(52))
jaw = Bone("bec_bas", head, (0,25,-8)); jaw.rot = [0,0,0]
def jaw_x(face, a, b, na, nb, p):
    if face == "up" and 0 < a < na-1 and b > 0: return MAROON[int(h(a,b,4) > .5)]
    return gold_paint(53)(face, a, b, na, nb, p)
cube(jaw, "bec_bas", (-1.5,23.4,-12.6), (1.5,24.9,-7.6), jaw_x)
plane(head, "flamme_tete", (0,31.5,-4.0), 12, 13, S_HEAD, (0,90,0), None, tile="fhead")
plane(head, "flamme_tete2", (1.3,31.5,-3.6), 12, 13, S_HEAD, (0,68,6), None, tile="fhead", mirror=True)
plane(head, "flamme_tete3", (0,31.5,-5.0), 8, 10, S_HEAD2, (0,0,0), None, tile="fhead2")
plane(head, "flamme_tete4", (0,31.5,-1.6), 8, 10, S_HEAD2, (-10,8,0), None, tile="fhead2", mirror=True)

# ---- ailes : coordonnees relevees sur l'image de face (u = vers l'exterieur, v = vers le haut)
def Z(px, py): return ((672-(40+px/2))/8.75, (463-(50+py/2))/8.75 - 4.7)  # 4,7 : hauteur ajoutee par la perspective de l'image
A1, A2, A3 = 12.0, 31.0, 24.0
W0 = np.array([5.6, 9.6]); L1, L2, L3 = 14.6, 17.4, 19.2
def dirv(a): return np.array([math.cos(rad(a)), math.sin(rad(a))])
W1 = W0 + dirv(A1)*L1; W2 = W1 + dirv(A2)*L2; W3 = W2 + dirv(A3)*L3
# longues plumes : (bout, angle) ; angle 0 = horizontal vers l'exterieur, positif vers le haut
PRIM = [((50,48),31),((30,232),15.5),((76,378),3.5),((172,522),-13),((268,618),-25),((376,690),-37),((476,738),-47),
        ((578,768),-59),((655,800),-66),((733,806),-71),((797,830),-75),((867,846),-80),((940,858),-83),((1030,872),-86.5),((1097,850),-89)]
COV = [((382,350),2),((404,416),-10),((440,475),-22),((492,534),-35),((546,572),-47),((606,594),-58),((664,620),-66),((728,642),-70),((790,668),-74),
       ((846,690),-79),((904,688),-83),((960,706),-87),((1030,700),-88),((1096,690),-90)]
WZ = 1.6
def make_wing(sx):
    n = "_d" if sx > 0 else "_g"; m = sx < 0
    def P(v, z=0): return (sx*v[0], v[1], z)
    b1 = Bone("aile1"+n, body, (sx*W0[0], W0[1], WZ))
    base = np.array([W0[0], W0[1]])
    # au repos l'aile est etiree droite le long de X ; la pose est donnee par les os
    X1, X2, X3 = W0[0]+L1, W0[0]+L1+L2, W0[0]+L1+L2+L3
    y = W0[1]
    b2 = Bone("aile2"+n, b1, (sx*X1, y, WZ)); b3 = Bone("aile3"+n, b2, (sx*X2, y, WZ))
    def box(b, name, x0, x1, y0, y1, z0, z1, paint, rot=0, org=None, tile=None, ry=0):
        fr, to = (min(sx*x0,sx*x1), y0, z0), (max(sx*x0,sx*x1), y1, z1)
        o = org if org else ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)
        return cube(b, name+n, fr, to, paint, (0, sx*ry, sx*rot), (sx*o[0], o[1], o[2]), tile, 0, m)
    def arm(L, seed, t, fx):
        fl = burst(fx, 2.0, 4.0, seed)
        def f(face, a, b, na, nb, p):
            x = p[0]*L
            q = fl(x, p[1]*4 if face in ("north","south") else 2+(p[2]*4-2)*.8, 1.0, 1.1) if face in ("north","south","up","down") else None
            if q: return q
            v = 4.1 + patch(a, b, seed) + (1.5 if face == "up" else 0) - (.8 if face == "down" else 0) + (.7 if b == 0 and face in ("north","south") else 0)
            return teal(v)
        return f
    # le cube est peint cote +X puis renverse pour l'autre aile (meme texture)
    box(b1, "bras1", W0[0]-1, X1+.3, y-2.3, y+2.3, WZ-2.4, WZ+2.4, arm(L1+1.3, 61, 4.6, 9.2), tile="arm1")
    box(b2, "bras2", X1, X2+.3, y-2.1, y+2.1, WZ-2.1, WZ+2.1, arm(L2+.3, 62, 4.2, 10.5), tile="arm2")
    box(b3, "bras3", X2, X3, y-1.9, y+1.9, WZ-1.9, WZ+1.9, arm(L3, 63, 3.8, 14.2), tile="arm3")
    joints = [(b1, W0, A1, W0[0]), (b2, W1, A2, X1), (b3, W2, A3, X2)]
    def feather(name, i, tip, ang, which, w, t, z, long, minlen):
        b, w0, aa, x0 = joints[which]
        tip = np.array(Z(*tip)); d = dirv(ang)
        # vers le repere de l'os : translation puis rotation inverse
        rel = tip - w0; c, s_ = math.cos(rad(-aa)), math.sin(rad(-aa))
        loc = np.array([c*rel[0]-s_*rel[1], s_*rel[0]+c*rel[1]]); la = ang-aa; dl = dirv(la)
        # la racine remonte jusqu'a l'axe du bras (y=0) ou jusqu'a la longueur maximale
        L = minlen
        if dl[1] < -.12: L = min(max(-loc[1]/-dl[1] - .6 if loc[1] < 0 else minlen, 6), minlen)
        r = loc - dl*L
        xo, yo = x0+r[0], y+r[1]
        tl = f"{name}{i}"
        cap = 1.6 if long else 1.3
        box(b, name+str(i+1), xo, xo+L-cap, yo-w/2, yo+w/2, z-t/2, z+t/2, feather_paint(L, 100+i*7+(0 if long else 500), long), la, (xo,yo,z), tl)
        # bout en escalier : deux petits crans
        def endp(face, a, b_, na, nb, p): return teal(5.6+1.4*h(a,b_,i)) if h(a,b_,i,3) < .8 or not long else CREAM
        k = 1 if i % 2 else -1
        box(b, name+"_bout"+str(i+1), xo+L-cap-.02, xo+L-.2, yo-w*.5+(w*.28 if k > 0 else 0), yo+w*.5-(0 if k > 0 else w*.28), z-t/2+.02, z+t/2-.02, endp, la, (xo,yo,z), tl+"e")
        box(b, name+"_pointe"+str(i+1), xo+L-.22, xo+L+.7, yo-w*.2+k*.3, yo+w*.18+k*.3, z-t/2+.04, z+t/2-.04, endp, la, (xo,yo,z), tl+"p")
        return b, xo, yo, L, la, z
    keep = []
    for i, (tip, ang) in enumerate(PRIM):
        which = 2 if i < 7 else 1 if i < 11 else 0
        keep.append(feather("plume", i, tip, ang, which, 3.7 if i < 7 else 3.2, 1.0, WZ + (.16 if i % 2 else -.16), True, 24 if i == 0 else 25))
    for side, z in ((0, WZ-1.05), (1, WZ+1.05)):
        for i, (tip, ang) in enumerate(COV):
            which = 2 if i < 6 else 1 if i < 10 else 0
            feather("couverture_"+("av" if side == 0 else "ar"), i, tip, ang, which, 2.9, .8, z + (.14 if i % 2 else -.14), False, 15)
    # flammes : une gerbe sur chaque bras, des flammeches au bout des plumes
    for b, x, sp, w, hh, nm, tl in ((b1, W0[0]+8.4, S_WING2, 7, 6, "1", "fw2"), (b2, X1+10.4, S_WING, 9, 10, "2", "fw1"), (b3, X2+14.2, S_WING, 9, 10, "3", "fw1")):
        o = (sx*x, y, WZ); fb = Bone("flamme_bras"+nm+n, b, o); WFB.append((fb, sx, 0))
        c = (sx*x, y+1.4, WZ)
        plane(fb, "flamme_bras"+nm+"a"+n, c, w, hh, sp, (0,0,0), None, tile=tl, mirror=m)
        plane(fb, "flamme_bras"+nm+"b"+n, c, w, hh, sp, (0,90,0), None, tile=tl, mirror=not m)
    for b, x, k in ((b1, W0[0]+3.6, 1), (b2, X1+3.4, 2), (b2, X1+16.4, 3), (b3, X2+6.0, 4), (b3, X2+22.0, 5)):
        fb = Bone(f"flamme_bord{k}{n}", b, (sx*x, y, WZ)); WFB.append((fb, sx, 0)); c = (sx*x, y+1.3, WZ)
        plane(fb, f"flamme_bord{k}a{n}", c, 7, 6, S_WING2, (0,0,0), None, tile="fw2", mirror=not m); plane(fb, f"flamme_bord{k}b{n}", c, 7, 6, S_WING2, (0,90,0), None, tile="fw2", mirror=m)
    for i, back, sp, w, hh, tl, dn in ((3,.10,S_WISP,6,8,"fwisp",0),(6,.14,S_WISP,6,8,"fwisp",0),(9,.24,S_WISP2,7,10,"fwisp2",1),(13,.16,S_WISP2,7,10,"fwisp2",1)):
        b, xo, yo, L, la, z = keep[i]
        q = np.array([xo,yo]) + dirv(la)*L*(1-back); o = (sx*q[0], q[1], WZ)
        fb = Bone(f"flammeche{i}{n}", b, o); WFB.append((fb, sx, 1+dn))
        for zz, k in ((-1.3,"av"),(1.3,"ar")):
            plane(fb, f"flammeche{i}_{k}{n}", (o[0], o[1]-1.5, WZ+zz), w, hh, sp, (0,0,0), o[:2]+(WZ+zz,), tile=tl, mirror=m)
    return b1, b2, b3
WD, WG = make_wing(1), make_wing(-1)

# ---- pattes
LEGS = {}
for sx in (1,-1):
    n = "_d" if sx > 0 else "_g"; m = sx < 0
    hip = Bone("cuisse"+n, body, (sx*5.4,-3.2,-0.5))
    cube(hip, "cuisse"+n, (sx*5.4-2.5,-10.6,-3.1), (sx*5.4+2.5,-1.4,2.1), body_paint((5,9.2,5.2), 16, 4.3, None, 1.2), tile="thigh", mirror=m)
    shin = Bone("tibia"+n, hip, (sx*5.4,-10,-0.5))
    cube(shin, "tibia"+n, (sx*5.4-1,-15.6,-1.5), (sx*5.4+1,-9.8,.5), gold_paint(71, 1, GOLD, 1, 6), tile="shin", mirror=m)
    foot = Bone("pied"+n, shin, (sx*5.4,-15.2,-0.5))
    cx, cy, cz = sx*5.4, -15.2, -.5
    def toe(name, ry, rx, L, w=1.7, back=False):
        # doigt : phalange puis griffe recourbee
        o = (cx,cy,cz); s = 1 if not back else -1
        tb = Bone(name+n, foot, o); tb.rot = [rx, ry, 0]
        z0, z1 = (cz-L, cz+.6) if not back else (cz-.6, cz+L)
        cube(tb, name+n, (cx-w/2, cy-1, z0), (cx+w/2, cy+.8, z1), gold_paint(72, 1, GOLD, 2, 5), tile="toe"+("b" if back else ""), mirror=m)
        zt = cz-L if not back else cz+L
        gb = Bone(name+"_griffe"+n, tb, (cx, cy, zt)); gb.rot = [-38 if not back else 38, 0, 0]
        ze = (zt-1.4, zt+.4) if not back else (zt-.4, zt+1.3)
        cube(gb, name+"_griffe"+n, (cx-w/2+.2, cy-.8, ze[0]), (cx+w/2-.2, cy+.55, ze[1]), gold_paint(73, 0, CLAW), tile="claw"+("b" if back else ""), mirror=m)
        return tb
    toes = [toe("doigt_ext", -sx*36, 0, 5.2), toe("doigt_mil", 0, 0, 5.8), toe("doigt_int", sx*36, 0, 5.2), toe("doigt_arr", 0, 0, 3.4, 1.5, True)]
    LEGS[sx] = (hip, shin, foot, toes)

# ---- rubans et chaines : files d'os accroches bout a bout, au repos pendus droit vers le bas
def strand(name, parent, anchor, nseg, seglen):
    bones, p, q = [], parent, np.array(anchor, float)
    for i in range(nseg):
        b = Bone(f"{name}_{i+1}", p, q); bones.append(b); p = b; q = q - [0,seglen,0]
    return bones
def ribbon(name, parent, anchor, nseg, seglen, w0, w1, seed, flame=0, tile=None, mirror=False):
    bs = strand(name, parent, anchor, nseg, seglen)
    for i, b in enumerate(bs):
        x, y, z = b.pivot; w = w0+(w1-w0)*i/(nseg-1)
        def paint(face, a, bb, na, nb, p, i=i, w=w):
            s = (i + 1 - p[1])*seglen; col = p[0]*2-1
            v = 4.2 + 1.7*h(int(s)//3, int(p[0]*w), seed) - .85 + .9*h(int(s), int(p[0]*w), seed+1) - .45
            if face in ("north","south"):
                # veine de flamme qui serpente au centre du ruban
                k = abs(col - .45*math.sin(s*.33+seed)) + .5*h(int(s)//2, int(p[0]*w), seed+4)
                on = h(int(s)//8, seed+6) > .34
                near = max(0, 1.15-s/17)*flame if s < 17 else (.7*flame if (s % 24) > 15 else 0)
                if near and k < 1.2*near + .1: return FL[4] if k < .34*near else FL[3] if k < .62*near else FL[2] if k < .9*near else FL[1]
                if on and k < .42: return FL[3] if k < .16 else CREAM if h(int(s),seed) > .5 else FL[2]
                if on and k < .62 and h(int(s), int(p[0]*w), seed+8) > .6: return CREAM
            return teal(v)
        cube(b, f"{name}_{i+1}", (x-w/2, y-seglen-.35, z-.35), (x+w/2, y+.35, z+.35), paint, tile=f"{tile or name}_{i}", mirror=mirror)
    b = bs[-1]; x, y, z = b.pivot; yb = y-seglen-.3
    def ep(face, a, bb, na, nb, p): return teal(5+2*h(a,bb,seed))
    cube(b, name+"_frange1", (x-w1*.5, yb-2.6, z-.3), (x-w1*.12, yb, z+.3), ep, tile=(tile or name)+"_e1", mirror=mirror)
    cube(b, name+"_frange2", (x-w1*.16, yb-4.4, z-.28), (x+w1*.2, yb, z+.28), ep, tile=(tile or name)+"_e2", mirror=mirror)
    cube(b, name+"_frange3", (x+w1*.18, yb-1.6, z-.3), (x+w1*.5, yb, z+.3), ep, tile=(tile or name)+"_e3", mirror=mirror)
    return bs
def pose_strand(bs, pts, nrm):
    """pts : points de passage (repere monde) ; nrm(i, d) : direction de l'epaisseur."""
    pts = [np.array(p, float) for p in pts]
    # courbe de Catmull-Rom reechantillonnee a pas constant
    P = [2*pts[0]-pts[1]]+pts+[2*pts[-1]-pts[-2]]; C = []
    for i in range(1, len(P)-2):
        for t in np.linspace(0,1,40,endpoint=False):
            a,b,c,d = P[i-1:i+3]
            C.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    C.append(pts[-1]); C = np.array(C)
    sl = abs(bs[0].pivot[1]-bs[1].pivot[1]); at = C[0]; k = 0; prev = None
    for i, b in enumerate(bs):
        while k < len(C)-1 and np.linalg.norm(C[k]-at) < sl: k += 1
        d = C[k]-at if np.linalg.norm(C[k]-at) > .3*sl else prev
        d = unit(d); prev = d*sl
        n = np.array(nrm(i/(len(bs)-1), d), float); n = unit(n - d*(n@d))
        y = -d; z = n; x = np.cross(y, z)
        b.aim(np.stack([x,y,z], 1)); at = at + d*sl

tailC = ribbon("queue", body, (0,-6.4,1.6), 9, 5.4, 5.6, 3.4, 81, 1.0)
tailL = {s: ribbon("ruban_long"+("_d" if s > 0 else "_g"), body, (s*3.4,-6.2,2.6), 10, 5.4, 4.0, 2.6, 82, .35, "rl", s < 0) for s in (1,-1)}
tailS = {s: ribbon("ruban_court"+("_d" if s > 0 else "_g"), body, (s*4.2,-5.4,3.4), 5, 4.6, 3.4, 2.2, 83, 0, "rc", s < 0) for s in (1,-1)}
for s in (1,-1):
    n = "_d" if s > 0 else "_g"
    for i, hh in ((4, 0),(7, 1)):
        b = tailL[s][i]; x,y,z = b.pivot
        for r, k in ((90,"a"),(62,"b")):
            plane(b, f"flamme_ruban{i}{k}{n}", (x, y-2.6, z), 10, 7, S_TAIL, (90,0,r), None, tile="ftail", mirror=(k == "b"))
for i in (2,5):
    b = tailC[i]; x,y,z = b.pivot
    plane(b, f"flamme_queue{i}", (x, y-2.2, z), 10, 7, S_TAIL, (90,0,80), None, tile="ftail")
LINK = 2.35; NL = 30
def chain(name, parent, anchor, mirror):
    bs = strand(name, parent, anchor, NL, LINK)
    for i, b in enumerate(bs):
        x, y, z = b.pivot; t, w, Lk = .72, 2.3, LINK+1.15; y0, y1 = y-LINK-.58, y+.58
        flat = i % 2 == 0
        def bx(nm, u0, u1, v0, v1):
            if flat: f, g = (x+u0, v0, z-t/2), (x+u1, v1, z+t/2)
            else: f, g = (x-t/2, v0, z+u0), (x+t/2, v1, z+u1)
            cube(b, f"{name}_{i+1}{nm}", f, g, gold_paint(90+i%3, 0, CHAIN), tile=f"ch{nm in 'ab'}{int(flat)}{i%3}")
        bx("a", -w/2, -w/2+t, y0, y1); bx("b", w/2-t, w/2, y0, y1)
        bx("c", -w/2+t, w/2-t, y1-t, y1); bx("d", -w/2+t, w/2-t, y0, y0+t)
    return bs
CH = {s: chain("chaine"+("_d" if s > 0 else "_g"), body, (s*7.6,-6.2,1.2), s < 0) for s in (1,-1)}

# ================================================================== poses
def reset():
    for c in ALL:
        if "griffe" not in c.name and not c.name.startswith("doigt"): c.rot = [0,0,0]
ALL = []
def coll(b):
    ALL.append(b)
    for i in b.items:
        if isinstance(i, Bone): coll(i)
coll(root)
def mir(R): M = np.diag([-1,1,1]); return M@R@M
def wings(Rs):
    for k in range(3): WD[k].aim(Rs[k])
    for k in range(3): WG[k].aim(mir(Rs[k]))
def anchor_world(b):
    """position du pivot d'un os dans le monde"""
    p = b.pivot.copy(); q = b.parent
    while q: p = q.pivot + (Rz(q.rot[2])@Ry(q.rot[1])@Rx(q.rot[0]))@(p-q.pivot); q = q.parent
    return p
def via(b, pts): a = anchor_world(b); return [a]+[np.array(p, float) for p in pts]

PAR = dict(tz=.62, dih=1.0)
def pose_face():
    reset()
    body.rot = [-12,0,0]
    neck1.aim(Rx(-34)); neck2.aim(Rx(2)); head.aim(Rx(0)); beak.rot = [-6,0,0]; jaw.rot = [4,0,0]
    wings([Ry(-6)@Rz(A1), Ry(-3)@Rz(A2), Ry(2)@Rz(A3)])
    for fb, sx in FBONES: fb.aim(Rz(-sx*24)@Rx(8)@Ry(sx*20))
    for fb, sx, k in WFB: fb.aim(Rz(180) if k == 2 else Rz(0))
    for s,(hip,shin,foot,toes) in LEGS.items():
        hip.aim(Rz(s*3)@Rx(46)); shin.aim(Rx(-3)); foot.aim(Rx(0))
        for t, k in zip(toes, (-42,-56,-42)): t.rot[0] = k
        toes[3].rot[0] = 62
    pose_strand(tailC, via(tailC[0], [(.4,-14,.4),(0,-21,-.6),(-1.5,-28,.4),(-5,-35,3),(-9,-42,5),(-10,-50,4),(-6,-58,2)]), lambda t,d: (.25,.1,1))
    PL = [(7,-13.6),(11,-18.6),(15,-21.5),(19,-20),(25,-16),(31,-14.6),(37,-16.4),(41,-23.5),(43.6,-32),(44,-38)]
    PS = [(8.4,-11.6),(12.8,-15),(17.4,-15.4),(20.5,-12.6),(22.4,-10)]
    for s in (1,-1):
        for st, P, z in ((tailL, PL, 2.5), (tailS, PS, 5)):
            pose_strand(st[s], via(st[s][0], [(s*x,y,z) for x,y in P]), lambda t,d,s=s: np.array([-d[1]*.7, d[0]*.7, 0])*s + [0,0,.8])
    C1 = [(12.6,-10),(16,-15.4),(19.4,-20),(21,-26),(21.2,-33),(19.6,-41),(15,-47),(9,-50),(4,-48),(0,-42)]
    C2 = [(-13.6,-10.6),(-18.2,-16.6),(-21.4,-22.4),(-23.8,-26.4),(-27,-28.6),(-30.4,-27),(-34.4,-25.6),(-38.4,-27.2),(-41,-31),(-41.8,-37),(-40,-44),(-35,-49)]
    pose_strand(CH[1], via(CH[1][0], [(x,y,-1.5) for x,y in C1]), lambda t,d: (.35,.15,1))
    pose_strand(CH[-1], via(CH[-1][0], [(x,y,-1.5) for x,y in C2]), lambda t,d: (-.35,.15,1))

def pose_vol():
    reset(); tz, dk = PAR["tz"], PAR["dih"]
    body.rot = [-60,0,0]
    neck1.aim(Rx(-80)); neck2.aim(Rx(-74)); head.aim(Rx(-5)); beak.rot = [0,0,0]; jaw.rot = [-26,0,0]
    dih = [24, 20, 9]; swe = [12, 16, 2]
    wings([Rz(dih[k]*dk)@Rx(-80)@Rz(swe[k]) for k in range(3)])
    for fb, sx in FBONES: fb.aim(Rz(-sx*10)@Rx(58)@Ry(sx*70))
    for fb, sx, k in WFB: fb.aim(Rz(-sx*8)@Rx(48 if k == 0 else 96)@Ry(sx*35 if k == 0 else 0))
    for s,(hip,shin,foot,toes) in LEGS.items():
        hip.aim(Rz(s*4)@Rx(-12)); shin.aim(Rx(-4)); foot.aim(Rx(4))
        for t, k in zip(toes, (-38,-46,-38)): t.rot[0] = k
        toes[3].rot[0] = 46
    def off(b, L):
        o = anchor_world(b); return [o]+[np.array([o[0]+x, o[1]+y, o[2]+z*tz]) for x,y,z in L]
    pose_strand(tailC, off(tailC[0], [(0,1,8),(1,5,16),(1,6,24),(0,2,32),(-2,1,40),(-3,8,48),(-1,14,56),(2,15,64)]), lambda t,d: (.3*math.sin(t*7),1,0))
    for s in (1,-1):
        pose_strand(tailL[s], off(tailL[s][0], [(s*3,-3,7),(s*7,-2,14),(s*11,4,21),(s*14,5,28),(s*17,-1,35),(s*20,-6,42),(s*24,-3,50),(s*27,4,58),(s*29,7,66)]), lambda t,d,s=s: (s*.35*math.cos(t*6),1,0))
        pose_strand(tailS[s], off(tailS[s][0], [(s*4,3,6),(s*8,2,13),(s*11,6,19),(s*14,11,25),(s*18,12,32)]), lambda t,d,s=s: (s*.4,1,.1))
    pose_strand(CH[1], off(CH[1][0], [(3,-5,8),(4,-9,20),(-2,-9,33),(-11,-6,44),(-22,-2,50),(-32,1,46),(-36,4,34),(-31,6,22),(-24,7,14)]), lambda t,d: (0,1,.2))
    pose_strand(CH[-1], off(CH[-1][0], [(-5,0,10),(-7,1,24),(-2,3,40),(8,5,52),(20,6,58),(32,5,52),(36,3,38),(31,1,26),(24,0,18)]), lambda t,d: (0,1,.2))

def pose_sol():
    """pose au sol : corps penche, ailes a demi repliees, queue et chaines qui trainent derriere"""
    reset(); body.rot = [-40,0,0]
    neck1.aim(Rx(-34)); neck2.aim(Rx(-10)); head.aim(Rx(-2)); beak.rot = [-3,0,0]; jaw.rot = [0,0,0]
    dih = [44, 20, -6]; swe = [26, -34, -74]
    wings([Rz(dih[k])@Rx(-66)@Rz(swe[k]) for k in range(3)])
    for fb, sx in FBONES: fb.aim(Rz(-sx*12)@Rx(38)@Ry(sx*60))
    for fb, sx, k in WFB: fb.aim(Rz(-sx*8)@Rx(20 if k == 0 else 80)@Ry(sx*35 if k == 0 else 0))
    for s,(hip,shin,foot,toes) in LEGS.items():
        hip.aim(Rz(s*4)@Rx(22)); shin.aim(Rx(-14)); foot.aim(Rx(0))
        for t in toes[:3]: t.rot[0] = -8
        toes[3].rot[0] = 12
    G = bounds(only="pied")[0][1] + .6
    def off(b, L, lift=0):
        o = anchor_world(b); return [o]+[np.array([o[0]+x, G+y+lift, o[2]+z]) for x,y,z in L]
    pose_strand(tailC, off(tailC[0], [(0,9,6),(1,3,13),(1,.6,21),(-1,.6,29),(-3,.6,37),(-2,2,45),(0,6,52)]), lambda t,d: (0,1,0))
    for s in (1,-1):
        pose_strand(tailL[s], off(tailL[s][0], [(s*3,9,6),(s*8,3,12),(s*13,.6,19),(s*17,.6,26),(s*18,.6,34),(s*15,.8,41),(s*16,3,48),(s*20,6,54)]), lambda t,d: (0,1,0))
        pose_strand(tailS[s], off(tailS[s][0], [(s*4,14,4),(s*8,13,9),(s*11,15,14),(s*13,19,19),(s*17,21,23)]), lambda t,d,s=s: (s*.4,1,.1))
        pose_strand(CH[s], off(CH[s][0], [(s*4,8,2),(s*8,2,6),(s*12,1.2,13),(s*16,1.2,21),(s*15,1.2,30),(s*8,1.6,37),(s*(-2 if s > 0 else 2),1.6,42),(s*(-10 if s > 0 else 6),1.2,48),(s*(-14 if s > 0 else 14),1.2,56)]), lambda t,d: (.2,1,.2))
def bounds(flames=False, only=None):
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    def walk(b, R, t, inn):
        inn = inn or only is None or b.name.startswith(only)
        L = Rz(b.rot[2])@Ry(b.rot[1])@Rx(b.rot[0]); R2 = R@L; t2 = R@(b.pivot-L@b.pivot)+t
        for c in b.items:
            if isinstance(c, Bone): walk(c, R2, t2, inn); continue
            if not inn or (c["name"].startswith(("flam", "halo")) and not flames): continue
            Q = Rz(c["rot"][2])@Ry(c["rot"][1])@Rx(c["rot"][0]); o = np.array(c["origin"], float)
            for i in range(8):
                p = np.array([(c["to"] if i>>k & 1 else c["fr"])[k] for k in range(3)]); p = R2@(Q@(p-o)+o)+t2
                np.minimum(lo, p, out=lo); np.maximum(hi, p, out=hi)
    walk(root, np.eye(3), np.zeros(3), False); return lo, hi
SPAN, LONG, HIGH = 96.0, 56.0, 32.0
def fit():
    """regle l'ondulation de la queue et l'angle des ailes pour tomber sur 6 x 3,5 x 2 blocs"""
    for _ in range(6):
        for key, ax, want, lo, hi in (("dih",1,HIGH,-.6,1.8),("tz",2,LONG,.2,1.3)):
            for _ in range(14):
                PAR[key] = (lo+hi)/2; pose_vol(); a, b = bounds(); d = b-a
                if d[ax]*SPAN/d[0] < want: lo = PAR[key]
                else: hi = PAR[key]
    pose_vol(); a, b = bounds(); d = b-a; S = SPAN/d[0]; print("reglage", PAR, "echelle", round(S,4), "blocs", (d*S/16).round(3)); return S

# ================================================================== atlas + export
def pack():
    items = [(t, f, im) for t, fs in TILES.items() for f, im in fs.items()]
    # faces identiques regroupees
    items.sort(key=lambda q: (-q[2].shape[0], -q[2].shape[1])); W = 256; x = y = rh = 0; pos = {}; seen = {}
    for t, f, im in items:
        key = (im.shape, im.tobytes())
        if key in seen: pos[(t,f)] = seen[key]; continue
        hh, w = im.shape[:2]
        if x+w+2 > W: x = 0; y += rh; rh = 0
        pos[(t,f)] = seen[key] = (x+1, y+1, w, hh); x += w+2; rh = max(rh, hh+2)
    base = y+rh; L = sorted(FLAMES, key=lambda t: (t.endswith("_halo"), t)); W = 512; band = max(q[0].shape[0] for q in FLAMES.values())+2; H = 1
    while H < base+IMAGES*band: H *= 2
    A = np.zeros((H, W, 4), np.uint8); x = 0
    for t in L:
        hh, w = FLAMES[t][0].shape[:2]; assert x+w+2 <= W
        for f, im in enumerate(FLAMES[t]): A[base+f*band+1:base+f*band+1+hh, x+1:x+1+w] = im
        pos[(t,"north")] = pos[(t,"south")] = (x+1, base+1, w, hh); x += w+2
    for t, f, im in items:
        px, py, w, hh = pos[(t,f)]; A[py-1:py+hh+1, px-1:px+w+1] = np.pad(im, ((1,1),(1,1),(0,0)), 'edge')
    return A, pos, band/H
ATLAS, POS, BAND = pack()
H, W = ATLAS.shape[:2]
def export(path, title, S):
    # pose appliquee aux os ; on remonte le modele pour qu'il tienne au-dessus du sol
    els = []; r = lambda v: [round(float(x), 4) for x in v]
    a, _ = bounds(True); off = np.array([0, -a[1]*S, 0]); q = lambda v: r(np.array(v, float)*S+off)
    def walk(b):
        ch = []
        for i in b.items:
            if isinstance(i, Bone): ch.append(walk(i)); continue
            u = uid(path+i["name"]+str(CUBES.index(i))); fc = {}
            for f in FACES:
                src = {"east":"west","west":"east"}.get(f, f) if i["mirror"] else f
                if (i["tile"], src) in POS and src in i["faces"]:
                    x, y, w, hh = POS[(i["tile"], src)]
                    fc[f] = {"uv": [x+w, y, x, y+hh] if i["mirror"] else [x, y, x+w, y+hh], "texture": 0}
                else: fc[f] = {"uv": [0,0,0,0], "texture": None}
            els.append({"name": i["name"], "box_uv": False, "rescale": False, "locked": False, "light_emission": 15 if i["name"].startswith("flam") else 0, "shade": not i["name"].startswith("flam"), "render_order": "default",
                        "allow_mirror_modeling": True, "from": q(i["fr"]), "to": q(i["to"]), "autouv": 0, "color": 0, "inflate": i["inflate"]*S,
                        "rotation": r(i["rot"]), "origin": q(i["origin"]), "faces": fc, "type": "cube", "uuid": u})
            ch.append(u)
        return {"name": b.name, "origin": q(b.pivot), "rotation": r(b.rot), "color": 0, "uuid": uid(path+"os"+b.name), "export": True, "mirror_uv": False,
                "isOpen": b.name in ("phenix","corps"), "locked": False, "visibility": True, "autouv": 0, "children": ch}
    out = walk(root); buf = io.BytesIO(); Image.fromarray(ATLAS).save(buf, "PNG")
    d = {"meta": {"format_version": "4.10", "model_format": "free", "box_uv": False}, "name": title, "model_identifier": "", "visible_box": [10,6,2],
         "variable_placeholders": "", "variable_placeholder_buttons": [], "timeline_setups": [], "unhandled_root_fields": {},
         "resolution": {"width": W, "height": H}, "elements": els, "outliner": [out],
         "textures": [{"path": "", "name": "phenix.png", "folder": "", "namespace": "", "id": "0", "width": W, "height": H, "uv_width": W, "uv_height": H,
                       "particle": False, "use_as_default": False, "layers_enabled": False, "sync_to_project": "", "render_mode": "default", "render_sides": "auto",
                       "frame_time": 1, "frame_order_type": "loop", "frame_order": "", "frame_interpolate": False, "visible": True, "internal": True, "saved": False,
                       "uuid": uid("tex"), "source": "data:image/png;base64,"+base64.b64encode(buf.getvalue()).decode()}]}
    json.dump(d, open(path, "w"))
def export_mod(folder, S):
    """le modele lu par le jeu (client/ZoanModel) : os, cubes, et une pose par situation (sol, vol, face)"""
    r = lambda v: [round(float(x), 3) for x in v]; names = [b.name for b in ALL]; cubes = []
    for b in ALL:
        for c in b.items:
            if isinstance(c, Bone): continue
            uv = []
            for f in FACES:
                src = {"east":"west","west":"east"}.get(f, f) if c["mirror"] else f
                if (c["tile"], src) not in POS or src not in c["faces"] or (f == "south" and c["to"][2]-c["fr"][2] < .01): uv.append(None); continue
                x, y, w, hh = POS[(c["tile"], src)]; uv.append([x+w, y, x, y+hh] if c["mirror"] else [x, y, x+w, y+hh])
            k = {"b": names.index(b.name), "f": r((c["fr"]-c["inflate"])*S), "t": r((c["to"]+c["inflate"])*S), "o": r(np.array(c["origin"])*S), "r": r(c["rot"]), "uv": uv}
            if c["name"].startswith("flam"): k["g"] = 1
            if c["name"].startswith("halo"): k["v"] = 1
            if c["name"].startswith(("flam", "halo")): k["a"] = zlib.crc32(c["name"].removeprefix("halo_").encode())%IMAGES
            cubes.append(k)
    out = {"w": W, "h": H, "bones": [{"n": b.name, "p": names.index(b.parent.name) if b.parent else -1, "o": r(b.pivot*S), "r": [0,0,0]} for b in ALL], "cubes": cubes, "poses": {}, "mist": 1, "lift": .45, "frames": IMAGES, "band": round(BAND, 6)}
    for n, f, only in (("sol", pose_sol, "pied"), ("vol", pose_vol, None), ("face", pose_face, "pied")):
        f(); out["poses"][n] = {"y": round(float(-bounds(only=only)[0][1]*S), 3), "r": [r(b.rot) for b in ALL]}
    json.dump(out, open(folder+"/assets/onepiecemod/zoan/phoenix.json", "w"), separators=(",", ":"))
    Image.fromarray(ATLAS).save(folder+"/assets/onepiecemod/textures/entity/zoan_phoenix.png")
if __name__ == "__main__":
    S = fit(); export("phenix_vol.bbmodel", "phenix_vol", S)
    pose_face(); a, b = bounds(); print("face, blocs", ((b-a)*S/16).round(2)); export("phenix_face.bbmodel", "phenix_face", S)
    Image.fromarray(ATLAS).save("phenix.png")
    print(len(CUBES), "cubes", len(ALL), "os", "texture", W, "x", H)
    pose_sol(); a, b = bounds(); print("sol, blocs", ((b-a)*S/16).round(2)); export("phenix_sol.bbmodel", "phenix_sol", S)
    if len(sys.argv) > 1: export_mod(sys.argv[1], S)
