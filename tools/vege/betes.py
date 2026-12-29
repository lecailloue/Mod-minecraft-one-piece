"""Les oiseaux et les papillons d'Elyshimasi, tailles a facettes comme les statues, en morceaux qui s'animent (client/OiseauRenderer.java).
Usage : python3 tools/vege/betes.py   -> assets/onepiecemod/betes/*.bin ; l'avant est vers +z, l'unite 1/16 de bloc."""
import os, struct, sys; import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from atelier import Bloc, rot, rg, TEX, matiere; from formes import unit, ombre, DOUBLE
A_ = lambda *v: np.array(v, float); BETES = {}
for n, c in {"b_blanc": (244, 243, 238), "b_gris": (150, 158, 170), "b_gris_c": (196, 202, 208), "b_noir": (36, 38, 46), "b_jaune": (240, 178, 40), "b_rouge": (206, 44, 36), "b_marine": (30, 42, 88), "b_marine_c": (52, 72, 134), "b_rouille": (176, 70, 40), "b_creme": (240, 226, 202), "b_orange": (232, 128, 34), "b_bleu": (74, 146, 226), "b_bleu_c": (154, 206, 246), "b_os": (190, 150, 96)}.items(): matiere(n, c, .04, .03)
class Bete:
    def __init__(s, nom): s.nom = nom; s.p = {}; BETES[nom] = s
    def part(s, nom, pivot=(0, 0, 0)): b = Bloc(s.nom+nom); b.var = .06; s.p[nom] = (A_(*pivot), b); return b
def corps_(b, S, mat, n=8):
    """Un corps fusele : S = (z, y, rayon x, rayon y) de la queue au poitrail ; mat(i, j) par rang et par pan."""
    t = np.arange(n)*2*np.pi/n+np.pi/n; P = [[(rx*np.cos(a), y+ry*np.sin(a), z) for a in t] for z, y, rx, ry in S]; b.nappe(P, mat, bas=mat(0, 0) if callable(mat) else mat, haut=mat(len(S)-2, 0) if callable(mat) else mat)
def plume(b, P, mat, ep=.35, dessous=None):
    """Une aile : un contour a plat (x, z) avec sa hauteur, epaisse de ep ; P : quadrilateres (4 points), matiere."""
    for q, m in P:
        q = [A_(*e) for e in q]; n = np.cross(q[1]-q[0], q[2]-q[0]); q = q if n[1] > 0 else q[::-1]; b.face(q, m); b.face([e-(0, ep, 0) for e in q[::-1]], dessous or m, .92)
        for i in range(4): a, c = q[i], q[(i+1) % 4]; b.face([a-(0, ep, 0), c-(0, ep, 0), c, a], m, .9)
def miroir(P): return [([(-x, y, z) for x, y, z in q], m) for q, m in P]
def mouette():
    m = Bete("mouette"); b = m.part("corps"); corps_(b, [(-7.2, 3.6, .7, .5), (-4.6, 3.6, 1.9, 1.5), (-1.4, 3.5, 2.7, 2.3), (1.6, 3.6, 2.7, 2.4), (4.2, 4.3, 1.9, 1.9), (5.4, 5.0, 1.2, 1.3)], "b_blanc")
    plume(b, [(((-1.0, 3.9, -6), (1.0, 3.9, -6), (1.9, 3.9, -10), (-1.9, 3.9, -10)), "b_blanc"), (((-1.9, 3.95, -9.4), (1.9, 3.95, -9.4), (1.7, 3.95, -10.6), (-1.7, 3.95, -10.6)), "b_gris_c")], None)
    b = m.part("tete", (0, 5.2, 4.6)); b.boite((-1.55, 5.0, 3.6), (1.55, 8.2, 7.4), "b_blanc", bis=.75); b.boite((-.55, 6.0, 7.1), (.55, 6.95, 10.2), "b_jaune", bis=.25); b.boite((-.5, 5.75, 9.2), (.5, 6.2, 10.3), "b_jaune"); b.boite((-.56, 5.95, 9.0), (.56, 6.3, 9.7), "b_rouge")
    for x in (-1, 1): b.boite((x*1.5, 6.7, 5.6), (x*1.72, 7.4, 6.4), "b_noir")
    inn = [(((1.6, 5.0, 3.0), (8.0, 5.5, 3.6), (8.0, 5.4, -.4), (1.6, 4.9, -2.2)), "b_gris"), (((1.6, 4.9, -2.2), (8.0, 5.4, -.4), (7.6, 5.3, -1.6), (1.6, 4.8, -3.4)), "b_blanc")]; ext = [(((8.0, 5.5, 3.6), (12.6, 5.5, 2.4), (12.2, 5.4, -1.2), (8.0, 5.4, -.4)), "b_gris"), (((12.6, 5.5, 2.4), (16.8, 5.4, -1.0), (15.6, 5.4, -2.2), (12.2, 5.4, -1.2)), "b_noir"), (((8.0, 5.4, -.4), (12.2, 5.4, -1.2), (11.4, 5.3, -2.2), (7.6, 5.3, -1.6)), "b_blanc")]
    for s_, f in (("g", lambda q: q), ("d", miroir)): x = 1 if s_ == "g" else -1; plume(m.part("aile_"+s_, (x*1.8, 4.9, 1)), f(inn), None, .45, "b_gris_c"); plume(m.part("bout_"+s_, (x*8.0, 5.4, 1.4)), f(ext), None, .35, "b_gris_c")
    b = m.part("replie")
    for x in (-1, 1): b.boite((x*1.7, 3.4, -5.0), (x*3.0, 5.9, 3.0), "b_gris", rot(ax=-6), None, .6); b.boite((x*1.0, 4.3, -10.2), (x*2.3, 5.4, -4.0), "b_noir", rot(ax=-3, ay=x*4), None, .35); b.boite((x*1.3, 4.1, -6.4), (x*2.8, 5.6, -3.6), "b_gris", bis=.3)
    b = m.part("pattes")
    for x in (-1.1, 1.1): b.boite((x-.28, .3, -.3), (x+.28, 2.2, .3), "b_jaune"); b.boite((x-.9, 0, -.4), (x+.9, .35, 1.9), "b_jaune")
def grue():
    m = Bete("grue"); b = m.part("corps"); corps_(b, [(-7.5, 13.6, 1.0, .9), (-4.6, 13.9, 2.7, 2.3), (-.6, 14.0, 3.5, 3.2), (3.4, 14.6, 3.1, 2.9), (6.0, 15.6, 1.7, 1.8)], "b_blanc"); r = rg("queue")
    for i in range(9): x = -2.4+.6*i; L = 5.5-abs(i-4)*.6; b.latte((x*.8, 14.9, -5.6), (x*1.15, 11.6-r.uniform(0, 1.6), -7.2-L), 1.25, .5, (0, 1, -.4), "b_noir", .15)
    for x in (-1, 1): b.boite((x*2.7, 12.6, -5.4), (x*3.9, 16.4, 3.4), "b_blanc", rot(ax=-5), None, .7); [b.boite((x*(2.9+.07*i), 11.9-.2*i, -7.6-1.1*i), (x*(3.7-.07*i), 14.2-.4*i, -3.6-.6*i), "b_noir" if i else "b_gris_c", rot(ax=-9), None, .3) for i in range(3)]
    b = m.part("cou", (0, 15.4, 5.4)); C = [(0, 15.2, 5.2), (0, 17.6, 7.4), (0, 20.4, 7.6), (0, 23.0, 6.6), (0, 25.4, 6.7)]; b.tube(C, (1.7, 1.35, 1.1, 1.0, 1.05), lambda i, j: "b_noir" if i < 3 else "b_noir", 6); b.boite((-1.25, 24.6, 5.4), (1.25, 27.2, 9.2), "b_blanc", bis=.6); b.boite((-.95, 26.8, 5.9), (.95, 27.7, 8.9), "b_rouge", bis=.35); b.boite((-.45, 25.3, 9), (.45, 26.2, 14.4), "b_os", bis=.2); b.boite((-1.28, 24.5, 7.6), (1.28, 25.5, 9.2), "b_noir", bis=.3)
    for x in (-1, 1): b.boite((x*1.2, 26.1, 7.7), (x*1.36, 26.7, 8.3), "b_noir")
    for s_, x in (("g", 1.3), ("d", -1.3)): b = m.part("patte_"+s_, (x, 11.4, -.4)); b.tube([(x, 11.8, -.4), (x, 6.4, -1.0)], (.62, .42), "b_noir", 5); b.boite((x-.55, 5.9, -1.6), (x+.55, 6.9, -.5), "b_noir", bis=.2); b.tube([(x, 6.4, -1.0), (x, .4, -.2)], .4, "b_noir", 5); b.boite((x-.35, 0, -1.2), (x+.35, .4, 2.6), "b_noir"); [b.boite((x+e-.25, 0, .2), (x+e+.25, .35, 2.2), "b_noir", rot(ay=e*24)) for e in (-.8, .8)]
def hirondelle():
    m = Bete("hirondelle"); b = m.part("corps"); corps_(b, [(-3.4, 1.7, .5, .4), (-1.4, 1.6, 1.0, .9), (.8, 1.6, 1.15, 1.05), (2.2, 1.8, .9, .9)], lambda i, j: "b_marine" if j < 4 else "b_creme", 8); b.boite((-.95, 1.2, 1.8), (.95, 3.0, 3.9), "b_marine", bis=.4); b.boite((-.7, 1.05, 2.6), (.7, 1.9, 4.0), "b_rouille", bis=.2); b.boite((-.28, 1.8, 3.8), (.28, 2.2, 4.8), "b_noir")
    for x in (-1, 1): b.latte((x*.3, 1.8, -3), (x*2.0, 1.7, -8.2), .9, .3, (0, 1, 0), "b_marine"); b.boite((x*.9, 2.1, 3.0), (x*1.02, 2.5, 3.4), "b_noir")
    inn = [(((.8, 2.1, 1.9), (4.0, 2.4, 1.6), (3.6, 2.3, -.8), (.8, 2.0, -1.2)), "b_marine_c")]; ext = [(((4.0, 2.4, 1.6), (9.6, 2.3, -3.2), (8.8, 2.3, -3.4), (3.6, 2.3, -.8)), "b_marine")]
    for s_, f in (("g", lambda q: q), ("d", miroir)): x = 1 if s_ == "g" else -1; plume(m.part("aile_"+s_, (x*.8, 2.1, .4)), f(inn), None, .3, "b_marine"); plume(m.part("bout_"+s_, (x*4.0, 2.4, .4)), f(ext), None, .25, "b_marine")
def papillon(nom, fond, clair, bord="b_noir"):
    m = Bete(nom); b = m.part("corps"); b.boite((-.28, .1, -1.9), (.28, .7, 1.4), "b_noir", bis=.15); b.boite((-.34, .1, 1.3), (.34, .8, 2.0), "b_noir", bis=.15); [b.latte((x*.15, .7, 1.8), (x*.9, 1.5, 3.4), .12, .12, (0, 1, 0), "b_noir") for x in (-1, 1)]
    haut = [((1.0, 1.0), (2.4, 2.6), "f"), ((2.4, 1.2), (3.8, 3.4), "f"), ((3.8, 1.8), (4.8, 3.6), "c"), ((.4, .2), (3.2, 1.2), "c"), ((1.4, 2.6), (3.9, 3.2), "f"), ((3.0, .6), (4.4, 1.8), "f")]; bas = [((.4, -1.4), (2.0, .2), "c"), ((2.0, -1.6), (3.2, .1), "f"), ((.8, -2.8), (2.6, -1.4), "f")]
    fondu = [((.2, -3.4), (3.8, .4), "b"), ((.2, 0), (5.2, 2.0), "b"), ((1.0, 1.8), (5.4, 4.2), "b")]
    for s_, x in (("g", 1), ("d", -1)):
        b = m.part("aile_"+s_, (0, .5, 0))
        for (u0, v0), (u1, v1), k in fondu: b.boite((x*u0, .40, v0), (x*u1, .50, v1), bord)
        for i, ((u0, v0), (u1, v1), k) in enumerate(haut+bas): e = .012*i+(.03 if k == "c" else 0); b.boite((x*u0, .34-e, v0), (x*u1, .56+e, v1), fond if k == "f" else clair)
        for u, v in ((4.9, 3.0), (4.9, 1.4), (3.4, -1.0), (2.9, -2.6)): b.boite((x*u, .20, v), (x*(u+.3), .70, v+.35), "b_blanc")
mouette(); grue(); hirondelle(); papillon("papillon_monarque", "b_orange", "b_jaune"); papillon("papillon_azur", "b_bleu", "b_bleu_c"); papillon("papillon_blanc", "b_blanc", "b_creme", "b_gris_c")
def quads(m, poses=None):
    """Toutes les facettes d'un modele : (partie, points, couleur, normale)."""
    o = []
    for n, (pv, b) in m.p.items():
        for p, uv, t, c, nn, fl in b.q: col = TEX[t][..., :3].reshape(-1, 3).mean(0)*np.mean(c, 0); o.append((n, p, np.clip(col, 0, 255), nn))
    return o
if __name__ == "__main__":
    D = "src/main/resources/assets/onepiecemod/betes/"; os.makedirs(D, exist_ok=True)
    for nom, m in BETES.items():
        out = [struct.pack(">i", len(m.p))]
        for n, (pv, b) in m.p.items():
            Q = [q for q in quads(m) if q[0] == n]; e = n.encode(); out.append(struct.pack(">H", len(e))+e+struct.pack(">3fi", *pv, len(Q)))
            for _, p, c, nn in Q: out.append(struct.pack(">12f3B3b", *p.ravel(), *(int(v) for v in c), *(int(round(v*127)) for v in nn)))
        open(D+nom+".bin", "wb").write(b"".join(out)); print(nom, len(quads(m)), "facettes")
