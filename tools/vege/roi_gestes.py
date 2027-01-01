"""Les gestes du roi dechu (roi.py). Le moteur est celui du colosse de la mine (minier_gestes.py) : les mains restent sur la prise, les pieds sur leurs appuis ; on n'en change que les mesures.
Usage : python3 tools/vege/roi_gestes.py [--poses | --film geste:tick ...] ; sans rien : maillages/roi_gestes.bin, roi.json, et le modele."""
import json, struct, sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from roi import *
from scipy.spatial.transform import Rotation as Ro
_g = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "minier_gestes.py"), encoding="utf-8").read(); _c = lambda a, b: _g[_g.index(a):_g.index(b)]
CENTRE_ = tuple(n for n in OSC if n not in ("pioche",) and n[:-2] not in ("bras", "avant", "main", "doigts", "bouts", "pouce", "cuisse", "tibia", "pied"))
_moteur = (_c("ECH = .074", "# ------------------------------------------------------------------ les poses")+_c("def bas_(C, M", 'if __name__ == "__main__" and "--debout"')+_c("def jambes(", "K = {}")+_c("MAINS = lambda p", "def calcule(C)")+_c("def calcule(C)", "def film(C")).replace("ECH = .074", "ECH = .05").replace('("bassin", "torse", "tete", "pagne", "yeux", "coeur")', "CENTRE_").replace("L2+12.5", "L2+8.6").replace('if o != "pioche"', 'if o[:4] not in ("pioc", "cape", "pagn")').replace("(-11, 11) for y in (-10, -2) for z in (-14, 19)", "(-7, 7) for y in (-9, -1) for z in (-9, 15)")
exec(compile(_moteur, "moteur des gestes", "exec")); ECH = .05
LIBRES = ["sonne", "genoux", "eteint", "eveil", "eveil2"]
DEBOUT = {"torse": (1, 0, 0), "cuisse_d": (0, 0, -1), "cuisse_g": (0, 0, 1), "pioche": dict(buste=0, c=(0, 70, 21), axe=(0, -1, .02), lame=(1, 0, 0), g=-6, d=3.5, coude_g=(1, -.2, -.3), coude_d=(-1, -.2, -.3))}
CAPE = lambda a=0, b=0, c=0, d=0, z=0, y=0: {"cape_a": (a, y*.3, z*.5), "cape_b": (b, y*.3, z*.7), "cape_c": (c, y*.3, z*.8), "cape_d": (d, y*.3, z*.8)}   # a, b, c, d : chaque etage s'ecarte du dos ; z : elle part sur le cote
K = {"debout": DEBOUT}
K["plante"] = {"_y": -2, "torse": (6, 0, 0), "tete": (4, 0, 0), **jambes((-8, 12), (-8, 12), 5), "pioche": dict(buste=0, c=(0, 66, 23), axe=(0, -1, .03), lame=(1, 0, 0), g=-6, d=3.5, coude_g=(1, -.1, -.2), coude_d=(-1, -.1, -.2)), **CAPE(2, 2, 2, 2)}
K["garde"] = {"_y": -4, "bassin": (0, -14, 0), "torse": (8, -12, 0), "tete": (-2, 24, 0), **jambes((-6, 20), (-26, 32), 7), "pioche": dict(c=(7, 62, 20), axe=(-.50, .80, .34), lame=(.8, .5, -.2), g=-7, d=3, coude_g=(1, -.6, 0), coude_d=(-1, -.5, -.3)), **CAPE(6, 4, 4, 3, 5)}
# --- le fauchage : la lame passe a l'horizontale, de sa droite a sa gauche ; puis le revers
K["fauche_arme"] = {"_y": -7, "bassin": (0, -26, 0), "torse": (10, -42, 3), "tete": (0, 60, 0), **jambes((-4, 30), (-40, 44), 9), "pioche": dict(c=(-9, 66, 18), axe=(-.97, .22, -.10), lame=(.1, .1, 1), g=-7, d=3, coude_g=(1, -.3, .3), coude_d=(-1, -.2, -.5)), **CAPE(4, 4, 4, 2, -16, -20)}
K["fauche_milieu"] = {"_y": -10, "bassin": (4, 6, 0), "torse": (16, 8, 0), "tete": (-12, -8, 0), **jambes((-20, 42), (-44, 50), 11), "pioche": dict(c=(0, 62, 26), axe=(-.10, -.02, .99), lame=(1, 0, 0), g=-7, d=3, coude_g=(1, -.6, 0), coude_d=(-1, -.6, 0)), **CAPE(16, 12, 8, 6, 10, 10)}
K["fauche_fin"] = {"_y": -9, "bassin": (2, 30, 0), "torse": (12, 46, -3), "tete": (-8, -56, 0), **jambes((-38, 46), (-10, 32), 10), "pioche": dict(c=(9, 64, 18), axe=(.96, .10, -.20), lame=(-.1, -.1, -1), g=-7, d=3, coude_g=(1, -.2, -.5), coude_d=(-1, -.3, .3)), **CAPE(12, 10, 8, 6, 22, 24)}
K["revers_milieu"] = {**{k: v for k, v in K["fauche_milieu"].items() if k != "pioche"}, "pioche": dict(c=(0, 60, 26), axe=(.10, .12, .98), lame=(-1, 0, 0), g=-7, d=3, coude_g=(1, -.6, 0), coude_d=(-1, -.6, 0)), **CAPE(14, 10, 8, 6, -8, -10)}
K["revers_fin"] = {"_y": -8, "bassin": (0, -24, 0), "torse": (4, -44, 2), "tete": (0, 56, 0), **jambes((-4, 28), (-38, 42), 9), "pioche": dict(c=(-9, 74, 16), axe=(-.80, .58, -.16), lame=(.4, .4, 1), g=-7, d=3, coude_g=(1, -.2, .3), coude_d=(-1, -.2, -.5)), **CAPE(10, 8, 8, 6, -22, -24)}
# --- de tout la-haut
K["fend_arme"] = {"_y": -3, "bassin": (-6, -10, 0), "torse": (-16, -8, 0), "tete": (10, 14, 0), **jambes((10, 14), (-32, 30), 10), "pioche": dict(c=(0, 104, 1), axe=(-.52, .30, -.80), lame=(.84, .1, -.5), g=-7, d=3, coude_g=(1, .1, .5), coude_d=(-1, .1, .4)), **CAPE(8, 10, 12, 10, 12)}
K["fend_haut"] = {"_y": 0, "bassin": (-8, 0, 0), "torse": (-18, 0, 0), "tete": (16, 0, 0), **jambes((14, 8), (-24, 20), 10), "pioche": dict(c=(0, 110, 2), axe=(0, .72, -.69), lame=(1, 0, 0), g=-7, d=3, coude_g=(1, .1, .5), coude_d=(-1, .1, .5)), **CAPE(14, 14, 14, 12)}
K["fend_vole"] = {"_y": -4, "bassin": (4, 0, 0), "torse": (10, 0, 0), "tete": (-4, 0, 0), **jambes((4, 22), (-40, 40), 10), "pioche": dict(c=(0, 92, 24), axe=(0, .62, .78), lame=(1, 0, 0), g=-7, d=3, coude_g=(1, -.3, .2), coude_d=(-1, -.3, .2)), **CAPE(24, 18, 14, 10)}
K["fend_sol"] = {"_y": -14, "bassin": (16, 0, 0), "torse": (30, 0, 0), "tete": (-32, 0, 0), **jambes((4, 50), (-64, 66), 10), "pioche": dict(buste=0, c=(0, 30, 42), axe=(0, -.24, .97), lame=(1, 0, 0), g=-7, d=3, coude_g=(1, -.2, -.2), coude_d=(-1, -.2, -.2)), **CAPE(2, 10, 10, 8)}
# --- la faille : il leve l'epee droite, pointe en bas, et l'enfonce
K["faille_leve"] = {"_y": 1, "bassin": (-4, 0, 0), "torse": (-8, 0, 0), "tete": (10, 0, 0), **jambes((2, 6), (-8, 10), 8), "pioche": dict(c=(0, 96, 22), axe=(0, -1, .05), lame=(1, 0, 0), g=-6, d=3.5, coude_g=(1, .1, 0), coude_d=(-1, .1, 0)), **CAPE(12, 12, 10, 8)}
K["faille_sol"] = {"_y": -17, "bassin": (12, 0, 0), "torse": (20, 0, 0), "tete": (-16, 0, 0), **jambes((-54, 70), (-54, 70), 14), "pioche": dict(buste=0, c=(0, 47, 26), axe=(0, -1, .02), lame=(1, 0, 0), g=-6, d=3.5, coude_g=(1, .1, -.1), coude_d=(-1, .1, -.1)), **CAPE(2, 4, 2, 0, 6)}
# --- la parade : la lame en travers du corps
K["parade"] = {"_y": -6, "bassin": (0, -8, 0), "torse": (8, -4, 0), "tete": (2, 12, 0), **jambes((-12, 26), (-28, 36), 9), "pioche": dict(c=(-5, 62, 20), axe=(.62, .78, .08), lame=(.78, -.62, 0), g=-7, d=3, coude_g=(1, -.7, .1), coude_d=(-1, -.6, .1)), **CAPE(4, 4, 3, 2)}
K["estoc_arme"] = {"_y": -9, "bassin": (0, -34, 0), "torse": (10, -34, 0), "tete": (0, 64, 0), **jambes((-10, 42), (-44, 46), 9), "pioche": dict(buste=0, c=(-13, 64, 4), axe=(.05, .03, 1), lame=(.1, 1, 0), g=-7, d=3, coude_g=(1, -.4, .2), coude_d=(-1, .1, -.6)), **CAPE(4, 3, 2, 2, -8)}
K["estoc"] = {"_y": -12, "_o": (0, 0, 5), "bassin": (10, 10, 0), "torse": (20, 14, 0), "tete": (-20, -22, 0), **jambes((26, 26), (-66, 62), 8), "pioche": dict(buste=0, c=(1, 52, 40), axe=(0, .02, 1), lame=(.1, 1, 0), g=-7, d=3, coude_g=(1, -.4, 0), coude_d=(-1, -.3, -.2)), **CAPE(12, 12, 10, 8)}
K["riposte"] = {"_y": -3, "bassin": (-4, 26, 0), "torse": (-8, 34, 0), "tete": (8, -44, 0), **jambes((-20, 30), (-2, 20), 9), "pioche": dict(c=(8, 92, 18), axe=(.56, .78, .18), lame=(.1, .2, -1), g=-7, d=3, coude_g=(1, 0, 0), coude_d=(-1, -.2, .3)), **CAPE(18, 14, 10, 8, 14, 16)}
# --- la foudre : l'epee pend dans la main gauche, la droite appelle
LAI = dict(buste=0, c=(25, 46, 10), axe=(.34, -.90, .26), lame=(.9, .3, 0), g=-5, coude_g=(1, 0, -.5))
K["foudre_appel"] = {"_y": -3, "bassin": (0, 8, 0), "torse": (-6, 10, 0), "tete": (-6, -14, 0), **jambes((-10, 16), (-12, 22), 9), "_main_d": (-30, 88, 26), "_coude_d": (-1, -.8, -.1), "_dos_d": (-1, .3, -.3), "poing_d": .15, "pioche": dict(LAI), **CAPE(16, 14, 12, 10, 12)}
K["foudre_leve"] = {"_y": -1, "bassin": (-4, 4, 0), "torse": (-14, 4, 0), "tete": (-10, -6, 0), **jambes((-4, 12), (-12, 20), 10), "_main_d": (-26, 116, 10), "_coude_d": (-1, -.2, .3), "_dos_d": (-.4, .2, -1), "poing_d": 0, "pioche": dict(LAI), **CAPE(20, 18, 16, 14, 14)}
K["foudre_jette"] = {"_y": -8, "bassin": (8, -8, 0), "torse": (22, 24, 0), "tete": (-16, -16, 0), **jambes((-6, 32), (-36, 42), 9), "_main_d": (-10, 62, 42), "_coude_d": (-1, -.1, .2), "_dos_d": (0, 1, .2), "poing_d": .1, "pioche": dict(buste=0, c=(27, 42, 4), axe=(.40, -.86, -.10), lame=(.9, .4, 0), g=-5, coude_g=(1, 0, -.5)), **CAPE(8, 12, 10, 8, 8)}
# --- sonne, puis la fin : un genou, puis l'autre, le front sur la garde
K["sonne"] = {"_y": -18, "bassin": (6, 0, 0), "torse": (26, 0, 0), "tete": (18, 0, 6), **jambes((-86, 92), (4, 90), 7, None, 50), "pioche": dict(buste=0, c=(2, 48, 30), axe=(0, -1, .06), lame=(1, 0, 0), g=-6, d=3.5, coude_g=(1, .1, -.1), coude_d=(-1, .1, -.1)), **CAPE(8, 4, 0, -4)}
K["genoux"] = {"_y": -22, "bassin": (4, 0, 0), "torse": (22, 0, 4), "tete": (24, 0, 6), **jambes((-14, 104), (-20, 108), 8, 56, 56), "pioche": dict(buste=0, c=(1, 46, 27), axe=(0, -1, .05), lame=(1, 0, 0), g=-6, d=3.5, coude_g=(1, .1, -.1), coude_d=(-1, .1, -.1)), **CAPE(8, 4, 0, -4)}
K["eteint"] = {"_y": -24, "bassin": (10, 0, 0), "torse": (34, 0, 6), "tete": (40, 0, 8), **jambes((-22, 112), (-28, 116), 8, 54, 54), "pioche": dict(buste=0, c=(1, 46, 27), axe=(0, -1, .05), lame=(1, 0, 0), g=-6, d=3.5, coude_g=(1, -.1, -.1), coude_d=(-1, -.1, -.1)), **CAPE(10, 6, 2, -4)}
K["eveil"] = {"_y": -19, "bassin": (4, 0, 0), "torse": (10, 0, 0), "tete": (26, 0, 0), **jambes((-84, 90), (2, 92), 7, None, 50), "pioche": dict(buste=0, c=(0, 64, 26), axe=(0, -1, .03), lame=(1, 0, 0), g=-6, d=3.5, coude_g=(1, -.1, 0), coude_d=(-1, -.1, 0)), **CAPE(4, 4, 0, -4)}
K["eveil2"] = {**K["eveil"], "torse": (4, 0, 0), "tete": (-6, 0, 0)}
K["blesse"] = {"_y": -6, "bassin": (-6, 8, 3), "torse": (-10, 18, 6), "tete": (16, -8, 6), **jambes((8, 20), (-30, 34), 8), "pioche": dict(buste=0, c=(22, 52, 14), axe=(.40, -.88, .22), lame=(.9, .4, 0), g=-5, d=4, coude_g=(1, 0, -.4), coude_d=(-1, -.4, .2)), **CAPE(-2, 6, 8, 8, -10)}
K["colere_plie"] = {"_y": -10, "bassin": (8, 0, 0), "torse": (28, 0, 0), "tete": (14, 0, 0), **jambes((-32, 46), (-32, 46), 10), "pioche": dict(buste=0, c=(0, 56, 24), axe=(0, -1, .05), lame=(1, 0, 0), g=-6, d=3.5, coude_g=(1, .1, -.1), coude_d=(-1, .1, -.1)), **CAPE(6, 2, 0, 0)}
K["colere"] = {"_y": -2, "bassin": (-6, 0, 0), "torse": (-20, 0, 0), "tete": (-16, 0, 0), **jambes((-4, 14), (-4, 14), 13), "_main_d": (-40, 78, 8), "_coude_d": (-.6, -1, -.2), "_dos_d": (-1, .2, -.4), "poing_d": .2, "pioche": dict(buste=0, c=(34, 54, 8), axe=(.44, -.86, .24), lame=(.9, .44, 0), g=-5, coude_g=(1, -.3, -.3)), **CAPE(30, 26, 20, 16)}
GENOU = {"_d": (-.34, 0, 1), "_g": (.34, 0, 1)}
GESTES = {
 "arrive": [(0, "eveil"), (56, "eveil"), (66, "eveil2"), (76, "eveil2"), (96, "plante"), (108, "plante"), (122, "fend_arme"), (131, "fend_haut"), (136, "fend_haut"), (142, "fend_sol", "e"), (150, "fend_sol"), (166, "garde")],
 "fauche": [(0, "garde"), (12, "fauche_arme"), (20, "fauche_arme"), (25, "fauche_milieu", "e"), (30, "fauche_fin", "f"), (38, "fauche_fin"), (52, "garde")],
 "revers": [(0, "fauche_fin"), (7, "fauche_fin"), (12, "revers_milieu", "e"), (17, "revers_fin", "f"), (26, "revers_fin"), (40, "garde")],
 "fend": [(0, "garde"), (12, "fend_arme"), (21, "fend_haut"), (26, "fend_haut"), (29, "fend_vole", "e"), (32, "fend_sol", "l"), (52, "fend_sol"), (68, "garde")],
 "faille": [(0, "garde"), (15, "faille_leve"), (23, "faille_leve"), (27, "faille_sol", "e"), (62, "faille_sol"), (78, "garde")],
 "parade": [(0, "garde"), (7, "parade", "f"), (54, "parade"), (64, "garde")],
 "riposte": [(0, "parade"), (4, "fauche_arme"), (9, "fauche_milieu", "e"), (14, "riposte", "f"), (26, "riposte"), (40, "garde")],
 "estoc": [(0, "garde"), (13, "estoc_arme"), (21, "estoc_arme"), (25, "estoc", "e"), (40, "estoc"), (56, "garde")],
 "foudre": [(0, "garde"), (15, "foudre_appel"), (34, "foudre_leve"), (42, "foudre_leve"), (47, "foudre_jette", "e"), (72, "foudre_jette"), (88, "garde")],
 "colere": [(0, "garde"), (8, "blesse", "f"), (18, "blesse"), (32, "colere_plie"), (46, "colere_plie"), (54, "colere", "f"), (82, "colere"), (98, "garde")],
 "sonne": [(0, "garde"), (8, "sonne", "e"), (64, "sonne"), (80, "garde")],
 "mort": [(0, "garde"), (12, "blesse", "f"), (26, "blesse"), (40, "genoux", "e"), (66, "genoux"), (82, "eteint"), (90, "eteint")],
 "debout": [(0, "debout")], "garde": [(0, "garde")]}
CYCLE, PAS_ = 28, 13.
def marche(i, vite=False):
    """Une image de son pas : l'epee haute, le manteau qui suit."""
    w = i/CYCLE; b = K["garde"]; p = {k: v for k, v in b.items()}; a = 2*np.pi*w; pas = PAS_*(1.35 if vite else 1)
    for l, s, dw in (("_d", -1, 0.), ("_g", 1, .5)):
        f = (w+dw) % 1
        if f < .58: z, y, t = pas*(1-2*f/.58), 0., 0.
        else: u = (f-.58)/.42; u_ = u*u*(3-2*u); z, y, t = pas*(2*u_-1), (7.5 if vite else 5.5)*np.sin(np.pi*u), 30*np.sin(np.pi*min(1, u*1.5))*(1-u)-16*u*u*(1-u)*4
        p["_pied"+l] = (s*9.6, YP+y+(.10*t if t > 0 else 0), z-1., s*5., t)
    c, si = np.cos(a), np.sin(a); p["_y"] = (-5 if vite else -3.4)+1.4*np.cos(2*a-.9); p["_o"] = (-c*1.1, 0, 0); add = lambda k, d: p.__setitem__(k, tuple(np.asarray(p.get(k, (0, 0, 0)), float)+d))
    p["bassin"] = (4 if vite else 2, -6-c*6, c*2); p["torse"] = (10+(8 if vite else 0)+1.2*np.cos(2*a), -8+c*9, -c*3); p["tete"] = (-4-(8 if vite else 0), 14-c*4, c*1.5); k_ = 2.2 if vite else 1
    for n, v in CAPE(8*k_, 6*k_, 5*k_, 4*k_, 3*si).items(): p[n] = tuple(np.array(v)+(1.6*np.sin(2*a+.5), 0, 0))
    q = dict(p["pioche"]); q["c"] = tuple(V3(*q["c"])+(0, .9*np.cos(2*a), -c*1.)); p["pioche"] = q; return p
def films(C, T, L, W=300, H=300, n=8, az=-32, el=8, ht=150, chemin="/tmp/roi/film.png", cible=(0, 56, 10)):
    S = Image.new("RGB", (W*n, H*((len(L)+n-1)//n)))
    for i, (g, t) in enumerate(L): C.M = place(T[g][t]); im = image([(C, (0, 0, 0))], W, H, az, el, cible, ht=ht); ImageDraw.Draw(im).text((4, 2), f"{g} {t}", (0, 0, 0)); S.paste(im, (W*(i % n), H*(i//n)))
    S.save(chemin)
if __name__ == "__main__" and "--poses" in sys.argv:
    C = pret(1024, False); noms = [n for n in sys.argv[2:]] or list(K); KP = {k: appuis(C, K[k], k in LIBRES) for k in noms}; print({k: v["_loin"] for k, v in KP.items() if "_loin" in v}); S = Image.new("RGB", (300*8, 300*((len(noms)+7)//8)))
    for i, k in enumerate(noms): C.M = place(etat(descend(KP[k]))); im = image([(C, (0, 0, 0))], 300, 300, -32, 8, (0, 56, 10), ht=150); ImageDraw.Draw(im).text((4, 2), k, (0, 0, 0)); S.paste(im, (300*(i % 8), 300*(i//8)))
    S.save("/tmp/roi/poses.png")
if __name__ == "__main__" and "--film" in sys.argv:
    C = pret(1024, False); T = calcule(C); print({k: round(min(bas_(C, place(e)) for e in T[k]), 1) for k in T}); print({k: v["_loin"] for k, v in KP.items() if "_loin" in v}); films(C, T, [(a.split(":")[0], int(a.split(":")[1])) for a in sys.argv[sys.argv.index("--film")+1:]], **(dict(W=560, H=520, n=4, az=-40) if "GROS" in os.environ else {}))
# ------------------------------------------------------------------ l'ecriture
def ecrire():
    C = pret(); T = calcule(C); ecrit(C, "roi"); image_(C, "roi"); print({k: v["_loin"] for k, v in KP.items() if "_loin" in v})
    for nom, X, at in (("faille_roi", faille(), 256), ("gravats_roi", gravats(), 256)): X.ombre_(.30); X.range_(at); ecrit(X, nom); image_(X, nom)
    exec(compile("def _bin(T, OSN):\n"+_c("    o = bytearray(", "    # ce que le serveur").replace("minier_gestes", "roi_gestes"), "gestes", "exec"), globals()); _bin(T, OSN)
    def pt(M, os_, P): R, t = M[os_]; return [round(float(v), 2) for v in (R@V3(*P)+t)*ECH]
    q = O_["pioche"]; POINTS = {"garde": ("pioche", q+(0, 15, 0)), "milieu": ("pioche", q+(0, 50, 0)), "pointe": ("pioche", q+(0, 84, 0)), "main_d": ("main_d", P_(-1, 38, 1)), "couronne": ("couronne", (0, 98, 0))}; LAME = ("garde", "milieu", "pointe")
    J = {g: {n: [pt(place(e), *POINTS[n]) for e in T[g]] for n in N} for g, N in {"fauche": LAME, "revers": LAME, "fend": LAME, "riposte": LAME, "estoc": LAME, "faille": ("pointe", "garde"), "parade": ("milieu",), "foudre": ("main_d", "pointe", "couronne"), "colere": ("main_d", "couronne"), "arrive": LAME}.items()}
    json.dump(J, open(AS+"maillages/roi.json" if 0 else AS+"maillages/roi_chemins.json", "w"), separators=(",", ":")); P = T["arrive"][0]; M = place(P); R, t = M["pioche"]; print("l'epee plantee : prise", (R@q+t).round(2), "axe", R[:, 1].round(3), "lame", R[:, 0].round(3))
    print({g: [(t, J[g]["pointe"][t], J[g]["garde"][t]) for t in L] for g, L in (("fauche", (21, 24, 27, 30)), ("revers", (8, 11, 14, 17)), ("fend", (28, 32, 40)), ("riposte", (5, 9, 14)), ("estoc", (22, 25, 30)), ("faille", (27,)), ("arrive", (142,)))})
if __name__ == "__main__" and len(sys.argv) == 1: paves_objets(); ecrire()
