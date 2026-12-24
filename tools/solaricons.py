"""Fruit du titan solaire : la texture de l'objet (16 x 16) et les icones de ses techniques (20 x 20). Usage : python3 tools/solaricons.py"""
import math
from PIL import Image, ImageDraw, ImageFilter
OUT = "src/main/resources/assets/onepiecemod/textures/"; NOIR = (44, 18, 6, 255)
OR = [(255, 232, 132), (250, 190, 52), (226, 142, 20), (174, 94, 10), (112, 54, 6)]; LUX = [(255, 253, 232), (255, 240, 160), (255, 212, 76), (244, 152, 26)]; CUIR = (112, 56, 20)
im = Image.new("RGBA", (16, 16)); cx, cy = 7.5, 9.4
for y in range(16):
    for x in range(16):
        dx, dy = x-cx, y-cy; d = math.hypot(dx, dy*1.04)
        if d > 5.6: continue
        # des volutes, comme sur tous les fruits du demon : or clair sur or sombre
        band = (math.atan2(dy, dx)/(2*math.pi)*3-d*.34) % 1; k = min(2, max(0, int(1.3+(dx+dy*1.3)/9*1.5))); im.putpixel((x, y), (OR[k] if band < .52 else OR[min(4, k+2)])+(255,))
# la tige porte un petit soleil
for y, row in enumerate(["......a.a.a.....", ".......bbb......", ".....aabcbaa....", ".......bbb......", "......a.d.a.....", "........d......."]):
    for x, q in enumerate(row):
        if q in "abcd": im.putpixel((x, y), dict(a=LUX[3], b=LUX[2], c=LUX[0], d=(120, 78, 26))[q]+(255,))
base = Image.new("RGBA", (16, 16), NOIR); base.putalpha(im.getchannel("A").filter(ImageFilter.MaxFilter(3))); Image.alpha_composite(base, im).save(OUT+"item/solar_solar_fruit.png")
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
R = lambda x0, y0, x1, y1: ((x0, y0), (x1, y0), (x1, y1), (x0, y1))
# la forme : la tete du colosse, sa coupe en boule et ses yeux de lumiere
boucles = [(OR[(i*7+j*3) % 3+(1 if j > 2 else 0)], *R(x, y, x+2.5, y+2.4)) for j, y in enumerate((1., 3.4, 5.8, 8.2, 10.6)) for i, x in enumerate([2.2+2.6*k+(1.3 if j % 2 else 0) for k in range(6)]) if ((x+1.2-10)/8.2)**2+((y+1.2-7.4)/6.8)**2 < 1.05]
icon("solar_form", [(OR[3], (10, 7.4), (8.4, 6.9))]+boucles+[(OR[1], *R(5.8, 7.2, 14.2, 17.4)), (OR[2], *R(5.8, 15.2, 14.2, 17.4)), (LUX[0], *R(6.4, 9, 9, 10.6)), (LUX[0], *R(11, 9, 13.6, 10.6)), (OR[0], *R(9.2, 9.6, 10.8, 13.2)), (OR[4], *R(7.8, 14.2, 12.2, 15.2)), (OR[2], *R(2, 17.4, 18, 19.4))])
# la paume : la main ouverte, un soleil au creux
icon("solar_palm", [(c, *t) for c, *t in ((OR[1], (4.4, 9.6), (2.2, 3.6), (4.2, 2.8), (6.6, 9)), (OR[0], (7.2, 9), (6.7, 1), (8.8, .8), (9.4, 9)), (OR[0], (10.6, 9), (11.2, .8), (13.3, 1), (12.8, 9)), (OR[1], (13.4, 9), (15.8, 2.8), (17.8, 3.6), (15.6, 9.6)), (OR[2], (5, 15), (.8, 12), (1.8, 9.8), (6, 11.6)), (OR[1], *R(4.6, 8.6, 15.4, 18.6)), (OR[3], *R(4.6, 17.4, 15.4, 18.6)), (OR[2], (10, 13), (4.9, 4.3)), (LUX[2], (10, 13), (4., 3.5)), (LUX[1], (10, 13), (2.8, 2.5)), (LUX[0], (10, 13), (1.6, 1.5)))])
# la frappe : un poing qui file, des traits de lumiere derriere lui
icon("solar_punch", [(LUX[3], (.6, 3.2), (7, 4.4), (7, 6)), (LUX[2], (1.6, 9), (7, 8.6), (7, 10.6)), (LUX[3], (.4, 14.4), (7, 13), (7, 14.8)), (OR[4], *R(6.6, 2.6, 19, 17.4)), (OR[2], *R(7.4, 3.4, 11.4, 16.6))]+[(c, *R(12.4, 3.4+3.4*k, 18.2, 5.8+3.4*k)) for k, c in enumerate((OR[0], OR[1], OR[0], OR[1]))]+[(OR[1], *R(8, 5, 13.6, 8.4)), (OR[4], *R(8, 8.4, 13.6, 9.2)), (LUX[0], *R(17, 3.4, 18.2, 5.8)), (LUX[0], *R(17, 10.2, 18.2, 12.6))])
# l'onde : des cercles au sol, des traits qui montent
icon("solar_wave", [(LUX[3], (10, 14), (9.4, 4.6)), (OR[4], (10, 14), (7.6, 3.4)), (LUX[2], (10, 14), (6.4, 2.8)), (OR[4], (10, 14), (4.6, 1.8)), (LUX[0], (10, 14), (3.2, 1.2))]+[(c, *R(x-.55, y0, x+.55, y1)) for x, y0, y1, c in ((2.2, 6, 13, LUX[3]), (5, 2.6, 11.4, LUX[2]), (7.6, 5, 11, LUX[3]), (10, .8, 13, LUX[0]), (12.4, 4.4, 11, LUX[3]), (15, 2, 11.4, LUX[2]), (17.8, 6.6, 13, LUX[3]))])
# la garde : le dome dore et son quadrillage
dome = lambda r, h, c: (c, *[(10+r*math.cos(math.pi*i/24), 17.4-h*math.sin(math.pi*i/24)**.8) for i in range(25)])
icon("solar_guard", [dome(9.4, 16, LUX[2]), dome(8.3, 14.8, OR[4])]+[(OR[1], (10, 6.2), (3.2, 2.7)), (OR[2], *R(8.4, 7, 11.6, 10)), (LUX[0], *R(8.6, 7.4, 9.7, 8.4)), (LUX[0], *R(10.3, 7.4, 11.4, 8.4)), (OR[1], *R(5.4, 9.6, 14.6, 14.4)), (OR[0], (5.4, 10.4), (14.6, 12.2), (14.6, 14), (5.4, 12.2)), (OR[2], *R(7, 14.4, 9.4, 17.2)), (OR[2], *R(10.6, 14.4, 13, 17.2))]+[(LUX[3], (x-.3, 17), (x2-.3, y), (x2+.3, y), (x+.3, 17)) for x, x2, y in ((4.4, 6.6, 4.6), (15.6, 13.4, 4.6))]+[(LUX[2], *R(.8, 16.8, 19.2, 18.4))])
