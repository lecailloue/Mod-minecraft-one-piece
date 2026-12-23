"""La matiere des geants de poison : peau gluante, pellicule transparente, brume. Sert a venomgiant.py et venomhydra.py."""
import bb
from bb import *
bb.DENS = 0.5
import random
RND = random.Random(12)
DK = np.array([(34,2,20),(50,3,28),(70,4,36),(94,5,42),(124,8,46),(158,12,48)], float)
EDGE, EDGE2, HOT, SPOT = (236,28,52), (178,14,46), (255,82,86), (255,176,190)
PINKB = np.array((206,58,104), float)
VEILC = [(190,48,92),(212,68,112),(232,100,142),(164,34,76)]
def goo(seed, base=2.0, rim=.55, hot=0.0, dens=None):
    """peau gluante : grandes plaques sombres, arete vive, bout des coulures plus clair (hot)"""
    def f(face, a, b, p, w):
        v = base + 1.3*h(a//3, b//4, seed+FACES.index(face)) - .65 + .7*h(a, b//2, seed+3) - .35
        if face == "up": v += 1.0
        elif face == "down": v -= .7
        else: v += .7*(p[1]-.5)
        c = DK[int(max(0, min(5, round(v))))]
        if face not in ("up", "down"):
            low = 1-p[1]
            if hot and low > .35:
                k = min(1, (low-.35)/.5)*hot; c = c*(1-k)+np.array((206,20,50))*k
            edge = min(p[0] if face in ("north","south") else p[2], 1-(p[0] if face in ("north","south") else p[2]))
            na = f.size[0 if face in ("north","south") else 2]*bb.DENS; nb = f.size[1]*bb.DENS
            side = edge*na < 1.0; lo = low*nb > nb-1.0; hi = low*nb < 1.0
            if (side or lo or hi) and h(a//2, b//3, seed+8) < rim + (.35 if lo else 0) + hot*.3:
                c = np.array((EDGE if h(a, b, seed+9) > .22 else HOT) if hot > .3 else (EDGE2 if h(a, b, seed+9) > .35 else EDGE if rim > .6 else (138,10,42)), float)
            elif hot and h(a, b, seed+11) > .988: c = np.array(SPOT, float)
        elif face == "up":
            q = min(p[0], 1-p[0], p[2], 1-p[2])
            if q*min(f.size[0], f.size[2])*bb.DENS < 1 and h(a//2, b//2, seed+8) < rim: c = np.array(EDGE2, float)
        # le bas du corps se dissout dans la brume rose
        if w[1] < 46 and not f.high: k = (1-w[1]/46)*.75; c = np.array(c)*(1-k)+PINKB*k
        return c
    f.high = False; f.size = (1,1,1)
    return f
N = [0]
def box(b, name, fr, to, paint, rot=(0,0,0), org=None, tile=None, glow=0, dens=None, mirror=False):
    fr, to = np.minimum(fr, to).astype(float), np.maximum(fr, to).astype(float)
    if hasattr(paint, "size"): paint.size = tuple(to-fr)
    N[0] += 1
    return cube(b, name, fr, to, paint, rot, org, tile, mirror, glow, dens)
def shell(seed, base=(190,10,36)):
    """la pellicule de poison : rouge transparent, bords et reflets plus denses (voir ALPHA)"""
    def f(face, a, b, p, w):
        q = {"north":(p[0],p[1]),"south":(p[0],p[1]),"east":(p[2],p[1]),"west":(p[2],p[1])}.get(face, (p[0],p[2]))
        d = {"north":(0,1),"south":(0,1),"east":(2,1),"west":(2,1)}.get(face, (0,2)); e = min(min(q[i],1-q[i])*f.size[d[i]]*bb.DENS for i in (0,1))
        if f.eyes and face == "north" and (math.hypot(abs(w[0])-12, w[1]-246) < 9.4 or (226 < w[1] < 236 and abs(w[0]) < 5)): return (1,1,1)
        if h(a, b, seed+31) > .9975: return (255,190,200)
        if h(a//2, b//3, seed+41) > .972: return (255,64,84)
        if e < 1 and h(a//3, b//3, seed+51) > .5: return (240,32,56)
        k = h(a//4, b//5, seed+61); return tuple(np.array(base, float)*(.82+.3*k))
    f.size = (1,1,1); f.eyes = False
    return f
def film(b, name, fr, to, faces="nsewud", rot=(0,0,0), org=None, tile=None, mirror=False, eyes=False):
    pt = shell(RND.randrange(10**6)); pt.eyes = eyes
    c = box(b, name, fr, to, pt, rot, org, "voile"+(tile or name), glow=3, mirror=mirror)
    c["skip"] = [f for f, k in zip(FACES, ("n","s","e","w","u","d")) if k not in faces]; return c
def seedn(): return RND.randrange(10**6)
def veil(seed): return lambda face,a,b,p,w: VEILC[int(min(3,max(0,1.1+1.6*h(a//4,b//4,seed+FACES.index(face)*3)+(p[1]-.5)*1.2)))]
def horn(b, nm, pts, w0, w1, base=2.6, rim=.8, hot=0, tip=False, tile=None):
    pts = [np.array(p, float) for p in pts]; n = len(pts)-1
    for i in range(n):
        d = pts[i+1]-pts[i]; L = np.linalg.norm(d); u = d/L; w = w0+(w1-w0)*(i/max(1,n-1)) if n > 1 else w0; o = pts[i]
        # +Y local -> u
        rx = math.asin(max(-1,min(1,u[2]))); rz = math.atan2(-u[0], u[1])
        box(b, f"{nm}_{i+1}", (o[0]-w/2,o[1]-w*.12,o[2]-w/2), (o[0]+w/2,o[1]+L+w*.12,o[2]+w/2), goo(seedn(), base+i*.35, rim, hot), (deg(rx),0,deg(rz)), o, (tile or nm)+f"_{i+1}")
def clear_alpha():
    for t, fs in TILES.items():
        if t.startswith("voile"):  # ALPHA : pellicule 0.26, taches et bords plus denses
            for im in fs.values():
                R, G, B = (im[..., i].astype(int) for i in range(3)); im[..., 3] = np.where(R < 5, 0, np.where(G > 150, 210, np.where(G > 50, 120, np.where(R >= 235, 125, 66))))
        elif t.startswith(("fumee", "brume")):
            for im in fs.values(): im[..., 3] = 200 if t.startswith("fumee") else 160
def write_game(res, name, ALL, A, POS):
    """le modele lu par ZoanModel : g = lumineux, v = transparent, p = matiere"""
    r = lambda v: [round(float(x), 2) for x in v]; names = [b.name for b in ALL]; cubes = []
    for i, b in enumerate(ALL):
        for c in b.items:
            if isinstance(c, Bone): continue
            uv = []
            for f in FACES:
                if f in c.get("skip", ()): uv.append(None); continue
                x, y, w, hh = POS[(c["tile"], {"east":"west","west":"east"}.get(f, f) if c["mirror"] else f)]; uv.append([x+w, y, x, y+hh] if c["mirror"] else [x, y, x+w, y+hh])
            k = {"b": i, "f": r(c["fr"]), "t": r(c["to"]), "o": r(c["origin"]), "r": r(c["rot"]), "uv": uv}
            if c["glow"]: k["g" if c["tile"].startswith(("toeil", "torbite")) else "v"] = 1
            cubes.append(k)
    out = {"w": A.shape[1], "h": A.shape[0], "bones": [{"n": b.name, "p": names.index(b.parent.name) if b.parent else -1, "o": r(b.pivot), "r": r(b.rot)} for b in ALL], "cubes": cubes}
    json.dump(out, open(res+"/assets/onepiecemod/zoan/"+name+".json", "w"), separators=(",", ":")); Image.fromarray(A).save(res+"/assets/onepiecemod/textures/entity/zoan_"+name+".png")
