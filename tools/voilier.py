"""Le voilier : son plan (onepiece_voilier.txt, lu par ship/ShipPlan) et la lumiere de son modele.

Usage : python3 tools/dragonconvert.py <voilier_aventure.bbmodel> <texture> <glowmask> voilier
        python3 tools/voilier.py <voilier_points.json>
Les parois, les coffres, les couchettes et les echelles sont repris tels quels du fichier du createur. La lumiere est calculee une fois pour toutes :
pour chaque coin de face, la part de ciel qu'il voit et ce que lui donnent les neuf lanternes, a travers les parois.
"""
import ctypes, json, math, os, subprocess, sys, tempfile
import numpy as np
P = json.load(open(sys.argv[1])); RES = "src/main/resources/"; MODEL = RES+"assets/onepiecemod/zoan/voilier.json"
S = np.array(P["solides"], float); door, hatch = P["mobiles"]["porte"]["boite"], P["mobiles"]["trappe"]["boite"]
n = lambda v: " ".join(("%.4f" % x).rstrip("0").rstrip(".") if abs(x) > 1e-9 else "0" for x in v)
out = ["paroi "+n(b) for b in P["solides"]]+["porte "+n(door), "trappe "+n(hatch)]
out += ["porte_ouverte "+n([1.85, 2.25, 2.55, 2.15, 4.1875, 3.7]), "trappe_ouverte "+n([-.5625, 3.3, -1.95, .5625, 4.6, -1.3])]
out += ["coffre "+n(c["zone_clic"]) for c in P["coffres"]]
for b in P["lits"]: out += ["couchette "+n(b["zone_clic"]), "dormeur "+n(b["tete"]+b["reveil"])]
for e in P["echelles"]: out.append("echelle "+n(e["boite"]) if "boite" in e else "haubans "+n(e["bas"]+e["haut"]))
c = P["barre"]["centre"]; out += ["barre "+n([c[0]-.75, c[1]-.8, c[2]-.3, c[0]+.75, c[1]+.8, c[2]+.35]), "pilote "+n(P["barre"]["pilote"]),
        "coupee "+n(P["embarquement"]["pont"]), "nid "+n(P["echelles"][2]["arrivee"])]
# la peau de la coque : ce qui bute contre la terre
def half(y, z):
    k = (S[:, 1] <= y) & (S[:, 4] >= y) & (S[:, 2] <= z) & (S[:, 5] >= z); return float(np.abs(S[k][:, [0, 3]]).max()) if k.any() else 0
skin = set()
for y in (.1, .9, 1.7, 2.5, 3.3, 4.1):
    zs = [z for z in np.arange(-9.2, 8.6, .15) if half(y, z) > 0]
    for z in np.arange(zs[0], zs[-1]+.01, .7):
        w = half(y, z)
        if w: skin |= {(round(w-.05, 2), y, round(float(z), 2)), (round(.05-w, 2), y, round(float(z), 2))}
    for z in (zs[0], zs[-1]):
        for x in np.arange(-half(y, z)+.1, half(y, z), .7): skin.add((round(float(x), 2), y, round(float(z), 2)))
for z in np.arange(-6, 7.6, .9): skin |= {(0, .02, round(float(z), 2)), (.8, .02, round(float(z), 2)), (-.8, .02, round(float(z), 2))}
for y in (3.4, 4.2, 5): skin |= {(.5, y, -11.3), (-.5, y, -11.3), (.5, y, -10.4), (-.5, y, -10.4)}
for y in np.arange(5, 15.3, .9): skin.add((0, round(float(y), 2), 0))
for y in np.arange(5, 10, .9): skin.add((0, round(float(y), 2), 6.5))
out += ["peau "+n(p) for p in sorted(skin)]
out += ["lanterne "+n(p) for p in P["lanternes"]]
out += ["flottaison "+n([z, half(.625, z)]) for z in np.arange(-6.5, 8.01, .5) if half(.625, z)]
open(RES+"onepiece_voilier.txt", "w").write("\n".join(out)+"\n"); print(len(P["solides"]), "parois", len(skin), "points de coque")

# ------------------------------------------------------------------ les longues planches se coupent en morceaux de deux blocs, pour que la lumiere y varie
m = json.load(open(MODEL))
FACES = [((1, 1, 0), (0, 1, 0), (0, 0, 0), (1, 0, 0)), ((0, 1, 1), (1, 1, 1), (1, 0, 1), (0, 0, 1)), ((1, 1, 1), (1, 1, 0), (1, 0, 0), (1, 0, 1)),
         ((0, 1, 0), (0, 1, 1), (0, 0, 1), (0, 0, 0)), ((0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)), ((0, 0, 1), (1, 0, 1), (1, 0, 0), (0, 0, 0))]
OUTER = [(2, 0), (2, 1), (0, 1), (0, 0), (1, 1), (1, 0)]  # l'axe et le cote de chaque face
def cut(c, axis):
    size = c["t"][axis]-c["f"][axis]; k = math.ceil(size/32-1e-6)
    if k <= 1: return [c]
    parts = []
    for i in range(k):
        a, b = i/k, (i+1)/k; d = dict(c); d["f"], d["t"] = list(c["f"]), list(c["t"]); d["f"][axis] = round(c["f"][axis]+size*a, 4); d["t"][axis] = round(c["f"][axis]+size*b, 4); d["uv"] = []
        for f, uv in enumerate(c["uv"]):
            if uv is None or OUTER[f][0] == axis and not (i == 0 if OUTER[f][1] == 0 else i == k-1): d["uv"].append(None); continue
            uv = list(uv)
            if OUTER[f][0] != axis:
                for q, (lo, hi) in ((1, (0, 2)), (3, (1, 3))):  # le bord p0-p1 porte u, le bord p0-p3 porte v
                    c0, c1 = FACES[f][0][axis], FACES[f][q][axis]
                    if c0 == c1: continue
                    s, e = (a, b) if c0 == 0 else (1-b, 1-a); u0, u1 = uv[lo], uv[hi]; uv[lo], uv[hi] = round(u0+(u1-u0)*s, 4), round(u0+(u1-u0)*e, 4)
            d["uv"].append(uv)
        parts.append(d)
    return parts
if not any("l" in c for c in m["cubes"]):  # une seule fois
    m["cubes"] = [e for c in m["cubes"] for x in cut(c, 0) for y in cut(x, 1) for e in cut(y, 2)]
def rot(r):
    x, y, z = np.radians(r); cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])@np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])@np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
points, normals, where = [], [], []
for i, c in enumerate(m["cubes"]):
    a, b, o, R = np.array(c["f"]), np.array(c["t"]), np.array(c["o"]), rot(c["r"])
    for f, uv in enumerate(c["uv"]):
        if uv is None: continue
        N = np.zeros(3); N[OUTER[f][0]] = 1 if OUTER[f][1] else -1; N = R@N; p = np.array([R@(a+(b-a)*np.array(q)-o)+o for q in FACES[f]])/16; mid = p.mean(0)
        for v in p: points.append(v+(mid-v)*.06+N*.05); normals.append(N)
        where.append((i, f))
CODE = r'''
#include <math.h>
static int hit(const double*S,int n,const double*o,const double*d,double max){for(int i=0;i<n;i++){const double*s=S+6*i;double a=1e-4,b=max;int k=0;for(;k<3;k++){if(fabs(d[k])<1e-9){if(o[k]<s[k]||o[k]>s[k+3])break;continue;}double t0=(s[k]-o[k])/d[k],t1=(s[k+3]-o[k])/d[k];if(t0>t1){double t=t0;t0=t1;t1=t;}if(t0>a)a=t0;if(t1<b)b=t1;if(a>b)break;}if(k==3)return 1;}return 0;}
static int in(const double*S,int n,const double*o){for(int i=0;i<n;i++){const double*s=S+6*i;if(o[0]>s[0]&&o[0]<s[3]&&o[1]>s[1]&&o[1]<s[4]&&o[2]>s[2]&&o[2]<s[5])return 1;}return 0;}
void bake(const double*S,int n,const double*P,const double*N,int np,const double*L,int nl,const double*D,int nd,unsigned char*out){
#pragma omp parallel for schedule(dynamic,256)
for(int i=0;i<np;i++){const double*q=N+3*i;double p[3]={P[3*i],P[3*i+1],P[3*i+2]};/* une paroi deborde souvent un peu du dessin : on en sort par le devant de la face */for(int k=0;k<14&&in(S,n,p);k++)for(int a=0;a<3;a++)p[a]+=q[a]*.05;double sky=0,all=0;for(int k=0;k<nd;k++){const double*d=D+3*k;double w=.35+.65*fmax(0,d[0]*q[0]+d[1]*q[1]+d[2]*q[2]);all+=w;if(!hit(S,n,p,d,60))sky+=w;}
double best=0;for(int l=0;l<nl;l++){double d[3]={L[3*l]-p[0],L[3*l+1]-p[1],L[3*l+2]-p[2]};double r=sqrt(d[0]*d[0]+d[1]*d[1]+d[2]*d[2]);if(r>13)continue;double e[3]={d[0]/r,d[1]/r,d[2]/r};double v=15-1.25*r;if(e[0]*q[0]+e[1]*q[1]+e[2]*q[2]<-.15)v-=2;if(r>.5&&hit(S,n,p,e,r-.35))v-=5;if(v>best)best=v;}
double s=sky/all;out[2*i]=(unsigned char)(best+.5);out[2*i+1]=(unsigned char)(5+10*fmin(1,pow(s*1.35,.6))+.5);}}
'''
tmp = tempfile.mkdtemp(); open(tmp+"/b.c", "w").write(CODE); subprocess.check_call(["gcc", "-O3", "-march=native", "-ffast-math", "-fopenmp", "-shared", "-fPIC", tmp+"/b.c", "-o", tmp+"/b.so", "-lm"])
lib = ctypes.CDLL(tmp+"/b.so"); D = []
for k in range(160):  # une demi-sphere de directions vers le ciel
    y = (k+.5)/160; r = math.sqrt(1-y*y); a = k*math.pi*(3-math.sqrt(5)); D.append((r*math.cos(a), y, r*math.sin(a)))
arr = lambda x: np.ascontiguousarray(np.array(x, float)); ptr = lambda x: x.ctypes.data_as(ctypes.c_void_p)
Sc, Pt, No, La, Di = arr(S), arr(points), arr(normals), arr(P["lanternes"]), arr(D); res = np.zeros((len(points), 2), np.uint8)
lib.bake(ptr(Sc), len(Sc), ptr(Pt), ptr(No), len(Pt), ptr(La), len(La), ptr(Di), len(Di), ptr(res))
for c in m["cubes"]: c["l"] = [None]*6
for (i, f), v in zip(where, res.reshape(-1, 4, 2)): m["cubes"][i]["l"][f] = [int(b)*16+int(s) for b, s in v]
json.dump(m, open(MODEL, "w"), separators=(",", ":"))
print(len(m["cubes"]), "cubes", len(where), "faces ; ciel", np.bincount(res[:, 1], minlength=16).tolist(), "lanternes", np.bincount(res[:, 0], minlength=16).tolist(), os.path.getsize(MODEL)//1024, "Ko")

# ------------------------------------------------------------------ l'ecume du sillage : quatre images qui se trouent peu a peu, seize pixels par bloc, puis la goutte des embruns
from PIL import Image
G = 64; rng = np.random.default_rng(11); PT = RES+"assets/onepiecemod/textures/particle/"
def worley(count, seed):
    pts = np.random.default_rng(seed).random((count, 2))*G; yy, xx = np.mgrid[0:G, 0:G]+.5; d = []
    for x, y in pts:
        dx, dy = np.abs(xx-x), np.abs(yy-y); d.append(np.hypot(np.minimum(dx, G-dx), np.minimum(dy, G-dy)))
    d = np.sort(np.array(d), 0); return d[0], d[1]-d[0]
_, big = worley(20, 3); _, small = worley(70, 5); near, _ = worley(9, 8); patch = 1.25-near/near.max()
for i, t in enumerate((4.3, 2.9, 1.9, 1.15)):
    v = np.minimum(big, small*1.7+.6*i)/(t*(.45+.95*patch)); a = np.where(v < .62, 255, np.where(v < 1, 170, 0)).astype(np.uint8)
    im = np.dstack([np.where(v < .62, 255, 222), np.where(v < .62, 255, 240), np.full((G, G), 252), a]).astype(np.uint8); im[a == 0] = 0
    Image.fromarray(im).save(PT+f"ecume_{i}.png"); print("ecume", i, round(float((a > 0).mean()), 2), end=" ; ")
d = np.zeros((8, 8, 4), np.uint8); yy, xx = np.mgrid[0:8, 0:8]-3.5; k = np.hypot(yy, xx); d[k < 3.3] = (236, 246, 252, 200); d[k < 2.2] = (255, 255, 255, 255); Image.fromarray(d).save(PT+"ecume_4.png")
json.dump({"textures": [f"onepiecemod:ecume_{i}" for i in range(5)]}, open(RES+"assets/onepiecemod/particles/ecume.json", "w"), indent=2); print()
# ------------------------------------------------------------------ l'objet : un petit voilier de seize pixels, dans le style des barques du jeu
ICON = """.......rr.......
.......krrr.....
.......kr.......
....sswkwwws....
...swwwkwwwws...
...swwwkwwwwws..
..swwwwkwwwwws..
..swwwwkwwwwwws.
..swwwwkwwwwwws.
..ssssskssssss..
.......k........
oeeeeeekeeeeeeeo
.obbbbbbbbbbbbo.
.ohbbbhbbbhbbbo.
..ohhhhhhhhhho..
...oooooooooo..."""
INK = {"r": (150, 44, 52), "k": (74, 45, 26), "w": (240, 234, 216), "s": (206, 194, 168), "o": (43, 26, 16), "e": (232, 226, 210), "b": (142, 88, 50), "h": (110, 65, 36)}
im = np.zeros((16, 16, 4), np.uint8)
for y, row in enumerate(ICON.split("\n")):
    for x, c in enumerate(row):
        if c != ".": im[y, x] = (*INK[c], 255)
Image.fromarray(im).save(RES+"assets/onepiecemod/textures/item/voilier.png")
