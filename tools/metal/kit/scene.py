import json
from dg import *
def R4(v,n=4): return [0. if abs(x)<1e-7 else round(float(x),n) for x in v]
def scene(M,tw,th,k,shift):
    M.finalize(k,shift)
    return dict(tw=tw,th=th,k=k,shift=list(shift),bones=[dict(n=n,p=M.bones[n]['parent'],o=R4(M.bones[n]['O']),r=R4(M.bones[n]['E'])) for n in M.order],cubes=[dict(n=b.name,b=b.bone,s=R4(b.ls),c=R4(b.lc),r=R4(b.lE),f={FULL[f]:[int(v) for v in b.uv[f]] for f in b.uv}) for b in M.boxes])
