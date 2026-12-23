"""Les morceaux des autres attaques du poison : boule, goutte, bouffees de brume, bulle, nappe en petits cubes. Le jeu les repete et les
anime (client/VenomBits.java). Usage : python3 tools/venombits.py [src/main/resources | essai]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import goo as G
from goo import *
G.DK = np.array([(30,2,14),(44,3,20),(60,4,26),(80,6,32),(106,9,38),(142,13,44)], float)
G.VEILC = [(172,24,58),(196,38,74),(220,64,100),(142,16,46)]
bb.DENS = 1
RND = G.RND; RND.seed(8)
root = Bone("morceaux", None, (0,0,0))
def piece(n): return Bone(n, root, (0,0,0))
def hg(base=2.4, rim=.7, hot=0.0): f = goo(seedn(), base, rim, hot); f.high = True; return f
# ------------------------------------------------------------------ boule
def rounded(b, nm, R, c, tag):
    """une pellicule arrondie : six faces et douze biseaux, sans aucune face interieure"""
    k = 0
    for n in [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]+[(x,y,0) for x in (1,-1) for y in (1,-1)]+[(x,0,z) for x in (1,-1) for z in (1,-1)]+[(0,y,z) for y in (1,-1) for z in (1,-1)]:
        m = np.array(n, float); edge = np.abs(m).sum() > 1; m /= np.linalg.norm(m); d = (R+c)/2*math.sqrt(2) if edge else R; s = (R-c)*math.sqrt(2)
        w, hh = (2*c, 2*c) if not edge else ((s, 2*c) if n[1] == 0 else (2*c, s)); k += 1
        yaw = deg(math.atan2(-m[0], -m[2])) if abs(m[1]) < .99 else 0; film(b, f"{nm}{k}", (-w/2,-hh/2,-d-.4), (w/2,hh/2,-d+.4), "n", (deg(math.asin(max(-1,min(1,m[1])))),yaw,0), (0,0,0), f"{tag}{k}")
def shine(b, nm, at, size, rot): x, y, z = at; w, hh = size; film(b, nm, (x-w/2,y-hh/2,z-.3), (x+w/2,y+hh/2,z+.3), "nsewud", rot, (0,0,0), "reflet"+nm)["shine"] = True
b = piece("boule"); box(b, "coeur", (-7,-7,-7), (7,7,7), hg(2.6,.9,.3)); box(b, "croix1", (-9,-5,-5), (9,5,5), hg(3.0,.9,.4)); box(b, "croix2", (-5,-9,-5), (5,9,5), hg(3.0,.9,.4)); box(b, "croix3", (-5,-5,-9), (5,5,9), hg(3.0,.9,.4))
rounded(b, "voile_boule", 12.5, 8, "b"); shine(b, "r1", (-4,4,-13), (4,3), (0,0,0)); shine(b, "r2", (3,3,-13), (4,3), (90,0,0)); shine(b, "r3", (-1,5,-13), (2,2), (0,-90,0)); shine(b, "r4", (1,4,-13), (3,2), (0,90,0))
b = piece("goutte"); box(b, "g1", (-2.5,-5,-2.5), (2.5,4,2.5), hg(3.6,1,.9)); box(b, "g2", (-1.5,4,-1.5), (1.5,8,1.5), hg(3.4,1,.4)); film(b, "voile_goutte", (-3.8,-6.4,-3.8), (3.8,5.4,3.8), "nsewud")
# ------------------------------------------------------------------ brume : des amas de trois cubes
for v in range(5):
    b = piece(f"bouffee{v}")
    for i, (s, d) in enumerate([(RND.uniform(13,16),0),(RND.uniform(9,11),7),(RND.uniform(7,10),8)]):
        a = RND.uniform(0,6.28); x, y, z = d*math.cos(a), RND.uniform(-3,5) if i else 0, d*math.sin(a); box(b, f"bouffee{v}_{i}", (x-s/2,y-s*.42,z-s/2), (x+s/2,y+s*.42,z+s/2), veil(500+v*7+i), (RND.uniform(-14,14),RND.uniform(0,90),RND.uniform(-14,14)), (x,y,z), glow=3, tile=f"bouffee{v}_{i}", dens=.7)
b = piece("bulle"); rounded(b, "voile_bulle", 5, 3.2, "u"); shine(b, "r5", (-1.4,1.6,-5.4), (2,2), (0,0,0)); shine(b, "r6", (1,1.4,-5.4), (2,2), (90,30,0)); shine(b, "r7", (0,1.6,-5.4), (2,1.5), (0,120,0))
# ------------------------------------------------------------------ nappe : dalles qui se raccordent, murs qui coulent, pellicule
T = 8; PX = 8; W = T*PX; GR = np.random.RandomState(4).rand(3, 16, 16)
def tnoise(x, y, n, k):
    """bruit doux qui se raccorde : n cases sur toute la nappe"""
    u, v = x/W*n, y/W*n; i, j = int(math.floor(u)), int(math.floor(v)); fu, fv = u-i, v-j; fu, fv = fu*fu*(3-2*fu), fv*fv*(3-2*fv); g = lambda a, b_: GR[k][a%n][b_%n]
    return (g(i,j)*(1-fu)+g(i+1,j)*fu)*(1-fv)+(g(i,j+1)*(1-fu)+g(i+1,j+1)*fu)*fv
def pond(px, py):
    wx, wy = px+9*(tnoise(px,py,4,1)-.5), py+9*(tnoise(px,py,4,2)-.5); v = .75*tnoise(wx,wy,3,0)+.25*tnoise(wx,wy,7,1); q = (v*4.2)%1; e = min(q, 1-q)
    if e < .07: return EDGE2 if h(px//2,py//2,3) > .25 else EDGE
    if h(px,py,17) > .997: return SPOT
    c = G.DK[int(max(0,min(5,round(.3+4.4*v+.35*(h(px//2,py//2,5)-.5)))))]; return tuple(c*1.12) if q > .5 else tuple(c)
def tile_paint(i, j): return lambda f, a, b_, p, w: pond(i*PX+int(p[0]*PX), j*PX+int(p[2]*PX))
for i in range(T):
    for j in range(T): b = piece(f"dalle{i}_{j}"); c = box(b, f"dalle{i}_{j}", (-8,-1,-8), (8,0,8), tile_paint(i,j), dens=PX/16); c["skip"] = ["north","south","east","west","down"]
def small(seed): return lambda f, a, b_, p, w: EDGE if h(a,b_,seed) > .86 else tuple(G.DK[int(1+3.4*h(a,b_,seed+1))])
for v in range(4): b = piece(f"carreau{v}"); c = box(b, f"carreau{v}", (-8,-1,-8), (8,0,8), small(60+v), dens=.25); c["skip"] = ["north","south","east","west","down"]
def wall(seed):
    def f(face, a, b_, p, w):
        n = 3+7*h(a, seed+FACES.index(face)*5, 9)
        if b_ < 1: return EDGE if h(a//2,seed,2) > .3 else HOT
        if b_ < n-1: return tuple(np.array((196,20,48))*(1-b_/24)) if h(a, b_//2, seed) > .3 else (158,14,44)
        if b_ < n: return EDGE
        return tuple(G.DK[int(1+2*h(a//2, b_//4, seed+7))])
    return f
for v in range(4): b = piece(f"mur{v}"); c = box(b, f"mur{v}", (-8,-28,-8), (8,0,8), wall(40+v*11), dens=.5); c["skip"] = ["up","down"]
def sheet(seed): return lambda f, a, b_, p, w: (255,190,200) if seed == 91 and (a,b_) == (5,2) else (255,60,80) if h(a//2,b_//2,seed+1) > .975 else (190,10,36)
for v in range(4): b = piece(f"pellicule{v}"); c = box(b, f"voile_nappe{v}", (-8,-.5,-8), (8,0,8), sheet(90+v), tile=f"voile_nappe{v}", glow=3, dens=.5); c["skip"] = ["north","south","east","west","down"]
ALL = []
def coll(b):
    ALL.append(b)
    for i in b.items:
        if isinstance(i, Bone): coll(i)
coll(root)
# ------------------------------------------------------------------ mises en scene (memes formules que client/VenomBits.java) ; en pixels, 16 = un bloc
def smooth(k): k = max(0., min(1., k)); return k*k*(3-2*k)
def Q(R):
    e = [rad(v) for v in euler(R)]; cx, sx, cy, sy, cz, sz = (f(v/2) for v in e for f in (math.cos, math.sin)); cx, sx, cy, sy, cz, sz = math.cos(e[0]/2), math.sin(e[0]/2), math.cos(e[1]/2), math.sin(e[1]/2), math.cos(e[2]/2), math.sin(e[2]/2)
    return [sx*cy*cz-cx*sy*sz, cx*sy*cz+sx*cy*sz, cx*cy*sz-sx*sy*cz, cx*cy*cz+sx*sy*sz]
class Swarm:
    def __init__(s): s.l = []
    def add(s, bone, p, R=np.eye(3), k=(1,1,1), model="bits", sub=None): s.l.append([model, bone, [float(x) for x in p], Q(R), [max(.0005,float(x)) for x in (k if hasattr(k,"__len__") else (k,k,k))], sub or {}])
def pond_disc(S, R, n, height, y0=0, film_=True, fine=False):
    """un disque de n carreaux de rayon ; height(r de 0 a 1, x, z) en pixels, ou None si le carreau est sec"""
    k = R/n; s = k/16
    hs = {}
    for i in range(-n-1, n+2):
        for j in range(-n-1, n+2):
            r = math.hypot(i, j)/n; rough = .94+.10*h(i+50, j+50, 21)
            if r <= rough:
                v = height(r, i*k, j*k)
                if v is not None: hs[(i,j)] = v
    for (i,j), v in hs.items():
        S.add(f"carreau{(i*3+j*5)%4}" if fine else f"dalle{i%8}_{j%8}", (i*k,y0+v,j*k), k=(s*1.02,1,s*1.02)); low = min(hs.get(q, -99) for q in ((i+1,j),(i-1,j),(i,j+1),(i,j-1)))
        if v-low > .06: S.add(f"mur{(i*7+j*3)%4}", (i*k,y0+v,j*k), k=(s,min(1,(v+2)/28) if low < -50 else min(1.4,(v-low+1)/28),s))
        if film_: S.add(f"pellicule{(i*5+j)%4}", (i*k,y0+v+2.2,j*k), k=(s,1,s))
def ball(S, t, at, size, trail):
    """la boule et sa trainee : trail(age) donne ou elle etait"""
    w = 1+.10*math.sin(t*.9); S.add("boule", at, Ry(t*20)@Rx(t*28), (size*w,size/w,size*w))
    for i in range(1, 9):
        p = np.array(trail(i*.75)); f = 1-i/9.5; S.add(f"bouffee{i%5}", p+np.array([0,i*.5,0]), Ry(i*50+t*6), size*(.35+.70*f))
        if i%2 == 0: S.add("goutte", p+np.array([5*math.sin(i*2.1),-2-i*1.1,5*math.cos(i*1.7)])*size*1.4, Rz(20*math.sin(i+t*.3)), size*(.4+.7*f))
def splash(S, t, at, size, life=34):
    """l'eclat : une couronne de gouttes, une flaque, quelques bouffees"""
    at = np.array(at, float); g = smooth((t+1)/5)*smooth((life-t)/9); pond_disc(S, 22*size*max(.05,g), 4, lambda r,x,z: 1.2+2.2*size*(1-r)+.8*math.sin(r*5-t*.5), at[1], fine=True) if g > .02 else None
    for e in S.l[:]:
        if e[1].startswith(("carreau","mur","pellicule")) and "_p" not in e[5]: e[2][0] += at[0]; e[2][2] += at[2]; e[5]["_p"] = 1
    for i in range(11):
        if t > 17: break
        a = i*2.399+.4*h(i,3); v = (1.3+1.4*h(i,5))*size; up = (3.4+2.4*h(i,7))*size; p = at+np.array([math.cos(a)*v*t*1.5, up*t-.36*t*t*size, math.sin(a)*v*t*1.5])
        if p[1] > at[1]-2: S.add("goutte", p, Ry(-deg(a))@Rz(-(up-.72*t*size)*9+0), size*1.35*(1-t/24))
    for i in range(6):
        u = (t+1)/26+i*.05
        if u < 1: a = i*1.05+.5; S.add(f"bouffee{i%5}", at+np.array([math.cos(a)*(6+20*u)*size,(5+24*u)*size,math.sin(a)*(6+20*u)*size]), Ry(i*60+t*4), size*.95*math.sin(math.pi*min(1,u))**.6)
def mist(S, t, R, n, top, grow, skull_=False):
    """un nuage qui roule : chaque amas monte, tourne autour du centre, gonfle puis se dissipe"""
    for i in range(n):
        u = (i*.618+t*.0085)%1; q = math.sqrt((i+.5)/n); a = i*2.399+t*.020*(1.35-.6*q); r = R*q*(.78+.30*u); y = (6+top*(1-.62*q*q)*u)*grow; w = math.sin(math.pi*u)**.6*(1.5+.9*h(i,2)+.35*(1-q))*grow; front = max(0, -math.sin(a))**2*smooth((y/top-.12)/.2)*smooth((1-q)/.25) if skull_ else 0; w *= 1-.85*front
        S.add(f"bouffee{i%5}", (math.cos(a)*r*grow, y, math.sin(a)*r*grow), Ry(deg(t*.018*(1 if i%2 else -1))+i*37), w*R/64)
def cloud(t, R=64, life=160):
    S = Swarm(); g = smooth((t+3)/14)*smooth((life-t)/14); mist(S, t, R, 58, 56, g, True)
    s = smooth((t-6)/14)*smooth((life-6-t)/12); beat = (t-10)%20; snap = smooth((beat-12)/5)*(1-smooth((beat-18.4)/1.6)) if t > 8 else 0
    if s > .01: k = R/64*.80; S.add("tete", (0,(-50+110*s)*R/64+2*math.sin(t*.09),0), Ry(24*math.sin(t*.05))@Rx(8+5*math.sin(t*.07)-14*snap), k*(.6+.4*s), "giant", {"machoire":[-6-30*snap,0,0]})
    return S.l
def tentacle(S, base, face_, t, e, k, phase):
    """une queue de l'hydre qui sort de la nappe, ondule et se recourbe ; face_ : direction vers l'exterieur"""
    import venomhydra as H
    out = np.array([math.cos(face_),0,math.sin(face_)]); side = np.array([-math.sin(face_),0,math.cos(face_)]); pts = [np.array(base, float)]; lash = max(0, math.sin(t*.115+phase))**3
    for i in range(H.TAIL):
        u = (i+1)/H.TAIL; bend = u*(.55+1.25*lash)*(1.1-.2*math.sin(t*.09+phase)); sway = .55*u*math.sin(t*.13-i*.55+phase*2)
        d = nrm(np.array([0,math.cos(bend),0])+out*math.sin(bend)+side*sway); pts.append(pts[-1]+d*H.RESTQ[0][i]*k*(.35+.65*e))
    for i, (o, R, L) in enumerate(H.tube(pts)): S.add(f"queue0_{i}", o, R, (k*(.5+.5*e), L/H.RESTQ[0][i], k*(.5+.5*e)), "hydra")
def nrm(v): return v/np.linalg.norm(v)
def pool(t, R=112, life=130):
    S = Swarm(); g = min(1,(t+1)/14)*min(1,(life-t)/10); amp = 25*(1-smooth((t-11)/9)); w2 = ((t-24)%40)/28 if t > 24 else 9
    def height(r, x, z):
        if r > g*1.02: return None
        v = 1.8+.8*math.sin(r*13-t*.24)+.6*math.sin(x*.09+t*.13)*math.cos(z*.08-t*.11)+1.6*smooth((r-.86)/.1)
        if amp > .1: v += amp*math.exp(-((r-(t+1)/14*.96)/.10)**2)
        if w2 < 1.1: v += 9*(1-.55*w2)*math.exp(-((r-w2)/.06)**2)
        return v
    pond_disc(S, R, 14, height)
    for i in range(6):
        e = smooth((t-10-i*2)/11)*smooth((life-6-t)/10)
        if e > .02: a = i*math.pi/3+.35; r = R*(.60+.10*h(i,4)); tentacle(S, (math.cos(a)*r,-4,math.sin(a)*r), a, t, e, .30+.07*h(i,6), i*1.9)
    for i in range(14):
        c = (t+i*5.3)/34; n = int(c); u = c-n; a = 6.283*h(i,n,1); r = R*g*.9*math.sqrt(h(i,n,2))
        if t > 12 and u < .9: S.add("bulle", (math.cos(a)*r,2+3*u,math.sin(a)*r), Ry(i*40), (.35+.75*h(i,3))*smooth(u*1.5)*g)
    for i in range(26):
        u = (i*.618+t*.010)%1; a = i*2.399+t*.006; r = R*g*(.80+.34*u); S.add(f"bouffee{i%5}", (math.cos(a)*r,3+9*u,math.sin(a)*r), Ry(i*40+t), math.sin(math.pi*u)**.6*(.75+.6*h(i,8))*g)
    return S.l
if __name__ == "__main__":
    G.clear_alpha()
    for t, fs in TILES.items():
        for im in fs.values():
            if t.startswith("voilereflet"): im[...] = (255,206,214,235)
            elif t.startswith("bouffee"): im[..., 3] = 138
            elif t.startswith("voile_nappe"): im[..., 3] = (im[..., 3]*1.15).clip(0,255).astype(np.uint8)
    A, POS = pack(512); export(root, "morceaux_poison", (A, POS)); print(len(CUBES), "cubes", len(ALL), "os, texture", A.shape)
    if len(sys.argv) > 1 and sys.argv[1] != "essai": write_game(sys.argv[1], "venom_bits", ALL, A, POS)
