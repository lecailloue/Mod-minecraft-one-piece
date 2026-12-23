"""Le geant de poison (fruit du poison) : demon rouge gluant de 20 blocs. Dessine le modele, sa texture et sa texture de lueur.
Usage : python3 tools/venomgiant.py [src/main/resources]  -> geant_poison.bbmodel, et le modele lu par le jeu. Avant = -Z, droite = +X."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bb
from bb import *
bb.DENS = 0.5
import random
RND = random.Random(12)
DK = np.array([(34,2,20),(50,3,28),(70,4,36),(94,5,42),(124,8,46),(158,12,48)], float)
EDGE, EDGE2, HOT, SPOT = (236,28,52), (178,14,46), (255,82,86), (255,176,190)
PINKB = np.array((206,74,134), float)
VEILC = [(186,72,134),(208,92,152),(226,118,172),(166,58,118)]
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
root = Bone("geant", None, (0,0,0)); body = Bone("corps", root, (0,40,0))
# ------------------------------------------------------------------ tronc
def section(y):
    pts = [(0,60,46),(26,54,41),(60,46,33),(110,42,29),(150,46,32),(178,56,37),(215,62,42),(250,46,36)]
    for (y0,a0,b0),(y1,a1,b1) in zip(pts, pts[1:]):
        if y <= y1: k = (y-y0)/(y1-y0); return a0+(a1-a0)*k, b0+(b1-b0)*k
    return pts[-1][1:]
for i, (y0, y1) in enumerate([(0,28),(24,62),(58,104),(98,152),(146,184)]):
    a, c = section((y0+y1)/2)
    box(root if i == 0 else body, f"tronc{i+1}a", (-a+4,y0,-c*.7), (a-4,y1,c*.7), goo(seedn(), 1.2, .1))
    box(root if i == 0 else body, f"tronc{i+1}b", (-a*.7,y0+1,-c+4), (a*.7,y1-1,c-4), goo(seedn(), 1.2, .1))
box(body, "torse_a", (-54,176,-28), (54,236,34), goo(seedn(), 1.3, .1)); box(body, "torse_b", (-40,180,-38), (40,240,40), goo(seedn(), 1.3, .1))
box(body, "bosse", (-42,232,-24), (42,256,36), goo(seedn(), 1.7, .4)); box(body, "bosse_dos", (-26,238,4), (26,264,40), goo(seedn(), 1.9, .4))
def plank(b, nm, phi, ytop, hh, w, d, base, rim, hot, out=0.0, yref=None):
    """une planche de matiere plaquee sur le corps, dans la direction phi (0 = avant), inclinee comme la paroi"""
    a, c = section(ytop); a2, c2 = section(max(0, ytop-hh)); s, co = math.sin(phi), -math.cos(phi)
    top = np.array([s*(a+out), ytop, co*(c+out)]); low = np.array([s*(a2+out), ytop-hh, co*(c2+out)])
    nrm = np.array([s/a, 0, co/c]); nrm /= np.linalg.norm(nrm); yaw = deg(math.atan2(-nrm[0], -nrm[2]))
    lean = deg(math.atan2(np.dot(low-top, nrm), hh)); L = np.linalg.norm(low-top)
    x, y, z = top
    # bloc construit droit, vers le bas depuis le haut, epaisseur le long de z (avant), puis tourne
    box(b, nm, (x-w/2, y-L, z-d/2), (x+w/2, y, z+d/2), goo(seedn(), base, rim, hot), (lean, yaw, 0), (x,y,z), f"pl{w}_{d}_{int(L/6)}_{RND.randrange(3)}_{int(hot*10)}_{int((ytop-hh)/8) if ytop-hh < 46 else 'h'}{int(ytop/8) if ytop-hh < 46 else ''}")
k = 0
for row, (yt, n, hs) in enumerate([(32,18,(28,36)),(64,16,(40,56)),(104,14,(50,70)),(146,14,(54,76)),(184,14,(50,72))]):
    for i in range(n):
        phi = (i+RND.uniform(-.25,.25)+.5*(row%2))/n*2*math.pi; k += 1; y = yt+RND.uniform(-9,9)
        plank(root if row == 0 else body, f"plaque{k}", phi, y, min(y-1, RND.uniform(*hs)), RND.choice((16,20,24)), 8, RND.uniform(1.0,2.6), RND.uniform(.02,.3), 0, RND.uniform(-2,3))
for i in range(40):  # coulures vives du tronc
    y = RND.uniform(70,182); plank(body, f"coulure{i+1}", (i/40)*2*math.pi+RND.uniform(-.1,.1), y, RND.uniform(22,56), RND.choice((7,9,12)), 6, 2.9, .95, .55, 6)
for row, (yt, n, hs, hot) in enumerate([(252,17,(30,44),0),(236,18,(38,56),.05),(206,18,(34,60),.25)]):  # poitrail et epaules
    for i in range(n):
        phi = (i+RND.uniform(-.25,.25)+.5*(row%2))/n*2*math.pi; k += 1
        plank(body, f"plaque{k}", phi, yt+RND.uniform(-6,6), RND.uniform(*hs), RND.choice((14,17,20)), 9, RND.uniform(1.5,3.1), RND.uniform(.2,.6), hot, RND.uniform(0,4))
for i in range(26):  # grandes coulures qui pendent du poitrail
    y = RND.uniform(182,226); hh = RND.uniform(26,58); phi = RND.uniform(-1.75,1.75)+(math.pi if i%3 == 0 else 0)
    a, c = section(200); s, co = math.sin(phi), -math.cos(phi); x, z = s*(a+5), co*(c+5); w = RND.choice((7,8,10))
    box(body, f"goutte{i+1}", (x-w/2,y-hh,z-w/2), (x+w/2,y,z+w/2), goo(seedn(), 3.2, 1.0, .95), (0, deg(math.atan2(-s,-co)), 0), (x,y,z), f"gt{w}_{int(hh/6)}_{RND.randrange(2)}")
# ------------------------------------------------------------------ cornes et boudins
def tube(b, nm, pts, w0, w1, base=2.6, rim=.8, hot=0, tip=False, tile=None):
    pts = [np.array(p, float) for p in pts]; n = len(pts)-1
    for i in range(n):
        d = pts[i+1]-pts[i]; L = np.linalg.norm(d); u = d/L; w = w0+(w1-w0)*(i/max(1,n-1)) if n > 1 else w0; o = pts[i]
        # +Y local -> u
        rx = math.asin(max(-1,min(1,u[2]))); rz = math.atan2(-u[0], u[1])
        box(b, f"{nm}_{i+1}", (o[0]-w/2,o[1]-w*.12,o[2]-w/2), (o[0]+w/2,o[1]+L+w*.12,o[2]+w/2), goo(seedn(), base+i*.35, rim, hot), (deg(rx),0,deg(rz)), o, (tile or nm)+f"_{i+1}")
# ------------------------------------------------------------------ tete
box(body, "cou", (-20,216,-58), (20,250,-18), goo(seedn(), 1.6, .3)); box(body, "cou_dessus", (-26,240,-44), (26,262,-10), goo(seedn(), 2.0, .5))
head = Bone("tete", body, (0,240,-44))
def skull(face, a, b, p, w):
    c = goo_skull(face, a, b, p, w)
    if face == "north":
        x, y = abs(w[0]), w[1]
        r = math.hypot(x-12, (y-246)*1.02)
        if r < 7.4: return (10,3,8)
        if r < 9.2: return HOT if h(a,b,3) > .5 else EDGE
        ny = y-226
        if 0 < ny < 9 and x < 4.4*(1-ny/9.5): return (10,3,8)
        if -1.2 < ny < 10.6 and x < 6.4*(1-ny/12): return EDGE
        if y > 256 and x < 14 and h(a//3, b//3, 77) > .7: return DK[4]
    return c
goo_skull = goo(4242, 2.9, .85); goo_skull.size = (52,50,46)
box(head, "crane", (-26,222,-86), (26,272,-40), skull, dens=1.0); box(head, "crane_dos", (-22,226,-44), (22,268,-26), goo(seedn(), 2.2, .5))
box(head, "front", (-20,268,-80), (20,277,-38), goo(seedn(), 2.8, .8)); box(head, "pommettes", (-21,212,-85), (21,224,-46), goo(seedn(), 3.0, .9), dens=1.0)
for s in (1,-1): box(head, "tempe"+("_d" if s > 0 else "_g"), (s*24,232,-72), (s*30,266,-44), goo(seedn(), 2.6, .8), tile="tempe", mirror=s < 0)
def drip(b, nm, x, z, ytop, hh, w, hot=1.0, pink=False):
    pt = goo(seedn(), 3.4, 1.0, hot)
    if pink: pt = lambda face,a,b_,p,w_: (236,128,160) if h(a,b_,5) > .4 else (214,86,128)
    box(b, nm, (x-w/2,ytop-hh,z-w/2), (x+w/2,ytop,z+w/2), pt, tile=f"dr{w}_{int(hh)}_{int(pink)}", dens=1.0)
for i, (x, hh, pk) in enumerate([(-18,17,0),(-12.5,11,0),(-7,15,1),(-1.5,10,1),(4,16,1),(9.5,10,0),(14.5,15,0),(19,10,0)]): drip(head, f"dent_haut{i+1}", x, -83, 214, hh, 5, pink=bool(pk))
for i, (x, z, y, hh) in enumerate([(27,-60,240,34),(-27,-64,246,44),(28,-46,232,26),(-28,-48,230,30),(22,-84,226,20),(-23,-84,222,16)]): drip(head, f"bave{i+1}", x, z, y, hh, 6)
box(head, "gosier", (-14,188,-70), (14,214,-48), lambda *q: (22,2,14) if h(q[1],q[2],9) > .3 else (34,3,20), dens=.5)
jaw = Bone("machoire", head, (0,214,-50)); jaw.rot = [-8,0,0]
box(jaw, "machoire", (-15,176,-82), (15,186,-50), goo(seedn(), 3.2, 1.0, .5), dens=1.0); box(jaw, "menton", (-10,170,-81), (10,177,-58), goo(seedn(), 3.0, 1.0, .8), dens=1.0)
for s in (1,-1):
    n = "_d" if s > 0 else "_g"
    box(jaw, "joue"+n, (s*13,180,-70), (s*18,216,-52), goo(seedn(), 2.6, 1.0, .3), tile="joue", mirror=s < 0, dens=1.0); drip(jaw, "filet"+n, s*14.5, -78, 214, 30, 3.5)
for i, (x, hh) in enumerate([(-11.5,9),(-6,14),(0,9),(5.5,13),(11,8)]): box(jaw, f"dent_bas{i+1}", (x-2.2,185,-82), (x+2.2,185+hh,-77.5), goo(seedn(), 3.6, 1.0, .9), dens=1.0)
for i, (x, hh) in enumerate([(-8,14),(2,24),(9,12)]): drip(jaw, f"bave_menton{i+1}", x, -76, 171, hh, 5)
tube(head, "corne_milieu", [(0,274,-66),(1,290,-70),(-2,306,-70),(-7,316,-74)], 15, 8)
tube(head, "corne_nuque", [(6,272,-40),(8,290,-34),(5,302,-32)], 12, 7)
for s in (1,-1):
    n = "_d" if s > 0 else "_g"
    tube(head, "corne_grande"+n, [(s*18,266,-58),(s*34,276,-56),(s*46,286,-56),(s*49,302,-58),(s*45,316,-60)], 17, 8)
    tube(head, "corne_petite"+n, [(s*14,274,-54),(s*21,289,-52),(s*(24 if s > 0 else 19),(304 if s > 0 else 296),-54)], 11, 6)
# ------------------------------------------------------------------ pellicule transparente
RND.seed(55); ROWS = [(258,30),(228,44),(184,48),(136,48),(88,46),(42,42)]
for row, (yt, hh) in enumerate(ROWS):
    n = 14
    for i in range(n):
        phi = (i+.5*(row%2))/n*2*math.pi; s, co = math.sin(phi), -math.cos(phi); (a, c), (a2, c2) = section(yt), section(yt-hh); a, c, a2, c2 = a+13, c+13, a2+13, c2+13
        if row == 0: a, c = a-12, c-10
        top, low = np.array([s*a,yt,co*c]), np.array([s*a2,yt-hh,co*c2]); nrm = np.array([s/a,0,co/c]); nrm /= np.linalg.norm(nrm); yaw = deg(math.atan2(-nrm[0],-nrm[2])); lean = deg(math.atan2(np.dot(low-top,nrm),hh)); L = np.linalg.norm(low-top)
        w = max(math.dist((math.sin(phi+q*math.pi/n)*A_, -math.cos(phi+q*math.pi/n)*C_), (math.sin(phi-q*math.pi/n)*A_, -math.cos(phi-q*math.pi/n)*C_)) for q in (1,) for A_, C_ in ((a,c),(a2,c2)))+.6
        x, y, z = top; film(root if row == 5 else body, f"voile_{row}_{i+1}", (x-w/2,y-L,z-.5), (x+w/2,y,z+.5), "n", (lean,yaw,0), (x,y,z), f"_{row}_{int(w)}_{RND.randrange(3)}")
film(body, "voile_haut", (-46,240,-30), (46,263,44), "u")
for i in range(16):
    phi = RND.uniform(0,2*math.pi); yt = RND.choice((228,184,184,136)); a, c = section(yt-30); x, z = math.sin(phi)*(a+13), -math.cos(phi)*(c+13); w = RND.choice((8,10,13)); hh = RND.uniform(24,52)
    film(body, f"voile_goutte{i+1}", (x-w/2,yt-30-hh,z-w/2), (x+w/2,yt-24,z+w/2), "nsewd", (0,deg(math.atan2(-math.sin(phi),math.cos(phi))),0), (x,yt,z), f"_g{w}_{int(hh/9)}")
film(head, "voile_crane", (-30,218,-91), (30,281,-24), "nsewu", eyes=True)
for i, (x, hh) in enumerate([(-26,22),(-15,12),(24,30),(14,10)]): film(head, f"voile_bave{i+1}", (x-4,218-hh,-91), (x+4,220,-84), "nsewd")
# ------------------------------------------------------------------ fumee rose de la bouche, brume du sol
def veil(seed): return lambda face,a,b,p,w: VEILC[int(min(3,max(0,1.1+1.6*h(a//4,b//4,seed+FACES.index(face)*3)+(p[1]-.5)*1.2)))]
# en jeu, chaque bouffee parcourt la colonne et chaque nuage s'etale, en boucle (VenomRenderer) ; ici ils sont poses au repos
def column(u): return np.array([-29-34*u-9*math.sin(u*7.5), 208+128*u, -84+16*u+5*math.sin(u*6)])
def puff(u): return 21.0*(min(1, .45+u*2.6))*(1-.72*u)
for i in range(16):
    u = (i+.5)/16; sz = 16.0; x, y, z = column(u); b = Bone(f"fumee_{i+1}", head, (x,y,z)); q = puff(u)/2
    box(b, f"fumee_{i+1}", (x-q,y-q*.85,z-q), (x+q,y+q*1.15,z+q), veil(300+i), (0,i*23%50,8*math.sin(i)), (x,y,z), glow=2)
for i in range(26):
    phi = i/26*2*math.pi+RND.uniform(-.08,.08); r = RND.uniform(1.05,1.55); sz = RND.uniform(24,42); x, z = math.sin(phi)*62*r, -math.cos(phi)*52*r; b = Bone(f"brume_{i+1}", root, (x,0,z))
    box(b, f"brume_{i+1}", (x-sz/2,0,z-sz/2), (x+sz/2,sz*RND.uniform(.5,.95),z+sz/2), veil(400+i), (0,RND.uniform(0,80),0), (x,0,z), glow=2)
# ------------------------------------------------------------------ bras : construits droits vers le bas, plies par la pose
ARM = {}
for s in (1,-1):
    n = "_d" if s > 0 else "_g"; m = s < 0; X, Yb, Zb = s*60, 226, -10; RND.seed(77)
    def bx(b, nm, x0, x1, y0, y1, z0, z1, pt, rot=(0,0,0), org=None, dens=None):
        box(b, nm+n, (s*x0,y0,z0), (s*x1,y1,z1), pt, (rot[0],s*rot[1],s*rot[2]), None if org is None else (s*org[0],org[1],org[2]), nm, 0, dens, m)
    A = abs(X); up = Bone("bras"+n, body, (X,Yb,Zb)); lo = Bone("avant_bras"+n, up, (X,Yb-66,Zb)); ha = Bone("main"+n, lo, (X,Yb-112,Zb))
    bx(up, "epaule", A-24, A+22, Yb-22, Yb+20, Zb-24, Zb+24, goo(seedn(), 2.4, .7)); bx(up, "epaule_haut", A-18, A+15, Yb+16, Yb+28, Zb-18, Zb+18, goo(seedn(), 2.8, .8))
    bx(up, "bras", A-15, A+15, Yb-70, Yb-10, Zb-15, Zb+15, goo(seedn(), 1.7, .3)); bx(lo, "avant_bras", A-15, A+15, Yb-112, Yb-58, Zb-15, Zb+15, goo(seedn(), 1.9, .3))
    def sleeve(b, y0, y1, rr, cnt, tag, hot):
        for i in range(cnt):
            phi = (i+RND.uniform(-.2,.2))/cnt*2*math.pi; yt = RND.uniform(y0,y1); hh = RND.uniform(24,38); w = RND.choice((10,12,14)); x, z = A+math.sin(phi)*rr, Zb-math.cos(phi)*rr
            bx(b, f"{tag}{i+1}", x-w/2, x+w/2, yt-hh, yt, z-4, z+4, goo(seedn(), RND.uniform(2.0,3.4), .75, hot), (0, -deg(phi), 0), (x,yt,z))
    sleeve(up, Yb-8, Yb+4, 24, 11, "gaine_haut", 0); sleeve(up, Yb-40, Yb-24, 18, 9, "gaine_bras", .1); sleeve(lo, Yb-64, Yb-54, 18, 9, "gaine_coude", .15); sleeve(lo, Yb-84, Yb-74, 18, 9, "gaine_poignet", .3)
    for i in range(6):
        phi = RND.uniform(0,6.28); yt = Yb-RND.uniform(14,80); x, z = A+math.sin(phi)*22, Zb-math.cos(phi)*22; b = up if yt > Yb-58 else lo
        bx(b, f"goutte_bras{i+1}", x-3.5, x+3.5, yt-RND.uniform(22,40), yt, z-3.5, z+3.5, goo(seedn(), 3.4, 1.0, .95))
    P = Yb-112
    for i, (x, yt, hh, w) in enumerate([(-15,8,24,13),(-1,14,30,14),(14,9,22,13),(21,2,20,9)]): bx(ha, f"dos_main{i+1}", A+x-w/2, A+x+w/2, P+yt-hh, P+yt, Zb-23, Zb-17, goo(seedn(), RND.uniform(2.2,3.4), .8, .15))
    for i, (x, z, hh) in enumerate([(-22,4,26),(23,8,20),(4,20,24)]): bx(ha, f"goutte_main{i+1}", A+x-3.5, A+x+3.5, P-22-hh, P-14, Zb+z-3.5, Zb+z+3.5, goo(seedn(), 3.4, 1.0, .95))
    bx(ha, "paume", A-24, A+24, P-24, P+6, Zb-19, Zb+19, goo(seedn(), 2.6, .8)); bx(ha, "paume_haut", A-18, A+18, P+2, P+14, Zb-17, Zb+17, goo(seedn(), 2.4, .8))
    for i, (fx, fz, az, ax_) in enumerate([(-20,-8,-44,4),(-7,-14,-14,16),(8,-14,14,16),(21,-6,46,4),(-4,14,-6,-30)]):
        o = (s*(A+fx),P-18,Zb+fz); f1 = Bone(f"doigt{i+1}"+n, ha, o); f1.rot = [ax_,0,s*az]
        bx(f1, f"doigt{i+1}", A+fx-8, A+fx+8, P-18-24, P-16, Zb+fz-8, Zb+fz+8, goo(seedn(), 2.7, .9, .1))
        o2 = (s*(A+fx),P-40,Zb+fz); f2 = Bone(f"griffe{i+1}"+n, f1, o2); f2.rot = [-ax_*1.5,0,-s*az*1.15]
        bx(f2, f"griffe{i+1}", A+fx-7, A+fx+7, P-40-24, P-38, Zb+fz-7, Zb+fz+7, goo(seedn(), 3.1, 1.0, .5)); bx(f2, f"ongle{i+1}", A+fx-3.5, A+fx+3.5, P-64-RND.uniform(8,16), P-62, Zb+fz-3.5, Zb+fz+3.5, goo(seedn(), 3.6, 1.0, 1.0))
        film(f1, f"voile_doigt{i+1}"+n, (s*(A+fx-11),P-44,Zb+fz-11), (s*(A+fx+11),P-14,Zb+fz+11), "nsew", tile=f"doigt{i+1}", mirror=m); film(f2, f"voile_griffe{i+1}"+n, (s*(A+fx-10),P-68,Zb+fz-10), (s*(A+fx+10),P-38,Zb+fz+10), "nsewd", tile=f"griffe{i+1}", mirror=m)
    def fl(b, nm, x0, x1, y0, y1, z0, z1, faces): film(b, "voile_"+nm+n, (s*x0,y0,z0), (s*x1,y1,z1), faces, tile=nm, mirror=m)
    fl(up, "epaule", A-29, A+28, Yb-34, Yb+32, Zb-29, Zb+29, "nsewud"); fl(up, "bras", A-25, A+25, Yb-64, Yb-34, Zb-25, Zb+25, "nsew"); fl(lo, "avant_bras", A-24, A+24, Yb-106, Yb-58, Zb-24, Zb+24, "nsewu")
    fl(ha, "main", A-29, A+29, P-28, P+18, Zb-26, Zb+24, "nsewud")
    for i, (x, z, w, hh, b, yt) in enumerate([(-20,-20,10,30,up,Yb-30),(18,-22,9,40,up,Yb-34),(16,20,11,34,up,Yb-32),(-18,-19,9,30,lo,P-2),(20,16,10,36,lo,P-2),(24,-10,9,26,ha,P-26),(-22,12,10,30,ha,P-26)]): fl(b, f"goutte{i+1}", A+x-w/2, A+x+w/2, yt-hh, yt+2, Zb+z-w/2, Zb+z+w/2, "nsewd")
    up.aim(Ry(s*8)@Rx(16)@Rz(s*34)); lo.aim(Ry(s*4)@Rx(30)@Rz(s*6)); ha.aim(Rx(12)@Rz(s*2)); ARM[s] = (up, lo, ha)
    # ---- ailes : une voute en escalier, dentelee de coulures
    RND.seed(99); w1 = Bone("aile"+n, body, (s*36,240,24)); w2 = Bone("aile_bout"+n, w1, (s*88,270,30))
    cols = 14
    TOP = [(0,252),(.12,272),(.28,292),(.42,300),(.56,298),(.7,288),(.85,274),(1,258)]; LOW = [(0,226),(.15,246),(.3,262),(.45,268),(.6,266),(.75,258),(.9,244),(1,228)]
    def at(tab, k):
        for (a0,v0),(a1,v1) in zip(tab, tab[1:]):
            if k <= a1: return v0+(v1-v0)*(k-a0)/(a1-a0)
        return tab[-1][1]
    for i in range(cols):
        k = i/(cols-1); x0 = 36+i*9.2; top, low = at(TOP,k)+RND.uniform(-2,2), at(LOW,k)+RND.uniform(-5,4); b = w1 if x0 < 88 else w2; zz = 26+7*math.sin(k*2.6)
        bx(b, f"aile{i+1}", x0, x0+10.4, low, top, zz-5, zz+5, goo(seedn(), RND.uniform(1.4,2.4), .4)); bx(b, f"aile_os{i+1}", x0-.8, x0+11, top-8, top+4, zz-7, zz+7, goo(seedn(), 3.0, .85))
        if i in (2,4,5,7,9,11,13): bx(b, f"aile_goutte{i+1}", x0+1.5, x0+9, low-(RND.uniform(12,20) if i not in (5,9,13) else RND.uniform(26,36)), low+3, zz-4, zz+4, goo(seedn(), 3.2, 1.0, .9))
        film(b, f"voile_aile{i+1}"+n, (s*(x0-(3 if i == 0 else 0)),low-5,zz-10), (s*(x0+(9.2 if i < cols-1 else 14)),top+8,zz+10), "nsud"+("e" if i in (0,cols-1) else "")+("w" if i in (0,cols-1) else ""), tile=f"aile{i+1}", mirror=m)
    w1.rot = [-3, -s*5, s*5]; w2.rot = [0, -s*6, -s*4]
body.rot = [-3,0,0]; head.rot = [-4,0,0]
ball = Bone("boule", None, (0,0,0)); RND.seed(5)
box(ball, "boule_coeur", (-9,-9,-9), (9,9,9), goo(seedn(), 3.0, 1.0, .5)); box(ball, "boule_croix", (-11,-6,-6), (11,6,6), goo(seedn(), 3.2, 1.0, .6)); box(ball, "boule_croix2", (-6,-11,-6), (6,11,6), goo(seedn(), 3.2, 1.0, .6)); film(ball, "voile_boule", (-13,-13,-13), (13,13,13))
ALL = []
def coll(b):
    ALL.append(b)
    for i in b.items:
        if isinstance(i, Bone): coll(i)
coll(root); coll(ball)
if __name__ == "__main__":
    for t, fs in TILES.items():
        if t.startswith("voile"):  # ALPHA : pellicule 0.26, taches et bords plus denses
            for im in fs.values():
                R, G, B = (im[..., i].astype(int) for i in range(3)); im[..., 3] = np.where(R < 5, 0, np.where(G > 150, 210, np.where(G > 50, 120, np.where(R >= 235, 125, 66))))
        elif t.startswith(("fumee", "brume")):
            for im in fs.values(): im[..., 3] = 200 if t.startswith("fumee") else 150
    A, POS = pack(512)
    # la tete est dessinee grande puis reduite : plus de pixels sur le crane
    C = np.array([0, 236, -46.]); K = .84
    def shrink(b):
        b.pivot = C+(b.pivot-C)*K
        for i in b.items:
            if isinstance(i, Bone): shrink(i)
            else:
                for q in ("fr", "to", "origin"): i[q] = C+(np.array(i[q], float)-C)*K
    shrink(head); export(root, "geant_poison", (A, POS)); lo_, hi_ = bounds(root); print(len(CUBES), "cubes", len(ALL), "os, texture", A.shape, "blocs", ((hi_-lo_)/16).round(1))
    if len(sys.argv) > 1:
        r = lambda v: [round(float(x), 2) for x in v]; names = [b.name for b in ALL]; cubes = []
        for b in ALL:
            for c in b.items:
                if isinstance(c, Bone): continue
                uv = []
                for f in FACES:
                    
                    if f in c.get("skip", ()): uv.append(None); continue
                    x, y, w, hh = POS[(c["tile"], {"east":"west","west":"east"}.get(f, f) if c["mirror"] else f)]; uv.append([x+w, y, x, y+hh] if c["mirror"] else [x, y, x+w, y+hh])
                k = {"b": names.index(b.name), "f": r(c["fr"]), "t": r(c["to"]), "o": r(c["origin"]), "r": r(c["rot"]), "uv": uv}
                if c["glow"]: k["v"] = 1
                cubes.append(k)
        out = {"w": A.shape[1], "h": A.shape[0], "bones": [{"n": b.name, "p": names.index(b.parent.name) if b.parent else -1, "o": r(b.pivot), "r": r(b.rot)} for b in ALL], "cubes": cubes}
        json.dump(out, open(sys.argv[1]+"/assets/onepiecemod/zoan/venom_giant.json", "w"), separators=(",", ":"))
        Image.fromarray(A).save(sys.argv[1]+"/assets/onepiecemod/textures/entity/zoan_venom_giant.png")
