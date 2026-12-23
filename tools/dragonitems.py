"""Les deux butins du dragon des tempetes, en 32 x 32 : l'ecaille azur et le coeur de tempete. Usage : python3 tools/dragonitems.py"""
import json, math
from PIL import Image
RES = "src/main/resources/assets/onepiecemod/"
OUT = (16, 24, 48, 255)
def lerp(a, b, k): k = max(0, min(1, k)); return tuple(int(x+(y-x)*k) for x, y in zip(a, b))
def ramp(cols, k): k = max(0, min(.9999, k))*(len(cols)-1); i = int(k); return lerp(cols[i], cols[i+1], k-i)
def outline(im, col=OUT):
    p = im.load(); q = im.copy(); o = q.load()
    for y in range(32):
        for x in range(32):
            if p[x,y][3] == 0 and any(0 <= x+a < 32 and 0 <= y+b < 32 and p[x+a,y+b][3] for a, b in ((1,0),(-1,0),(0,1),(0,-1))): o[x,y] = col
    return q
BLUE = [(18,58,120), (28,92,172), (40,130,214), (74,172,238), (140,214,252)]; GOLD = [(122,78,24), (184,126,40), (228,176,72), (252,224,136)]
def scale():
    im = Image.new("RGBA", (32, 32)); p = im.load()
    for y in range(32):
        for x in range(32):
            u, v = ((x-15.5)-(y-15.5))/math.sqrt(2), ((x-15.5)+(y-15.5))/math.sqrt(2)  # u : le long de l'ecaille, vers le haut a droite ; v : en travers
            k = (u+18.5)/37
            if not 0 < k < 1: continue
            half = 9.4*math.sin(math.pi*k**.82)**.62; low = -half*.92; mid = 2.2*math.sin(math.pi*k)
            if not low+mid*.4 < v < half: continue
            if v > half-2.6: p[x,y] = ramp(GOLD, .30+.62*(1-abs(v-half+1.3)/1.6)*(.6+.4*k))+(255,); continue
            # de petites ecailles en quinconce
            row = math.floor(u/4.6); a = (u/4.6)-row; b = (v+(row % 2)*2.6)/5.2; b = abs((b % 1)-.5)*2; edge = a > .82-.55*b*b
            light = .34+.34*k+.26*(1-(v-low)/(half-low))-(0 if not edge else .34)+(.16 if .25 < a < .5 and b < .35 else 0)
            p[x,y] = ramp(BLUE, light)+(255,)
    return outline(im)
def heart():
    im = Image.new("RGBA", (32, 32)); p = im.load(); cx, cy = 15.5, 17
    def bolt(pts, c0, c1, wide=False):
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            n = max(abs(x1-x0), abs(y1-y0), 1)
            for i in range(n+1):
                x, y = round(x0+(x1-x0)*i/n), round(y0+(y1-y0)*i/n)
                for dx in ((0, 1) if wide else (0,)):
                    if 0 <= x+dx < 32 and 0 <= y < 32: p[x+dx,y] = (c0 if dx == 0 else c1)+(255,)
    # eclairs autour
    C, W = (96,196,250), (214,244,255)
    for pts in ([(7,10),(4,8),(5,5),(2,3)], [(25,10),(27,7),(26,5),(29,2)], [(6,22),(3,23),(4,26),(1,28)], [(25,23),(28,24),(27,27),(30,29)], [(4,16),(1,15),(0,17)], [(27,16),(30,15),(31,17)]): bolt(pts, C, C); p[pts[-1]] = W+(255,)
    # le coeur
    for y in range(32):
        for x in range(32):
            d = math.hypot(x-cx, y-cy); a = math.atan2(y-cy, x-cx)
            if d < 7.6:
                swirl = .10*math.sin(a*3+d*1.1); k = 1-d/7.6+swirl; c = ramp([(20,60,150), (32,110,214), (70,178,248), (170,232,255), (255,255,255)], k*1.05); p[x,y] = c+(255,)
            elif 8.2 < d < 11.2 and not (abs(a+math.pi/2) < .42 or abs(a-math.pi/2) < .30):  # deux griffes d'or
                taper = min(1, (min(abs(a+math.pi/2)-.42, abs(a-math.pi/2)-.30))/.5); 
                if abs(d-9.7) < .55+1.05*taper: p[x,y] = ramp(GOLD, .25+.75*(1-(d-8.2)/3)*(.7+.3*(1 if y < cy else 0)))+(255,)
    for x, y, c in ((15,29,2), (16,29,1), (15,28,3), (16,28,2), (14,28,1), (17,28,1), (15,30,1)): p[x,y] = GOLD[c]+(255,)
    # l'eclair qui le coiffe
    G, L = (252,232,160), (255,252,232)
    for y, x0, x1 in ((0,17,20),(1,16,19),(2,15,18),(3,14,18),(4,14,20),(5,16,19),(6,15,18),(7,15,17),(8,14,16),(9,14,15)):
        for x in range(x0, x1): p[x,y] = (L if x == x0 else G)+(255,)
    return outline(im)
for name, im in (("azure_scale", scale()), ("storm_heart", heart())):
    im.save(RES+"textures/item/"+name+".png"); json.dump({"parent": "minecraft:item/generated", "textures": {"layer0": "onepiecemod:item/"+name}}, open(RES+"models/item/"+name+".json", "w"), indent=2)
json.dump({"parent": "minecraft:item/template_spawn_egg"}, open(RES+"models/item/storm_dragon_spawn_egg.json", "w"), indent=2)
