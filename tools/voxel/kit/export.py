"""Export : .bbmodel (Blockbench), .geo.json, .animation.json, texture et masque lumineux, pour GeckoLib."""
import json,uuid,base64,random,os,math,warnings; warnings.filterwarnings('ignore')
from dg import *
import pg,pm,scene,geo_compile
rd=random.Random(91); uid=lambda: str(uuid.UUID(int=rd.getrandbits(128),version=4)); R=lambda v,n=4:[0 if abs(x)<10**-n/2 else round(float(x),n) for x in v]; TOL=dict(rotation=.05,position=.02,scale=.004); COL=dict(plate=0,mid=7,dark=7,copper=2,bronze=2,hose=6)
def slim(ks,tol):
    if len(ks)<3: return ks
    V=np.array([k[1] for k in ks],float); T=np.array([k[0] for k in ks],float); st=[(0,len(ks)-1)]; K={0,len(ks)-1}
    while st:
        a,b=st.pop()
        if b-a<2: continue
        f=((T[a+1:b]-T[a])/(T[b]-T[a]))[:,None]; e=np.abs(V[a]*(1-f)+V[b]*f-V[a+1:b]).max(1); i=int(e.argmax())
        if e[i]>tol: m=a+1+i; K.add(m); st+=[(a,m),(m,b)]
    return [ks[i] for i in sorted(K)]
def go(M,name,W,AN,out,box,opened=(),rays=26):
    os.makedirs(out,exist_ok=True); im,gl=pg.build(M.boxes,W=W,rays=rays,paint=pm.paint,verbose=False); H=2**math.ceil(math.log2(im.height)); q=[]
    from PIL import Image
    for i in(im,gl): z=Image.new('RGBA',(W,H)); z.paste(i,(0,0)); q.append(z)
    im,gl=q; im.save(f'{out}/{name}.png'); gl.save(f'{out}/{name}_glowmask.png'); M.finalize(1.,(0,0,0)); json.dump(scene.scene(M,W,H,1.,(0,0,0)),open(f'{name}.json','w')); im.save(f'{name}_t.png'); gl.save(f'{name}_g.png'); json.dump(AN,open(f'{name}_anims.json','w')); els=[]
    for b in M.boxes:
        s=b.ls; lo=b.lc-s/2; F={n:dict(uv=[int(v) for v in b.uv[f]],texture=0) if f in b.uv else dict(uv=[0,0,0,0],texture=None) for f,n in FULL.items()}
        els.append(dict(name=b.name,box_uv=False,rescale=False,locked=False,light_emission=0,render_order='default',allow_mirror_modeling=True,**{'from':R(lo),'to':R(lo+s)},autouv=0,color=COL.get(b.mat,5),inflate=0,rotation=R(b.lE),origin=R(b.lc),faces=F,type='cube',uuid=uid()))
    bu={n:uid() for n in M.order}; kids={n:[] for n in M.order}; own={n:[] for n in M.order}
    for n in M.order:
        p=M.bones[n]['parent']; p and kids[p].append(n)
    for e,b in zip(els,M.boxes): own[b.bone].append(e['uuid'])
    grp=lambda n:dict(name=n,origin=R(M.bones[n]['O']),rotation=R(M.bones[n]['E']),color=0,uuid=bu[n],export=True,mirror_uv=False,isOpen=n in opened,locked=False,visibility=True,autouv=0,children=own[n]+[grp(m) for m in kids[n]]); L=[]; J={}; nk=0
    for n,a in AN.items():
        an={}; B={}
        for b,chs in a['bones'].items():
            K=[]; B[b]={}
            for c,ks in chs.items():
                idv=[1,1,1] if c=='scale' else [0,0,0]; ks=slim(ks,TOL[c])
                if all(np.abs(np.array(v)-ks[0][1]).max()<1e-6 for _,v in ks): ks=ks[:1]
                if len(ks)==1 and np.abs(np.array(ks[0][1])-idv).max()<1e-6: continue
                nk+=len(ks); K+=[dict(channel=c,data_points=[dict(zip('xyz',R(v,3)))],uuid=uid(),time=round(t,4),color=-1,uniform=c=='scale' and max(v)-min(v)<1e-6,interpolation='linear') for t,v in ks]; B[b][c]={(f'{t:.4f}'.rstrip('0').rstrip('.') if t%1 else f'{int(t)}.0'):{'vector':R(v,3)} for t,v in ks}
            if K: an[bu[b]]=dict(name=b,type='bone',keyframes=K)
            else: del B[b]
        lp={True:'loop',False:'once','hold':'hold'}[a['loop']]; L.append(dict(uuid=uid(),name=f'animation.{name}.{n}',loop=lp,override=False,length=a['length'],snapping=30,selected=False,anim_time_update='',blend_weight='',start_delay='',loop_delay='',animators=an)); J[f'animation.{name}.{n}']={**({'loop':True} if a['loop'] is True else {'loop':'hold_on_last_frame'} if a['loop']=='hold' else {}),'animation_length':a['length'],'bones':B}
    tx=dict(name=f'{name}.png',folder='',namespace='',id='0',width=W,height=H,uv_width=W,uv_height=H,particle=False,render_mode='default',render_sides='auto',visible=True,internal=True,saved=False,uuid=uid(),source='data:image/png;base64,'+base64.b64encode(open(f'{out}/{name}.png','rb').read()).decode())
    bb=dict(meta=dict(format_version='4.10',model_format='bedrock',box_uv=False),name=name,model_identifier=name,visible_box=box,variable_placeholders='',resolution=dict(width=W,height=H),elements=els,outliner=[grp(n) for n in M.order if not M.bones[n]['parent']],textures=[tx],animations=L)
    D=lambda o,p:json.dump(o,open(p,'w'),separators=(',',':')); D(bb,f'{out}/{name}.bbmodel'); D({'format_version':'1.8.0','animations':J},f'{out}/{name}.animation.json'); D(geo_compile.compile_geo(bb),f'{out}/{name}.geo.json'); print(name,len(els),'cubes',len(M.order),'os',(W,H),nk,'clés',{f:os.path.getsize(f'{out}/{f}')//1024 for f in sorted(os.listdir(out)) if f.startswith(name)})
if __name__=='__main__':
    import titan,canon,perso,porteur,anims,sys
    w=sys.argv[1:] or ['t','c','p']
    if 't' in w: go(titan.build(),'titan_magnetique',2048,anims.titan_anims(),'out/titan',[12,8,3],('titan','corps'))
    if 'c' in w: go(canon.build(),'canon_magnetique',1024,anims.canon_anims(),'out/canon',[14,4,0],('canon',))
    if 'p' in w: go(porteur.build(),'canon_avec_personnage',1024,anims.porteur_anims(),'out/canon',[14,4,1],('joueur',))
