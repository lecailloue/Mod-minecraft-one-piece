"""Compile le .bbmodel en .geo.json (format Bedrock 1.12.0, UV par face) sans avoir besoin de Blockbench."""
import json,sys
def r(v): 
    v=round(float(v),5); return int(v) if v==int(v) else v
def compile_geo(bb):
    E={e['uuid']:e for e in bb['elements']}; bones=[]
    def cube(e):
        a,b=e['from'],e['to']; c=dict(origin=[r(-b[0]),r(a[1]),r(a[2])],size=[r(b[i]-a[i]) for i in range(3)])
        if any(e['rotation']): o=e['origin']; q=e['rotation']; c['pivot']=[r(-o[0]),r(o[1]),r(o[2])]; c['rotation']=[r(-q[0]),r(-q[1]),r(q[2])]
        c['uv']={}
        for f in('north','east','south','west','up','down'):
            F=e['faces'].get(f)
            if not F or F.get('texture') is None: continue
            x0,y0,x1,y1=F['uv']; c['uv'][f]=dict(uv=[r(x1),r(y1)],uv_size=[r(x0-x1),r(y0-y1)]) if f in('up','down') else dict(uv=[r(x0),r(y0)],uv_size=[r(x1-x0),r(y1-y0)])
        return c
    def walk(g,parent):
        o,q=g['origin'],g['rotation']; b=dict(name=g['name']); 
        if parent: b['parent']=parent
        b['pivot']=[r(-o[0]),r(o[1]),r(o[2])]
        if any(q): b['rotation']=[r(-q[0]),r(-q[1]),r(q[2])]
        cs=[cube(E[c]) for c in g['children'] if isinstance(c,str)]
        if cs: b['cubes']=cs
        bones.append(b)
        for c in g['children']:
            if isinstance(c,dict): walk(c,g['name'])
    for g in bb['outliner']: walk(g,None)
    w,h,y=bb['visible_box']; return {'format_version':'1.12.0','minecraft:geometry':[{'description':{'identifier':'geometry.'+bb['model_identifier'],'texture_width':bb['resolution']['width'],'texture_height':bb['resolution']['height'],'visible_bounds_width':w,'visible_bounds_height':h,'visible_bounds_offset':[0,y,0]},'bones':bones}]}
if __name__=='__main__': json.dump(compile_geo(json.load(open(sys.argv[1]))),open(sys.argv[2],'w'),separators=(',',':'))
