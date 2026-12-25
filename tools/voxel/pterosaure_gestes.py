"""Les gestes ajoutes au pterosaure fourni, pour ses grandes attaques (PteroWild) : les deux lames, le grand battement, le cri, les serres en avant, la proie emportee.

Usage : python3 tools/voxel/pterosaure_gestes.py (depuis la racine). Le modele et ses propres animations ne changent pas ; les flammes et les effets caches viennent de son vol sur place.
Degres ; aile : (avance de l'os, vers l'avant si Y est positif, levee si Z est positif) pour la droite, la gauche en miroir ; cuisse vers l'avant si X est positif, tete levee si X est positif.
"""
import json, math
F = "src/main/resources/assets/onepiecemod/zoan/pterosaur.json"; d = json.load(open(F)); OS = [b["n"] for b in d["bones"]]; REPOS = {"r": 0, "p": 0, "s": 1}; sin, cos, pi = math.sin, math.cos, math.pi
lisse = lambda a, b, x: (lambda t: t*t*(3-2*t))(min(1, max(0, (x-a)/(b-a)))); coup = lambda q: q*q*(1.9-.9*q)
def cles(K, t):
    """entre deux cles, en douceur ; une cle (t, v, 1) arrive en claquant"""
    if t <= K[0][0]: return K[0][1]
    for a, b in zip(K, K[1:]):
        if t <= b[0]: u = (t-a[0])/(b[0]-a[0]); u = coup(u) if len(b) > 2 else u*u*(3-2*u); return a[1]+(b[1]-a[1])*u
    return K[-1][1]
def lu(a, i, c, t):
    v = a["ch"].get(str(i), {}).get(c)
    if v is None: return None
    t = t % a["len"] if a["loop"] else min(t, a["len"]); K = [v[j:j+4] for j in range(0, len(v), 4)]
    if t <= K[0][0]: return K[0][1:]
    for p, q in zip(K, K[1:]):
        if t <= q[0]: u = (t-p[0])/(q[0]-p[0]); return [p[j]*(1-u)+q[j]*u for j in (1, 2, 3)]
    return K[-1][1:]
def geste(nom, L, boucle, fps, pose):
    base = d["anims"]["hover"]; n = round(L*fps); ch = {}
    for k in range(n+1):
        t = k*L/n; P = pose(t)
        for i, o in enumerate(OS):
            for c in "rps":
                v = lu(base, i, c, t if boucle else t); w = P.get(o, {}).get(c)
                if v is None and w is None: continue
                ch.setdefault(str(i), {}).setdefault(c, []).extend([round(t, 4), *(round(float(x)+0., 2) for x in (v if w is None else w))])
    d["anims"][nom] = {"len": L, "loop": boucle, "n": 0, "ch": ch}
def ailes(droite, gauche=None):
    """(x, y, z) de la premiere articulation, puis le pli des trois autres"""
    out = {}
    for c, s, a in (("right", 1, droite), ("left", -1, gauche or droite)): out[f"aile_1_{c}"] = {"r": (a[0], a[1]*s, a[2]*s)}; [out.__setitem__(f"aile_{j}_{c}", {"r": (0, .3*a[1]*s*(j == 3), a[1+j]*s)}) for j in (2, 3, 4)]
    return out
def pattes(cuisse, tibia, pied, orteils): return {f"{o}_{c}": {"r": (v, 0, 0)} for c in ("right", "left") for o, v in (("cuisse", cuisse), ("tibia", tibia), ("pied", pied), ("orteils", orteils))}
def corps(x, y, z=0., tour=0.): return {"corps": {"r": (x, tour, z), "p": (0, y, 0)}}
def cou(a, b, c, bec): return {"cou_1": {"r": (a, 0, 0)}, "cou_2": {"r": (b, 0, 0)}, "tete": {"r": (c, 0, 0)}, "machoire": {"r": (bec, 0, 0)}}
def lames(t):
    """l'aile droite s'abat a 0,30 s, la gauche a 0,40 s"""
    def aile(a): return cles([(0, 8), (a-.13, 52), (a, -30, 1), (a+.16, -24), (1., 8)], t), cles([(0, -3), (a-.13, -26), (a, 40, 1), (a+.16, 30), (1., -3)], t)
    (zd, yd), (zg, yg) = aile(.30), aile(.40); av = lisse(.2, .32, t)*(1-lisse(.55, .95, t)); r = cles([(0, 0), (.20, 9), (.31, -13, 1), (.42, 12, 1), (.95, 0)], t); A = lambda z, y: (40, y, z, .22*z, .3*z-10, .3*z-8)
    return {**corps(5-15*av, 7+3*av, r), **cou(-2-8*av, -2-4*av, 11+18*av, 4-22*av), **ailes(A(zd, yd), A(zg, yg)), **pattes(10-26*av, -12, -22, -16)}
def abat(t):
    """les deux ailes se levent, puis s'abattent ensemble a 0,48 s"""
    z = cles([(0, 8), (.36, 58), (.48, -34, 1), (.66, -26), (1.2, 8)], t); y = cles([(0, -3), (.36, -26), (.48, 38, 1), (.66, 26), (1.2, -3)], t); b = cles([(0, 3), (.36, 20), (.49, -17, 1), (.7, -12), (1.2, 3)], t); g = cles([(0, 3), (.3, -20), (.7, -24), (1., 3)], t)
    return {**corps(b, cles([(0, 7), (.36, 5), (.5, 15), (.8, 11), (1.2, 7)], t)), **cou(-2+.4*b, -2+.3*b, 11-.4*b, g), **ailes((42, y, z, .24*z, .3*z-8, .3*z-6)), **pattes(10-.8*b, -10, -20, -14)}
def crie(t):
    """le cou tendu, le bec grand ouvert, les ailes deployees qui tremblent (0,2 a 0,85 s)"""
    e = lisse(.08, .24, t)*(1-lisse(.82, 1.08, t)); tr = e*sin(74*t); return {**corps(4-14*e, 7+4*e+.3*tr), **cou(-2-16*e, -3-8*e+.8*tr, 11+22*e+tr, 3-31*e), **ailes((40, -3+18*e, 8+22*e+1.6*tr, 7*e, -16+16*e, -14+14*e)), **pattes(10-24*e, -12-6*e, -22, -16-10*e)}
def fond(t):
    """il fond sur sa proie, les pattes lancees en avant, serres ouvertes"""
    w = 2*pi*t/.8; z = 26+22*sin(w); return {**corps(14+3*sin(w+.6), 8-2*sin(w)), **cou(-10, -8, -6, -12), **ailes((44, -16, z, .3*z-4, .3*z-12, .3*z-10)), **pattes(66+3*sin(w+1), -40, 12, 30)}
def porte(t):
    """il monte a grands battements, sa proie dans les serres"""
    w = 2*pi*t/(1.6/3); z = 8+36*sin(w); return {**corps(6+4*sin(w+.8), 9-3*sin(w)), **cou(-4, -4, 14, 1+4*sin(w)), **ailes((44, -2+6*cos(w), z, 6+12*sin(w-.8), -6+13*sin(w-1.4), -6+13*sin(w-1.9))), **pattes(2+4*sin(w+2), -6, -8, -44)}
for g in (("lames", 1., False, 40, lames), ("abat", 1.2, False, 40, abat), ("crie", 1.1, False, 30, crie), ("fond", 1.6, True, 15, fond), ("porte", 1.6, True, 30, porte)): geste(*g)
json.dump(d, open(F, "w"), separators=(",", ":")); print({k: (a["len"], len(a["ch"])) for k, a in d["anims"].items()})
