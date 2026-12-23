"""L'hydre de poison : trois tetes a longues machoires, cous gluants, deux queues, socle dans la brume. Avant = -Z, droite = +X.
Usage : python3 tools/venomhydra.py [src/main/resources]. La pose (pose()) est la meme que dans client/VenomRenderer.java."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import goo as G
from goo import *
G.DK = np.array([(30,2,14),(44,3,20),(60,4,26),(80,6,32),(106,9,38),(142,13,44)], float); G.PINKB = np.array((206,44,86), float)
G.VEILC = [(182,36,76),(206,50,92),(228,76,116),(160,26,62)]
RND = G.RND; RND.seed(31)
HEADS, SEGS, TAIL = 3, 13, 9
def hgoo(base=2.0, rim=.5, hot=0.0):
    f = goo(seedn(), base, rim, hot); f.high = True; return f
# ------------------------------------------------------------------ courbes
BASE = [(0,58,-4),(36,46,2),(-36,46,2)]; P1 = [(-46,166,60),(128,112,34),(-118,128,40)]; P2 = [(44,300,54),(104,290,40),(-122,276,34)]; P3 = [(4,232,-58),(136,166,-62),(-134,176,-62)]; YAW = [0,28,-28]
def nrm(v): return v/np.linalg.norm(v)
def bez(p, u): a, b, c, d = p; k = 1-u; return a*k**3+3*b*k*k*u+3*c*k*u*u+d*u**3
def turnto(a, b, v):
    """fait tourner v par la plus petite rotation qui amene a sur b"""
    ax = np.cross(a, b); c = float(np.dot(a, b))
    return v if np.dot(ax, ax) < 1e-9 else v+np.cross(ax, v)+np.cross(ax, np.cross(ax, v))/(1+c)
def tube(pts, right_end=None):
    """un repere par morceau : Y le long du tube, -Z vers le ventre ; la torsion est repartie jusqu'a la tete"""
    n = len(pts)-1; T = [nrm(pts[i+1]-pts[i]) for i in range(n)]; r = np.array([1.,0,0]) if abs(T[0][0]) < .9 else np.array([0,0,1.]); r = nrm(r-T[0]*np.dot(r,T[0])); R = [r]
    for i in range(1, n): r = turnto(T[i-1], T[i], r); r = nrm(r-T[i]*np.dot(r,T[i])); R.append(r)
    tw = 0
    if right_end is not None: e = nrm(right_end-T[-1]*np.dot(right_end,T[-1])); tw = math.atan2(np.dot(T[-1], np.cross(R[-1], e)), np.dot(R[-1], e))
    out = []
    for i in range(n):
        u = (i+1)/n; a = tw*u*u*(3-2*u); q = R[i]*math.cos(a)+np.cross(T[i], R[i])*math.sin(a); out.append((pts[i], np.array([q, T[i], np.cross(q, T[i])]).T, float(np.linalg.norm(pts[i+1]-pts[i]))))
    return out
def face(f): f = nrm(f); r = nrm(np.cross(f, [0,1,0])); return np.array([r, np.cross(r, f), -f]).T
def smooth(k): k = max(0., min(1., k)); return k*k*(3-2*k)
def pose(t=0, beat=(-1,-1,-1), goal=None, breath=(-1,-1,-1), live=True):
    """os -> (position, rotation, taille propre) ; goal : point vise, repere du modele ; beat : morsure 0..22 ; breath : souffle 0..36"""
    P = {}; w = 1 if live else 0
    for q in range(HEADS):
        p0, p1, p2, p3 = (np.array(v[q], float) for v in (BASE, P1, P2, P3))
        p3 = p3+w*np.array([9*math.sin(t*.045+q*2.1), 7*math.sin(t*.06+q*1.3), 6*math.sin(t*.05+q)]); p2 = p2+w*np.array([10*math.sin(t*.04+q*1.7), 0, 8*math.sin(t*.035+q)])
        yaw, pit = rad(YAW[q]+w*6*math.sin(t*.037+q)), rad(-9+w*4*math.sin(t*.052+q*1.9)); f = np.array([math.sin(yaw)*math.cos(pit), math.sin(pit), -math.cos(yaw)*math.cos(pit)]); jaw = -30-w*7*math.sin(t*.09+q*2)
        b, s = beat[q], breath[q]
        if goal is not None and 0 <= b <= 22:
            g = np.array(goal, float); d = nrm(g-p3); back = p3-d*34+np.array([0,30,0]); hit = g-d*64; k = min(1, max(0, (b-6)/4))
            e = smooth(b/6) if b < 14 else 1-smooth((b-14)/8); at = back+(hit-back)*k*k; p3 = p3+(at-p3)*e; f = nrm(f+(d-f)*min(1, e*1.2)); L = np.linalg.norm(p3-p0)
            p2 = p2+((p3-f*(50+.22*L)+np.array([0,26+.10*L,0]))-p2)*e*max(k, .25); jaw += e*(-26*(1-smooth((b-9)/2.5)) + 30*smooth((b-9)/2.5) if b < 14 else 0)
        elif goal is not None and 0 <= s <= 36:
            g = np.array(goal, float); e = smooth(s/8)*smooth((36-s)/8); p3 = p3+np.array([0,16,18])*e*(1 if s < 9 else .4); f = nrm(f+(nrm(g-p3)-f)*e); jaw += e*(-34 if s >= 8 else 14)
        F = face(f); ctl = [p0, p1, p2, p3]; pts = [bez(ctl, i/SEGS) for i in range(SEGS+1)]
        for i in range(1, SEGS):  # une onde court le long du cou
            u = i/SEGS; a = w*5*math.sin(math.pi*u)*math.sin(t*.11-i*.55+q); pts[i] = pts[i]+np.array([a, .6*a, 0])
        for i, (o, R, L) in enumerate(tube(pts, F[:,0])): P[f"cou{q}_{i}"] = (o, R, (1, L/REST[q][i] if REST else 1, 1))
        P[f"tete{q}"] = (pts[-1], F, (1,1,1)); P[f"machoire{q}"] = jaw
    for s in (1,-1):
        q = 0 if s > 0 else 1; o = np.array([s*52., 13, 14]); a = rad(-14); pts = [o]
        for i in range(TAIL):
            a += rad(15+i*2.6+w*6*math.sin(t*.06-i*.5+q*2)); u = (i+1)/TAIL; y = (22 if q == 0 else 64)*math.sin(math.pi*min(1, u*1.12))*(1 if u < .9 else .8)+10
            step = 27-1.2*i; o = np.array([o[0]+s*math.cos(a)*step, y+w*4*math.sin(t*.08-i*.6), o[2]-math.sin(a)*step]); pts.append(o)
        for i, (o_, R, L) in enumerate(tube(pts)): P[f"queue{q}_{i}"] = (o_, R, (1, L/RESTQ[q][i] if RESTQ else 1, 1))
    return P
REST, RESTQ = None, None; P0 = pose(live=False)
REST = [[np.linalg.norm(P0[f"cou{q}_{i+1}" if i+1 < SEGS else f"tete{q}"][0]-P0[f"cou{q}_{i}"][0]) for i in range(SEGS)] for q in range(HEADS)]
RESTQ = [[np.linalg.norm(P0[f"queue{q}_{min(i+1,TAIL-1)}"][0]-P0[f"queue{q}_{min(i,TAIL-2)}"][0]) for i in range(TAIL)] for q in range(2)]
root = Bone("hydre", None, (0,0,0)); base = Bone("socle", root, (0,0,0))
# ------------------------------------------------------------------ socle
def section(y):
    pts = [(0,92,78),(16,78,66),(40,62,50),(70,50,40),(96,34,28),(112,14,12)]
    for (y0,a0,b0),(y1,a1,b1) in zip(pts, pts[1:]):
        if y <= y1: k = (y-y0)/(y1-y0); return a0+(a1-a0)*k, b0+(b1-b0)*k
    return pts[-1][1:]
for i, (y0, y1) in enumerate([(0,20),(16,48),(44,78),(74,102)]):
    a, c = section((y0+y1)/2); box(base, f"socle{i+1}a", (-a+4,y0,-c*.7), (a-4,y1,c*.7), goo(seedn(),1.2,.1)); box(base, f"socle{i+1}b", (-a*.7,y0+1,-c+4), (a*.7,y1-1,c-4), goo(seedn(),1.2,.1))
def plank(nm, phi, ytop, hh, w, d, base_, rim, hot, out=0.0, clear=False):
    a, c = section(ytop); a2, c2 = section(max(0, ytop-hh)); s, co = math.sin(phi), -math.cos(phi)
    top = np.array([s*(a+out),ytop,co*(c+out)]); low = np.array([s*(a2+out),ytop-hh,co*(c2+out)]); m = nrm(np.array([s/a,0,co/c])); yaw = deg(math.atan2(-m[0],-m[2])); lean = deg(math.atan2(np.dot(low-top,m),hh)); L = np.linalg.norm(low-top); x, y, z = top
    if clear: film(base, nm, (x-w/2,y-L,z-.5), (x+w/2,y,z+.5), "n", (lean,yaw,0), (x,y,z), f"s{int(w)}_{int(L/9)}_{RND.randrange(2)}")
    else: box(base, nm, (x-w/2,y-L,z-d/2), (x+w/2,y,z+d/2), goo(seedn(), base_, rim, hot), (lean,yaw,0), (x,y,z), f"sp{w}_{int(L/6)}_{int(ytop/9)}_{int(hot*10)}_{RND.randrange(2)}")
k = 0
for row, (yt, n, hs) in enumerate([(24,22,(20,24)),(48,18,(30,40)),(76,15,(34,44)),(100,11,(30,40))]):
    for i in range(n): phi = (i+RND.uniform(-.25,.25)+.5*(row%2))/n*2*math.pi; y = yt+RND.uniform(-6,6); k += 1; plank(f"plaque{k}", phi, y, min(y-1,RND.uniform(*hs)), RND.choice((14,18,22)), 8, RND.uniform(1.2,2.9), RND.uniform(.1,.45), 0, RND.uniform(-2,3))
for i in range(26): plank(f"coulure{i+1}", i/26*2*math.pi+RND.uniform(-.1,.1), RND.uniform(44,98), RND.uniform(18,40), RND.choice((7,9,12)), 6, 2.9, .95, .6, 6)
for row, (yt, hh) in enumerate([(108,30),(78,40),(38,38)]):
    n = 12
    for i in range(n): a, c = section(yt-hh); plank(f"voile_{row}_{i+1}", (i+.5*(row%2))/n*2*math.pi, yt, hh, 2*(a+c)/2*math.sin(math.pi/n)+8, 1, 0, 0, 0, 11, True)
# ------------------------------------------------------------------ flammes de poison
def flame(b, nm, at, R, size, col, tile):
    """une langue de poison qui s'enroule : trois blocs de plus en plus fins, transparents"""
    x, y, z = at; f = Bone(nm, b, at); f.rot = euler(R)
    R_, o_, ang = np.eye(3), np.zeros(3), 0
    for i, (w, l, rx) in enumerate([(1,.62,0),(.92,.6,24),(.7,.55,34),(.46,.5,44),(.26,.42,50)]):  # chaque bloc part du bout du precedent, un peu plus courbe
        ang += rx; o = np.array([x,y,z])+o_; c = film(f, f"{nm}_{i+1}", (o[0]-w*size*.30, o[1]-size*.05, o[2]-w*size*.17), (o[0]+w*size*.30, o[1]+l*size, o[2]+w*size*.17), "nsewud", (ang,0,0), tuple(o), f"flamme{tile}_{i+1}")
        o_ = o_+Rx(ang)@np.array([0,l*size*.92,0])
    return f
# ------------------------------------------------------------------ cous et queues
def segment(name, o, R, L, w, i, kind, big):
    b = Bone(name, root, o); b.rot = euler(R); x, y, z = o; v = i%3; q = w/2; l = L*1.16
    def bx(nm, x0, x1, y0, y1, z0, z1, pt, rot=(0,0,0), tile=None, clear=False, faces="nsew"):
        A, B, og = (x+x0,y+y0,z+z0), (x+x1,y+y1,z+z1), (x,y,z)
        return film(b, f"{name}_{nm}", A, B, faces, rot, og, f"{kind}{tile}") if clear else box(b, f"{name}_{nm}", A, B, pt, rot, og, f"{kind}{tile}")
    iw = int(round(w)); bx("a", -q, q, -L*.08, l, -q*.72, q*.72, hgoo(1.4,.12), tile=f"a{iw}"); bx("b", -q*.72, q*.72, -L*.06, l*.99, -q, q, hgoo(1.4,.12), tile=f"b{iw}")
    # le ventre brille, le dos est sombre
    for j, (deg_, base_, hot, rim, out) in enumerate([(0,3.3,.9,1.0,2.2),(50,2.6,.35,.8,1.6),(-50,2.6,.35,.8,1.6),(105,1.9,0,.4,1.5),(-105,1.9,0,.4,1.5),(180,2.3,0,.55,2.0),(148,1.6,0,.3,1),(-148,1.6,0,.3,1)]):
        ww = w*(.40+.10*h(i,j,7)); sh = L*(.25*h(i,j,8)-.1); bx(f"p{j}", -ww/2, ww/2, sh, sh+l*(.9+.35*h(i,j,9)), -q-out-1.6, -q-out+3, hgoo(base_,rim,hot), (0,deg_,0), f"p{j}_{iw}_{v}")
    e = q+5
    for j, deg_ in enumerate((0,60,120,180,240,300)): bx(f"v{j}", -e*.6, e*.6, -L*.02, L*1.06, -e, -e+1, None, (0,deg_,0), f"v{iw}_{j%2}", True, "n")
    if i%2 == 0 and big:  # langues de poison sur le dos et les flancs
        for j, a in enumerate((165+30*h(i,4,1), 95 if i%4 == 0 else -95)):
            m = Ry(-a)@Rx(180+22); d = Ry(-a)@np.array([0,0,-1.]); at = np.array(o)+d*q*.95+np.array([0,L*.9,0]); flame(b, f"flamme_{name}_{j}", tuple(at), m, w*(.80 if j == 0 else .62), 0, f"{iw}_{j}")
    return b
for q in range(HEADS):
    for i in range(SEGS): o, R, _ = P0[f"cou{q}_{i}"]; u = i/(SEGS-1); segment(f"cou{q}_{i}", tuple(o), R, REST[q][i], (40-13*u if q == 0 else 38-11*u), i, "c", True)
for q in range(2):
    for i in range(TAIL): o, R, _ = P0[f"queue{q}_{i}"]; segment(f"queue{q}_{i}", tuple(o), R, RESTQ[q][i], 31-2.75*i, i, "q", i < 7)
# ------------------------------------------------------------------ tetes
def fang(up):
    def f(face, a, b, p, w):
        k = p[1] if up else 1-p[1]; e = min(p[0] if face in ("north","south") else p[2], 1-(p[0] if face in ("north","south") else p[2])) if face not in ("up","down") else 0
        if e < .2: return (255,70,84) if k > .5 else (232,30,52)
        return tuple(np.array((128,10,38))*(1-k)+np.array((214,26,52))*k)
    return f
def disc(rad_, inner, outer):
    def f(face, a, b, p, w):
        if face in ("up","down"): return (1,1,1)
        if face in ("north","south"): return inner if abs(p[1]-.5) < .3 else outer if abs(p[1]-.5) < .42 else (1,1,1)
        q = p[2]; d = math.hypot((q-.5)*2, (p[1]-.5)*2)
        return (1,1,1) if d > 1.02 else outer if d > rad_ else inner
    return f
K = 1.28
def skull(q):
    o, R, _ = P0[f"tete{q}"]; x, y, z = o; b = Bone(f"tete{q}", root, o); b.rot = euler(R); RND.seed(90)
    def bx(p, nm, A, B, pt, rot=(0,0,0), org=None, clear=None, glow=0, mirror=False, dens=1.0):
        A, B = np.add(o, np.multiply(A,K)), np.add(o, np.multiply(B,K)); og = None if org is None else tuple(np.add(o, np.multiply(org,K)))
        return film(p, f"t{q}_{nm}", A, B, clear, rot, og, "t"+nm) if clear else box(p, f"t{q}_{nm}", A, B, pt, rot, og, "t"+nm, glow, dens, mirror)
    bx(b, "crane", (-18,-9,-32), (18,17,8), hgoo(1.9,.35)); bx(b, "nuque", (-14,-13,-4), (14,20,18), hgoo(1.5,.25)); bx(b, "dessus", (-13,15,-36), (13,22,4), hgoo(2.3,.6))
    bx(b, "museau1", (-15,0,-50), (15,16,-28), hgoo(1.9,.45)); bx(b, "museau2", (-13,0,-66), (13,13,-46), hgoo(2.1,.5)); bx(b, "museau3", (-11.5,0,-80), (11.5,12,-62), hgoo(2.3,.6)); bx(b, "nez", (-9,10,-82), (9,16,-66), hgoo(2.6,.7)); bx(b, "arete", (-6,14,-68), (6,19,-34), hgoo(2.0,.5))
    bx(b, "palais", (-9,-3,-74), (9,1,-20), lambda *k: (26,2,14) if h(k[1],k[2],9) > .4 else (46,3,22), dens=.5); bx(b, "gorge", (-12,-13,-22), (12,2,-6), lambda *k: (20,1,10) if h(k[1],k[2],9) > .3 else (36,2,18), dens=.5)
    for s in (1,-1):
        n = "d" if s > 0 else "g"; m = s < 0
        bx(b, "arcade", (s*11,14,-42), (s*21,21,-22), hgoo(2.4,.8), (0,0,s*-8), (s*16,17,-32), mirror=m)
        bx(b, "orbite", (s*17,3,-42), (s*21.6,18,-26), disc(.72, (150,8,34), (250,44,66)), mirror=m, glow=2, dens=1.2); bx(b, "oeil", (s*17.5,5.2,-43), (s*23,15.8,-31), disc(.74, (255,244,246), (255,150,172)), mirror=m, glow=2, dens=1.2)
        bx(b, "joue", (s*13,-15,-26), (s*19,4,-4), hgoo(2.6,.8,.4), mirror=m)
        for i in range(6):  # crocs du haut
            zz = -74+i*8.4; ln = (20,14,22,13,16,10)[i]; xx = (11.6,12,12.8,13.6,14.6,15)[i]
            for part, (k0, k1, ww, th) in enumerate([(0,.42,3.8,4.6),(.38,.74,2.6,3.4),(.7,1,1.3,2)]): bx(b, f"croc{i}_{part}", (s*(xx+1-th),2-ln*k1,zz-ww), (s*(xx+1),2-ln*k0,zz+ww), fang(False), mirror=m)
    for i, (xx, ln) in enumerate([(-6.5,17),(0,11),(6.5,18)]):
        for part, (k0, k1, ww, th) in enumerate([(0,.42,3,4),(.38,.74,2.1,3),(.7,1,1.1,2)]): bx(b, f"incisive{i}_{part}", (xx-ww,2-ln*k1,-82), (xx+ww,2-ln*k0,-82+th), fang(False))
    j = Bone(f"machoire{q}", b, tuple(np.add(o, (0,-6*K,-12*K)))); j.rot = [P0[f"machoire{q}"],0,0]
    bx(j, "mach1", (-13,-19,-36), (13,-9,-6), hgoo(2.6,.7,.5)); bx(j, "mach2", (-11.5,-18,-58), (11.5,-9,-32), hgoo(2.9,.9,.7)); bx(j, "mach3", (-10,-17,-72), (10,-9,-54), hgoo(3.2,1.0,.9)); bx(j, "menton", (-7,-22,-70), (7,-15,-40), hgoo(3.2,1.0,1.0))
    bx(j, "langue", (-7,-10,-64), (7,-7.5,-14), lambda *k: (40,3,20) if h(k[1],k[2],9) > .3 else (62,4,28), dens=.5)
    for s in (1,-1):
        m = s < 0
        for i in range(5):
            zz = -66+i*8.6; ln = (17,12,18,11,13)[i]; xx = (9.8,10.6,11.2,12,12.6)[i]
            for part, (k0, k1, ww, th) in enumerate([(0,.42,3.7,4.4),(.38,.74,2.5,3.2),(.7,1,1.2,2)]): bx(j, f"bcroc{i}_{part}", (s*(xx+1-th),-10+ln*k0,zz-ww), (s*(xx+1),-10+ln*k1,zz+ww), fang(True), mirror=m)
    for i, (xx, ln) in enumerate([(-5,14),(1,10),(6.5,14)]):
        for part, (k0, k1, ww, th) in enumerate([(0,.42,2.7,3.8),(.38,.74,1.9,2.8),(.7,1,1,1.8)]): bx(j, f"bincisive{i}_{part}", (xx-ww,-10+ln*k0,-74), (xx+ww,-10+ln*k1,-74+th), fang(True))
    for i, (xx, zz, ln) in enumerate([(-6,-66,13),(4,-60,24),(8,-46,12),(-9,-40,18),(0,-30,10)]): bx(j, f"bave{i}", (xx-2.2,-19-ln,zz-2.2), (xx+2.2,-17,zz+2.2), hgoo(3.6,1.0,1.0))
    bx(b, "vcrane", (-22,-13,-36), (22,26,14), None, clear="nsewu"); bx(b, "vmuseau", (-17,-2,-84), (17,19.5,-36), None, clear="nsewu"); bx(j, "vmach", (-15.5,-25,-75), (15.5,-7,-10), None, clear="nsewd")
    for i, (xx, yy, zz, rx, rz, sz) in enumerate([(0,24,-40,66,0,26),(-14,23,-18,64,16,24),(14,23,-14,62,-16,26),(0,24,4,70,0,32),(-22,8,6,80,50,22),(22,8,8,80,-50,22)]): flame(b, f"flamme_tete{q}_{i}", tuple(np.add(o, (xx,yy,zz))), Rz(rz)@Rx(rx), sz, 0, f"t{i}")
for q in range(HEADS): skull(q)
RND.seed(17)
for i in range(30):
    phi = i/30*2*math.pi+RND.uniform(-.08,.08); r = RND.uniform(.95,1.6); sz = RND.uniform(24,44); x, z = math.sin(phi)*88*r, -math.cos(phi)*76*r; b = Bone(f"brume_{i+1}", root, (x,0,z)); box(b, f"brume_{i+1}", (x-sz/2,0,z-sz/2), (x+sz/2,sz*RND.uniform(.5,.9),z+sz/2), veil(400+i), (0,RND.uniform(0,80),0), (x,0,z), glow=3, tile=f"brume{i%9}_{int(sz)}")
ALL = []
def coll(b):
    ALL.append(b)
    for i in b.items:
        if isinstance(i, Bone): coll(i)
coll(root)
def raw(P):
    """pour la visionneuse : os -> position, quaternion, taille propre"""
    out = {}
    for k, v in P.items():
        if k.startswith("machoire"): out[k] = {"jaw": v}; continue
        o, R, s = v; out[k] = {"p": [float(a) for a in o], "e": [float(a) for a in euler(R)], "s": [float(a) for a in s]}
    return out
if __name__ == "__main__":
    G.clear_alpha()
    for t, fs in TILES.items():
        if t.startswith("voileflamme"):
            for im in fs.values(): im[..., 3] = np.where(im[..., 3] < 100, 140, 215)
        elif t.startswith("voile"):
            for im in fs.values(): im[..., 3] = (im[..., 3]*.72).astype(np.uint8)
        if t in ("toeil", "torbite"):
            for im in fs.values(): im[(im[..., 0] == 1) & (im[..., 1] == 1), 3] = 0
        if t.startswith("brume"):
            for im in fs.values(): im[..., 3] = 160
    A, POS = pack(512); export(root, "hydre_poison", (A, POS)); lo_, hi_ = bounds(root); print(len(CUBES), "cubes", len(ALL), "os, texture", A.shape, "blocs", ((hi_-lo_)/16).round(1))
    if len(sys.argv) > 1 and sys.argv[1] == "essai":
        L = []; T = [8,16,-300]
        def add(n, P, pos=(-430,190,-330), at=(0,110,-90), fov=48): L.append({"m":"hydre_poison.bbmodel","out":f"h{n}.png","w":700,"h":700,"fov":fov,"pos":list(pos),"at":list(at),"bg":5919888,"raw":raw(P)})
        add(1, pose(0)); add(2, pose(30)); add(3, pose(20,(5,-1,-1),T)); add(4, pose(24,(8,-1,-1),T)); add(5, pose(26,(10,3,-1),T)); add(6, pose(38,(-1,10,3),T)); add(7, pose(49,(-1,18,10),T)); add(8, pose(80,(-1,)*3,T,(16,16,16))); add(9, pose(80,(-1,)*3,[0,16,-440],(16,16,16)), (0,28,-160),(0,40,-400),80)
        json.dump(L, open("camh2.json","w")); sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == "film":
        L = []; T = np.array([10,16,-290.])
        for i in range(180):
            b = [i-44-10*q if 0 <= i-44-10*q <= 22 else -1 for q in range(3)]; s_ = [i-98-1.5*q if 0 <= i-98-1.5*q <= 36 else -1 for q in range(3)]; a = rad(-26+14*math.sin(i/180*2*math.pi)); d = 620
            P = raw(pose(i, b, T, s_)); L.append({"m":"hydre_poison.bbmodel","out":f"fr/{i:03d}.png","w":720,"h":640,"fov":42,"pos":[d*math.sin(a),130,-d*math.cos(a)],"at":[0,105,-40],"bg":5919888,"raw":P,"fog":i})
        json.dump(L, open("camh3.json","w")); sys.exit()
    if len(sys.argv) > 1: write_game(sys.argv[1], "venom_hydra", ALL, A, POS)
