"""Les temples en ruine, en cubes de pierre comme le dieu endormi (colosse.py) : des pieces qui s'assemblent. Le pied d'une colonne est au milieu de sa case ; d'une colonne a l'autre : quatre blocs.
Tout se dessine au quart de bloc : futs canneles, frise a la grecque, corniches ebrechees, fronton en gradins, arche, tambours tombes, eboulis, portique a toit turquoise."""
import numpy as np
from sculpte import BOIS, FEUILLE, MOUSSE, FLEUR, Q4
from colosse import Taille, CLE, unit
GK = np.array([[c == "#" for c in l] for l in CLE]); PAS = 4
class Piece(Taille):
    def __init__(s, lo, hi, g, tb="cube_statue"):
        super().__init__(lo, hi, g); s.tb = tb; n = tuple(s.n2*2); s.x, s.y, s.z = np.meshgrid(*[(np.arange(n[a])+.5)/Q4+lo[a] for a in range(3)], indexing="ij"); s.A = np.zeros(n, np.uint8); s.g_ = np.ones(n, np.float32); s.cube0 = np.zeros(n, np.int32)
        r = s.R.random(tuple(s.n2)); s.h = np.kron(r, np.ones((2, 2, 2)))   # un hasard par cube d'un demi-bloc
    def met(s, m, v=BOIS, ton=None): s.A[m] = v; ton is not None and s.g_.__setitem__(m, ton)
    def ote(s, m): s.A[m] = 0
    def pave(s, a, b, joints=None, v=BOIS):
        """Un pave droit ; joints : l'ecart des joints verticaux le long de x ou de z."""
        m = (s.x > a[0]) & (s.x < b[0]) & (s.y > a[1]) & (s.y < b[1]) & (s.z > a[2]) & (s.z < b[2]); s.A[m] = v; return m
    def bloc(s, c, R, t, v=BOIS):
        """Un bloc taille, pose de travers : c son milieu, R ses axes, t ses demi-cotes."""
        p = np.stack([s.x-c[0], s.y-c[1], s.z-c[2]], -1)@np.asarray(R).T; m = (np.abs(p) < np.asarray(t)).all(-1); s.A[m] = v; bord = m & ((np.abs(p) > np.asarray(t)-.2).sum(-1) >= 2); s.g_[bord] *= .90; return m
    def colonne(s, cx=.5, cz=.5, y0=0., h=9., casse=None, chap=True, plinthe=True, eclats=5, coin=None):
        R = s.R; x, y, z = s.x-cx, s.y-y0, s.z-cz; q = np.hypot(x, z); t = np.arctan2(z, x); H0 = h-(1. if chap else 0); r = 1.33-.17*y/9.; can = np.cos(12*t+.3) < -.15; top = np.full(x.shape, H0)
        if casse: a, prof = casse; top = H0-np.floor((prof*(.5+.5*np.cos(t-a))+.8*s.h)*2)/2
        m = (q < r-.20*can) & (y > 0) & (y < top); s.met(m); s.g_[m & can] *= .74; yj = .5 if plinthe else 0.
        while yj < H0-.6:   # les tambours : un joint sombre, des aretes ebrechees
            yj += R.choice((1.25, 1.5, 1.75, 2.)); j = m & (np.abs(y-yj-.125) < .13); s.g_[j] *= .66
            if R.random() < .75: a = R.uniform(0, 6.28); s.ote(m & (np.abs((t-a+np.pi) % (2*np.pi)-np.pi) < R.uniform(.25, .55)) & (np.abs(y-yj) < R.uniform(.25, .55)) & (q > r-R.uniform(.35, .6)))
        for _ in range(eclats): a, b = R.uniform(0, 6.28), R.uniform(.5, H0); s.ote(m & (np.abs((t-a+np.pi) % (2*np.pi)-np.pi) < .22) & (np.abs(y-b) < .3) & (q > r-.4))
        if plinthe: k = (np.maximum(abs(x), abs(z)) < 1.5) & (y > 0) & (y < .5); s.met(k); s.g_[k & (y > .25) & (np.maximum(abs(x), abs(z)) > 1.25)] = 1.08
        if chap:
            b = np.maximum(abs(x), abs(z)); s.met((q < 1.32) & (y > H0-.25) & (y < H0+.25)); s.met((q < 1.60) & (y > H0+.25) & (y < H0+.5)); k = (b < 1.75) & (y > H0+.5) & (y < H0+1.)
            if coin is not None: u, v = ((1, 1), (-1, 1), (-1, -1), (1, -1))[coin]; k &= ~((x*u+z*v > 1.9+.8*(s.h-.5)))
            s.met(k); s.g_[k & (y < H0+.75)] = .92
    def cle(s, u, v, face, ton=.50):
        """Grave la frise : u le long, v du bas vers le haut (en quarts de bloc, 0 a 7) ; face : les cases de surface."""
        i = np.floor(u*Q4+1e-6).astype(int) % 8; j = np.floor(v*Q4+1e-6).astype(int); on = face & (j >= 0) & (j < 7); k = np.zeros(on.shape, bool); k[on] = GK[6-j[on], i[on]]; s.g_[k & (s.A == BOIS)] = ton
    def poutre(s, x0, x1, cz=.5, y0=0., axe="x", gauche=0., droite=0., trous=.10):
        """L'entablement : architrave, frise a la grecque, corniche ; gauche, droite : la longueur arrachee au bout."""
        a, z = (s.x, s.z-cz) if axe == "x" else (s.z, s.x-cz); y = s.y-y0; b = abs(z); e0 = x0+gauche*(.35+.65*np.floor(s.h*4)/4)*(gauche > 0)*(1+.10*(y//.5)); e1 = x1-droite*(.35+.65*np.floor(s.h*4)/4)*(1-.10*(y//.5)); ici = (a > e0) & (a < e1) & (y > 0)
        s.met(ici & (b < 1.25) & (y < 2.5)); c = ici & (b < 1.5) & (y > 2.5) & (y < 3.); s.met(c & ~((b > 1.) & (s.h < trous))); s.g_[ici & (y > .5) & (y < .75) & (b > 1.)] = .72; s.g_[ici & (y > 2.25) & (y < 2.5) & (b > 1.)] *= .90; s.g_[c & (y > 2.75)] = 1.06
        s.g_[ici & (y < .5) & (np.abs(((a+.125) % 4)-2) < .13)] = .70; s.g_[c & (np.abs((a % 1.5)-.125) < .13)] *= .82   # les joints
        for sg in (1, -1): s.cle(a*sg if 0 else a, y-.75, ici & (b > 1.) & (b < 1.25) & (z*sg > 0))
    def finir(s, mousse=.95, lierre=(), fleurs=.10): 
        def traits(q, M, g): M[:] = s.A; g[:] = s.g_
        s.H[:] = False; return s.acheve(mousse, lierre, traits, None, False, fleurs)
def tourne(ax=0., ay=0., az=0.):
    a, b, c = np.radians((ax, ay, az)); X = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); Y = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]]); Z = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]]); return (Y@X@Z).T
def colonne(g, lierre=(), **k): s = Piece((-2, 0, -2), (3, 11, 3), g); s.colonne(**k); return s.finir(.95, lierre)
def debout_a(): return colonne(11, coin=1)
def debout_b(): return colonne(12, eclats=9)
def debout_lierre(): return colonne(13, [(.5, 1.6, 6.5, .9, (0, 1)), (1.6, .2, 5, .6, (1, 0)), (-.6, .5, 4, .5, (-1, 0))], coin=3)
def debout_lierre2(): return colonne(14, [(-.4, -.6, 8, .7, (0, -1)), (1.2, 1.2, 3.5, .8, (0, 1))], coin=0)
def rompue(): return colonne(15, casse=(1.1, 2.2), chap=False, h=6.5)
def rompue_lierre(): return colonne(16, [(0, .9, 4.5, .9, (0, 1)), (.9, .4, 3, .5, (1, 0))], casse=(3.6, 1.8), chap=False, h=5.5)
def basse(): return colonne(17, [(.2, .9, 2.5, .8, (0, 1))], casse=(5.2, 1.5), chap=False, h=3.6)
def souche(): return colonne(18, casse=(.4, .8), chap=False, h=1.9)
def couche(g, morceaux, chapiteau=True, lierre=()):
    """Une colonne tombee, le long de x : ses tambours ont roule un peu ; (debut, fin, hauteur, ecart en z, lacet)."""
    s = Piece((-1, 0, -2), (13, 4, 4), g); R = s.R
    for a, b, dy, dz, la in morceaux:
        c = np.cos(np.radians(la)); d = np.sin(np.radians(la)); m0 = (a+b)/2; u = (s.x-m0)*c+(s.z-.5-dz)*d; w = -(s.x-m0)*d+(s.z-.5-dz)*c; v = s.y-1.12-dy; q = np.hypot(v, w); t = np.arctan2(v, w); can = np.cos(12*t+.3) < -.15; r = 1.33-.015*(m0+4); L = (b-a)/2; m = (q < r-.20*can) & (np.abs(u) < L-.45*np.floor(s.h*3)/3*(np.abs(u) > L-.6)) & (s.y > 0); s.met(m); s.g_[m & can] *= .80; j = m & (np.abs((np.abs(u) % 1.75)-1.6) < .13); s.g_[j] *= .68; s.g_[m & (np.abs(u) > L-.3) & (q < .3)] = .55
    if chapiteau: s.bloc((morceaux[-1][1]+1.2, 1.35, 1.0+morceaux[-1][3]), tourne(12, 24, 68), (.28, 1.55, 1.55) if 0 else (.35, 1.5, 1.5)); k = np.hypot(s.y-1.2, s.z-.7-morceaux[-1][3]); s.met((k < 1.4) & (np.abs(s.x-morceaux[-1][1]-.55) < .35) & (s.y > 0))
    return s.finir(1.15, lierre)
def tombee_a(): return couche(21, [(0, 4.6, 0, 0, 0), (4.8, 8.6, -.05, .15, 5)], True, [(3, 1.2, 2.5, 1.2, (0, 1)), (7.4, .4, 2, .7, (0, 1))])
def tombee_b(): return couche(22, [(0, 3.4, 0, 0, -3), (4.2, 6.4, -.1, .6, 14)], False, [(1.6, .8, 2, .9, (0, 1))])
def tambour(): return couche(23, [(0, 2.4, 0, 0, 12)], False)
def poutre(g, lierre=(), L=4, **k): s = Piece((-1, 0, -2), (L+1, 4, 3), g); s.poutre(0, L, **k); return s.finir(1.0, lierre)
def poutre_a(): return poutre(31)
def poutre_b(): return poutre(32, [(1.2, 1.2, 4.5, .8, (0, 1)), (3.0, -.6, 3.5, .6, (0, -1))], trous=.3)
def poutre_c(): return poutre(33, [(2.4, 1.2, 6, .9, (0, 1))], trous=.18)
def poutre_bout(): return poutre(34, [(.8, 1.2, 3, .6, (0, 1))], droite=2.2, trous=.3)
def poutre_debut(): return poutre(35, [(3., -.4, 3, .6, (0, -1))], gauche=2.4, trous=.3)
def angle():
    """Le coin : la colonne d'angle est en (0, 0) ; un bras file vers +x, l'autre vers +z."""
    s = Piece((-2, 0, -2), (5, 4, 5), 36); s.poutre(-.75, 4.); s.poutre(-.75, 4., axe="z"); k = (s.x < 1.75) & (s.z < 1.75); y = s.y; a, b = s.x-.5, s.z-.5; m = np.maximum(-a, -b); s.met((s.x > -1) & (s.z > -1) & (s.x < 1.75) & (s.z < 1.75) & (y > 2.5) & (y < 3)); s.met((s.x > -.75) & (s.z > -.75) & (s.x < 1.75) & (s.z < 1.75) & (y < 2.5))
    s.g_[k & (y < 2.5)] = 1.; s.cle(s.x, y-.75, k & (s.z < -.5)); s.cle(s.z, y-.75, k & (s.x < -.5)); return s.finir(1., [(-.4, 2.6, 4, .7, (-1, 0)), (2.4, -.4, 3.5, .6, (0, -1))])
def fronton():
    """Le fronton brise : des gradins de blocs montent vers le faite, puis tout s'arrete. x = 0 : la colonne du coin ; la facade fait vingt blocs."""
    s = Piece((-2, 0, -2), (19, 8, 3), 37); R = s.R; pente = .40; h = np.floor((np.minimum(s.x+1.5, 23.-s.x)*pente+.25)*2)/2; casse = 13.6-1.1*np.floor(s.y)+1.3*np.floor(s.h*3)/3; z = s.z-.5; y = s.y; ici = (s.x > -1.) & (s.x < casse) & (y > 0)
    s.met(ici & (y < h) & (np.abs(z) < 1.)); rang = ici & (y >= h-.25) & (y < h+1.) & (np.abs(z) < 1.5); s.met(rang & ~((np.abs(z) > 1) & (s.h < .16))); s.g_[rang & (y > h+.75)] = 1.08; s.g_[rang & (y < h)] = .74; s.g_[ici & (np.abs(z) < 1.) & (y < h-.25) & ((np.abs(y % 1-.125) < .13) | (np.abs((s.x+(np.floor(y) % 2)*.75) % 1.5-.125) < .13))] *= .86
    s.g_[rang & (np.abs((s.x % 1.25)-.125) < .13)] *= .80; t = np.hypot(s.x-10.3, y-2.3)   # un bouclier rond au milieu du tympan
    for sg in (1, -1): f = ici & (np.abs(z*sg-1.) < .27) & (y < h-.3); s.met(f & (t < 1.35) & (t > .95), ton=1.1); s.met(f & (t < .45), ton=1.1); s.g_[ici & (z*sg > .75) & (z*sg < 1.) & (t < .95) & (t > .45)] = .70
    k = ici & (np.abs(z) < 1.) & (y > h+.9) & (y < h+1.6) & (s.x < .6); s.met(k & (s.x > -.9) & (y < 2.2)); return s.finir(1.15, [(1.6, 1.2, 3, .7, (0, 1)), (6.4, 1.2, 4.5, .9, (0, 1)), (11.6, 1.2, 5, .8, (0, 1)), (13.2, .4, 3, .6, (0, 1)), (4, -.4, 3, .8, (0, -1)), (9, -.4, 4, .8, (0, -1))])
def frise():
    """Deux blocs de long, deux de haut : la frise d'un mur, tournee vers +z."""
    s = Piece((0, 0, 0), (2, 2, 1), 41); m = s.pave((0, 0, 0), (2, 2, 1)); s.g_[m & (s.y < .25)] = .82; s.cle(s.x, s.y-.25, m & (s.z > .75)); return s.finir(-9)
def sol_frise():
    """La meme, au sol : la bande court le long de x."""
    s = Piece((0, 0, 0), (2, 1, 2), 42); m = s.pave((0, 0, 0), (2, 1, 2)); s.g_[m & (s.z < .25)] = .84; s.cle(s.x, s.z-.25, m & (s.y > .75)); return s.finir(-9)
def sol_coin():
    s = Piece((0, 0, 0), (2, 1, 2), 43); m = s.pave((0, 0, 0), (2, 1, 2)); d = np.maximum(np.abs(s.x-1), np.abs(s.z-1)); s.g_[m & (((d > .5) & (d < .75)) | (d < .25))] = .50; return s.finir(-9)
def arche():
    """Une arche de pleine pierre, le long de x : cinq blocs d'ouverture, dix de haut."""
    s = Piece((-1, 0, -1), (10, 11, 3), 44); z = np.abs(s.z-1.); y = s.y; c = 4.5; t = np.hypot(s.x-c, y-5.); an = np.arctan2(y-5., s.x-c)
    for x0 in (0., 7.): m = s.pave((x0, 0, 0), (x0+2, 5.5, 2)); s.g_[m & (np.abs(y % 1-.125) < .13)] *= .80; s.g_[m & (np.abs((s.x-x0+(np.floor(y) % 2)*.75) % 1.5-.875) < .13)] *= .86; s.pave((x0-.25, 4.75, -.25), (x0+2.25, 5.25, 2.25)); s.pave((x0-.25, 0, -.25), (x0+2.25, .5, 2.25))
    m = (t > 2.5) & (t < 4.25) & (y > 5.) & (z < 1.); s.met(m); s.g_[m & (np.abs(((an+.02)*13/np.pi) % 1-.06) < .07)] *= .62; f = (t > 4.25) & (t < 4.6) & (y > 5.2) & (z < 1.25) & (s.x < 7.6) & (s.h > .25); s.met(f, ton=1.08); s.ote((z > .6) & (y > 5) & (s.h < .10)); s.pave((3.9, 8.9, -.25), (5.1, 9.9, 2.25)) if 0 else None
    s.ote((s.x > 7.2) & (y > 7.6)); s.ote((s.x > 8.) & (y > 3.4) & (s.h < .45)); return s.finir(1.15, [(2.2, 1.6, 6, .9, (0, 1)), (6.2, 1.6, 4, .7, (0, 1)), (.4, 1.4, 4, .8, (0, 1)), (4.6, .4, 3, .8, (0, -1)), (8.4, 1.4, 4, .7, (0, 1)), (-.1, 1, 3, .6, (-1, 0))])
def tas(g, L, lierre=()):
    """Des blocs tombes les uns sur les autres."""
    s = Piece((-3, 0, -3), (4, 4, 4), g); R = s.R
    for x, y, z, a, b, c, ax, ay, az in L: s.bloc((x, y, z), tourne(ax, ay, az), (a, b, c))
    s.ote(s.y < 0); return s.finir(1.1, lierre)
def tas_a(): return tas(51, [(.2, .7, .4, 1.1, .75, .9, 0, 12, 4), (-1.5, .5, 1.3, .8, .55, .75, 6, -28, -8), (.9, 1.8, .2, .8, .5, .7, 8, 40, 14), (1.9, .4, 1.7, .6, .5, .6, 0, 20, 0)], [(.6, .8, 2, .7, (0, 1))])
def tas_b(): return tas(52, [(.4, .6, .5, 1.6, .65, .8, 0, -14, 9), (-1.6, .45, -.6, .7, .5, .7, 0, 33, 0)])
def tas_c(): return tas(53, [(.5, .8, .5, .8, .8, .8, 0, 18, 0)])
def tas_d(): return tas(54, [(0, .7, 0, 1.2, .8, 1.0, 0, 8, 6), (1.2, 1.0, 1.4, .9, .9, .8, 14, -22, -18), (-1.3, .5, 1.6, .75, .6, .7, 0, 45, 0), (.2, 2.1, .3, .75, .55, .7, 10, 30, -12), (2.3, .5, -.5, .7, .55, .6, 0, 10, 0), (-1.9, .4, -.9, .6, .45, .6, 0, 60, 0)], [(-.2, .6, 3, .9, (0, 1)), (1.6, 1.8, 2, .6, (0, 1))])
def penchee():
    """Un haut de colonne qui s'est couche contre la pente : il descend vers +x."""
    s = Piece((-1, -1, -2), (11, 8, 4), 55); d = unit((.86, -.51, .04)); u = unit(np.cross(d, (0, 0, 1.))); w = np.cross(d, u); p = np.stack([s.x-5., s.y-3.2, s.z-.7], -1); h, a, b = p@d, p@u, p@w; q = np.hypot(a, b); t = np.arctan2(b, a); can = np.cos(12*t+.3) < -.15; m = (q < 1.36-.20*can) & (np.abs(h) < 4.7-.5*np.floor(s.h*3)/3) & (np.abs(h-.9) > .18); s.met(m); s.g_[m & can] *= .80; s.g_[m & (np.abs((h % 1.75)-.1) < .13)] *= .68; k = (np.abs(h+4.9) < .3) & (np.maximum(np.abs(a), np.abs(b)) < 1.7); s.met(k); s.met((np.abs(h+4.45) < .25) & (q < 1.55)); return s.finir(1.05, [(3, 1.2, 3, .9, (0, 1)), (6.4, 1., 2, .7, (0, 1))])
def portique():
    """Le portique du sanctuaire : deux poteaux rouges, deux traverses, un toit de tuiles turquoise aux bouts releves ; il penche un peu."""
    s = Piece((-3, 0, -2), (12, 11, 3), 61, "cube_poutre"); z = s.z-.5; x = s.x-4.5-.05*s.y; y = s.y
    for sg in (1, -1): q = np.maximum(np.abs(x-sg*3.2+sg*.03*y*0), np.abs(z)); s.met((q < .55) & (y < 7.6)); s.met((q < .8) & (y < .8), ton=.7); s.g_[(q < .55) & (np.abs(y-5.4) < .13)] = .6
    s.met((np.abs(x) < 4.6) & (np.abs(z) < .38) & (y > 5.2) & (y < 6.)); s.met((np.abs(x) < .4) & (np.abs(z) < .3) & (y >= 6) & (y < 7.4)); rel = .055*np.maximum(0, np.abs(x)-2.2)**2; s.met((np.abs(x) < 5.4) & (np.abs(z) < .55) & (y > 7.3+rel) & (y < 8.1+rel))
    for k, (la, h) in enumerate(((1.75, .0), (1.25, .5), (.75, 1.0), (.25, 1.5))): m = (np.abs(x) < 6.1-.10*k) & (np.abs(z) < la) & (y > 8.0+rel+h*.8) & (y < 8.55+rel+h*.8) & ~((x > 3.4) & (z > .5) & (s.h < .5)); s.A[m] = FLEUR; s.cube0[m] = (np.floor(s.x[m]*2)*7+k*31+(np.floor(s.z[m]*2))*13).astype(int); s.g_[m] = 1
    return s.finir(.55, [(0, .9, 3, .5, (0, 1))], 0.)
TOUT = {"rui_"+f.__name__: f for f in (debout_a, debout_b, debout_lierre, debout_lierre2, rompue, rompue_lierre, basse, souche, tombee_a, tombee_b, tambour, poutre_a, poutre_b, poutre_c, poutre_bout, poutre_debut, angle, fronton, frise, sol_frise, sol_coin, arche, tas_a, tas_b, tas_c, tas_d, penchee, portique)}
QUATRE = lambda n: "cube_tuile" if n == "rui_portique" else "cube_cerisier"
if __name__ == "__main__":   # python3 tools/vege/temples.py nom:az:el:zoom ...
    import sys; sys.path.insert(0, "tools/ile0"); import voir; from arbres_poses import Modele; from PIL import Image
    L = [q.split(":") for q in sys.argv[1:]]; W = 480; nb = 4; o = Image.new("RGB", (W*min(nb, len(L)), W*((len(L)+nb-1)//nb))); OM = (.70, .70, .56, 1., .85, .85); tot = 0
    for i, (n, az, el, zo) in enumerate(L):
        a = TOUT["rui_"+n](); mo = Modele("rui_"+n, a); tot += len(mo.cases); TX_ = (a.tb, a.tf, "mousse", QUATRE("rui_"+n)); Q = []; print(n, len(mo.cases), "cases", len(mo.faces), "faces")
        for f in mo.faces:
            d, ax = int(f["d"]), int(f["d"]) >> 1; pl = f["plan"]/4; u0, u1, v0, v1 = f["u0"]/4, f["u1"]/4, f["v0"]/4, f["v1"]/4; p = []
            for k in range(4): e = 3-k if d in (1, 3, 4) else k; u = u1 if e in (1, 2) else u0; v = v1 if e > 1 else v0; p.append((pl if ax == 0 else u, pl if ax == 1 else v, u if ax == 0 else v if ax == 1 else pl))
            c = f["ton"]/13*OM[d]; uv = [(q[2] if ax == 0 else q[0], 1-(q[2] if ax == 1 else q[1])) for q in p]; col = np.array((.80, 1., .62)) if f["tex"] == 1 else np.ones(3); Q.append((np.array(p)+(f["x"], f["y"], f["z"]), np.array(uv), TX_[f["tex"]], np.tile(col*c, (4, 1)), None, 0))
        o.paste(voir.vue("d", float(az), float(el), W=W, z=float(zo), D={"d": Q}), (i % nb*W, i//nb*W))
    print("total", tot); o.save("/tmp/ile/sc.png")
