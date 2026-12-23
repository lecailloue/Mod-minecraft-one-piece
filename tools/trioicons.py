"""Fruits du poison, de la cire, de la glisse et des fantomes : textures des objets (16 x 16) et icones des techniques (20 x 20)."""
from PIL import Image, ImageDraw, ImageFilter
OUT = "src/main/resources/assets/onepiecemod/textures/"
P, PL, PD, M, LIME, K = (122, 48, 160), (176, 98, 214), (78, 26, 108), (200, 70, 180), (150, 230, 70), (24, 14, 32)
W, WD, WS, PK, FL, FY, Y = (246, 244, 236), (206, 200, 186), (164, 156, 142), (246, 176, 196), (255, 168, 40), (255, 232, 120), (240, 206, 120)
R, RL, RD, ICE, ICEL, SK = (238, 128, 170), (255, 200, 222), (190, 78, 124), (120, 176, 240), (206, 232, 255), (240, 190, 140)
G, GD, S = (110, 110, 122), (70, 70, 82), (180, 186, 200)
def new(n=20): i = Image.new("RGBA", (n, n)); return i, ImageDraw.Draw(i)
def save(im, path, edge=(18, 14, 26, 255)):
    base = Image.new("RGBA", im.size, edge); base.putalpha(im.getchannel("A").filter(ImageFilter.MaxFilter(3)))
    Image.alpha_composite(base, im).save(OUT+path)
def swirl(d, x, y, c): d.arc((x, y, x+4, y+4), 20, 330, fill=c); d.point((x+2, y+2), fill=c)
def fruit(name, c, l, dk, sw, top):
    i, d = new(16); d.ellipse((2, 4, 13, 14), fill=c); d.ellipse((3, 5, 7, 8), fill=l); d.arc((2, 4, 13, 14), 10, 120, fill=dk)
    swirl(d, 7, 5, sw); swirl(d, 4, 9, sw); swirl(d, 9, 9, sw); top(d); save(i, "item/"+name+".png")
def t1(d): d.line([(8, 4), (7, 1)], fill=(80, 60, 40)); d.polygon([(8, 2), (12, 0), (12, 3)], fill=LIME); d.point([(4, 14), (4, 15), (11, 14)], fill=PL)
def t2(d): d.rectangle((7, 1, 8, 4), fill=WD); d.point([(7, 0), (8, 0)], fill=FL); d.point((8, 1), fill=FY); d.line([(3, 8), (3, 12)], fill=W); d.line([(12, 7), (12, 10)], fill=W)
def t3(d): d.line([(8, 4), (8, 1)], fill=(90, 70, 50)); d.polygon([(8, 3), (12, 1), (12, 4)], fill=(120, 200, 110)); d.point([(4, 6), (5, 5), (4, 5)], fill=(255, 255, 255))
LI, LIL, LID = (196, 170, 226), (236, 224, 250), (140, 112, 178)
def t4(d): d.line([(8, 4), (8, 1)], fill=(90, 70, 90)); d.polygon([(8, 3), (12, 0), (13, 3)], fill=LIL); d.rectangle((5, 9, 6, 10), fill=K); d.rectangle((10, 9, 11, 10), fill=K); d.point([(8, 12), (8, 13)], fill=K)
fruit("horo_horo_fruit", LI, LIL, LID, LIL, t4)
fruit("doku_doku_fruit", P, PL, PD, M, t1); fruit("doru_doru_fruit", WD, W, WS, Y, t2); fruit("sube_sube_fruit", R, RL, RD, RL, t3)
def icon(f): i, d = new(); f(d); save(i, "gui/skill/"+f.__name__+".png")
def ball(d, x, y, r, c=P, l=PL): d.ellipse((x-r, y-r, x+r, y+r), fill=c); d.rectangle((x-r+1, y-r+1, max(x-r+1, x-1), max(y-r+1, y-1)), fill=l)
def flame(d, x, y): d.rectangle((x, y, x+1, y+1), fill=FY); d.point([(x, y-1), (x+1, y-2)], fill=FL)
def man(d, x, y, c, l): d.rectangle((x+1, y, x+4, y+3), fill=l); d.rectangle((x+1, y+4, x+4, y+9), fill=c); d.rectangle((x-1, y+4, x, y+8), fill=l); d.rectangle((x+5, y+4, x+6, y+8), fill=l); d.rectangle((x+1, y+10, x+2, y+14), fill=l); d.rectangle((x+3, y+10, x+4, y+14), fill=c)
VD, VM, VH, VS, VP = (92, 6, 40), (150, 12, 46), (240, 44, 62), (255, 206, 214), (214, 60, 96)
def orb(d, x, y, r): d.ellipse((x-r, y-r, x+r, y+r), fill=VM, outline=VH); d.point([(x-1, y-1), (x, y-1)], fill=VS)
def poison_shot(d):
    for x, y, r in ((3, 17, 1), (5, 15, 1), (1, 12, 1), (9, 18, 1)): d.ellipse((x-r, y-r, x+r, y+r), fill=VP)
    orb(d, 8, 12, 3); orb(d, 14, 5, 4); d.point([(16, 13), (12, 15), (6, 6), (18, 11)], fill=VH)
def poison_cloud(d):
    for x, y, r in ((4, 13, 4), (15, 13, 4), (10, 15, 4), (4, 9, 3), (16, 9, 3)): d.ellipse((x-r, y-r, x+r, y+r), fill=VP)
    for x, y in ((4, 1), (14, 1), (9, 0)): d.rectangle((x, y, x+1, y+4), fill=VD)
    d.rectangle((5, 4, 14, 12), fill=VM); d.line([(5, 4), (14, 4)], fill=VH); d.rectangle((6, 6, 8, 8), fill=K); d.rectangle((11, 6, 13, 8), fill=K); d.point([(9, 10), (10, 10)], fill=K)
    for x in (6, 8, 11, 13): d.line([(x, 12), (x, 14)], fill=VH)
    d.rectangle((6, 16, 13, 17), fill=VM); d.point([(7, 15), (9, 15), (12, 15)], fill=VH); d.point([(1, 12), (17, 11), (3, 16), (16, 16)], fill=(238, 110, 146))
def poison_pool(d):
    d.ellipse((0, 11, 19, 19), fill=VD); d.ellipse((2, 12, 17, 18), fill=VM); d.arc((4, 13, 12, 17), 20, 250, fill=VH); d.arc((9, 13, 16, 16), 190, 60, fill=VH)
    d.line([(5, 14), (4, 9), (6, 4), (3, 1)], fill=VM, width=2); d.line([(5, 9), (7, 4), (4, 1)], fill=VH); d.line([(14, 14), (15, 8), (13, 4), (16, 2)], fill=VM, width=2); d.line([(16, 8), (14, 4), (17, 2)], fill=VH); d.point([(9, 9), (11, 7), (10, 4)], fill=VP); d.point((8, 15), fill=VS)
def poison_skin(d):
    d.polygon([(6, 8), (0, 5), (1, 13), (4, 11)], fill=VD); d.polygon([(13, 8), (19, 5), (18, 13), (15, 11)], fill=VD)
    man(d, 7, 4, VM, VM); d.rectangle((8, 5, 11, 7), fill=SK); d.point([(8, 6), (11, 6)], fill=K); d.line([(8, 4), (11, 4)], fill=VH); d.line([(7, 3), (6, 0)], fill=VM); d.line([(12, 3), (13, 0)], fill=VM); d.line([(9, 2), (10, 1)], fill=VH)
    for x, y, l in ((8, 8, 3), (11, 8, 5), (6, 9, 4), (13, 9, 3), (8, 14, 3), (11, 14, 4)): d.line([(x, y), (x, y+l)], fill=VH)
def poison_hydra(d):
    D, M, H = (92, 6, 40), (150, 12, 46), (240, 44, 62)
    for x0, x1, y in ((8, 3, 7), (10, 10, 1), (12, 16, 7)):
        d.line([(10, 19), (x0, 13), (x1, y+3)], fill=D, width=3); d.line([(10, 19), (x0, 14), (x1, y+4)], fill=M)
        d.rectangle((x1-3, y, x1+3, y+2), fill=M); d.line([(x1-3, y), (x1+3, y)], fill=H); d.point([(x1-2, y+1), (x1+2, y+1)], fill=(255, 244, 246))
        d.point([(x1-3, y+3), (x1-1, y+3), (x1+1, y+3), (x1+3, y+3)], fill=H); d.rectangle((x1-2, y+4, x1+2, y+5), fill=M); d.point([(x1-2, y+4), (x1, y+4), (x1+2, y+4)], fill=H)
    d.rectangle((4, 18, 16, 19), fill=(214, 60, 96))
def poison_giant(d):
    D, M, H, V = (92, 6, 40), (150, 12, 46), (240, 44, 62), (226, 118, 172)
    for x, y in ((3, 1), (9, 0), (15, 1)): d.rectangle((x, y, x+1, y+5), fill=M); d.point((x, y), fill=H)
    d.rectangle((0, 6, 3, 9), fill=D); d.rectangle((16, 6, 19, 9), fill=D); d.rectangle((0, 10, 1, 13), fill=M); d.rectangle((18, 10, 19, 13), fill=M)
    d.rectangle((4, 4, 15, 13), fill=M); d.rectangle((4, 4, 15, 4), fill=H); d.rectangle((4, 5, 4, 13), fill=H); d.rectangle((6, 6, 8, 9), fill=K); d.rectangle((11, 6, 13, 9), fill=K); d.rectangle((9, 10, 10, 11), fill=K)
    for x, y in ((5, 16), (7, 14), (9, 16), (11, 14), (13, 17)): d.rectangle((x, 13, x, y), fill=H)
    d.rectangle((6, 17, 12, 18), fill=D); d.rectangle((16, 14, 17, 15), fill=V); d.rectangle((17, 11, 18, 13), fill=V)
def wax_shot(d): d.line([(2, 17), (13, 6)], fill=WD, width=2); d.polygon([(11, 3), (18, 1), (16, 8)], fill=W); d.line([(3, 12), (6, 15)], fill=WS)
def wax_lock(d): man(d, 7, 1, G, S); d.rectangle((4, 12, 15, 18), fill=W); d.rectangle((5, 10, 14, 12), fill=WD); d.line([(6, 13), (6, 16)], fill=WD); d.line([(12, 13), (12, 15)], fill=WD)
def wax_wall(d):
    d.rectangle((1, 5, 18, 18), fill=W)
    for y in (8, 12, 16): d.line([(1, y), (18, y)], fill=WS)
    for x, y in ((6, 5), (13, 5), (3, 9), (10, 9), (16, 9), (6, 13), (13, 13)): d.line([(x, y), (x, y+3)], fill=WS)
    d.line([(4, 5), (4, 3)], fill=W); d.line([(15, 5), (15, 2)], fill=W)
def wax_twins(d): man(d, 1, 3, WD, W); man(d, 12, 3, WD, W); man(d, 7, 1, S, SK)
def wax_armor(d): d.rectangle((6, 4, 13, 9), fill=W); d.rectangle((7, 6, 12, 8), fill=SK); d.rectangle((5, 10, 14, 17), fill=W); d.rectangle((7, 11, 12, 15), fill=WD); d.rectangle((1, 9, 4, 12), fill=W); d.rectangle((15, 9, 18, 12), fill=W); d.rectangle((1, 13, 4, 17), fill=WD); d.rectangle((15, 13, 18, 17), fill=WD); d.rectangle((9, 2, 10, 4), fill=W); flame(d, 9, 1)
def wax_cake(d):
    d.rectangle((1, 14, 18, 18), fill=W); d.rectangle((1, 14, 18, 14), fill=PK); d.rectangle((4, 9, 15, 13), fill=W); d.rectangle((4, 9, 15, 9), fill=PK)
    for x in (2, 16): d.rectangle((x, 11, x+1, 13), fill=WD); flame(d, x, 9)
    d.rectangle((9, 4, 10, 8), fill=WD); flame(d, 9, 2)
def slip_dash(d): man(d, 11, 2, R, SK); d.line([(1, 6), (7, 6)], fill=RL); d.line([(3, 10), (8, 10)], fill=RL); d.line([(0, 14), (8, 14)], fill=RL); d.line([(2, 18), (18, 18)], fill=ICE); d.line([(5, 17), (12, 17)], fill=ICEL)
def slip_spin(d): d.arc((1, 3, 18, 9), 0, 300, fill=RL); d.arc((3, 8, 16, 14), 40, 340, fill=R); d.arc((5, 12, 14, 18), 80, 380, fill=RL); d.rectangle((9, 3, 10, 17), fill=SK); d.rectangle((8, 7, 11, 11), fill=R)
def slip_hands(d): d.polygon([(1, 13), (8, 10), (10, 13), (4, 18)], fill=SK); d.line([(9, 9), (17, 1)], fill=S, width=2); d.line([(7, 6), (12, 11)], fill=Y); d.point([(4, 7), (14, 12), (16, 7), (6, 3)], fill=RL); d.line([(12, 15), (17, 15)], fill=RL)
def slip_floor(d): d.polygon([(4, 7), (15, 7), (19, 17), (0, 17)], fill=ICE); d.line([(6, 9), (3, 15)], fill=ICEL); d.line([(9, 8), (7, 15)], fill=ICEL); d.line([(14, 10), (15, 14)], fill=ICEL); d.point([(9, 2), (9, 3), (8, 3), (10, 3), (9, 4), (15, 3)], fill=(255, 255, 255))
def slip_skin(d): man(d, 7, 3, RL, (255, 236, 224)); d.arc((1, 1, 18, 18), 200, 340, fill=ICEL); d.arc((1, 1, 18, 18), 20, 160, fill=ICEL); d.point([(3, 4), (16, 5), (4, 15), (15, 15)], fill=(255, 255, 255))
def slip_puck(d): d.ellipse((6, 9, 18, 16), fill=RD); d.ellipse((6, 7, 18, 13), fill=R); d.ellipse((9, 8, 14, 10), fill=RL); d.line([(0, 9), (4, 9)], fill=RL); d.line([(1, 12), (4, 12)], fill=RL); d.line([(0, 15), (5, 15)], fill=RL); d.line([(3, 18), (17, 18)], fill=ICE)
def ghost(d, x, y, s, c=(255, 255, 255), e=K):
    d.ellipse((x, y, x+s, y+s), fill=c); d.polygon([(x, y+s//2), (x+s, y+s//2), (x+s-1, y+s+s//3), (x+s*2//3, y+s), (x+s//2, y+s+s//2), (x+s//3, y+s), (x+1, y+s+s//3)], fill=c)
    k = max(1, s//6); d.rectangle((x+s//3-k//2, y+s//3, x+s//3+k-1, y+s//3+k), fill=e); d.rectangle((x+s*2//3, y+s//3, x+s*2//3+k-1, y+s//3+k), fill=e); d.rectangle((x+s//2, y+s*2//3, x+s//2+k-1, y+s*2//3+k-1), fill=e)
def horo_shot(d): ghost(d, 5, 3, 9); d.line([(1, 16), (4, 13)], fill=LIL); d.line([(2, 9), (4, 8)], fill=LIL)
def horo_trio(d): ghost(d, 0, 4, 6); ghost(d, 7, 1, 6); ghost(d, 13, 4, 6); d.line([(1, 16), (18, 16)], fill=LID); d.line([(4, 18), (15, 18)], fill=LID)
def horo_big(d): ghost(d, 2, 0, 15, (244, 238, 252))
def horo_giant(d): man(d, 5, 0, LI, SK); d.rectangle((4, 0, 11, 5), fill=SK); d.rectangle((4, 6, 11, 13), fill=LI); d.rectangle((1, 6, 3, 12), fill=SK); d.rectangle((12, 6, 18, 8), fill=SK); d.rectangle((5, 14, 7, 19), fill=LID); d.rectangle((8, 14, 10, 19), fill=LI); d.rectangle((16, 16, 17, 19), fill=S); d.point((16, 15), fill=SK)
def horo_ghost(d):
    d.rectangle((9, 1, 18, 18), fill=G)
    for y in (5, 9, 13): d.line([(9, y), (18, y)], fill=GD)
    d.line([(13, 1), (13, 5)], fill=GD); d.line([(15, 9), (15, 13)], fill=GD); man(d, 6, 2, (190, 216, 255), (222, 236, 255))
ICONS = [poison_shot, poison_cloud, poison_pool, poison_skin, poison_hydra, poison_giant, wax_shot, wax_lock, wax_wall, wax_twins, wax_armor, wax_cake, slip_dash, slip_spin, slip_hands, slip_floor, slip_skin, slip_puck, horo_shot, horo_trio, horo_big, horo_giant, horo_ghost]
for f in ICONS: icon(f)
if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        c = Image.new("RGB", (7*108, 4*108), (150, 128, 96))
        for r in range(4):
            fr = Image.open(OUT+"item/"+("doku_doku", "doru_doru", "sube_sube", "horo_horo")[r]+"_fruit.png").resize((96, 96), 0); c.paste(fr, (6, 6+r*108), fr)
            for k in range(min(6, len(ICONS)-r*6)): i = Image.open(OUT+"gui/skill/"+ICONS[r*6+k].__name__+".png").resize((100, 100), 0); c.paste(i, (108+k*108+4, 4+r*108), i)
        c.save(sys.argv[1])
