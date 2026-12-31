"""L'ambiance d'Elyshimasi (client/Ambiance.java) : les images de ce qui vole, et les cinq bruits en boucle, fabriques ici de zero (aucun enregistrement).
Usage : python3 tools/ambiance.py. Les bruits sont periodiques : la fin rejoint le debut sans claquer."""
import json, os, subprocess
import numpy as np
from PIL import Image
A = "src/main/resources/assets/onepiecemod/"; R = np.random.default_rng(118); SR = 32000
# ---------------------------------------------------------------- les images
def dessin(nom, lignes, coul):
    im = np.zeros((8, 8, 4), np.uint8)
    for y, l in enumerate(lignes):
        for x, c in enumerate(l):
            if c != ".": im[y, x] = (*coul[c], 255)
    Image.fromarray(im).save(A+f"textures/particle/{nom}.png")
def images():
    P = {"a": (255, 214, 234), "b": (252, 184, 216), "c": (240, 148, 192), "d": (255, 240, 248)}; B = {"a": (196, 220, 104), "b": (150, 186, 66), "c": (112, 150, 48)}; E = {"a": (238, 96, 54), "b": (206, 54, 38), "c": (150, 34, 32)}
    dessin("petale_0", ("........", "..dda...", ".daaab..", ".aaabb..", "..abbc..", "...bc...", "........", "........"), P); dessin("petale_1", ("........", "...da...", "..daab..", ".daabbc.", "..abbc..", "...cc...", "........", "........"), P)
    dessin("petale_2", ("........", "..d.a...", ".dabab..", ".aabbb..", ".abbbc..", "..bcc...", "........", "........"), P); dessin("petale_3", ("........", "........", "..dda...", ".aabbc..", "..bcc...", "........", "........", "........"), P)
    dessin("bambou_0", ("......a.", ".....ab.", "....ab..", "...abb..", "..abc...", ".abc....", ".bc.....", "........"), B); dessin("bambou_1", (".a......", ".ab.....", "..ab....", "..abb...", "...abc..", "....abc.", ".....bc.", "........"), B)
    dessin("erable_0", ("...a....", ".a.a.a..", "..aaa...", "aaabaaa.", "..bbb...", ".b.c.b..", "...c....", "........"), E); dessin("erable_1", ("..a..a..", "..aaaa..", ".aabba..", "..abbb..", ".b.bc.b.", "....c...", "....c...", "........"), E)
    for i, c in enumerate((((248, 74, 70), (204, 26, 44), (128, 12, 30)), ((250, 160, 60), (226, 106, 26), (150, 58, 16)), ((255, 220, 90), (234, 172, 34), (166, 106, 20)))):   # les feuilles de l'ile d'Automne : rubis, ambre, or
        q = dict(zip("abc", c)); dessin(f"automne_{i*2}", ("...a....", "..aab...", ".aaabb..", ".aabbb..", ".aabbc..", "..bbc...", "...c....", "...c...."), q); dessin(f"automne_{i*2+1}", ("........", "..aa....", ".aaabb..", ".aabbbb.", "..bbbcc.", "...bccc.", "......c.", "........"), q)
    y, x = np.mgrid[0:8, 0:8]; d = np.maximum(abs(x-3.5), abs(y-3.5)); im = np.zeros((8, 8, 4), np.uint8); im[..., :3] = (206, 255, 96); im[..., 3] = np.select([d < 1, d < 2, d < 3, d < 4], [255, 150, 60, 18]); im[d < 1, :3] = (252, 255, 206); Image.fromarray(im).save(A+"textures/particle/luciole.png")
    im = np.zeros((8, 8, 4), np.uint8); im[..., :3] = 255; m = np.minimum(abs(x-3.5), abs(y-3.5)); im[..., 3] = np.where(m < 1, np.select([d < 1, d < 2, d < 3, d < 4], [255, 210, 130, 50]), np.where(d < 2, 70, 0)); Image.fromarray(im).save(A+"textures/particle/eclat.png")
    # la nappe : un nuage doux, en gros pixels, sans bord visible
    n = 32; q = np.fft.fftfreq(n)*n; K = np.hypot(*np.meshgrid(q, q)); K[0, 0] = 1; b = np.fft.ifft2(np.fft.fft2(R.normal(size=(n, n)))*K**-1.6*(K > .5)).real; b /= b.std(); y, x = np.mgrid[0:n, 0:n]; d = np.hypot((x-15.5)/15.5, (y-15.5)/12.); a = np.clip(1-d, 0, 1)**1.1*np.clip(.72+.30*b, 0, 1.2)
    im = np.zeros((n, n, 4), np.uint8); im[..., :3] = (236, 244, 246); a = a/a.max(); im[..., 3] = np.select([a > .62, a > .40, a > .20], [255, 200, 145])   # le jeu jette les points de moins d'un dixieme d'opacite : trois tons, pas de degrade
    Image.fromarray(im).save(A+"textures/particle/nappe.png")
    json.dump({"textures": ["onepiecemod:"+n for n in ("petale_0", "petale_1", "petale_2", "petale_3", "bambou_0", "bambou_1", "erable_0", "erable_1", "luciole", "nappe", "eclat", *(f"automne_{i}" for i in range(6)))]}, open(A+"particles/ambiance.json", "w"))
# ---------------------------------------------------------------- les bruits
def bruit(n, forme):
    """Un bruit de n echantillons, periodique, dont le spectre suit « forme » (frequence -> amplitude)."""
    f = np.fft.rfftfreq(n, 1/SR); s = forme(f)*np.exp(2j*np.pi*R.random(len(f))); s[0] = 0; o = np.fft.irfft(s, n); return o/o.std()
def lent(n, tours):
    """Une courbe lente et periodique, entre 0 et 1."""
    t = np.arange(n)/n; o = sum(np.cos(2*np.pi*(k*t+R.random()))/k**.7 for k in range(1, tours+1)); return (o-o.min())/(o.max()-o.min())
bande = lambda a, b, p=0.: lambda f: np.where(f > 0, 1/(1+(a/np.maximum(f, 1))**4)/(1+(f/b)**4), 0)*np.maximum(f, 20)**p
def pose(o, i, s): i = int(i); k = (np.arange(len(s))+i) % len(o); np.add.at(o, k, s)
def vent():
    n = SR*14; g = lent(n, 5); corps = bruit(n, bande(90, 420, -.8))*(.35+.65*g); siffle = bruit(n, bande(500, 1100, -.5))*(.08+.42*g**2); f = lent(n, 60); return corps+siffle+bruit(n, bande(2200, 6500, -.6))*(.05+.30*g**1.5)*(.35+.65*f)
def bambous():
    n = SR*13; g = lent(n, 4); o = bruit(n, bande(1800, 7000, -.5))*(.10+.34*g)*(.3+.7*lent(n, 80)); o += bruit(n, bande(120, 500, -.7))*.16
    for _ in range(26):   # les chaumes creux qui se cognent : deux ou trois modes graves, tres amortis
        i = R.uniform(0, n); f0 = R.uniform(240, 560); t = np.arange(int(SR*.32))/SR; c = sum(a*np.sin(2*np.pi*f0*m*t)*np.exp(-t*d) for m, a, d in ((1, 1., 24), (2.71, .42, 42), (5.1, .16, 80))); c[:40] *= np.linspace(0, 1, 40); pose(o, i, c*R.uniform(.25, 1.0)*(.3+g[int(i)]))
        if R.random() < .4: pose(o, i+SR*R.uniform(.06, .16), c*R.uniform(.15, .4))
    for _ in range(3):   # un long grincement
        i = R.uniform(0, n); l = int(SR*R.uniform(.5, .9)); t = np.arange(l)/SR; f = R.uniform(170, 260)*(1+.12*np.sin(2*np.pi*t*R.uniform(.8, 1.6))); ph = np.cumsum(f)/SR; pose(o, i, np.sign(np.sin(2*np.pi*ph))*np.sin(2*np.pi*ph*3.02)*np.sin(np.pi*t*SR/l)**2*.16)
    return o
def chute():
    n = SR*9; o = bruit(n, bande(60, 5200, -.52))+.55*bruit(n, bande(35, 140, -.5))*(.8+.2*lent(n, 9)); o *= .88+.12*lent(n, 24)
    for _ in range(420): f = R.uniform(380, 1500); l = int(SR*R.uniform(.012, .05)); t = np.arange(l)/SR; pose(o, R.uniform(0, n), np.sin(2*np.pi*f*t*(1+t*6))*np.exp(-t*70)*R.uniform(.1, .5))
    return o
def vagues():
    n = SR*15; o = bruit(n, bande(50, 380, -.6))*.22; t = np.arange(n)/SR
    for d, f in ((1., 1.), (8.3, .8)):   # deux vagues : elle monte, elle casse, elle se retire en chuintant
        u = (t-d) % 15; m = np.where(u < 2.4, (u/2.4)**2.2, np.exp(-(u-2.4)*.95)); o += bruit(n, bande(90, 1500, -.6))*m*f; r = np.where(u < 2.6, 0, np.minimum((u-2.6)/.8, 1)*np.exp(-np.maximum(0, u-3.4)*.55)); o += bruit(n, bande(1600, 7500, -.3))*r*f*.42
    return o
def grillons():
    n = SR*12; o = bruit(n, bande(200, 900, -.8))*.03
    for f, rythme, fort, dec in ((4150, 24, 1., 0.), (3720, 18, .55, .31), (4560, 30, .35, .7)):   # trois grillons, chacun son pas (un nombre entier de chants par boucle)
        for k in range(rythme):
            i = (k+dec)*n/rythme+R.normal()*SR*.006
            for j in range(3): l = int(SR*.022); t = np.arange(l)/SR; pose(o, i+j*SR*.036, np.sin(2*np.pi*f*t+.5*np.sin(2*np.pi*90*t))*np.sin(np.pi*np.arange(l)/l)**1.5*fort*(.7+.3*j/2)*R.uniform(.85, 1))
    return o
def sons():
    os.makedirs(A+"sounds/ambiance", exist_ok=True); L = {}
    for nom, f, niveau, q in (("vent", vent, .16, 2), ("bambous", bambous, .13, 2), ("chute", chute, .20, 3), ("vagues", vagues, .17, 2), ("grillons", grillons, .10, 3)):
        o = f(); o = o/np.sqrt((o**2).mean())*niveau; o = np.tanh(o*1.1)/1.1; b = (np.clip(o, -1, 1)*32000).astype("<i2").tobytes(); p = A+f"sounds/ambiance/{nom}.ogg"; subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "1", "-i", "-", "-c:a", "libvorbis", "-q:a", str(q), "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", p], input=b, check=True)
        L["ambiance."+nom] = {"category": "ambient", "sounds": [{"name": f"onepiecemod:ambiance/{nom}", "stream": False}]}; print(nom, len(o)/SR, "s,", os.path.getsize(p)//1000, "Ko, crete", round(float(abs(o).max()), 2), "raccord", round(float(abs(o[0]-o[-1])), 3))
    json.dump(L, open(A+"sounds.json", "w"), indent=1)
if __name__ == "__main__": images(); "--images" in __import__("sys").argv or sons()
