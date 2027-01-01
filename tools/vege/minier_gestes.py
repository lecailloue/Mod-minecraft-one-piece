"""Les gestes du titan de la mine. On ecrit des poses : ce que font le bassin, le buste, les jambes, et ou est la pioche ; les bras s'en deduisent (cinematique inverse), a chaque instant : les mains ne quittent jamais le manche.
Le resultat est une danse deja calculee, une image par tick : maillages/minier_gestes.bin, lue par client/MinierRenderer ; les chemins de la pioche vont au serveur (minier.json)."""
import json, struct, sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from minier import *
from scipy.spatial.transform import Rotation as Ro
ECH = .074
OSN = list(OSC); O_ = {k: V3(*v[1]) for k, v in OSC.items()}
L1, L2 = np.linalg.norm(O_["avant_g"]-O_["bras_g"]), np.linalg.norm(O_["main_g"]-O_["avant_g"])
J1, J2 = np.linalg.norm(O_["tibia_g"]-O_["cuisse_g"]), np.linalg.norm(O_["pied_g"]-O_["tibia_g"]); YP = O_["pied_g"][1]
PRISE = {1: O_["pioche"], -1: O_["pioche"]*V3(-1, 1, 1)}
FERME = {1: {"doigts": (0, 0, -84), "bouts": (0, 0, -98), "pouce": (34, 0, -46)}, -1: {"doigts": (0, 0, 84), "bouts": (0, 0, 98), "pouce": (34, 0, 46)}}
OUVERTE = {s: {"doigts": (0, 0, -s*12), "bouts": (0, 0, -s*22), "pouce": (-10, 0, s*6)} for s in (1, -1)}
POING = {s: {"doigts": (0, 0, -s*92), "bouts": (0, 0, -s*104), "pouce": (40, 0, -s*40)} for s in (1, -1)}
def repere(a, b):   # une base : a exactement, b au mieux
    a = un(a); b = un(b-a*(a@b)); return np.stack([a, b, np.cross(a, b)], 1)
def resoudre(p):
    """p : une pose ; rend les rotations de chaque os (dans son parent), la montee du bassin, et de combien la pioche glisse dans la main."""
    M, A = {}, {}; mont = float(p.get("_y", 0)); gl = 0.
    def pose(n, Aw=None):
        par, o = OSC[n]; o = V3(*o)
        if par is None: A[n] = rot(*p.get(n, (0, 0, 0))); M[n] = (A[n], o+V3(*p.get("_o", (0, 0, 0)))+(0, mont, 0)-A[n]@o); return
        P, t = M[par]; A[n] = rot(*p.get(n, (0, 0, 0))) if Aw is None else P.T@Aw; M[n] = (P@A[n], P@(o-A[n]@o)+t)
    for n in ("bassin", "torse", "tete", "pagne", "yeux", "coeur"): pose(n)
    for l in ("_d", "_g"):
        T = p.get("_pied"+l)
        if T is None: [pose(n+l) for n in ("cuisse", "tibia", "pied")]; continue
        R0, t0 = M["bassin"]; S = R0@O_["cuisse"+l]+t0; T = V3(*T[:3]); d = T-S; D = np.linalg.norm(d); D2 = min(D, J1+J2-.05); u = d/D; a = (J1*J1-J2*J2+D2*D2)/(2*D2); e = np.sqrt(max(0, J1*J1-a*a)); v = V3(*p.get("_genou"+l, ((-.22 if l == "_d" else .22), 0, 1))); v = un(v-u*(v@u)); G = S+u*a+v*e
        d0, d1 = O_["tibia"+l]-O_["cuisse"+l], O_["pied"+l]-O_["tibia"+l]; z0 = V3(0, 0, 1); Ra = repere(G-S, v)@repere(d0, z0).T; Rt = repere(S+u*D2-G, v)@repere(d1, z0).T; pose("cuisse"+l, Ra); pose("tibia"+l, Rt); pose("pied"+l, p["_tour"+l] if "_tour"+l in p else rot(p["_pied"+l][4] if len(p["_pied"+l]) > 4 else 0, p["_pied"+l][3], 0))
    pi = p.get("pioche"); Rp = None
    if pi:
        h = un(V3(*pi["axe"])); Rp = repere(h, V3(*pi.get("lame", (1, 0, 0)))); Rp = np.stack([Rp[:, 1], Rp[:, 0], np.cross(Rp[:, 1], Rp[:, 0])], 1); c = V3(*pi["c"])   # x : la lame, y : le manche
        if pi.get("buste", 1): Pb, tb = M["torse"]; Rp = Pb@Rp; c = Pb@c+tb
    for s, l in ((1, "_g"), (-1, "_d")):
        k = pi.get("g" if s > 0 else "d") if pi else None; main = p.get("main"+l)
        if k is None:
            if "_main"+l in p:   # le poing va la, le coude suit
                P, t = M["torse"]; S = P@O_["bras"+l]+t; d = V3(*p["_main"+l])-S; D = np.linalg.norm(d); L3 = L2+12.5; D2 = np.clip(D, abs(L1-L3)+.5, L1+L3-.05); u = d/D; a = (L1*L1-L3*L3+D2*D2)/(2*D2); e = np.sqrt(max(0, L1*L1-a*a)); v = V3(*p.get("_coude"+l, (s*1., .1, -.5))); v = un(v-u*(v@u)); E = S+u*a+v*e; D > L1+L3+1.5 and p.setdefault("_loin", []).append((l, round(float(D-L1-L3), 1)))
                d0, d1 = O_["avant"+l]-O_["bras"+l], O_["main"+l]-O_["avant"+l]; z0 = V3(0, 0, 1); n0 = P@z0; Rb = repere(E-S, n0)@repere(d0, z0).T; Rf = repere(S+u*D2-E, V3(*p.get("_dos"+l, (0, .3, 1))))@repere(d1, z0).T; pose("bras"+l, Rb); pose("avant"+l, Rf); pose("main"+l)
            else:
                for n in ("bras", "avant", "main"): pose(n+l)
            f = POING[s] if p.get("poing"+l, 1) >= 1 else {q: tuple(np.array(OUVERTE[s][q])+(np.array(POING[s][q])-np.array(OUVERTE[s][q]))*p.get("poing"+l, 1)) for q in POING[s]}
        else:
            G = c+Rp@V3(0, k, 0); ax = Rp[:, 1]; P, t = M["torse"]; S = P@O_["bras"+l]+t; b0 = un(O_["main"+l]-O_["avant"+l]); z0 = V3(0, 0, 1); pole = un(P@V3(*pi.get("coude"+l, (s*1., -.55, -.45)))); fd = un(G-S); sg = pi.get("sens"+l)
            def main_(sg, fd): u = fd-ax*(fd@ax); u = un(u) if np.linalg.norm(u) > .05 else un(np.cross(ax, V3(1, 0, 0))); return repere(ax*sg, u)@repere(z0, b0-z0*(b0@z0)).T
            def coude(Rh):
                W = G-Rh@(PRISE[s]-O_["main"+l]); d = W-S; D = np.linalg.norm(d); D2 = np.clip(D, abs(L1-L2)+.5, L1+L2-.05); u = d/D; a = (L1*L1-L2*L2+D2*D2)/(2*D2); e = np.sqrt(max(0, L1*L1-a*a)); v = pole-u*(pole@u); v = un(v) if np.linalg.norm(v) > 1e-3 else un(np.cross(u, V3(0, 0, 1))); return S+u*a+v*e, S+u*D2, D-D2
            best = None
            for sg_ in ((sg,) if sg else (1, -1)):
                f_ = fd
                for _ in range(8): Rh = main_(sg_, f_); E, W, ex = coude(Rh); f_ = un(W-E)
                Rf = repere(f_, Rh[:, 2])@repere(b0, z0).T; an = np.linalg.norm(Ro.from_matrix((P.T@Rf)).as_rotvec()); best = (an, Rh, E, W, Rf, ex) if best is None or an < best[0] else best
            _, Rh, E, W, Rf, ex = best; ex > 1.2 and p.setdefault("_loin", []).append((l, round(float(ex), 1))); d0 = un(O_["avant"+l]-O_["bras"+l]); d1 = P.T@un(E-S); v = np.cross(d0, d1); sn = np.linalg.norm(v); Rb = P@Ro.from_rotvec(v/max(sn, 1e-9)*np.arctan2(sn, d0@d1)).as_matrix()
            pose("bras"+l, Rb); pose("avant"+l, Rf); pose("main"+l, Rh); f = FERME[s]
        for q in ("doigts", "bouts", "pouce"): p = {**p, q+l: p.get(q+l, f[q])} if q+l not in p or True else p; pose(q+l)
    if pi and pi.get("g") is not None: gl = float(pi["g"]); pose("pioche", Rp)
    elif pi: pose("pioche"); P, t = M["main_g"]; A["pioche"] = P.T@Rp; M["pioche"] = (Rp, c-Rp@O_["pioche"])
    else: pose("pioche")
    if pi and pi.get("g") is not None: R, t = M["pioche"]; M["pioche"] = (R, t-R@V3(0, gl, 0))
    return A, M, mont, gl
# ------------------------------------------------------------------ les poses
J0 = {}   # debout, comme sur la planche : la pioche plantee a sa gauche
DEBOUT = {"bras_d": (4, 0, 8), "avant_d": (-14, 26, 6), "main_d": (0, 24, 0), "torse": (1, 0, 0), "cuisse_d": (0, 0, 3), "cuisse_g": (0, 0, 3), "pied_g": (0, 0, -3), "pied_d": (0, 0, -3), "pioche": dict(buste=0, c=(34.5, 50.5, 7), axe=(0, 1, 0), lame=(1, 0, 0), g=0., coude_g=(1, -.5, -.6))}
LIBRES = "genoux eteint dort sonne course_a course_b eveil".split()
def bas_(C, M, seuls=None):   # le point le plus bas du corps
    y = 1e9
    for o, P in C.parOs.items():
        if o != "pioche" and (seuls is None or o in seuls): R, t = M[o]; y = min(y, float((P@R[1]+t[1]).min()))
    return y
def appuis(C, p, libre=False):
    """Pose une fois pour toutes ou sont ses pieds (et de combien son bassin descend pour qu'ils touchent)."""
    p = dict(p)
    for _ in range(3):
        M = resoudre({k: v for k, v in p.items() if not k.startswith("_pied")})[1]
        if libre: p["_y"] = p.get("_y", 0)-bas_(C, M); continue
        R0, t0 = M["bassin"]; manque = 0
        for l, s in (("_d", -1), ("_g", 1)):
            R, t = M["pied"+l]; A_ = R@O_["pied"+l]+t; h = p.get("_leve"+l, 0); T = V3(A_[0], YP+h, A_[2]); S = R0@O_["cuisse"+l]+t0; L = J1+J2-.4; q = np.hypot(T[0]-S[0], T[2]-S[2]); manque = max(manque, S[1]-T[1]-np.sqrt(max(0, L*L-q*q))); p["_p"+l] = (*T, p["bassin"][1]*.5 if "bassin" in p else 0., p.get("_pointe"+l, 0))
        if manque > 0: p["_y"] = p.get("_y", 0)-manque
    if libre:
        porte = [o for l in ("_d", "_g") if "_plante"+l not in p for o in ("cuisse"+l, "tibia"+l, "pied"+l)]; p["_y"] = p["_y"]+bas_(C, resoudre(p)[1])-bas_(C, resoudre(p)[1], porte)
        for l in ("_d", "_g"):
            if "_plante"+l in p: p["_pied"+l] = (*p["_plante"+l], 0)
    for l in ("_d", "_g"):   # la main qui s'appuie par terre : le coude plie juste assez
        if "_sol"+l in p:
            lo, hi = -150., 20.; e = p.get("avant"+l, (0, 0, 0))
            for _ in range(12): m = (lo+hi)/2; p["avant"+l] = (m, *e[1:]); y = bas_(C, resoudre({k: v for k, v in p.items() if libre or not k.startswith("_p_")} if libre else {**p, "_pied_d": p["_p_d"], "_pied_g": p["_p_g"]})[1], ("main"+l, "doigts"+l, "bouts"+l)); lo, hi = (m, hi) if y > .2 else (lo, m)
            p["avant"+l] = (lo, *e[1:])
    if libre:
        if p.get("_leger"): return p
        M = resoudre(p)[1]   # ou sont les pieds et les genoux qu'on n'a pas poses : de quoi se relever en gardant ses appuis
        for l in ("_d", "_g"):
            if "_pied"+l in p: continue
            R0, t0 = M["bassin"]; S = R0@O_["cuisse"+l]+t0; R, t = M["pied"+l]; A_ = R@O_["pied"+l]+t; Rc, tc = M["tibia"+l]; G = Rc@O_["tibia"+l]+tc; u = un(A_-S); v = G-S; v = v-u*(v@u); p["_pied"+l] = (*A_, 0., 0.); p["_tour"+l] = R; p["_genou"+l] = tuple(un(v))
        return p
    p["_pied_d"], p["_pied_g"] = p.pop("_p_d"), p.pop("_p_g"); return p
def dessus(a, b, f):   # entre deux poses ecrites
    o = {}
    for k in {*a, *b}:
        if k == "pioche" or k[0] == "_" and k not in ("_y", "_o", "_main_d", "_main_g", "_coude_d", "_coude_g", "_dos_d", "_dos_g") or k[:2] in ("_m", "_c", "_d") and not (k in a and k in b): continue
        z = 1. if k.startswith("poing") else 0. if k == "_y" else (0, 0, 0); o[k] = np.asarray(a.get(k, z), float)*(1-f)+np.asarray(b.get(k, z), float)*f
    pa, pb = a.get("pioche"), b.get("pioche")
    if pa or pb:
        pa, pb = pa or pb, pb or pa; q = {k: v for k, v in (pa if f < .5 else pb).items()}
        for k in ("c", "coude_g", "coude_d"):
            if k in pa or k in pb: d = {"c": (0, 0, 0), "coude_g": (1, -.55, -.45), "coude_d": (-1, -.55, -.45)}[k]; q[k] = tuple(np.asarray(pa.get(k, d), float)*(1-f)+np.asarray(pb.get(k, d), float)*f)
        Ra, Rb = [repere(V3(*x["axe"]), V3(*x.get("lame", (1, 0, 0)))) for x in (pa, pb)]; rv = (Ro.from_matrix(Ra).inv()*Ro.from_matrix(Rb)).as_rotvec(); R = (Ro.from_matrix(Ra)*Ro.from_rotvec(rv*f)).as_matrix(); q["axe"], q["lame"] = tuple(R[:, 0]), tuple(R[:, 1])
        for k in ("g", "d"):
            if pa.get(k) is not None and pb.get(k) is not None: q[k] = pa[k]*(1-f)+pb[k]*f
        o["pioche"] = q
    return o
def vue_pose(C, L, W=400, H=480, az=-28, el=6, ht=150, n=6, chemin="/tmp/a/colp.png", cible=(0, 52, 6)):
    """Une planche de poses deja resolues : L = [(nom, pose)]."""
    S = Image.new("RGB", (W*n, H*((len(L)+n-1)//n)))
    for i, (nom, p) in enumerate(L): p = dict(p); C.M = resoudre(p)[1]; im = image([(C, (0, 0, 0))], W, H, az, el, cible, ht=ht); ImageDraw.Draw(im).text((4, 2), f"{nom} {p.get('_loin', '')}", (0, 0, 0)); S.paste(im, (W*(i % n), H*(i//n)))
    S.save(chemin)
def pret(atlas=1024, ombre=True):
    C = colosse(True, 1.7); C.parOs = {o: np.concatenate([P for (b, P, uv) in [(q[0], np.asarray(q[1], float), 0) for q in C.Q] if b == o]) for o in OSC if any(q[0] == o for q in C.Q)}
    if ombre: C.M = resoudre(dict(DEBOUT))[1]; C.ombre_(.60)
    else:
        for r in C.R: r["fin"] = r["im"]
    C.range_(atlas); return C
if __name__ == "__main__" and "--debout" in sys.argv:
    C = pret(); C.M = resoudre(dict(DEBOUT))[1]; S = Image.new("RGB", (2400, 800)); [S.paste(image([(C, (0, 0, 0))], 600, 800, a, 4., (x, 49, 0), ht=118), (600*i, 0)) for i, (a, x) in enumerate(((0, 4), (-25, 3), (-90, 0), (180, 4)))]; S.save("/tmp/a/col.png"); image([(C, (0, 0, 0))], 900, 900, -18, 4, (0, 82, 0), ht=44).save("/tmp/a/col2.png")
# les jambes : ecartees, en garde, un genou au sol...
def jambes(d=(0, 0), g=(0, 0), ec=3, pd=None, pg=None):   # (cuisse, tibia) de chaque cote ; les pieds restent a plat
    o = {}
    for l, (c, t), s, pp in (("_d", d, -1, pd), ("_g", g, 1, pg)): o["cuisse"+l] = (c, 0, s*ec); o["tibia"+l] = (t, 0, 0); o["pied"+l] = (-(c+t) if pp is None else pp, 0, -s*ec)
    return o
K = {}
K["garde"] = {"_y": -3, "torse": (12, 14, 0), "tete": (-6, -12, 0), **jambes((-16, 20), (-22, 30), 5), "pioche": dict(c=(6, 54, 27), axe=(.72, .62, -.10), lame=(.5, -.6, .6), g=-16, d=14)}
# --- le fauchage : il arme loin derriere sa droite, et balaie tout devant lui
K["fauche_arme"] = {"_y": -6, "bassin": (0, -24, 0), "torse": (10, -46, 4), "tete": (-4, 56, 0), **jambes((-8, 26), (-34, 42), 7), "pioche": dict(c=(-8, 58, 25), axe=(-.98, .10, -.16), lame=(.1, -.2, 1), g=-14, d=14)}
K["fauche_tend"] = {"_y": -8, "bassin": (2, -30, 0), "torse": (12, -56, 6), "tete": (-4, 66, 0), **jambes((-4, 26), (-40, 48), 8), "pioche": dict(c=(-10, 60, 24), axe=(-.96, .22, -.20), lame=(.1, -.2, 1), g=-14, d=14)}
K["fauche_milieu"] = {"_y": -10, "bassin": (4, 4, 0), "torse": (22, 6, 0), "tete": (-18, -6, 0), **jambes((-26, 42), (-30, 44), 9), "pioche": dict(c=(0, 54, 31), axe=(.05, -.36, .93), lame=(1, 0, 0), g=-16, d=10)}
K["fauche_fin"] = {"_y": -9, "bassin": (2, 30, 0), "torse": (14, 52, -4), "tete": (-10, -52, 0), **jambes((-38, 48), (-4, 28), 8), "pioche": dict(c=(9, 57, 25), axe=(.97, .02, .10), lame=(-.1, -.2, -1), g=-16, d=8)}
# --- le coup de pioche : a deux mains, de tout la-haut
K["abat_arme"] = {"_y": -2, "torse": (-10, -10, 0), "tete": (8, 8, 0), **jambes((-4, 14), (-20, 22), 7), "pioche": dict(c=(4, 76, 22), axe=(-.55, .78, -.30), lame=(.5, .2, .84), g=-16, d=12)}
K["abat_haut"] = {"_y": 1, "bassin": (-6, 0, 0), "torse": (-20, 0, 0), "tete": (16, 0, 0), **jambes((8, 4), (-14, 14), 10), "pioche": dict(c=(0, 106, 4), axe=(-.18, .42, -.89), lame=(0, .9, .42), g=-18, d=10, coude_g=(1, .1, .2), coude_d=(-1, .1, .2))}
K["abat_vole"] = {"_y": 0, "bassin": (4, 0, 0), "torse": (4, 0, 0), "tete": (-4, 0, 0), **jambes((4, 10), (-30, 26), 9), "pioche": dict(c=(0, 92, 29), axe=(0, .62, .78), lame=(0, -.78, .62), g=-18, d=10, coude_g=(1, -.2, 0), coude_d=(-1, -.2, 0))}
K["abat_sol"] = {"_y": -14, "bassin": (18, 0, 0), "torse": (36, 4, 0), "tete": (-34, -4, 0), **jambes((6, 40), (-66, 60), 8), "pioche": dict(buste=0, c=(0, 17, 44), axe=(0, -.10, .995), lame=(0, -.995, -.10), g=-18, d=8)}
K["abat_coince"] = {"_y": -13, "bassin": (14, 0, 2), "torse": (32, 8, 4), "tete": (-24, -10, 0), **jambes((4, 42), (-62, 58), 8), "pioche": dict(buste=0, c=(0, 18.5, 44), axe=(0, -.05, .999), lame=(0, -.999, -.05), g=-18, d=8)}
K["abat_tire"] = {"_y": -14, "bassin": (4, 0, -2), "torse": (18, -6, -4), "tete": (-10, 4, 0), **jambes((-6, 46), (-58, 56), 9), "pioche": dict(buste=0, c=(0, 21, 43), axe=(.02, .06, .998), lame=(0, -.998, .06), g=-18, d=8)}
# --- il seme des filons : il plante le pommeau
K["filon_leve"] = {"_y": 0, "bassin": (-4, 0, 0), "torse": (-10, 0, 0), "tete": (12, 0, 0), **jambes((4, 6), (-10, 12), 8), "pioche": dict(c=(0, 78, 27), axe=(.06, 1, 0), lame=(1, 0, 0), g=6, d=-10)}
K["filon_plante"] = {"_y": -9, "bassin": (8, 0, 0), "torse": (22, 0, 0), "tete": (-24, 0, 0), **jambes((-30, 44), (-30, 44), 11), "pioche": dict(c=(0, 52, 29), axe=(.04, 1, .06), lame=(1, 0, 0), g=5, d=-8)}
# --- il arrache un rocher du sol (main droite) et le lance
K["roc_baisse"] = {"_y": -19, "bassin": (20, -8, 0), "torse": (40, -12, -6), "tete": (-36, 16, 0), **jambes((-64, 92), (-54, 74), 12), "_main_d": (-23, 9, 33), "poing_d": .25, "pioche": dict(buste=0, c=(38, 46, 12), axe=(.10, .99, -.04), lame=(1, -.10, 0), g=-2)}
K["roc_leve"] = {"_y": -2, "bassin": (-6, -8, 0), "torse": (-12, -20, 4), "tete": (4, 26, 0), **jambes((6, 10), (-22, 20), 8), "_main_d": (-20, 113, 6), "_coude_d": (-1, -.2, .2), "_dos_d": (0, -.2, 1), "poing_d": .35, "pioche": dict(buste=0, c=(37, 48, 7), axe=(.05, 1, -.04), lame=(1, 0, 0), g=-2)}
K["roc_lance"] = {"_y": -7, "bassin": (6, 10, 0), "torse": (28, 30, 0), "tete": (-22, -26, 0), **jambes((12, 22), (-46, 42), 8), "_main_d": (-6, 52, 62), "_coude_d": (-1, .3, 0), "_dos_d": (0, 1, .2), "poing_d": 0, "pioche": dict(buste=0, c=(39, 44, 2), axe=(.10, 1, -.16), lame=(1, 0, 0), g=0)}
# --- il laisse sa pioche : la seconde moitie du combat, aux poings
K["lache"] = {"_y": -8, "torse": (26, -6, 4), "tete": (-16, 0, 0), **jambes((-30, 44), (-26, 40), 8), "bras_d": (-20, 0, 10), "avant_d": (-40, 0, 0), "bras_g": (-26, 0, -6), "avant_g": (-26, 0, 0), "poing_g": .1, "poing_d": .6}
K["rugit"] = {"_y": -5, "bassin": (-6, 0, 0), "torse": (-24, 0, 0), "tete": (-14, 0, 0), **jambes((-10, 24), (-10, 24), 13), "bras_d": (-4, 0, -42), "avant_d": (-64, 0, -40), "bras_g": (-4, 0, 42), "avant_g": (-64, 0, 40)}
K["rugit_plie"] = {"_y": -12, "bassin": (10, 0, 0), "torse": (34, 0, 0), "tete": (6, 0, 0), **jambes((-36, 54), (-36, 54), 10), "bras_d": (-50, 0, 26), "avant_d": (-70, 0, 30), "bras_g": (-50, 0, -26), "avant_g": (-70, 0, -30)}
K["debout2"] = {"_y": -7, "bassin": (4, 0, 0), "torse": (24, 0, 0), "tete": (-20, 0, 0), **jambes((-22, 34), (-22, 34), 9), "bras_d": (-12, 0, -2), "avant_d": (-34, 0, 14), "bras_g": (-12, 0, 2), "avant_g": (-34, 0, -14)}
# --- les poings joints
K["marteau_arme"] = {"_y": -1, "torse": (-12, 0, 0), "tete": (8, 0, 0), **jambes((-4, 12), (-16, 18), 9), "bras_d": (-120, 0, 24), "avant_d": (-50, 0, 14), "bras_g": (-120, 0, -24), "avant_g": (-50, 0, -14)}
K["marteau_haut"] = {"_y": 2, "bassin": (-8, 0, 0), "torse": (-24, 0, 0), "tete": (20, 0, 0), **jambes((8, 4), (-16, 16), 10), "bras_d": (-172, 0, 30), "avant_d": (-40, 0, 20), "bras_g": (-172, 0, -30), "avant_g": (-40, 0, -20)}
K["marteau_sol"] = {"_y": -18, "bassin": (20, 0, 0), "torse": (42, 0, 0), "tete": (-40, 0, 0), **jambes((4, 54), (-74, 74), 9), "_main_d": (-7.5, 7.5, 52), "_main_g": (7.5, 7.5, 52), "_coude_d": (-1, .5, -.3), "_coude_g": (1, .5, -.3)}
# --- droite, gauche
K["coup_d_arme"] = {"_y": -6, "bassin": (0, -14, 0), "torse": (12, -44, 0), "tete": (-8, 42, 0), **jambes((4, 26), (-34, 38), 7), "bras_d": (30, 0, -24), "avant_d": (-104, 0, 0), "bras_g": (-50, 0, -4), "avant_g": (-66, 0, 0)}
K["coup_d"] = {"_y": -9, "bassin": (6, 12, 0), "torse": (22, 46, 0), "tete": (-18, -42, 0), **jambes((14, 26), (-52, 48), 7), "_main_d": (3, 33, 60), "_coude_d": (-1, .2, 0), "bras_g": (14, 0, 16), "avant_g": (-90, 0, 0)}
K["coup_g_arme"] = {"_y": -6, "bassin": (0, 14, 0), "torse": (12, 46, 0), "tete": (-8, -44, 0), **jambes((-34, 38), (4, 26), 7), "bras_g": (30, 0, 24), "avant_g": (-104, 0, 0), "bras_d": (-50, 0, 4), "avant_d": (-66, 0, 0)}
K["coup_g"] = {"_y": -9, "bassin": (6, -12, 0), "torse": (22, -46, 0), "tete": (-18, 42, 0), **jambes((-52, 48), (14, 26), 7), "_main_g": (-3, 33, 60), "_coude_g": (1, .2, 0), "bras_d": (14, 0, -16), "avant_d": (-90, 0, 0)}
# --- le rayon de son coeur
K["coeur_ferme"] = {"_y": -9, "bassin": (6, 0, 0), "torse": (30, 0, 0), "tete": (14, 0, 0), **jambes((-30, 44), (-30, 44), 9), "bras_d": (-58, 0, 34), "avant_d": (-84, 0, 34), "bras_g": (-58, 0, -34), "avant_g": (-84, 0, -34)}
K["coeur_ouvre"] = {"_y": -6, "bassin": (-4, 0, 0), "torse": (-10, 0, 0), "tete": (-6, 0, 0), **jambes((-20, 32), (-20, 32), 13), "bras_d": (16, 0, -46), "avant_d": (-54, 0, -26), "bras_g": (16, 0, 46), "avant_g": (-54, 0, 26)}
K["coeur_tir"] = {"_y": -9, "bassin": (0, 0, 0), "torse": (8, 0, 0), "tete": (-14, 0, 0), **jambes((-28, 42), (-28, 42), 14), "bras_d": (24, 0, -50), "avant_d": (-58, 0, -24), "bras_g": (24, 0, 50), "avant_g": (-58, 0, 24)}
# --- la charge : a quatre pattes, comme un gorille
K["charge_pose"] = {"_y": -20, "_o": (0, 0, -8), "bassin": (34, 0, 0), "torse": (32, 0, 0), "tete": (-56, 0, 0), **jambes((-66, 60), (-40, 56), 9), "bras_d": (-92, 0, 2), "avant_d": (-20, 0, 6), "bras_g": (-80, 0, -2), "avant_g": (-20, 0, -6), "_sol_d": 1, "_sol_g": 1}
K["course_a"] = {"_y": -15, "_o": (0, 0, -6), "bassin": (30, 0, 0), "torse": (30, 0, 0), "tete": (-50, 0, 0), **jambes((-92, 50), (-78, 46), 10, 20, 16), "bras_d": (-36, 0, 2), "avant_d": (-24, 0, 4), "bras_g": (-28, 0, -2), "avant_g": (-24, 0, -4)}
K["course_b"] = {"_y": -10, "_o": (0, 0, -6), "bassin": (20, 0, 0), "torse": (26, 0, 0), "tete": (-38, 0, 0), **jambes((6, 40), (16, 36), 9, 20, 20), "bras_d": (-128, 0, 4), "avant_d": (-26, 0, 6), "bras_g": (-120, 0, -4), "avant_g": (-26, 0, -6)}
# --- sonne, puis la fin
K["sonne"] = {"_y": -24, "bassin": (4, 0, 5), "torse": (34, 0, 8), "tete": (22, 0, 8), **jambes((-8, 100), (-80, 84), 8, 64, 0), "_plante_g": (17, YP, 15, 4), "bras_d": (-52, 0, 2), "avant_d": (-20, 0, 6), "poing_d": .9, "_sol_d": 1, "bras_g": (-34, 0, -14), "avant_g": (-96, 0, -20), "poing_g": .6}
K["genoux"] = {"_y": -26, "bassin": (2, 0, 0), "torse": (16, 0, -4), "tete": (26, 0, -6), **jambes((-22, 110), (-26, 114), 8, 64, 64), "bras_d": (-6, 0, -12), "avant_d": (-22, 0, 6), "poing_d": .3, "bras_g": (-10, 0, 14), "avant_g": (-26, 0, -6), "poing_g": .3}
K["eteint"] = {"_y": -29, "bassin": (14, 0, 0), "torse": (46, 0, -5), "tete": (30, 0, -10), **jambes((-40, 124), (-44, 128), 8, 60, 60), "bras_d": (-76, 0, 2), "avant_d": (-20, 0, 6), "poing_d": .2, "_sol_d": 1, "bras_g": (-72, 0, 0), "avant_g": (-20, 0, -4), "poing_g": .2, "_sol_g": 1}
K["dort"] = {"_y": -25, "bassin": (0, 0, 0), "torse": (30, 0, 0), "tete": (30, 0, 0), **jambes((-86, 92), (-16, 104), 7, None, 62), "bras_d": (-44, 0, 10), "avant_d": (-36, 0, 10), "poing_d": .3, "pioche": dict(buste=0, c=(24, 52, 24), axe=(.02, 1, -.06), lame=(1, 0, 0), g=4)}
[K[k].__setitem__("_leger", 1) for k in ("course_a", "course_b")]; K["debout"] = DEBOUT; K["dort"]["_plante_d"] = (-15, YP, 15, -4)
K["eveil"] = {**K["dort"], "torse": (16, 0, 0), "tete": (-14, 0, 0), "bras_d": (-34, 0, 2), "avant_d": (-50, 0, 8), "poing_d": .8}
K["pied_leve"] = {"_y": -3, "_leve_d": 17, "_pointe_d": -14, "bassin": (-6, 0, 5), "torse": (-6, 10, -6), "tete": (10, -8, 2), **jambes((-62, 62), (-14, 18), 6), "pioche": dict(c=(5, 62, 27), axe=(.66, .74, -.10), lame=(.5, -.6, .6), g=-16, d=14)}
K["pied_sol"] = {"_y": -9, "bassin": (10, 0, -3), "torse": (26, -12, 4), "tete": (-20, 10, 0), **jambes((-48, 58), (-10, 32), 8), "pioche": dict(c=(6, 50, 28), axe=(.78, .56, -.10), lame=(.5, -.6, .6), g=-16, d=14)}
K["blesse"] = {"_y": -8, "bassin": (-4, 10, 4), "torse": (8, 26, 8), "tete": (20, -6, 8), **jambes((6, 26), (-36, 42), 8), "bras_d": (-64, 0, 40), "avant_d": (-70, 0, 40), "pioche": dict(buste=0, c=(38, 44, 14), axe=(.16, .98, .10), lame=(1, -.16, 0), g=-4)}
K["lache"]["bras_g"], K["lache"]["poing_g"] = (-20, 0, 12), 0
# ------------------------------------------------------------------ les gestes : (tick, pose, comment on y va). "e" : il s'elance ; "f" : il freine ; "" : doux des deux cotes
GESTES = {
 "arrive": [(0, "dort"), (26, "dort"), (42, "eveil"), (50, "eveil"), (66, "garde"), (76, "filon_leve"), (90, "filon_leve"), (95, "filon_plante", "e"), (108, "filon_plante"), (120, "garde")],
 "fauche": [(0, "garde"), (11, "fauche_arme"), (20, "fauche_tend"), (25, "fauche_milieu", "e"), (30, "fauche_fin", "f"), (39, "fauche_fin"), (52, "garde")],
 "abat": [(0, "garde"), (10, "abat_arme"), (21, "abat_haut"), (26, "abat_haut"), (30, "abat_vole", "e"), (33, "abat_sol", "l"), (37, "abat_coince"), (47, "abat_tire"), (52, "abat_coince"), (62, "abat_tire"), (67, "abat_coince"), (78, "abat_tire"), (94, "garde")],
 "filon": [(0, "garde"), (13, "filon_leve"), (20, "filon_leve"), (24, "filon_plante", "e"), (46, "filon_plante"), (60, "garde")],
 "roc": [(0, "garde"), (14, "roc_baisse"), (24, "roc_baisse"), (38, "roc_leve"), (46, "roc_leve"), (51, "roc_lance", "e"), (58, "roc_lance"), (72, "garde")],
 "pietine": [(0, "garde"), (11, "pied_leve"), (15, "pied_leve"), (18, "pied_sol", "e"), (27, "pied_sol"), (40, "garde")],
 "rage": [(0, "garde"), (8, "blesse", "f"), (16, "blesse"), (26, "lache"), (40, "rugit_plie"), (52, "rugit_plie"), (58, "rugit", "f"), (80, "rugit"), (94, "debout2")],
 "marteau": [(0, "debout2"), (11, "marteau_arme"), (19, "marteau_haut"), (24, "marteau_haut"), (29, "marteau_sol", "e"), (44, "marteau_sol"), (60, "debout2")],
 "poings": [(0, "debout2"), (9, "coup_d_arme"), (14, "coup_d_arme"), (18, "coup_d", "e"), (23, "coup_d"), (31, "coup_g_arme"), (34, "coup_g_arme"), (38, "coup_g", "e"), (44, "coup_g"), (56, "debout2")],
 "coeur": [(0, "debout2"), (14, "coeur_ferme"), (32, "coeur_ferme"), (38, "coeur_ouvre", "f"), (44, "coeur_tir"), (96, "coeur_tir"), (110, "debout2")],
 "charge": [(0, "debout2"), (13, "charge_pose"), (22, "charge_pose")],
 "course": [(0, "course_a"), (7, "course_b", "f"), (14, "course_a", "e")],
 "sonne": [(0, "sonne"), (66, "sonne"), (80, "debout2")],
 "mort": [(0, "debout2"), (12, "blesse2"), (30, "genoux", "e"), (52, "genoux"), (64, "eteint", "e"), (70, "eteint")],
 "dort": [(0, "dort")], "debout": [(0, "debout")], "garde": [(0, "garde")], "debout2": [(0, "debout2")]}
K["blesse2"] = {**{k: v for k, v in K["blesse"].items() if k != "pioche"}, "bras_g": (-10, 0, 30), "avant_g": (-30, 0, 0), "poing_g": .2}
CYCLE, PAS_ = 32, 14.   # la marche : trente-deux images ; un pied recule de deux PAS_ pendant qu'il porte
def marche(i, deux):
    """Une image de sa marche : chaque pied porte six dixiemes du temps, puis passe devant."""
    w = i/CYCLE; b = K["debout2" if deux else "garde"]; p = {k: v for k, v in b.items()}; a = 2*np.pi*w
    for l, s, dw in (("_d", -1, 0.), ("_g", 1, .5)):
        f = (w+dw) % 1
        if f < .6: z, y, t = PAS_*(1-2*f/.6), 0., 0.
        else: u = (f-.6)/.4; u_ = u*u*(3-2*u); z, y, t = PAS_*(2*u_-1), 8.5*np.sin(np.pi*u), 26*np.sin(np.pi*min(1, u*1.5))*(1-u)-16*u*u*(1-u)*4
        p["_pied"+l] = (s*17.0, YP+y+(.12*t if t > 0 else 0), z-1.5, s*3., t)
    c, si = np.cos(a), np.sin(a); p["_y"] = -6.5+1.9*np.cos(2*a-.9); p["_o"] = (-c*1.6, 0, 0); add = lambda k, d: p.__setitem__(k, tuple(np.asarray(p.get(k, (0, 0, 0)), float)+d))
    add("bassin", (3, -si*5-c*6, c*3)); add("torse", (3+1.5*np.cos(2*a), c*13, -c*5)); add("tete", (-3, -c*7, c*2))
    if deux: add("bras_g", (-c*26, 0, 0)); add("avant_g", (-10-abs(c)*8, 0, 0)); add("bras_d", (c*26, 0, 0)); add("avant_d", (-10-abs(c)*8, 0, 0))
    else: q = dict(p["pioche"]); q["c"] = tuple(V3(*q["c"])+(0, 1.2*np.cos(2*a), -c*1.5)); p["pioche"] = q
    return p
MAINS = lambda p: (tuple(sorted(k for k in "gd" if p.get("pioche") and p["pioche"].get(k) is not None)), (p.get("pioche") or {}).get("buste", 1), "_main_d" in p, "_main_g" in p)
ALLURE = {"e": lambda f: f**2.2, "f": lambda f: 1-(1-f)**2.2, "l": lambda f: f, "": lambda f: f*f*(3-2*f)}
def cuit(C, k0, k1, f, e, pose0, pose1):
    """L'etat du corps entre deux poses : (os -> quaternion), (ou est le bassin), la glisse de la pioche."""
    g = ALLURE[e](f); a, b = pose0, pose1
    if k0 == k1: p = dict(a); return etat(p)
    pied = {}
    for l, t0, t1 in (("_d", 0., .62), ("_g", .38, 1.)):   # il fait un pas : un pied, puis l'autre
        if "_pied"+l in a and "_pied"+l in b: A_, B_ = np.array(a["_pied"+l]), np.array(b["_pied"+l]); u = np.clip((f-t0)/(t1-t0), 0, 1) if e != "e" else g; u_ = u*u*(3-2*u); d = np.hypot(*(B_-A_)[[0, 2]]); T = A_*(1-u_)+B_*u_; T[1] += np.sin(np.pi*u)*min(6., d*.45)*(d > 1.5); pied["_pied"+l] = tuple(T); g0 = V3(*a.get("_genou"+l, GENOU[l])); g1 = V3(*b.get("_genou"+l, GENOU[l])); pied["_genou"+l] = tuple(un(g0*(1-u_)+g1*u_)); ta, tb = [x.get("_tour"+l) for x in (a, b)]
        else: continue
        if ta is not None or tb is not None:   # il se releve, ou s'agenouille : le pied roule, et passe au-dessus du sol
            ta, tb = [rot(0, x["_pied"+l][3], 0) if y is None else y for x, y in ((a, ta), (b, tb))]; d_ = (Ro.from_matrix(ta).inv()*Ro.from_matrix(tb)).as_rotvec(); R = Ro.from_matrix(ta)*Ro.from_rotvec(d_*u_); pied["_tour"+l] = R.as_matrix(); coins = np.array([(x, y, z) for x in (-11, 11) for y in (-10, -2) for z in (-14, 19)], float); pied["_pied"+l] = (T[0], max(T[1], -float((coins@pied["_tour"+l][1]).min())-.5), T[2], 0., 0.)
    if MAINS(a) == MAINS(b) and all(("_pied"+l in a) == ("_pied"+l in b) for l in ("_d", "_g")):
        p = dessus(a, b, g); p.update(pied); return etat(descend(p))
    A_, B_ = etat(descend({**a, **pied})), etat(descend({**b, **pied})); q = {}
    for n in OSN: x, y = A_[0][n], B_[0][n]; y = -y if x@y < 0 else y; v = x*(1-g)+y*g; q[n] = v/np.linalg.norm(v)
    if "_pied_d" in pied and "_pied_g" in pied:   # les jambes, elles, se posent pour de bon
        z = (0, 0, 0); o = A_[1]*(1-g)+B_[1]*g; p = descend({"bassin": tuple(np.array(a.get("bassin", z), float)*(1-g)+np.array(b.get("bassin", z), float)*g), "_y": o[1], "_o": (o[0], 0, o[2]), **pied}); J = etat(p); [q.__setitem__(n, J[0][n]) for n in ("bassin", "cuisse_d", "tibia_d", "pied_d", "cuisse_g", "tibia_g", "pied_g")]; return q, J[1], A_[2]*(1-g)+B_[2]*g
    return q, A_[1]*(1-g)+B_[1]*g, A_[2]*(1-g)+B_[2]*g
GENOU = {"_d": (-.22, 0, 1), "_g": (.22, 0, 1)}
def descend(p):   # le bassin s'abaisse si une jambe ne peut pas atteindre son appui
    p = dict(p)
    for _ in range(2):
        R0 = rot(*p.get("bassin", (0, 0, 0))); o = O_["bassin"]+V3(*p.get("_o", (0, 0, 0)))+(0, float(p.get("_y", 0)), 0); m = 0
        for l in ("_d", "_g"):
            if "_pied"+l not in p: continue
            S = R0@(O_["cuisse"+l]-O_["bassin"])+o; T = V3(*p["_pied"+l][:3]); L = J1+J2-.3; q = np.hypot(T[0]-S[0], T[2]-S[2]); m = max(m, S[1]-T[1]-np.sqrt(max(0, L*L-q*q)))
        p["_y"] = p.get("_y", 0)-m
    return p
def etat(p):
    p = dict(p); A, M, m, gl = resoudre(p); q = {n: Ro.from_matrix(A[n]).as_quat() if n in A else np.array((0, 0, 0, 1.)) for n in OSN}; return q, V3(*p.get("_o", (0, 0, 0)))+(0, m, 0), gl
def place(e):   # les matrices, comme le jeu les fera
    q, o, gl = e; M = {}
    for n in OSN:
        par, piv = OSC[n]; R = Ro.from_quat(q[n]).as_matrix(); piv = V3(*piv)
        if par is None: M[n] = (R, piv+o-R@piv)
        else: P, t = M[par]; M[n] = (P@R, P@(piv-R@piv)+t)
        if n == "pioche": R, t = M[n]; M[n] = (R, t-R@V3(0, gl, 0))
    return M
def calcule(C):
    global KP; KP = {k: appuis(C, v, k in LIBRES) for k, v in K.items()}; T = {}
    for g, L in GESTES.items():
        E = []; L = [(*x, "") if len(x) < 3 else x for x in L]
        for t in range(L[-1][0]+1):
            i = max(0, max(j for j in range(len(L)) if L[j][0] <= t)); j = min(i+1, len(L)-1); f = 0 if i == j else (t-L[i][0])/(L[j][0]-L[i][0]); E.append(cuit(C, L[i][1], L[j][1], f, L[j][2], KP[L[i][1]], KP[L[j][1]]) if i != j else etat(KP[L[i][1]]))
        T[g] = E
    for d in (0, 1): T["marche2" if d else "marche"] = [etat(descend(marche(i, d))) for i in range(CYCLE)]
    return T
def film(C, T, L, W=300, H=300, n=8, az=-32, el=8, ht=165, chemin="/tmp/a/film.png", cible=(0, 52, 14)):
    S = Image.new("RGB", (W*n, H*((len(L)+n-1)//n)))
    for i, (g, t) in enumerate(L): C.M = place(T[g][t]); g in ("marteau", "poings", "coeur", "charge", "course", "sonne", "mort", "marche2", "debout2") and C.M.__setitem__("pioche", (np.eye(3), V3(0, -900, 0))); im = image([(C, (0, 0, 0))], W, H, az, el, cible, ht=ht); ImageDraw.Draw(im).text((4, 2), f"{g} {t}", (0, 0, 0)); S.paste(im, (W*(i % n), H*(i//n)))
    S.save(chemin)
if __name__ == "__main__" and "--film" in sys.argv:
    import time; t = time.time(); C = pret(1024, False); T = calcule(C); print({k: (round(min(bas_(C, place(e)) for e in T[k]), 1), round(max(bas_(C, place(e)) for e in T[k]), 1)) for k in T}); print({k: v["_loin"] for k, v in KP.items() if "_loin" in v}, "calcule", round(time.time()-t, 1)); A_ = sys.argv[sys.argv.index("--film")+1:]; L = [(a.split(":")[0], int(a.split(":")[1])) for a in A_]; film(C, T, L, **(dict(W=520, H=480, n=4, az=-60) if "GROS" in os.environ else {}))
# ------------------------------------------------------------------ l'ecriture
def ecrire():
    C = pret(); T = calcule(C); ecrit(C, "minier"); image_(C, "minier")
    for nom, X, at in (("roc_mine", rocher(), 256), ("filon_mine", gerbe(), 512)): X.ombre_(.34); X.range_(at); ecrit(X, nom); image_(X, nom)
    o = bytearray(struct.pack(">2B", len(OSN), len(T))); total = 0
    for g, E in T.items():
        for i in range(1, len(E)):   # un quaternion et son oppose font le meme tour : on garde le plus proche du precedent
            for n in OSN: E[i][0][n] = -E[i][0][n] if E[i][0][n]@E[i-1][0][n] < 0 else E[i][0][n]
        V = [np.concatenate([np.concatenate([e[0][n] for n in OSN]), e[1]/60, [e[2]/60]]) for e in E]; garde = [0]
        while garde[-1] < len(E)-1:   # on ne garde que les instants qu'on ne peut pas deviner entre deux autres
            a = garde[-1]; b = a+1
            while b < len(E)-1 and b-a < 24 and max(np.abs(V[t]-(V[a]+(V[b+1]-V[a])*(t-a)/(b+1-a))).max() for t in range(a+1, b+1)) < .0095: b += 1
            garde.append(b)
        b = g.encode(); o += struct.pack(">B", len(b))+b+struct.pack(">2H", len(E)-1, len(garde)); total += len(garde)
        for t in garde:
            q, c, gl = E[t]; o += struct.pack(">H", t)
            for n in OSN: v = q[n]*(1 if q[n][3] >= 0 else -1); o += struct.pack(">3h", *np.clip(np.rint(v[:3]*32767), -32767, 32767).astype(int))
            o += struct.pack(">4h", *np.rint(np.array((*c, gl))*128).astype(int))
    open(AS+"maillages/minier_gestes.bin", "wb").write(o); print("gestes", len(T), "cles", total, len(o)//1024, "Ko")
    # ce que le serveur doit savoir : ou passent la pioche et les poings, en blocs, devant lui
    def pt(M, os_, P): R, t = M[os_]; return [round(float(v), 2) for v in (R@V3(*P)+t)*ECH]
    q = O_["pioche"]; POINTS = {"manche": ("pioche", q), "fer": ("pioche", q+(6, 34, 0)), "pointe": ("pioche", q+(20, 14, 0)), "main_d": ("main_d", P_(-1, 48, 2)), "main_g": ("main_g", P_(1, 48, 2)), "coeur": ("torse", (0, 60, 14))}
    J = {g: {n: [pt(place(e), *POINTS[n]) for e in T[g]] for n in N} for g, N in {"fauche": ("manche", "fer", "pointe"), "abat": ("fer", "pointe"), "roc": ("main_d",), "poings": ("main_d", "main_g"), "marteau": ("main_d", "main_g"), "coeur": ("coeur",), "filon": ("manche",)}.items()}
    json.dump(J, open(AS+"maillages/minier.json", "w"), separators=(",", ":"))
    M = place(T["rage"][16]); R, t = M["pioche"]; B = R@(q-V3(0, 50, 0))+t; print("la pioche tombe de", B.round(2), "axe", R[:, 1].round(3), "lame", R[:, 0].round(3)); print({k: (J["abat"][k][30], J["abat"][k][33], J["abat"][k][47]) for k in J["abat"]}, J["marteau"]["main_d"][29], J["poings"]["main_d"][18], J["poings"]["main_g"][38], J["roc"]["main_d"][20], J["roc"]["main_d"][50], J["coeur"]["coeur"][60]); print("fauche", [(t, J["fauche"]["fer"][t], J["fauche"]["pointe"][t]) for t in range(18, 31, 2)])
if __name__ == "__main__" and len(sys.argv) == 1: ecrire()
