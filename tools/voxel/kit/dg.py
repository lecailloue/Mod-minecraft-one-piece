"""Moteur de géométrie : boîtes orientées en unités libres, UV par face, os avec rotation de repos, occlusion."""
import numpy as np, math, ctypes, subprocess, os, zlib
def rx(a): a=math.radians(a); c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a): a=math.radians(a); c,s=math.cos(a),math.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a): a=math.radians(a); c,s=math.cos(a),math.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def fromE(e): return rz(e[2])@ry(e[1])@rx(e[0])
def euler(R):
    y=math.asin(max(-1,min(1,-R[2,0])))
    if abs(R[2,0])<0.999999: x=math.atan2(R[2,1],R[2,2]); z=math.atan2(R[1,0],R[0,0])
    else: x=math.atan2(-R[1,2],R[1,1]); z=0
    return np.degrees([x,y,z])
def norm(v): v=np.asarray(v,float); return v/np.linalg.norm(v)
def frame_zy(z,y):
    """repère dont Z=z et Y~y"""
    z=norm(z); y=np.asarray(y,float); y=norm(y-z*np.dot(y,z)); return np.stack([np.cross(y,z),y,z],1)
MX=np.diag([-1.,1,1])
FN={'n':(0,0,-1),'s':(0,0,1),'e':(1,0,0),'w':(-1,0,0),'u':(0,1,0),'d':(0,-1,0)}
FULL={'n':'north','s':'south','e':'east','w':'west','u':'up','d':'down'}
def fdim(f,sz): w,h,d=sz; return {'n':(w,h),'s':(w,h),'e':(d,h),'w':(d,h),'u':(w,d),'d':(w,d)}[f]
def floc(f,a,b):
    o=np.full_like(a,.5)
    return {'n':lambda:(.5-a,.5-b,-o),'s':lambda:(a-.5,.5-b,o),'e':lambda:(o,.5-b,.5-a),'w':lambda:(-o,.5-b,a-.5),'u':lambda:(a-.5,o,b-.5),'d':lambda:(a-.5,-o,.5-b)}[f]()
class Box:
    def __init__(s,name,bone,size,c,R,mat,faces='nsewud',den=4,**p):
        s.name=name; s.bone=bone; s.size=np.array([max(float(v),0.) for v in size]); s.c=np.array(c,float); s.R=np.array(R,float); s.mat=mat; s.faces=faces; s.den=1 if mat=='void' else den; s.p=p; s.uv={}
    def mirrored(s,bone=None,name=None):
        """symétrie x -> -x (repère monde)"""
        f=s.faces.translate(str.maketrans('ew','we')); q=Box(name or s.name,bone or s.bone,s.size,s.c*np.array([-1,1,1]),MX@s.R@MX,s.mat,f,s.den,**dict(s.p)); q.p['side']=-s.p.get('side',1); return q
class Model:
    def __init__(s): s.boxes=[]; s.bones={}; s.order=[]
    def bone(s,name,parent,pivot,R=None):
        s.bones[name]=dict(parent=parent,W=np.array(pivot,float),R=np.eye(3) if R is None else np.array(R,float)); s.order.append(name)
    def add(s,b): s.boxes.append(b); return b
    def box(s,name,bone,size,c,R,mat,faces='nsewud',den=4,**p): return s.add(Box(name,bone,size,c,R,mat,faces,den,**p))
    def bar(s,name,bone,P,Q,w,h,mat,up=(0,1,0),faces='nsewud',ext=0,den=4,**p):
        """boîte de P vers Q : longueur = Z local (Z = Q->P), h selon up"""
        P=np.array(P,float);Q=np.array(Q,float); L=np.linalg.norm(Q-P)+ext; return s.box(name,bone,(w,h,L),(P+Q)/2,frame_zy(P-Q,up),mat,faces,den,**p)
    def finalize(s,k=1.,shift=(0,0,0)):
        """repère de liaison (avant rotation des os) : origines et rotations locales"""
        s.k=k; sh=np.array(shift,float)
        for n in s.order:
            b=s.bones[n]; p=s.bones.get(b['parent'])
            if p is None: b['O']=(b['W']+sh)*k; b['L']=b['R']
            else: b['O']=p['O']+p['R'].T@(b['W']-p['W'])*k; b['L']=p['R'].T@b['R']
            b['E']=euler(b['L'])
        for c in s.boxes:
            b=s.bones[c.bone]; c.lc=b['O']+b['R'].T@(c.c-b['W'])*k; c.lR=b['R'].T@c.R; c.lE=euler(c.lR); c.ls=c.size*k
def pack(rects,W):
    """étagères triées par hauteur : [(clé,w,h)] -> positions, hauteur totale"""
    pos={}; x=y=sh=0
    for k,w,h in sorted(rects,key=lambda r:(-r[2],-r[1])):
        if x+w>W: y+=sh; x=0; sh=0
        if sh==0: sh=h
        pos[k]=(x,y); x+=w
    return pos,y+sh
def pack_sky(rects,W):
    """skyline (numpy)"""
    sky=np.zeros(W,int); pos={}
    from numpy.lib.stride_tricks import sliding_window_view as sw
    for k,w,h in sorted(rects,key=lambda r:(-r[2],-r[1])):
        m=sw(sky,w).max(1); x=int(m.argmin()); y=int(m[x]); pos[k]=(x,y); sky[x:x+w]=y+h
    return pos,int(sky.max())
C_SRC=r'''
#include <math.h>
static unsigned rs=12345; static inline float rnd(){rs^=rs<<13;rs^=rs>>17;rs^=rs<<5;return (rs&0xffffff)/16777216.0f;}
void ao(int n,const float*P,const float*N,const int*own,const float*B,const int*ns,const int*nl,int rays,float maxd,float*out){
 for(int i=0;i<n;i++){ float acc=0; const float*p=P+3*i,*nn=N+3*i; int a0=ns[own[i]],a1=ns[own[i]+1];
  for(int r=0;r<rays;r++){ float a=2*rnd()-1,t=6.2831853f*rnd(),q=sqrtf(1-a*a);
   float d[3]={q*cosf(t)+nn[0]*1.02f,q*sinf(t)+nn[1]*1.02f,a+nn[2]*1.02f};
   float l=1/sqrtf(d[0]*d[0]+d[1]*d[1]+d[2]*d[2]); d[0]*=l;d[1]*=l;d[2]*=l;
   float o[3]={p[0]+nn[0]*.05f,p[1]+nn[1]*.05f,p[2]+nn[2]*.05f}; float best=maxd;
   for(int jj=a0;jj<a1;jj++){ const float*b=B+15*nl[jj]; float e[3]={b[0]-o[0],b[1]-o[1],b[2]-o[2]};
    float tn=-1e9f,tf=1e9f; int ok=1;
    for(int k=0;k<3;k++){ const float*ax=b+3+3*k; float E=ax[0]*e[0]+ax[1]*e[1]+ax[2]*e[2],F=ax[0]*d[0]+ax[1]*d[1]+ax[2]*d[2],hh=b[12+k];
     if(fabsf(F)>1e-6f){float t1=(E-hh)/F,t2=(E+hh)/F; if(t1>t2){float z=t1;t1=t2;t2=z;} if(t1>tn)tn=t1; if(t2<tf)tf=t2; if(tn>tf||tf<0){ok=0;break;}}
     else if(E-hh>0||E+hh<0){ok=0;break;} }
    if(ok){ float h=tn>0?tn:0; if(h<best)best=h; } }
   acc+=best/maxd; }
  out[i]=acc/rays; } }
'''
def ao(P,N,own,boxes,solid,rays=16,maxd=6.):
    so='/tmp/ao2.so'
    if not os.path.exists(so): open('/tmp/ao2.c','w').write(C_SRC); subprocess.check_call(f'gcc -O3 -march=native -ffast-math -shared -fPIC -o {so} /tmp/ao2.c -lm',shell=True)
    L=ctypes.CDLL(so); B=np.array([np.concatenate([b.c,b.R.T.reshape(-1),np.maximum(b.size/2-.02,.01)]) for b in boxes],np.float32); ctr=B[:,:3]; rad=np.array([np.linalg.norm(b.size)/2 for b in boxes]); S=np.array(solid,int)
    ns=[0]; nl=[]
    for i in range(len(boxes)):
        d=np.linalg.norm(ctr[S]-ctr[i],axis=1)-rad[S]-rad[i]; q=S[(d<maxd)&(S!=i)]; nl+=list(q); ns.append(len(nl))
    ns=np.array(ns,np.int32); nl=np.array(nl or [0],np.int32); P=np.ascontiguousarray(P,np.float32); N=np.ascontiguousarray(N,np.float32); own=np.ascontiguousarray(own,np.int32); out=np.zeros(len(P),np.float32)
    f=lambda a,t:a.ctypes.data_as(ctypes.POINTER(t)); F,I=ctypes.c_float,ctypes.c_int
    L.ao(len(P),f(P,F),f(N,F),f(own,I),f(B,F),f(ns,I),f(nl,I),rays,F(maxd),f(out,F)); return out
def h2(*k):
    x=np.zeros(np.broadcast(*k).shape,np.uint32)+np.uint32(2166136261)
    for v in k:
        x=(x^(np.asarray(v).astype(np.int64)&0xffffffff).astype(np.uint32))*np.uint32(16777619); x^=x>>np.uint32(13); x=x*np.uint32(1274126177); x^=x>>np.uint32(16)
    return (x&np.uint32(0xffffff))/16777216.
def seed(s): return zlib.crc32(s.encode())&0xffff
