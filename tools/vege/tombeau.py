"""Le tombeau du dernier roi (grottes.py, cite_eteinte.py) : tout ce qui l'entoure, taille au quart de bloc. L'avant est vers +z. Les matieres : le marbre et ses incrustations sarcelle,
le bronze et le charbon, la terre cuite et le noir, le bois rouge et la tuile, la racine."""
import numpy as np
from scipy import ndimage as nd
from sculpte import BOIS, FEUILLE, MOUSSE, FLEUR, Q4
from colosse import Taille, CLE, unit
from temples import Piece, tourne
INC = FLEUR; MAT4 = {}   # la quatrieme matiere de chaque piece
def motif(s, u, v, face, L, mat=INC, repete=True, ton=None):
    """Incruste un dessin fait de lignes, un signe par quart de bloc."""
    G = np.array([[c == "#" for c in l] for l in L]); i = np.floor(u*Q4+1e-6).astype(int); j = np.floor(v*Q4+1e-6).astype(int); on = face & (j >= 0) & (j < len(L)) & (repete | ((i >= 0) & (i < G.shape[1]))); k = np.zeros(on.shape, bool); k[on] = G[len(L)-1-j[on], i[on] % G.shape[1]]
    if ton: s.g_[k & (s.A > 0)] = ton
    else: s.A[k & (s.A > 0)] = mat; s.g_[k] = 1
ECAILLES = ["##....##", "..#..#..", "..####..", ".#....#.", "#..##..#", "#.#..#.#", "#.#..#.#"]   # des vagues en ecailles : des arcs emboites, un rang derriere l'autre
def sculpte(s, f):
    """Taille une forme libre avec les outils du colosse, deux fois plus fin : f recoit un bloc ou l'unite est le demi-bloc."""
    n = s.A.shape; hi = np.array(s.lo)+np.array(n)//4; T = Taille(tuple(np.array(s.lo)*2), tuple(hi*2), s.g+500); f(T); H = T.H
    for _ in range(2): H |= ~H & (nd.convolve(H.astype(np.int16), np.ones((3, 3, 3), np.int16), mode="constant") > 18)
    H &= nd.convolve(H.astype(np.int16), np.ones((3, 3, 3), np.int16), mode="constant") > 6; s.A[H] = BOIS; s.g_[H] = T.ton[H]; return T
def fin(s, mousse=.55, lierre=()): return s.finir(mousse, lierre, 0.)
def miroir(f):
    """La meme piece, vue dans un miroir (gauche et droite)."""
    def g():
        a = Piece.finir
        def finir(s, *q):
            s.A = s.A[::-1].copy(); s.g_ = s.g_[::-1].copy(); l0, l1 = s.lo[0], s.lo[0]+s.A.shape[0]//4; d = -(l0+l1)+1   # la case 0 reste la case 0
            s.lo = np.array((1-l1, s.lo[1], s.lo[2])); return a(s, q[0], tuple((1-x, z, l, w, (-fx, fz)) for x, z, l, w, (fx, fz) in (q[1] if len(q) > 1 else ())), 0.)
        Piece.finir = finir
        try: return f()
        finally: Piece.finir = a
    return g
# ================================================================ le marbre
LAURIER = ["....##.##....", "...###.###...", "..##.....##..", ".###.....###.", ".#.........#.", "###.......###", "##.........##", ".#.........#.", "###.......###", ".##.......##.", "..###...###..", "...###.###...", ".....###....."]
RAMEAU = ["..#..", ".###.", "..#..", "#.#.#", "##.##", ".###.", "#.#.#", "##.##", ".###.", "..#.."]
def tombe():
    """Le tombeau : deux marches, un corps a pilastres, deux panneaux a la grecque, une couronne de laurier au milieu, des rameaux aux bouts, un couvercle a gradins."""
    s = Piece((-12, 0, -5), (12, 7, 5), 401); x, y, z = s.x, s.y, s.z; a, b = np.abs(x), np.abs(z)
    for la, pr, y0, y1 in ((11.75, 4.75, 0, .5), (11.25, 4.25, .5, 1.), (10.25, 3.5, 1., 4.5), (10.75, 3.75, 1., 1.25), (10.75, 4., 4.25, 4.75), (11.25, 4.25, 4.75, 5.25), (10.75, 3.75, 5.25, 5.75), (10.25, 3.25, 5.75, 6.)): s.met((a < la) & (b < pr) & (y > y0) & (y < y1))
    s.met((a > 9.75) & (a < 10.5) & (b < 3.75) & (y > 1) & (y < 4.5)); s.met((a > 8.) & (a < 8.5) & (b < 3.75) & (y > 1) & (y < 4.5)); s.met((a > 1.9) & (a < 2.4) & (b < 3.75) & (y > 1) & (y < 4.5))
    f = (z > 3.25) & (z < 3.5) & (y > 1) & (y < 4.25); s.g_[f] = .93; motif(s, x+8, y-1.75, f & (a > 2.5) & (a < 7.75), CLE); m = f & (a > 2.4) & (a < 8.) & (((y > 1.5) & (y < 1.75)) | ((y > 3.5) & (y < 3.75)) | (((a < 2.65) | (a > 7.75)) & (y > 1.5) & (y < 3.75))); s.A[m] = INC; s.g_[m] = 1
    motif(s, x+1.625, y-1., f & (a < 1.65), LAURIER, MOUSSE, False); [motif(s, x*sg-8.6+.01, y-1.4, f & (x*sg > 8.5) & (x*sg < 9.8), RAMEAU, INC, False) for sg in (1, -1)]
    f = (a > 10) & (a < 10.25) & (b < 3.) & (y > 1) & (y < 4.25); motif(s, z+4, y-1.75, f, CLE); s.g_[(y > 4.75) & (y < 5.) & (b > 4)] = .86; s.g_[(np.abs((x+.125) % 4-2) < .13) & (y > 4.25) & (y < 5.75)] *= .84
    s.ote((x > 9.6+.8*np.floor(s.h*3)/3) & (z > 3.0) & (y > 4.6)); s.ote((x < -10.4) & (z < -3) & (y > 4) & (s.h < .6)); return fin(s, .72, [(-6.5, 4., 3.5, .8, (0, 1)), (8.8, 4., 4.5, .9, (0, 1)), (-11, 2, 3, .8, (-1, 0)), (4.8, 4., 1.6, .6, (0, 1))])
def gisant():
    """Le roi : a demi couche sur le flanc, la tete sur le bras replie, l'autre main posee sur la hanche ; la barbe, la couronne de laurier, le drape qui file jusqu'aux pieds."""
    s = Piece((-11, 0, -5), (12, 9, 6), 402)
    def f(T):
        R = T.R; X, Y, Z = (T.P[..., i] for i in range(3)); tri = lambda q: np.abs((q/np.pi) % 2-1)*2-1
        # le corps sous le drape : une suite de sections, des pieds aux hanches ; les plis filent en long
        P_ = np.array([(-20.5, 1.2, .8), (-17, 1.8, .6), (-13, 3.1, .9), (-9, 4.3, .8), (-5, 3.5, .3), (-1, 3.5, 0), (3, 3.6, 0)]); ry = np.array((1.2, 1.9, 2.9, 3.6, 3.2, 3.4, 3.3)); rz = np.array((2.8, 3.8, 4.6, 5.0, 5.0, 4.8, 4.3)); cy = np.interp(X, P_[:, 0], P_[:, 1]*.55); cz = np.interp(X, P_[:, 0], P_[:, 2]); a, b = np.interp(X, P_[:, 0], ry), np.interp(X, P_[:, 0], rz)
        t = np.arctan2((Y-cy)/a, (Z-cz)/b); d = np.sqrt(((Y-cy)/a)**2+((Z-cz)/b)**2); pli = tri(t*8.5+.35*X*np.cos(t)+.8*np.sin(X*.33)); m = (d < 1+.115*pli+.05) & (X > -21) & (X < 4.5) & (Y > 0); T.H |= m; T.ton = np.where(m & (pli < -.35), .78, np.where(m & (pli > .55), 1.07, T.ton))
        T.tube([(-13.5, 4.6, 2.2), (-9., 6.6, 1.6), (-4.5, 5.2, 1.)], (1.5, 2.1, 1.9)); T.tube([(-14.5, 3.4, -1.6), (-10.5, 5.4, -2.), (-5, 4.6, -1.8)], (1.4, 1.9, 1.9))   # les genoux, l'un devant l'autre
        for z0 in (2.6, -.6): T.boule((-20.2, 1.5, z0), (1.5, 1.7, 1.2)); [T.boule((-21.2, .8+.2*k, z0-.8+.55*k), .45) for k in range(4)]   # les pieds
        # la nappe du drape retombe sur le devant du couvercle
        m = (Z > 4.2) & (Z < 6.6+.35*tri(X*1.5)) & (X > -13.5+.4*Y) & (X < -3.4) & (Y < 1.6+.5*tri(X*1.5)) & (Y > 0); T.H |= m; T.ton = np.where(m & (tri(X*1.5) < -.2), .80, T.ton)
        # le torse : le ventre, les cotes, la poitrine tournee vers celui qui regarde
        T.boule((4.4, 3.9, .3), (3.6, 3.4, 4.1)); T.boule((8.6, 4.9, .2), (4.3, 4.1, 4.4)); T.boule((8.9, 6.6, 2.5), (2.1, 1.9, 2.1)); T.boule((9.9, 4.4, 3.4), (2.1, 1.9, 1.6)); [T.boite((4.6+.95*k, 4.9-.1*k, 3.3), np.eye(3), (-.24, -1.7, 0), (.24, 1.7, 1.4), False) for k in range(-1, 2)]
        m = np.abs((Y-4.6)-(X-7.)*-.75) < 1.0; q = T.H & m & (X > 1) & (X < 9.) & (Z > 1.2); T.ton = np.where(q & (tri((Y+X*.75)*3.4) < 0), .76, T.ton)   # un pan du drape en travers
        T.tube([(1.0, 6.6, -1.6), (4.0, 6.2, 3.2), (7.6, 3.2, 4.6), (9.5, 1., 4.8)], (1.3, 1.25, 1.2, 1.0))
        # le bras droit : l'epaule, le coude vers nous, la main sur la hanche
        T.boule((8.0, 7.9, 1.2), (2.3, 2.1, 2.3)); T.tube([(8.0, 7.7, 1.8), (5.6, 6.8, 3.6), (4.4, 6.0, 4.2)], (1.95, 1.8, 1.7)); T.tube([(4.4, 6.0, 4.2), (1.2, 5.6, 3.4), (-1.4, 5.5, 2.4)], (1.65, 1.45, 1.2)); T.boule((-2.8, 5.5, 2.0), (1.9, .95, 1.7))
        for k in range(4): T.tube([(-3.4, 5.9, .6+k*.98), (-4.9, 5.7, .6+k*1.05), (-6.1, 5.1, .7+k*1.1)], (.55, .52, .42)); T.ton = np.where((X < -3.6) & (X > -6.6) & (Y > 4.8) & (np.abs(Z-1.1-k*1.05) < .2), .66, T.ton)
        T.tube([(-2.0, 5.5, 3.6), (-3.0, 4.9, 4.6), (-4.2, 4.3, 4.9)], (.55, .5, .4)); T.ton = np.where((np.abs(X+1.2) < .3) & (Y > 4.4) & (Z > 1) & (Y < 7.), .78, T.ton)
        # le bras gauche : l'epaule derriere, le coude au bord du couvercle, la main qui pend devant
        T.boule((13.6, 4.2, -.6), (3.0, 2.9, 3.0)); T.tube([(14.2, 4.2, -.4), (18.2, 2.8, .8), (19.6, 2.0, 1.8)], (2.2, 2.0, 1.75)); T.tube([(19.6, 2.0, 1.8), (17.2, 1.7, 4.2), (14.8, 1.5, 5.4)], (1.75, 1.5, 1.2)); T.boule((13.4, 1.4, 5.8), (1.7, .95, 1.5))
        for k in range(4): T.tube([(13.9-.95*k*.9, 1.7, 6.3+.1*k), (13.5-.95*k*.95, 1.3, 7.7), (13.4-.95*k, .2, 8.4), (13.4-.95*k, -.6, 8.5)], (.52, .5, .45, .4))
        T.tube([(14.8, 1.5, 6.3), (15.4, 1.1, 7.2)], (.5, .4))
        T.tube([(10.4, 6.4, .2), (12.4, 8.6, .2)], (2.4, 2.3))   # le cou
    sculpte(s, f); L = relief(s, TETE, 6.35, 7.35, 1.05, lambda j: 11 if j < 13 else 4, .38); 
    s.A[L] = MOUSSE
    return fin(s, .16, [(-9.4, -1., 2., .7, (0, -1))])
TETE = ["...2h22h2h2...", "..3h33h33h33..", ".h33h33h33h33.", "LMLLMLLLLMLLML", "MLLMLLMMLLMLLM", "h3222222222 23h".replace(" ", ""), "4h34444444434h", "h43aaa44aaa34h", "4h3bbb44bbb3h4", "h43333355333h4", "4h333g66g333h4", "h4d45566554d4h", "4d5555cc5555d4", "44d55d44d55d44", ".45d5d56d5d54.", ".4d5d5d5d5d5d.", "..5d5d6d5d5d..", "..d5d5d6d5d5..", "...d5d6d5d5...", "....5d6d5d....", ".....d6d5....."]
PROF = {"a": (1, .34), "b": (2, 1.12), "c": (2, .30), "d": (4, .56), "L": (5, 1.), "M": (4, .62), "h": (4, .74), "g": (4, .60), "n": (8, .34)}
def relief(s, G, x0, y1, z0, fond, biais=0.):
    """Pose un visage dessine : chaque signe donne l'avancee (en quarts de bloc) et le ton ; x0 : son milieu, y1 : le haut, z0 : le plan du fond ; fond(rang) : l'epaisseur derriere ; biais : il penche d'autant de quarts par rang."""
    lo = s.lo; n = s.A.shape; L = np.zeros(n, bool); w = len(G[0]); kz = int(round((z0-lo[2])*Q4)); m = len(G)//2
    for j, l in enumerate(G):
        y = int(round((y1-lo[1])*Q4))-1-j; d = int(round((m-j)*biais)); ep = fond(j)
        for i, c in enumerate(l):
            if c == ".": continue
            x = int(round((x0-lo[0])*Q4-w/2))+i+d; av, ton = PROF.get(c, (int(c) if c.isdigit() else 0, 1.)); bord = min(i-(len(l)-len(l.lstrip("."))), len(l.rstrip("."))-1-i); e = max(1, ep-(2 if bord == 0 else 1 if bord == 1 else 0))
            if not (0 <= x < n[0] and 0 <= y < n[1]): continue
            s.A[x, y, max(0, kz-e):kz+av] = BOIS; s.g_[x, y, max(0, kz-e):kz+av] = ton if av < 5 or c in "dL" else 1.03; s.A[x, y, kz+av:min(n[2], kz+10)] = 0
            if c in "LM": L[x, y, max(0, kz-e):kz+av] = True
    return L
def sorted_(x0, x1, y0, y1, z0, z1): return (min(x0, x1), y0, z0), (max(x0, x1), y1, z1)
LION = ["..34......43..", ".445hh55hh544.", "4h5666gg6665h4", "h46777gg77764h", "4h7aaa66aaa7h4", "h46a7a66a7a64h", "4hg66677666gh4", "h457n8888n754h", "4h588899888 5h4".replace(" ", ""), "h4g888gg888g4h", "4h8fccccccf8h4", "h48fc7cc7cf84h", "4h58fccccf85h4", "h4577777777754h"[:10]+"754h", ".h4566gg6654h.", "...h455554h..."]
PROF.update({"e": (6, .22), "f": (9, 1.15)}); 
def lion():
    """Le lion gardien, assis sur son socle a vagues : la criniere en boucles, la gueule ouverte, la queue en flamme."""
    s = Piece((-3, 0, -3), (4, 11, 4), 403); x, y, z = s.x-.5, s.y, s.z-.5; b = np.maximum(np.abs(x), np.abs(z))
    for r, y0, y1 in ((2.75, 0, .75), (2.5, .75, 1.25), (2.25, 1.25, 4.25), (2.5, 4., 4.5), (2.75, 4.5, 5.)): s.met((b < r) & (y > y0) & (y < y1))
    for u, w in ((x, np.abs(z)), (z, np.abs(x))): f = (w > 2.) & (w < 2.25) & (np.abs(u) < 1.9) & (y > 1.75) & (y < 3.5); s.g_[(w > 2.) & (w < 2.25) & (np.abs(u) < 2) & (y > 1.5) & (y < 3.75)] = .94; motif(s, u+2., y-1.75, f, ECAILLES)
    def g(T):
        o = np.array((1., 10., .8)); B = lambda p, r, **k: T.boule(o+np.array(p, float), r, **k); T_ = lambda L, r: T.tube([o+np.array(p, float) for p in L], r); C = lambda p, a, b, plus=True: T.boite(o+np.array(p, float), np.eye(3), a, b, plus)
        B((0, 2.1, -2.6), (3.0, 2.5, 2.6)); [B((q*2.3, 1.7, -1.8), (1.35, 1.9, 2.1)) for q in (1, -1)]; [C((q*2.4, 0, -.4), (-.9, 0, -1.4), (.9, 1.0, 1.6)) for q in (1, -1)]   # la croupe, les pattes arriere
        T_([(0, 2.6, -2.4), (0, 4.6, -.4), (0, 5.6, .8)], (2.5, 2.4, 2.1)); [C((q*1.3, 0, 1.3), (-.75, 0, -.8), (.75, 4.4, .75)) for q in (1, -1)]; [C((q*1.35, 0, 1.6), (-.9, 0, -.6), (.9, .95, 1.7)) for q in (1, -1)]; [T.ton.__setitem__((np.abs(T.P[..., 0]-1-q*1.35-k*.6) < .13) & (T.P[..., 1] < 10.9) & (T.P[..., 1] > 10) & (T.P[..., 2] > 3.2), .6) for q in (1, -1) for k in (-.5, .5)]
        B((0, 7.3, .3), (2.3, 2.1, 2.2))
        for a in range(9):   # la criniere
            t = np.radians(-110+a*27.5); B((np.sin(t)*2.55, 7.3+np.cos(t)*2.2, .1), .95); B((np.sin(t)*2.75, 6.6+np.cos(t)*2.5, -1.2), 1.05)
        for q in (1, -1): [B((q*(2.2-.25*k), 5.6-1.05*k, 1.1+.2*k), .85) for k in range(3)]
        [B((0, 5.1-.95*k, 2.4), .75) for k in range(2)]; T_([(0, 2.2, -4.7), (0, 4.6, -5.0), (0, 6.6, -4.4), (0, 8.0, -4.8)], (1.0, 1.25, 1.0, .5)); [B((q*1.0, 4.2+.9*q, -4.9), .85) for q in (1, -1)]
    sculpte(s, g); relief(s, LION, .5, 10.4, .85, lambda j: (4, 6, 7, 8, 8, 8, 8, 8, 8, 8, 8, 7, 7, 6, 5, 4)[j])
    i, j, k = np.indices(s.A.shape); y, z = s.y, s.z; m = (y > 6.6) & (z < .9) & (s.A > 0); c = ((i//2+j//2+k//2) % 2 == 0); s.g_[m] = np.where(c, 1.04, .84)[m]; peau = m & (nd.convolve((s.A > 0).astype(np.int16), np.ones((3, 3, 3), np.int16), mode="constant") < 20); s.A[peau & ~c & ((i+j//2) % 2 == 0)] = 0   # la criniere en boucles
    return fin(s, .12, [(1.8, -1.2, 3., .6, (1, 0))])
def pile():
    """Un pilier du portail : une base, un fut droit, et des gradins qui s'avancent vers l'interieur (vers -x) pour porter le linteau."""
    s = Piece((-4, 0, -2), (4, 13, 3), 404); x, y, z = s.x-.5, s.y, s.z-.5; b = np.abs(z)
    for x0, x1, pr, y0, y1 in ((-1.75, 1.75, 1.75, 0, .75), (-1.5, 1.5, 1.5, .75, 1.25), (-1.25, 1.25, 1.25, 1.25, 12.), (-1.5, 1.5, 1.5, 8., 8.5), (-2., 1.25, 1.25, 8.5, 12), (-2.75, 1.25, 1.25, 9.5, 12), (-3.5, 1.25, 1.25, 10.5, 12), (-4.25, 1.5, 1.5, 11.5, 12)): s.met((x > x0) & (x < x1) & (b < pr) & (y > y0) & (y < y1))
    s.g_[(np.abs(y % 2-.125) < .13) & (y > 1.3) & (y < 11.5)] *= .82; f = (np.abs(x) < 1.) & (b < 1.25) & (b > 1.) & (y > 2) & (y < 7.75); s.g_[f] *= .94; motif(s, x+.625, y-4., f, RAMEAU, INC, False); s.ote((x > 1.) & (z > .7) & (y > 2.2) & (y < 3.3) & (s.h < .8)); return fin(s, .6, [(1.4, 1.4, 6, .7, (0, 1)), (-1., 1.4, 3, .5, (0, 1))])
def frise():
    """Le linteau du portail : l'architrave, la grande frise sarcelle, la corniche."""
    s = Piece((-10, 0, -2), (10, 5, 3), 405); x, y, z = s.x, s.y, s.z-.5; a, b = np.abs(x), np.abs(z); s.met((a < 9.5) & (b < 1.25) & (y < 3.25)); s.met((a < 9.75) & (b < 1.5) & (y > .5) & (y < .75)); s.met((a < 9.75) & (b < 1.5) & (y > 3) & (y < 3.5)); s.met((a < 10.) & (b < 2.) & (y > 3.5) & (y < 4.) & ~((b > 1.5) & (s.h < .10))); s.met((a < 10) & (b < 1.5) & (y > 4) & (y < 4.25))
    f = (b > 1.) & (b < 1.25) & (y > .75) & (y < 3.) & (a < 9.4); motif(s, x+10, y-1., f & (y > 1) & (y < 2.75), CLE); m = f & ((y < 1.) | (y > 2.75)); s.A[m] = INC; s.g_[m] = 1; s.g_[(y < .5) & (np.abs((x % 4)-2) < .13)] *= .75; s.g_[(y > 3.75) & (np.abs((x % 1.5)-.7) < .13)] *= .85; s.ote((x > 6.5) & (x < 7.6) & (y > 3.4+.5*np.floor(s.h*2)) & (z > .5)); return fin(s, .8, [(-6, 1.6, 4, .9, (0, 1)), (-1.5, 1.6, 2.5, .6, (0, 1)), (5, 1.6, 4.6, .9, (0, 1))])
def fronton():
    """Le fronton brise : deux versants a gradins ; une breche pres du faite, et le morceau de droite a glisse."""
    s = Piece((-12, 0, -2), (13, 8, 3), 406); x, y, z = s.x, s.y, s.z-.5; b = np.abs(z)
    for cote in (0, 1):
        xx, yy = (x, y) if not cote else (x-.6, y+.55); h = np.floor(((11.5-np.abs(xx))*.40+.2)*4)/4; ici = (yy > 0) & (xx < 2.6-.7*np.floor(yy)+.9*np.floor(s.h*3)/3) if not cote else (y > 0) & (yy > 0) & (xx > 4.3+.5*np.floor(yy)-.8*np.floor(s.h*3)/3); ici &= np.abs(xx) < 11.4
        s.met(ici & (yy < h) & (b < .9)); c = ici & (yy > h-.75) & (yy < h+.75); s.met(c & (b < 1.5)); s.met(ici & (yy > h+.5) & (yy < h+1.) & (b < 1.75) & (s.h > .12)); s.g_[c & (yy < h-.5) & (b > 1)] = .8; s.g_[ici & (yy < h-.75) & (b < .9) & ((np.abs(yy % 1-.125) < .13) | (np.abs((xx+(np.floor(yy) % 2)*.9) % 1.8-.125) < .13))] *= .84; s.g_[c & (np.abs((xx % 1.5)-.125) < .13)] *= .85
    k = np.hypot(x, y-2.2); s.A[(k < 1.) & (k > .7) & (b > .65) & (b < .9) & (s.A > 0)] = INC; s.met((np.abs(x+11.) < .5) & (b < 1.) & (y < 2.) & (y > .5)); return fin(s, .95, [(-8, 1.6, 3, .7, (0, 1)), (9.6, 1.6, 4, .9, (0, 1)), (-2.4, 1., 3, .7, (0, 1))])
def socle():
    """Un de de pierre a frise sarcelle, pour porter une vasque."""
    s = Piece((-1, 0, -1), (2, 3, 2), 407); x, y, z = s.x-.5, s.y, s.z-.5; b = np.maximum(np.abs(x), np.abs(z)); s.met((b < 1.5) & (y < .5)); s.met((b < 1.25) & (y < 2.5)); s.met((b < 1.5) & (y > 2.25) & (y < 2.75))
    for u, w in ((x, np.abs(z)), (z, np.abs(x))): f = (w > 1.) & (w < 1.25) & (np.abs(u) < 1.); motif(s, u+1., y-.5, f, CLE)
    return fin(s, .5)
# ================================================================ le bronze, la terre cuite, le bois, les racines
def bronze(lo, hi, g): s = Piece(lo, hi, g, "cube_bronze"); return s
def coupe(s, x, y, z, R, h, foot=.0, rebord=.25):
    """Une coupe tournee : pleine dehors, creuse dedans, un rebord, une frise sombre."""
    q = np.hypot(x, z); r = R*np.sqrt(np.clip(1-(1-np.clip(y/h, 0, 1))**2.2, 0, 1)); m = (y > 0) & (y < h); s.met(m & (q < np.maximum(r, .5))); s.met((y > h-rebord) & (y < h) & (q < R+.25)); s.ote((y > h*.55) & (q < R-.25)); t = np.arctan2(z, x); f = m & (y > h*.34) & (y < h-rebord) & (q > R-.55); s.g_[f & ((np.floor((t+np.pi)*R*2.) % 2 == 0) ^ (y > h*.34+.25))] = .58; s.g_[(y > h-rebord) & (y < h) & (q > R-.1)] = 1.15
def charbons(s, x, y, z, R, y0):
    q = np.hypot(x, z); m = (q < R) & (y > y0-.5) & (y < y0+.25+.5*np.floor(s.h*3)/2*(q < R*.8)+.4*(q < R*.45)); s.A[m] = FLEUR; s.g_[m] = .75+.5*s.h[m]
def vasque():
    """La grande vasque de bronze posee sur son socle : le charbon y est froid."""
    s = bronze((-2, 0, -2), (3, 3, 3), 411); x, y, z = s.x-.5, s.y, s.z-.5; q = np.hypot(x, z); s.met((q < .9) & (y < .25)); s.met((q < .5) & (y < .5)); coupe(s, x, y-.4, z, 1.5, 1.35); charbons(s, x, y, z, 1.25, 1.6); a = np.abs(x); [s.met((np.abs(z) < .25) & (a > 1.6) & (a < 2.25) & (y > 1.) & (y < 2.1) & ~((a < 2.) & (y > 1.25) & (y < 1.85)))]; return s.finir(-3., (), 0.)
def pendue():
    """La vasque pendue : trois chaines qui se rejoignent, un crochet."""
    s = bronze((-1, 0, -1), (2, 6, 2), 412); x, y, z = s.x-.5, s.y, s.z-.5; q = np.hypot(x, z); s.met((q < .3) & (y < .25)); coupe(s, x, y-.2, z, 1.15, 1.05); charbons(s, x, y, z, .95, 1.1)
    for t in (90, 210, 330): t = np.radians(t); k = np.clip((y-1.2)/2.6, 0, 1); d = np.hypot(x-1.2*(1-k)*np.cos(t), z-1.2*(1-k)*np.sin(t)); s.met((d < .22+.10*(np.floor(y*4) % 2)) & (y > 1.1) & (y < 3.9), ton=1.1)
    s.met((q < .42) & (y > 3.7) & (y < 4.1)); s.met((np.maximum(np.abs(x), np.abs(z)) < .15+.13*(np.floor(y*4) % 2)) & (y > 4) & (y < 6)); return s.finir(-3., (), 0.)
def encens():
    """Le brule-parfum a trois pieds, deux anses droites, trois batons d'encens eteints."""
    s = bronze((-1, 0, -1), (2, 4, 2), 413); x, y, z = s.x-.5, s.y, s.z-.5; q = np.hypot(x, z)
    for t in (90, 210, 330): t = np.radians(t); s.met((np.hypot(x-.85*np.cos(t), z-.85*np.sin(t)) < .32-.05*(y < .5)) & (y < 1.)); s.met((np.hypot(x-.95*np.cos(t), z-.95*np.sin(t)) < .38) & (y < .25))
    r = 1.3*np.sqrt(np.clip(1-((y-1.35)/.85)**2, 0, 1)); s.met((y > .6) & (y < 1.9) & (q < r)); s.met((q < 1.) & (y > 1.75) & (y < 2.)); s.met((q < 1.3) & (y > 2.) & (y < 2.3), ton=1.12); s.ote((q < .85) & (y > 1.9)); m = (q < .85) & (y > 1.8) & (y < 2.05); s.A[m] = FLEUR; t = np.arctan2(z, x); s.g_[(y > 1.1) & (y < 1.6) & (q > .95) & (np.floor((t+np.pi)*2.6) % 2 == 0)] = .60
    a = np.abs(x); s.met((np.abs(z) < .25) & (a > 1.) & (a < 1.45) & (y > 2.2) & (y < 3.1) & ~((a < 1.2) & (y < 2.8) & (y > 2.4))); [s.A.__setitem__((np.abs(x-u) < .13) & (np.abs(z-w) < .13) & (y > 2) & (y < h), FLEUR) for u, w, h in ((-.375, .125, 3.4), (.125, -.375, 3.7), (.375, .375, 3.1))]; return s.finir(-3., (), 0.)
AMP = np.array(((0, .55), (.3, .5), (.5, .75), (1.1, 1.25), (1.8, 1.4), (2.4, 1.15), (2.75, .6), (3.2, .5), (3.35, .8), (3.6, .8), (3.7, .8)))
def poterie(s, h, q, ici, anse=None):
    r = np.interp(h, AMP[:, 0], AMP[:, 1]); m = ici & (h > 0) & (h < 3.6) & (q < r); s.met(m); s.ote(ici & (h > .5) & (q < r-.3)); return m
GREC5 = ["#####.", "#...#.", "#.#.#.", "#.###.", "#.....", "######"]
DENTS = ["########", "#..#..#.", ".#..#..#", "#..#..#.", "########"]
def peint(s, t, h, q, y0=.9):
    """La frise noire de la panse, deux filets, le col et la levre."""
    c = s.A > 0; motif(s, (t+np.pi)*1.27, h-y0, (q > 1.) & (h > y0) & (h < y0+1.25), DENTS); m = c & (((h > 2.75) & (h < 3.05) & (q > .3)) | ((h > .25) & (h < .5) & (q > .35))); s.A[m] = FLEUR
def amphore():
    """Une grande jarre peinte a la grecque."""
    s = Piece((-1, 0, -1), (2, 4, 2), 414, "cube_poterie"); x, y, z = s.x-.5, s.y, s.z-.5; q = np.hypot(x, z); poterie(s, y, q, True); a = np.abs(x); s.met((np.abs(z) < .2) & (a > .5) & (a < 1.4) & (y > 2.2) & (y < 3.3) & ~((a < 1.15) & (y < 3.) & (y > 1.))); peint(s, np.arctan2(z, x), y, q); return s.finir(-3., (), 0.)
def amphore_brisee():
    """La meme, couchee et crevee, ses tessons autour."""
    s = Piece((-3, 0, -2), (4, 3, 4), 415, "cube_poterie"); d = unit((.86, .06, .50)); u = unit(np.cross(d, (0, 1, 0))); w = np.cross(u, d); p = np.stack([s.x+2.1, s.y-1.3, s.z+.6], -1); h, a, b = p@d, p@u, p@w; q = np.hypot(a, b); t = np.arctan2(b, a); r = np.interp(3.6-h, AMP[:, 0], AMP[:, 1]); m = (h > 0) & (h < 3.3) & (q < r); s.met(m); trou = (h > 1.35) & (b > .1-.35*(h-1.35)+.4*np.sin(t*4)) & (a > -.9); s.ote((h > .4) & (h < 3.1) & (q < r-.3)); s.ote(trou & (h > 1.2)); s.ote((h > 2.75+.4*np.floor(s.h*2))); peint(s, t, 3.6-h, q)
    for c, r_, e in (((1.7, .15, 1.9), (0, 20, 8), (.5, .15, .4)), ((2.8, .15, 1.2), (0, 60, -6), (.4, .15, .3)), ((.4, .15, 2.6), (0, -30, 0), (.35, .15, .45)), ((2.4, .15, 2.8), (0, 10, 5), (.3, .15, .3))): s.bloc(c, tourne(*r_), e)
    s.ote(s.y < 0); return s.finir(-3., (), 0.)
def aile():
    """L'aile du toit : une croupe de tuiles turquoise dont le coin se releve, portee par des consoles rouges. Elle part du portail (x = 0) vers +x ; l'avant-toit est vers +z."""
    s = Piece((0, 0, -4), (10, 6, 5), 416, "cube_poutre"); x, y, z = s.x, s.y, s.z-.5; ex, ez = 9.-x, 4.-np.abs(z)*1.; e = np.minimum(ex, ez); coin = np.clip(1-np.hypot(np.maximum(0, ex), np.maximum(0, ez))/4.2, 0, 1)**1.6*1.3; toit = 2.5+coin+.42*e+.045*e*e; long = np.where(ex < ez, z, x); cote = np.floor(long*4) % 3 == 0; arete = np.abs(ex-ez) < .3; bas_ = np.floor((toit-.5)*4)/4; hau = np.floor((toit+.25*cote+.5*arete)*4)/4; m = (e > 0) & (x > 0) & (y > bas_) & (y < hau); s.A[m] = FLEUR; s.g_[m] = np.where(cote | arete, 1.08, .84)[m]; s.g_[m & (e < .3)] = 1.15
    m = (e > .3) & (y > bas_-.3) & (y < bas_); s.met(m, ton=.85); faite = (np.abs(z) < .5) & (x < 5.6) & (y > toit) & (y < toit+.6); s.A[faite] = FLEUR; s.g_[faite] = 1.12
    for y0, y1, lx, lz in ((1.7, 2.3, 7.6, 2.9), (1.0, 1.6, 5.6, 2.1), (.3, .9, 3.6, 1.4)):   # les consoles, en trois rangs
        k = (x < lx) & (np.abs(z) < lz); s.met(k & (y > y0+.3) & (y < y1+.15) & ((np.abs(z) > lz-.5) | (x > lx-.5) | (np.abs(z) < .3))); s.met(k & (y > y0-.3) & (y < y0+.35) & (np.floor(x*2) % 3 == 0) & (np.floor((np.abs(z)+.01)*2) % 3 == 0), ton=1.1); s.g_[k & (y > y0+.3) & (y < y1+.15) & (x > lx-.3)] = 1.2
    s.met((x < 9.) & (x > 7.2) & (np.abs(np.abs(z)-3.4+(9-x)*.0) < .2) & (y > 2.2+coin) & (y < 2.6+coin)); s.met((x < 1.) & (np.abs(z) < 1.) & (y < 3)); return s.finir(.25, [(3, 3.6, 2.4, .6, (0, 1))], 0.)
def racines(g, L, lo, hi):
    s = Piece(lo, hi, g, "cube_racine")
    def f(T):
        from sculpte import spline
        for pts, r in L:
            p = spline(np.array(pts, float)*2, .4); T.tube(p, np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(r)), r)*2 if len(r) > 1 else r)
        T.ton = np.where((np.floor(T.P[..., 1]*1.1+T.P[..., 0]*.7) % 3 == 0), .80, T.ton)
    sculpte(s, f); return s.finir(.35, (), 0.)
def racine_a(): return racines(421, [([(9.5, 13.5, -2), (7, 12, 0), (4.5, 11.6, .6), (2, 9.4, .4), (.8, 6.4, .8), (-.8, 3.6, 1.2), (-2.5, .6, 1.4)], (1.1, 1.05, .95, .85, .72, .55, .35)), ([(7, 12, 0), (6.6, 8.6, 1.), (5, 5.4, 1.4), (4.6, 2.2, 1.), (3, -.4, 1.6)], (.8, .7, .62, .5, .3)), ([(4.5, 11.6, .6), (0, 12.4, 1.2), (-3.4, 11.2, 1.4), (-5., 8.4, 1.2)], (.6, .5, .38, .2)), ([(5, 5.4, 1.4), (7.4, 3.2, 1.6), (8.2, .2, 1.8)], (.45, .4, .25)), ([(.8, 6.4, .8), (2.4, 3.8, 1.8), (1.4, .8, 2.2)], (.4, .34, .2))], (-6, 0, -3), (11, 15, 4))
def racine_b(): return racines(422, [([(-1, 12.5, -1), (0, 10, .4), (1.4, 7, .6), (.6, 4, 1.), (1.6, .2, 1.4)], (.9, .8, .68, .5, .3)), ([(0, 10, .4), (-2.4, 7.6, .8), (-2.8, 4.4, 1.2), (-4, 1.6, 1.4)], (.6, .5, .38, .22)), ([(1.4, 7, .6), (4, 6, 1.), (4.6, 2.8, 1.4), (6, .4, 1.6)], (.5, .45, .35, .2))], (-5, 0, -2), (8, 14, 3))
TOUT = {"rui_roi_"+n: f for n, f in (("tombe", tombe), ("gisant", gisant), ("lion", lion), ("lion_m", miroir(lion)), ("pile", pile), ("pile_m", miroir(pile)), ("frise", frise), ("fronton", fronton), ("socle", socle), ("vasque", vasque), ("pendue", pendue), ("encens", encens), ("amphore", amphore), ("amphore_brisee", amphore_brisee), ("aile", aile), ("aile_m", miroir(aile)), ("racine_a", racine_a), ("racine_b", racine_b))}
def QUATRE(n): n = n[8:]; return "cube_charbon" if n in ("vasque", "pendue", "encens") else "cube_noir" if n[:7] == "amphore" else "cube_tuile" if n[:4] == "aile" else "cube_sarcelle"
