"""Canon magnétique : canon de bras de 4 blocs. Origine = articulation de l'épaule, axe du canon = -Z ; d = distance devant l'épaule."""
from kit import *
Dz=lambda a,b:(-b,-a)
CO=(0,0,-55.)
def build():
    M=K(); B=M.bone; r=M.r; c=M.c
    B('canon',None,(0,0,0)); B('manche','canon',(0,0,-2)); B('culasse','canon',(0,0,-10)); B('corps','canon',(0,0,-28)); B('bloc_haut','corps',(0,9,-30)); B('bloc_bas','corps',(0,-9,-34)); M.bone2('grille_right','corps',(9,0,-34)); M.bone2('blindage_right','corps',(10,5,-42)); M.bone2('conduits_right','corps',(9,-7,-21)); M.bone2('pince_right','corps',(10,-7,-32)); B('bouche','canon',(0,0,-60)); B('coeur','bouche',CO)
    # ---------------------------------------------------------------- manche et culasse : anneaux de plus en plus larges
    for n,b,ap,a0,a1,m,k in(('manche_n','manche',4.3,-3.4,3.2,'dark',0),('culasse_n1','culasse',5.4,2.8,8,'dark',0),('culasse_n2','culasse',7.0,7.6,14,'dark',.2),('corps_n1','corps',8.2,13,33,'dark',0),('corps_n2','corps',9.0,32,51.6,'dark',.1)): M.disc(n,b,8,ap,*Dz(a0,a1),m,lt=k)
    rg=RS(6)
    def bague(n,bone,ap,w,a0,a1,mats,gap=.5,var=.5):
        """bague de huit plaques irrégulières, avec un rivet une fois sur deux"""
        for i in range(8):
            q=rg.uniform(0,var); m=mats[rg.randint(len(mats))]; b=M.poly(f'{n}_{i}',bone,8,ap+q,w+q,*Dz(a0+rg.uniform(0,.5),a1-rg.uniform(0,.5)),m,only=[i],gap=gap,lt=rg.uniform(-.2,.4))[0]
            if i%2==0 and m!='dark': M.riv(f'{n}_{i}_rivet',b,((.5,.5),),'u',.9,.5,br=m=='bronze')
    bague('manche_b1','manche',5.2,1.6,-3.6,-.6,('mid',),.6,.2); bague('manche_b2','manche',5.7,1.9,-.2,3.2,('plate','plate','mid')); bague('culasse_b1','culasse',6.9,2.,3.6,6.8,('plate','mid')); bague('culasse_b2','culasse',8.1,2.3,7.2,10.8,('plate','bronze','plate','mid')); bague('culasse_b3','culasse',9.3,2.6,11.2,15.,('plate','mid','bronze'),.9)
    i0=len(M.boxes); C='corps'; H='bloc_haut'; L='bloc_bas'; G='grille_right'; A='blindage_right'; T='conduits_right'; P='pince_right'
    # ---------------------------------------------------------------- étage haut : première grille, longerons, bandes de bronze
    r('longeron_right',C,(8.,10.8),(-1.4,1.3),Dz(14.6,31.6),'plate',dk=.15); r('longeron_b_right',C,(7.6,9.8),(-3.4,-1.6),Dz(19,28),'mid',dk=.4)
    r('cadre1_right',G,(7.2,9.7),(1.4,8.0),Dz(19.4,31),'dark',lt=.3); r('grille1_right',G,(9.4,10.),(1.9,7.4),Dz(20.6,29.8),'vent'); r('cadre1_haut_right',G,(7.,10.7),(7.5,9.3),Dz(18.6,30.6),'bronze'); r('cadre1_g_right',G,(8,10.6),(1.3,7.6),Dz(18.4,20.4),'mid',lt=.3); r('cadre1_d_right',G,(8,10.4),(1.3,7.6),Dz(30,31.4),'mid')
    a=r('bride1_right',H,(6.6,11.6),(2.8,10.2),Dz(15.2,18.),'bronze',lt=.2); M.riv('bride1_rivet_right',a,((.5,.22),(.5,.80)),'e',1.1,.5,br=1); c('bride1_biais_right',H,(7.2,10.3,-16.6),(6.4,2.4,3.),'bronze',e=(0,0,-40),lt=.3); r('bride1_dessus_right',H,(0,5.2),(10.8,13.),Dz(15.1,18.1),'bronze',lt=.2)
    a=r('bride2_right',H,(6.8,12.4),(3.8,11.4),Dz(31.6,34.8),'bronze',lt=.1); M.riv('bride2_rivet_right',a,((.5,.2),(.5,.82)),'e',1.1,.5,br=1); c('bride2_biais_right',H,(7.6,11.4,-33.2),(6.6,2.6,3.4),'bronze',e=(0,0,-40),lt=.3); r('bride2_dessus_right',H,(0,5.6),(12,14.2),Dz(31.5,34.9),'bronze',lt=.3)
    # dessus : rails sombres et capots
    r('rail1_right',H,(1.4,4.6),(8.,11.2),Dz(18,31.6),'dark',lt=.6); r('rail1b_right',H,(4.8,7.2),(7.,10.2),Dz(18,31),'mid',dk=.4); r('rail2_right',H,(.6,4.2),(9.,12.6),Dz(35,47),'dark',lt=.7); r('rail2b_right',H,(4.4,7),(9,11.6),Dz(35,40),'mid',dk=.3); r('capot_right',H,(0,3.),(12,15.2),Dz(48,52.4),'plate',lt=.2); r('capot2_right',H,(3.2,6.4),(10.6,13.4),Dz(46,52),'mid',lt=.2)
    M.tube('cable_haut_right',H,[(4.4,8.6,-9.6),(4.4,11.6,-11.6),(4.4,12.9,-15),(4.2,12.8,-19.4),(4,10.8,-22.4)],1.75,'hose',1.45); r('cable_haut_bague_right',H,(2.2,6.6),(10.8,15.1),Dz(16.,17.7),'copper',dk=.4); M.tube('cable_dos_right',H,[(2.4,12.6,-35),(2.2,13.9,-38.6),(2.2,13.9,-43),(2.6,12.6,-47)],1.35,'hose',1.4)
    # ---------------------------------------------------------------- blindage biseauté : trois écailles
    for k,(a0,a1,o) in enumerate(((35.2,40.2,0.),(39.8,48.6,.9),(48.2,53.4,.2))):
        a=r(f'ecaille{k+1}_right',A,(9.2,12.4+o),(1.5,6.8+o*.4),Dz(a0,a1),'plate',lt=.1); M.riv(f'ecaille{k+1}_rivet_right',a,((.86 if k<2 else .5,.42),),'e',1.1,.5); a=c(f'ecaille{k+1}_biais_right',A,(9.0+o*.8,9.2+o*.6,-(a0+a1)/2),(3.,7.4,a1-a0-.1),'plate',e=(0,0,45),lt=.5); M.riv(f'ecaille{k+1}_biais_rivet_right',a,((.80,.5),),'e',1.1,.5) if k==1 else None
    r('jonc_right',A,(8.8,12.2),(-1.3,1.2),Dz(36,53.6),'bronze',lt=.1); r('jonc_bout_right',A,(8.8,12.6),(-1.6,1.4),Dz(50.6,53.8),'bronze',dk=.5)
    # ---------------------------------------------------------------- étage bas : seconde grille
    r('cadre2_right',G,(8,10.8),(-8.4,-1.4),Dz(41,53),'dark',lt=.3); r('grille2_right',G,(10.5,11.1),(-7.9,-1.9),Dz(42.2,51.8),'vent'); r('cadre2_g_right',G,(9.,12),(-8.4,-1.6),Dz(35.6,41.4),'plate',dk=.1); r('cadre2_d_right',G,(8.8,11.9),(-9,-1.4),Dz(52,54.),'mid')
    for k,(a0,a1) in enumerate(((37.4,47.),(46.8,54.4))): c(f'carene{k+1}_right',L,(8.9+.5*k,-10.0-.3*k,-(a0+a1)/2),(2.8,6.6,a1-a0-.1),'plate' if k else 'mid',e=(0,0,-45),dk=.1)
    r('quille1_right',L,(0,6.4),(-11.6,-8.6),Dz(18,31),'dark',lt=.4); r('quille2_right',L,(0,6),(-13.2,-9),Dz(35,46),'mid',dk=.4); r('quille3_right',L,(.6,5),(-14.,-10),Dz(47,53.4),'plate',dk=.3); r('quille4_right',L,(5.4,8.2),(-10.4,-7),Dz(15,20),'mid',dk=.4)
    # brides claires et étrier de bronze du bas
    r('etrier_right',P,(7.6,13),(-4.,-1.6),Dz(27.4,35.6),'bronze',lt=.2)
    for k,(a0,a1) in enumerate(((28.,31.2),(31.8,35.))): a=r(f'bride_bas{k+1}_right',P,(8.4,12.6),(-11.4,-3.8),Dz(a0,a1),'plate',lt=.1-.2*k); M.riv(f'bride_bas{k+1}_rivet_right',a,((.5,.24),),'e',1.,.5); c(f'bride_bas{k+1}_biais_right',P,(8.4,-11.6,-(a0+a1)/2),(2.8,7,a1-a0-.1),'plate',e=(0,0,-52),dk=.2)
    a=r('taquet_right',T,(8.2,11.8),(-8.,-.6),Dz(11.4,14.2),'plate',lt=.2); M.riv('taquet_rivet_right',a,((.5,.25),),'e',1.,.5); r('taquet2_right',T,(6.6,9.6),(-10.8,-7.6),Dz(11.8,15.4),'mid')
    M.tube('gaine1_right',T,[(9.8,-3.2,-14),(10.5,-5.4,-16.4),(10.9,-7.4,-20),(10.6,-7.3,-24),(10.2,-6.2,-28)],1.95,'hose',1.45); r('gaine1_bague_right',T,(8,12.6),(-8.6,-4),Dz(26.2,27.8),'copper',dk=.4); M.tube('gaine2_right',T,[(7.6,-8.6,-14.6),(8.4,-11.2,-17.4),(8.6,-12.5,-21),(8.2,-12.3,-25),(7.8,-11,-29)],1.8,'hose',1.45)
    # petits blocs le long du corps
    for k in range(12): a0=rg.uniform(15,50); y=rg.choice([-1,1])*rg.uniform(5.5,8.5); x=rg.uniform(6.4,8.2); r(f'bloc{k+1}_right',C,(x-1.4,x+1.2),(y-1.1,y+1.1),Dz(a0,a0+rg.uniform(2,4)),('dark','mid','mid')[k%3],lt=rg.uniform(0,.6))
    # ---------------------------------------------------------------- bouche : collier massif, octogone clair, tunnel violet
    Bo='bouche'
    a=r('collier_haut_right',Bo,(10.8,15.),(1.9,7.4),Dz(56.4,64.6),'plate',lt=.1); M.riv('collier_haut_rivet_right',a,((.45,.5),),'e',1.5,.7); a=r('collier_bas_right',Bo,(10.8,15.),(-7.4,-1.9),Dz(56.4,64.6),'plate',dk=.1); M.riv('collier_bas_rivet_right',a,((.45,.5),),'e',1.5,.7); r('collier_mi_right',Bo,(10.8,14.1),(-2,2),Dz(57,64.2),'plate',dk=.45)
    c('collier_biais_h_right',Bo,(10.5,10.4,-60.4),(4.2,8.2,8.),'plate',e=(0,0,45),lt=.4); c('collier_biais_b_right',Bo,(10.5,-10.4,-60.4),(4.2,8.2,8.),'plate',e=(0,0,-45),dk=.2); a=r('collier_dessus_right',Bo,(0,6.6),(11.8,14.8),Dz(55.8,64.8),'plate',lt=.1); r('collier_dessous_right',Bo,(0,6.4),(-14.8,-11.6),Dz(56.4,64.4),'plate',dk=.2)
    r('poignee_pied_right',Bo,(3.6,6),(14.4,17.4),Dz(56.4,65.),'plate',dk=.2); r('poignee_right',Bo,(0,6.4),(16.6,18.6),Dz(55.8,58.4),'mid',lt=.3); r('poignee_av_right',Bo,(0,6.4),(16.2,18.4),Dz(62.4,65.6),'plate',lt=.2); r('sabot_right',Bo,(2.4,6.8),(-17,-14.2),Dz(55,61),'mid',dk=.2); r('sabot2_right',Bo,(0,2.6),(-16.4,-14.4),Dz(57,64),'dark',lt=.7)
    r('col_flanc_right',Bo,(9,12),(-6.6,6.6),Dz(53.6,57),'dark',lt=.8); a=r('col_plaque_right',Bo,(11.4,12.6),(-6,-2),Dz(53.8,56.6),'mid',lt=.2)
    M.mirror(i0)
    M.poly('col',Bo,8,11.4,3.,*Dz(53.2,57.2),'dark',lt=.6); fr=M.poly('cadre',Bo,8,13.1,2.5,*Dz(63.6,67.2),'plate',lt=.45,dz=.08)
    for k in range(8): # renforts en saillie aux angles du cadre
        a=22.5+45*k; q=rz(a); M.box(f'cadre_angle_{k+1}',Bo,(3.7,3.7,2.8),q@np.array([0,12.7,0])+np.array([0,0,-66.2]),np.eye(3),'plate','nsewud',4,lt=.2)
    M.poly('tunnel1',Bo,8,10.8,1.7,*Dz(55,66.4),'dark',lt=.7); M.poly('tunnel2',Bo,8,9.3,1.0,*Dz(55,65.2),'vio',lv=1.5,edge=2.6); M.poly('tunnel3',Bo,8,8.3,1.2,*Dz(54,62.4),'vio',lv=2.0,edge=2.9); M.poly('tunnel4',Bo,8,7.1,1.2,*Dz(53,59.4),'vio',lv=2.9,edge=2.7); M.poly('tunnel5',Bo,8,5.9,1.3,*Dz(52.4,57.2),'vio',lv=3.7,edge=2.4); M.disc('tunnel_fond',Bo,8,9.6,*Dz(50.8,53),'vio',lv=1.7,edge=1.2)
    for k in range(8): a=22.5+45*k; q=rz(a); M.box(f'nervure_{k+1}',Bo,(.8,3.4,8.6),q@np.array([0,8.0,0])+np.array([0,0,-59.6]),q,'vio','nsewud',4,lv=3.2,edge=2.2)
    for k,(s_,z,a,lv) in enumerate(((3.4,2.8,0,8),(4.9,1.7,0,6.9),(4.0,2.2,45,7.2),(6.6,.9,0,5.4),(5.8,.8,45,4.8))): M.box(f'coeur_{k+1}','coeur',(s_,s_,2*z),np.array(CO)+[0,0,-.4*(k==0)],rz(a),'vio','nsewud',4,lv=lv,edge=.8 if k else 0)
    for k in range(6): v=rz(60*k+10)@np.array([3.3+.5*(k%2),0,0]); M.box(f'coeur_eclat_{k+1}','coeur',(1.1,1.1,1.1),np.array(CO)+v+[0,0,-1.4-.5*(k%3)],rz(20*k),'vio','nsewud',4,lv=6.2,edge=.8)
    # ================================================================ effets
    def eclair(n,par,P,t=.62):
        P=np.array(P,float); P[:,2]*=-1; B(n,par,P.mean(0))
        for k,(a,b) in enumerate(zip(P,P[1:])): M.bar(f'{n}_{k+1}',n,a,b,t,t,'bolt',ext=t*.6,lv=7.2,edge=.6)
    eclair('eclair_1','canon',[(3,13,33),(3.6,16.8,34.4),(3.4,17.2,37),(3,20.4,39.6),(3.2,18.6,42.2),(3.6,16.9,44.6),(3.2,17.4,46.4),(2.6,14.8,48.4)]); eclair('eclair_2','canon',[(8,-12,14.6),(8.6,-15.2,16.2),(8.2,-15.9,19),(8.8,-13.2,20.8),(8.4,-14.8,23.4),(8.6,-13.9,25.6),(8,-12.4,28.4)]); eclair('eclair_3','bouche',[(-1.8,.6,58.4),(-4,-.8,59.6),(-5.6,.9,61),(-7.2,.4,62),(-9,1.8,63.4)],.42); eclair('eclair_4','bouche',[(1.4,1.8,58.4),(3,4,59.8),(3.4,5.4,61.4),(5.8,7.2,62.8)],.42); eclair('eclair_5','canon',[(-7,12,20),(-8.4,15,22),(-7.8,16,25),(-9,14.6,27.6),(-7.8,12,30)])
    B('aspiration','bouche',(0,0,-66)); rr=RS(9)
    for g in(1,2):
        n=f'particules_{g}'; B(n,'aspiration',(0,0,-66))
        for k in range(12): a=math.radians(30*k+15*g+rr.uniform(-9,9)); R_=rr.uniform(1.6,2.6); s_=rr.uniform(.12,.30); q=np.array([R_*math.cos(a),R_*math.sin(a),-66-rr.uniform(.2,1.8)]); M.box(f'{n}_{k+1}',n,(s_,s_,s_*rr.uniform(1,2.6)),q,frame_zy(q-np.array([0,0,-66.]),(.1,1,.2)),'bolt','nsewud',10,lv=rr.uniform(5.5,7.5))
    B('rayon','bouche',(0,0,-57)); zz=-57
    for k,(s_,a,lv) in enumerate(((5.2,0,8),(4.6,45,7.8),(7.4,22.5,6.6),(7.2,-22.5,6.2))): L_=8-.35*k; M.box(f'rayon_{k+1}','rayon',(s_,s_*(.52 if k>1 else 1),L_),(0,0,zz-L_/2),rz(a),'beam','nsewud',2,lv=lv,edge=.2)
    for k in range(14): a=math.radians(rr.uniform(0,360)); R_=rr.uniform(4.2,6.4); L_=rr.uniform(.7,2.4); z0=rr.uniform(.6,7.4-L_); M.box(f'rayon_trait_{k+1}','rayon',(rr.uniform(.5,1.2),rr.uniform(.4,.8),L_),(R_*math.cos(a),R_*math.sin(a),zz-z0-L_/2),rz(math.degrees(a)),'beam','nsewud',2,lv=rr.uniform(4.6,7),edge=.4)
    B('souffle','bouche',(0,0,-66))
    for k in range(18): a=math.radians(20*k+rr.uniform(-7,7)); L_=rr.uniform(.35,1.1); R_=1.5+L_/2; v=np.array([math.cos(a),math.sin(a),-rr.uniform(-.1,.5)]); M.box(f'souffle_{k+1}','souffle',(.17,.12,L_),np.array([0,0,-66.])+v*R_,frame_zy(v,(0,0,1)),'bolt','nsewud',10,lv=rr.uniform(5.4,7.6))
    for b in M.boxes: b.c=b.c*EC; b.size=b.size*EC; b.den=b.den/EC
    for q in M.bones.values(): q['W']=q['W']*EC
    return M
EC=.88
FX=dict(particules_1=.02,particules_2=.02,rayon=.02,souffle=.02)
if __name__=='__main__': M=build(); print(len(M.boxes),len(M.order))
