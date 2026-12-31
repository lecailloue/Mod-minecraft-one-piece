"""Les quatre mosaiques du parvis du vent, a la maniere des Grecs. Elles racontent l'homme pegase : le cheval aile, blanc et libre ; le feu vert qui sort de la montagne ; leur combat ; sa defaite, etendu, noirci, la criniere en flammes.
Onze blocs de cote chacune, seize tesselles par bloc ; dessinees cinq fois plus grandes, puis reduites a leurs couleurs. Un meandre les entoure ; leur nom et leur rang (A, B, G, D) sont en lettres anciennes."""
import numpy as np
from PIL import Image, ImageDraw
N, K = 11, 5; W = N*16; S = W*K; C = W/2
NUIT, NUIT2, TR, V1, V2, V3, V4, V5 = (22, 32, 40), (40, 56, 62), (30, 26, 28), (12, 84, 64), (18, 132, 92), (44, 188, 124), (128, 232, 178), (214, 250, 226)
B0, B1, B2, OR_, OC, TE, CR = (250, 244, 228), (222, 216, 200), (170, 172, 168), (214, 168, 84), (166, 112, 52), (168, 78, 54), (238, 226, 198)
CIEL, MER, EC, ROC, ROC2, S0, S1, S2, S3 = (34, 62, 88), (28, 96, 118), (112, 178, 184), (120, 86, 58), (88, 62, 48), (74, 70, 86), (98, 93, 110), (132, 126, 144), (176, 170, 186)
PALETTE = np.array([NUIT, TR, V1, V2, V3, V4, V5, B0, B1, B2, OR_, OC, TE, CR, CIEL, MER, EC, ROC, ROC2, S0, S1, S2, S3], float); VIDE = (255, 0, 255)
def lisse(P, ferme=False, n=12):
    """Une courbe douce qui passe par les points."""
    P = np.asarray(P, float); m = len(P); q = []
    for i in range(m if ferme else m-1):
        a, b, c, d = (P[(i+k) % m] if ferme else P[min(m-1, max(0, i+k))] for k in (-1, 0, 1, 2)); t = np.linspace(0, 1, n, endpoint=False)[:, None]; q.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(-a+3*b-3*c+d)*t**3))
    return np.concatenate(q+([] if ferme else [P[-1:]]))
class Dessin:
    """Repere : le milieu du rond est 0 0, l'unite une tesselle, y vers le bas."""
    def __init__(s): s.im = Image.new("RGB", (S, S), VIDE); s.d = ImageDraw.Draw(s.im); s.pose()
    def pose(s, k=1., a=0., dx=0., dy=0., miroir=False): a = np.radians(a); s.M = np.array(((np.cos(a), -np.sin(a)), (np.sin(a), np.cos(a))))@np.diag((-k if miroir else k, k)); s.o = np.array((dx, dy), float); s.k = k; return s
    def pts(s, P): return [tuple(((s.M@np.array((float(x), float(y)))+s.o+C)*K).tolist()) for x, y in P]
    def rond(s, p, r, c, trait=None, l=1.): x, y = s.pts([p])[0]; r *= s.k*K; s.d.ellipse([x-r, y-r, x+r, y+r], fill=c, outline=trait, width=int(l*K))
    def aire(s, P, c, trait=None, l=1.3): q = s.pts(P); s.d.polygon(q, fill=c); trait and s.d.line(q+q[:2], fill=trait, width=int(l*K), joint="curve")
    def plein(s, P, c, trait=None, l=1.3): s.aire(lisse(P, True), c, trait, l)
    def ligne(s, P, c, l=1.1, doux=True): s.d.line(s.pts(lisse(P) if doux else P), fill=c, width=int(l*K), joint="curve")
    def ruban(s, P, L, c, trait=None, l=1.1, k=1.):
        """Une ligne epaisse dont la largeur suit L."""
        q = lisse(P, n=16); t = np.linspace(0, 1, len(q)); g = np.gradient(q, axis=0); g /= np.linalg.norm(g, axis=1)[:, None]+1e-9; w = np.stack([-g[:, 1], g[:, 0]], 1)*(np.interp(t, np.linspace(0, 1, len(L)), L)*k)[:, None]; s.aire(np.r_[q+w, (q-w)[::-1]], c, trait, l)
    def flamme(s, o, a, L, l, sens=1, tons=(V1, V3, V5), boucle=.0):
        """Une feuille de feu : ventrue, la pointe recourbee, une feuille plus claire dedans, un filet au coeur. a : sa direction en degres (-90 : vers le haut)."""
        a = np.radians(a); d, n = np.array((np.cos(a), np.sin(a))), np.array((-np.sin(a), np.cos(a)))*sens; P = lambda k: [np.asarray(o)+d*L*u+n*L*v for u, v in ((0, 0), (.28*k, -.10), (.58*k, -.02), (.84*k, .11), (1.0*k, .30))]
        s.ruban(P(1), (.18*l, .85*l, 1.0*l, .60*l, .04*l), tons[0], TR, 1.0); s.ruban(P(.80), (.05*l, .46*l, .54*l, .30*l, .02*l), tons[1]); len(tons) > 2 and s.ligne(P(.60)[:4], tons[2], .9)
def spirale(D, c, r, a0, sens, tons, l, tours=1.5):
    """Une volute : la pointe d'une flamme qui s'enroule."""
    t = np.linspace(0, 1, 40); a = np.radians(a0)+sens*t*tours*2*np.pi; R_ = r*(1-t*.86); P = np.stack([c[0]+R_*np.cos(a), c[1]+R_*np.sin(a)], 1); D.d.line(D.pts(P), fill=TR, width=int((l+1.8)*K*D.k), joint="curve"); D.d.line(D.pts(P), fill=tons[0], width=int(l*K*D.k), joint="curve"); len(tons) > 1 and D.d.line(D.pts(P), fill=tons[1], width=int(l*.4*K*D.k), joint="curve")
def langue(D, P, L, tons, volute=0., sens=1):
    """Une grande langue de feu qui ondule et finit en volute."""
    D.ruban(P, L, tons[0], TR, 1.1); D.ruban(P, np.array(L)*.56, tons[1]); len(tons) > 2 and D.ruban(P[:-1], np.array(L[:-1])*.20, tons[2])
    if volute: a, b = np.array(P[-2], float), np.array(P[-1], float); d = (b-a)/np.linalg.norm(b-a); n = np.array((-d[1], d[0]))*sens; c = b+n*volute; spirale(D, c, volute, np.degrees(np.arctan2(-n[1], -n[0])), sens, tons[:2], max(1.6, L[-1]*1.7))
def aile_faucille(D, tons, bande, bande2, brule=None):
    """L'aile des vieux vases : elle part de l'epaule, file en arriere, monte et revient vers l'avant ; des ecailles, deux bandeaux, puis de longues plumes paralleles. brule : la couleur du bout des plumes."""
    av = lisse([(-9, -2), (-8, -13), (1, -21), (12, -28), (18, -38), (16, -49), (6, -57)], n=20); ar = lisse([(9, -1), (22, -7), (33, -17), (39, -31), (36, -46), (24, -57), (6, -60)], n=20)
    e = lambda t, u: (lambda i: av[i]*(1-u)+ar[i]*u)(int(np.clip(t, 0, 1)*(len(av)-1))); m = 6; D.aire(np.r_[av, ar[::-1]], tons[2], TR, 1.3)
    for j in range(m):
        u0, u1 = j/m, (j+1)/m; t1 = 1-.10*j; T = np.linspace(.38, t1, 24); c, f = [e(t, u0) for t in T], [e(t, u1) for t in np.linspace(.38, t1-.03, 24)]; D.aire(np.r_[c, f[::-1]], tons[j % 2], TR, .9)
        if brule: D.aire(np.r_[c[16:], f[16:][::-1]], brule[j % 2], TR, .9)
        D.ligne([e(t, (u0+u1)/2) for t in np.linspace(.44, t1-.09, 9)], tons[2], .7)
    D.aire(np.r_[[e(.31, u) for u in np.linspace(0, 1, 9)], [e(.39, u) for u in np.linspace(1, 0, 9)]], bande, TR, .9); D.aire(np.r_[[e(.25, u) for u in np.linspace(0, 1, 9)], [e(.31, u) for u in np.linspace(1, 0, 9)]], bande2, TR, .9)
    for r_ in range(5, -1, -1):   # les ecailles du bras, rang apres rang, serrees dans ses bords
        for q in range(5):
            u = (q+(.5 if r_ % 2 else 0)+.3)/5.0; t = .042*r_+.01
            if u < .97: p = e(t, u); D.rond(p, 2.5, tons[r_ % 2 if 0 else 0], TR, .7)
def cheval(D, tons, crin, sabot=OC, oeil=V2, aile=True, bride=OR_, queue=True, brule=None):
    """Le cheval aile au galop volant, tourne vers la gauche. tons : (clair, ombre, trait du dedans)."""
    T, (b0, b1, b2) = TR, tons; k0, k1 = crin
    if queue:
        for P, L in (([(40, 3), (49, -3), (57, 3), (55, 14), (61, 23)], (1.6, 2.8, 2.6, 1.8, .2)), ([(40, 5), (48, 4), (52, 12), (49, 22), (54, 31)], (1.6, 3.0, 2.8, 1.8, .2)), ([(39, 7), (44, 11), (44, 20), (39, 28)], (1.4, 2.4, 2.0, .2))): D.ruban(P, L, k0, T, 1.0); D.ruban(P, np.array(L)*.45, k1)
    if aile: M, o, k = D.M, D.o, D.k; D.o = M@np.array((-12., -1.))+o; D.M = M*.80; D.k = k*.8; aile_faucille(D, (b1, b2, b2), OC, V2, brule); D.M, D.o, D.k = M, o, k
    D.plein([(-15, -5), (-27, -8), (-39, -10), (-44, -7), (-44, 0), (-46, 7), (-42, 8.5), (-39, 1), (-38, -3), (-27, 0), (-14, 6)], b1, T); D.aire([(-47.4, 6), (-41, 8), (-43.6, 14.6), (-51, 13)], sabot, T, 1.0)
    D.plein([(26, 8), (28, 20), (33, 29), (36, 38), (37, 46), (41, 46), (41, 37), (39, 28), (37, 20), (39, 10)], b1, T); D.aire([(36, 45), (42, 45), (45.4, 51.6), (36.4, 52)], sabot, T, 1.0)
    D.plein([(-27, -31.5), (-19, -34), (-11, -30), (-5, -21), (0, -10), (8, -5), (18, -4), (28, -6.4), (37, -3.4), (42, 3.4), (42.4, 11), (41, 19), (46, 26.5), (50.6, 35), (52.6, 42.6), (48.8, 44), (45.6, 37), (39.6, 30.6), (32, 25), (26, 17), (20, 10.6), (10, 11.6), (0, 12.4), (-9, 11), (-16, 7), (-21, 0), (-22.6, -9), (-22.4, -16), (-26, -18), (-31.6, -15.6), (-37, -13.4), (-41.6, -14.4), (-43, -18), (-40, -21.6), (-35, -26), (-31, -30)], b0, T, 1.5)
    D.aire([(48.2, 43.4), (53.6, 41.6), (59.4, 46.8), (51.4, 50.4)], sabot, T, 1.0)
    D.plein([(-8, 2), (-20, 2.4), (-31, 1), (-36, 4), (-34.6, 11), (-32.4, 18.6), (-28.6, 17.6), (-29.4, 10.6), (-29.6, 7.6), (-20, 10.4), (-8, 11.4)], b0, T, 1.3); D.aire([(-33.4, 17.6), (-27.6, 16.4), (-26.4, 23.4), (-34.6, 24.4)], sabot, T, 1.0); D.plein([(-12, 1), (-4, 0), (2, 6), (-4, 10.4), (-11, 10)], b0)
    for P in ([(-15, -7), (-17, 0), (-13, 6)], [(-3, 4), (-1, 7), (3, 8.4)], [(5, 4.4), (7, 7), (11, 8)], [(27, -2), (23, 5), (26, 12), (33, 17)], [(36, 16), (39, 22), (43, 27)], [(-27, -29), (-24.6, -24), (-27.6, -19)], [(-31, 4), (-29.6, 7)], [(-19, -29), (-14, -20), (-12, -11)]): D.ligne(P, b2, 1.0)
    tete_(D, oeil, bride, b0)
    crins_(D, [(-25.6, -33.4), (-19, -35.6), (-11, -31.8), (-4.6, -23), (-.6, -13)], crin)
    if aile: aile_faucille(D, (b0, b1, b2), OR_, V2, brule)
def tete_(D, oeil, bride, b0):
    D.ligne([(-42, -15.8), (-38, -16.2)], TR, .9); D.aire([(-40.6, -18.8), (-39.4, -19.2), (-39.6, -18)], TR); D.plein([(-35.4, -23.4), (-32.4, -25.6), (-29.4, -24.0), (-32.2, -22.4)], CR, TR, .9); D.rond((-32.3, -24.0), 1.1, oeil); D.aire([(-28.6, -30.6), (-29.4, -38), (-24.4, -32.6)], b0, TR, 1.1)
    if bride: D.ligne([(-38.6, -22.4), (-36.6, -18.4), (-37.4, -13.8)], bride, 1.1); D.ligne([(-37, -17.8), (-30, -21), (-26.4, -29)], bride, 1.0)
def crins_(D, P, crin, h=9.6, l=1.9):
    """La criniere en brosse : une rangee de petites flammes droites."""
    cr = lisse(P, n=20); g = np.gradient(cr, axis=0); g /= np.linalg.norm(g, axis=1)[:, None]
    for i in range(2, len(cr)-2, 6): a = np.degrees(np.arctan2(-g[i][0], g[i][1])); a = a if np.sin(np.radians(a)) < .3 else a+180; D.flamme(cr[i], a+10, h, l, 1, crin)
def cheval_couche(D, tons, crin):
    """Le vaincu : etendu sur le flanc, la tete au sol, l'aile brisee ouverte vers le ciel."""
    T, (b0, b1, b2) = TR, tons; k0, k1 = crin
    M, o, k = D.M, D.o, D.k; a = np.radians(-14); D.M = M@np.array(((np.cos(a), -np.sin(a)), (np.sin(a), np.cos(a))))*.72; D.o = M@np.array((2., 6.))+o; D.k = k*.72; aile_faucille(D, (b0, b1, b2), S2, V1, (V2, V3)); a = np.radians(34); D.M = M@np.array(((np.cos(a), -np.sin(a)), (np.sin(a), np.cos(a))))*.94; D.o = M@np.array((9., 11.))+o; D.k = k*.94; aile_faucille(D, (S2, b1, S3), OC, V1, (V3, V4)); D.M, D.o, D.k = M, o, k
    for P, L in (([(44, 20), (53, 19), (58, 26), (66, 28)], (1.6, 2.8, 2.2, .2)), ([(44, 24), (52, 27), (57, 33), (64, 33)], (1.6, 2.6, 2.0, .2))): D.ruban(P, L, k0, T, 1.0); D.ruban(P, np.array(L)*.45, k1)
    D.plein([(-2, 26), (-14, 30), (-22, 36), (-12, 39), (-2, 38.6), (-1, 36), (-10, 35), (4, 32)], b1, T, 1.2); D.aire([(-3, 34.6), (3.6, 35.4), (4.2, 40.6), (-3, 40)], S2, T, 1.)
    D.plein([(-28, 8), (-19, 2), (-8, 0), (2, 3), (14, 7), (26, 5.6), (37, 9), (45, 17), (46, 28), (39, 33), (20, 33.4), (2, 33), (-9, 30), (-14, 24), (-18, 20), (-24, 20.4), (-31, 26), (-38, 31.6), (-46, 32.4), (-50, 28), (-45, 21), (-38, 14)], b0, T, 1.5)
    D.plein([(-12, 24), (-24, 29), (-37, 34), (-46, 36), (-46, 39.6), (-36, 38.6), (-23, 35), (-8, 32)], b0, T, 1.3); D.aire([(-52.6, 34.6), (-45.6, 34.6), (-45.6, 40.4), (-53.4, 40.6)], S2, T, 1.); D.plein([(-13, 23), (-4, 21), (2, 27), (-4, 32), (-11, 31)], b0)
    D.plein([(34, 24), (24, 32), (22, 36), (36, 37), (48, 36), (48, 39.8), (34, 41), (18, 39), (17, 34), (26, 24)], b0, T, 1.3); D.aire([(47.4, 34.4), (54, 34.6), (54.6, 40.6), (47.4, 40.8)], S2, T, 1.); D.plein([(28, 14), (40, 14), (44, 24), (36, 30), (27, 26)], b0)
    for P in ([(-6, 10), (-10, 18), (-6, 26)], [(8, 14), (10, 20), (15, 23)], [(15, 13), (17, 19), (22, 22)], [(30, 12), (26, 19), (30, 27)], [(-19, 8), (-12, 12), (-10, 20)], [(-28, 12), (-25, 16), (-28, 21)]): D.ligne(P, b2, 1.0)
    D.ligne([(-37.6, 20.4), (-34.6, 22.6), (-31.4, 21.6)], V4, 1.5); D.ligne([(-48.6, 30.4), (-44, 30.6)], T, .9); D.aire([(-47.6, 26.6), (-46.4, 26.2), (-46.6, 27.6)], T); D.aire([(-29.6, 9.4), (-33, 2.6), (-25.4, 6.4)], b0, T, 1.1)
    crins_(D, [(-26, 6), (-19, 1), (-9, -1), (1, 1.6)], crin, 8.4, 1.8)
def vagues_(D, y0, tons, n=9, h=7., rides=True):
    """La mer des vases : des cretes qui s'enroulent."""
    D.aire([(-90, y0), (90, y0), (90, 90), (-90, 90)], tons[0])
    for i in range(-n, n+1): x = i*13.6; q = lisse([(x-7, y0+2), (x-1, y0-h*.35), (x+4.4, y0-h), (x+8.6, y0-h*.5), (x+7.4, y0+.6), (x+4.8, y0-.6)], n=10); D.aire(np.r_[q, [(x+7, y0+3), (x-7, y0+3)]], tons[0]); D.d.line(D.pts(q), fill=tons[1], width=int(1.5*K), joint="curve")
    for j in range(1, 5 if tons[0] != MER else 2): [D.ligne([(x-6, y0+5+j*6), (x-2, y0+3.4+j*6), (x+2, y0+5+j*6), (x+6, y0+3.4+j*6)], tons[1], 1.0) for x in np.arange(-70+(j % 2)*9, 80, 18)]
def temple_(D, x, y, k):
    """Un petit temple au fronton, sur sa colline."""
    P = lambda a, b: (x+a*k, y+b*k); D.plein([P(-26, 26), P(-18, 8), P(-8, 1), P(8, 1), P(20, 9), P(30, 26)], ROC, TR, 1.); D.aire([P(-11, 1), P(11, 1), P(11, -1.6), P(-11, -1.6)], CR, TR, .8); [D.aire([P(a-1.1, -1.6), P(a+1.1, -1.6), P(a+1, -11), P(a-1, -11)], CR, TR, .7) for a in (-8.6, -4.3, 0, 4.3, 8.6)]; D.aire([P(-11, -11), P(11, -11), P(11, -13.4), P(-11, -13.4)], CR, TR, .8); D.aire([P(-12, -13.4), P(12, -13.4), P(0, -19.4)], TE, TR, .8)
def montagne(D, x, y, k):
    P = lambda a, b: (x+a*k, y+b*k); D.aire([P(-40, 40), P(-30, 14), P(-20, 4), P(-13, -10), P(-6, -14), P(-2, -8), P(3, -12), P(10, -6), P(17, 6), P(28, 14), P(40, 40)], ROC, TR, 1.2)
    for q in ([(-22, 30), (-14, 12), (-10, 2)], [(-6, 34), (-4, 16), (-7, 4)], [(10, 32), (8, 16), (11, 4)], [(24, 34), (20, 20)]): D.ligne([P(*p) for p in q], ROC2, 1.6, False)
    D.aire([P(-4.6, -9), P(0, 3), P(-3, 12), P(2, 24), P(5, 12), P(2, 2), P(3.4, -9)], V4, TR, 1.)
def etincelles(D, r, n, x0, x1, y0, y1): [D.aire([(a-e, b), (a, b-e*1.3), (a+e, b), (a, b+e*1.3)], (V3, V4, V5)[int(r.integers(3))]) for a, b, e in zip(r.uniform(x0, x1, n), r.uniform(y0, y1, n), r.choice((1.1, 1.6, 2.2), n))]
BL_, NO_ = (B0, B1, B2), (S0, S1, S2)
def scene_1(fond, D, r):
    """Il etait blanc, et libre : au-dessus de la mer, le soleil dans le dos."""
    fond.d.rectangle([0, 0, S, S], fill=CIEL); fond.rond((-30, -28), 17, OR_, TR, 1.); [fond.aire([(-30+19*np.cos(a-.08), -28+19*np.sin(a-.08)), (-30+26*np.cos(a), -28+26*np.sin(a)), (-30+19*np.cos(a+.08), -28+19*np.sin(a+.08))], OR_) for a in np.arange(0, 6.28, 6.283/18)]; fond.rond((-30, -28), 12.4, OC); fond.rond((-30, -28), 10.8, OR_); temple_(fond, -40, 30, .84); vagues_(fond, 41, (MER, EC)); D.pose(.90, -4, 5, -5); cheval(D, BL_, (OC, OR_)); return "PHGASOS", None, .95
def feu_monstre(D, x, y, k, tons=(V2, V3, V5), n=5):
    """Le feu vert : cinq tetes de flammes qui s'enroulent, comme une hydre."""
    F = [([(0, 0), (-10, -16), (-3, -34), (-13, -52), (-7, -64)], (9, 8.4, 6.6, 4.6, 2.4), 6.4, -1), ([(5, 2), (15, -12), (11, -28), (22, -42), (18, -52)], (8, 7.4, 5.8, 4, 2.2), 5.6, 1), ([(-6, 3), (-19, -8), (-19, -22), (-30, -32), (-28, -40)], (7.4, 6.6, 5.2, 3.6, 2.0), 5.0, -1), ([(9, 5), (25, -2), (27, -14), (37, -22), (36, -29)], (6.6, 5.8, 4.6, 3.2, 1.8), 4.6, 1), ([(-9, 6), (-27, 1), (-31, -9), (-41, -13), (-42, -19)], (6, 5.2, 4.2, 3, 1.8), 4.2, -1)]
    for P, L, v, s in F[:n][::-1]: langue(D, [(x+a*k, y+b*k) for a, b in P], np.array(L)*k, tons, v*k, s)
def scene_2(fond, D, r):
    """Le feu vert sort de la montagne ; le cheval aile lui fait face."""
    fond.d.rectangle([0, 0, S, S], fill=NUIT); montagne(fond, -30, 38, 1.05); feu_monstre(fond, -31, 28, 1.06); etincelles(fond, r, 16, -62, 6, -56, 6); vagues_(fond, 58, (ROC2, ROC), h=0.); D.pose(.57, 16, 25, 17); cheval(D, BL_, (OC, OR_)); return "PYR", -58, 1.05
def scene_3(fond, D, r):
    """Le combat : il se cabre, ses sabots dans les flammes, et le feu s'enroule a ses jambes."""
    fond.d.rectangle([0, 0, S, S], fill=NUIT)
    for x, y, a, L, l, s in ((-44, 58, -80, 74, 7.6, 1), (-20, 64, -96, 60, 7, -1), (6, 66, -84, 50, 6.6, 1), (30, 62, -100, 64, 7, -1), (52, 50, -96, 78, 7.4, -1), (-60, 34, -78, 62, 6.4, 1), (62, 26, -100, 60, 6, -1)): fond.flamme((x, y), a, L, l, s, (V1, V2))
    feu_monstre(fond, -47, 50, .98, (V2, V3, V5), 5); D.pose(.86, 27, 9, -4); cheval(D, BL_, (V2, V4), brule=(V3, V4)); D.pose()
    for P, L, v, s in (([(-6, 66), (6, 50), (20, 44), (34, 50), (40, 40)], (6, 5.4, 4.6, 3.6, 2.0), 5, -1), ([(50, 62), (40, 50), (44, 36), (36, 26), (40, 16)], (6, 5.2, 4.2, 3.0, 1.8), 4.6, 1), ([(-20, 66), (-26, 50), (-16, 40), (-22, 28), (-15, 22)], (6.4, 5.4, 4.4, 3.2, 1.8), 4.6, 1)): langue(D, P, L, (V2, V4, V5), v, s)
    etincelles(D, r, 20, -58, 58, -40, 40); return "MACH", -90, .92
def scene_4(fond, D, r):
    """Il a perdu : etendu, noirci ; le feu vert brule maintenant dans sa criniere."""
    fond.d.rectangle([0, 0, S, S], fill=NUIT)
    for s in (-1, 1): [fond.flamme((s*x, y), -90+s*(a+90), L, l, s, (V1, V2, V4)) for x, y, a, L, l in ((60, 36, -96, 64, 6.4), (47, 40, -92, 52, 6.2), (33, 42, -88, 40, 5.6), (19, 42, -84, 30, 5.0))]
    fond.flamme((0, 42), -90, 34, 5.2, 1, (V1, V2, V4)); vagues_(fond, 41, (ROC2, ROC), h=0.); D.pose(.98, 0, 1, 3); cheval_couche(D, NO_, (V2, V4)); D.pose()
    for x, y, a in ((-38, -24, 24), (-20, -40, -30), (-6, -22, 50), (-46, -2, -20)): c, q = np.cos(np.radians(a)), np.sin(np.radians(a)); T_ = lambda u, v: (x+u*c-v*q, y+u*q+v*c); D.plein([T_(-7, 0), T_(-2, -2.4), T_(5, -1.6), T_(8, 0), T_(5, 1.6), T_(-2, 2.4)], B0, TR, .9); D.ligne([T_(-9, 0), T_(6, 0)], B2, .8)
    return "HTTA", -90, .92
LETTRES = {"P": [[(0, 8), (0, 0), (5, 0), (5, 8)]], "H": [[(0, 0), (0, 8)], [(5, 0), (5, 8)], [(0, 4), (5, 4)]], "G": [[(0, 8), (0, 0), (5, 0)]], "A": [[(0, 8), (2.6, 0), (5.2, 8)], [(1.1, 5.2), (4.1, 5.2)]], "S": [[(5, 0), (0, 0), (3, 4), (0, 8), (5, 8)]], "O": [[(2.5, 0), (5, 2), (5, 6), (2.5, 8), (0, 6), (0, 2), (2.5, 0)]], "Y": [[(0, 0), (2.5, 4), (5, 0)], [(2.5, 4), (2.5, 8)]], "R": [[(0, 8), (0, 0), (4, 0), (5, 1.6), (4.4, 3.8), (0, 4.4)]],
    "M": [[(0, 8), (.4, 0), (2.8, 4.6), (5.2, 0), (5.6, 8)]], "C": [[(0, 0), (5, 8)], [(5, 0), (0, 8)]], "T": [[(0, 0), (5.4, 0)], [(2.7, 0), (2.7, 8)]], "B": [[(0, 8), (0, 0), (4, .4), (4, 3.4), (0, 4), (4.8, 4.6), (4.8, 7.6), (0, 8)]], "D": [[(0, 8), (2.7, 0), (5.4, 8), (0, 8)]]}
def ecrit(D, mot, r, a0, k=1., pas=8.6, c=OR_, l=1.5):
    """Un mot sur un arc, au milieu de la direction a0 (en degres, -90 : en haut)."""
    for i, q in enumerate(mot):
        a = np.radians(a0+(i-(len(mot)-1)/2)*pas); o = np.array((np.cos(a), np.sin(a)))*r; b = a+np.pi/2; u, v = np.array((np.cos(b), np.sin(b))), np.array((-np.sin(b), np.cos(b)))
        for e, w in ((TR, l+1.6), (c, l)): [D.d.line(D.pts([o+u*(x-2.6)*k+v*(y-4)*k for x, y in t]), fill=e, width=int(w*K), joint="curve") for t in LETTRES[q]]
def ecrit_droit(D, mot, y0, k, pas=8.8):
    for i, q in enumerate(mot):
        x0 = (i-(len(mot)-1)/2)*pas
        for e, w in ((TR, 3.3), (OR_, 1.6)): [D.d.line(D.pts([(x0+(x-2.6)*k, y0+(y-4)*k) for x, y in t]), fill=e, width=int(w*K), joint="curve") for t in LETTRES[q]]
MEANDRE = ["##########.", "#........#.", "#.######.#.", "#.#....#.#.", "#.#.##.#.#.", "#.#.#..#.#.", "#.#.####.#.", "#.#......#.", "#.########.", "#.........."]
def couronne(o, rang):
    """Le bord : un filet d'or, des perles, le meandre, un filet ; le rang dans un petit rond, en haut."""
    y, x = np.mgrid[0:W, 0:W]+.5; r = np.hypot(x-C, y-C); a = np.degrees(np.arctan2(y-C, x-C)) % 360; an = lambda r0, r1, k: o.__setitem__((r >= r0) & (r < r1), k)
    an(66, 67.6, OR_); an(67.6, 72, TR); n = 60; f = ((a/360*n) % 1-.5)*2*np.pi*69.8/n; o[(np.hypot(f, r-69.8) < 1.9)] = CR; o[(np.hypot(f, r-69.8) < 1.9) & ((a/360*n).astype(int) % 3 == 0)] = V3; an(72, 73.2, OR_); an(73.2, 85.4, CR)
    g = np.array([[c == "#" for c in l] for l in MEANDRE]); n = 45; u = (a/360*n*11).astype(int) % 11; v = np.clip((84.6-r).astype(int), 0, 9); m = (r >= 74.6) & (r < 84.6); o[m & g[v, u]] = NUIT; an(85.4, 86.8, OR_); an(86.8, 200, TR)
    D = Dessin(); D.rond((0, -78), 8.6, NUIT, OR_, 1.4); [D.d.line(D.pts([((p-2.6)*1.05, -78+(q-4)*1.05) for p, q in t]), fill=OR_, width=int(1.7*K), joint="curve") for t in LETTRES[rang]]; c, M = reduit(np.asarray(D.im)); o[M] = c[M]; return o
def reduit(a): b = a.reshape(W, K, W, K, 3).transpose(0, 2, 1, 3, 4).reshape(W, W, K*K, 3).astype(float); v = (b == VIDE).all(-1); c = np.where(v[..., None], 0, b).sum(2)/np.maximum((~v).sum(-1), 1)[..., None]; return PALETTE[((c[..., None, :]-PALETTE)**2).sum(-1).argmin(-1)].astype(np.uint8), v.mean(-1) < .5
PIERRE = "src/main/resources/assets/onepiecemod/textures/block/ville/pierre_temple.png"
def dessine(q):
    """La mosaique q (0 a 3), en couleurs franches."""
    r = np.random.default_rng(3+q); F, D = Dessin(), Dessin(); mot, a, k = (scene_1, scene_2, scene_3, scene_4)[q](F, D, r); o = reduit(np.asarray(F.im))[0].copy(); c, M = reduit(np.asarray(D.im)); f0, g = tuple(o[2, W//2]), M.copy()
    for k_ in range(2):   # un rang de tesselles claires suit le contour de la bete, comme dans les beaux pavements
        h = g.copy(); [np.logical_or(h, np.roll(np.roll(g, dx, 1), dy, 0), out=h) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]; o[h & ~g] = (TR, CR if q == 0 else V5)[k_]; g = h
    o[M] = c[M]; D = Dessin(); ecrit(D, mot, 57, a, k) if a is not None else ecrit_droit(D, mot, 54.5, k); c, M = reduit(np.asarray(D.im)); o[M] = c[M]; return couronne(o, "ABGD"[q])
def nuage(r, k):
    """Un bruit doux, centre, d'ecart type 1."""
    f = np.fft.fftfreq(W)*W; Q = np.hypot(*np.meshgrid(f, f)); Q[0, 0] = 1; m = np.fft.ifft2(np.fft.fft2(r.normal(size=(W, W)))*Q**-k*(Q > 1)).real; return m/m.std()
def fissure(r, o, a, n):
    """Une fente qui marche en zigzag et se ramifie ; rend ses points."""
    P = []; x, y = o; b = a
    for i in range(n):
        b += r.normal()*.34; b = a+(b-a)*.93; x += np.cos(b); y += np.sin(b); P.append((x, y))
        if i > 12 and r.random() < .018: P += fissure(r, (x, y), b+r.choice((-1, 1))*r.uniform(.5, 1.1), int((n-i)*.55))
    return P
MORTIER = np.array((168, 156, 138), float)
def pavement(q):
    """La meme, apres deux mille ans : les couleurs passees, chaque tesselle son ton, des fentes, des trous ou l'on voit le mortier, la mousse qui s'y met, le bord rompu ; les betes, elles, restent entieres."""
    o = dessine(q).astype(float); r = np.random.default_rng(40+q); y, x = np.mgrid[0:W, 0:W]; rr = np.hypot(x+.5-C, y+.5-C); an_ = np.degrees(np.arctan2(y+.5-C, x+.5-C)) % 360; n1, n2, n3, n4 = nuage(r, 1.5), nuage(r, 1.1), nuage(r, .75), nuage(r, 1.3)
    g = o.mean(-1, keepdims=True); k = np.clip(.20+.07*n1, .06, .42)[..., None]; o = o*(1-k)+(g*.55+np.array((176, 164, 142))*.45)*k; o *= (.87+.20*r.random((W, W)))[..., None]*(1+.035*n2)[..., None]   # le soleil, la poussiere
    o = np.where((n4 > 1.15)[..., None], o*.86+np.array((92, 84, 66))*.10, o)   # des taches d'eau
    coeur = np.clip((58-rr)/16, 0, 1); trou = (n3*.75+n2*.55 > 1.98+.62*coeur) | (r.random((W, W)) < .006)   # des tesselles tombees, surtout vers le bord
    for a0, l in ((r.uniform(0, 360), 17), (r.uniform(0, 360), 11)): da = (an_-a0+180) % 360-180; trou |= (rr > 86.8-(1-(da/l)**2)*(8.5+2.2*n3)) & (abs(da) < l)   # deux morceaux de bord partis
    fente = np.zeros((W, W), bool); bord = np.zeros((W, W), bool)
    for a in (r.uniform(0, 360), r.uniform(0, 360)):
        a = np.radians(a); P = fissure(r, (C+np.cos(a)*86, C+np.sin(a)*86), a+np.pi+r.uniform(-.7, .7), int(r.integers(70, 118)))
        for u, v in P:
            i_, j_ = int(v), int(u)
            if 0 <= i_ < W-1 and 0 <= j_ < W-1: fente[i_, j_] = True; bord[i_+1, j_] = bord[i_, j_+1] = True
    vide = trou & ~fente; m = MORTIER*(.80+.22*r.random((W, W)))[..., None]; o[vide] = m[vide]; ombre_ = vide & ~np.roll(vide, 1, 0); o[ombre_] *= .62; o[bord & ~fente] *= .84; o[fente] = np.where((g[..., 0] < 62)[..., None], np.array((104, 96, 82)), np.array((44, 40, 38)))[fente]
    mousse = (vide | fente | bord) & (n2+.5*n1 > .35) & (r.random((W, W)) < .78); autour = (np.roll(vide | fente, 1, 0) | np.roll(vide | fente, -1, 1)) & (n2 > .9) & (r.random((W, W)) < .5) & (rr > 40); mo = mousse | autour; ve = np.array([(86, 108, 48), (104, 128, 58), (70, 92, 44)], float)[r.integers(3, size=(W, W))]; o[mo] = ve[mo]*(.86+.24*r.random((W, W)))[mo][:, None]
    y0 = rr >= 86.8; pierre = np.asarray(Image.open(PIERRE).convert("RGB")).astype(float); o[y0] = pierre[y[y0] % pierre.shape[0] % 16, x[y0] % 16]; return np.rot90(np.clip(o, 0, 255), 2)   # a l'endroit pour qui arrive du bastion, au nord
if __name__ == "__main__":
    I = Image.new("RGB", (W*4+4, W*4+4))
    for q in range(4): I.paste(Image.fromarray(np.rot90(pavement(q), 2).astype(np.uint8)).resize((W*2, W*2), 0), (q % 2*(W*2+4), q//2*(W*2+4)))
    I.resize((I.width*2, I.height*2), 0).save("/tmp/peg/mo.png")
