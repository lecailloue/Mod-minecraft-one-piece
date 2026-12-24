"""Apercu sans Minecraft d'un modele de zoan/ (meme calcul que ZoanModel) : une image par vue, avec un bonhomme de 1,8 bloc pour l'echelle."""
import json, math, os, ctypes, subprocess
import numpy as np
from PIL import Image
RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../src/main/resources/assets/onepiecemod/")
SRC = r'''
#include <math.h>
void quads(int n,const float*V,const float*sh,const unsigned char*T,const unsigned char*G,int tw,int th,int W,int H,unsigned char*I,float*Z){
 static const int tri[2][3]={{0,1,2},{0,2,3}};
 for(int q=0;q<n;q++) for(int k=0;k<2;k++){ const float*a=V+q*20+5*tri[k][0],*b=V+q*20+5*tri[k][1],*c=V+q*20+5*tri[k][2];
  if(a[2]<=0||b[2]<=0||c[2]<=0) continue; float A=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]); if(fabsf(A)<1e-6f) continue;
  int x0=floorf(fminf(a[0],fminf(b[0],c[0]))),x1=ceilf(fmaxf(a[0],fmaxf(b[0],c[0]))),y0=floorf(fminf(a[1],fminf(b[1],c[1]))),y1=ceilf(fmaxf(a[1],fmaxf(b[1],c[1])));
  if(x0<0)x0=0; if(y0<0)y0=0; if(x1>W)x1=W; if(y1>H)y1=H;
  for(int y=y0;y<y1;y++) for(int x=x0;x<x1;x++){ float px=x+.5f,py=y+.5f; float w0=((b[0]-px)*(c[1]-py)-(c[0]-px)*(b[1]-py))/A,w1=((c[0]-px)*(a[1]-py)-(a[0]-px)*(c[1]-py))/A,w2=1-w0-w1; if(w0<0||w1<0||w2<0) continue;
   float iw=w0*a[2]+w1*b[2]+w2*c[2]; int i=y*W+x; if(iw<=Z[i]) continue; int u=(w0*a[3]+w1*b[3]+w2*c[3])/iw,v=(w0*a[4]+w1*b[4]+w2*c[4])/iw; if(u<0)u=0; if(v<0)v=0; if(u>=tw)u=tw-1; if(v>=th)v=th-1;
   const unsigned char*t=T+4*(v*tw+u); if(t[3]<26) continue; Z[i]=iw; float s=G[4*(v*tw+u)+3]?1:sh[q]; I[3*i]=t[0]*s; I[3*i+1]=t[1]*s; I[3*i+2]=t[2]*s; } } }
'''
SRC += r'''
void voiles(int n,const float*V,const int*ordre,const unsigned char*T,int tw,int th,int W,int H,unsigned char*I,const float*Z){
 static const int tri[2][3]={{0,1,2},{0,2,3}};
 for(int o=0;o<n;o++){ int q=ordre[o]; for(int k=0;k<2;k++){ const float*a=V+q*20+5*tri[k][0],*b=V+q*20+5*tri[k][1],*c=V+q*20+5*tri[k][2];
  if(a[2]<=0||b[2]<=0||c[2]<=0) continue; float A=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1]); if(fabsf(A)<1e-6f) continue;
  int x0=floorf(fminf(a[0],fminf(b[0],c[0]))),x1=ceilf(fmaxf(a[0],fmaxf(b[0],c[0]))),y0=floorf(fminf(a[1],fminf(b[1],c[1]))),y1=ceilf(fmaxf(a[1],fmaxf(b[1],c[1])));
  if(x0<0)x0=0; if(y0<0)y0=0; if(x1>W)x1=W; if(y1>H)y1=H;
  for(int y=y0;y<y1;y++) for(int x=x0;x<x1;x++){ float px=x+.5f,py=y+.5f; float w0=((b[0]-px)*(c[1]-py)-(c[0]-px)*(b[1]-py))/A,w1=((c[0]-px)*(a[1]-py)-(a[0]-px)*(c[1]-py))/A,w2=1-w0-w1; if(w0<0||w1<0||w2<0) continue;
   float iw=w0*a[2]+w1*b[2]+w2*c[2]; int i=y*W+x; if(iw<=Z[i]) continue; int u=(w0*a[3]+w1*b[3]+w2*c[3])/iw,v=(w0*a[4]+w1*b[4]+w2*c[4])/iw; if(u<0)u=0; if(v<0)v=0; if(u>=tw)u=tw-1; if(v>=th)v=th-1;
   const unsigned char*t=T+4*(v*tw+u); if(t[3]<26) continue; float g=t[3]/255.f; for(int j=0;j<3;j++) I[3*i+j]=I[3*i+j]*(1-g)+t[j]*g; } } } }
'''
SO = "/tmp/atelier/rendu2.so"
if not os.path.exists(SO): open(SO[:-2]+"c", "w").write(SRC); subprocess.check_call(["gcc", "-O3", "-march=native", "-shared", "-fPIC", "-o", SO, SO[:-2]+"c", "-lm"])
LIB = ctypes.CDLL(SO)
def eul(v):
    x, y, z = np.radians(v); cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
CORNER = np.array([[[1,1,0],[0,1,0],[0,0,0],[1,0,0]],[[0,1,1],[1,1,1],[1,0,1],[0,0,1]],[[1,1,1],[1,1,0],[1,0,0],[1,0,1]],[[0,1,0],[0,1,1],[0,0,1],[0,0,0]],[[0,1,0],[1,1,0],[1,1,1],[0,1,1]],[[0,0,1],[1,0,1],[1,0,0],[0,0,0]]], float)
NOR = np.array([[0,0,-1],[0,0,1],[1,0,0],[-1,0,0],[0,1,0],[0,-1,0]], float)
LUM = [np.array(v)/np.linalg.norm(v) for v in ((.2, 1, -.7), (-.2, 1, .7))]
def eclaire(N, lift):
    """les deux lumieres du jeu ; "lift" penche les faces vers le haut (voir ZoanModel.lift)"""
    n = N/np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:,None]+[0, lift, 0]; n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:,None]; return np.minimum(1, .4+.6*sum(np.maximum(0, n@l) for l in LUM))
class Zoan:
    def __init__(s, name):
        s.m = m = json.load(open(RES+"zoan/"+name+".json")); s.B = m["bones"]; s.names = [b["n"] for b in s.B]; s.par = [b["p"] for b in s.B]; s.piv = np.array([b["o"] for b in s.B], float); s.rest = np.array([b["r"] for b in s.B], float)
        s.tex = np.array(Image.open(RES+"textures/entity/zoan_"+name+".png").convert("RGBA")); g = RES+"textures/entity/zoan_"+name+"_glow.png"; s.glow = np.array(Image.open(g).convert("RGBA")) if os.path.exists(g) else np.zeros_like(s.tex)
        P, U, N, b, v_ = [], [], [], [], []
        for c in m["cubes"]:
            f, t, o, R = np.array(c["f"]), np.array(c["t"]), np.array(c["o"]), eul(c["r"])
            for k, uv in enumerate(c["uv"]):
                if uv: P.append((f+CORNER[k]*(t-f)-o)@R.T+o); U.append([[uv[0],uv[1]],[uv[2],uv[1]],[uv[2],uv[3]],[uv[0],uv[3]]]); N.append(R@NOR[k]); b.append(c["b"]); v_.append("v" in c)
        s.P, s.U, s.N, s.b, s.v = np.array(P), np.array(U, float), np.array(N), np.array(b), np.array(v_, bool)
    def ch(s, a, b, k, t, base):
        v = a["ch"].get(str(b), {}).get(k)
        if v is None: return np.full(3, float(base))
        L = a["len"]; t = t%L if a["loop"] else min(t, L); q = np.array(v).reshape(-1, 4); return np.array([np.interp(t, q[:,0], q[:,i]) for i in (1,2,3)])
    def pose(s, anim=None, t=0):
        a = s.m["anims"][anim] if anim else {"ch": {}, "len": 1, "loop": True}; M = []
        for i in range(len(s.B)):
            A = np.eye(4); R = eul(s.rest[i]+s.ch(a, i, "r", t, 0))@np.diag(s.ch(a, i, "s", t, 1)); A[:3,:3] = R; A[:3,3] = s.piv[i]+s.ch(a, i, "p", t, 0)-R@s.piv[i]; M.append(M[s.par[i]]@A if s.par[i] >= 0 else A)
        return np.array(M)
    def quads(s, anim=None, t=0, only=None, place=np.eye(4)):
        M = place@s.pose(anim, t); W = np.einsum("nij,nkj->nki", M[s.b][:,:3,:3], s.P)+M[s.b][:,None,:3,3]; N = np.einsum("nij,nj->ni", M[s.b][:,:3,:3], s.N); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:,None]
        size = np.abs(np.linalg.det(M[s.b][:,:3,:3])) > 1e-4; keep = size if only is None else size&np.isin(s.b, [i for i in range(len(s.B)) if s.under(i, only)])
        s.vus = s.v[keep]; return W[keep], s.U[keep], N[keep]
    def under(s, i, only):
        while i >= 0:
            if s.names[i] in only: return True
            i = s.par[i]
        return False
def bonhomme(x=0, z=0, y=0):
    """boites de couleur : (centre, taille, couleur)"""
    return [((x+a, y+b, z+c), t, k) for (a,b,c), t, k in (((-2,6,0),(4,12,4),(52,58,120)),((2,6,0),(4,12,4),(48,54,112)),((0,18,0),(8,12,4),(70,150,150)),((0,28,0),(8,8,8),(190,140,110)),((-6,18,0),(4,12,4),(176,128,100)),((6,18,0),(4,12,4),(176,128,100)))]
def vue(items, yaw=30, pitch=14, at=(0,14,0), dist=90, fov=38, size=(560,420), bg=(118,150,196), boites=(), sol=True):
    """items : liste de (modele, animation, temps, os gardes ou None, matrice de placement)"""
    W, H = size; img = np.zeros((H, W, 3), np.uint8); img[:] = bg; Z = np.zeros((H, W), np.float32); f = H/2/math.tan(math.radians(fov/2)); a, p = math.radians(yaw), math.radians(pitch)
    fw = -np.array([math.sin(a)*math.cos(p), math.sin(p), -math.cos(a)*math.cos(p)]); ri = np.cross(fw, [0,1,0]); ri /= np.linalg.norm(ri); up = np.cross(ri, fw); eye = np.array(at, float)-fw*dist
    attente = []
    def draw(P, U, N, T, G, lift=0., voile=False):
        d = P-eye; w = d@fw; iw = 1/np.maximum(w, 1e-3); iw[w < 1] = -1; X = W/2+f*(d@ri)*iw; Y = H/2-f*(d@up)*iw; V = np.stack([X, Y, iw, U[...,0]*iw, U[...,1]*iw], -1).astype(np.float32); sh = eclaire(N, lift); sh = np.ascontiguousarray(sh, np.float32); V = np.ascontiguousarray(V); T, G = np.ascontiguousarray(T), np.ascontiguousarray(G)
        if voile: attente.append((V, iw.mean(1), T)); return
        q = lambda z, t: z.ctypes.data_as(ctypes.POINTER(t)); LIB.quads(len(V), q(V, ctypes.c_float), q(sh, ctypes.c_float), q(T, ctypes.c_ubyte), q(G, ctypes.c_ubyte), T.shape[1], T.shape[0], W, H, q(img, ctypes.c_ubyte), q(Z, ctypes.c_float))
    for z, anim, t, only, place in items: P, U, N = z.quads(anim, t, only, np.eye(4) if place is None else place); p = z.vus; draw(P[~p], U[~p], N[~p], z.tex, z.glow, z.m.get('lift', 0)); p.any() and draw(P[p], U[p], N[p], z.tex, z.glow, 0, True)
    if sol:
        g = [((x*16+8, -.2, y*16+8), (16, .2, 16), (206,190,140) if (x+y)%2 else (198,182,132)) for x in range(-7, 7) for y in range(-9, 9)]; boites = list(boites)+g
    for c, t, k in boites:
        c, t = np.array(c, float), np.array(t, float); P = c-t/2+CORNER*t; draw(P, np.zeros((6,4,2)), NOR, np.array([[[*k, 255]]], np.uint8), np.zeros((1,1,4), np.uint8))
    for V, d, T in attente:
        q = lambda z, t: z.ctypes.data_as(ctypes.POINTER(t)); o = np.ascontiguousarray(np.argsort(d), np.int32); LIB.voiles(len(V), q(V, ctypes.c_float), q(o, ctypes.c_int), q(T, ctypes.c_ubyte), T.shape[1], T.shape[0], W, H, q(img, ctypes.c_ubyte), q(Z, ctypes.c_float))
    return Image.fromarray(img)
def planche(vues, cols, path, q=88):
    w, h = vues[0].size; im = Image.new("RGB", (w*cols, h*math.ceil(len(vues)/cols)))
    for i, v in enumerate(vues): im.paste(v, ((i%cols)*w, (i//cols)*h))
    im.save(path, quality=q)
def T(x=0, y=0, z=0, R=None, s=1.):
    M = np.eye(4); M[:3,:3] = (np.eye(3) if R is None else np.array(R))*s; M[:3,3] = (x, y, z); return M
