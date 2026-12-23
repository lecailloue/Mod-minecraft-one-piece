"""Pièces mécaniques : plaques, rivets, pics, anneaux polygonaux, gaines, chaînes, engrenages ; symétrie droite -> gauche."""
from dg import *
RS=np.random.RandomState
class K(Model):
    def __init__(s): super().__init__(); s.half=None
    def r(s,n,bone,x,y,z,mat,e=(0,0,0),faces='nsewud',**p):
        x,y,z=sorted(x),sorted(y),sorted(z); return s.box(n,bone,(x[1]-x[0],y[1]-y[0],z[1]-z[0]),((x[0]+x[1])/2,(y[0]+y[1])/2,(z[0]+z[1])/2),fromE(e) if len(np.shape(e))==1 else e,mat,faces,p.pop('den',4),**p)
    def c(s,n,bone,c,sz,mat,e=(0,0,0),**p): return s.box(n,bone,sz,c,fromE(e) if len(np.shape(e))==1 else e,mat,p.pop('faces','nsewud'),p.pop('den',4),**p)
    def riv(s,n,b,uvs,f='n',d=1.,h=.5,**p):
        """rivets carrés sur la face f d'une boîte, en fractions (u,v) de la face"""
        for i,(u,v) in enumerate(uvs):
            l=np.array(floc(f,np.array(u),np.array(v)),float)*b.size+np.array(FN[f])*h/2; sz=[d,d,d]; sz[int(np.abs(FN[f]).argmax())]=h; q={'n':'s','s':'n','e':'w','w':'e','u':'d','d':'u'}[f]; s.box(f'{n}_{i+1}',b.bone,sz,b.c+b.R@l,b.R,'rivet',''.join(k for k in 'nsewud' if k!=q),4,**p)
    def on(s,b,f,u,v,out=0.):
        """point et repère (Y = normale sortante) sur une face de boîte"""
        l=np.array(floc(f,np.array(u),np.array(v)),float)*b.size+np.array(FN[f])*out; nl=np.array(FN[f],float); Rl=np.eye(3) if f=='u' else {'n':rx(-90),'s':rx(90),'e':rz(-90),'w':rz(90),'d':rx(180)}[f]; return b.c+b.R@l,b.R@Rl
    def spike(s,n,bone,c,R,w,h,a=0.):
        R=R@ry(a or 32); t=math.degrees(math.atan2(w/2,h)); L=math.hypot(h,w/2)
        for i in range(4): Q=R@ry(90*i); s.box(f'{n}_f{i+1}',bone,(w,L,0),np.array(c)+Q@np.array([0,h/2,-w/4]),Q@rx(t),'spk','n',7)
        for i,(k,y0,y1) in enumerate(((.74,-.4,.20),(.52,.20,.42),(.30,.42,.64))): s.box(f'{n}_c{i+1}',bone,(w*k,h*(y1-y0),w*k),np.array(c)+R@np.array([0,h*(y0+y1)/2,0]),R,'plate','nsewu',4)
    def poly(s,n,bone,N,ap,w,z0,z1,mat,c=(0,0),a0=0.,sc=(1,1),dz=.04,only=None,gap=0.,**p):
        """anneau de N barreaux (axe Z), ap = distance du bord extérieur au centre, w = largeur ; le barreau 0 est en haut"""
        L=2*ap*math.tan(math.pi/N)-gap; out=[]
        for i in range(N):
            if only is not None and i not in only: continue
            a=a0+360/N*i; R=rz(a); m=ap-w/2; q=dict(p); out.append(s.box(f'{n}_{i+1}',bone,(L,w,abs(z1-z0)-2*dz*(i%2)),(c[0]-m*math.sin(math.radians(a)),c[1]+m*math.cos(math.radians(a)),(z0+z1)/2),R,mat,'nsewud',p.get('den',4) if 'den' not in q else q.pop('den'),**q))
        return out
    def disc(s,n,bone,N,ap,z0,z1,mat,c=(0,0),a0=0.,**p):
        """polygone plein : N/2 rectangles croisés"""
        L=2*ap*math.tan(math.pi/N)
        for i in range(N//2): e=.015*i; s.box(f'{n}_{i+1}',bone,(L,2*ap,abs(z1-z0)-2*e),(c[0],c[1],(z0+z1)/2),rz(a0+360/N*i),mat,'nsewud',4,**p)
    def tube(s,n,bone,P,r,mat,step=1.5,ang=45,**p):
        """gaine annelée le long d'une courbe passant par P"""
        P=np.array(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); D=[]
        for i in range(1,len(Q)-2):
            for t in np.linspace(0,1,24,endpoint=False): a,b,c,d=Q[i-1:i+3]; D.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
        D.append(P[-1]); D=np.array(D); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(D,axis=0),axis=1))]; N=max(1,int(round(L[-1]/step))); T=np.linspace(0,L[-1],N+1); I=np.stack([np.interp(T,L,D[:,k]) for k in range(3)],1)
        for i in range(N):
            v=I[i+1]-I[i]; l=np.linalg.norm(v); up=(0,1,0) if abs(norm(v)[1])<.9 else (0,0,1); R=frame_zy(v,up); rr=r*(1. if i%2 else .90)
            for j,a in enumerate((0,60,120)): s.box(f'{n}_{i+1}{"abc"[j]}',bone,(rr*1.05,rr*1.82,l*1.12-.03*j),(I[i]+I[i+1])/2,R@rz(a),mat,'nsewud',4,k=i,**p)
        return I
    def chain(s,n,bone,P,l=2.6,w=1.9,t=.62):
        """maillons ouverts le long d'une ligne"""
        P=np.array(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); D=[]
        for i in range(1,len(Q)-2):
            for u in np.linspace(0,1,24,endpoint=False): a,b,c,d=Q[i-1:i+3]; D.append(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(3*b-a-3*c+d)*u**3))
        D.append(P[-1]); D=np.array(D); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(D,axis=0),axis=1))]; pas=l-t*1.35; N=max(1,int(round(L[-1]/pas))); T=(np.arange(N)+.5)*L[-1]/N; h=L[-1]/N*.6
        for i,q in enumerate(T):
            a,b=[np.array([np.interp(np.clip(x,0,L[-1]),L,D[:,k]) for k in range(3)]) for x in(q-h,q+h)]; v=b-a; R=frame_zy(v,(0,1,0) if abs(norm(v)[1])<.9 else (0,0,1))@rz(90*(i%2)+20); c=(a+b)/2
            for j,(x,z,sz) in enumerate(((w/2-t/2,0,(t,t,l)),(-w/2+t/2,0,(t,t,l)),(0,l/2-t/2,(w-2*t,t,t)),(0,-l/2+t/2,(w-2*t,t,t)))): s.box(f'{n}_{i+1}_{j+1}',bone,sz,c+R@np.array([x,0,z]),R,'chain','nsewud',4)
    def gear(s,n,bone,c,R,r,th,teeth=10,mat='mid'):
        """engrenage : couronne octogonale, dents, quatre rayons, moyeu ; axe = Z local (face visible -Z)"""
        c=np.array(c,float); B=lambda k,p,sz,a,m,**q:s.box(f'{n}_{k}',bone,sz,c+R@rz(a)@np.array(p,float),R@rz(a),m,'nsewud',4,**q); N=8; L=2*r*math.tan(math.pi/N)
        for i in range(N): B(f'couronne_{i+1}',(0,r*.84,0),(L,r*.32,th-.05*(i%2)),45*i,mat,lt=.3)
        for i in range(teeth): B(f'dent_{i+1}',(0,r*1.10,0),(r*.27,r*.30,th*.92),360/teeth*i+9,mat,lt=.5)
        for i in range(2): B(f'rayon_{i+1}',(0,0,.05),(r*.20,r*1.5,th*.6),45+90*i,mat,dk=.2)
        for i in range(2): B(f'moyeu_{i+1}',(0,0,-th*.12*(1+.1*i)),(r*.46,r*.46,th*1.25),45*i,mat,lt=.4)
        B('axe',(0,0,-th*.85),(r*.2,r*.2,th*.4),0,'rivet')
    def mirror(s,i0):
        """recopie à gauche tout ce qui a été posé à droite depuis l'indice i0"""
        sw=lambda t:t.replace('right','left') if 'right' in t else t+'_left'
        for b in list(s.boxes[i0:]):
            q=b.mirrored(sw(b.bone) if 'right' in b.bone else b.bone,sw(b.name))
            for k in('lum','holes'):
                if k in q.p: q.p[k]={f.translate(str.maketrans('ew','we')):[(1-v[2],v[1],1-v[0],v[3]) for v in L] for f,L in q.p[k].items()}
            s.boxes.append(q)
    def bone2(s,n,parent,piv,R=None):
        s.bone(n,parent,piv,R); s.bone(n.replace('right','left'),parent.replace('right','left'),np.array(piv,float)*[-1,1,1],None if R is None else MX@np.array(R)@MX)
