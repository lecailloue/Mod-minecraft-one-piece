"""Le chantier naval : de quoi construire un petit bateau planche par planche, le peindre, l'animer, et l'ecrire au format Blockbench avec son fichier de points,
comme ceux que tools/bateaux.py sait lire. Mesures en blocs ; l'avant est -Z, tribord +X, l'origine est sous la quille.

Un bateau = des os, des cubes (chacun une matiere), des animations, des parois. Les matieres peignent chaque face pixel par pixel : 64 pixels par bloc.
"""
import base64, io, json, math, os, uuid
import numpy as np
from PIL import Image
D = 64  # pixels par bloc
FACES = ["north", "south", "east", "west", "up", "down"]
# pour chaque face : l'axe du cube que suit u, celui que suit v, et celui qu'elle regarde
AX = {"north": (0, 1, 2), "south": (0, 1, 2), "east": (2, 1, 0), "west": (2, 1, 0), "up": (0, 2, 1), "down": (0, 2, 1)}
V = lambda *p: np.array(p, float)
unit = lambda v: v/max(1e-9, np.linalg.norm(v))
def Rx(a): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def Ry(a): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def Rz(a): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def turn(r): return Rz(r[2])@Ry(r[1])@Rx(r[0])
def euler(R): return [math.degrees(math.atan2(R[2, 1], R[2, 2])), math.degrees(math.asin(max(-1, min(1, -R[2, 0])))), math.degrees(math.atan2(R[1, 0], R[0, 0]))]
MIR = np.diag([-1., 1, 1])
# les animations se decrivent ici en degres et en blocs, dans le sens des mathematiques ; Blockbench ecrit certains axes a l'envers
SIGN = {"rotation": (-1, -1, 1), "position": (-16, 16, 16), "scale": (1, 1, 1)}

# ------------------------------------------------------------------ peindre
def smooth(rng, w, h, cx, cy):
    """Un bruit doux : une valeur au hasard tous les cx, cy pixels."""
    gw, gh = int(w/cx)+3, int(h/cy)+3; g = rng.random((gh, gw)); x, y = np.arange(w)/cx+rng.random(), np.arange(h)/cy+rng.random(); x, y = np.minimum(x, gw-1.001), np.minimum(y, gh-1.001)
    ix, iy = x.astype(int), y.astype(int); fx, fy = x-ix, (y-iy)[:, None]; fx, fy = fx*fx*(3-2*fx), fy*fy*(3-2*fy)
    return (g[iy][:, ix]*(1-fx)+g[iy][:, ix+1]*fx)*(1-fy)+(g[iy+1][:, ix]*(1-fx)+g[iy+1][:, ix+1]*fx)*fy
def tint(base, k): return np.clip(np.asarray(base, float)[None, None]*k[..., None], 0, 255)
def edges(k, top=.1, low=.2, side=.12):
    """Le bord du haut prend la lumiere, celui du bas et les bouts sont sombres."""
    h, w = k.shape
    if h > 5: k[0] *= 1+top; k[-1] *= 1-low; k[-2] *= 1-low*.4
    if w > 5: k[:, 0] *= 1-side; k[:, -1] *= 1-side
    return k
def wood(base, grain=1., knots=.25, nails=False, worn=0., line=.2):
    """Du bois : le fil suit la longueur ; parfois un noeud, des clous aux bouts, de la peinture usee."""
    def paint(f, w, h, rng, dim):
        u, v, n = AX[f]; long = int(np.argmax(dim))
        if long == n and dim[n] > 1.4*max(dim[u], dim[v]):  # le bout de la planche : des cernes
            y, x = np.mgrid[0:h, 0:w]; r = np.hypot((x-w*(.3+.4*rng.random())), (y-h*(.4+.6*rng.random())))
            return tint(base, edges(.78+.1*np.sin(r*1.15+smooth(rng, w, h, 9, 9)*4), .05, .15, .1))
        flip = long == v and dim[v] > dim[u]*1.05
        a, b = (h, w) if flip else (w, h); k = np.full((b, a), .93+.14*rng.random())
        k += grain*(.16*(smooth(rng, a, b, 70, 5)-.5)+.17*(smooth(rng, a, b, 46, 2)-.5)+.08*(smooth(rng, a, b, 16, 1.2)-.5))
        veins = smooth(rng, a, b, 120, 2.6); k -= grain*.17*np.clip((veins-.72)*7, 0, 1)
        if rng.random() < knots and a > 40 and b > 13:
            cx, cy = rng.integers(14, a-14), rng.integers(5, b-5); y, x = np.mgrid[0:b, 0:a]; r = np.hypot((x-cx)/2.1, y-cy); k -= grain*(.34*np.exp(-(r/2.3)**2)+.12*np.exp(-((r-4)/1.2)**2))
        if worn: k += worn*np.clip((smooth(rng, a, b, 26, 7)-.62)*5, 0, 1)
        k = edges(k, .1, line, .14)
        if nails and a > 26 and b > 9:
            for x in (4, a-6):
                for y in ((b//2-1,) if b < 20 else (b//4, b-b//4-2)): k[y:y+2, x:x+2] *= .42; k[y-1, x:x+2] *= 1.12
        return tint(base, k.T if flip else k)
    return paint
def plain(base, noise=.05, rim=(.1, .16, .1), cell=7):
    """Une matiere unie : metal, peinture, pierre."""
    def paint(f, w, h, rng, dim):
        k = 1+noise*2*(smooth(rng, w, h, cell, cell)-.5)+noise*(rng.random((h, w))-.5); return tint(base, edges(k, *rim))
    return paint
def metal(base, rivets=0):
    def paint(f, w, h, rng, dim):
        k = 1.02+.12*(smooth(rng, w, h, 30, 4)-.5)+.05*(rng.random((h, w))-.5)+.1*np.cos(np.linspace(-.6, 2.4, h))[:, None]; k = edges(k, .22, .28, .16)
        if rivets and min(w, h) > 7:
            step = 12; long = w >= h
            for i in range(step//2, max(w, h)-3, step):
                y, x = (h//2-1, i) if long else (i, w//2-1); k[y:y+3, x:x+3] *= 1.22; k[y+2, x:x+3] *= .62; k[y:y+3, x+2] *= .8
        return tint(base, k)
    return paint
def rope(base=(214, 184, 122)):
    """Un cordage : des torons qui tournent."""
    def paint(f, w, h, rng, dim):
        u, v, n = AX[f]; y, x = np.mgrid[0:h, 0:w]; flip = dim[v] > dim[u]; a, b = (y, x) if flip else (x, y); s = (a+b*1.1) % 9
        return tint(base, (.8+.3*np.sin(s/9*math.pi)-.22*(s < 1.4))*(1+.07*(rng.random((h, w))-.5)))
    return paint
def cloth(base, seams=0):
    def paint(f, w, h, rng, dim): return tint(base, weave(w, h, rng, seams))
    return paint
def weave(w, h, rng, seams=0):
    y, x = np.mgrid[0:h, 0:w]; k = 1+.028*np.where((x+y) % 2 == 0, 1, -1)+.07*(smooth(rng, w, h, 40, 24)-.5)+.05*(smooth(rng, w, h, 3, 34)-.5)+.03*(rng.random((h, w))-.5)
    if seams: k[:, ::seams] *= .87; k[:, 1::seams] *= 1.04
    return k
def straw(base=(214, 178, 92), cell=(2, 26)):
    def paint(f, w, h, rng, dim):
        u, v, n = AX[f]; flip = dim[v] > dim[u]; a, b = (h, w) if flip else (w, h); k = .78+.46*smooth(rng, a, b, cell[1], cell[0])+.12*(rng.random((b, a))-.5); return tint(base, k.T if flip else k)
    return paint
def image(pic, u0, v0, u1, v1, flip=False):
    """Un morceau d'une image (une voile, un pavillon) : positions de 0 a 1."""
    H, W = pic.shape[:2]
    def paint(f, w, h, rng, dim):
        x = np.clip(((np.arange(w)+.5)/w*(u1-u0)+u0)*W, 0, W-1).astype(int); y = np.clip(((np.arange(h)+.5)/h*(v1-v0)+v0)*H, 0, H-1).astype(int); out = pic[y][:, x]
        return out[:, ::-1] if flip else out
    return paint
def glass(warm=(255, 214, 120)):
    """Le verre d'une lanterne : il brille, la flamme au milieu."""
    def paint(f, w, h, rng, dim):
        y, x = np.mgrid[0:h, 0:w]; r = np.hypot((x-w/2+.5)/w, (y-h*.6)/h); k = np.clip(1.12-1.0*r, .55, 1.15); c = tint(warm, k); c[..., 2] += 70*np.exp(-(r/.2)**2); return np.clip(c, 0, 255)
    paint.glow = True; return paint
def stamp(pic, rows, colors, x0, y0, px=1):
    """Un dessin en lettres (un point = rien) pose sur une image ; px : le cote de ses pixels."""
    for j, row in enumerate(rows):
        for i, c in enumerate(row):
            if c in colors:
                y, x = y0+j*px, x0+i*px
                if 0 <= y and y+px <= pic.shape[0] and 0 <= x and x+px <= pic.shape[1]: k = pic[y:y+px, x:x+px, :3].astype(float).mean(-1, keepdims=True)/232; pic[y:y+px, x:x+px, :3] = np.clip(np.array(colors[c], float)*np.clip(k, .85, 1.1), 0, 255)

# ------------------------------------------------------------------ construire
class Boat:
    def __init__(s, name, draft, deck):
        s.name, s.draft, s.deck = name, draft, deck; s.bones, s.cubes, s.anims, s.solids = [], [], [], []; s.chests, s.beds, s.ladders, s.gears, s.doors = [], [], [], [], []; s.helm = s.gang = None; s.fixed = {"coque", "bordes", "pont"}; s.rng = np.random.default_rng(sum(map(ord, name)))
        s.bone(name, None, (0, 0, 0)); s.bone("coque", name, (0, draft, 0)); s.bone("bordes", "coque", (0, draft, 0)); s.bone("pont", "coque", (0, deck, 0))
    def bone(s, name, parent, pivot, rot=(0, 0, 0)): s.bones.append(dict(name=name, parent=parent, pivot=V(*pivot), rot=list(rot))); return name
    # un cube : ses mesures, son centre, son orientation (colonnes : ses axes) ; "skip" : des faces qu'on ne voit jamais
    def put(s, bone, name, dim, at, R=None, mat=None, skip=(), mirror=None):
        c = dict(bone=bone, name=name, dim=np.asarray(dim, float), at=np.asarray(at, float), R=np.eye(3) if R is None else R, mat=mat, skip=set(skip), mirror=mirror, tile=None); s.cubes.append(c); return c
    def box(s, bone, name, x0, y0, z0, x1, y1, z1, mat, rot=None, pin=None, skip=(), solid=False):
        """Une boite droite, ou tournee de "rot" autour de "pin" (son milieu sinon)."""
        at = V((x0+x1)/2, (y0+y1)/2, (z0+z1)/2); R = None
        if rot is not None: R = turn(rot); at = at if pin is None else R@(at-V(*pin))+V(*pin)
        if solid: s.wall(x0, y0, z0, x1, y1, z1)
        return s.put(bone, name, (abs(x1-x0), abs(y1-y0), abs(z1-z0)), at, R, mat, skip)
    def beam(s, bone, name, p, q, w, h, mat, up=(0, 1, 0), more=0., skip=()):
        """Une poutre d'un point a un autre : largeur, epaisseur ; "more" l'allonge un peu a chaque bout."""
        p, q = V(*p), V(*q); ez = unit(q-p); ex = np.cross(V(*up), ez); ex = unit(ex) if np.linalg.norm(ex) > 1e-6 else V(1, 0, 0); return s.put(bone, name, (w, h, np.linalg.norm(q-p)+2*more), (p+q)/2, np.stack([ex, np.cross(ez, ex), ez], 1), mat, skip)
    def panel(s, bone, name, a, b, c, d, thick, mat, over=0., high=0., skip=(), inside=True):
        """Une planche tendue entre quatre points (a, b : le bord du bas ; d, c : celui du haut) ; sa face +X locale est a l'exterieur, sur la surface."""
        a, b, c, d = map(np.asarray, (a, b, c, d)); ez = (b-a+c-d)/2; ey = (d-a+c-b)/2; L, H = np.linalg.norm(ez), np.linalg.norm(ey); ez = ez/L; ex = unit(np.cross(ey, ez)); ey = np.cross(ez, ex); at = (a+b+c+d)/4-ex*thick/2*(1 if inside else -1)
        return s.put(bone, name, (thick, H+high, L+over), at, np.stack([ex, ey, ez], 1), mat, skip)
    def twin(s, c, name=None, bone=None):
        """Le meme de l'autre bord, avec la meme peinture."""
        m = dict(c); m.update(name=name or c["name"]+"_b", bone=bone or c["bone"], at=MIR@c["at"], R=MIR@c["R"]@MIR, mirror=c, skip={{"east": "west", "west": "east"}.get(f, f) for f in c["skip"]}); s.cubes.append(m); return m
    def both(s, start, bones={}):
        """Tout ce qui a ete pose depuis "start", de l'autre bord aussi."""
        for c in s.cubes[start:]: s.twin(c, bone=bones.get(c["bone"]))
    def wall(s, x0, y0, z0, x1, y1, z1): s.solids.append([round(float(v), 4) for v in (min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1))])
    def anim(s, name, length, loop, tracks): s.anims.append((name, length, loop, tracks))

    # ------------------------------------------------------------------ le petit materiel
    def pole(s, bone, name, p, q, d, mat, d2=None, rows=3):
        """Un rond de bois : trois poutres en croix ; il s'affine si "d2" est donne."""
        d2 = d if d2 is None else d2; p, q = V(*p), V(*q); k = 1 if abs(d-d2) < .01 else rows
        for i in range(k):
            a, b = p+(q-p)*i/k, p+(q-p)*(i+1)/k; w = d+(d2-d)*(i+.5)/k
            for j, (x, y) in enumerate(((1, .5), (.82, .82), (.5, 1))): s.beam(bone, f"{name}_{i}", a, b, w*x, w*y, mat, up=(0, 1, 0) if abs(unit(q-p)[1]) < .9 else (0, 0, 1), more=.004*j)
    def disc(s, bone, name, at, r, tall, mat, n=12, axis=1):
        """Une galette ronde (en fait a "n" pans) posee a plat ; "axis" : 1 si son axe est vertical, 0 s'il va d'un bord a l'autre."""
        side = 2*r*math.tan(math.pi/n)
        for k in range(n//2): R = Ry(k*360/n) if axis == 1 else Rx(k*360/n)@Rz(90); h = tall+.006*k; s.put(bone, name, (2*r, h, side), V(*at)+(V(0, tall/2, 0) if axis == 1 else 0), R, mat)
    def drum(s, bone, name, at, r, tall, mat, n=12, thick=.1, r2=None):
        """Un tonneau creux : des pans debout autour d'un axe vertical ; "r2" : son rayon en haut."""
        r2 = r if r2 is None else r2; x, y, z = at
        for k in range(n):
            p = lambda q, h, a: V(x+q/math.cos(math.pi/n)*math.sin(a), h, z+q/math.cos(math.pi/n)*math.cos(a)); a, b = 2*math.pi*(k-.5)/n, 2*math.pi*(k+.5)/n
            s.panel(bone, name, p(r, y, b), p(r, y, a), p(r2, y+tall, a), p(r2, y+tall, b), thick, mat, over=.02)
    def ring(s, bone, name, at, r, d, mats, axis="x", n=12, a0=0., a1=360.):
        """Un anneau (bouee, cerclage, anse) dans le plan qui regarde X, Y ou Z."""
        at = V(*at); p = lambda a: at+r*{"x": V(0, math.sin(a), math.cos(a)), "y": V(math.cos(a), 0, math.sin(a)), "z": V(math.cos(a), math.sin(a), 0)}[axis]; up = {"x": (1, 0, 0), "y": (0, 1, 0), "z": (0, 0, 1)}[axis]; w = lambda i: math.radians(a0+(a1-a0)*i/n)
        for i in range(n): s.beam(bone, name, p(w(i)), p(w(i+1)), d, d, mats[i % len(mats)], up=up, more=d*.12)
    def ball(s, bone, name, at, r, mat, flat=(1, 1, 1)):
        """Une boule de cubes ; rend le cube qui touche l'avant (-Z)."""
        for x, y, z in ((1, .5, .5), (.5, 1, .5), (.86, .86, .5), (.86, .5, .86), (.5, .86, .86), (.74, .74, .74)): s.put(bone, name, (2*r*x*flat[0], 2*r*y*flat[1], 2*r*z*flat[2]), at, None, mat)
        return s.put(bone, name, (r*flat[0], r*flat[1], 2*r*flat[2]), at, None, mat)
    def hoop(s, bone, name, at, axis, d, wide, mat):
        """Un cercle de fer ou de corde autour d'un rond de bois."""
        e = V(*axis)*wide/2; at = V(*at)
        for x, y in ((1.12, .56), (.93, .93), (.56, 1.12)): s.beam(bone, name, at-e, at+e, d*x, d*y, mat, up=(0, 1, 0) if abs(axis[1]) < .9 else (0, 0, 1))
    def barrel(s, bone, name, at, d, tall, mat, iron, axis=(0, 1, 0), lid=None):
        at, e = V(*at), V(*axis); up = (0, 0, 1) if abs(e[1]) > .9 else (0, 1, 0)
        for x, y in ((1, .5), (.84, .84), (.5, 1)):
            s.beam(bone, name+"_v", at-e*tall*.32, at+e*tall*.32, d*x, d*y, mat, up); s.beam(bone, name+"_c", at-e*tall*.5, at+e*tall*.5, d*x*.9, d*y*.9, mat, up)
        for k in (-.4, -.22, .22, .4): s.hoop(bone, name+"_cercle", at+e*tall*k, axis, d*(.93 if abs(k) > .3 else 1.0)*.95, tall*.07, iron)
    def lantern(s, bone, name, x, y, z, iron, light, size=1., hook=True):
        """(x, y, z) : le milieu de son socle."""
        a = lambda r0, y0, r1, y1, m, n, **k: s.box(bone, f"{name}_{n}", x-r0*size, y+y0*size, z-r1*size, x+r0*size, y+y1*size, z+r1*size, m, **k)
        a(.14, 0, .14, .05, iron, "socle"); a(.095, .05, .095, .27, light, "verre"); a(.15, .27, .15, .32, iron, "toit"); a(.09, .32, .09, .38, iron, "chapeau")
        for i, (dx, dz) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))): s.box(bone, f"{name}_coin{i}", x+(dx*.115-.02)*size, y+.04*size, z+(dz*.115-.02)*size, x+(dx*.115+.02)*size, y+.28*size, z+(dz*.115+.02)*size, iron)
        if hook: a(.02, .38, .02, .5, iron, "anneau")
    def chest(s, x, y, z, facing, mat, iron, gold, bone="pont", size=(.94, .6, .7)):
        """Un coffre qui s'ouvre. "facing" : le cote de sa serrure, en degres (0 : vers l'avant -Z, 90 : vers babord, 180 : vers l'arriere, -90 : vers tribord)."""
        i = len(s.chests)+1; w, h, d = size; R = Ry(facing); at = lambda p: R@V(*p)+V(x, y, z); lid = s.bone(f"couvercle_{i}", bone, at((0, h*.62, d/2-.03)), (0, 0, 0)); high = h*.38
        put = lambda b, n, x0, y0, z0, x1, y1, z1, m: s.put(b, f"coffre_{i}_{n}", (x1-x0, y1-y0, z1-z0), at(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)), R, m)
        put(bone, "caisse", -w/2, 0, -d/2, w/2, h*.62, d/2, mat); put(lid, "dessus", -w/2, h*.62, -d/2, w/2, h*.62+high*.7, d/2, mat); put(lid, "bombe", -w/2+.03, h*.62+high*.7, -d/2+.09, w/2-.03, h*.62+high, d/2-.09, mat)
        for k in (-1, 1):
            u = k*w*.36; put(bone, "fer", u-.045, -.004, -d/2-.018, u+.045, h*.62, d/2+.018, iron); put(lid, "fer", u-.045, h*.62, -d/2-.018, u+.045, h*.62+high*.72, d/2+.018, iron); put(lid, "fer", u-.045, h*.62+high*.7, -d/2+.07, u+.045, h*.62+high+.02, d/2-.07, iron)
        put(lid, "serrure", -.07, h*.5, -d/2-.05, .07, h*.76, -d/2, gold)
        k = V(w/2+.01, h, d/2+.01); q = np.array([at((sx*k[0], sy*k[1], sz*k[2])) for sx in (-1, 1) for sy in (0, 1) for sz in (-1, 1)]); lo, hi = q.min(0), q.max(0); zone = [round(float(v), 4) for v in (*lo, *hi)]
        s.wall(lo[0], lo[1], lo[2], hi[0], hi[1]-.02, hi[2]); s.chests.append(dict(nom=f"coffre {i}", os=lid, zone_clic=zone))
        ax = R@V(1, 0, 0); a = 78; rot = lambda t: [t*a*float(ax[0]), 0, t*a*float(ax[2])]  # les coffres sont droits : leur charniere suit X ou Z
        s.anim(f"chest_{i}_open", .5, False, {lid: {"rotation": [(0, rot(0)), (.3, rot(.86)), (.42, rot(1.04)), (.5, rot(1))]}}); s.anim(f"chest_{i}_close", .45, False, {lid: {"rotation": [(0, rot(1)), (.3, rot(.2)), (.45, rot(0))]}})
    def bed(s, x, y, z, frame, sheet, blanket, long=1.9, wide=.86, low=.26, bone="pont", head=1, wake=None):
        """Une couchette le long de Z ; (x, y, z) : le milieu de son pied au sol ; "head" : le cote de l'oreiller (1 : vers l'arriere)."""
        w, l = wide/2, long/2; b = lambda n, *q: s.box(bone, "couchette_"+n, *q)
        b("cadre", x-w, y+low*.35, z-l, x+w, y+low, z+l, frame); b("matelas", x-w+.05, y+low, z-l+.05, x+w-.05, y+low+.15, z+l-.05, sheet); a, c = (z-l+.04, z+l-.62) if head > 0 else (z-l+.62, z+l-.04); b("couverture", x-w+.03, y+low+.02, a, x+w-.03, y+low+.18, c, blanket)
        rev = c if head > 0 else a; b("revers", x-w+.03, y+low+.03, rev-.09, x+w-.03, y+low+.2, rev+.09, sheet); p = z+head*(l-.3); b("oreiller", x-w+.12, y+low+.13, p-.18, x+w-.12, y+low+.26, p+.18, sheet)
        for e in (-1, 1): b("tete", x-w-.02, y, z+e*l-.05, x+w+.02, y+low+(.3 if e == head else .1), z+e*l+.05, frame)
        top = y+low+.18; s.wall(x-w, y, z-l, x+w, top-.02, z+l); s.beds.append(dict(nom=f"couchette {len(s.beds)+1}", zone_clic=[round(float(v), 4) for v in (x-w, y, z-l, x+w, top+.1, z+l)], tete=[x, top, z+head*(l-.35)], pieds=[x, top, z-head*(l-.35)], reveil=list(wake)))
    def wheel(s, x, y, z, r, mat, gold, foot, bone="pont", tilt=0):
        """La roue du gouvernail, face a l'arriere : elle tourne autour de Z."""
        s.bone("barre", bone, (x, y, z)); n = 8
        for i in range(n):
            a, b = 2*math.pi*i/n, 2*math.pi*(i+1)/n; p = lambda t, q: (x+q*math.cos(t), y+q*math.sin(t), z); s.beam("barre", f"jante_{i}", p(a, r*.74), p(b, r*.74), .075, .085, mat, up=(0, 0, 1), more=.02); s.beam("barre", f"rayon_{i}", p(a, r*.1), p(a, r*.98), .05, .05, mat, up=(0, 0, 1)); s.beam("barre", f"poignee_{i}", p(a, r*.82), p(a, r*1.12), .07, .07, mat, up=(0, 0, 1))
        for q in (.17, .12): s.box("barre", "moyeu", x-q, y-q, z-.23+q, x+q, y+q, z+.23-q, gold, rot=(0, 0, 45 if q < .15 else 0))
        s.box("barre", "axe", x-.05, y-.05, z-.22, x+.05, y+.05, z, gold); s.box(bone, "pied_barre", x-.13, foot, z-.36, x+.13, y+.12, z-.12, mat, solid=True); s.box(bone, "pied_barre_socle", x-.2, foot, z-.42, x+.2, foot+.1, z-.06, mat)
    def ladder(s, x, z, side, top, low, mat, wide=.62, over=.0, name="échelle de bord"):
        """Une echelle le long du bord, en dehors ("side" : 1 a tribord) ; x : le dehors de la coque ; "top" : ce sur quoi on prend pied en haut."""
        a, b = (x, x+side*.09)
        for e in (-1, 1): s.box("pont", "echelle_montant", a, low, z+e*wide/2-.045, b, top+over, z+e*wide/2+.045, mat)
        for k in range(int((top-low)/.3)+1): y = low+.12+k*.3; s.box("pont", "echelle_barreau", a+side*.01, y, z-wide/2, b+side*.03, y+.07, z+wide/2, mat)
        s.ladders.append(dict(nom=name, boite=[round(float(v), 4) for v in (min(a, b), low, z-wide/2, max(a, b), top+.05, z+wide/2)]))
    def flag(s, bone, name, at, pic, long, tall, parts=4, side=1):
        """Un pavillon qui flotte vers l'arriere, en plusieurs morceaux articules."""
        p = V(*at); par = bone
        for i in range(parts):
            b = s.bone(f"{name}_{i+1}", par, p+V(0, 0, long*i/parts)); par = b; z0, z1 = p[2]+long*i/parts, p[2]+long*(i+1)/parts; c = s.put(b, name, (.03, tall, long/parts+.004), (p[0], p[1]-tall/2, (z0+z1)/2), None, None)
            c["paint"] = {"west": image(pic, i/parts, 0, (i+1)/parts, 1), "east": image(pic, 1-(i+1)/parts, 0, 1-i/parts, 1)}; c["mat"] = cloth(tuple(pic[2, 2, :3]))
        for kind, length, turnby, more in (("float", 8, 9, 2), ("sail", 6, 15, 3)):
            for i in range(parts): s.waves(kind, f"{name}_{i+1}", "rotation", length, more, lambda t, i=i: [0, turnby*(1+.3*i)*math.sin(2*math.pi*t-i*.9), 0])
    LOOPS = None
    def waves(s, kind, bone, channel, length, turns, fn, n=17):
        """Une piste en boucle : "fn(t)", ou t va de 0 a "turns" tours sur la duree."""
        if s.LOOPS is None: s.LOOPS = {}
        L = s.LOOPS.setdefault(kind, [length, {}]); n = max(n, turns*12+1); L[1].setdefault(bone, {})[channel] = [(L[0]*i/(n-1), fn(turns*i/(n-1))) for i in range(n)]

    # ------------------------------------------------------------------ la coque, tendue sur ses couples
    def hull(s, side, zs, ts, mats, thick=.13, lap=.05, clink=.0, bone="bordes", skip=("west",), trim=.0):
        """"side(z, t)" : le point de la surface a tribord, t de 0 (en bas) a 1 (au plat-bord) ; une planche par case ; "mats[i]" : la matiere de chaque rang."""
        start = len(s.cubes)
        for i in range(len(ts)-1):
            for j in range(len(zs)-1):
                q = [side(zs[j], ts[i]), side(zs[j+1], ts[i]), side(zs[j+1], ts[i+1]), side(zs[j], ts[i+1])]
                if clink: n = unit(np.cross(q[3]-q[0], q[1]-q[0])); q[2], q[3] = q[2]-n*clink, q[3]-n*clink  # a clin : le haut de chaque planche passe sous la suivante
                m = mats[i] if not isinstance(mats[i], list) else mats[i][j % len(mats[i])]; s.panel(bone, f"virure_{i+1}_{j+1}", *q, thick, m, over=.05, high=lap, skip=skip)
        s.both(start)
    def rail(s, side, zs, t, w, h, mat, name="liston", lift=0., out=0., bone="bordes", closed=False):
        start = len(s.cubes)
        for a, b in zip(zs[:-1], zs[1:]): p, q = side(a, t)+V(out, lift, 0), side(b, t)+V(out, lift, 0); s.beam(bone, name, p, q, w, h, mat, more=.02)
        s.both(start)
    def deckplanks(s, half, y, z0, z1, wide, mats, thick=.1, bone="pont", name="planche", gap=.0, cuts=None, limit=9, under=False):
        """Un plancher : des planches en long, arretees par la coque ("half(z)" : la demi-largeur libre)."""
        n = int(math.ceil(max(half(z) for z in np.linspace(z0, z1, 40))/wide)); zz = np.linspace(z0, z1, int((z1-z0)/.05)+1); start = 0
        for k in range(-n, n):
            x0, x1 = k*wide, (k+1)*wide; far = max(abs(x0), abs(x1)); ok = [z for z in zz if half(z) >= far-.04]
            if not ok or min(abs(x0), abs(x1)) > limit: continue
            a, b = ok[0], ok[-1]; cut = [a]+[c for c in sorted((cuts or [])[k % len(cuts)] if cuts else []) if a+.3 < c < b-.3]+[b]
            for c, d in zip(cut[:-1], cut[1:]): s.box(bone, name, x0+gap/2, y-thick, c+gap/2, x1-gap/2, y, d-gap/2, mats[int(s.rng.integers(len(mats)))], skip=() if under else ("down",))
    def sides(s, inner, outer, y0, y1, z0, z1, step=.5, both=True):
        """Les parois le long du bord : de la face interieure a la face exterieure de la coque, par tranches."""
        z = z0
        while z < z1-1e-6:
            e = min(z1, z+step); a, b = min(inner(z), inner(e)), max(outer(z), outer(e))
            for k in (1, -1) if both else (1,): s.wall(k*a, y0, z, k*b, y1, e)
            z = e
    def sail(s, bone, name, surf, nu, nv, pic, thick=.045, edge=(232, 218, 190), read=False):
        """Une voile : "surf(u, v)" en donne les points (u d'un bord a l'autre, v de haut en bas), "pic" le dessin ; "read" : peinte des deux cotes, pour qu'on la lise de partout."""
        back = np.dstack([pic[:, ::-1, :3], pic[..., 3]]) if read else pic
        for i in range(nu):
            for j in range(nv):
                u0, u1, v0, v1 = i/nu, (i+1)/nu, j/nv, (j+1)/nv; a, b, c, d = surf(u0, v1), surf(u1, v1), surf(u1, v0), surf(u0, v0)
                if np.linalg.norm(b-a+c-d) < .05 or np.linalg.norm(d-a+c-b) < .05: continue
                p = s.panel(bone, name, a, b, c, d, thick+.004*((i+j) % 2), cloth(edge), over=.045, high=.045, inside=False)
                # local : Z suit u, Y monte ; la face +X voit u vers -Z, la face -X le voit vers +Z
                p["paint"] = {"east": image(back, u0, v0, u1, v1, True), "west": image(pic, u0, v0, u1, v1)}

    # ------------------------------------------------------------------ peindre, ranger, ecrire
    def hidden(s):
        """Les faces enfermees dans un autre cube ne se voient jamais."""
        C = s.cubes; at, R, half = np.array([c["at"] for c in C]), np.array([c["R"] for c in C]), np.array([c["dim"]/2 for c in C]); n = 0; moving = {b["name"] for b in s.bones} - s.fixed; still = np.array([c["bone"] not in moving for c in C])
        for i, c in enumerate(C):
            near = np.nonzero(np.linalg.norm(at-at[i], axis=1) < np.linalg.norm(half, axis=1)+np.linalg.norm(half[i])+.05)[0]; near = near[(near != i) & (still[near] if still[i] else np.array([C[k]["bone"] == c["bone"] for k in near], bool))]
            for f in FACES:
                if f in c["skip"] or not len(near): continue
                u, v, ax = AX[f]; sg = 1 if f in ("south", "east", "up") else -1; g = np.array([[a, b] for a in np.linspace(-.94, .94, 7) for b in np.linspace(-.94, .94, 7)]); p = np.zeros((len(g), 3)); p[:, u], p[:, v], p[:, ax] = g[:, 0]*half[i][u], g[:, 1]*half[i][v], sg*(half[i][ax]+.004); p = p@R[i].T+at[i]
                q = np.einsum("nij,nkj->nki", R[near].transpose(0, 2, 1), p[None]-at[near][:, None]); inn = (np.abs(q) < half[near][:, None]+.002).all(-1).any(0)
                if inn.all(): c["skip"].add(f); n += 1
        return n
    def apart(s, gap=.006):
        """Deux faces posees au meme endroit clignotent l'une a travers l'autre : la seconde sort de six millimetres (tools/clignote.py ne voit que les faces droites)."""
        moving = {b["name"] for b in s.bones} - s.fixed; moved = 0
        for _ in range(6):
            L = [(i, f) for i, c in enumerate(s.cubes) for f in FACES if f not in c["skip"] and min(c["dim"][AX[f][0]], c["dim"][AX[f][1]]) > .03]; one = lambda g: np.array([g(s.cubes[i], f) for i, f in L]); sg = lambda f: 1 if f in ("south", "east", "up") else -1
            N = one(lambda c, f: c["R"][:, AX[f][2]]*sg(f)); C = one(lambda c, f: c["at"]+c["R"][:, AX[f][2]]*sg(f)*c["dim"][AX[f][2]]/2); U, W = one(lambda c, f: c["R"][:, AX[f][0]]), one(lambda c, f: c["R"][:, AX[f][1]]); hu, hw = one(lambda c, f: c["dim"][AX[f][0]]/2), one(lambda c, f: c["dim"][AX[f][1]]/2)
            B = [s.cubes[i]["bone"] if s.cubes[i]["bone"] in moving else "" for i, f in L]; B = np.unique(B, return_inverse=True)[1]; far = np.hypot(hu, hw); own = np.array([i for i, f in L]); near = np.triu(np.abs(N@N.T) > .9995, 1) & (N@N.T > 0) & (B[:, None] == B[None]) & (own[:, None] != own[None]); hit = set()
            for a, b in zip(*np.nonzero(near)):
                d = C[b]-C[a]
                if abs(d@N[a]) > .02+far[b]*.03 or np.linalg.norm(d) > far[a]+far[b]: continue
                k = np.linspace(-.92, .92, 9); p = C[b]+(U[b]*hu[b])*np.repeat(k, 9)[:, None]+(W[b]*hw[b])*np.tile(k, 9)[:, None]-C[a]; inn = (np.abs(p@U[a]) < hu[a]) & (np.abs(p@W[a]) < hw[a]) & (np.abs(p@N[a]) < gap*.6)
                if inn.sum() >= 2 or inn.any() and min(hu[b], hw[b]) < .1: hit.add(b if far[b] <= far[a] or a in hit else a)
            if not hit: break
            for q in hit: i, f = L[q]; c = s.cubes[i]; ax = AX[f][2]; c["dim"] = c["dim"].copy(); c["dim"][ax] += gap; c["at"] = c["at"]+c["R"][:, ax]*sg(f)*gap/2
            moved += len(hit)
        return moved
    def write(s, out, info):
        os.makedirs(out, exist_ok=True); gone = s.hidden(); split = s.apart(); tiles, seen = [], {}
        for k, c in enumerate(s.cubes):
            c["uv"] = {}
            if c["mirror"] is not None: continue
            for f in FACES:
                if f in c["skip"] and not any(m["mirror"] is c and {"east": "west", "west": "east"}.get(f, f) not in m["skip"] for m in s.cubes[k:]): continue
                u, v, n = AX[f]; w, h = max(1, round(c["dim"][u]*D)), max(1, round(c["dim"][v]*D)); mat = c.get("paint", {}).get(f, c["mat"]); rng = np.random.default_rng([k, FACES.index(f), 5]); a = mat(f, w, h, rng, c["dim"]); a = np.asarray(a)
                if a.shape[-1] == 3: a = np.dstack([a, np.full(a.shape[:2], 255.)])
                a = np.clip(a, 0, 255).astype(np.uint8); key = (a.shape, a.tobytes(), bool(getattr(mat, "glow", 0)))
                if key not in seen: seen[key] = len(tiles); tiles.append([a, bool(getattr(mat, "glow", 0)), None])
                c["uv"][f] = seen[key]
        area = sum((t[0].shape[0]+1)*(t[0].shape[1]+1) for t in tiles); W = 1024 if area < 1.6e6 else 2048; x = y = row = 0
        for t in sorted(tiles, key=lambda t: (-t[0].shape[0], -t[0].shape[1])):
            h, w = t[0].shape[:2]; assert w <= W, (w, h)
            if x+w > W: x, y, row = 0, y+row, 0
            t[2] = (x, y); x += w; row = max(row, h)
        H = 16*math.ceil((y+row)/16); tex, lit = np.zeros((H, W, 4), np.uint8), np.zeros((H, W, 4), np.uint8)
        for a, glow, (x, y) in tiles:
            tex[y:y+a.shape[0], x:x+a.shape[1]] = a
            if glow: lit[y:y+a.shape[0], x:x+a.shape[1]] = 255
        els, kids = [], {}; uid = lambda *k: str(uuid.uuid5(uuid.UUID("12345678-1234-5678-1234-567812345678"), s.name+"/".join(map(str, k))))
        for k, c in enumerate(s.cubes):
            fs = {}; src = c["mirror"] or c
            for f in FACES:
                g = {"east": "west", "west": "east"}.get(f, f) if c["mirror"] is not None else f
                if f in c["skip"] or g not in src["uv"]: fs[f] = {"uv": [0, 0, 0, 0], "texture": None}; continue
                a, _, (x, y) = tiles[src["uv"][g]]; h, w = a.shape[:2]; fs[f] = {"uv": [x+w, y, x, y+h] if c["mirror"] is not None else [x, y, x+w, y+h], "texture": 0}
            at, dim = c["at"]*16, c["dim"]*16; e = euler(c["R"]); els.append({"name": c["name"], "box_uv": False, "rescale": False, "locked": False, "light_emission": 0, "render_order": "default", "allow_mirror_modeling": True, "from": [round(float(v), 4) for v in at-dim/2], "to": [round(float(v), 4) for v in at+dim/2], "autouv": 0, "color": k % 8, "inflate": 0, "rotation": [round(float(v), 4) for v in e], "origin": [round(float(v), 4) for v in at], "faces": fs, "type": "cube", "uuid": uid("c", k)}); kids.setdefault(c["bone"], []).append(uid("c", k))
        def tree(b): return {"name": b["name"], "origin": [round(float(v)*16, 4) for v in b["pivot"]], "rotation": b["rot"], "color": 0, "uuid": uid("b", b["name"]), "export": True, "mirror_uv": False, "isOpen": False, "locked": False, "visibility": True, "autouv": 0, "children": kids.get(b["name"], [])+[tree(k) for k in s.bones if k["parent"] == b["name"]]}
        for kind, (length, tracks) in (s.LOOPS or {}).items(): s.anims.insert(0, (kind, length, True, tracks))
        an = []
        for name, length, loop, tracks in s.anims:
            A = {}
            for b, ch in tracks.items():
                A[uid("b", b)] = {"name": b, "type": "bone", "keyframes": [{"channel": c, "data_points": [dict(zip("xyz", (round(float(v*k)+0., 4) for v, k in zip(p, SIGN[c]))))], "uuid": uid(name, b, c, i), "time": round(t, 4), "color": -1, "uniform": False, "interpolation": "linear"} for c, ks in ch.items() for i, (t, p) in enumerate(ks)]}
            an.append({"uuid": uid("a", name), "name": f"animation.{s.name}.{name}", "loop": "loop" if loop else "hold", "override": False, "length": length, "snapping": 24, "selected": False, "anim_time_update": "", "blend_weight": "", "start_delay": "", "loop_delay": "", "animators": A})
        b = io.BytesIO(); Image.fromarray(tex).save(b, "PNG"); png = b.getvalue(); open(f"{out}/{s.name}.png", "wb").write(png); Image.fromarray(lit).save(f"{out}/{s.name}_glowmask.png")
        json.dump({"meta": {"format_version": "4.10", "model_format": "bedrock", "box_uv": False}, "name": s.name, "model_identifier": s.name, "visible_box": [24, 16, 6], "variable_placeholders": "", "resolution": {"width": W, "height": H}, "elements": els, "outliner": [tree(s.bones[0])], "textures": [{"path": "", "name": s.name+".png", "folder": "entity", "namespace": "", "id": "0", "width": W, "height": H, "uv_width": W, "uv_height": H, "particle": False, "render_mode": "default", "visible": True, "mode": "bitmap", "saved": True, "uuid": uid("t"), "relative_path": s.name+".png", "source": "data:image/png;base64,"+base64.b64encode(png).decode()}], "animations": an}, open(f"{out}/{s.name}.bbmodel", "w"))
        P = {"unites": "blocs (1 bloc = 16 unites du modele)", "repere": "origine sous la quille, au centre ; X+ = tribord, Y+ = haut, Z- = avant ; boites [x0,y0,z0,x1,y1,z1]", "ligne_de_flottaison": s.draft, **info, "solides": s.solids, "portes": s.doors, "coffres": s.chests, "lits": s.beds, "echelles": s.ladders, "barre": s.helm, "embarquement": s.gang, "mecanismes": s.gears}
        json.dump(P, open(f"{out}/{s.name}_points.json", "w"), indent=1, ensure_ascii=False); q = np.array([c["at"] for c in s.cubes])
        print(s.name, len(s.cubes), "cubes", sum(len([f for f in FACES if f not in c["skip"]]) for c in s.cubes), "faces,", gone, "cachees ; texture", W, "x", H, f"{len(png)//1024} Ko ;", len(s.solids), "parois ;", len(s.anims), "animations ; de", q.min(0).round(1), "a", q.max(0).round(1))
