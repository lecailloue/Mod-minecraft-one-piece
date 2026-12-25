"""Les effets de la seconde forme du caoutchouc ("Surpression") : volutes de vapeur, halo rose, point blanc. Une seule image de 128 x 64."""
import math

from PIL import Image

OUT = "src/main/resources/assets/onepiecemod/textures/entity/surge.png"
PARTICLE = "src/main/resources/assets/onepiecemod/textures/particle/steam_%d.png"


def wisp(variant, frame):
    """Une volute de 8 x 16 carres (deux fois plus gros sur l'image) : un ruban qui serpente, epais en bas, fin et troue en haut."""
    w, h = 8, 16
    img = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
    flip = -1 if variant else 1
    for y in range(h):
        up = y / (h - 1)                     # 0 en bas, 1 en haut
        middle = 3.5 + flip * (0.4 + 1.9 * up) * math.sin(y * 0.62 + variant * 1.1 - frame * 1.05)
        thick = (1.9 - 0.85 * up) * (1 - 0.055 * frame) + 0.25 * math.sin(y * 1.7 + variant * 2)
        for x in range(w):
            d = abs(x - middle)
            if d > thick:
                continue
            # les bords sont un peu gris rose, le coeur est blanc ; les deux bouts s'effacent
            fade = min(1, (y + 1) / 3) * min(1, (h - y) / 6)
            core = d < thick - 0.75
            alpha = (228 if core else 150) * fade
            if up > 0.55 and (x * 3 + y * 5 + variant * 7 + frame) % (9 - frame // 2) == 0:
                alpha *= 0.35
            c = (255, 255, 255) if core else (244, 230, 240)
            for i in range(2):
                for j in range(2):
                    img.putpixel((x * 2 + i, (h - 1 - y) * 2 + j), (*c, int(alpha // 16 * 16)))
    return img


sheet = Image.new("RGBA", (128, 64), (0, 0, 0, 0))
for v in range(2):
    for f in range(6):
        sheet.paste(wisp(v, f), (f * 16, v * 32))
# le halo au sol : un disque qui s'efface vers le bord, par carres
for x in range(16):
    for y in range(16):
        r = math.hypot(x - 7.5, y - 7.5) / 8
        a = max(0, 1 - r) ** 1.3
        for i in range(4):
            sheet.putpixel((96 + x * 2 + i % 2, y * 2 + i // 2), (255, 255, 255, int(a * 255 // 12 * 12)))
# un carre blanc : la teinte, le lisere, les traits de vitesse et les etincelles sont colories par le jeu
for x in range(104, 120):
    for y in range(40, 56):
        sheet.putpixel((x, y), (255, 255, 255, 255))
sheet.save(OUT)

# les memes volutes, une par image : ce sont les particules du jeu
for v in range(2):
    for f in range(6):
        alone = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
        alone.paste(wisp(v, f), (8, 0))
        alone.save(PARTICLE % (v * 6 + f))


def ribbon():
    """Un morceau de ruban de vapeur, couche, qui se repete tous les 32 points : le coeur blanc, des plis gris rose, des bords en marches."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    turn = 2 * math.pi / 16
    for x in range(16):
        top = 3.4 + .9 * math.sin(x * turn + 1) + .7 * math.sin(3 * x * turn)
        low = 3.4 + .9 * math.sin(x * turn + 3) + .7 * math.sin(2 * x * turn + 2)
        fold = 1.2 * math.sin(2 * x * turn + .6)
        for y in range(16):
            d = y - 7.5
            if d < -top or d > low:
                continue
            edge = d < -top + 1 or d > low - 1
            crease = abs(d - fold) < .8 and x % 5 != 0
            c = (226, 218, 232) if crease else (246, 240, 248) if edge else (255, 255, 255)
            for i in range(2):
                for j in range(2):
                    img.putpixel((x * 2 + i, y * 2 + j), (*c, 128 if edge else 216))
    return img


ribbon().save(PARTICLE % 12)


def lump():
    """Une boule de nuage en gros carres : blanche, un peu grise et mauve par en dessous."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    for x in range(16):
        for y in range(16):
            dx, dy = x - 7.5, y - 7.5
            r = math.hypot(dx, dy) + .5 * math.sin(math.atan2(dy, dx) * 5 + .7)
            if r > 7.3:
                continue
            low = dy + .35 * abs(dx)
            c = (208, 200, 220) if low > 5.6 else (228, 222, 236) if low > 3.4 else (244, 241, 248) if r > 6 or low > 1.6 and (x + y) % 5 == 0 else (255, 255, 255)
            for i in range(2):
                for j in range(2):
                    img.putpixel((x * 2 + i, y * 2 + j), (*c, 200 if r > 6.4 else 244))
    return img


lump().save(PARTICLE % 13)
