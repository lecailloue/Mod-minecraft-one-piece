"""Les gestes du vieil arbre (ancetre.py). Le moteur est celui du colosse de la mine (minier_gestes.py) ; le baton est dans sa main droite.
Usage : python3 tools/vege/ancetre_gestes.py [--poses | --film geste:tick ...] ; sans rien : maillages/ancetre_gestes.bin, ancetre_chemins.json, et les modeles."""
import json, struct, sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from ancetre import *
from scipy.spatial.transform import Rotation as Ro
_g = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "minier_gestes.py"), encoding="utf-8").read(); _c = lambda a, b: _g[_g.index(a):_g.index(b)]
CENTRE_ = tuple(n for n in OSC if n not in ("pioche", "lanterne_b") and n[:-2] not in ("bras", "avant", "main", "doigts", "bouts", "pouce", "cuisse", "tibia", "pied"))
_moteur = (_c("ECH = .074", "# ------------------------------------------------------------------ les poses")+_c("def bas_(C, M", 'if __name__ == "__main__" and "--debout"')+_c("def jambes(", "K = {}")+_c("MAINS = lambda p", "def calcule(C)")+_c("def calcule(C)", "def film(C")).replace('("bassin", "torse", "tete", "pagne", "yeux", "coeur")', "CENTRE_").replace('if pi and pi.get("g") is not None', 'if pi and pi.get("d") is not None').replace('gl = float(pi["g"])', 'gl = float(pi["d"])').replace('P, t = M["main_g"]; A["pioche"]', 'P, t = M["main_d"]; A["pioche"]').replace("(-11, 11) for y in (-10, -2) for z in (-14, 19)", "(-15, 15) for y in (-10, -2) for z in (-15, 17)").replace('if o != "pioche"', 'if o[:4] not in ("pioc", "cape", "lant")')
_moteur = _moteur.replace("C.M = resoudre(dict(DEBOUT))[1]; C.ombre_", "C.M = place(etat(dict(DEBOUT))); C.ombre_"); exec(compile(_moteur, "moteur des gestes", "exec")); ECH = .078; PRISE = {-1: O_["pioche"], 1: O_["pioche"]*V3(-1, 1, 1)}
LIBRES = ["sonne", "genoux", "eteint"]; AUTRE = lambda x=8, z=6: {"bras_g": (-8, 0, x), "avant_g": (-24, 0, z), "poing_g": .35}
CAPE = lambda a=0, b=0, z=0: {"cape_a": (a, 0, z*.5), "cape_b": (b, 0, z)}
DEBOUT = {"torse": (1, 0, 0), "pioche": dict(buste=0, c=(-45, 56, 10), axe=(.05, 1, 0), lame=(1, 0, 0), d=0, coude_d=(-1, -.5, -.4)), **AUTRE(9, 2)}
K = {"debout": DEBOUT}
K["garde"] = {"_y": -5, "bassin": (0, 6, 0), "torse": (10, -10, 0), "tete": (-4, 6, 0), **jambes((-10, 18), (-16, 22), 3), "pioche": dict(c=(2, 50, 24), axe=(.80, .58, .10), lame=(-.5, .7, .4), d=-16, g=12, coude_g=(1, -.6, 0), coude_d=(-1, -.5, -.2)), **CAPE(5, 4)}
# --- le balayage : le baton au bout des bras, a l'horizontale
K["balai_arme"] = {"_y": -8, "bassin": (0, -22, 0), "torse": (8, -46, 2), "tete": (0, 58, 0), **jambes((-4, 24), (-30, 34), 5), "pioche": dict(c=(-22, 58, 20), axe=(-.94, .14, .30), lame=(.1, .2, 1), d=-20, coude_d=(-1, -.3, -.4)), "bras_g": (-40, 0, -6), "avant_g": (-50, 0, 0), "poing_g": .4, **CAPE(4, 4, -14)}
K["balai_milieu"] = {"_y": -10, "bassin": (4, 8, 0), "torse": (16, 12, 0), "tete": (-12, -10, 0), **jambes((-18, 34), (-30, 36), 6), "pioche": dict(c=(-6, 54, 46), axe=(.05, -.12, .99), lame=(1, 0, 0), d=-20, coude_d=(-1, -.2, .1)), "bras_g": (4, 0, 24), "avant_g": (-40, 0, 10), "poing_g": .2, **CAPE(14, 10, 8)}
K["balai_fin"] = {"_y": -9, "bassin": (2, 26, 0), "torse": (10, 52, -3), "tete": (-6, -60, 0), **jambes((-30, 36), (-8, 26), 6), "pioche": dict(c=(20, 58, 32), axe=(.92, .08, -.38), lame=(-.1, 0, -1), d=-20, coude_d=(-.6, -.3, .6)), "bras_g": (26, 0, 30), "avant_g": (-40, 0, 20), "poing_g": .1, **CAPE(12, 10, 20)}
# --- il plante son baton : des racines courent droit devant
K["racine_leve"] = {"_y": 0, "bassin": (-4, 0, 0), "torse": (-8, -6, 0), "tete": (8, 6, 0), **jambes((2, 4), (-6, 8), 3), "pioche": dict(c=(-6, 82, 34), axe=(-.06, 1, .06), lame=(1, 0, 0), d=-12, g=10, coude_d=(-1, -.2, -.1), coude_g=(1, -.3, 0)), **CAPE(10, 8)}
K["racine_plante"] = {"_y": -10, "bassin": (8, 0, 0), "torse": (20, -4, 0), "tete": (-18, 4, 0), **jambes((-28, 42), (-28, 42), 6), "pioche": dict(buste=0, c=(-6, 54, 40), axe=(0, 1, .04), lame=(1, 0, 0), d=-10, g=10, coude_d=(-1, -.3, -.1), coude_g=(1, -.3, 0)), **CAPE(4, 4)}
# --- la tempete de feuilles : le baton tout droit d'un cote, la main ouverte de l'autre
K["tempete"] = {"_y": -2, "bassin": (-2, 0, 0), "torse": (-8, 6, 2), "tete": (-6, -4, 0), **jambes((-6, 10), (-8, 12), 5), "pioche": dict(buste=0, c=(-48, 84, 14), axe=(-.20, .97, .02), lame=(1, .1, 0), d=0, coude_d=(-1, -.5, -.1)), "_main_g": (46, 74, 26), "_coude_g": (1, -.8, -.1), "_dos_g": (.6, .6, -.6), "poing_g": .1, **CAPE(16, 14, 6)}
K["tempete_b"] = {**K["tempete"], "torse": (-10, -10, -2), "pioche": dict(buste=0, c=(-44, 90, 20), axe=(-.12, .98, .08), lame=(1, .1, 0), d=0, coude_d=(-1, -.5, -.1)), "_main_g": (44, 80, 20), **CAPE(18, 14, -6)}
# --- l'appel : le baton leve tres haut, sa lanterne flamboie
K["appel_bas"] = {"_y": -8, "bassin": (6, 0, 0), "torse": (22, -6, 0), "tete": (-10, 6, 0), **jambes((-26, 38), (-26, 38), 5), "pioche": dict(c=(-20, 48, 34), axe=(-.1, .96, .24), lame=(1, 0, 0), d=-6, coude_d=(-1, -.4, -.2)), "bras_g": (-30, 0, 4), "avant_g": (-50, 0, 0), "poing_g": .6, **CAPE(6, 4)}
K["appel_haut"] = {"_y": 1, "bassin": (-4, 0, 0), "torse": (-12, -4, 2), "tete": (-14, 4, 0), **jambes((2, 2), (-4, 6), 4), "pioche": dict(buste=0, c=(-36, 112, 12), axe=(-.10, .99, .02), lame=(1, 0, 0), d=-4, coude_d=(-1, 0, .1)), "_main_g": (44, 46, 30), "_coude_g": (1, -.4, -.3), "_dos_g": (.3, -.6, .7), "poing_g": .1, **CAPE(20, 16)}
# --- les deux paumes vers le ciel : ses propres racines sortent de terre
K["eveil_plie"] = {"_y": -14, "bassin": (10, 0, 0), "torse": (34, 0, 0), "tete": (8, 0, 0), **jambes((-38, 54), (-38, 54), 6), "bras_g": (-44, 0, -14), "avant_g": (-50, 0, -20), "poing_g": .8, "pioche": dict(buste=0, c=(-50, 52, 6), axe=(.04, 1, .06), lame=(1, 0, 0), d=0, coude_d=(-1, -.3, -.4)), **CAPE(2, 2)}
K["eveil_ouvre"] = {"_y": -3, "bassin": (-4, 0, 0), "torse": (-14, 0, 0), "tete": (-14, 0, 0), **jambes((-8, 14), (-8, 14), 6), "_main_g": (48, 64, 24), "_coude_g": (1, -1, -.2), "_dos_g": (.3, -.8, .4), "poing_g": .15, "pioche": dict(buste=0, c=(-54, 70, 12), axe=(-.10, .99, .04), lame=(1, 0, 0), d=0, coude_d=(-1, -.8, -.2)), **CAPE(18, 16)}
# --- il ecrase : le pied, puis le talon du baton
K["pied_leve"] = {"_y": -2, "_leve_g": 18, "_pointe_g": -10, "bassin": (-4, 0, -5), "torse": (-6, 0, 6), "tete": (8, 0, -2), **jambes((-8, 12), (-56, 58), 3), "pioche": dict(buste=0, c=(-50, 62, 12), axe=(-.06, 1, 0), lame=(1, 0, 0), d=0, coude_d=(-1, -.5, -.2)), "bras_g": (-30, 0, 24), "avant_g": (-50, 0, 0), "poing_g": .9, **CAPE(8, 6, -8)}
K["pied_sol"] = {"_y": -10, "bassin": (8, 0, 3), "torse": (22, 0, -4), "tete": (-16, 0, 0), **jambes((-10, 28), (-42, 52), 5), "pioche": dict(buste=0, c=(-50, 56, 14), axe=(0, 1, .03), lame=(1, 0, 0), d=0, coude_d=(-1, -.5, -.2)), "bras_g": (-10, 0, 30), "avant_g": (-30, 0, 0), "poing_g": .9, **CAPE(10, 8, 8)}
K["blesse"] = {"_y": -7, "bassin": (-4, 8, 3), "torse": (-8, 18, 7), "tete": (18, -8, 8), **jambes((4, 18), (-26, 32), 5), "pioche": dict(buste=0, c=(-46, 58, 16), axe=(.10, .99, .10), lame=(1, 0, 0), d=0, coude_d=(-1, -.5, -.2)), "bras_g": (-60, 0, -20), "avant_g": (-60, 0, -30), "poing_g": .3, **CAPE(0, 4, -8)}
K["sonne"] = {"_y": -18, "bassin": (6, 0, -4), "torse": (30, 0, -6), "tete": (22, 0, -6), **jambes((-10, 86), (-72, 78), 5, 50, 0), "pioche": dict(buste=0, c=(-38, 50, 26), axe=(.06, 1, -.04), lame=(1, 0, 0), d=0, coude_d=(-1, -.2, -.2)), "bras_g": (-30, 0, 8), "avant_g": (-40, 0, 0), "poing_g": .3, **CAPE(4, 0)}
K["genoux"] = {"_y": -22, "bassin": (4, 0, 0), "torse": (22, 0, 5), "tete": (26, 0, 6), **jambes((-20, 96), (-24, 100), 5, 50, 50), "pioche": dict(buste=0, c=(-34, 48, 28), axe=(.10, .99, -.06), lame=(1, 0, 0), d=0, coude_d=(-1, -.2, -.2)), "bras_g": (-10, 0, 12), "avant_g": (-26, 0, 0), "poing_g": .2, **CAPE(4, 0)}
K["eteint"] = {**K["genoux"], "_y": -24, "torse": (36, 0, 8), "tete": (38, 0, 10), "bras_g": (-20, 0, 4)}
GENOU = {"_d": (-.30, 0, 1), "_g": (.30, 0, 1)}
GESTES = {
 "arrive": [(0, "eveil_plie"), (24, "eveil_plie"), (50, "garde"), (62, "racine_leve"), (72, "racine_leve"), (77, "racine_plante", "e"), (92, "racine_plante"), (110, "garde")],
 "balai": [(0, "garde"), (14, "balai_arme"), (23, "balai_arme"), (28, "balai_milieu", "e"), (34, "balai_fin", "f"), (42, "balai_fin"), (58, "garde")],
 "racines": [(0, "garde"), (14, "racine_leve"), (22, "racine_leve"), (26, "racine_plante", "e"), (50, "racine_plante"), (66, "garde")],
 "tempete": [(0, "garde"), (18, "tempete"), (44, "tempete_b"), (70, "tempete"), (96, "tempete_b"), (114, "garde")],
 "appel": [(0, "garde"), (14, "appel_bas"), (20, "appel_bas"), (34, "appel_haut", "f"), (70, "appel_haut"), (86, "garde")],
 "ronce": [(0, "garde"), (14, "eveil_plie"), (22, "eveil_plie"), (30, "eveil_ouvre", "f"), (84, "eveil_ouvre"), (100, "garde")],
 "ecrase": [(0, "garde"), (13, "pied_leve"), (18, "pied_leve"), (22, "pied_sol", "e"), (34, "pied_sol"), (48, "garde")],
 "colere": [(0, "garde"), (8, "blesse", "f"), (20, "blesse"), (34, "eveil_plie"), (48, "eveil_plie"), (56, "eveil_ouvre", "f"), (90, "eveil_ouvre"), (106, "garde")],
 "sonne": [(0, "garde"), (8, "sonne", "e"), (66, "sonne"), (84, "garde")],
 "mort": [(0, "garde"), (12, "blesse", "f"), (28, "blesse"), (44, "genoux", "e"), (70, "genoux"), (88, "eteint"), (94, "eteint")],
 "debout": [(0, "debout")], "garde": [(0, "garde")]}
CYCLE, PAS_ = 36, 12.
def marche(i, vite=False):
    """Une image de son pas : lourd, il s'appuie sur son baton."""
    w = i/CYCLE; b = K["garde"]; p = {k: v for k, v in b.items()}; a = 2*np.pi*w; pas = PAS_*(1.25 if vite else 1)
    for l, s, dw in (("_d", -1, 0.), ("_g", 1, .5)):
        f = (w+dw) % 1
        if f < .62: z, y, t = pas*(1-2*f/.62), 0., 0.
        else: u = (f-.62)/.38; u_ = u*u*(3-2*u); z, y, t = pas*(2*u_-1), 8.5*np.sin(np.pi*u), 18*np.sin(np.pi*min(1, u*1.5))*(1-u)-10*u*u*(1-u)*4
        p["_pied"+l] = (s*17.5, YP+y+(.16*t if t > 0 else 0), z, s*3., t)
    c, si = np.cos(a), np.sin(a); p["_y"] = -6+1.7*np.cos(2*a-.9); p["_o"] = (-c*2.2, 0, 0); add = lambda k, d: p.__setitem__(k, tuple(np.asarray(p.get(k, (0, 0, 0)), float)+d))
    add("bassin", (2, -si*3-c*5, c*3.5)); add("torse", (3+1.5*np.cos(2*a), c*10, -c*5)); add("tete", (-3, -c*6, c*2)); add("cape_a", (4+2*np.sin(2*a), 0, -c*3)); add("cape_b", (3+2*np.sin(2*a-.6), 0, -c*4))
    q = dict(p["pioche"]); q["c"] = tuple(V3(*q["c"])+(0, 1.2*np.cos(2*a), -c*1.5)); p["pioche"] = q; return p
def films(C, T, L, W=300, H=300, n=8, az=-32, el=8, ht=160, chemin="/tmp/roi/film.png", cible=(0, 62, 10)):
    S = Image.new("RGB", (W*n, H*((len(L)+n-1)//n)))
    for i, (g, t) in enumerate(L): C.M = place(T[g][t]); im = image([(C, (0, 0, 0))], W, H, az, el, cible, ht=ht); ImageDraw.Draw(im).text((4, 2), f"{g} {t}", (0, 0, 0)); S.paste(im, (W*(i % n), H*(i//n)))
    S.save(chemin)
if __name__ == "__main__" and "--poses" in sys.argv:
    C = pret(1024, False); noms = [n for n in sys.argv[2:]] or list(K); KP = {k: appuis(C, K[k], k in LIBRES) for k in noms}; print({k: v["_loin"] for k, v in KP.items() if "_loin" in v}); S = Image.new("RGB", (300*8, 300*((len(noms)+7)//8)))
    for i, k in enumerate(noms): C.M = place(etat(descend(KP[k]))); im = image([(C, (0, 0, 0))], 300, 300, -28, 8, (0, 64, 10), ht=170); ImageDraw.Draw(im).text((4, 2), k, (0, 0, 0)); S.paste(im, (300*(i % 8), 300*(i//8)))
    S.save("/tmp/roi/poses.png")
if __name__ == "__main__" and "--film" in sys.argv:
    C = pret(1024, False); T = calcule(C); print({k: round(min(bas_(C, place(e)) for e in T[k]), 1) for k in T}); print({k: v["_loin"] for k, v in KP.items() if "_loin" in v}); films(C, T, [(a.split(":")[0], int(a.split(":")[1])) for a in sys.argv[sys.argv.index("--film")+1:]], **(dict(W=560, H=520, n=4, az=-40) if "GROS" in os.environ else {}))
# ------------------------------------------------------------------ l'ecriture
def ecrire():
    C = pret(); T = calcule(C); ecrit(C, "ancetre"); image_(C, "ancetre"); print({k: v["_loin"] for k, v in KP.items() if "_loin" in v})
    for nom, X, at in (("rejeton", rejeton(), 512), ("souche", souche(), 512), ("biche_ecorce", biche(), 512), ("racine", racine(), 256), ("feuille_vol", volee(), 64)): X.res = 1.7; X.ombre_(.50 if at > 256 else .3); X.range_(at); ecrit(X, nom); image_(X, nom)
    exec(compile("def _bin(T, OSN):\n"+_c("    o = bytearray(", "    # ce que le serveur").replace("minier_gestes", "ancetre_gestes"), "gestes", "exec"), globals()); _bin(T, OSN)
    def pt(M, os_, P): R, t = M[os_]; return [round(float(v), 2) for v in (R@V3(*P)+t)*ECH]
    q = O_["pioche"]; POINTS = {"talon": ("pioche", q+(0, -55, 0)), "hampe": ("pioche", q+(0, 10, 0)), "crosse": ("pioche", q+(0, 44, 0)), "lanterne": ("pioche", q+(-1, 38.6, 0)), "main_g": ("main_g", P_(1, 52, 0))}
    J = {g: {n: [pt(place(e), *POINTS[n]) for e in T[g]] for n in N} for g, N in {"balai": ("hampe", "crosse"), "racines": ("talon", "lanterne"), "tempete": ("lanterne", "main_g"), "appel": ("lanterne",), "ronce": ("lanterne", "main_g"), "colere": ("lanterne", "main_g"), "arrive": ("talon", "lanterne")}.items()}
    json.dump(J, open(AS+"maillages/ancetre_chemins.json", "w"), separators=(",", ":")); print({g: [(t, [J[g][n][t] for n in J[g]]) for t in L] for g, L in (("balai", (23, 26, 28, 30, 34)), ("racines", (26,)), ("tempete", (40,)), ("appel", (40,)), ("arrive", (77,)))})
if __name__ == "__main__" and len(sys.argv) == 1: ecrire()
