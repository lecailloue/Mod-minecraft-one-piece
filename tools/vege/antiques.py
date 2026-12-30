"""Les vestiges antiques des ruines d'Elyshimasi : colonnes doriques entieres ou rompues, tambours tombes, entablements, fronton brise, l'arc de la tholos.
Unite : 1/16 de bloc, comme dans sculptures.py. Tout est taille dans le meme vieux marbre, puis « vieilli » : mousse au pied et sur le dessus, coulures sombres, eclats."""
import numpy as np
from atelier import rot, rg
from formes import unit, DOUBLE
A_ = lambda *v: np.array(v, float); AN, CA, MS, LI, AD = "sc_antique", "sc_antique_c", "sc_antique_m", "sc_antique_l", "sc_antique_d"
def bruit(nom, k, n=6):
    """Un bruit doux dans l'espace, de l'ordre de -1 a 1 ; k : la frequence (par unite)."""
    r = rg(nom); K = unit(r.normal(0, 1, (n, 3)))*(2*np.pi*k*r.uniform(.6, 1.5, n))[:, None]; h = r.random(n)*6.28; return lambda p: np.sin(np.asarray(p)@K.T+h).sum(-1)/n**.5
def vieillir(b, mousse=1.0, sol=13., de=0, propre=None):
    """La patine des siecles. mousse : plus c'est bas, plus il y en a ; sol : la hauteur ou l'humidite remonte."""
    f, g, Q = bruit(b.nom+"m", .022), bruit(b.nom+"c", .016), b.q[:de]
    for p, uv, mat, c, n, fl in b.q[de:]:
        if p[:, 1].max() < .05: continue   # sous terre
        if propre is not None and propre(p.mean(0), n): Q.append([p, uv, mat, c, n, fl]); continue   # la, la pluie a lave la pierre
        if mat in (AN, CA, AD):
            hum = lambda q: f(q)+.62*max(0, n[1])+(1.05*np.exp(-np.maximum(0, q[..., 1])/sol) if sol else 0); s = hum(p.mean(0)); mat = MS if s > mousse else LI if s > mousse-.42 and mat == AN else mat
            t = np.clip((hum(p)-mousse+.8)/1.2, 0, 1)[:, None]; d = np.clip(g(p*A_(1, .22, 1))-.35, 0, 1)[:, None]; c = c*(1-.34*t*A_(.55, .34, .95))*(1-d*A_(.24, .25, .27))
        Q.append([p, uv, mat, c, n, fl])
    b.q = Q
def dessus(b, bord, mat, r, creux=2.4):
    """La cassure : du bord dechire vers le milieu, une surface rugueuse ; r : le hasard."""
    o = bord.mean(0); n = len(bord); up = unit(np.cross(bord[n//4]-o, bord[0]-o)); up = up if up@b._haut > 0 else -up; P = [bord]
    for k, a in ((.66, 1.), (.32, 1.4)): P.append(o+(bord-o)*k+up*(r.uniform(-1, .6, n)*creux*a)[:, None])
    c = o-up*creux*.6
    for i in range(3):
        for j in range(n):
            k = (j+1) % n; q = [P[i][j], P[i][k], P[i+1][k], P[i+1][j]] if i < 2 else [P[2][j], P[2][k], c, c]; v = np.cross(np.asarray(q[2])-q[0], np.asarray(q[3])-q[1]); b.face(q if v@up > 0 else [q[1], q[0], q[3], q[2]], mat, r.uniform(.88, 1.06))
def fut(b, y0, y1, r=(12.6, 9.8), Y=(0., 127.), n=16, tam=26., rompu=0., g=0, joints=True):
    """Un fut cannele fait de tambours un peu decales ; rompu : la profondeur de la cassure du haut."""
    R = rg(b.nom+f"fut{g}"); t = np.arange(2*n)*np.pi/n; can = np.where(np.arange(2*n) % 2 == 0, 1., .87); ray = lambda y: r[0]+(r[1]-r[0])*np.clip((y-Y[0])/(Y[1]-Y[0]), 0, 1)**1.25; k = max(1, round((y1-y0)/tam)); e = np.linspace(y0, y1, k+1); b._haut = A_(0, 1, 0)
    for i in range(k):
        a, z = e[i], e[i+1]; o = R.normal(0, .38, 2)*(i > 0); ph = R.normal(0, .035)*(i > 0); L = np.array([a, a+.9, a+5, z-5, z-.9, z]); F = np.array([.945, 1, 1, 1, 1, .945]); ry = np.array([ray(y) for y in L])*F; rr = ry[:, None]*can[None]; yy = np.broadcast_to(L[:, None], rr.shape).copy()
        for _ in range(int(R.integers(1, 4))):   # des eclats sur les aretes des tambours
            w = np.clip(1.25-np.abs((t-R.random()*6.28+np.pi) % (2*np.pi)-np.pi)/R.uniform(.22, .5), 0, 1)*R.uniform(1.6, 4.); h = R.random() < .5; rr[(0, 1) if h else (5, 4), :] -= w*np.array((1., .9))[:, None]; rr[2 if h else 3] -= w*.18
        if rompu and i == k-1:
            p = R.random()*6.28; coupe = z-rompu*(.5+.5*np.cos(t-p))-np.repeat(R.uniform(0, 1, n), 2)*rompu*.28-R.uniform(0, 1, 2*n)*rompu*.08; coupe = np.maximum(coupe, a+3); yy = np.minimum(yy, coupe-np.array([5, 4, 3, 2, 1, 0])[:, None]*.5); yy[5] = coupe; rr[5] = ray(z)*can; rr[4] = ray(z)*can
        P = np.stack([o[0]+rr*np.cos(t+ph), yy, o[1]-rr*np.sin(t+ph)], 2); b.nappe(P, AN, sens=False if 0 else True, haut=None if rompu and i == k-1 else (CA if i == k-1 else None), bas=CA if i == 0 and y0 > 1 else None)
        if rompu and i == k-1: dessus(b, P[-1], CA, R)
        if i: q = ray(a)*.79; b.nappe([np.stack([q*np.cos(t[::4]), np.full(n//2, a+y), -q*np.sin(t[::4])], 1) for y in (-6, 6)], CA, c=np.full((2, n//2), .62))   # l'ame du fut, au fond des joints
def plaque(b, poly, y0, y1, bis=.7, coupes=()):
    """Une dalle a contour libre (x, z), aretes cassees ; coupes : les cotes arraches, a vif."""
    p = np.asarray(poly, float); n = len(p); aire = sum(p[k][0]*p[(k+1) % n][1]-p[(k+1) % n][0]*p[k][1] for k in range(n)); c = p.mean(0); d = unit(p-c); f = lambda q, y: np.stack([q[:, 0], np.full(len(q), float(y)), q[:, 1]], 1); P = [f(p-d*bis, y0), f(p, y0+bis), f(p, y1-bis), f(p-d*bis, y1)]
    for i in range(3):
        for j in range(n): k = (j+1) % n; q = [P[i][j], P[i][k], P[i+1][k], P[i+1][j]]; b.face(q[::-1] if aire > 0 else q, CA if j in coupes else AN, 1.08 if i != 1 else 1.)
    for r, sg in ((P[0], -1), (P[3], 1)):
        o = r.mean(0)
        for j in range(n): k = (j+1) % n; v = np.cross(r[j]-o, r[k]-o)[1]*sg; b.face([o, r[j], r[k], r[k]] if v > 0 else [o, r[k], r[j], r[j]], AN)
def chapiteau(b, y, r=9.8, coin=None):
    """Le chapiteau dorique : trois filets, la coupe evasee, le tailloir carre (un coin parfois arrache)."""
    n = 24; t = np.arange(n)*2*np.pi/n; an = lambda h, k: np.stack([r*k*np.cos(t), np.full(n, y+h), -r*k*np.sin(t)], 1); b.nappe([an(h, k) for h, k in ((0, .95), (.5, 1.04), (1.3, 1.04), (1.5, .99), (2.0, 1.07), (2.8, 1.07), (3.0, 1.03), (5.6, 1.28), (8.2, 1.49), (9.4, 1.54), (10., 1.46))], AN)
    a = r*1.58; P = [(-a, -a), (a, -a), (a, a), (-a, a)]; coupes = ()
    if coin is not None: i = coin; p, q, s = np.array(P[i]), np.array(P[i-1]), np.array(P[(i+1) % 4]); m = p*.55; new = [tuple(p+(q-p)*.44), tuple(m+(q-p)*.10), tuple(m+(s-p)*.14), tuple(p+(s-p)*.36)]; P = P[:i]+new+P[i+1:]; coupes = (i, i+1, i+2)
    plaque(b, P, y+10, y+17, .7, coupes)
# l'entablement : la coupe, du bas vers le haut (saillie, hauteur) ; architrave a deux bandes, filet, frise, corniche
COUPE = [(11.2, 0), (11.2, 5), (12, 5.3), (12, 10.6), (13.5, 11), (13.5, 12.8), (11.8, 13.2), (11.8, 23.4), (13.4, 24), (13.4, 25.2), (15.6, 25.6), (15.6, 29.4), (14.6, 30.2), (14.6, 32)]
def balaye(b, O, D, coupe, mat=AN, arrache=(0, 0), dedans=None, H=None, g=0):
    """Fait courir une moulure le long de O (des points), D : vers le dehors ; arrache : les bouts dechires (profondeur au debut, a la fin)."""
    R = rg(b.nom+f"bal{g}"); O, D = np.asarray(O, float), np.asarray(D, float); C = [*coupe]+[(-x, y) for x, y in (dedans or coupe)[::-1]]; C = np.array(C); m, n = len(O), len(C); H = np.tile(A_(0, 1, 0), (m, 1)) if H is None else np.asarray(H, float); P = O[:, None]+D[:, None]*C[None, :, :1]+H[:, None]*C[None, :, 1:]
    for bout, a in ((0, arrache[0]), (-1, arrache[1])):
        if a: d = unit(O[1]-O[0]) if bout == 0 else unit(O[-2]-O[-1]); w = R.uniform(0, 1, n); w = .5*w+.5*np.clip(C[:, 1]/max(1, C[:, 1].max()), 0, 1); w = (w+np.roll(w, 1))/2; P[bout] += d*(w*a)[:, None]
    ref = np.cross(P[0, 1]-P[0, 0], P[1, 0]-P[0, 0])@D[0] > 0
    for i in range(m-1):
        for j in range(n): k = (j+1) % n; q = [P[i, j], P[i, k], P[i+1, k], P[i+1, j]]; b.face(q if ref else q[::-1], mat)
    for bout, s in ((0, 1), (-1, -1)):   # les bouts : en eventail depuis le milieu
        d = unit(O[1]-O[0]) if bout == 0 else unit(O[-1]-O[-2]); d = -d if bout == 0 else d; r = P[bout]; o = r.mean(0)-d*(3. if arrache[bout] else 0)
        dir_ = sum(np.cross(r[j]-o, r[(j+1) % n]-o) for j in range(n))@d > 0
        for j in range(n): k = (j+1) % n; b.face([o, r[j], r[k], r[k]] if dir_ else [o, r[k], r[j], r[j]], CA, R.uniform(.88, 1.04), fl=DOUBLE if arrache[bout] else 0)
    return P
def triglyphe(b, o, u, d, a=-5.6, z=5.6):
    """Trois barres verticales sur la frise, et leurs gouttes sous le filet ; a..z : la part gardee (au bout d'un bloc, la moitie)."""
    T = b.T; w = np.cross(u, A_(0, 1, 0)); w = w if w@d > 0 else -w; M = np.stack([u, A_(0, 1, 0), np.cross(u, A_(0, 1, 0))], 1); b.T = (T[0]@M, T[0]@np.asarray(o, float)+T[1]); s = 1 if (np.cross(u, A_(0, 1, 0))@d) > 0 else -1
    for x0, x1 in ((-5.6, -2.5), (-1.5, 1.5), (2.5, 5.6)):
        c, e = max(a, x0), min(z, x1)
        if e-c > .4: b.boite((c, 13.2, s*11.6), (e, 22, s*13.0), AN, bis=.3); b.boite((c+.4, 9.2, s*11.6), (e-.4, 10.9, s*13.0), AN)
    if z-a > 1: b.boite((a, 21.8, s*11.6), (z, 23.4, s*13.2), AN)
    b.T = T
def droit(b, x0, x1, arr=(0, 0), trig=(0, 32, 64), y=0., g=0):
    xs = np.arange(x0, x1+.1, (x1-x0)/max(1, round((x1-x0)/16))); balaye(b, [(x, y, 0) for x in xs], [(0, 0, 1)]*len(xs), COUPE, arrache=arr, g=g)
    for x in trig:
        for d in (1, -1): x0-1 < x < x1-arr[1]*.8+1 and triglyphe(b, (x, y, 0), A_(1, 0, 0), A_(0, 0, d), max(-5.6, x0-x), min(5.6, x1-x))
def feuille(b, o, d, n, L, l, c):
    """Une feuille de lierre, pliee le long de sa nervure : deux pans."""
    d = unit(d); n = unit(n-d*(n@d)); w = np.cross(d, n); m, e = o-n*l*.3, o+d*L; [b.face([o-d*L*.12, o+d*L*.25+w*s*l-n*l*.35, e, o+d*L*.45+n*l*.1][::s], "sc_feuille", c*(1.08 if s > 0 else .9), fl=DOUBLE) for s in (1, -1)]
def lierre(b, R, r=11.5, y0=0., y1=90., a0=0., tours=.35, n=26, dens=2, taille=1.):
    """Un lierre qui grimpe en tournant autour d'un fut, et ses feuilles."""
    t = np.linspace(0, 1, n); a = a0+tours*6.28*t+.25*np.sin(t*9+a0); q = r*(1-.2*t)+.5; P = np.stack([q*np.cos(a), y0+(y1-y0)*t, q*np.sin(a)], 1); b.tube(P, np.linspace(.9, .35, n)*taille, "sc_tige", 5)
    for i in range(1, n):
        for _ in range(dens+(i < n*.6)):
            e = unit(A_(np.cos(a[i]), 0, np.sin(a[i]))); w = A_(-e[2], 0, e[0]); s = R.uniform(-1, 1); o = P[i]+w*s*4.2*taille+(0, R.uniform(-2, 2), 0); feuille(b, o+e*.9, w*s*.8+A_(0, R.uniform(-.9, .35), 0)+e*.25, e+A_(0, .45, 0), R.uniform(4.4, 6.6)*taille, R.uniform(2., 2.9)*taille, R.uniform(.78, 1.18))
def fond(b, y, r, g, n=16):
    """Le dessous d'un morceau de fut arrache."""
    R = rg(b.nom+f"fond{g}"); k = 2*n; t = np.arange(k)*np.pi/n; can = np.where(np.arange(k) % 2 == 0, 1., .87)*.945; f = lambda q, h: np.stack([r*q*can*np.cos(t), y+h, r*q*can*np.sin(t)], 1); P = [f(1, np.zeros(k)), f(.6, -R.uniform(0, 2.6, k))]; c = A_(0, y-1.5, 0)
    for j in range(k):
        m = (j+1) % k
        for q in ([P[0][j], P[0][m], P[1][m], P[1][j]], [P[1][j], P[1][m], c, c]): v = np.cross(q[2]-q[0], q[3]-q[1]); b.face(q if v[1] < 0 else [q[1], q[0], q[3], q[2]], CA, R.uniform(.88, 1.05))
def tambour(b, o, R, h=24., r=(12.4, 11.6), g=0, n=16):
    """Un tambour detache, pose dans l'espace."""
    T = b.T; b.T = (T[0]@R, T[0]@np.asarray(o, float)+T[1]); fut(b, 0, h, r, (0, h), n, h, g=g); k = 2*n; t = np.arange(k)*np.pi/n; can = np.where(np.arange(k) % 2 == 0, 1., .87); Q = np.stack([r[0]*.945*can*np.cos(t), np.zeros(k), r[0]*.945*can*np.sin(t)], 1); c = A_(0, 0, 0)
    for j in range(k): q = [c, Q[j], Q[(j+1) % k], Q[(j+1) % k]]; v = np.cross(q[1], q[2]); b.face(q if v[1] < 0 else [c, Q[(j+1) % k], Q[j], Q[j]], CA)
    for y in (0, h): b.boite((-1.6, y-.3, -1.6), (1.6, y+.3, 1.6), "sc_creux")   # le trou du goujon
    b.T = T
def graver(sculpture, courbe, anneau, grecque):
    C2 = dict(dec=(.5, .5))
    @sculpture("colonne_antique", "Colonne antique", "Ancient Column", **C2)
    def _(b): fut(b, 0, 127); chapiteau(b, 127, coin=2); vieillir(b)
    @sculpture("colonne_lierre", "Colonne au lierre", "Ivy-Clad Column", **C2)
    def _(b): fut(b, 0, 127); chapiteau(b, 127); vieillir(b, .85, 18); R = rg("lierre"); lierre(b, R, 12.6, 0, 104, .6, .55, 30); lierre(b, R, 12.8, 0, 58, 3.4, -.3, 18)
    @sculpture("colonne_rompue", "Colonne rompue", "Broken Column", **C2)
    def _(b): fut(b, 0, 84, rompu=20); vieillir(b, .95)
    @sculpture("colonne_basse", "Colonne brisée", "Shattered Column", **C2)
    def _(b): fut(b, 0, 46, rompu=13); vieillir(b, .85, 18); lierre(b, rg("lierre_bas"), 12.8, 0, 40, 2.2, .3, 14)
    @sculpture("colonne_souche", "Souche de colonne", "Column Stump", **C2)
    def _(b): fut(b, 0, 19, rompu=8, tam=19); vieillir(b, .75, 18)
    @sculpture("colonne_effondree", "Colonne effondrée", "Fallen Column", **C2)
    def _(b):
        x = 0.; R = rg("effondree")
        for i, (h, ecart, lacet, tang) in enumerate(((26, 0, 3, 0), (25, 2.0, -5, 1), (26, 5.5, 8, -2), (24, 7, -14, 3))): r0 = 12.4-.65*i; x += ecart; tambour(b, (x, r0*.93-1.2-.5*i, (0, .6, 2.4, 4.6)[i]), rot(ay=lacet)@rot(az=-90+tang), h, (r0, r0-.65), g=i); x += h
        T = b.T; b.T = (T[0]@rot(ay=24)@rot(az=-68, ax=10), T[0]@A_(x+13, 13.5, 6)+T[1]); chapiteau(b, -8, 9.8, coin=1); fut(b, -14, -8, (10, 9.8), (-14, -8), tam=6, g=9); fond(b, -14, 10, 6); b.T = T; vieillir(b, .80, 9)
    @sculpture("tambour_tombe", "Tambour de colonne", "Column Drum", **C2)
    def _(b): tambour(b, (-1, 1.5, 0), rot(az=-9, ax=6), 23, g=1); vieillir(b, .8, 12)
    @sculpture("chapiteau_tombe", "Chapiteau tombé", "Fallen Capital", **C2)
    def _(b): T = b.T; b.T = (T[0]@rot(ay=20)@rot(az=152, ax=14), T[0]@A_(-3, 20, 2)+T[1]); chapiteau(b, 0, 9.8, coin=0); fut(b, -7, 0, (10.2, 9.8), (-7, 0), tam=7, g=3); fond(b, -7, 10.2, 5); b.T = T; vieillir(b, .8, 10)
    @sculpture("entablement", "Entablement antique", "Ancient Entablature", **C2)
    def _(b): droit(b, 0, 64); vieillir(b, 1.15, 0)
    @sculpture("entablement_angle", "Angle d'entablement", "Entablature Corner", **C2)
    def _(b):
        O = [(x, 0, 0) for x in (64, 48, 32, 16, 0)]+[(0, 0, -z) for z in (16, 32, 48, 64)]; D = [(0, 0, 1)]*4+[(-1, 0, 1)]+[(-1, 0, 0)]*4; balaye(b, O, D, COUPE)
        for x in (32, 64): [triglyphe(b, (x, 0, 0), A_(1, 0, 0), A_(0, 0, d), -5.6, 5.6 if x < 64 else 0) for d in (1, -1)]; [triglyphe(b, (0, 0, -x), A_(0, 0, 1), A_(d, 0, 0), -5.6 if x < 64 else 0, 5.6) for d in (1, -1)]
        triglyphe(b, (-6, 0, 0), A_(1, 0, 0), A_(0, 0, 1)); triglyphe(b, (0, 0, 6), A_(0, 0, 1), A_(-1, 0, 0)); vieillir(b, 1.1, 0)
    @sculpture("entablement_rompu", "Entablement brisé", "Broken Entablature", **C2)
    def _(b): droit(b, 0, 58, (0, 24)); vieillir(b, 1.05, 0)
    @sculpture("entablement_tombe", "Entablement tombé", "Fallen Entablature", **C2)
    def _(b): b.pose(rot(ay=14)@rot(az=-13, ax=38), (-6, 12, 0)); droit(b, 0, 60, (9, 20), (32,)); b.pose(); vieillir(b, .75, 10)
    @sculpture("fronton_brise", "Fronton brisé", "Broken Pediment", **C2)
    def _(b):
        p = .27; h = lambda x: (min(x, 320-x)+16)*p; xs = [-15, 0, 16, 32, 48, 64, 80, 96, 112, 128, 144, 160, 172, 184]; b._haut = A_(0, 1, 0)
        X = xs+[190, 197, 203, 211, 219]; Y = [max(.4, h(x)-1) for x in xs]+[33, 25, 22, 10, 7]   # le tympan, et sa cassure en escalier
        for i in range(len(X)-1):
            a, c, u, v = X[i], X[i+1], Y[i], Y[i+1]; b.face([(a, 0, 7), (c, 0, 7), (c, v, 7), (a, u, 7)], AN); b.face([(c, 0, -9), (a, 0, -9), (a, u, -9), (c, v, -9)], AN)
            if i >= len(xs)-1: b.face([(a, u, 7), (c, v, 7), (c, v, -9), (a, u, -9)], CA)
        b.face([(219, 0, 7), (219, 0, -9), (219, 7, -9), (219, 7, 7)], CA); M = [(12.6, -1), (12.6, .8), (15.6, 1.4), (15.6, 5.2), (14.4, 6), (14.4, 7.4)]; Q = [-16, 16, 48, 80, 112, 144, 160, 176, 194]; balaye(b, [(x, h(x), 0) for x in Q], [(0, 0, 1)]*len(Q), M, arrache=(0, 12), dedans=[(13.5, -1), (13.5, 7.4)])
        c = A_(160, 20, 7); t = np.arange(20)*2*np.pi/20; an = lambda r, z: np.stack([c[0]+r*np.cos(t), c[1]+r*np.sin(t), np.full(20, c[2]+z)], 1); P = [an(12.6, 0), an(12.6, 1.8), an(11.4, 2.6), an(10.2, 1.6), an(6, 2.2), an(3, 3.6), an(1.2, 4.2)]
        for i in range(len(P)-1):
            for j in range(20): k = (j+1) % 20; b.face([P[i][j], P[i][k], P[i+1][k], P[i+1][j]], AN)
        o3 = P[-1].mean(0); [b.face([o3, P[-1][j], P[-1][(j+1) % 20], P[-1][(j+1) % 20]], AN) for j in range(20)]
        for sg in (-1, 1):   # deux rameaux de laurier encadrent le bouclier
            n = 14 if sg < 0 else 6; s = np.linspace(0, 1, n); G = np.stack([160+sg*(17+s*(92 if sg < 0 else 26)), 9+9*np.sin(s*2.6)*(1-s)+2*s, np.full(n, 7.6)], 1); b.tube(G, .8, AN, 5)
            for i in range(1, n): d = unit(G[i]-G[i-1]); k = 1-.45*s[i]; [b.feuille(G[i], d*.8+A_(0, e*.75, 0), (0, 0, 1), 8.6*k, 2.5*k, AN, 1.) for e in (1, -1)]
        for i in range(7): a = np.radians(90+(i-3)*24); b.feuille((-7, 11.5, 1), (np.cos(a), np.sin(a), 0), (0, 0, 1), 15-abs(i-3)*2.3, 2.6, AN)   # la palmette du coin
        b.boite((-14, 4.5, -4), (0, 12.5, 5), AN, bis=.6); vieillir(b, 1.0, 0)
    @sculpture("tholos_arc", "Arc de la tholos", "Tholos Arc", **C2)
    def _(b):
        R0, pas = 104., np.radians(36); o = A_(0, 0, -R0)   # le milieu de la rotonde est derriere la colonne du centre
        for i in (-1, 0, 1): b.pose(None, o+R0*A_(np.sin(i*pas), 0, np.cos(i*pas))); fut(b, 0, 127, g=i+5); b.pose(rot(ay=np.degrees(i*pas)), o+R0*A_(np.sin(i*pas), 0, np.cos(i*pas))); chapiteau(b, 127, coin={-1: 3, 0: None, 1: 1}[i])
        b.pose(None, (0, 144, 0)); th = np.linspace(-1.42*pas, 1.30*pas, 15); D = np.stack([np.sin(th), 0*th, np.cos(th)], 1); balaye(b, o+R0*D, D, COUPE, arrache=(13, 16))
        for i in np.arange(-2, 3)*.5:
            for s in (1, -1): d = A_(np.sin(i*pas), 0, np.cos(i*pas)); triglyphe(b, o+R0*d, A_(np.cos(i*pas), 0, -np.sin(i*pas)), d*s)
        th = np.linspace(-.62*pas, .95*pas, 8); D = np.stack([np.sin(th), 0*th, np.cos(th)], 1); balaye(b, o+R0*D+(0, 32, 0), D, [(13, 0), (13, 5), (14.6, 6), (14.6, 10), (12, 12)], arrache=(12, 9), dedans=[(4, 0), (4, 12)], g=1)   # un reste du premier rang du toit
        b.pose(); vieillir(b, 1.0, 14); R = rg("lierre_tholos"); T = b.T; d = o+R0*A_(np.sin(-pas), 0, np.cos(-pas)); b.T = (T[0], d); lierre(b, R, 12.7, 0, 92, 1.4, .5, 26); b.T = T

