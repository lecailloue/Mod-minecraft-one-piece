"""La Fulgurance elastique du fruit de caoutchouc : le cristal noir et rouge des gants, des bottes et des longs bras. Une image de 128 x 64.

A droite, la meme disposition que bastion.png (les mains sont les memes) : quatre blocs de 12 x 12, une bande pour les bras, une case blanche ;
et juste dessous, les memes avec leurs seules aretes, pour qu'elles brillent dans le noir. A gauche, les petites facettes de 6 x 6 des gants et
des bottes, puis leurs aretes.
"""
import colorsys
import random

from PIL import Image

OUT = "src/main/resources/assets/onepiecemod/textures/entity/fulgur.png"
RAMP = [(12, 6, 11), (21, 9, 16), (34, 11, 20), (56, 13, 26), (90, 16, 33), (134, 21, 42), (186, 32, 54), (236, 60, 72), (255, 124, 122), (255, 214, 206)]
rnd = random.Random(5)
sheet = Image.new("RGBA", (128, 64), (0, 0, 0, 0))


def dot(x, y, level, lit, down):
    """Un point, et sa copie dans la planche des aretes s'il est allume."""
    c = RAMP[int(max(0, min(len(RAMP) - 1, level)))]
    sheet.putpixel((x, y), (*c, 255))
    if lit:
        sheet.putpixel((x, y + down), (*c, 255))


# les blocs des poings : quatre sortes, le coeur presque noir, une facette qui rougeoie, les aretes vives
for kind in range(4):
    for x in range(12):
        for y in range(12):
            edge = min(x, y, 11 - x, 11 - y)
            slope = (x * (1 if kind % 2 else -1) + y * (1.3 if kind < 2 else -1.1)) / 12
            level = 1.7 + .8 * rnd.random() + (2.6 if slope > .35 else 1.2 if slope > -.1 else 0) + (.8 if kind == 3 else 0)
            lit = edge == 0
            if lit:
                level = 7.2 if (y if kind % 2 else x) == 0 else 5.8 if x == 0 or y == 0 else 4.4
            elif edge == 1:
                level += 1.2
            dot(64 + kind % 2 * 12 + x, kind // 2 * 12 + y, level, lit and level > 6, 24)
# la bande des bras : les deux bords s'allument, de grandes facettes en biais
for x in range(12):
    for y in range(12):
        lit = x in (0, 11)
        level = (7.2 if x == 0 else 5.6) if lit else 1.0 + .6 * rnd.random() + (2.4 if (x + y) % 12 < 4 else .8 if (x + 12 - y) % 12 < 5 else 0)
        if y == 0 and not lit:
            level = 5
        dot(88 + x, y, level, lit and level > 6, 24)
        sheet.putpixel((88 + x, 12 + y), (255, 255, 255, 255))
# les petites facettes : presque noire, rougeoyante vers le bas, un coin rouge, toute rouge
for kind in range(4):
    for x in range(6):
        for y in range(6):
            r = .7 * rnd.random()
            lit = False
            if kind == 0:
                level = 1.0 + r + .22 * y + (3.6 if x == 0 else 0)
            elif kind == 1:
                lit, level = y == 5, 1.6 + .82 * y + r
            elif kind == 2:
                lit, level = x + y == 4, (4.0 - .3 * x if x + y < 4 else 1.3) + r
            else:
                lit, level = x == 5, 5.9 - .4 * y + r
            dot(kind * 6 + x, y, 7.2 if lit else level, lit, 8)
sheet.save(OUT)

# les eclats et les anneaux du caoutchouc (zoan_gum_burst), du rose au rouge du cristal
BURST = "src/main/resources/assets/onepiecemod/textures/entity/zoan_gum_burst%s.png"
pink = Image.open(BURST % "").convert("RGBA")
for x in range(pink.width):
    for y in range(pink.height):
        r, g, b, a = pink.getpixel((x, y))
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if a and .7 < h < .985 and s > .04:
            r, g, b = (round(c * 255) for c in colorsys.hsv_to_rgb(.985, min(1, s * 1.25), v if s < .5 else v * .94))
            pink.putpixel((x, y), (r, g, b, a))
pink.save(BURST % "_red")
