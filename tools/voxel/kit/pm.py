"""Peinture métal magnétique : acier clair, fer sombre, cuivre, bronze, gaines, lueurs violettes (4 texels par unité)."""
from pg import *
import pg
pg.ALPHA|={'spk'}; pg.NOSOLID|={'spk','bolt','ring','spark','beam','debfx'}
STL=hx('1c1720 342d38 504753 6d636e 8a7f89 a79ca4 c3b9be ddd5d8 f7f2f2')
DRK=hx('08070b 121017 1d1a24 2b2633 3b3543 4f4858 686070 877d8c aca2ae')
MID=hx('110e15 211c27 332d39 48404d 5f5663 78 6e7a'.replace('78 6e7a','786e7a')+' 958a95 b4aab1 d8d0d5')
COP=hx('260d06 52220d 833c15 b0561f d5742c ee9444 fdb76b ffd89a fff0cd')
BRZ=hx('1f0f0b 3a2018 5c3526 804c33 a36644 c28359 dba277 efc49d ffe6cb')
HOS=hx('0a0a10 15151d 22222d 32323f 454553 5c5b6c 7a788a 9e9cac c9c7d2')
VIO=hx('1a0838 321070 5318a8 7628e0 9a48ff b974ff d6a4ff efd4ff fffaff')
WRM=hx('6a2604 a8480a dc7414 f99a28 ffbe4c ffd974 ffeca2 fff8d4 ffffff')
SKN=hx('4a2a20 7a4a38 a06a50 c48a6a dda482 edbb9a f8cfb0 ffe2c9 fff2e2')
HAI=hx('150b09 24130f 351e18 482a21 5c382c 734a3a 8f624e b08470 d2ac98')
RED=hx('240709 3e0d11 5a151a 761e24 902a2f a93a3d c35652 da7c74 f0aca2')
SHT=hx('3a3438 554d51 716769 8e8383 aaa09d c2b9b4 d8d0ca ebe5df fbf8f4')
SUI=hx('0c0b10 16151c 22212a 31303b 42414d 565563 71707e 92919e b9b8c2')
LEA=hx('180d0a 2a1811 40261b 5a3727 754a35 916248 b08262 cfa685 ecccb0')
RP=dict(plate=STL,dark=DRK,mid=MID,copper=COP,bronze=BRZ,hose=HOS,skin=SKN,hair=HAI,red=RED,shirt=SHT,suit=SUI,leather=LEA,chain=MID)
one=lambda sh,k:np.full(sh,k)
def cells(U,V,cu,cv,sd):
    oy=h2(0,0,sd)*.8; j=np.floor(V/cv+oy); q=U/cu+h2(j,one(U.shape,1),one(U.shape,sd)); i=np.floor(q); du=(q-i)*cu; dv=(V/cv+oy-j)*cv; return i,j,du,dv
def paint(b,f,X):
    m=b.mat; p=b.p; sd=seed(b.name)+ord(f); U,V,w,h,A=X['U'],X['V'],X['w'],X['h'],X['ao']; sh=U.shape; al=np.ones(sh); gl=np.zeros(sh); iu,iv=X['iu'],X['iv']; aot=np.clip((A-.20)/.62,0,1); eT,eB,eS=V,h-V,np.minimum(U,w-U); nz=h2(iu,iv,one(sh,sd))-.5; n2=vn(U,V,.9,sd)-.5; n4=vn(U,V,2.6,sd+5)-.5; dk=p.get('dk',0.); lt=p.get('lt',0.); ny=float(X['n'][1]); fc=1.55*max(ny,0)-1.5*max(-ny,0); lo=.42+.58*aot; px=1/b.den+.02
    def rim(s,t,l,bo): s=np.where(eT<px,s+t,s); s=np.where((eS<px)&(eT>=px),s+l,s); return np.where((eB<px)&(eT>=px)&(eS>=px),s+bo,s)
    if m in('plate','dark','mid','bronze','suit','leather','shirt','chain'):
        met=m in('plate','mid','bronze'); s={'plate':4.2+(.55-1.1*V/h)*min(1.,h/6.),'dark':2.75,'mid':3.7,'bronze':4.1,'suit':3.6,'leather':3.9,'shirt':5.0,'chain':3.3}[m]-dk+lt+fc+.9*n4+.65*n2+.32*nz
        g=vn(U*.32,V*2.0,1.0,sd+3)-.5 if w>=h else vn(U*2.0,V*.32,1.0,sd+3)-.5; s=s+(.9 if met else .5)*g
        cu,cv={'plate':(9.5,6.4),'mid':(4.2,3.4),'dark':(3.3,2.5),'bronze':(5.5,3.2)}.get(m,(3.,2.6))
        if max(w,h)>cu*.9 and min(w,h)>1.5:
            i,j,du,dv=cells(U,V,cu,cv,sd); s=s+(.75 if m=='plate' else .9)*(h2(i,j,one(sh,sd+2))-.5); sm_=((du<px*.5+.12)|((dv<px*.5+.12)&(h>cv*.9))); s=np.where(sm_,s-(.8 if m=='plate' else .75),s); s=np.where(~sm_&(dv<px*1.5+.12)&(h>cv*.9),s+.3,s)
        if met and min(w,h)>1.6:                                       # éclats et rayures en crochet
            r=np.random.RandomState(sd)
            for _ in range(int(w*h/17+r.rand())):
                a,c=r.randint(0,max(1,sh[1]-1)),r.randint(1,max(2,sh[0]-1)); L=r.randint(2,6); hz=r.rand()<(.7 if w>=h else .35); q=(iv==c)&(iu>=a)&(iu<a+L) if hz else (iu==a)&(iv>=c)&(iv<c+L); s=np.where(q,s-r.uniform(.9,1.7),s); q2=(iu==a+L-1)&(iv>=c)&(iv<c+r.randint(1,3)) if hz else (iv==c)&(iu>=a)&(iu<a+2); s=np.where(q2,s-1.1,s); s=np.where(np.roll(q,1,0 if hz else 1)&~q&~q2,s+.5,s)
        s=rim(s,*({'plate':(2.5,1.7,-.2),'mid':(1.7,1.0,-.5),'bronze':(1.9,1.2,-.6)}.get(m,(1.35,.6,-.5)))) if min(w,h)>.6 else s+.5
        for q in p.get('holes',{}).get(f,[]): s=np.where((U>=q[0]*w)&(U<=q[2]*w)&(V>=q[1]*h)&(V<=q[3]*h),.4,s)
        col=rampf(RP[m],s*lo)
        if m=='plate': e=np.minimum(eB,eS)<px; col=np.where(e[...,None],mix(col,np.broadcast_to(np.array([236,176,146.]),col.shape),.20*lo),col)      # reflet chaud sur les arêtes
        for q in p.get('lum',{}).get(f,[]):                            # fenêtre violette encastrée
            I=(U>=q[0]*w)&(U<=q[2]*w)&(V>=q[1]*h)&(V<=q[3]*h); c=rampf(VIO,5.2+1.6*(vn(U,V,1.,sd)-.5)); col=np.where(I[...,None],c,col); gl=np.where(I,1.,gl)
    elif m=='rivet': s={'u':6.8,'d':2.4}.get(f,4.9)+nz*.3; s=np.where((V<h*.4)&(f in 'nsew'),s+1.5,s); s=np.where((V>h*.7)&(f in 'nsew'),s-1.3,s); col=rampf(BRZ if p.get('br') else STL,s*(.75+.25*aot))
    elif m in('copper','hose'):                                        # anneaux : clair au centre, sombre aux bords
        k=p.get('k',0); s=(4.4 if m=='copper' else 3.3)-dk+lt+.8*fc+(.5 if k%2 else -.2)+.7*n2+.35*nz; s=rim(s,1.8,.6,-1.6); col=rampf(RP[m],s*(.62+.38*aot))
    elif m=='spk':
        al=(np.abs(U-w/2)<=(V/h)*w/2+.05).astype(float); s=4.7+1.7*ny+2.1*X['n'][0]-.8*V/h+.5*n2+.3*nz+(.9*(np.abs(np.abs(U-w/2)-(V/h)*w/2)<.28)); col=mix(rampf(STL,s),np.broadcast_to(np.array([240,190,158.]),sh+(3,)),.14)
    elif m=='core':                                                    # cristal du réacteur : toile hexagonale
        q=X['P']-np.array(p['ctr']); x,y=q[...,0],q[...,1]; a=np.arctan2(y,x); rr=np.hypot(x,y); hxr=np.max([np.abs(x*math.cos(t)+y*math.sin(t)) for t in(math.pi/6,math.pi/2,5*math.pi/6)],0); s=6.6-.72*hxr+.9*(vn(x+40,y+40,1.3,9)-.5); fa=np.floor((a+math.pi)/(math.pi/3)); s=s+.7*(h2(fa,np.floor(hxr/2.1),one(sh,4))-.5); ln=np.abs(((a/(math.pi/3))+.5)%1-.5)*math.pi/3*rr; s=np.where((ln<.17)&(rr>1.2),s+1.7,s)
        for R0 in(2.1,3.9): s=np.where(np.abs(hxr-R0)<.15,s+1.5,s)
        s=np.where(rr<1.5,8,s); col=rampf(VIO,s); gl=np.ones(sh)
    elif m=='eye': d=np.minimum(np.minimum(U,w-U)*.9,np.minimum(V,h-V)*1.3); s=5.0+2.4*np.clip(d/.9,0,1)+.4*nz-(0 if f in 'ns' else 1.); col=mix(rampf(VIO,s),np.broadcast_to(np.array([255,150,250.]),sh+(3,)),.16); gl=np.ones(sh)
    elif m=='strip': t=np.minimum(U,w-U) if h>=w else np.minimum(V,h-V); q=np.minimum(w,h)/2; s=4.6+3.0*np.clip(t/max(q,.1),0,1)**.8+.6*(vn(U,V,1.4,sd)-.5); col=rampf(VIO,s); gl=np.ones(sh)
    elif m in('vio','ring','bolt','beam'): s=p.get('lv',5.)+.8*(vn(U,V,1.1,sd)-.5)+.35*nz+.5*fc; s=np.where(np.minimum(np.minimum(eT,eB),eS)<px,s+p.get('edge',1.2),s) if min(w,h)>.8 else s; col=rampf(VIO,s); gl=np.ones(sh)
    elif m=='vent':                                                    # grille : barres blanches sur fond violet sombre
        n=p.get('n',4); u=(U/w-.10)/.80*n; q=u%1; on=(u>=0)&(u<n)&(q>.24)&(q<.76)&(V>h*.10)&(V<h*.90); near=(u>=-.1)&(u<n+.1)&(V>h*.04)&(V<h*.96); s=np.where(on,7.2+.9*np.where((q>.36)&(q<.64),1,0),np.where(near,1.9+.5*n2,.8)); col=rampf(VIO,s); gl=near.astype(float) if f in 'ew' else on*0.; col=col if f in 'ew' else rampf(DRK,2.2+n2)
    elif m=='lamp': s=5.6+1.6*np.clip(1-np.hypot((U-w/2)/w,(V-h/2)/h)*2,0,1)+.4*nz; col=rampf(WRM,s); gl=np.ones(sh)
    elif m=='spark': col=rampf(WRM,5.2+p.get('lv',0)+nz); gl=np.ones(sh)
    elif m=='skin':
        s=5.0+fc*.5+.5*n2+.25*nz; s=s*(.78+.22*aot); col=rampf(SKN,s)
        if f=='n' and p.get('face'):
            x=U-w/2; E=np.abs(np.abs(x)-1.9)
            if p['face']=='pilot': wht=(E<1.0)&(np.abs(V-4.4)<.52); ir=wht&(np.abs(x)<1.95); col=np.where(wht[...,None],np.array([244,242,246.]),col); col=np.where(ir[...,None],np.array([62,92,190.]),col); br=(E<1.1)&(np.abs(V-3.4)<.28); col=np.where(br[...,None],HAI[3],col)
            else: ey=(np.abs(np.abs(x)-1.75)<.52)&(np.abs(V-4.6)<1.02); col=np.where(ey[...,None],np.array([26,16,20.]),col)
            mo=(np.abs(x)<1.0)&(np.abs(V-6.6)<.2); col=np.where(mo[...,None],SKN[2],col)
    elif m=='hair': k=np.floor(U/1.2+h2(0,0,sd)); s=3.7+dk*-1+lt+fc*.8+1.1*(h2(k,k*0,one(sh,sd))-.5)+.6*n2+.3*nz; s=rim(s,1.3,.5,-.5); col=rampf(HAI,s*lo)
    elif m=='red': s=4.3-dk+lt+fc*.8+.9*(vn(U*2.,V*.25,1.0,sd)-.5)+.6*n4+.25*nz; s=rim(s,1.1,.5,-.6); col=rampf(RED,s*lo)
    elif m=='void': col=rampf(DRK,.5+.4*n2)
    else: raise KeyError(m)
    return col,al,gl
