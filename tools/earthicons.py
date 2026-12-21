"""Le fruit de la terre : texture de l'objet (16 x 16) et icones des techniques (20 x 20)."""
from PIL import Image, ImageDraw, ImageFilter

OUT = "src/main/resources/assets/onepiecemod/textures/"
EDGE = (28, 20, 12, 255)
BROWN = (134, 92, 52, 255)
BROWN_L = (178, 130, 80, 255)
BROWN_D = (88, 58, 30, 255)
GRASS = (92, 150, 62, 255)
GRASS_D = (62, 108, 40, 255)
STONE = (150, 150, 156, 255)
STONE_L = (190, 190, 196, 255)
STONE_D = (100, 100, 108, 255)
SKY = (196, 226, 255, 255)
DUST = (214, 190, 150, 255)


def outline(img, color=EDGE):
    grown = img.getchannel("A").filter(ImageFilter.MaxFilter(3))
    edge = Image.new("RGBA", img.size, color)
    edge.putalpha(grown)
    return Image.alpha_composite(edge, img)


def fruit():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((2, 4, 13, 15), fill=BROWN)
    d.ellipse((3, 5, 8, 9), fill=BROWN_L)
    # des fissures de terre et des cailloux
    d.line([(6, 9), (8, 12), (7, 14)], fill=BROWN_D)
    d.line([(10, 8), (11, 11)], fill=BROWN_D)
    d.rectangle((4, 11, 5, 12), fill=STONE)
    d.rectangle((10, 13, 11, 13), fill=STONE_D)
    d.rectangle((7, 1, 8, 4), fill=GRASS_D)
    d.polygon([(8, 2), (12, 0), (13, 2), (9, 4)], fill=GRASS)
    outline(img).save(OUT + "item/tsuchi_tsuchi_fruit.png")


def layer():
    return Image.new("RGBA", (20, 20), (0, 0, 0, 0))


def save(img, name):
    outline(img).save(OUT + "gui/skill/" + name + ".png")


def block(d, x0, y0, x1, y1, fill=BROWN, top=BROWN_L, shade=BROWN_D):
    d.rectangle((x0, y0, x1, y1), fill=fill)
    d.line([(x0, y0), (x1, y0)], fill=top)
    d.line([(x0, y1), (x1, y1)], fill=shade)


def rock():
    i = layer(); d = ImageDraw.Draw(i)
    d.polygon([(4, 15), (3, 9), (7, 4), (13, 4), (17, 9), (16, 15)], fill=STONE)
    d.polygon([(7, 4), (13, 4), (11, 8), (6, 8)], fill=STONE_L)
    d.polygon([(11, 8), (17, 9), (16, 15), (12, 15)], fill=STONE_D)
    for y in (6, 11, 16): d.line([(0, y), (2, y)], fill=SKY)
    save(i, "earth_rock")


def wave():
    i = layer(); d = ImageDraw.Draw(i)
    for k in range(4):
        x = 1 + k * 4
        block(d, x, 14 - k * 3, x + 3, 17)
    block(d, 13, 3, 18, 17, STONE, STONE_L, STONE_D)
    save(i, "earth_wave")


def crush():
    i = layer(); d = ImageDraw.Draw(i)
    d.rectangle((2, 9, 17, 17), fill=BROWN_D)
    d.rectangle((6, 9, 13, 17), fill=(30, 22, 14, 255))
    block(d, 1, 3, 18, 7, STONE, STONE_L, STONE_D)
    d.rectangle((9, 11, 10, 14), fill=SKY)
    d.ellipse((8, 9, 11, 12), fill=SKY)
    save(i, "earth_crush")


def clap():
    i = layer(); d = ImageDraw.Draw(i)
    block(d, 1, 2, 6, 16, STONE, STONE_L, STONE_D)
    block(d, 13, 2, 18, 16, STONE, STONE_L, STONE_D)
    d.polygon([(8, 7), (11, 9), (8, 11)], fill=SKY)
    d.polygon([(12, 7), (9, 9), (12, 11)], fill=SKY)
    d.rectangle((0, 17, 19, 18), fill=BROWN)
    save(i, "earth_clap")


def arena():
    i = layer(); d = ImageDraw.Draw(i)
    d.ellipse((1, 1, 18, 18), fill=BROWN)
    d.ellipse((5, 5, 14, 14), fill=(60, 44, 26, 255))
    for a in range(0, 360, 45):
        pass
    d.arc((1, 1, 18, 18), 0, 360, fill=BROWN_L)
    d.line([(9, 6), (9, 13)], fill=DUST); d.line([(6, 9), (13, 9)], fill=DUST)
    save(i, "earth_arena")


def land():
    i = layer(); d = ImageDraw.Draw(i)
    for x, y in ((2, 2), (12, 3), (7, 8), (1, 12), (13, 12)):
        block(d, x, y, x + 5, y + 5)
    d.line([(8, 17), (11, 17)], fill=BROWN_D)
    save(i, "earth_land")


def maxi():
    i = layer(); d = ImageDraw.Draw(i)
    block(d, 0, 1, 5, 12, STONE, STONE_L, STONE_D)
    block(d, 14, 1, 19, 12, STONE, STONE_L, STONE_D)
    d.rectangle((3, 13, 16, 19), fill=(30, 22, 14, 255))
    block(d, 6, 8, 13, 11, BROWN)
    d.polygon([(7, 3), (10, 6), (13, 3)], fill=SKY)
    save(i, "earth_max")


if __name__ == "__main__":
    fruit(); rock(); wave(); crush(); clap(); arena(); land(); maxi()
