"""Le Bastion gonfle (forme ballon du fruit de caoutchouc) : la peau de la boule, les blocs de cristal des mains, une case blanche.

L'image fait 128 x 64. La boule est un cube gonfle : six faces de 20 x 20 cases, une facette par case, rangees 3 x 2 a partir de (0, 0) dans
l'ordre +X -X +Y -Y +Z -Z (l'avant du joueur est -Z, sa droite +X). A droite, des blocs de 12 x 12 : le coeur sombre, les aretes claires.
"""
import math
import random

from PIL import Image

OUT = "src/main/resources/assets/onepiecemod/textures/entity/bastion.png"
N = 20
RAMP = [(13, 7, 16), (23, 10, 24), (35, 13, 32), (58, 15, 42), (96, 17, 52), (144, 22, 66), (196, 40, 92), (240, 98, 138), (255, 182, 202), (255, 242, 246)]


def unit(v):
    n = math.sqrt(sum(a * a for a in v))
    return tuple(a / n for a in v)


def spot(face, i, j):
    """La direction du milieu d'une case : les cases ont presque toutes la meme taille."""
    a, b = math.tan((2 * (i + .5) / N - 1) * math.pi / 4), math.tan((2 * (j + .5) / N - 1) * math.pi / 4)
    return unit([(1, -b, -a), (-1, -b, a), (a, 1, b), (a, -1, -b), (a, -b, 1), (-a, -b, -1)][face])


class Noise:
    def __init__(self):
        self.t = {}

    def at(self, *k):
        if k not in self.t:
            self.t[k] = random.Random(k[0] * 73856093 ^ k[1] * 19349663 ^ k[2] * 83492791 ^ k[3] * 2654435).random()
        return self.t[k]

    def __call__(self, p, scale, seed):
        q = [a * scale + 40 for a in p]
        i = [math.floor(a) for a in q]
        f = [a - b for a, b in zip(q, i)]
        f = [a * a * (3 - 2 * a) for a in f]
        s = 0
        for c in range(8):
            w = 1
            for k in range(3):
                w *= f[k] if c >> k & 1 else 1 - f[k]
            s += w * self.at(i[0] + (c & 1), i[1] + (c >> 1 & 1), i[2] + (c >> 2 & 1), seed)
        return s


noise, rnd = Noise(), random.Random(8)
step = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
dot = lambda a, b: sum(x * y for x, y in zip(a, b))
# les reflets : vers ou, le rayon du coeur et du bord (degres), la force
GLOSS = [((-.50, .42, -.76), 3.5, 21, 7.6), ((.66, .40, -.62), 4, 22, 4.4), ((.52, .46, .70), 3.5, 20, 7.2), ((-.70, .34, .60), 3, 18, 4.6), ((-.86, .52, -.10), 4, 17, 4.2), ((.90, .44, .05), 4, 17, 4.2),
         ((.62, -.44, -.64), 5, 20, 3.8), ((-.66, -.36, -.66), 4, 18, 3.6), ((-.60, -.44, .66), 5, 20, 3.8), ((.70, -.36, .60), 4, 18, 3.4)]
sheet = Image.new("RGBA", (128, 64), (0, 0, 0, 0))
for face in range(6):
    for i in range(N):
        for j in range(N):
            n = spot(face, i, j)
            wild = tuple(a + .10 * (noise(n, 7, 5 + k) - .5) for k, a in enumerate(n))
            blot = .74 * noise(n, 2.1, 11) + .26 * noise(n, 5.1, 12)
            s = 1.1 + .9 * noise(n, 6, 3) + .7 * rnd.random()
            # de grandes taches aux bords en escalier, soulignes d'un filet cramoisi
            s += 1.3 * (blot > .52) + 2.3 * (abs(blot - .52) < .024)
            for d, core, edge, force in GLOSS:
                a = math.degrees(math.acos(max(-1, min(1, dot(unit(wild), unit(d))))))
                s += force * (1 - step(a, core, edge)) * (.82 + .36 * rnd.random())
            # les flancs rougeoient, le ventre et le dessous restent noirs
            s += 1.2 * step(abs(n[0]), .72, 1) - 1.1 * step(-n[1], .55, 1)
            sheet.putpixel((face % 3 * N + i, face // 3 * N + j), (*RAMP[int(max(0, min(len(RAMP) - 1, s)))], 255))
# les blocs de cristal des mains : quatre sortes
for kind in range(4):
    for x in range(12):
        for y in range(12):
            edge = min(x, y, 11 - x, 11 - y)
            s = (5.3 if edge == 0 else 3.6 if edge == 1 else 2.9) + .9 * rnd.random() + .3 * kind
            # la lumiere vient d'en haut a gauche ; un reflet en biais traverse le bloc
            s += .9 * (y == 0) - 1.4 * (y == 11) + (1.6 if edge > 1 and abs(x + y - 9 - kind) < 1 else 0) + (1.2 if edge > 1 and rnd.random() < .10 else 0)
            sheet.putpixel((64 + kind % 2 * 12 + x, kind // 2 * 12 + y), (*RAMP[int(max(0, min(8, s)))], 255))
# le bras : presque noir, avec des bandes
for x in range(12):
    for y in range(12):
        s = 1.2 + .8 * rnd.random() + 1.5 * (y % 4 == 0) + (2.2 if x in (2, 3) else 0)
        sheet.putpixel((88 + x, y), (*RAMP[int(s)], 255))
for x in range(12):
    for y in range(12):
        sheet.putpixel((88 + x, 12 + y), (255, 255, 255, 255))
sheet.save(OUT)
