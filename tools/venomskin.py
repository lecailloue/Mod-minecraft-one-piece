"""Le corps venimeux : la matiere du geant coule sur le joueur (plaques, pellicule, cornes, ailes, griffes). Chaque os se pose sur un membre.
Reperes : un pixel de joueur = une unite, y vers le haut, avant = -Z, droite du joueur = +X. Usage : python3 tools/venomskin.py [src/main/resources]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import goo as G
from goo import *
G.DK = np.array([(34,2,18),(50,3,25),(70,5,32),(92,7,37),(120,10,42),(150,13,46)], float)
bb.DENS = 2
RND = G.RND; RND.seed(21)
root = Bone("joueur", None, (0,0,0))
P = {"tete":(0,24,0),"corps":(0,24,0),"bras_d":(5,22,0),"bras_g":(-5,22,0),"jambe_d":(1.9,12,0),"jambe_g":(-1.9,12,0)}
B = {k: Bone(k, root, v) for k, v in P.items()}
def hg(base=2.4, rim=.6, hot=0.0): f = goo(seedn(), base, rim, hot); f.high = True; return f
def at(b, v): return tuple(np.add(b.pivot, v))
def bx(b, nm, fr, to, pt, rot=(0,0,0), org=None, tile=None, mirror=False): return box(b, nm, at(b,fr), at(b,to), pt, rot, None if org is None else at(b,org), tile, mirror=mirror)
def coat(b, nm, lo, hi, side, n, l0, l1, base=(1.9,3.2), hot=0, out=.35, th=.9, y1=None):
    """des coulees plaquees sur une face : side n/s/e/w, n coulees, longueur entre l0 et l1"""
    (x0,_,z0), (x1,yt,z1) = lo, hi; yt = yt if y1 is None else y1; a0, a1 = (x0,x1) if side in "ns" else (z0,z1); step = (a1-a0)/n
    for i in range(n):
        c = a0+step*(i+.5); w = step*RND.uniform(1.0,1.35)/2; L = RND.uniform(l0,l1); o = out+RND.uniform(0,.35); y = yt+RND.uniform(-.2,.35); p = hg(RND.uniform(*base), .75, hot)
        u0, u1 = max(a0-.7, c-w), min(a1+.7, c+w)
        if side == "n": bx(b, f"{nm}{i}", (u0,y-L,z0-o-th/2), (u1,y,z0-o+th), p)
        elif side == "s": bx(b, f"{nm}{i}", (u0,y-L,z1+o-th), (u1,y,z1+o+th/2), p)
        elif side == "e": bx(b, f"{nm}{i}", (x1+o-th,y-L,u0), (x1+o+th/2,y,u1), p)
        else: bx(b, f"{nm}{i}", (x0-o-th/2,y-L,u0), (x0-o+th,y,u1), p)
        if RND.random() < .55:  # une goutte au bout
            m = (u0+u1)/2; q = .45; d = RND.uniform(1,2.4); pos = {"n":(m,z0-o),"s":(m,z1+o),"e":(x1+o,m),"w":(x0-o,m)}[side]; bx(b, f"{nm}g{i}", (pos[0]-q,y-L-d,pos[1]-q), (pos[0]+q,y-L+.3,pos[1]+q), hg(3.5,1,.95))
def skin(b, nm, lo, hi, faces="nsew", grow=1.5): film(b, "voile_"+nm, at(b,np.subtract(lo,grow)), at(b,np.add(hi,grow)), faces)
# ------------------------------------------------------------------ tete : une calotte qui coule, des cornes, le visage libre
t = B["tete"]; lo, hi = (-4,0,-4), (4,8,4)
bx(t, "calotte", (-4.5,7.4,-4.5), (4.5,8.9,4.5), hg(2.4,.8)); bx(t, "calotte2", (-3.2,8.6,-3.4), (3.2,9.6,3.2), hg(2.8,.8))
coat(t, "front", lo, hi, "n", 6, 1.2, 3.0, hot=.3); coat(t, "nuque", lo, hi, "s", 5, 6, 8.5); coat(t, "tempe_d", lo, hi, "e", 5, 3.5, 7.5); coat(t, "tempe_g", lo, hi, "w", 5, 3.5, 7.5)
bx(t, "barbe", (-2.2,-1.0,-4.9), (2.2,.4,-3.6), hg(3.2,1,.5))
for i, (x, L) in enumerate([(-1.6,1.8),(-.3,3.0),(1.2,1.5)]): bx(t, f"barbe{i}", (x-.45,-1-L,-4.8), (x+.45,-.7,-3.9), hg(3.5,1,.95))
def hornp(nm, pts, w0, w1): horn(t, nm, [at(t,p) for p in pts], w0, w1)
hornp("corne_m", [(0,8.8,-2.4),(.2,11.4,-3),(-.4,13.8,-3),(-1.2,15.2,-3.6)], 2.3, 1.2)
for s in (1,-1):
    n = "_d" if s > 0 else "_g"
    hornp("corne"+n, [(s*3,7.8,-1),(s*5.6,9.4,-.8),(s*7.4,11.2,-.8),(s*7.9,13.6,-1.1),(s*7.2,15.6,-1.5)], 2.6, 1.2); hornp("petite"+n, [(s*2,8.8,-.6),(s*3,11.2,-.4),(s*3.3,13,-.8)], 1.7, .9)
skin(t, "tete", lo, (4,8.4,4), "sewu", 1.4)
# ------------------------------------------------------------------ corps
c = B["corps"]; lo, hi = (-4,-12,-2), (4,0,2)
bx(c, "col", (-4.6,-1.4,-2.7), (4.6,.4,2.7), hg(2.4,.8)); coat(c, "torse", lo, hi, "n", 6, 6.5, 11, hot=.15); coat(c, "torse2", lo, hi, "n", 4, 2.5, 5.5, (2.6,3.6), .4, 1.0); coat(c, "dos", lo, hi, "s", 6, 8, 12); coat(c, "flanc_d", lo, hi, "e", 3, 6, 11); coat(c, "flanc_g", lo, hi, "w", 3, 6, 11)
skin(c, "corps", lo, hi)
# de petites ailes, comme celles du geant
TOP = [(0,1),(.15,4.4),(.32,7.4),(.48,8.4),(.65,7.8),(.82,5.6),(1,2.4)]; LOW = [(0,-3.6),(.18,-.2),(.38,2.2),(.58,2.0),(.78,-.4),(1,-3.4)]
def tab(T_, k):
    for (a0,v0),(a1,v1) in zip(T_, T_[1:]):
        if k <= a1: return v0+(v1-v0)*(k-a0)/(a1-a0)
    return T_[-1][1]
for s in (1,-1):
    n = "_d" if s > 0 else "_g"; m = s < 0; RND.seed(63); w = Bone("aile"+n, c, at(c,(s*1.5,-3,2.4))); w.rot = [0, -s*20, 0]; o = np.subtract(w.pivot, c.pivot)
    for i in range(10):
        k = i/9; x0 = .6+i*1.75; top, low = tab(TOP,k)+RND.uniform(-.25,.25), tab(LOW,k)+RND.uniform(-.5,.4); z = .4+.9*math.sin(k*2.6)
        bx(w, f"aile{i}{n}", (s*x0,low,z-.5), (s*(x0+1.95),top,z+.5), hg(RND.uniform(1.6,2.6),.5), tile=f"aile{i}", mirror=m); bx(w, f"os{i}{n}", (s*(x0-.1),top-1.2,z-.8), (s*(x0+2.05),top+.6,z+.8), hg(3.0,.9), tile=f"os{i}", mirror=m)
        if i in (2,4,6,8,9): bx(w, f"coule{i}{n}", (s*(x0+.4),low-RND.uniform(1.6,4),z-.45), (s*(x0+1.5),low+.4,z+.45), hg(3.3,1,.9), tile=f"coule{i}", mirror=m)
        film(w, f"voile_aile{i}{n}", at(w,(s*x0,low-.8,z-1.2)), at(w,(s*(x0+1.75),top+1.2,z+1.2)), "nsud"+("e" if i == 9 else ""), tile=f"aile{i}", mirror=m)
# ------------------------------------------------------------------ bras et jambes
for s in (1,-1):
    n = "_d" if s > 0 else "_g"; m = s < 0; RND.seed(77); a = B["bras"+n]; lo, hi = ((-1,-10,-2),(3,2,2)) if s > 0 else ((-3,-10,-2),(1,2,2)); outw = "e" if s > 0 else "w"; inn = "w" if s > 0 else "e"
    bx(a, "epaule"+n, (lo[0]-.7,.2,-2.8), (hi[0]+.7,2.9,2.8), hg(2.4,.8)); bx(a, "epaule2"+n, (s*.2-1.6,2.6,-1.9), (s*1.6+1.4,3.7,1.9), hg(2.9,.8))
    coat(a, "bras_a"+n, lo, hi, "n", 3, 7, 11.5, hot=.1); coat(a, "bras_b"+n, lo, hi, "s", 3, 7, 11.5); coat(a, "bras_c"+n, lo, hi, outw, 3, 8, 12, hot=.1); coat(a, "bras_e"+n, lo, hi, inn, 2, 5, 9)
    bx(a, "poing"+n, (lo[0]-.6,-10.7,-2.6), (hi[0]+.6,-7.6,2.6), hg(2.8,.9,.2))
    for i, (x, z) in enumerate([(-.4,-1.9),(1,-2.1),(2.4,-1.9),(1.1,1.7)]):
        x = s*x; bx(a, f"doigt{i}{n}", (x-.65,-12.6,z-.65), (x+.65,-10.3,z+.65), hg(3.0,1,.3), (8 if z < 0 else -10,0,s*(x*s-1)*-7), (x,-10.4,z)); bx(a, f"griffe{i}{n}", (x-.35,-14.2,z-.35), (x+.35,-12.4,z+.35), hg(3.6,1,1), (16 if z < 0 else -18,0,s*(x*s-1)*-9), (x,-10.8,z))
    skin(a, "bras"+n, lo, hi, "nsewu", 1.5)
    for i, (y, z, r1, r2) in enumerate([(2.6,1.2,-38,20),(1.0,1.9,-64,34)]):  # deux langues de poison sur l'epaule
        o_ = np.array([s*2.2,y,z]); ang = np.array([r1*-1.,0,-s*r2]); 
        for q, (w, l) in enumerate([(1.7,1.9),(1.35,1.7),(.9,1.5),(.5,1.2)]): film(a, f"voile_langue{i}{q}{n}", at(a,o_-np.array([w/2,.1,w*.35])), at(a,o_+np.array([w/2,l,w*.35])), "nsewud", tuple(ang), at(a,o_), f"langue{i}{q}")["flame"] = True; o_ = o_+E3(ang)@np.array([0,l*.9,0]); ang = ang+np.array([-34,0,0])
    j = B["jambe"+n]; lo, hi = (-2,-12,-2), (2,0,2)
    coat(j, "jambe_a"+n, lo, hi, "n", 3, 6, 11); coat(j, "jambe_b"+n, lo, hi, "s", 3, 6, 11); coat(j, "jambe_c"+n, lo, hi, outw, 3, 6, 11); bx(j, "pied"+n, (-2.6,-12.2,-3.1), (2.6,-10.2,2.5), hg(2.6,.8,.2)); skin(j, "jambe"+n, lo, hi, "nsew", 1.2)
ALL = []
def coll(b):
    ALL.append(b)
    for i in b.items:
        if isinstance(i, Bone): coll(i)
coll(root)
if __name__ == "__main__":
    G.clear_alpha()
    for t_, fs in TILES.items():
        if t_.startswith("voilelangue"):
            for im in fs.values(): im[..., 3] = np.where(im[..., 3] < 100, 150, 215)
        elif t_.startswith("voile"):
            for im in fs.values(): im[..., 3] = (im[..., 3]*1.1).clip(0,255).astype(np.uint8)
    demo = len(sys.argv) < 2; game = list(CUBES)
    if demo:  # un mannequin, seulement pour la visionneuse
        def plain(c0): return lambda f, a, b_, p, w: tuple(np.array(c0)*(.92+.12*h(a//2,b_//2,5)))
        def visage(f, a, b_, p, w):
            y = w[1]-24
            if f == "north" and 3 < y < 5 and 1 < abs(w[0]) < 3: return (255,255,255) if abs(w[0]) > 2 else (60,50,110)
            return (62,42,30) if y > 6 else (206,160,124)
        box(B["tete"], "m1", (-4,24,-4), (4,32,4), visage); box(B["corps"], "m2", (-4,12,-2), (4,24,2), plain((70,96,150)))
        for k_, x in (("bras_d",6),("bras_g",-6)): box(B[k_], "m"+k_, (x-2,12,-2), (x+2,24,2), plain((206,160,124)))
        for k_, x in (("jambe_d",1.95),("jambe_g",-1.95)): box(B[k_], "m"+k_, (x-1.95,0,-1.95), (x+1.95,12,1.95), plain((52,54,86)))
    A, POS = pack(512); print(len(game), "cubes", len(ALL), "os, texture", A.shape)
    if demo: B["bras_d"].rot = [22,0,0]; B["bras_g"].rot = [-18,0,0]; B["jambe_d"].rot = [-20,0,0]; B["jambe_g"].rot = [18,0,0]; B["tete"].rot = [4,-14,0]; export(root, "peau_poison", (A, POS))
    else: write_game(sys.argv[1], "venom_skin", ALL, A, POS)
