"""Peinture du golem (4 texels par unité) : biscuit cuit, cadres cuivrés, bronze, acier, tissus tissés, blé."""
from dg import *
from PIL import Image
def hx(s): return np.array([[int(c[i:i+2],16) for i in(0,2,4)] for c in s.split()],float)
BISC =hx('5a2805 88470c b5641a d68527 ea9b35 f6ad46 fcc05c ffd37f ffe8b4')
TOAST=hx('3a1704 672b0a 92410f b45919 cf7024 e28734 f0a04b fabb6b ffd894')
RIM  =hx('2e1007 562210 80371a a54e28 c46435 da7a44 eb975d f9b984 ffdfb6')
HELM =hx('200f0a 3c2018 573222 74482d 90603c a9774a c28f57 dcac6b f6d096')
COPP =hx('2c1207 552710 7a3d1a 995226 b56a33 cc8443 e2a25a f5c27c ffe4b0')
DARK =hx('150b08 2a1610 41251a 583628 714a38 8c5f48 a97c60 cc9f80 eecba8')
BRASS=hx('2a1206 4e2a0e 734217 965b22 b4742e cd8d3f e4ab5c f6cc88 ffeabf')
STEEL=hx('3d343c 51464f 675b68 7e7280 968a98 aea2af c8bec8 e4dce2 fffaf8')
TEAL =hx('0b1415 132121 1c2f2f 263f3e 315150 3f6563 527c78 6f9a92 9bbfb4')
WINE =hx('1a060a 320d13 4b141e 63202a 7a2a36 903846 a64a56 bd6470 d88e98')
GILD =hx('5a2c08 834a0f a96518 c87e24 df9630 efab40 f9bf58 ffd57e fff0bb')
WHEAT=hx('8a4204 b25f0a d47a12 ec951d f9ab2c ffbe40 ffd05c ffe48c fff5c8')
BUCK =hx('4a1e05 7a390a a95716 cf7624 e88f36 f6a94c fdc674 ffe2a6 fff6da')
ORNG =hx('641f02 8e3603 b64c03 d86808 ec830f f89c1e ffb439 ffcd63 ffe69f')
REDP =hx('240303 430708 640f0f 82181a 9d2221 b42e2a cb443a e06554 f49280')
EYE  =hx('8a4b02 c47704 eb9a06 ffb80c ffce1c ffdf3a fff066 fff9a6 ffffe8')
CRUST=hx('1e0c06 341609 4b2310 623219 7b4424 965a33 b07548 cd9763 ebc08d')
CLOTH={'teal':TEAL,'wine':WINE,'gild':GILD}
ALPHA={'biscT','tip'}
def rampf(R,s,q=5):
    s=np.clip(np.round(np.asarray(s,float)*q)/q,0,8); i=np.minimum(s.astype(int),7); f=(s-i)[...,None]; return R[i]*(1-f)+R[i+1]*f
def mix(a,b,t): t=np.asarray(t,float)[...,None]; return a+(b-a)*t
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def vn(x,y,c,sd):
    """bruit doux (valeurs interpolées) de maille c"""
    x,y=x/c,y/c; i,j=np.floor(x).astype(int),np.floor(y).astype(int); f,g=x-i,y-j; f,g=f*f*(3-2*f),g*g*(3-2*g); S=np.full(np.shape(i),sd); q=lambda a,b:h2(i+a+500,j+b+500,S); return (q(0,0)*(1-f)+q(1,0)*f)*(1-g)+(q(0,1)*(1-f)+q(1,1)*f)*g
def pdist(U,V,P):
    """distance à une ligne brisée"""
    D=np.full(U.shape,99.)
    for a,b in zip(P,P[1:]):
        a,b=np.array(a,float),np.array(b,float); d=b-a; t=np.clip(((U-a[0])*d[0]+(V-a[1])*d[1])/max(d@d,1e-9),0,1); D=np.minimum(D,np.hypot(U-a[0]-t*d[0],V-a[1]-t*d[1]))
    return D
def qdist(U,V,q):
    '''distance signée (positive dedans) au bord d'un quadrilatère convexe'''
    q=np.array(q,float); c=q.mean(0); D=np.full(np.shape(U),99.)
    for k in range(4):
        a,b=q[k],q[(k+1)%4]; d=(b-a)/np.linalg.norm(b-a); n=np.array([-d[1],d[0]]); n=n if n@(c-a)>0 else -n; D=np.minimum(D,(U-a[0])*n[0]+(V-a[1])*n[1])
    return D
def jag(P,r,st=.85):
    """ligne brisée -> fissure irrégulière : crochets de part et d'autre du tracé"""
    o=[np.array(P[0],float)]
    for a,b in zip(P,P[1:]):
        a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); n=max(1,int(round(L/st))); d=(b-a)/max(L,1e-6); e=np.array([-d[1],d[0]])
        for k in range(1,n): o.append(a+(b-a)*(k/n+r.uniform(-.12,.12)/n)+e*r.uniform(.12,.34)*(st/.85)*(1 if k%2 else -1))
        o.append(b)
    return o
def biscuit(b,f,X,sd,main):
    U,V,w,h,A=X['U'],X['V'],X['w'],X['h'],X['ao']; p=b.p; sh=U.shape; iu,iv=X['iu'],X['iv']; e=np.minimum(np.minimum(U,w-U),np.minimum(V,h-V)); n1=vn(U,V,3.4,sd)-.5; n2=vn(U,V,1.2,sd+7)-.5; n3=h2(iu,iv,np.full(sh,sd))-.5
    framed='quad' in p; e=qdist(U,V,p['quad']) if framed else e; s=5.15+1.9*n1+1.2*n2+.6*n3; toast=.58*np.exp(-(e/1.1)**2) if not framed else .62*np.exp(-(np.maximum(e-p['rim'],0)/1.4)**2); toast=toast+.55*np.clip(-n1*2.4-.25,0,1); pit=h2(iu,iv,np.full(sh,sd+21)); s=np.where(pit>.975,s-.9,s); s=np.where(pit<.02,s+.5,s)
    s=s-.9*toast-p.get('dk',0.)*.75; 
    if not framed:
        s=np.where(V<.27,s+1.5,s); s=np.where((np.minimum(U,w-U)<.27)&(V>=.27),s+.75,s); s=np.where(h-V<.27,s-1.4,s)
        if p.get('lip') and h>3: q=(h-V); toast=np.where(q<1.0,np.maximum(toast,.75),toast); s=np.where((q<1.0)&(q>.74),s-1.5,s)
    ho=p.get('holes',[]); cr=p.get('cracks',[]); ch=p.get('chip',[]); sm_=p.get('smile')==f
    if isinstance(ho,dict): ho=ho.get(f,[])
    elif not main: ho=[]
    if isinstance(cr,dict): cr=cr.get(f,[])
    elif not main: cr=[]
    if not main: ch=[]
    Q_=p.get('quad'); cv=(lambda u,v:tuple((np.array(Q_[0])*(1-u)+np.array(Q_[1])*u)*(1-v)+(np.array(Q_[3])*(1-u)+np.array(Q_[2])*u)*v)) if framed else (lambda u,v:(u,v)) if p.get('flat') else (lambda u,v:(u*w,v*h))
    ink=np.zeros(sh)
    r=np.random.RandomState(sd)
    for k,(u,v) in enumerate(ho):
        x,y=cv(u,v); dx,dy=U-x,V-y; a=.40*p.get('hs',1.); bb=.36*max(.75,p.get('hs',1.)); core=(np.abs(dx)<=a)&(np.abs(dy)<=bb); lip=(np.abs(dx)<=a+.27)&(dy>bb)&(dy<=bb+.27); side=(np.abs(dy)<=bb)&(dx>a)&(dx<=a+.26); top=(np.abs(dx)<=a+.1)&(dy<-bb)&(dy>=-bb-.26)
        s=np.where(lip,s+1.9,s); s=np.where(side,s+.9,s); s=np.where(top,s-1.0,s); ink=np.maximum(ink,np.where(core,1.,0)); ink=np.where(core&(dy>bb-.27)&(dx>-a+.3),.72,ink)
    for u,v in ch: x,y=cv(u,v); d=np.hypot((U-x)*.9,(V-y)*1.15)+(vn(U,V,.6,sd+3)-.5)*.5; ink=np.maximum(ink,np.where(d<.42,1.,0)); s=np.where((d>=.42)&(d<.72)&(V>y),s+1.7,s)
    if sm_:                                              # petit visage souriant
        x,y=w*.52,h*.40
        for dx in(-.95,.95): ink=np.maximum(ink,np.where((np.abs(U-x-dx)<=.27)&(np.abs(V-y+.75)<=.36),.92,0))
        du,dv=np.abs(U-x-.1),V-y-1.25; ink=np.maximum(ink,np.where(((du<=1.0)&(np.abs(dv)<=.16))|((du>.95)&(du<=1.45)&(dv>=-.55)&(dv<=-.10)),.92,0)); s=np.where((du<=1.1)&(dv>.16)&(dv<=.42),s+1.5,s)
    for P in cr:
        P=jag([cv(*q) for q in P],r); d=pdist(U,V,P); d2=pdist(U-.26,V-.26,P); th=.125+.075*vn(U,V,1.1,sd+11); s=np.where((d2<th+.05)&(d>=th),s+1.5,s); s=np.where((d<th+.30)&(d>=th)&(d2>=th+.05),s-.8,s); ink=np.maximum(ink,np.where(d<th,.95,0))
    aot=np.clip((A-.22)/.62,0,1); s=s*(.60+.40*aot)-(1.5*np.exp(-(V/.85)**2) if p.get('sh') else 0); toast=np.clip(toast+.42*(1-aot)+(.45*np.exp(-(V/1.0)**2) if p.get('sh') else 0),0,1); col=mix(rampf(BISC,s),rampf(TOAST,s+.35),np.clip(toast,0,1)); col=mix(col,np.broadcast_to(np.array([44,18,5.]),col.shape),ink); return col
def paint(b,f,X):
    m=b.mat; p=b.p; sd=seed(b.name)+ord(f); U,V,w,h,A=X['U'],X['V'],X['w'],X['h'],X['ao']; sh=U.shape; al=np.ones(sh); gl=np.zeros(sh); iu,iv=X['iu'],X['iv']; aot=np.clip((A-.22)/.62,0,1); eT,eB,eS=V,h-V,np.minimum(U,w-U); nz=h2(iu,iv,np.full(sh,sd))-.5; n2=vn(U,V,1.1,sd)-.5; n4=vn(U,V,2.8,sd+5)-.5; ny=float(X['n'][1]); dk=p.get('dk',0.)
    def edges(s,t=1.8,l=1.0,bo=-1.2,wd=.27): s=np.where(eT<wd,s+t,s); s=np.where((eS<wd)&(eT>=wd),s+l,s); return np.where((eB<wd)&(eT>=wd),s+bo,s)
    if m in('bisc','biscT'):
        main=f=='n'; X2=X if f!='s' else {**X,'U':w-U}; col=biscuit(b,f,X2,sd,main or (f=='s' and m=='biscT'))
        if m=='biscT': al=(qdist(X2['U'],V,p['quad'])>=.45).astype(float)
    elif m=='rim':
        t=(U if p.get('ax',0)==0 else V) if f in 'ns' else (U if w>h else V); L=w if f in 'ns' and p.get('ax',0)==0 else h if f in 'ns' else max(w,h); k=np.floor(t/2.1+h2(np.zeros(sh),np.zeros(sh),np.full(sh,sd))*2); s=4.15+2.0*(h2(k,np.zeros(sh),np.full(sh,sd))-.5)+1.2*n2+.5*nz
        s=np.where(n4<-.24,s-1.2,s); s=edges(s,2.3,1.7,-1.2); s=s+(.9 if f=='u' else -.7 if f=='d' else 0); s=s*(.64+.36*aot); col=rampf(RIM,s)
    elif m=='rivet':
        s={'n':5.2,'s':4.6,'u':6.7,'d':2.2,'e':4.1,'w':4.1}[f]+nz*.5; s=np.where(f in 'ns',np.where(V<.26,s+1.6,np.where(eB<.26,s-1.7,s)),s); s=s*(.80+.20*aot); col=mix(rampf(RIM,s+.55),rampf(BUCK,s+.1),.45)
    elif m in('helm','bronze','cuff'):
        R=HELM if m=='helm' else COPP; pn=p.get('panel',0); s=(3.75 if m=='helm' else 4.0 if m=='cuff' else 3.85+.45*p.get('bright',0))-dk+1.0*n4+.9*n2+.5*nz
        if pn: k=np.floor((U-w/2)/pn+(.5 if int(w/pn)%2 else 0)); s=s+1.0*(h2(k,np.zeros(sh),np.full(sh,sd))-.5); q=((U-w/2)/pn+(.5 if int(w/pn)%2 else 0))%1*pn; s=np.where((q<.25)&(eS>.5),s-.9,s); s=np.where((q>=.25)&(q<.5)&(eS>.5),s+.35,s)
        s=s+(.45-V/h)*.7; sp=vn(U,V,.8,sd+9)>.80; s=np.where(sp,s+.8,s); s=s+(.9 if f=='u' else -.8 if f=='d' else 0); s=s*(.72+.28*aot); col=rampf(R,s); e=np.minimum(np.minimum(eT,eB),eS); ed=(e<.27); se=np.where(eT<.27,6.7,np.where(eB<.27,4.3,5.5))*(.76+.24*aot); col=np.where(ed[...,None],rampf(COPP,se),col)
    elif m in('joint','finger','leather'):
        s=(3.3 if m=='joint' else 4.35 if m=='finger' else 2.8)-dk+1.1*n4+.8*n2+.5*nz+(.45-V/h)*.6; s=s+(.8 if f=='u' else -.7 if f=='d' else 0); s=s*(.70+.30*aot); col=rampf(DARK,s); e=np.minimum(np.minimum(eT,eB),eS); se=np.where(eT<.27,6.5,np.where(eB<.27,3.7,5.3))*(.72+.28*aot)-(.5 if m=='leather' else 0); col=np.where((e<.27)[...,None],mix(rampf(DARK,se),rampf(COPP,se-.4),.40),col)
    elif m=='void': col=rampf(DARK,.55+.5*n2+.7*aot*(f in 'nu'))
    elif m=='brass':
        t=V if p.get('ax',0)==1 and f in 'nsew' else U if w>h else V; k=np.floor(t/2.4+.4); s=3.75+1.3*(h2(k,np.zeros(sh),np.full(sh,sd))-.5)+1.0*n2+.5*nz+(.8 if f=='u' else -.8 if f=='d' else 0)+(.4 if p.get('bright') else 0); s=edges(s,2.7,1.4,-.1); s=s*(.72+.28*aot); col=mix(rampf(BRASS,s+.35),rampf(COPP,s+.35),.60)
    elif m=='buckle':
        s={'n':4.1,'s':3.,'u':6.2,'d':2.2,'e':3.4,'w':3.4}[f]+.9*n2+.5*nz; s=np.where(eT<.27,6.9,np.where(eB<.27,6.4,s)) if f=='n' else s; s=s*(.86+.14*aot); col=rampf(BUCK,s)
    elif m=='grip': t=X['lz']; s=3.2+1.4*((np.floor((t+U*.5)/1.0)%2)-.5)+nz*.6; s=np.where(eS<.27,s+.9,s); col=rampf(WINE,s*(.75+.25*aot))
    elif m in('steel','tip'):
        if m=='steel':
            L=p['len']; t=np.clip((X['lz']+b.size[2]/2)/b.size[2],0,1); z=X['lz']+b.size[2]/2; lat=U if f in 'ud' else V; lw=w if f in 'ud' else h; k=np.floor(z/2.15+h2(np.zeros(sh),np.zeros(sh),np.full(sh,sd))); k2=np.floor(lat/(lw/2)+.0); s=3.45+1.9*(h2(k,k2,np.full(sh,sd))-.5)+.7*(h2(np.floor(z/1.05),np.floor(lat/.95),np.full(sh,sd+3))-.5)+.35*nz+1.5*sm(.50,1.,t)-1.0*np.exp(-(z/1.6)**2)+1.7*ny; s=np.where(np.minimum(lat,lw-lat)<.26,s+1.5,s)
            if p.get('tipc'): s=6.2+1.0*ny+nz*.3
            wm=np.clip(-ny*.55+.10,0,.42)*(.35+.9*(n2+.5))
        else:
            t=(X['lz']+b.size[2]/2)/b.size[2]; hw=b.size[1]/2; al=(np.abs(X['ly'])<=hw*(1-t)+.05).astype(float); s=5.9+1.6*ny+.7*(p['k']%2)+.9*(h2(np.floor(t*3.2),np.floor((X['ly']+3)/1.3),np.full(sh,sd))-.5); wm=np.full(sh,max(0.,-ny*.25))
        col=mix(rampf(STEEL,s),np.broadcast_to(np.array([214,150,92.]),sh+(3,)),wm)
    elif m=='eye':
        x=np.abs(U-w/2); s=np.where((x>.95)&(x<3.1)&(eT>.30)&(eB>.30),5.5,3.3)+np.where((np.abs(x-1.9)<.62)&(np.abs(V-h/2)<.36),1.7,0)+nz*.4; s=np.where((x>=3.1)|(eT<.17)|(eB<.17),2.6,s); col=rampf(EYE,s); gl=np.ones(sh)
    elif m=='hexa': s=3.9+1.3*n4+1.0*n2+nz*.6; s=np.where(vn(U,V,.7,sd+2)>.78,s+1.8,s); s=s*(.68+.32*aot); col=rampf(COPP,s)
    elif m=='crust': s=2.7+1.8*(vn(U*2.2,V*.55,1.0,sd)-.5)+1.0*n2+nz*.8; s=np.where(U<.4,s+1.6,s); s=np.where(w-U<.3,s-1.,s); col=rampf(CRUST,s*(.75+.25*aot))
    elif m=='boot':
        k=np.floor(U/2.35+.25); a=h2(k,np.zeros(sh),np.full(sh,sd)); s=(3.0 if p.get('plank') else 3.4)+(1.7*(a-.5) if p.get('plank') else 0)+.9*(vn(U*2.4,V*.5,1.1,sd)-.5)+.8*n2+.5*nz+(.35-V/h)*.7; q=(U/2.35+.25)%1*2.35; s=np.where((q<.25)&bool(p.get('plank')),s-.8,s); s=s+(.8 if f=='u' else 0); s=s*(.72+.28*aot); col=mix(rampf(DARK,s),rampf(COPP,s*.92),.40+.45*(a>.62)*bool(p.get('plank'))); e=np.minimum(np.minimum(eT,eB),eS); se=np.where(eT<.27,7.0,np.where(eB<.27,3.2,5.5)); col=np.where(((e<.27)&((eT<.27)|(eS<.27)))[...,None],rampf(COPP,se*(.8+.2*aot)),col)
    elif m in('orange','red'):
        k=np.floor(U/1.15); s=4.7-dk+.8*(h2(k,np.zeros(sh),np.full(sh,sd))-.5)+.8*n2+.4*nz+(.4-V/h)*.9+(1.0 if f=='u' else -1.0 if f=='d' else 0); s=edges(s,1.5,.8,-.9); col=rampf(ORNG if m=='orange' else REDP,s*(.78+.22*aot))
    elif m=='cloth':
        c=p['col']; tn=p.get('tone',0.); c=(p['inner'] or c) if f=='n' and p.get('inner') else c; R=CLOTH[c]; wv=.16*(((iu+iv)%2)-.5)-.17*((iv%4)==3)-.08*((iu%4)==3); fo=p.get('fold',0)
        s=(4.0 if c!='gild' else 4.9)+tn*(1.0 if c!='gild' else .6)+wv*(1.0 if c!='gild' else 1.5)+.7*n4+.5*n2
        if c!='gild' and fo:
            t=V/h; pr={1:((0,1.5),(.16,.7),(.44,.1),(.50,-1.3),(.60,.7),(.86,-.1),(1,-1.0)),2:((0,.9),(.22,.3),(.46,-.4),(.54,-1.4),(.64,.5),(.9,-.4),(1,-1.5)),3:((0,1.6),(.2,.7),(.55,.2),(.66,-.9),(.76,.5),(1,-.5)),4:((0,.4),(.3,0),(.42,-.9),(.52,.3),(.8,-.5),(1,-1.3))}[fo]; s=s+np.interp(t+.07*(vn(U*1.,V*.3,1.6,sd)-.5),[a for a,_ in pr],[z for _,z in pr]); s=np.where(w-U<.27,s-.28,s)
        elif c!='gild': s=s+.75*(vn(U*2.6,V*.18,1.0,sd)-.5)*1.4; s=np.where(U<.27,s+.45,s); s=np.where(w-U<.27,s-.65,s); s=np.where((eB<.27)&(h>1.6),s-.5,s)
        else: s=np.where(eT<.27,s+1.0,s); s=np.where(eB<.27,s-1.2,s)
        s=s+(.7 if f=='u' else -.8 if f=='d' else 0)-(1.7 if f=='n' and p.get('inner') else 0); s=s*(.66+.34*aot); col=rampf(R,s)
    elif m=='slash':                                     # barrette lumineuse : beige sombre à la traîne, crème éclatante en tête
        SL=hx('86613f a67d55 c49a6d dab58a ebcca4 f5dfbf fcedd6 fff6e6 fffdf6'); s=.8+p['lv']*.74+{'u':.55,'d':-.9,'n':0,'s':-.35,'e':-.2,'w':-.2}[f]+.55*nz; col=rampf(SL,s); gl=np.ones(sh)
    elif m=='dust': DU=hx('6e5238 8a6c4e a78866 c0a27d d3b893 e3cdac efdfc5 f8efde ffffff'); s=4.3+p['tone']+1.0*nz+(1. if f=='u' else -1.2 if f=='d' else 0); col=rampf(DU,s)
    elif m in('wheat','gildm'):
        s=5.15-dk+.6*n2+.3*nz+(np.where(U/w<.5,.6,-.4)*(f in 'ns') if not p.get('tp') else 0)+(1.2 if f=='u' else -1.5 if f=='d' else 0 if f in 'ns' else -.9)+(.45-V/h)*.7; s=edges(s,.5,.1,-.6); col=rampf(WHEAT if m=='wheat' else GILD,s*(.80+.20*aot))
    else: col=np.full(sh+(3,),200.)
    return col,al,gl
NOSOLID={'tip','slash','dust'}
def build(boxes,W=1024,rays=14,verbose=True,paint=paint,cull=True,maxd=6.,step=64):
    jobs=[];rects=[];PP=[];NN=[];OO=[]
    for bi,b in enumerate(boxes):
        if b.p.get('share') is not None: continue
        for f in b.faces:
            w,h=fdim(f,b.size)
            if w<1e-6 or h<1e-6: continue
            tw,th=(max(1,int(round(w*b.den))),max(1,int(round(h*b.den)))) if 'texels' not in b.p else b.p['texels']
            iv,iu=np.mgrid[0:th,0:tw]; a=(iu+.5)/tw; q=(iv+.5)/th; l=floc(f,a,q); loc=np.stack([l[0]*b.size[0],l[1]*b.size[1],l[2]*b.size[2]],-1); P=b.c+loc@b.R.T; n=b.R@np.array(FN[f],float)
            jobs.append((bi,f,dict(lx=loc[...,0],ly=loc[...,1],lz=loc[...,2],U=a*w,V=q*h,w=w,h=h,P=P,n=n,iu=iu,iv=iv),tw,th)); pd=1 if b.mat in ALPHA else 0; rects.append(((bi,f),tw+2*pd,th+2*pd)); PP.append(P.reshape(-1,3)); NN.append(np.tile(n,(tw*th,1))); OO.append(np.full(tw*th,bi))
    solid=[i for i,b in enumerate(boxes) if b.mat not in NOSOLID]
    if cull:                                             # faces entièrement enfouies dans le même os : supprimées
        P_,N_,O_=np.concatenate(PP),np.concatenate(NN),np.concatenate(OO); op=np.zeros(len(P_)); skip={i for i,b in enumerate(boxes) if b.mat in ALPHA|NOSOLID}
        for bone in sorted({b.bone for b in boxes}):
            ids=[i for i in solid if boxes[i].bone==bone]; m=np.isin(O_,[i for i,b in enumerate(boxes) if b.bone==bone and i not in skip])
            if len(ids)<2 or not m.any(): op[m]=1; continue
            op[m]=1 if bone.startswith('zzz') else ao(P_[m],N_[m],O_[m],boxes,ids,rays=8,maxd=1.5)
        op[np.isin(O_,list(skip))]=1; k=0; keep=[]
        for q,(bi,f,X,tw,th) in enumerate(jobs): keep.append(op[k:k+tw*th].max()>.06); k+=tw*th
        n0=len(jobs)
        for q,(bi,f,X,tw,th) in enumerate(jobs):
            if not keep[q]: boxes[bi].faces=boxes[bi].faces.replace(f,'')
        L_=lambda a:[x for x,z in zip(a,keep) if z]; jobs,rects,PP,NN,OO=map(L_,(jobs,rects,PP,NN,OO)); print('faces cachées supprimées',n0-len(jobs))
    A=ao(np.concatenate(PP),np.concatenate(NN),np.concatenate(OO),boxes,solid,rays=rays,maxd=maxd)
    pos,H=pack_sky(rects,W); HH=int(math.ceil(H/step)*step); img=np.zeros((HH,W,4)); glow=np.zeros((HH,W)); k=0
    for bi,f,X,tw,th in jobs:
        a=A[k:k+tw*th].reshape(th,tw); k+=tw*th
        if tw>2 and th>2: q=np.pad(a,1,'edge'); a=(q[:-2,1:-1]+q[2:,1:-1]+q[1:-1,:-2]+q[1:-1,2:]+2*a)/6
        X['ao']=a; b=boxes[bi]; c,al,g=paint(b,f,X); pd=1 if b.mat in ALPHA else 0; x,y=pos[(bi,f)]; x+=pd; y+=pd
        img[y:y+th,x:x+tw,:3]=c; img[y:y+th,x:x+tw,3]=al*255; glow[y:y+th,x:x+tw]=g*(al>0); b.uv[f]=(x,y,x+tw,y+th)
    for b in boxes:
        if b.p.get('share') is not None: b.uv={f:b.p['share'].uv[f] for f in b.faces if f in b.p['share'].uv}
    img=np.clip(np.round(img),0,255).astype(np.uint8); img[img[...,3]<128]=0; img[...,3]=np.where(img[...,3]>=128,255,0)
    G=np.zeros_like(img); on=(glow>=.5)&(img[...,3]>0); G[on,:3]=img[on,:3]; G[on,3]=255     # masque en tout ou rien (GeckoLib)
    if verbose: print('atlas',W,HH,'utilisé',H,'texels',sum(r[1]*r[2] for r in rects),'faces',len(rects))
    return Image.fromarray(img),Image.fromarray(G)
