"""Fruit du predateur jurassique : la texture de l'objet (16 x 16) et les icones de ses techniques (20 x 20). Usage : python3 tools/juraicons.py"""
import math
from PIL import Image, ImageDraw, ImageFilter
OUT = "src/main/resources/assets/onepiecemod/textures/"; NOIR = (14, 22, 8, 255)
VERT = [(196, 206, 92), (150, 164, 52), (108, 124, 38), (72, 88, 26), (42, 54, 18)]; CREME = [(246, 236, 206), (226, 206, 158), (178, 154, 102)]; OR = [(255, 200, 84), (240, 154, 34), (166, 92, 14)]; ROUGE = [(196, 104, 116), (116, 44, 54), (62, 20, 26)]; ARC = [(252, 253, 214), (226, 240, 132), (166, 196, 62)]; CHAR = [(92, 92, 102), (48, 48, 56), (24, 24, 28)]
im = Image.new("RGBA", (16, 16)); cx, cy = 7.5, 9.4
for y in range(16):
    for x in range(16):
        dx, dy = x-cx, y-cy; d = math.hypot(dx, dy*1.04)
        if d > 5.6: continue
        # des volutes, comme sur tous les fruits du demon : ecailles claires sur vert sombre
        band = (math.atan2(dy, dx)/(2*math.pi)*3-d*.34) % 1; k = min(2, max(0, int(1.2+(dx+dy*1.3)/9*1.5))); im.putpixel((x, y), (VERT[k] if band < .52 else VERT[min(4, k+2)])+(255,))
# deux cornes orange rayees, et la tige
for y, row in enumerate(["...a.........a..", "...ab.......ba..", "....cb..d..bc...", ".....ab.d.ba....", "........d......."]):
    for x, q in enumerate(row):
        if q in "abcd": im.putpixel((x, y), dict(a=OR[0], b=OR[1], c=CHAR[2], d=(92, 70, 30))[q]+(255,))
base = Image.new("RGBA", (16, 16), NOIR); base.putalpha(im.getchannel("A").filter(ImageFilter.MaxFilter(3))); Image.alpha_composite(base, im).save(OUT+"item/jura_jura_fruit.png")
def icon(name, shapes):
    """des aplats dessines quinze fois plus grand, puis reduits et cernes"""
    im = Image.new("RGBA", (300, 300)); d = ImageDraw.Draw(im)
    for col, *pts in shapes:
        q = [(x*15, y*15) for x, y in pts]
        if len(q) == 2: d.ellipse([q[0][0]-q[1][0], q[0][1]-q[1][1], q[0][0]+q[1][0], q[0][1]+q[1][1]], fill=col+(255,))
        else: d.polygon(q, fill=col+(255,))
    im = im.resize((20, 20), Image.BOX); px = im.load()
    for y in range(20):
        for x in range(20): r, g, b, k = px[x, y]; px[x, y] = (r, g, b, 255) if k > 120 else (0, 0, 0, 0)
    base = Image.new("RGBA", (20, 20), NOIR); base.putalpha(im.getchannel("A").filter(ImageFilter.MaxFilter(3))); Image.alpha_composite(base, im).save(OUT+"gui/skill/"+name+".png")
R = lambda x0, y0, x1, y1: ((x0, y0), (x1, y0), (x1, y1), (x0, y1)); dent = lambda x, y, w, h, c=CREME[0]: (c, (x, y), (x+w, y), (x+w/2, y+h))
# la forme : la tete de profil, gueule ouverte, une corne orange
icon("jura_form", [(ROUGE[1], (6, 9), (18, 8.6), (17, 16), (7, 13.6)), (ROUGE[0], (8, 12), (15.4, 14.4), (14.8, 15.6), (8, 13.6)), (VERT[1], (2, 6.4), (6, 3.8), (13, 4.2), (18, 6.4), (18.8, 8.8), (17.6, 9.8), (8, 10.4), (2, 11)), (VERT[3], (2, 6.4), (6, 3.8), (11, 4), (6.4, 6.2), (2, 9)), (VERT[2], (1.4, 9), (7.4, 9.4), (8, 13.4), (3, 17.6), (1.4, 17)),
    (CREME[1], (4.4, 12.4), (8, 13), (17.4, 16.4), (16.2, 18.4), (8.6, 17.8), (4, 16)), (CREME[2], (5, 15.6), (8.6, 16.4), (16.6, 17.6), (16.2, 18.4), (8.6, 17.8)), (OR[0], *R(9.4, 5.6, 11.6, 7.6)), (CHAR[2], *R(10.3, 5.6, 10.9, 7.6)), (OR[1], (4.4, 1), (6.6, .8), (11.6, 4), (10.6, 5), (7.4, 4.2)), (OR[0], (4.4, 1), (6.6, .8), (8.4, 2), (6.6, 3)), (CHAR[1], (8, 1.8), (9.2, 2.6), (8.2, 4.4), (7, 3.6))]
    +[dent(x, 9.4, 1.6, 2.4) for x in (9, 11.2, 13.4, 15.6)]+[(CREME[0], (x, y), (x+1.6, y+.5), (x+.6, y-2)) for x, y in ((9.4, 13.6), (12, 14.6), (14.6, 15.6))])
# la morsure : les deux rangees de crocs de la planche
icon("jura_bite", [(CREME[1], (2, 2), (18, 2), (18, 4.6), (2, 4.6)), (CREME[2], (2.6, 17.8), (17.4, 17.8), (17.4, 15.4), (2.6, 15.4))]+[dent(x, 4, w, h) for x, w, h in ((1.8, 3.4, 6), (5.4, 2.8, 4), (8.6, 2.8, 4), (11.8, 2.8, 4), (14.8, 3.4, 6))]+[(CREME[0], (x, 16), (x+w, 16), (x+w/2, 16-h)) for x, w, h in ((2.6, 3.4, 5.4), (6.4, 2.8, 3.6), (10.6, 2.8, 3.6), (14, 3.4, 5.4))])
# la queue : un arc de lumiere derriere la queue et ses epines
arc = lambda r0, r1, a0, a1, c, x=8.6, y=11: (c, *([(x+r0*math.cos(math.radians(a0+(a1-a0)*i/20)), y-r0*math.sin(math.radians(a0+(a1-a0)*i/20))) for i in range(21)]+[(x+(r1+(r0-r1)*abs(2*i/20-1)**2.2)*math.cos(math.radians(a1+(a0-a1)*i/20)), y-(r1+(r0-r1)*abs(2*i/20-1)**2.2)*math.sin(math.radians(a1+(a0-a1)*i/20))) for i in range(21)]))
icon("jura_tail", [arc(9.8, 5.2, -52, 150, ARC[2]), arc(9.8, 7, -44, 140, ARC[1]), arc(9.8, 8.4, -34, 126, ARC[0]), (VERT[1], (1, 13), (6, 11.4), (10.6, 9), (14.6, 5.6), (13, 9.6), (9.6, 14.4), (5, 18), (1, 19)), (VERT[3], (1, 13), (6, 11.4), (10.6, 9), (14.6, 5.6), (11, 10.4), (6, 13.6), (1, 15)), (CREME[1], (1, 19), (5, 18), (9.6, 14.4), (6, 16.4), (1, 17.6))]+[(CHAR[0], (x, y), (x+2, y-1), (x+.2, y-2.2)) for x, y in ((2.6, 12.8), (5.8, 11.6), (8.8, 10))])
# la charge : deux chevrons et des traits de vitesse
icon("jura_charge", [(CREME[1], *R(.8, 4.6, 7, 5.9)), (CREME[2], *R(2.6, 7.6, 8, 8.7)), (CREME[1], *R(.4, 10.6, 7.4, 11.9)), (CREME[2], *R(2.6, 13.6, 7, 14.7))]+[(c, (x, 3), (x+2.8, 3), (x+6.6, 10), (x+2.8, 17), (x, 17), (x+3.8, 10)) for x, c in ((5.6, VERT[1]), (12.2, CREME[0]))])
# ------------------------------------------------------------------ les grandes attaques (JuraWild)
NRJ = [(28, 96, 24), (74, 176, 44), (132, 226, 70), (196, 250, 140), (244, 255, 220)]; OS = [(250, 242, 214), (222, 202, 156), (170, 142, 98)]; FEU = [(150, 36, 12), (222, 78, 18), (255, 150, 44), (255, 214, 110), (255, 246, 206)]; TERRE = [(150, 112, 74), (112, 80, 52), (74, 52, 34)]
bete = lambda c: [(c[0], (6, 9), (18, 8.6), (17, 16), (7, 13.6)), (c[2], (2, 6.4), (6, 3.8), (13, 4.2), (18, 6.4), (18.8, 8.8), (17.6, 9.8), (8, 10.4), (2, 11)), (c[1], (1.4, 9), (7.4, 9.4), (8, 13.4), (3, 17.6), (1.4, 17)), (c[3], (4.4, 12.4), (8, 13), (17.4, 16.4), (16.2, 18.4), (8.6, 17.8), (4, 16)), (c[4], *R(9.4, 5.6, 11.6, 7.6)), (c[3], (4.4, 1), (6.6, .8), (11.6, 4), (10.6, 5), (7.4, 4.2))]+[dent(x, 9.4, 1.8, 2.8, c[4]) for x in (9, 11.8, 14.6)]
place = lambda L, dx, dy, k: [(col, *[(x*k+dx, y*k+dy) for x, y in pts]) for col, *pts in L]
def croc(c, pts, larg):
    """une lame courbe : pointue aux deux bouts, large au milieu"""
    (x0, y0), (x1, y1), (x2, y2) = pts; q = [((1-t)**2*x0+2*t*(1-t)*x1+t*t*x2, (1-t)**2*y0+2*t*(1-t)*y1+t*t*y2, 4*t*(1-t)) for t in [i/16 for i in range(17)]]; dx, dy = x2-x0, y2-y0; l = math.hypot(dx, dy); nx, ny = -dy/l, dx/l
    return (c, *[(x+nx*larg*w/2, y+ny*larg*w/2) for x, y, w in q], *[(x-nx*larg*w/2, y-ny*larg*w/2) for x, y, w in reversed(q)])
# le rugissement : la gueule, et trois ondes
icon("jura_roar", place([(VERT[1] if i in (1, 2) else col, *p) for i, (col, *p) in enumerate(bete([ROUGE[1], VERT[2], VERT[1], CREME[1], CREME[0]]))], -.6, 2.6, .66)+[arc(r1, r1-w, -46, 46, c, 7.4, 9.4) for r1, w, c in ((6.4, 1.5, NRJ[2]), (9.2, 1.7, NRJ[3]), (12.2, 1.9, NRJ[4]))])
# les trois griffures
icon("jura_claw", [s_ for x, l in ((-5.4, 2.8), (0, 3.6), (5.4, 2.8)) for s_ in (croc(NRJ[1], ((14.4+x, 1.4), (6.6+x, 7), (5.6+x, 18.6)), l*1.5), croc(NRJ[2], ((14.4+x, 1.6), (6.4+x, 7), (5.6+x, 18.4)), l), croc(NRJ[4], ((14.2+x, 2.4), (6+x, 7.4), (5.7+x, 17.6)), l*.42))])
# le seisme : la patte ecrase, le sol se dresse
icon("jura_quake", [(NRJ[2], *R(1, 15.2, 19, 17)), (NRJ[4], *R(4, 15.6, 16, 16.4)), (TERRE[1], (.6, 13), (4, 9.6), (6.6, 12.6), (3.4, 16)), (TERRE[0], (.6, 13), (4, 9.6), (4.8, 10.6), (1.6, 14.2)), (TERRE[1], (19.4, 13), (16, 9.6), (13.4, 12.6), (16.6, 16)), (TERRE[0], (19.4, 13), (16, 9.6), (15.2, 10.6), (18.4, 14.2)), (TERRE[2], (.6, 17), (19.4, 17), (17, 19.4), (3, 19.4)), (NRJ[3], (9, 16.4), (10.6, 16.4), (11.4, 19.4), (9.4, 18.6)),
    (VERT[1], (7.6, .8), (12.4, .8), (13, 8), (15, 12), (5, 12), (7, 8)), (VERT[3], (7.6, .8), (9.2, .8), (8.8, 8), (7, 12), (5, 12), (7, 8))]+[(CHAR[0], (x, 11.2), (x+2.6, 11.2), (x+1.3, 14.8)) for x in (4.6, 8.7, 12.8)])
# la cage fossile : l'echine, les cotes refermees, la proie dedans
icon("jura_cage", [((26, 34, 24), (4, 4), (16, 4), (18.4, 9), (16.6, 17.6), (3.4, 17.6), (1.6, 9)), ((214, 168, 128), *R(8.2, 6.4, 11.8, 9.8)), ((176, 40, 44), *R(8.2, 6.4, 11.8, 7.5)), ((70, 104, 170), *R(7.8, 10, 12.2, 14.2)), ((44, 52, 82), *R(8.2, 14.2, 11.8, 17.4)), (NRJ[2], *R(1.6, 17.4, 18.4, 18.8))]+[s_ for w, k in ((7.6, 5.2), (3.9, 2.2)) for e in (1, -1) for s_ in (croc(OS[2], ((10+e*w*.5, 2.6), (10+e*(w+k), 8), (10+e*w*.92, 19)), 2.3), croc(OS[0], ((10+e*w*.5, 2.4), (10+e*(w+k), 8), (10+e*w*.92, 18.6)), 1.3))]+[(OS[1], *R(2.8, 2.4, 17.2, 4.8)), (OS[0], *R(2.8, 2.4, 17.2, 3.6))]+[(OS[0], (x, 2.6), (x+1.9, 2.6), (x+1.3, .2)) for x in (3.6, 6.8, 10, 13.2)])
# la meute : deux predateurs d'energie
icon("jura_pack", place(bete([NRJ[0], NRJ[0], NRJ[1], NRJ[2], NRJ[3]]), -.4, .2, .62)+place(bete([NRJ[0], NRJ[1], NRJ[2], NRJ[3], NRJ[4]]), 5.4, 7, .72))
# la meteorite : la roche en feu et sa trainee
icon("jura_meteor", [(FEU[1], (18.8, .6), (15, 6.4), (13.4, 13), (6, 18), (1.6, 13), (6, 6), (12.6, 3.6)), (FEU[2], (16.6, 2.6), (13, 7), (12, 13), (6, 16.8), (3, 12.6), (7, 7), (12, 5)), (FEU[3], (14, 5.6), (11, 9), (10.4, 13), (6.4, 15.6), (4.4, 12.4), (8, 8.4)), (CHAR[1], (6.8, 13), (4.6, 4.6)), (CHAR[0], (5.6, 11.6), (2.2, 2)), (FEU[2], (3.4, 13), (6, 12.4), (7.4, 14.6), (9.8, 14), (7.6, 15.8), (5.4, 13.8)), (FEU[4], (6.4, 9.6), (7.4, 10.6), (9.6, 10.4), (8, 11.8), (6.6, 11.2))])
