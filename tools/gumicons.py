"""Le fruit de caoutchouc : texture de l'objet (16 x 16) et icones des techniques (20 x 20)."""
import math

from PIL import Image, ImageDraw, ImageFilter

OUT = "src/main/resources/assets/onepiecemod/textures/"
EDGE = (30, 14, 24, 255)
PINK = (232, 92, 140, 255)
PINK_L = (250, 150, 186, 255)
PINK_D = (176, 52, 100, 255)
SKIN = (240, 190, 140, 255)
SKIN_D = (206, 150, 100, 255)
RED = (214, 52, 52, 255)
WHITE = (246, 246, 252, 255)
SKY = (196, 226, 255, 255)
GOLD = (250, 214, 80, 255)
DUST = (200, 188, 170, 255)


def outline(img, color=EDGE):
    grown = img.getchannel("A").filter(ImageFilter.MaxFilter(3))
    edge = Image.new("RGBA", img.size, color)
    edge.putalpha(grown)
    return Image.alpha_composite(edge, img)


def fruit():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((2, 4, 13, 15), fill=PINK)
    d.ellipse((3, 5, 8, 9), fill=PINK_L)
    # des spirales
    for r, a0 in ((3, 20), (5, 200)):
        d.arc((8 - r, 10 - r, 8 + r, 10 + r), a0, a0 + 220, fill=PINK_D)
    d.rectangle((7, 1, 8, 4), fill=(70, 120, 48, 255))
    d.polygon([(8, 2), (12, 0), (13, 2), (9, 4)], fill=(96, 158, 62, 255))
    outline(img).save(OUT + "item/gomu_gomu_fruit.png")


def layer():
    return Image.new("RGBA", (20, 20), (0, 0, 0, 0))


def fist(d, x, y, s=4):
    d.rectangle((x, y, x + s, y + s), fill=SKIN)
    d.rectangle((x, y + s - 1, x + s, y + s), fill=SKIN_D)


def arm(d, x0, y0, x1, y1, w=2):
    d.line([(x0, y0), (x1, y1)], fill=SKIN, width=w)


def save(img, name):
    outline(img).save(OUT + "gui/skill/" + name + ".png")


def pistol():
    i = layer(); d = ImageDraw.Draw(i)
    arm(d, 0, 10, 14, 10, 3); fist(d, 14, 8, 4)
    for y in (4, 16): d.line([(3, y), (10, y)], fill=SKY, width=1)
    save(i, "gum_pistol")


def rocket():
    i = layer(); d = ImageDraw.Draw(i)
    arm(d, 1, 3, 9, 10, 2); arm(d, 1, 17, 9, 11, 2)
    d.ellipse((8, 7, 15, 14), fill=PINK_L)
    d.polygon([(12, 5), (19, 10), (12, 15)], fill=RED)
    save(i, "gum_rocket")


def gatling():
    i = layer(); d = ImageDraw.Draw(i)
    for k, (x, y) in enumerate(((2, 2), (9, 5), (5, 11), (12, 12))):
        fist(d, x, y, 4)
        d.line([(x + 6, y + 1), (x + 8, y + 1)], fill=SKY)
    save(i, "gum_gatling")


def whip():
    i = layer(); d = ImageDraw.Draw(i)
    d.arc((-4, 0, 18, 22), 280, 80, fill=SKIN, width=3)
    d.rectangle((14, 14, 18, 17), fill=RED)
    d.line([(2, 3), (8, 1)], fill=SKY); d.line([(2, 17), (8, 19)], fill=SKY)
    save(i, "gum_whip")


def tornado():
    i = layer(); d = ImageDraw.Draw(i)
    for k in range(2):
        pts = [(10 + (3 + 7 * t) * math.cos(k * math.pi + t * 5), 10 + (3 + 7 * t) * math.sin(k * math.pi + t * 5)) for t in [j / 20 for j in range(21)]]
        d.line(pts, fill=SKIN, width=3)
        fist(d, int(pts[-1][0]) - 2, int(pts[-1][1]) - 2, 3)
    d.ellipse((8, 8, 12, 12), fill=RED)
    save(i, "gum_tornado")


def gear():
    i = layer(); d = ImageDraw.Draw(i)
    d.ellipse((4, 6, 16, 18), fill=PINK_L)
    for x, y in ((2, 2), (8, 0), (14, 2)):
        d.ellipse((x, y, x + 4, y + 4), fill=WHITE)
    d.rectangle((7, 10, 8, 12), fill=EDGE); d.rectangle((11, 10, 12, 12), fill=EDGE)
    save(i, "gum_gear")


def catapult():
    i = layer(); d = ImageDraw.Draw(i)
    arm(d, 17, 10, 6, 10, 3); fist(d, 2, 8, 4)
    d.polygon([(11, 3), (11, 6), (4, 4)], fill=RED)
    d.line([(8, 15), (18, 15)], fill=SKY); d.line([(4, 17), (14, 17)], fill=SKY)
    save(i, "gum_catapult")


def ram():
    i = layer(); d = ImageDraw.Draw(i)
    d.ellipse((9, 4, 18, 13), fill=SKIN); d.rectangle((9, 5, 18, 7), fill=(40, 30, 30, 255))
    for y in (6, 10, 14): d.line([(0, y), (8, y)], fill=SKY)
    d.line([(15, 14), (18, 18)], fill=PINK_D, width=2)
    save(i, "gum_ram")


def saw():
    i = layer(); d = ImageDraw.Draw(i)
    arm(d, 0, 10, 8, 10, 2); arm(d, 12, 10, 19, 10, 2)
    fist(d, 0, 8, 3); fist(d, 16, 8, 3)
    d.ellipse((7, 7, 13, 13), fill=PINK_L)
    d.arc((3, 3, 17, 17), 30, 150, fill=GOLD, width=2); d.arc((3, 3, 17, 17), 210, 330, fill=GOLD, width=2)
    save(i, "gum_saw")


def clap():
    i = layer(); d = ImageDraw.Draw(i)
    d.rectangle((0, 7, 7, 14), fill=SKIN); d.rectangle((12, 7, 19, 14), fill=SKIN)
    d.rectangle((0, 12, 7, 14), fill=SKIN_D); d.rectangle((12, 12, 19, 14), fill=SKIN_D)
    for r in (3, 5, 7):
        d.arc((10 - r, 10 - r, 10 + r, 10 + r), 250, 290, fill=WHITE, width=1)
    d.polygon([(9, 1), (11, 1), (10, 5)], fill=GOLD)
    save(i, "gum_clap")


def giant():
    i = layer(); d = ImageDraw.Draw(i)
    d.rectangle((4, 0, 15, 12), fill=SKIN); d.rectangle((4, 9, 15, 12), fill=SKIN_D)
    for x in (6, 9, 12): d.line([(x, 8), (x, 12)], fill=SKIN_D)
    d.polygon([(0, 19), (4, 13), (8, 17), (10, 13), (12, 17), (16, 13), (19, 19)], fill=DUST)
    save(i, "gum_giant")


# ---- la troisieme forme : gants laques, ressorts roses, braise

PLUM = (58, 42, 84, 255)
PLUM_L = (124, 104, 164, 255)
PLUM_D = (28, 18, 42, 255)
FIRE = (255, 172, 88, 255)
FIRE_L = (255, 232, 176, 255)


def glove(d, x, y, s=5):
    """un gant laque : reflet en haut, clous de braise sur les phalanges"""
    d.rectangle((x, y, x + s, y + s), fill=PLUM)
    d.line([(x, y), (x + s, y)], fill=PLUM_L)
    d.line([(x, y + s), (x + s, y + s)], fill=PLUM_D)
    for k in range(1, s, 2): d.point((x + k, y + 2), fill=FIRE)


def coil(d, x0, x1, y, h=3, step=2):
    """un ressort couche"""
    for k, x in enumerate(range(x0, x1 + 1, step)):
        d.line([(x, y - h // 2), (x, y + h // 2)], fill=PINK if k % 2 else PINK_L)
        if x < x1: d.point((x + 1, y), fill=PINK_D)


def gear3():
    i = layer(); d = ImageDraw.Draw(i)
    d.ellipse((3, 3, 16, 16), outline=PINK, width=2)
    for a in range(0, 360, 60):
        x, y = 9.5 + 8 * math.cos(math.radians(a)), 9.5 + 8 * math.sin(math.radians(a)); d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=PLUM_L)
    d.rectangle((6, 6, 13, 13), fill=PLUM)
    for x in (7, 9, 11): d.line([(x, 7), (x, 12)], fill=FIRE_L)
    save(i, "gum_gear3")


def volley():
    i = layer(); d = ImageDraw.Draw(i)
    for x, y in ((9, 2), (13, 7), (9, 12), (5, 7)): glove(d, x, y, 4)
    for y in (4, 14): d.line([(2, y), (6, y)], fill=SKY)
    d.line([(0, 9), (3, 9)], fill=SKY)
    save(i, "gum_volley")


def cannon():
    i = layer(); d = ImageDraw.Draw(i)
    d.rectangle((1, 5, 4, 14), fill=PLUM_L); coil(d, 5, 10, 9, 7)
    glove(d, 11, 5, 7); d.rectangle((11, 10, 18, 12), fill=PLUM_D)
    for x, y in ((8, 2), (11, 1), (14, 2)): d.point((x, y), fill=FIRE)
    save(i, "gum_cannon")


def stomp():
    i = layer(); d = ImageDraw.Draw(i)
    d.rectangle((7, 1, 11, 7), fill=PINK); d.line([(7, 3), (11, 3)], fill=PINK_L); d.line([(7, 5), (11, 5)], fill=PINK_L)
    d.rectangle((6, 8, 14, 11), fill=PLUM); d.line([(6, 8), (14, 8)], fill=PLUM_L); d.line([(6, 12), (14, 12)], fill=PINK_D)
    d.arc((0, 12, 19, 19), 180, 360, fill=WHITE, width=1); d.line([(1, 17), (5, 14)], fill=FIRE); d.line([(18, 17), (14, 14)], fill=FIRE); d.line([(10, 14), (10, 18)], fill=FIRE)
    save(i, "gum_stomp")


def hunt():
    i = layer(); d = ImageDraw.Draw(i)
    d.ellipse((11, 6, 18, 13), outline=RED); d.rectangle((14, 9, 15, 10), fill=RED)
    d.line([(14, 4), (14, 6)], fill=RED); d.line([(14, 13), (14, 15)], fill=RED)
    d.arc((2, 1, 16, 17), 180, 290, fill=PINK_L); d.arc((2, 2, 16, 18), 70, 180, fill=PINK_L)
    glove(d, 7, 0, 4); glove(d, 1, 7, 4); glove(d, 7, 14, 4)
    save(i, "gum_hunt")


def sweep():
    i = layer(); d = ImageDraw.Draw(i)
    d.arc((1, 1, 18, 18), 100, 370, fill=WHITE, width=1); d.arc((3, 3, 16, 16), 140, 370, fill=PINK_L, width=1)
    d.line([(9, 9), (15, 13)], fill=PINK, width=3); d.line([(10, 9), (14, 12)], fill=PINK_L)
    d.rectangle((13, 12, 18, 16), fill=PLUM); d.line([(13, 12), (18, 12)], fill=PLUM_L); d.line([(13, 17), (18, 17)], fill=PINK_D)
    d.ellipse((7, 7, 11, 11), fill=PLUM_L)
    save(i, "gum_sweep")


def balloon():
    i = layer(); d = ImageDraw.Draw(i)
    d.ellipse((2, 4, 17, 18), fill=PINK); d.ellipse((4, 5, 9, 9), fill=PINK_L); d.rectangle((2, 11, 17, 13), fill=PLUM)
    d.line([(7, 4), (7, 18)], fill=PINK_D); d.line([(13, 5), (13, 17)], fill=PINK_D)
    d.rectangle((8, 9, 12, 14), fill=PLUM_L); d.rectangle((9, 11, 11, 12), fill=FIRE_L); d.rectangle((6, 1, 13, 4), fill=PLUM)
    save(i, "gum_balloon")


# la Fulgurance elastique : cristal noir et rouge, vapeur blanche
DARK = (34, 11, 20, 255)
BLOOD = (134, 21, 42, 255)
LIVE = (236, 60, 72, 255)
HOT = (255, 150, 140, 255)


def claw(d, x, y, s=6):
    """Un poing de cristal, les doigts vers la droite."""
    d.rectangle((x, y, x + s, y + s), fill=BLOOD); d.rectangle((x, y, x + s, y), fill=LIVE); d.rectangle((x + s, y, x + s, y + s), fill=LIVE)
    for k in range(2, s, 2): d.line([(x + s // 2, y + k), (x + s - 1, y + k)], fill=DARK)
    d.rectangle((x, y + s, x + s, y + s), fill=DARK); d.point((x + s - 1, y + 1), fill=HOT)


def tube(d, points, w=3):
    d.line(points, fill=DARK, width=w); d.line([(x, y - 1) for x, y in points], fill=LIVE)


def snake():
    i = layer(); d = ImageDraw.Draw(i)
    d.arc((1, 1, 18, 18), 150, 330, fill=WHITE, width=2); d.arc((2, 5, 17, 19), 330, 480, fill=WHITE, width=1)
    d.rectangle((8, 2, 12, 6), fill=SKIN); d.rectangle((8, 2, 12, 3), fill=(92, 56, 40, 255)); d.rectangle((8, 7, 12, 12), fill=(60, 96, 108, 255))
    d.rectangle((8, 13, 9, 18), fill=BLOOD); d.rectangle((11, 13, 12, 18), fill=BLOOD); d.line([(8, 13), (8, 18)], fill=LIVE); d.line([(12, 13), (12, 18)], fill=LIVE)
    for x in (4, 14): d.rectangle((x, 8, x + 2, 13), fill=BLOOD); d.rectangle((x, 8, x + 2, 8), fill=LIVE); d.point((x + 1, 12), fill=HOT)
    save(i, "gum_snake")


def lunge():
    i = layer(); d = ImageDraw.Draw(i)
    tube(d, [(0, 10), (12, 10)], 4); claw(d, 12, 6, 7)
    for y, a, b in ((3, 2, 9), (16, 4, 11), (18, 1, 6)): d.line([(a, y), (b, y)], fill=WHITE)
    save(i, "gum_lunge")


def broken():
    i = layer(); d = ImageDraw.Draw(i)
    tube(d, [(0, 16), (5, 6), (10, 15), (14, 6)], 3); claw(d, 12, 1, 6)
    for x, y in ((5, 6), (10, 15)): d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=HOT)
    save(i, "gum_broken")


def flurry():
    i = layer(); d = ImageDraw.Draw(i)
    for x, y in ((11, 0), (13, 7), (9, 13), (5, 6)): claw(d, x, y, 5); d.line([(max(0, x - 6), y + 2), (x - 1, y + 2)], fill=WHITE); d.line([(max(0, x - 4), y + 4), (x - 1, y + 4)], fill=HOT)
    save(i, "gum_flurry")


def sides():
    i = layer(); d = ImageDraw.Draw(i)
    d.rectangle((8, 5, 11, 8), fill=SKIN); d.rectangle((8, 9, 11, 14), fill=(60, 96, 108, 255))
    for y in (3, 9, 15): tube(d, [(8, 10), (3, y)], 2); tube(d, [(11, 10), (16, y)], 2); d.rectangle((0, y - 1, 3, y + 2), fill=BLOOD); d.line([(0, y - 1), (3, y - 1)], fill=LIVE); d.rectangle((16, y - 1, 19, y + 2), fill=BLOOD); d.line([(16, y - 1), (19, y - 1)], fill=LIVE)
    save(i, "gum_sides")


def blink():
    i = layer(); d = ImageDraw.Draw(i)
    d.line([(2, 16), (7, 5), (12, 14), (17, 4)], fill=WHITE, width=1); d.line([(2, 17), (7, 6), (12, 15), (17, 5)], fill=HOT)
    for x, y in ((7, 5), (12, 14), (17, 4)): d.line([(x - 3, y), (x + 3 if x < 16 else 19, y)], fill=LIVE); d.line([(x, max(0, y - 3)), (x, y + 3)], fill=LIVE); d.point((x, y), fill=WHITE)
    save(i, "gum_blink")


def leap():
    i = layer(); d = ImageDraw.Draw(i)
    d.arc((1, 13, 18, 19), 0, 180, fill=DUST, width=2); d.line([(4, 15), (2, 11)], fill=DUST); d.line([(15, 15), (17, 11)], fill=DUST)
    d.polygon([(10, 0), (15, 6), (12, 6), (12, 13), (8, 13), (8, 6), (5, 6)], fill=BLOOD); d.line([(10, 1), (6, 5)], fill=LIVE); d.line([(8, 7), (8, 13)], fill=LIVE); d.line([(11, 7), (11, 12)], fill=HOT)
    save(i, "gum_leap")


def ricochet():
    i = layer(); d = ImageDraw.Draw(i)
    d.rectangle((0, 0, 19, 1), fill=DUST); d.rectangle((0, 18, 19, 19), fill=DUST)
    tube(d, [(1, 10), (6, 3), (12, 16), (16, 8)], 2); tube(d, [(1, 11), (7, 16), (11, 4), (14, 11)], 2)
    for x, y in ((6, 3), (12, 16), (7, 16), (11, 4)): d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=HOT)
    claw(d, 14, 4, 4); claw(d, 13, 11, 4); save(i, "gum_ricochet")


def oeil():
    """La vision du futur : un oeil rouge, et ce qu'il voit deja autour."""
    i = layer(); d = ImageDraw.Draw(i)
    d.polygon([(1, 10), (6, 5), (13, 5), (18, 10), (13, 15), (6, 15)], fill=WHITE); d.ellipse((6, 6, 13, 13), fill=BLOOD); d.ellipse((7, 7, 12, 12), fill=LIVE); d.rectangle((9, 8, 10, 11), fill=DARK); d.point((8, 8), fill=WHITE)
    for a in ((3, 3), (16, 3), (9, 1), (10, 1)): d.point(a, fill=HOT)
    d.line([(4, 17), (15, 17)], fill=HOT); save(i, "haki_future")


if __name__ == "__main__":
    sides(); blink(); leap(); ricochet(); oeil()
    snake(); lunge(); broken(); flurry()
    fruit(); pistol(); rocket(); gatling(); whip(); tornado(); gear(); catapult(); ram(); saw(); clap(); giant()
    gear3(); volley(); cannon(); stomp(); hunt(); sweep(); balloon()
