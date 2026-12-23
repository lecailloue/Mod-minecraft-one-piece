"""Animations du Titan et du Canon (format Bedrock/GeckoLib). Rotations en degrés, X négatif = penché en avant."""
from dg import *
import canon
pi2=2*math.pi; sin,cos=math.sin,math.cos; SD=(1,-1); DN={1:'right',-1:'left'}; EC=canon.EC
def sm(a,b,x): t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def kf(ks,t):
    if t<=ks[0][0]: return np.array(ks[0][1],float)
    for A,B in zip(ks,ks[1:]):
        if t<=B[0]: q=(t-A[0])/(B[0]-A[0]); q=(B[2](q) if len(B)>2 else q*q*(3-2*q)); return np.array(A[1],float)*(1-q)+np.array(B[1],float)*q
    return np.array(ks[-1][1],float)
quick=lambda q:1-(1-q)**2.6
hit=lambda q:q*q*(1.9-.9*q)
snap=lambda q:1-(1-q)**3
def fige(rot={},pos={},sc={}):
    B={}
    for b,v in rot.items(): B.setdefault(b,{})['rotation']=[[0,[-v[0],-v[1],v[2]]]]
    for b,v in pos.items(): B.setdefault(b,{})['position']=[[0,[-v[0],v[1],v[2]]]]
    for b,v in sc.items(): B.setdefault(b,{})['scale']=[[0,[v]*3 if np.isscalar(v) else list(v)]]
    return dict(length=1,loop=False,linear=True,bones=B)
def anime(L,loop,fn,fps=20):
    """fn(t) -> (rot, pos, échelle) ; toutes les clés sont échantillonnées, l'export retire les inutiles"""
    n=round(L*fps); B={}; prev={}
    for i in range(n+1):
        t=L*i/n; r,p,s=fn(t)
        for b,v in r.items():
            v=np.array(v,float)
            if b in prev:
                w=lambda e:prev[b]+((e-prev[b]+180)%360-180); alt=w(np.array([v[0]+180,180-v[1],v[2]+180])); v1=w(v); v=v if np.abs(v-prev[b]).max()<100 else alt if np.abs(alt-prev[b]).sum()<np.abs(v1-prev[b]).sum()-1e-6 else v1
            prev[b]=v; B.setdefault(b,{}).setdefault('rotation',[]).append([round(t,4),[round(-v[0],3),round(-v[1],3),round(v[2],3)]])
        for b,v in p.items(): B.setdefault(b,{}).setdefault('position',[]).append([round(t,4),[round(-v[0],3),round(v[1],3),round(v[2],3)]])
        for b,v in s.items(): B.setdefault(b,{}).setdefault('scale',[]).append([round(t,4),[round(float(x),4) for x in ([v]*3 if np.isscalar(v) else v)]])
    if loop is True:
        for ch in B.values():
            for c,ks in ch.items():
                if c!='rotation': ks[-1][1]=list(ks[0][1])
                else: d=np.array(ks[-1][1])-ks[0][1]; ks[-1][1]=[round(a+360*round(x/360),3) for a,x in zip(ks[0][1],d)]
    return dict(length=L,loop=loop,linear=True,bones=B)
def arc(a,b):
    a,b=norm(a),norm(b); w=np.cross(a,b); n=np.linalg.norm(w)
    if n<1e-7: return np.eye(3)
    w=w/n; K=np.array([[0,-w[2],w[1]],[w[2],0,-w[0]],[-w[1],w[0],0]]); return np.eye(3)+n*K+(1-a@b)*K@K
def frame2(u,v): u=norm(u); v=np.asarray(v,float); v=norm(v-u*(v@u)); return np.stack([u,v,np.cross(u,v)],1)
# ================================================================== TITAN
S0,E0,W0,P0=np.array([39.,55,0]),np.array([43.,48,1]),np.array([46.6,38.,-6.]),np.array([31.,60,0]); LA,LB=np.linalg.norm(E0-S0),np.linalg.norm(W0-E0)
def bras(r,p,s,T,Rh,pole=(.8,-.2,.6),Re=(0,0,0)):
    """amène le poignet en T (repère du buste, côté droit) avec l'orientation Rh ; au-delà de l'allonge, avant-bras et poing se détachent (aimantés)"""
    d='right' if s>0 else 'left'; m=(lambda R:R) if s>0 else (lambda R:MX@R@MX); RE=fromE(Re); T=np.asarray(T,float); S=P0+RE@(S0-P0); v=T-S; D=np.linalg.norm(v); u=v/D; lim=LA+LB-.15; ex=max(0,D-lim); dd=max(min(D,lim),abs(LA-LB)+.4); q=np.asarray(pole,float); q=norm(q-u*(q@u)); ca=(LA*LA+dd*dd-LB*LB)/(2*LA*dd); K=S+u*LA*ca+q*LA*math.sqrt(max(0,1-ca*ca)); F=S+u*dd
    q0=norm((E0-S0)-norm(W0-S0)*((E0-S0)@norm(W0-S0))); Rb=frame2(K-S,q)@frame2(E0-S0,q0).T; Rf=frame2(F-K,q)@frame2(W0-E0,q0).T
    for b,R in((f'epaule_{d}',RE),(f'bras_{d}',RE.T@Rb),(f'avant_bras_{d}',Rb.T@Rf),(f'poing_{d}',Rf.T@Rh)): r[b]=euler(m(R))
    M_=np.array([s,1,1.]); p[f'avant_bras_{d}']=(Rb.T@(u*ex*.38))*M_; p[f'poing_{d}']=(Rf.T@(u*ex*.62))*M_
FXT=dict(onde_1=.02,onde_2=.02,onde_3=.02,impact_right=.02,impact_left=.02)
def base(t,T=8.,k=1.,spd=1):
    """mécanique permanente : engrenages, cristal, débris, chaînes"""
    a=360*t/T; w=pi2*t/T; r=dict(engr=None); r={}; p={}; s=dict(FXT)
    for d in SD: n=DN[d]; r[f'gear_{n}']=(a*spd,0,0); r[f'rouage_{n}']=(0,0,-d*a*spd); r[f'chaine_{n}']=(2.5*k*sin(2*w+d),0,3.*k*sin(2*w+.8*d)); r[f'levier_{n}']=(7*sin(2*w+d*1.2),0,0)
    r['coeur']=(0,0,a*spd); r['orbite']=(0,a,0); r['sillage']=(0,-2*a,0)
    for i in range(6): r[f'debris_{i+1}']=((a if i%2 else -a),a*(1 if i%3 else -1),0); p[f'debris_{i+1}']=(0,2.4*sin(2*w+i*1.1),0)
    s['coeur']=1+.05*sin(6*w); return r,p,s
def t_idle(t):
    r,p,s=base(t); w=pi2*t/4; b=sin(w); p['corps']=(0,1.5*b,0); r['corps']=(.9*sin(w-.6),1.3*sin(w/2),.8*sin(w/2+.7)); r['masque']=(-1.1*sin(w-1.),1.6*sin(w/2-.5),0); r['machoire']=(1.2+1.2*sin(w-.4),0,0); r['ventre']=(1.2*sin(w-1.2),0,0)
    for d in SD: ph=w-.7-(.35 if d<0 else 0); bras(r,p,d,W0+[.6*cos(ph),1.7*sin(ph),1.2*sin(ph-.6)],rz(1.6*sin(ph-.4))@rx(2.2*sin(ph-.8)),Re=(0,0,1.2*sin(w-.3))); r[f'doigts_{DN[d]}']=(1.8+1.8*sin(ph-1),0,0); r[f'pouce_{DN[d]}']=(0,1.5*sin(ph-1),0)
    return r,p,s
def t_move(t):
    r,p,s=base(t,2.,1.6,1); w=pi2*t/2; r['orbite']=(0,360*t/2,0); p['corps']=(1.2*sin(w),1.4*sin(2*w),-2); r['corps']=(-15+1.4*sin(2*w-.5),0,2.6*sin(w)); r['masque']=(10-1.*sin(2*w),0,-1.5*sin(w)); r['machoire']=(2,0,0); r['ventre']=(-7+2*sin(2*w-1),0,0)
    for d in SD: ph=w+(0 if d>0 else math.pi); bras(r,p,d,W0+[2.5,1.2*sin(2*w-.8)+1,13+3.2*sin(ph)],rz(5)@rx(-24+4*sin(ph-.7)),pole=(.6,-.1,.9),Re=(-4,0,2*sin(ph))); r[f'doigts_{DN[d]}']=(4,0,0); r[f'chaine_{DN[d]}']=(-20+5*sin(2*w+d),0,4*sin(w))
    return r,p,s
RG=np.random.RandomState(21); VOL={}
def t_assemble(t):
    """les modules arrivent de tous côtés, se verrouillent, puis le titan s'élève et rugit"""
    r,p,s=base(t,8.); R0,_,_=t_idle(0); P=[('ventre',.10,.75,(0,-30,18)),('dos',.25,.95,(10,22,52)),('col_right',.40,1.05,(40,36,-26)),('col_left',.48,1.12,(-44,30,-20)),('reacteur',.60,1.25,(6,-22,-58)),('rouage_right',.75,1.3,(26,22,-36)),('rouage_left',.80,1.36,(-30,10,-38)),('masque',.90,1.55,(-8,44,-46)),('cockpit',1.0,1.65,(8,46,20)),('epaule_right',1.10,1.75,(56,30,14)),('epaule_left',1.20,1.85,(-58,26,10)),('chaine_right',1.6,1.9,(6,-12,-8)),('chaine_left',1.6,1.95,(-6,-14,-8)),('poing_right',1.55,2.15,(40,-24,-34)),('poing_left',1.68,2.28,(-42,-20,-38))]
    for d in SD: bras(r,p,d,W0,np.eye(3))
    for n,a,b,o in P:
        if n not in VOL: VOL[n]=RG.uniform(-1,1,3)*[170,200,150]
        q=min(1,max(0,(t-a)/(b-a))); e=q*q*(2.2-1.2*q); sw=sin(math.pi*q); o=np.array(o,float); side=np.cross(o,[0,1,0])*.45; bump=math.exp(-((t-b)/.05)**2) if t>b else 0
        p[n]=np.array(p.get(n,(0,0,0)))+o*(1-e)+side*sw*(1-e)+norm(o)*1.4*bump*0; r[n]=np.array(r.get(n,(0,0,0)))+VOL[n]*(1-e); s[n]=max(.02,sm(a,a+.16,t))
    s['corps']=max(.02,1.06*sm(0,.40,t)-.06*sm(.4,.6,t)); k=sm(2.25,2.7,t); sh=sum(math.exp(-(t-b)/.07) for _,a,b,_ in P if t>=b); p['corps']=(.5*sh*sin(90*t),-14*(1-sm(.9,2.3,t))-2.2*sin(math.pi*sm(2.2,2.5,t))+3*sin(math.pi*sm(2.45,3.1,t)),0)
    roar=sm(2.45,2.62,t)*(1-sm(2.95,3.25,t)); r['corps']=(5*roar,0,0); r['masque']=np.array(r['masque'])+[9*roar,0,0]; r['machoire']=(1.2-14*roar+.0,0,0); s['coeur']=1+.35*roar+.06*sin(40*t)*roar; p['machoire']=(0,-2.2*roar,0)
    for i in range(6): u=sm(.0,.5+.1*i,t); s[f'debris_{i+1}']=max(.02,u); p[f'debris_{i+1}']=(0,14*sin(math.pi*sm(0,2.2,t)),0)
    s['sillage']=max(.02,sm(.1,.6,t)); r['sillage']=(0,-360*sm(0,3.4,t)*2,0); r['orbite']=(0,-360*(1-sm(0,2.4,t)),0)
    u=(t-2.46)/.62
    if 0<u<1: g=snap(u); s['onde_1']=(26*g+.02,max(.02,10*(1-u)),26*g+.02)
    return r,p,s
def t_strike(t):
    """armé du poing droit au-dessus de l'épaule, puis écrasement devant lui ; impact à 0,80 s"""
    r,p,s=base(t,8.); L=2.0; tw=float(kf([(0,0),(.52,-24),(.62,-26),(.80,24,hit),(1.10,20),(2.0,0)],t)); ln=float(kf([(0,0),(.5,9),(.62,10),(.80,-24,hit),(1.1,-20),(2.0,0)],t)); dy=float(kf([(0,0),(.5,6),(.62,6.5),(.80,-13,hit),(.88,-11.5),(1.1,-12),(2.,0)],t)); im=math.exp(-(t-.80)/.10) if t>=.80 else 0.
    p['corps']=(0.6*im*sin(80*t),dy+.8*im*sin(95*t),float(kf([(0,0),(.55,5),(.80,-9,hit),(1.1,-8),(2.,0)],t))); r['corps']=(ln,tw,0); r['masque']=(-.55*ln,-.7*tw,0); r['machoire']=(-10*sm(.55,.75,t)*(1-sm(1.0,1.5,t))+1.2,0,0); r['ventre']=(-.3*ln,0,0)
    Rc=fromE((ln,tw,0)); C=np.array([0,46.,0])+np.array(p['corps']); G=np.array([12.,27.5,-58.]); Tg=np.array([0,46.,0])+Rc.T@(G-C)                    # le poing touche le sol, à 3,5 blocs devant
    w1=np.array([50.,72,20]); T=kf([(0,W0),(.50,w1),(.62,w1+[1,2,2]),(.80,Tg,hit),(1.08,Tg),(1.55,W0+[4,8,-8]),(2.,W0)],t) if not(.80<=t<=1.08) else Tg
    a=float(kf([(0,0),(.50,-70),(.62,-76),(.80,38,hit),(1.08,38),(1.6,-6),(2.,0)],t)); Rh=(Rc.T if .74<t<1.12 else np.eye(3))@ry(0)@rx(a)@rz(float(kf([(0,0),(.5,14),(.8,-6),(1.1,-6),(2,0)],t))); k=sm(.62,.80,t)*(1-sm(1.08,1.4,t)); Rh=fromE(euler(np.eye(3))) @ (slerp(np.eye(3),Rc.T,k)@rx(a)@rz(float(kf([(0,0),(.5,14),(.8,-6),(1.1,-6),(2,0)],t))))
    bras(r,p,1,T,Rh,pole=(.9,.1,.5),Re=(float(kf([(0,0),(.55,-14),(.8,16,hit),(1.1,14),(2,0)],t)),0,float(kf([(0,0),(.55,12),(.8,-4),(2,0)],t)))); r['doigts_right']=(float(kf([(0,0),(.4,7),(2,0)],t)),0,0)
    bras(r,p,-1,kf([(0,W0),(.5,W0+[0,6,-16]),(.62,W0+[0,6,-17]),(.82,W0+[7,8,14],hit),(1.1,W0+[6,7,13]),(2.,W0)],t),rx(float(kf([(0,0),(.55,26),(.82,-26),(1.1,-24),(2,0)],t))),Re=(0,0,0))
    u=(t-.79)/.42
    if 0<=u<1: s['impact_right']=max(.02,22*snap(u)*(1-.55*u*u)); r['impact_right']=(-a,0,0)
    v=(t-.80)/.5
    if 0<v<1: s['onde_1']=(17*snap(v)+.02,max(.02,9*(1-v)),17*snap(v)+.02); p['onde_1']=(12*.9,-30,-58)
    for i in range(6): p[f'debris_{i+1}']=(0,2.4*sin(pi2*t/4+i*1.1)*0+7*sin(math.pi*sm(.80,1.5,t)),0)
    return r,p,s
def slerp(A,B,t):
    R=A.T@B; c=max(-1,min(1,(np.trace(R)-1)/2)); th=math.acos(c)
    if th<1e-5: return B
    w=norm(np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])); K=np.array([[0,-w[2],w[1]],[w[2],0,-w[0]],[-w[1],w[0],0]]); a=th*t; return A@(np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K)
def t_wave(t):
    """bras ouverts, le cristal se charge, trois anneaux balaient le sol à partir de 0,90 s"""
    r,p,s=base(t,8.); c=sm(0,.7,t)*(1-sm(.82,.95,t)); o=sm(.86,1.0,t)*(1-sm(1.9,2.7,t)); vib=c*sm(.35,.8,t); p['corps']=(.35*vib*sin(75*t),7*c+11*o,0); r['corps']=(-7*c+7*o,0,0); r['masque']=(-7*c+9*o,0,0); r['machoire']=(1.2-13*o,0,0); p['machoire']=(0,-2.2*o,0); r['ventre']=(5*c-6*o,0,0); s['coeur']=1+.42*sm(0,.85,t)*(1-sm(1.0,1.5,t))+.07*sin(50*t)*vib; r['coeur']=(0,0,360*sm(0,2.8,t))
    Tc=np.array([31.,45,-24]); To=np.array([66.,52,-2])
    for d in SD: T=kf([(0,W0),(.62,Tc),(.84,Tc+[-1,0,-1]),(1.0,To,hit),(1.9,To+[-1,2,0]),(2.8,W0)],t); T=T+np.array([0,1.2*sin(9*t+d),0])*o; a=float(kf([(0,0),(.62,30),(.84,32),(1.0,-8,hit),(1.9,-6),(2.8,0)],t)); z=float(kf([(0,0),(.62,-16),(.84,-18),(1.0,38,hit),(1.9,34),(2.8,0)],t)); bras(r,p,d,T,rz(z)@rx(a),pole=(.5,.4,.8),Re=(0,0,10*o-5*c)); r[f'doigts_{DN[d]}']=(8*c-6*o,0,0)
    for i in range(3):
        u=(t-.90-.22*i)/1.05
        if 0<u<1: g=snap(u); s[f'onde_{i+1}']=(.02+(36-2*i)*g,max(.02,16*(1-u)**.8),.02+(36-2*i)*g); p[f'onde_{i+1}']=(0,-31+(0 if i else 0)-7*c-0*o+3.5*i*(1-u),0); r[f'onde_{i+1}']=(0,60*u*(1 if i%2 else -1),0)
    for i in range(6): p[f'debris_{i+1}']=(0,12*c-3*o+8*sin(math.pi*sm(.9,1.9,t)),0)
    s['orbite']=1-.35*c+.55*o; r['orbite']=(0,360*sm(0,2.8,t),0); r['sillage']=(0,-360*sm(0,2.8,t),0); s['sillage']=1-.4*c+.6*o; return r,p,s
def titan_anims(): return dict(idle=anime(8.,True,t_idle),move=anime(2.,True,t_move,24),assemble=anime(3.4,False,t_assemble,30),strike=anime(2.,False,t_strike,30),magnetic_wave=anime(2.8,False,t_wave,30))
# ================================================================== CANON
FXC=dict(particules_1=.02,particules_2=.02,rayon=.02,souffle=.02)
def flick(t,i,on=.55): return 1. if h2(int(t*10+1e-6),i,7)<on else .02
def c_base(t,on=.55):
    r,p,s={},{},dict(FXC)
    for i in range(1,6): s[f'eclair_{i}']=flick(t,i,on)
    return r,p,s
def c_idle(t):
    w=pi2*t/4; r,p,s=c_base(t%4.,.5); r['coeur']=(0,0,90*t); s['coeur']=1+.07*sin(3*w); p['bouche']=(0,0,.12*sin(w)); p['canon']=(0,.12*sin(w),0); r['canon']=(.35*sin(w-.5),0,0)
    for d in SD: p[f'conduits_{DN[d]}']=(.12*d*sin(2*w),0,0); p[f'blindage_{DN[d]}']=(.10*d*(1+sin(w-.6)),0,0)
    return r,p,s
def c_assemble(t):
    """les pièces de métal tournoient, se rangent de l'épaule vers la bouche, puis le réacteur s'allume"""
    r,p,s=c_base(t,.6*(t>1.95)); P=[('manche',0.,.5,(4,-14,14)),('culasse',.14,.72,(-22,16,-6)),('corps',.30,.92,(6,-26,-12)),('bloc_haut',.55,1.15,(10,34,-8)),('bloc_bas',.62,1.22,(-8,-30,-16)),('conduits_right',.72,1.30,(34,-12,10)),('conduits_left',.78,1.36,(-34,-14,6)),('grille_right',.82,1.42,(36,8,-10)),('grille_left',.88,1.48,(-36,10,-12)),('pince_right',.95,1.52,(30,-24,-6)),('pince_left',1.0,1.56,(-32,-22,-10)),('blindage_right',1.05,1.64,(34,24,-14)),('blindage_left',1.10,1.70,(-36,22,-16)),('bouche',1.15,1.88,(10,18,-46))]
    for n,a,b,o in P:
        if n not in VOL: VOL[n]=RG.uniform(-1,1,3)*[150,170,210]
        q=min(1,max(0,(t-a)/(b-a))); e=q*q*(2.2-1.2*q); o=np.array(o,float); side=np.cross(o,[0,0,1])*.6; p[n]=o*(1-e)+side*sin(math.pi*q)*(1-e); r[n]=VOL[n]*(1-e); s[n]=max(.02,sm(a,a+.14,t))
    sh=sum(math.exp(-(t-b)/.06) for _,a,b,_ in P if t>=b); p['canon']=(.18*sh*sin(85*t),.18*sh*sin(110*t),.5*sh); k=sm(1.86,2.05,t); s['coeur']=max(.02,1.45*k-.45*sm(2.05,2.3,t)); r['coeur']=(0,0,360*sm(1.8,2.4,t))
    u=(t-1.92)/.4
    if 0<u<1: s['souffle']=max(.02,9*snap(u)*(1-u*u*.6))
    return r,p,s
def c_charge(t):
    """2 s : particules aspirées, cœur qui grossit, tout vibre de plus en plus ; tient la dernière pose, enchaîner sur discharge"""
    k=sm(0,1.9,t); r,p,s=c_base(t,.35+.6*k); v=.32*k*k; p['canon']=(v*sin(120*t),v*sin(97*t),1.6*k); r['canon']=(1.2*k,0,0); s['coeur']=1+.55*k+.08*sin(46*t)*k; r['coeur']=(0,0,540*k); p['coeur']=(0,0,-1.6*k)
    for g in(1,2):
        u=(t/.5+.5*g)%1.; on=sm(0,.25,t); s[f'particules_{g}']=max(.02,12*(1-u)**1.2*on*sm(0,.12,u)); r[f'particules_{g}']=(0,0,(150 if g==1 else -150)*u); p[f'particules_{g}']=(0,0,6*u)
    for d in SD: p[f'blindage_{DN[d]}']=(1.1*d*k,.9*k,0); p[f'pince_{DN[d]}']=(.7*d*k,-.5*k,0); r[f'conduits_{DN[d]}']=(0,0,1.5*k*sin(70*t+d))
    p['bouche']=(0,0,-1.8*k); return r,p,s
def c_fire(t):
    """tir immédiat : rayon de 8 blocs de 0,05 à 1,0 s, recul, puis refroidissement"""
    r,p,s=c_base(t,.95 if t<1.05 else .5); f=sm(0,.05,t)*(1-sm(.95,1.12,t)); k0=1-sm(0,.12,t); rec=float(kf([(0,1.6),(.07,7.5,quick),(.95,5.6),(1.35,-.6),(1.8,0)],t)); j=f*.35; p['canon']=(j*sin(130*t),j*sin(107*t),rec); r['canon']=(float(kf([(0,1.2),(.08,5.5,quick),(.95,3.6),(1.8,0)],t)),0,0); s['coeur']=1+.55*k0+.9*f+.12*sin(60*t)*f; r['coeur']=(0,0,540+720*sm(0,1.8,t)); p['coeur']=(0,0,-1.6*k0)
    g=1+.10*sin(70*t); Lz=(16.*sm(.02,.12,t)); s['rayon']=(max(.02,1.4*g*f),max(.02,1.4*g*f),max(.02,Lz if f>.03 else .02)); r['rayon']=(0,0,260*t)
    u=(t/.3)%1. if t<.95 else 1; s['souffle']=max(.02,(13 if t<.3 else 9)*snap(u)*(1-.7*u*u)*(t<.95)); r['souffle']=(0,0,70*int(t/.3))
    b=float(kf([(0,1),(.08,1.7,quick),(.95,1.5),(1.5,0)],t))
    for d in SD: p[f'blindage_{DN[d]}']=(1.1*d*b,.9*b,0); p[f'pince_{DN[d]}']=(.7*d*b,-.5*b,0); r[f'conduits_{DN[d]}']=(0,0,2.*f*sin(80*t+d))
    p['bouche']=(0,0,float(kf([(0,-1.8),(.07,2.4,quick),(.95,1.4),(1.5,0)],t))); return r,p,s
def canon_anims(): return dict(idle=anime(4.,True,c_idle),assemble=anime(2.4,False,c_assemble,30),charge=anime(2.,'hold',c_charge,30),discharge=anime(1.8,False,c_fire,30))
TIR=dict(jambe_right=(-32,0,8),genou_right=(-22,0,0),jambe_left=(46,0,-8),genou_left=(-44,0,0),buste=(-7,-10,0),tete=(6,8,0),bras_right=(-30,0,16),coude_right=(40,0,0),monture=(9,10,0),bras_left=(82,0,0),cape_1=(-36,10,12),cape_2=(-24,12,8),cape_3=(16,10,6)); YT=-1.1
def pose_tir(): return fige(TIR,{'joueur':(0,YT,0)},dict(FXC,coude_left=.02))
FACE=dict(bras_left=(86,0,0),bras_right=(0,0,3),jambe_right=(0,0,3),jambe_left=(0,0,-3),monture=(0,16,0),cape_1=(-8,0,0),cape_2=(-6,0,0),cape_3=(-4,0,0))
def pose_face(): return fige(FACE,{'monture':(-2,0,0)},dict(FXC,coude_left=.02))

def porte(fn):
    """ajoute la pose du tireur (jambes écartées, recul, cape au vent) à une animation du canon"""
    def g(t):
        r,p,s=fn(t); q={k:np.array(v,float) for k,v in TIR.items()}; rec=p['canon'][2] if 'canon' in p else 0; q['buste']+=[.55*rec,0,0]; q['tete']+=[-.4*rec,0,0]; q['bras_right']+=[-2.2*rec,0,rec]; q['jambe_left']+=[-.8*rec,0,0]; q['genou_left']+=[.6*rec,0,0]
        for k in range(3): q[f'cape_{k+1}']+=np.array([(3.+3*k)*sin(6*t-.9*k)-1.6*rec,2*sin(4*t-k),2.5*sin(5*t-.8*k)])
        q.update({k:v for k,v in r.items() if k not in q}); p['joueur']=(0,YT+.12*sin(1.6*t),0); s.setdefault('coude_left',.02); return q,p,s
    return g
def p_assemble(t): r,p,s=c_assemble(t); s['coude_left']=max(.02,1-sm(.12,.30,t)); return r,p,s
def p_shoot(t): return c_charge(t) if t<2 else c_fire(t-2)
def porteur_anims(): return dict(aim=anime(4.,False,porte(c_idle)),assemble=anime(2.4,False,porte(p_assemble),30),shoot=anime(3.8,False,porte(p_shoot),30))
