"""Petit moteur : os + cubes peints -> .bbmodel (Blockbench, format libre). Avant = -Z, droite de la creature = +X, 16 unites = 1 bloc."""
import json, math, uuid, base64, io
import numpy as np
from PIL import Image
NS = uuid.UUID("12345678-1234-5678-1234-567812345678")
def uid(s): return str(uuid.uuid5(NS, s))
rad, deg = math.radians, math.degrees
def Rx(a): c, s = math.cos(rad(a)), math.sin(rad(a)); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def Ry(a): c, s = math.cos(rad(a)), math.sin(rad(a)); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rz(a): c, s = math.cos(rad(a)), math.sin(rad(a)); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def E3(r): return Rz(r[2])@Ry(r[1])@Rx(r[0])
def euler(R):
    return [deg(math.atan2(R[2,1],R[2,2])), deg(math.asin(max(-1,min(1,-R[2,0])))), deg(math.atan2(R[1,0],R[0,0]))]
def h(*k):
    n = 1469598103
    for v in k:
        n = ((n ^ (int(v) & 0xffffffff))*16777619) & 0xffffffff; n ^= n >> 13
    n = (n*2654435761) & 0xffffffff
    return ((n >> 8) & 0xffff)/65535
FACES = ["north","south","east","west","up","down"]
CUBES, TILES, DENS = [], {}, 1.5
class Bone:
    def __init__(s, name, parent, pivot):
        s.name, s.parent, s.pivot, s.rot, s.items = name, parent, np.array(pivot, float), [0,0,0], []
        if parent: parent.items.append(s)
    def G(s): return (s.parent.G() if s.parent else np.eye(3))@E3(s.rot)
    def aim(s, R): s.rot = euler((s.parent.G() if s.parent else np.eye(3)).T@R)
def cube(bone, name, fr, to, paint, rot=(0,0,0), origin=None, tile=None, mirror=False, glow=0, dens=None):
    """paint(face, a, b, p, w) -> (r,g,b) ; p = position 0..1 dans le cube, w = position au repos ; un cube miroir reprend la texture de l'autre cote"""
    fr, to = np.array(fr, float), np.array(to, float); D = dens or DENS
    c = dict(name=name, fr=np.minimum(fr,to), to=np.maximum(fr,to), rot=list(rot), tile=tile or name+"#"+str(len(CUBES)), mirror=mirror, glow=glow)
    fr, to = c["fr"], c["to"]; c["origin"] = list(origin if origin is not None else (fr+to)/2)
    if c["tile"] not in TILES:
        d = to-fr; t = {}
        ax = {"north":((1,1,0),(0,-1),(1,-1)),"south":((0,1,1),(0,1),(1,-1)),"east":((1,1,1),(2,-1),(1,-1)),"west":((0,1,0),(2,1),(1,-1)),"up":((0,1,0),(0,1),(2,1)),"down":((0,0,1),(0,1),(2,-1))}
        for f in FACES:
            o,(sa,sd),(ta,td) = ax[f]; na, nb = max(1,round(d[sa]*D)), max(1,round(d[ta]*D)); img = np.zeros((nb,na,4), np.uint8)
            for b in range(nb):
                for a in range(na):
                    p = np.array(o, float); p[sa] += sd*(a+.5)/na; p[ta] += td*(b+.5)/nb
                    img[b,a] = tuple(int(max(0,min(255,x))) for x in paint(f, a, b, p, fr+p*d)[:3])+(255,)
            t[f] = img
        TILES[c["tile"]] = t
    CUBES.append(c); bone.items.append(c); return c
def bounds(root, only=None):
    lo, hi = np.full(3,1e9), np.full(3,-1e9)
    def walk(b, R, t, inn):
        L = E3(b.rot); R2 = R@L; t2 = R@(b.pivot-L@b.pivot)+t; inn = inn or b is only
        for c in b.items:
            if isinstance(c, Bone): walk(c, R2, t2, inn); continue
            if only and not inn: continue
            Q = E3(c["rot"]); o = np.array(c["origin"], float)
            for i in range(8):
                p = np.array([(c["to"] if i>>k&1 else c["fr"])[k] for k in range(3)]); p = R2@(Q@(p-o)+o)+t2
                np.minimum(lo,p,out=lo); np.maximum(hi,p,out=hi)
    walk(root, np.eye(3), np.zeros(3), only is None); return lo, hi
def pack(W=512):
    items = sorted([(t,f,im) for t,fs in TILES.items() for f,im in fs.items()], key=lambda q:(-q[2].shape[0],-q[2].shape[1])); x=y=rh=0; pos,seen={},{}
    for t,f,im in items:
        k=(im.shape,im.tobytes())
        if k in seen: pos[(t,f)]=seen[k]; continue
        hh,w=im.shape[:2]
        if x+w+2>W: x=0; y+=rh; rh=0
        pos[(t,f)]=seen[k]=(x+1,y+1,w,hh); x+=w+2; rh=max(rh,hh+2)
    H=1
    while H<y+rh: H*=2
    A=np.zeros((H,W,4),np.uint8)
    for t,f,im in items:
        px,py,w,hh=pos[(t,f)]; A[py-1:py+hh+1,px-1:px+w+1]=np.pad(im,((1,1),(1,1),(0,0)),'edge')
    return A,pos
def export(root, name, atlas, S=1.0):
    A, POS = atlas; H, W = A.shape[:2]; lo,_ = bounds(root); off = np.array([0,-lo[1]*S,0]); els=[]
    r=lambda v:[round(float(x),4) for x in v]; q=lambda v:r(np.array(v,float)*S+off); idx={id(c):i for i,c in enumerate(CUBES)}
    def walk(b):
        ch=[]
        for i in b.items:
            if isinstance(i,Bone): ch.append(walk(i)); continue
            u=uid(name+i["name"]+str(idx[id(i)])); fc={}
            for f in FACES:
                s={"east":"west","west":"east"}.get(f,f) if i["mirror"] else f; x,y,w,hh=POS[(i["tile"],s)]
                fc[f]={"uv":[x+w,y,x,y+hh] if i["mirror"] else [x,y,x+w,y+hh],"texture":None if f in i.get("skip",()) else 0}
            els.append({"name":i["name"],"box_uv":False,"rescale":False,"locked":False,"light_emission":i["glow"],"render_order":"default","allow_mirror_modeling":True,"from":q(i["fr"]),"to":q(i["to"]),
                        "autouv":0,"color":0,"rotation":r(i["rot"]),"origin":q(i["origin"]),"faces":fc,"type":"cube","uuid":u}); ch.append(u)
        return {"name":b.name,"origin":q(b.pivot),"rotation":r(b.rot),"color":0,"uuid":uid(name+"os"+b.name),"export":True,"mirror_uv":False,"isOpen":b.parent is None,"locked":False,"visibility":True,"autouv":0,"children":ch}
    out=walk(root); buf=io.BytesIO(); Image.fromarray(A).save(buf,"PNG"); tn=name.split("_")[0]+".png"
    json.dump({"meta":{"format_version":"4.10","model_format":"free","box_uv":False},"name":name,"model_identifier":"","visible_box":[10,6,2],"variable_placeholders":"","variable_placeholder_buttons":[],"timeline_setups":[],"unhandled_root_fields":{},
        "resolution":{"width":W,"height":H},"elements":els,"outliner":[out],"textures":[{"path":"","name":tn,"folder":"","namespace":"","id":"0","width":W,"height":H,"uv_width":W,"uv_height":H,"particle":False,"use_as_default":False,"layers_enabled":False,
        "sync_to_project":"","render_mode":"default","render_sides":"auto","frame_time":1,"frame_order_type":"loop","frame_order":"","frame_interpolate":False,"visible":True,"internal":True,"saved":False,"uuid":uid("tex"+tn),
        "source":"data:image/png;base64,"+base64.b64encode(buf.getvalue()).decode()}]}, open(name+".bbmodel","w"))
