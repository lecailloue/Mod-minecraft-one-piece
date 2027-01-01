"""Le roi dechu : le boss du vieux chateau de l'ile d'automne. Couronne dentelee, barbe et cheveux de cendre, armure sombre ourlee d'or en marches, une cape rouge en lambeaux plus large que lui, et sa grande epee fendue. Mesures prises sur les planches du joueur.
L'unite : il en fait quatre-vingt-seize, du talon au bas de la couronne ; il regarde z+, sa droite vers x-. Usage : python3 tools/vege/roi.py --vue ; les gestes : roi_gestes.py ; le dessin : client/RoiRenderer."""
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from geolier import *
from minier import octo, bise
ABR = 7.
def le_bras(s, d, x=0., z=0.):   # un point du bras : d, la distance a l'epaule le long du bras ; x, vers le dehors
    return V3(s*18.4, 77.5, -.5)+rot(0, 0, s*ABR)@V3(s*x, -d, z)
P_ = lambda s, d, x=0., z=0.: tuple(float(v) for v in le_bras(s, d, x, z))
OSC = {"bassin": (None, (0, 54, 0)), "torse": ("bassin", (0, 61, 0)), "tete": ("torse", (0, 84, 0)), "yeux": ("tete", (0, 94, 5)), "couronne": ("tete", (0, 96, 0)),
       "pagne": ("bassin", (0, 60, 9)), "pagne_b": ("pagne", (0, 42, 10)), "cape_a": ("torse", (0, 82, -8)), "cape_b": ("cape_a", (0, 62, -16)), "cape_c": ("cape_b", (0, 41, -23)), "cape_d": ("cape_c", (0, 20, -30)),
       **{k+"_"+l: v for l, s in (("d", -1), ("g", 1)) for k, v in {"bras": ("torse", P_(s, 0)), "avant": ("bras_"+l, P_(s, 15.5)), "main": ("avant_"+l, P_(s, 29)), "doigts": ("main_"+l, P_(s, 35.8, 2.5)), "bouts": ("doigts_"+l, P_(s, 39.8, 2.5)), "pouce": ("main_"+l, P_(s, 31, -2.0, 4.4)),
          "cuisse": ("bassin", (s*7.6, 52, 0)), "tibia": ("cuisse_"+l, (s*9.6, 29.5, .6)), "pied": ("tibia_"+l, (s*10.4, 9, -1))}.items()}, "pioche": ("main_g", P_(1, 33.6, -2.6, 0))}
# ------------------------------------------------------------------ les matieres
PL, PL2, PL3 = V3(91, 78, 86), V3(66, 55, 63), V3(116, 102, 110); M1, M2, M3 = fer(PL, .40, False, .20, .8), fer(PL2, .26, False, .16, .5), fer(PL3, .36, False, .14, .8)
OR_, OR2 = dore(V3(232, 158, 48)), dore(V3(196, 124, 34)); CEN, CEN2, CEN3 = V3(190, 169, 169), V3(160, 139, 141), V3(128, 108, 112); MAIN_, MAIN2 = fer(CEN, .22, False, .04, .5), fer(CEN2, .22, False, .05, .4); BOTTE, BOTTE2 = fer(V3(148, 134, 141), .30, False, .12, .8), fer(V3(112, 99, 107), .30, False, .14, .6)
RO1, RO2, RO3, RO4 = drap(V3(222, 36, 48), .20, bord=.26), drap(V3(202, 30, 42), .22, bord=.24), drap(V3(178, 24, 38), .22, bord=.22), drap(V3(104, 14, 28), .20, bord=.08); PEAU_R = chair(V3(166, 132, 126), .05)
def cheveu(c, g=0):
    """Une meche : des fils qui descendent, le bout use."""
    c = np.asarray(c, float); return lambda S: base(S, c)*(1+.16*brume(S.X*V3(1.9, .16, 1.9), 1., g+1)+.07*brume(S.X, 1.3, 3)+.16*(S.b/max(S.h, 1e-6)-.45)+.20*np.clip(1.25-S.bd, 0, 1))[..., None]
def rubis(S):   # une pierre taillee : la lumiere vient d'en haut a gauche, chaque pan a la sienne
    t = float(un(S.N.reshape(-1, 3).mean(0))@un(V3(-.5, .9, .6))); k = np.clip(S.b/max(S.h, 1e-6), 0, 1)[..., None]; c = V3(120, 8, 26)+(V3(244, 62, 74)-V3(120, 8, 26))*np.clip(.5+.62*t, 0, 1); return c*(1-.22*k)+V3(255, 190, 190)*(.30*k**3*(t > .1)+.25*np.clip(1.0-S.bd, 0, 1)[..., None]*(t > 0))
def joyau(C, c, l, R=None, e=1.9, h=None):
    """Un rubis en pointe de diamant ; c : le milieu de sa base, il regarde z+ (tourne par R)."""
    R = np.eye(3) if R is None else rot(*R) if np.ndim(R) == 1 else R; c = V3(*c); h = h or l; n0 = len(C.R); q = [c+R@V3(x*l/2, y*h/2, 0) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; k = .30; t = [c+R@V3(x*l/2*k, y*h/2*k, e) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    for i in range(4): C.plan(q[i], q[(i+1) % 4], t[(i+1) % 4], t[i], rubis, 5.)
    C.plan(*t, rubis, 5.); brille(C, n0)
def or_bloc(C, c, d, R=None, haut=(.94, .90), m=None, **k): bloc(C, c, d, m or OR_, R, haut, **k)
def croix(C, c, l, h, R=None, gem=2.6):
    """Le losange d'or en marches, et sa croix de rubis."""
    R = np.eye(3) if R is None else rot(*R) if np.ndim(R) == 1 else R; o = V3(*c); q = lambda x, y, z: o+R@V3(x, y, z)
    for w, k, z in ((1., .36, 0), (.66, .62, .05), (.40, .84, .1)): bloc(C, q(0, 0, z), (l*w, h*k, 2.6), OR_, R, (.97, .8))
    for s in (1, -1): hexa(C, lambda x, y, z: q(x*l*.20*(.06 if y*s > 0 else 1), s*(h*.42+(h*.13 if y*s > 0 else -.1)), z*(.6 if y*s > 0 else 1.2)+.1), OR_)
    bloc(C, q(0, 0, 1.25), (l*.56, h*.40, 1.0), OR2, R); n0 = len(C.R); bloc(C, q(0, 0, 1.9), (gem*.52, gem*1.75, 1.5), rubis, R, (.7, .8)); bloc(C, q(0, .1, 1.9), (gem*1.45, gem*.52, 1.3), rubis, R, (.9, .8)); brille(C, n0)
# ------------------------------------------------------------------ la tete
def tete(C):
    C.os("tete"); octo(C, (0, 83, -.6), (9.6, 8, 10), None, M2, 2.4, 2.4); bloc(C, (0, 91.2, -.3), (10.6, 11.4, 11.4), PEAU_R); z = 5.5
    # le front, les sourcils fronces, le nez, les pommettes
    bloc(C, (0, 96, z-.3), (9.6, 2.2, 1.6), MAIN2)
    for s in (-1, 1):
        bloc(C, (s*2.75, 95.5, z+.55), (4.7, 1.5, 1.9), cheveu(CEN), (0, 0, s*15), (.96, .85), res=6.); bloc(C, (s*3.0, 92.2, z-.05), (3.4, 2.2, 1.2), PEAU_R, (0, s*6, s*8), (.94, .6), res=6.); bloc(C, (s*4.9, 92.6, z-1.3), (1.5, 6.2, 2.4), chair(V3(136, 104, 102), .03)); bloc(C, (s*2.55, 93.95, z-.15), (3.3, 1.5, .9), uni((46, 26, 26)))
        C.os("yeux"); n0 = len(C.R); bloc(C, (s*2.55, 93.9, z+.02), (2.5, 1.05, .9), lambda S: base(S, (255, 158, 12))+np.array((0, 84, 110))*np.clip(1-np.hypot(S.a/.95, (S.b-S.h/2)/.5), 0, 1)[..., None], (0, 0, s*7), sans="r"); brille(C, n0); C.os("tete")
    bloc(C, (0, 93.5, z+.8), (1.5, 3.6, 1.7), PEAU_R, None, (.8, .5), (0, -.3), res=6.); bloc(C, (0, 91.2, z+1.25), (2.5, 1.9, 2.3), PEAU_R, None, (.66, .6), (0, -.2), res=6.)
    # la moustache en arche, la bouche, la barbe qui descend par marches
    bloc(C, (0, 89.5, z+1.0), (6.6, 1.9, 2.3), cheveu(CEN), None, (.84, .8), res=6.); bloc(C, (0, 88.1, z+.3), (3.0, .9, 1.4), uni((52, 32, 34)))
    for s in (-1, 1): bloc(C, (s*3.5, 88.2, z+.75), (2.1, 3.9, 2.2), cheveu(CEN, 2), (0, 0, s*12), (.9, .85), res=6.); bloc(C, (s*4.5, 85.9, z+.15), (1.5, 3.3, 1.9), cheveu(CEN2, 3), (0, 0, s*7), res=6.); bloc(C, (s*2.6, 84.6, z+.35), (1.5, 4.6, 2.1), cheveu(CEN2, 4), None, res=6.)
    bloc(C, (0, 85.4, z+.75), (4.4, 5.4, 2.7), cheveu(CEN), (-3, 0, 0), (1.06, .9), res=6.); bloc(C, (.2, 82.4, z+1.0), (3.1, 2.6, 2.4), cheveu(CEN, 5), (-4, 0, 0), res=6.); bloc(C, (-.2, 80.6, z+1.1), (1.9, 1.9, 2.0), cheveu(CEN, 6), (-4, 0, 0), (1.1, 1.05), res=6.)
    # les cheveux : des meches qui s'ecartent en descendant, en deux rangs
    r = np.random.default_rng(6)
    for s in (-1, 1):
        for i, (x, z_, h, a, w) in enumerate(((5.3, 4.9, 13.6, 7, 2.1), (6.5, 3.2, 10.6, 13, 2.3), (7.1, 1.0, 12.6, 15, 2.5), (7.3, -1.4, 9.8, 18, 2.5), (7.2, -3.8, 12.4, 18, 2.6), (6.4, -6.0, 10.8, 15, 2.6))): bloc(C, V3(s*x, 96.4, z_)+rot(0, 0, s*a)@V3(0, -h/2, 0), (1.9, h, w), cheveu((CEN, CEN2, CEN)[i % 3], i), (0, s*(0 if i else 20), s*a), (.84, .96))
        for i, (x, z_, h, a) in enumerate(((8.1, 2.0, 7.6, 24), (8.5, -2.6, 8.4, 27), (7.8, -5.6, 7.4, 24))): bloc(C, V3(s*x, 92.6, z_)+rot(0, 0, s*a)@V3(0, -h/2, 0), (1.9, h, 2.3), cheveu(CEN if i % 2 else CEN2, 8+i), (0, 0, s*a), (.8, .9))
    for i, x in enumerate(np.linspace(-6.9, 6.9, 6)): h = (11.4, 12.8, 11.8, 13.2, 12.2, 11.0)[i]; bloc(C, V3(x, 96.6, -6.6)+rot(-12, 0, x*1.1)@V3(0, -h/2, 0), (2.9, h, 2.0), cheveu((CEN, CEN2, CEN3)[i*2 % 3], 12+i), (-12, 0, x*1.1), (.92, .8))
    for i, x in enumerate(np.linspace(-6.4, 6.4, 5)): h = (7.6, 8.8, 7.2, 8.6, 7.8)[i]; bloc(C, V3(x, 91.4, -8.6)+rot(-22, 0, x*1.6)@V3(0, -h/2, 0), (2.9, h, 1.8), cheveu((CEN2, CEN)[i % 2], 20+i), (-22, 0, x*1.6), (.9, .8))
def couronne(C):
    """Un bandeau a fenetres, quatre plaques a rubis, et des dents comme des tours : la plus haute devant."""
    C.os("couronne"); a, b, y0, y1 = 8.9, 8.1, 95.4, 100.6; noir = uni((70, 30, 22)); bloc(C, (0, 99.0, 0), (2*a-2.4, 1.0, 2*b-2.4), RO4)
    for x, z_, w, d in ((0, b-.8, 2*a, 1.6), (0, -b+.8, 2*a, 1.6), (a-.8, 0, 1.6, 2*b-3.2), (-a+.8, 0, 1.6, 2*b-3.2)): [or_bloc(C, (x, y, z_), (w+(.5 if k else 0), h, d+(.5 if k else 0)), None, (1, 1)) for y, h, k in ((y0+.9, 1.8, 1), (y1-.7, 1.4, 1))]; bloc(C, (x, (y0+y1)/2, z_), (w-.2, y1-y0-2.6, d-.6), noir)
    for x in np.linspace(-7.8, 7.8, 7):
        if abs(x) > 2.6: [or_bloc(C, (x, (y0+y1)/2, s*(b-.8)), (1.25, y1-y0-2.4, 1.8), None, (1, 1), OR2) for s in (-1, 1)]
    for z_ in np.linspace(-5.6, 5.6, 5): [or_bloc(C, (s*(a-.8), (y0+y1)/2, z_), (1.8, y1-y0-2.4, 1.25), None, (1, 1), OR2) for s in (-1, 1)]
    for an, r_, k in ((0, b, 1.), (180, b, .92), (90, a, .74), (-90, a, .74)):   # les plaques
        R = rot(0, an, 0); q = lambda x, y, z: V3(0, 98.6, 0)+R@V3(x, y, z+r_); or_bloc(C, q(0, .3*k, .1), (5.6*k, 7.0*k, 1.5), R, (.94, .9)); bloc(C, q(0, .3*k, .7), (3.5*k, 4.7*k, .8), noir, R); joyau(C, q(0, .3*k, .95), 2.7*k, R, 1.0, 3.9*k)
        if abs(an) != 90: or_bloc(C, q(0, 5.2*k, -.5), (3.3*k, 4.4*k, 1.7), R, (.9, .96)); or_bloc(C, q(.2, 9.4*k, -.5), (2.1*k, 5.6*k, 1.6), R, (.94, .96)); or_bloc(C, q(.35, 13.2*k, -.5), (1.35*k, 3.6*k, 1.3), R, (.8, .9))
        else: or_bloc(C, q(0, 5.0*k, -.5), (2.2, 4.6*k, 1.6), R, (.9, .96)); or_bloc(C, q(0, 8.4*k, -.5), (1.4, 4.0*k, 1.3), R, (.86, .9))
    for s in (-1, 1):
        for t in (-1, 1): x, z_ = s*(a-.9), t*(b-.9); or_bloc(C, (x, 102.0, z_), (2.3, 3.6, 2.3), (0, 0, -s*3), (.84, .84)); or_bloc(C, (x+s*.35, 105.2, z_+t*.2), (1.55, 4.0 if t > 0 else 3.4, 1.55), (t*3, 0, -s*5), (.9, .9))
        for t in (-1, 1): x = s*4.9; or_bloc(C, (x, 101.5, t*(b-.9)), (1.7, 2.6, 1.6), None, (.94, .94)); or_bloc(C, (x, 103.3, t*(b-.9)), (1.2, 1.6, 1.2), None, (.9, .9))
# ------------------------------------------------------------------ le corps
def torse(C):
    C.os("torse"); octo(C, (0, 75.2, -.4), (26.4, 13.6, 15.6), None, M1, 5, 4.4, haut=(.86, .84), bas=(.93, .95)); octo(C, (0, 65.0, 0), (21.6, 9.0, 13.8), None, M2, 4.4, 4, haut=(1.06, 1.04))
    for s in (-1, 1): bloc(C, (s*6.1, 75.6, 7.3), (11.2, 9.4, 2.8), M1, (-4, s*9, 0), (.9, .8)); bloc(C, (s*7.4, 69.2, 6.8), (8.6, 4.2, 2.4), M1, (4, s*12, s*6), (.98, .85)); bloc(C, (s*10.6, 67.6, 0), (2.6, 9.6, 11.4), M1, (0, 0, -s*5), (.96, .96)); bloc(C, (s*5.0, 76, -8.0), (9.4, 11, 2.4), M1, (3, -s*6, 0), (.94, .9))
    for i, (y, w) in enumerate(((70.6, 8.4), (67.8, 8.0), (65.2, 8.4))): bloc(C, (0, y, 7.2-.25*i), (w, 2.5, 2.6), M3 if i % 2 == 0 else M1, None, (.92, .84)); [bloc(C, (s*6.8, y-1.1, 6.7-.3*i), (5.4, 2.4, 2.2), M1 if i % 2 == 0 else M2, (0, s*12, s*10), (.95, .84)) for s in (-1, 1)]
    bloc(C, (0, 67, -7.2), (17, 8.6, 2.2), M1, None, (1.02, .9))
    # l'ourlet d'or de la poitrine, en marches, et la croix
    for s in (-1, 1):
        for i, (x, y) in enumerate(((3.5, 74.6), (5.6, 73.0), (7.7, 71.6), (9.8, 70.2), (11.7, 69.0))): or_bloc(C, (s*x, y, 8.6-.52*i), (2.5, 2.1, 1.7), (0, s*(6+4*i), 0), (.98, .84))
    croix(C, (0, 75.4, 9.4), 7.2, 9.6, (-4, 0, 0), 1.9)
    # la ceinture
    octo(C, (0, 63.6, 0), (23.0, 3.4, 15.4), None, M3, 4.4, 4); C.os("bassin"); octo(C, (0, 60.7, 0), (24.0, 2.7, 16.4), None, OR_, 4.4, 4); croix(C, (0, 62.4, 9.2), 9.6, 15.6, None, 3.2)
    # les agrafes de la cape : un carre d'or, un rubis
    C.os("torse")
    for s in (-1, 1):
        R = rot(-6, s*16, -s*3); o = V3(s*10.6, 79.6, 9.2); q = lambda x, y, z: o+R@V3(x, y, z); or_bloc(C, q(0, 0, 0), (8.0, 8.0, 2.4), R, (.96, .9)); bloc(C, q(0, 0, 1.15), (5.7, 5.7, .7), OR2, R); joyau(C, q(0, 0, 1.5), 4.7, R, 2.0); or_bloc(C, q(-s*.4, -6.2, -.5), (2.3, 5.0, 1.5), R, (1, .9)); or_bloc(C, q(-s*.4, -8.6, -.5), (1.5, 1.0, 1.3), R)
def etole(C):
    """Le rouge sur ses epaules : des tuiles d'etoffe qui se chevauchent, du cou vers le dehors."""
    C.os("torse"); k = 0
    for an, r, y, w, h in ((34, 8.6, 82.6, 5.4, 3.8), (62, 9.4, 83.6, 6.0, 4.0), (96, 9.8, 84.2, 6.6, 4.4), (128, 10.0, 84.4, 6.6, 4.6), (160, 10.2, 84.0, 6.8, 5.0),
                           (28, 12.4, 79.6, 4.6, 5.0), (52, 13.8, 82.0, 6.4, 4.8), (78, 15.0, 83.0, 6.8, 5.0), (104, 15.4, 83.0, 6.8, 5.4), (130, 14.2, 82.0, 7.2, 6.0), (158, 12.8, 80.0, 7.4, 6.4),
                           (148, 14.2, 76.6, 6.4, 5.2), (168, 13.6, 75.0, 6.0, 5.6)):
        for s in (-1, 1): A = np.radians(an*s); k += 1; bloc(C, (np.sin(A)*r*1.02, y, np.cos(A)*r*.78-.6), (w, h, 3.2), (RO1, RO2, RO1, RO3)[k % 4], (-16 if an < 120 else -10, np.degrees(np.arctan2(np.sin(A), np.cos(A)*1.15)), s*(k % 3-1)*2.), (.96, .8))
    bloc(C, (0, 79.4, -11.2), (6.8, 6.4, 2.8), RO1, (8, 0, 0), (1, .8)); bloc(C, (0, 73.4, -12.0), (5.8, 5.6, 2.8), RO2, (8, 0, 0), (1, .8))
def bassin(C):
    C.os("bassin"); octo(C, (0, 55, 0), (22.4, 9.6, 15), None, M2, 4.4, 4, bas=(1.1, 1.06))
    # la jupe d'armure, premier rang : elle descend par marches vers le dehors, l'ourlet d'or suit
    def rang(y0, L, z0, ev, sg=1, recul=0.):
        for s in (-1, 1):
            for i, (x0, x1, y1) in enumerate(L):
                f = lambda x, y: (lambda u: V3(s*(x+(y0-y)*ev*(x/12)), y, sg*(z0-recul-.030*x*x+(y0-y)*.17)))(0)
                hexa(C, lambda a, b, c: (f(x1 if a*s > 0 else x0, y0 if b > 0 else y1)+V3(0, 0, (.75 if c > 0 else -.75))) if sg > 0 or 1 else None, M1 if (i+(s > 0)) % 2 else M3, sans="h")
                hexa(C, lambda a, b, c: f(x1+.12 if a*s > 0 else x0-.12, y1+(2.3 if b > 0 else -.3))+V3(0, 0, (1.35 if c > 0 else -1.0)), OR_)
                if i: yy = L[i-1][2]; yy > y1+2.4 and hexa(C, lambda a, b, c: f(x0+(1.1 if a*s > 0 else -.3), yy if b > 0 else y1+2)+V3(0, 0, (1.25 if c > 0 else -.9)), OR_)
    rang(60.4, ((3.0, 6.2, 56.6), (6.2, 9.4, 53.4), (9.4, 12.6, 50.0)), 9.4, .16); rang(60.4, ((0., 4.4, 52.0), (4.4, 8.6, 51.0), (8.6, 12.6, 49.0)), 9.2, .14, -1)
    for s in (-1, 1):
        for i, (z_, y1) in enumerate(((-4.6, 48.6), (0, 47.6), (4.6, 48.6))): bloc(C, (s*(13.0+(60.4-y1)*.11), (60.4+y1)/2, z_), (1.7, 60.4-y1, 4.7), M1 if i % 2 else M3, (0, 0, s*12)); or_bloc(C, (s*(13.0+(60.4-y1)*.215), y1+.9, z_), (2.5, 2.5, 4.9), (0, 0, s*12))
def tabard(C):
    r = (RO2, RO1, RO3)
    C.os("pagne"); [bloc(C, (x, 51.4, 10.3+.25*(i % 2)), (1.95, 18.8, 1.4), r[i]) for i, x in enumerate((-1.9, 0, 1.9))]; C.os("pagne_b"); [bloc(C, (x, (42.2+b)/2, 10.35+.25*(i % 2)), (1.95, 42.2-b, 1.35), r[i]) for i, (x, b) in enumerate(((-1.9, 27.0), (0, 30.4), (1.9, 24.0)))]; bloc(C, (-2.4, 26.6, 10.3), (.95, 3.4, 1.1), RO2)
def bras(C, s):
    l = "g" if s > 0 else "d"; R = rot(0, 0, s*ABR); q = lambda d, x=0., z=0.: le_bras(s, d, x, z); C.os("bras_"+l)
    octo(C, q(2, .2), (10.6, 11, 11.4), R, M2, 3, 3); octo(C, q(9.4), (10.0, 11.6, 10.8), R, M1, 3, 3, haut=(1.04, 1.04), bas=(.92, .92))
    # l'epauliere : trois lames qui debordent, l'ourlet d'or dessus et dessous
    E = R@rot(0, 0, -s*24); o = q(-1.6, 1.0); w = lambda x, y, z=0.: o+E@V3(s*x, y, z); octo(C, w(.2, 1.6), (15.6, 7.0, 18.6), E, M1, 3.4, 3.8, haut=(.84, .82)); octo(C, w(-.6, 5.0), (14.2, 2.3, 17.2), E, OR_, 3.2, 3.6, haut=(.92, .92)); bloc(C, w(-.8, 6.1), (10.6, 1.8, 12.8), M3, E, (.84, .84))
    octo(C, w(1.4, -2.6), (17.6, 2.9, 20.8), E, OR_, 3.6, 4.0, haut=(.95, .95)); [or_bloc(C, w(x, -4.6, z_), (4.0, 2.4, 2.4), E) for x, z_ in ((6.0, 8.4), (6.0, -8.4), (-3.0, 9.6), (-3.0, -9.6))]; or_bloc(C, w(8.9, -4.4, 0), (2.2, 2.6, 8.4), E); octo(C, w(1.6, -5.2), (14.4, 3.6, 17.0), E, M2, 3.2, 3.6)
    for z_ in (8.9, -8.9): or_bloc(C, w(-6.0, 1.2, z_*.97), (2.0, 8.4, 2.0), E); or_bloc(C, w(5.6, 1.2, z_*.94), (2.0, 7.4, 2.0), E@rot(0, 0, -s*6))
    # le brassard d'or du coude, en marche
    octo(C, q(13.0, .2), (11.8, 2.7, 12.6), R@rot(0, 0, s*7), OR_, 3.2, 3.4); or_bloc(C, q(11.0, 3.6, 1.6), (5.2, 2.5, 9.6), R)
    C.os("avant_"+l); octo(C, q(17.4), (9.2, 6.0, 10.0), R, M2, 2.8, 3); bise(C, q(22.0), (11.2, 9.6, 11.8), R, M1, 3.2, 3.4, 1.0, M3, haut=(.96, .96)); bloc(C, q(21.4, 5.2), (1.8, 6.2, 6.0), M3, R, (.9, .8))
    octo(C, q(27.4), (12.6, 3.0, 13.2), R, OR_, 3.4, 3.6, haut=(.95, .95)); or_bloc(C, q(24.2, 5.4), (2.0, 5.4, 5.4), R, (.9, .9)); joyau(C, q(24.2, 6.3), 3.0, R@rot(0, s*90, 0), 1.3); bloc(C, q(29.4), (8.4, 2.0, 9.4), M2, R)
    C.os("main_"+l); bloc(C, q(32.4, 1.0), (7.0, 7.4, 9.6), MAIN_, R, (.94, .92)); bloc(C, q(32.6, 4.7), (1.4, 5.8, 8.0), MAIN_, R, (.84, .88)); [bloc(C, q(35.2, 4.5, z_), (1.6, 2.2, 2.1), MAIN2, R, (.9, .9)) for z_ in (-3.6, -1.2, 1.2, 3.6)]
    C.os("doigts_"+l); [bloc(C, q(37.9, 2.3, z_), (3.3, 4.7, 2.25), MAIN_ if i % 2 else MAIN2, R, (1.04, 1.0)) for i, z_ in enumerate((-3.6, -1.2, 1.2, 3.6))]
    C.os("bouts_"+l); [bloc(C, q(41.6, 2.2, z_), (3.0, 4.2, 2.15), MAIN_ if i % 2 else MAIN2, R, (1.06, 1.04)) for i, z_ in enumerate((-3.6, -1.2, 1.2, 3.6))]
    C.os("pouce_"+l); bloc(C, q(33.4, -2.6, 4.9), (3.0, 6.4, 2.9), MAIN_, R@rot(0, 0, s*10), (1.04, 1.0))
def jambe(C, s):
    l = "g" if s > 0 else "d"; C.os("cuisse_"+l); H = V3(*OSC["cuisse_"+l][1]); G = V3(*OSC["tibia_"+l][1]); R = rot(0, 0, s*5); q = lambda d, x=0., z=0.: H+R@V3(s*x, -d, z)
    octo(C, q(7, 0), (11.6, 16, 12.6), R, M2, 3.2, 3.4)
    # deuxieme et troisieme rang de la jupe : ils suivent la cuisse
    def rang(d0, w0, w1, p0, p1, bas, mat):   # bas : (part de la largeur, jusqu'ou) ; sur les quatre cotes
        for an, (wa, wb), (ra, rb) in ((0, (w0, w1), (p0, p1)), (180, (w0, w1), (p0, p1)), (90, (p0, p1), (w0, w1)), (-90, (p0, p1), (w0, w1))):
            A = rot(0, an, 0); n = len(bas)
            for i, d1 in enumerate(bas if an != -90*s else bas[::-1] if 0 else bas):
                u0, u1 = -1+2*i/n, -1+2*(i+1)/n; dm = max(bas); f = lambda u, d, e: H+R@(A@V3(u*(wa+(wb-wa)*(d-d0)/(dm-d0))/2*.97, -d, (ra+(rb-ra)*(d-d0)/(dm-d0))/2-.9*abs(u)**3+e)+V3(s*1.2, 0, 0))
                hexa(C, lambda a, b, c: f(u1 if a > 0 else u0, d0 if b > 0 else d1, .5 if c > 0 else -.9), mat[i % len(mat)], sans="h"); hexa(C, lambda a, b, c: f((u1+.01) if a > 0 else (u0-.01), d1-2.1 if b > 0 else d1+.35, 1.1 if c > 0 else -1.1), OR_)
                for j in (i-1, i+1):
                    if 0 <= j < n and bas[j] < d1-2.3: u = u0 if j < i else u1; hexa(C, lambda a, b, c: f(u+(.07 if a > 0 else -.07), bas[j]-1.6 if b > 0 else d1-1.8, 1.0 if c > 0 else -1.0), OR_)
    rang(-1, 12.6, 15.2, 14.0, 16.4, (9.4, 7.0, 9.4, 11.8), (M1, M3, M1)); rang(6, 12.4, 15.0, 13.6, 15.8, (25.2, 22.4, 18.6, 22.0, 25.0), (M1, M3, M2))
    C.os("tibia_"+l); R = rot(0, 0, s*2.2); q = lambda d, x=0., z=0.: G+R@V3(s*x, -d, z); octo(C, q(1.0), (9.8, 7.4, 10.4), R, M2, 3, 3.2); octo(C, q(8.0, 0, -.2), (10.2, 9.6, 10.8), R, M1, 3.2, 3.4, haut=(1.03, 1.04), bas=(.9, .9)); bloc(C, q(6.8, 0, 5.2), (5.0, 9.8, 1.7), M3, R, (.94, .8)); octo(C, q(2.6, 0, .3), (11.6, 2.3, 12.2), R, OR_, 3.2, 3.4)
    octo(C, q(14.4, 0, -.2), (12.4, 4.6, 13.2), R, M1, 3.4, 3.8, bas=(1.05, 1.05), haut=(.94, .94)); octo(C, q(17.9, 0, -.2), (13.8, 2.8, 14.6), R, OR_, 3.6, 4.0, haut=(.96, .96)); or_bloc(C, q(16.2, 0, 6.7), (4.8, 2.6, 1.8), R); octo(C, q(20.4, 0, -.6), (11, 3.0, 11.4), R, M2, 3, 3.2)
    C.os("pied_"+l); A = V3(*OSC["pied_"+l][1]); R = rot(0, s*7, 0); q = lambda x, y, z: V3(A[0], 0, A[2])+R@V3(s*x, y, z)
    octo(C, q(0, 4.6, -3.2), (12.0, 9.2, 12.0), R, BOTTE2, 3, 3.2, haut=(.92, .90)); bloc(C, q(0, 6.0, 4.6), (10.6, 5.4, 8.0), BOTTE, R@rot(20, 0, 0), (.86, .9)); octo(C, q(0, 2.7, 8.2), (13.2, 5.4, 12.6), R, BOTTE, 3.6, 4.2, haut=(.90, .80), dec=(0, -.8)); bloc(C, q(0, 5.5, 8.6), (6.4, 1.3, 7.2), BOTTE, R@rot(9, 0, 0), (.9, .9)); octo(C, q(0, .7, 2.4), (13.6, 1.5, 24.0), R, BOTTE2, 3.6, 4.2); [or_bloc(C, q(x, 3.0, 13.0), (3.0, 1.8, 1.4), R) for x in ()]
# ------------------------------------------------------------------ la cape : trois rangs de bandes, dechirees, l'un sur l'autre
def voile(u, y, e=0.):
    """Un point de la cape : u, de -1 (sa droite) a 1 ; y, la hauteur ; e, vers le dehors."""
    t = np.clip((84-y)/84, 0, 1); W = 17.5+(31.0 if u < 0 else 21.0)*t**1.18; D = 9.5+28.0*t**1.25; an = u*(1.42+.10*t); x = np.sin(an)*W; z = -np.cos(an)*D-1.5*t+.5*(1-t); pl = (.5+1.9*t)*np.sin(u*21+.6)*(1-.3*abs(u)); n = un(V3(np.sin(an)/W, 0, -np.cos(an)/D)); return V3(x, y, z)+n*(e+pl)
def cape(C):
    r = np.random.default_rng(11); mats = (RO1, RO2, RO1, RO3); OSY = ((62, "cape_a"), (41, "cape_b"), (20, "cape_c"), (-9, "cape_d")); RANGS = ((84, 13, 5.4, lambda u: 54-9*abs(u)+r.uniform(-10, 9)), (66, 15, 2.6, lambda u: 27-5*abs(u)+r.uniform(-10, 10)), (48, 17, -.4, lambda u: max(.7, 2.2+r.choice((-1.5, 0, 3, 8, 13), p=(.38, .2, .18, .14, .10))+(4 if abs(u) < .22 else 0))))
    for k, (y0, n, e, fin) in enumerate(RANGS):
        L = np.linspace(-1, 1, n+1); bas = [fin((L[i]+L[i+1])/2) for i in range(n)]
        for i in range(n):
            u0, u1 = L[i]+.004, L[i+1]-.004; y = y0; b = bas[i]; um = (u0+u1)/2; ej = .9*((i+k) % 2); m = mats[int(r.integers(4))]; hauts = [y0]
            while y > b+.5:
                lim = next(q for q, _ in OSY if y > q+.01); h = min(r.uniform(6.5, 10.5), y-lim if y-lim > .5 else 9); y1 = max(b, y-h); y1 = lim if 0 < y1-lim < 2.2 and lim > b else y1; y1 = b if y1-b < 1.6 else y1; C.os(next(o for q, o in OSY if (y+y1)/2 > q)); trou = k == 2 and y1 > b+1 and y < 34 and r.random() < .16; et = 0. if y1 > b+.1 else .0
                v0, v1 = (u0, u1) if not trou else (u0, u0+(u1-u0)*.42) if r.random() < .5 else (u1-(u1-u0)*.42, u1)   # un trou laisse toujours un fil : rien ne flotte
                hexa(C, lambda a, c, d: voile(v1 if a < 0 else v0, y+.12 if c > 0 else y1, e+ej+(.85 if d < 0 else -.55)), m if r.random() < .8 else mats[int(r.integers(4))], {"a": RO4}, sans="h" if y < y0 else "")
                y = y1
            # le bas de la bande : une demi-marche qui pend
            if r.random() < .62 and b > 3: a_ = r.random() < .5; c0, c1 = (u0, um) if a_ else (um, u1); y1 = max(.5, b-r.uniform(3, 6.5)); C.os(next(o for q, o in OSY if (b+y1)/2 > q)); hexa(C, lambda a, c, d: voile(c1 if a < 0 else c0, b+.1 if c > 0 else y1, e+ej+(.85 if d < 0 else -.55)), m, {"a": RO4}, sans="h")
    # le pan de sa droite, qui retombe devant le bras
    C.os("cape_a")
# ------------------------------------------------------------------ l'epee : y+ vers la pointe, le milieu de la prise en o
def acier(c):
    """La lame : un acier de cendre, ses carreaux de teinte, ses taches de rouille, le fil use."""
    c = np.asarray(c, float)
    def f(S):
        r = np.random.default_rng(S.graine+3); X = S.X; k = 1+.08*brume(X, 7.)+.08*brume(X, 2.4, 1)+.05*(r.random(S.a.shape)-.5)
        for _ in range(int(4+S.w*S.h/14)): x, y, l, h = r.uniform(-S.w/2, S.w/2), r.uniform(0, S.h), r.uniform(.5, 2.2), r.uniform(.4, 2.4); k = k+np.where((np.abs(S.a-x) < l) & (np.abs(S.b-y) < h), r.uniform(-.10, .07), 0)
        o = base(S, c)*k[..., None]; o = melange(o, (150, 96, 66), .42*np.clip(brume(X, 3.0, 5)-.30, 0, 1)*2); e = np.clip(1.5-S.bd, 0, 1); return o*(1+.16*e)[..., None]+(10*e)[..., None]
    return f
AC1, AC2 = acier((184, 168, 171)), acier((150, 134, 141)); FENTE = uni((34, 24, 30))
def epee(C, o=(0, 0, 0)):
    o = V3(*o); q = lambda x, y, z=0.: o+V3(x, y, z); octo(C, q(0, -.6), (4.3, 20.0, 4.3), None, cuir_(V3(74, 50, 46)), 1.3, 1.3, sans="hb"); [octo(C, q(0, y), (5.0, 1.2, 5.0), None, cuir_(V3(50, 34, 34)), 1.5, 1.5) for y in (-7.0, -3.4, .2, 3.8)]
    octo(C, q(0, -11.2), (6.4, 3.0, 6.4), None, OR_, 1.8, 1.8); octo(C, q(0, -14.6), (8.6, 5.0, 7.4), None, OR_, 2.4, 2.2, bas=(.8, .8)); [joyau(C, q(0, -14.4, s*3.5), 3.2, rot(0, 0 if s > 0 else 180, 0), 1.1) for s in (-1, 1)]; octo(C, q(0, 8.2), (6.8, 2.6, 6.8), None, OR_, 1.9, 1.9)
    # la garde : une poutre d'or creusee, deux bouts epais, la plaque au rubis
    or_bloc(C, q(0, 12.4), (24.0, 3.4, 4.8), None, (1, 1)); [or_bloc(C, q(0, y), (22.0, 1.3, 6.4), None, (1, 1)) for y in (10.4, 14.4)]; [or_bloc(C, q(s*11.6, 12.4), (4.2, 6.6, 7.6), None, (1, 1)) for s in (-1, 1)]; bloc(C, q(0, 12.5), (9.4, 9.8, 8.2), OR_, None, (.94, .94)); or_bloc(C, q(0, 18.4), (5.6, 4.2, 7.4), None, (.9, .94))
    for s in (-1, 1): R = rot(0, 0 if s > 0 else 180, 0); bloc(C, q(0, 12.5, s*4.1), (6.7, 6.7, .7), OR2, R); joyau(C, q(0, 12.5, s*4.3), 5.6, R, 2.2)
    # la lame : deux versants et une gorge sombre ; fendue trois fois, a peine decalee
    L0, L1, W, e = 15.5, 72.0, 7.6, 2.7; FE = ((29.0, 36.5, .0), (46.0, 53.5, .55), (61.5, 66.0, -.35)); DE = ((0, .9, -.5, .5, -.3, .9, .1, 1.1), (.4, -.6, .8, 0, .9, -.4, .7, .2), (0, .7, -.3, .6, 0, .8, .2, .9)); coupe = lambda i, x: FE[i][0]+(FE[i][1]-FE[i][0])*(x+W)/(2*W)+np.interp(x, (-W, -5.3, -3., -.9, .9, 3., 5.3, W), DE[i])*1.25
    bords = [lambda x: L0]+[(lambda i: lambda x: coupe(i, x))(i) for i in range(3)]+[lambda x: L1-.0*x]; dx = (0, .25, -.45, .35)
    for s in (-1, 1):   # x : sa moitie
        for i in range(4):
            d = dx[i]; X = [0.9, 3.0, 5.3, W]; Z = [e-.9, e, e-.15, .55]
            for j in range(3):
                xa, xb = s*X[j], s*X[j+1]; ya0, yb0, ya1, yb1 = bords[i](xa)+(.42 if i else 0), bords[i](xb)+(.42 if i else 0), bords[i+1](xa)-(.42 if i < 3 else 0), bords[i+1](xb)-(.42 if i < 3 else 0); m = AC1 if j else AC2
                for z_ in (1, -1):
                    P = [q(xa+d, ya0, z_*Z[j]), q(xb+d, yb0, z_*Z[j+1]), q(xb+d, yb1, z_*Z[j+1]), q(xa+d, ya1, z_*Z[j])]; C.plan(*(P if s*z_ > 0 else P[::-1]), m)
                P = [q(xa+d, ya1, Z[j]), q(xb+d, yb1, Z[j+1]), q(xb+d, yb1, -Z[j+1]), q(xa+d, ya1, -Z[j])]; C.plan(*(P if s > 0 else P[::-1]), FENTE); P = [q(xa+d, ya0, Z[j]), q(xb+d, yb0, Z[j+1]), q(xb+d, yb0, -Z[j+1]), q(xa+d, ya0, -Z[j])]; C.plan(*(P[::-1] if s > 0 else P), FENTE)
            P = [q(s*W+d, bords[i](s*W)+(.42 if i else 0), .55), q(s*W+d, bords[i](s*W)+(.42 if i else 0), -.55), q(s*W+d, bords[i+1](s*W)-(.42 if i < 3 else 0), -.55), q(s*W+d, bords[i+1](s*W)-(.42 if i < 3 else 0), .55)]; C.plan(*(P if s > 0 else P[::-1]), AC1)
    bloc(C, q(0, (L0+L1)/2+1), (2.0, L1-L0+3, 2*e-1.9), fer(V3(70, 58, 66), .1, False, .2, .3)); bloc(C, q(0, (L0+L1)/2), (2*W-3.4, L1-L0-2, .7), FENTE)
    d = dx[3]; B = [(-W, .55), (-5.3, e-.15), (-3.0, e), (0, e-.5), (3.0, e), (5.3, e-.15), (W, .55)]; T = q(d, L1+12.5)   # la pointe
    for i in range(6):
        (xa, za), (xb, zb) = B[i], B[i+1]; t = lambda x, z_: V3(*q(d+x*.05, L1+12.5, z_*.14))
        for z_ in (1, -1): P = [q(xa+d, L1, z_*za), q(xb+d, L1, z_*zb), t(xb, z_), t(xa, z_)]; C.plan(*(P if z_ > 0 else P[::-1]), AC1 if i not in (2, 3) else AC2)
    for s in (-1, 1): P = [q(s*W+d, L1, .55), q(s*W+d, L1, -.55), q(d+s*.35, L1+12.5, -.14), q(d+s*.35, L1+12.5, .14)]; C.plan(*(P if s > 0 else P[::-1]), AC1)
# ------------------------------------------------------------------ ce qu'il reveille dans le sol : une branche de foudre, rouge et or, qui jaillit de la pierre ; et les gravats autour de l'epee plantee
def foudre_(k0):   # k0 : de l'or (1) au rouge (0)
    def f(S): q = np.clip(k0+.34*brume(S.X, 4., 2)+.30*(S.bd > 1.0)-.24, 0, 1); P = np.array([(120, 10, 20), (206, 26, 34), (246, 84, 30), (255, 176, 44), (255, 240, 150)], float); return np.stack([np.interp(q, np.linspace(0, 1, 5), P[:, i]) for i in range(3)], -1)
    return f
def barre(C, a, b, w0, w1, m):
    a, b = V3(*a), V3(*b); R = vers(b-a); L = np.linalg.norm(b-a); n0 = len(C.R); hexa(C, lambda x, y, z: a+R@V3(x*(w1 if y > 0 else w0)/2, (L+w1*.35 if y > 0 else -w0*.35), z*(w1 if y > 0 else w0)/2), m); brille(C, n0)
def faille():
    C = Geant("faille_roi", SEUL); C.res = 1.7; C.os("corps"); r = np.random.default_rng(5)
    for a0, L, h in ((0, 24, 15), (38, 17, 22), (-36, 18, 19), (80, 12, 9), (-84, 13, 11), (160, 9, 6), (204, 10, 8)):
        R = rot(0, a0, 0); p = V3(0, -.5, 0); n = 5
        for i in range(1, n+1): f = i/n; q = R@V3(r.uniform(-3.2, 3.2), 0, L*f)+V3(0, h*f**1.7+r.uniform(-.6, 1.4), 0); barre(C, p, q, 4.4*(1-.62*(f-1/n)), 4.4*(1-.62*f), foudre_(1.05-.95*f)); p = q
    for i in range(9): a, d = r.uniform(0, 6.28), r.uniform(5, 15); bloc(C, (np.cos(a)*d, r.uniform(0, 1.4), np.sin(a)*d), tuple(r.uniform(2.4, 5, 3)), (BOTTE, BOTTE2)[i % 2], tuple(r.uniform(-30, 30, 3)), (.86, .86))
    return C
def gravats():
    C = Geant("gravats_roi", SEUL); C.res = 1.7; C.os("corps"); r = np.random.default_rng(8)
    for i in range(22): a = i*2.399; d = 6.5+r.uniform(0, 9)+(i % 3)*1.6; l = r.uniform(3.4, 7.4)*(1.2-.03*d); bloc(C, (np.cos(a)*d*1.25, l*.28, np.sin(a)*d*.85), (l, l*r.uniform(.6, .95), l*r.uniform(.8, 1.2)), (BOTTE, BOTTE2, M3)[i % 3], (r.uniform(-9, 9), r.uniform(0, 90), r.uniform(-9, 9)), (.86, .86))
    return C
def colosse(avec=True, res=3.0):
    C = Geant("roi", OSC); C.res = res; tete(C); couronne(C); torse(C); etole(C); bassin(C); tabard(C); [(bras(C, s), jambe(C, s)) for s in (-1, 1)]; cape(C)
    if avec: C.os("pioche"); epee(C, OSC["pioche"][1])
    return C
if __name__ == "__main__" and "--vue" in sys.argv:
    C = colosse(False); PC = Geant("epee_roi", SEUL); PC.os("corps"); PC.res = 3.; epee(PC); [x.ombre_(.58) for x in (C, PC)]; [x.range_(1024 if x is C else 512) for x in (C, PC)]; print("facettes", len(C.Q), len(PC.Q), "atlas", C.atlas.shape, PC.atlas.shape); PC.M = {"corps": (rot(0, 0, 180), V3(0, 0, 0))}
    S = Image.new("RGB", (2400, 800)); [S.paste(image([(C, (0, 0, 0)), (PC, (34, 74, 9))], 600, 800, a, 4., (x, 52, 0), ht=122), (600*i, 0)) for i, (a, x) in enumerate(((0, 2), (-25, 2), (-90, -6), (180, 0)))]; S.save("/tmp/roi/col.png"); image([(C, (0, 0, 0))], 900, 900, -18, 4, (0, 92, 0), ht=42).save("/tmp/roi/col2.png")
# ------------------------------------------------------------------ la couronne et l'epee en petits paves, pour les objets du jeu (tools/ile23_roi.py, aventure.py)
def paves_objets():
    """On refait la couronne et l'epee en notant chaque pave au lieu de le sculpter : (matiere, de, a) en seiziemes de bloc."""
    import json; G = globals(); garde = {k: G[k] for k in ("bloc", "octo", "joyau", "hexa")}; L = []
    nom = lambda m: "rubis" if m is rubis else "or" if m is OR_ else "or2" if m is OR2 else "noir"
    def bl(C, c, d, mat, R=None, haut=(1, 1), dec=(0, 0), **k): R = np.eye(3) if R is None else rot(*R) if np.ndim(R) == 1 else R; a = np.abs(R)@V3(*d)/2 if np.abs(R).max(1).min() > .97 else V3(*d)/2; L.append([nom(mat), *(V3(*c)-a), *(V3(*c)+a)])
    def oc(C, c, d, R=None, mat=None, cx=3., cz=3., **k): (w, h, p) = d; bl(C, c, (w-2*min(cx, 1.2), h, p), mat); bl(C, c, (w, h*.98, p-2*min(cz, 1.2)), mat)
    def jo(C, c, l, R=None, e=1.9, h=None):
        R = np.eye(3) if R is None else rot(*R) if np.ndim(R) == 1 else R; h = h or l
        for k, z0, z1 in ((1., -.1, .45*e), (.56, .45*e, .9*e)): a, b = V3(*c)+R@V3(-l*k/2, -h*k/2, z0), V3(*c)+R@V3(l*k/2, h*k/2, z1); L.append(["rubis", *np.minimum(a, b), *np.maximum(a, b)])
    G.update(bloc=bl, octo=oc, joyau=jo, hexa=lambda *a, **k: None)
    class Rien: R = []; os = lambda s, *a: None; plan = lambda s, *a, **k: None
    couronne(Rien()); cour = L[:]; L.clear(); epee(Rien()); ep = [q for q in L if not (q[1+1] > 15 and q[0] == "noir" and q[4]-q[1] > 1)]; G.update(garde)
    X = [(0., .9, 1.9, "acier2"), (.9, 3.0, 2.6, "acier"), (3.0, 5.3, 2.4, "acier"), (5.3, 7.6, 1.2, "acier")]; B = [15.5, 26, 31, 36.5, 46, 50, 53.5, 62, 66, 72]
    for i in range(len(B)-1):   # la lame, par troncons a peine decales : les fentes se voient entre deux
        dx = (0, .35, -.3, 0, .4, -.25, 0, .3, -.3)[i]; g = .35 if i else 0
        for a, b, e, m in X: [ep.append([m, min(s*a, s*b)+dx, B[i]+g+(.5 if i % 2 else -.3)*(a > 3)*(i > 0), -e, max(s*a, s*b)+dx, B[i+1]-.1, e]) for s in (-1, 1)]
    for y0, y1, w in ((72, 75, 6.2), (75, 78, 4.6), (78, 81, 3.0), (81, 84.4, 1.3)): ep.append(["acier", -w, y0, -1.7, w, y1, 1.7])
    json.dump(dict(couronne=[[q[0], *(round(float(v), 2) for v in q[1:])] for q in cour], epee=[[q[0], *(round(float(v), 2) for v in q[1:])] for q in ep]), open("tools/ile23/roi_objets.json", "w"), separators=(",", ":")); print("paves : couronne", len(cour), "epee", len(ep))
