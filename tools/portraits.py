"""Le portrait de chaque bateau, pour l'onglet Bateau de l'arbre de competences (textures/gui/ship/<nom>.png), et les deux images de ses ameliorations.

Usage : python3 tools/portraits.py [nom...]
Le modele converti (zoan/<nom>.json) est vu de trois quarts avant, sur fond vide, en 420 x 276.
"""
import json, math, os, subprocess, sys, tempfile
import numpy as np
from PIL import Image
RES = "src/main/resources/assets/onepiecemod/"; OUT = RES+"textures/gui/ship/"; W, H, BIG = 420, 276, 4
ALL = ["voilier", "navire", "hirondelle", "crabe", "tortue", "raie", "corbeau", "ecarlate", "radeau", "loutre", "cocotte", "espadon"]
FACES = [((1, 1, 0), (0, 1, 0), (0, 0, 0), (1, 0, 0)), ((0, 1, 1), (1, 1, 1), (1, 0, 1), (0, 0, 1)), ((1, 1, 1), (1, 1, 0), (1, 0, 0), (1, 0, 1)), ((0, 1, 0), (0, 1, 1), (0, 0, 1), (0, 0, 0)), ((0, 1, 0), (1, 1, 0), (1, 1, 1), (0, 1, 1)), ((0, 0, 1), (1, 0, 1), (1, 0, 0), (0, 0, 0))]
CODE = r'''
#include <math.h>
#include <stdlib.h>
/* chaque coin : x, y a l'ecran, 1/profondeur, u, v ; "sh" : la lumiere de la face */
void draw(int W,int H,const float*q,const float*sh,long n,const unsigned char*t,int TW,int TH,unsigned char*o){float*Z=calloc((long)W*H,4);
for(long k=0;k<n;k++)for(int T=0;T<2;T++){const float*a=q+k*20,*b=a+5*(T+1),*d=a+5*(T+2);float A=(b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0]);if(fabsf(A)<1e-6f)continue;
int x0=fmaxf(0,floorf(fminf(a[0],fminf(b[0],d[0])))),x1=fminf(W-1,ceilf(fmaxf(a[0],fmaxf(b[0],d[0])))),y0=fmaxf(0,floorf(fminf(a[1],fminf(b[1],d[1])))),y1=fminf(H-1,ceilf(fmaxf(a[1],fmaxf(b[1],d[1]))));
for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float X=x+.5f,Y=y+.5f,w1=((X-a[0])*(d[1]-a[1])-(Y-a[1])*(d[0]-a[0]))/A,w2=((b[0]-a[0])*(Y-a[1])-(b[1]-a[1])*(X-a[0]))/A,w0=1-w1-w2;if(w0<-1e-4f||w1<-1e-4f||w2<-1e-4f)continue;
float z=w0*a[2]+w1*b[2]+w2*d[2];long p=(long)y*W+x;if(z<=Z[p])continue;int u=(w0*a[3]*a[2]+w1*b[3]*b[2]+w2*d[3]*d[2])/z,v=(w0*a[4]*a[2]+w1*b[4]*b[2]+w2*d[4]*d[2])/z;u=u<0?0:u>=TW?TW-1:u;v=v<0?0:v>=TH?TH-1:v;const unsigned char*c=t+((long)v*TW+u)*4;if(c[3]<26)continue;
Z[p]=z;for(int i=0;i<3;i++){float e=c[i]*sh[k];o[p*4+i]=e>255?255:e;}o[p*4+3]=255;}}free(Z);}
'''
def rot(r):
    x, y, z = np.radians(r); cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])@np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])@np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
def portrait(name, lib):
    import ctypes
    m = json.load(open(RES+f"zoan/{name}.json")); B = [b["n"] for b in m["bones"]]; tex = np.array(Image.open(RES+f"textures/entity/zoan_{name}.png").convert("RGBA")); P, T, G = [], [], []
    for c in m["cubes"]:
        if B[c["b"]].startswith(("brume_", "feu_", "fumee_", "vapeur_")): continue
        a, b, o, R = np.array(c["f"]), np.array(c["t"]), np.array(c["o"]), rot(c["r"])
        for f, uv in zip(FACES, c["uv"]):
            if uv: P.append([R@(a+(b-a)*np.array(q)-o)+o for q in f]); T.append([(uv[0], uv[1]), (uv[2], uv[1]), (uv[2], uv[3]), (uv[0], uv[3])]); G.append("g" in c)
    P, T = np.array(P)/16, np.array(T); N = np.cross(P[:, 1]-P[:, 0], P[:, 3]-P[:, 0]); N /= np.linalg.norm(N, axis=1, keepdims=True)+1e-9
    w, h = W*BIG, H*BIG; d = np.array([-.66, .34, -.78]); d /= np.linalg.norm(d); fwd = -d; right = np.cross(fwd, (0, 1, 0)); right /= np.linalg.norm(right); up = np.cross(right, fwd); at = (P.reshape(-1, 3).min(0)+P.reshape(-1, 3).max(0))/2; S = h/2/math.tan(math.radians(15)); far = 40.
    def see(at, far):
        e = P-(at+d*far); z = e@fwd; return w/2+(e@right)/z*S, h/2-(e@up)/z*S, z
    for _ in range(12):  # cadrer : tout tient, a un cheveu du bord
        x, y, z = see(at, far); k = max((x.max()-x.min())/(w*.97), (y.max()-y.min())/(h*.97)); at = at+right*((x.max()+x.min())/2-w/2)/S*far-up*((y.max()+y.min())/2-h/2)/S*far; far *= k
    x, y, z = see(at, far); q = np.concatenate([x[..., None], y[..., None], 1/z[..., None], T], -1).astype(np.float32); sun = np.array([-.45, .8, -.42]); sun /= np.linalg.norm(sun)
    side = np.where((N*(P.mean(1)-(at+d*far))).sum(1, keepdims=True) < 0, N, -N); light = np.where(G, 1.1, .66+.46*np.clip(side@sun, 0, 1)+.1*np.clip(side[:, 1], 0, 1)).astype(np.float32); out = np.zeros((h, w, 4), np.uint8); ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p)
    tex = np.ascontiguousarray(tex); q = np.ascontiguousarray(q); lib.draw(w, h, ptr(q), ptr(light), ctypes.c_long(len(q)), ptr(tex), tex.shape[1], tex.shape[0], ptr(out))
    f = out.reshape(H, BIG, W, BIG, 4).astype(np.float32); a = f[..., 3:]/255; k = a.mean((1, 3)); rgb = (f[..., :3]*a).mean((1, 3))/np.maximum(k, 1e-6); im = np.dstack([rgb, k*255]).round().astype(np.uint8); im[im[..., 3] < 10] = 0
    pic = Image.fromarray(im).quantize(256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE); os.makedirs(OUT, exist_ok=True); pic.save(OUT+name+".png"); print(name, len(P), "faces", os.path.getsize(OUT+name+".png")//1024, "Ko")
# les deux ameliorations : une voile dans le vent, un coffre
ICONS = {"voiles": """....................
..........k.........
..........kff.......
.........wkfff......
........wwk.........
.......wwwkw........
......wwwwkww.......
.....wwwwwkwww......
.....bbbbbkbbbb.....
....wwwwwwkwwwww....
....wwwwwwkwwwwww...
...sssssssksssssss..
..........k.........
.hhhhhhhhhkhhhhhhhh.
.hHHHHHHHHHHHHHHHh..
..hHHHHHHHHHHHHHh...
...hhhhhhhhhhhhh....
c.cc.cccc.cccc.ccc.c
.cddcddddcddddcddcd.
....................""", "cale": """....................
....................
...oooooooooooooo...
..oLLiLLLLLLLLiLLo..
.oLLLiLLLLLLLLiLLLo.
.oLllilllllllliilLo.
.oLlliollllllliillo.
.oooiioooggoooiiooo.
.oLLiiLLLgyLLLiiLLo.
.oLLiiLLLggLLLiiLLo.
.ollliilllllllliilo.
.olliillllllllliilo.
.oDDiiDDDDDDDDDiiDo.
.oDDiiDDDDDDDDDiiDo.
.oooooooooooooooooo.
....................
....a...........a...
...aaa.........aaa..
....a...........a...
...................."""}
INK = {"k": (92, 54, 26), "f": (196, 44, 40), "w": (248, 232, 200), "b": (58, 142, 204), "s": (212, 188, 146), "h": (70, 38, 18), "H": (160, 98, 48), "c": (244, 250, 255), "d": (58, 142, 204),
       "o": (44, 24, 10), "L": (196, 128, 58), "l": (170, 104, 44), "D": (134, 78, 32), "i": (74, 74, 84), "g": (232, 178, 62), "y": (120, 78, 20), "a": (255, 226, 122)}
def icons():
    os.makedirs(OUT, exist_ok=True)
    for name, text in ICONS.items():
        rows = text.split("\n"); assert len(rows) == 20 and all(len(r) == 20 for r in rows), (name, [len(r) for r in rows]); im = np.zeros((20, 20, 4), np.uint8)
        for y, row in enumerate(rows):
            for x, k in enumerate(row):
                if k != ".": im[y, x] = INK[k]+(255,)
        Image.fromarray(im).save(OUT+name+".png")
if __name__ == "__main__":
    import ctypes
    icons(); tmp = tempfile.mkdtemp(); open(tmp+"/p.c", "w").write(CODE); subprocess.check_call(["gcc", "-O3", "-march=native", "-ffast-math", "-shared", "-fPIC", tmp+"/p.c", "-o", tmp+"/p.so", "-lm"]); lib = ctypes.CDLL(tmp+"/p.so")
    for n in sys.argv[1:] or ALL: portrait(n, lib)
