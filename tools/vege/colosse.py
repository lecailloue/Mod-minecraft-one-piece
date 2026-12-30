"""Le dieu endormi : un colosse de marbre couche sur le cote, a demi pris dans la colline. Barbe et cheveux en grosses vagues, couronne de laurier, drape a frise grecque,
une main posee dans l'herbe, le socle qui le portait. Tout est taille dans des cubes d'un demi-bloc, comme les arbres sculptes (sculpte.py), et range en morceaux d'un bloc.
Le repere de travail : X vers la droite, Y vers le haut, Z vers celui qui regarde, en blocs ; Y = 0 : le dessus de l'herbe."""
import numpy as np
from scipy import ndimage as nd
import sculpte as S
from sculpte import BOIS, FEUILLE, MOUSSE, FLEUR, Q4
unit = lambda v: np.asarray(v, float)/np.linalg.norm(v); tri = lambda x: np.abs((x/np.pi) % 2-1)*2-1   # une onde en dents, de -1 a 1
def lisse(a, b, k):
    """Reunion fondue de deux solides."""
    h = np.clip(.5+.5*(b-a)/k, 0, 1); return b*(1-h)+a*h-k*h*(1-h)
class Taille(S.Arbre):
    """Un bloc de marbre : on ajoute et on retire des solides (f < 0 : dedans), au demi-bloc pres."""
    def __init__(s, lo, hi, g):
        super().__init__("pierre", "", g); s.lo = np.array(lo); s.n2 = (np.array(hi)-lo)*2; s.tb, s.tf = "cube_statue", "cube_laurier"; s.P = np.stack(np.meshgrid(*[lo[a]+(np.arange(s.n2[a])+.5)/2 for a in range(3)], indexing="ij"), -1).astype(np.float32); s.H = np.zeros(s.n2, bool); s.ton = np.ones(s.n2, np.float32)
    def zone(s, c, r): a = [slice(max(0, int((c[i]-r-s.lo[i])*2)), max(0, min(s.n2[i], int((c[i]+r-s.lo[i])*2)+2))) for i in range(3)]; return tuple(a)
    def boule(s, c, r, R=None, plus=True, bruit=0.):
        """Un ellipsoide ; R : ses axes en lignes."""
        r = np.broadcast_to(np.asarray(r, float), (3,)); z = s.zone(c, r.max()+1+bruit); p = s.P[z]-np.asarray(c, float); p = p@np.asarray(R).T if R is not None else p; d = np.sqrt(((p/r)**2).sum(-1)); d = (d-1)*r.min()+(bruit*(s.R.random(d.shape)-.5)*2 if bruit else 0); s.H[z] = s.H[z] | (d < 0) if plus else s.H[z] & ~(d < 0); return z
    def tube(s, pts, r, plat=1., n=None, plus=True):
        """Un cordon le long de points, d'epaisseur variable ; plat, n : aplati dans la direction n."""
        pts = np.asarray(pts, float); r = np.interp(np.linspace(0, 1, len(pts)), np.linspace(0, 1, len(np.atleast_1d(r))), np.atleast_1d(r)); n = None if n is None else unit(n)
        for a, b, ra, rb in zip(pts[:-1], pts[1:], r[:-1], r[1:]):
            z = s.zone((a+b)/2, np.linalg.norm(b-a)/2+max(ra, rb)+.6); p = s.P[z]-a; e = b-a; t = np.clip((p@e)/(e@e+1e-9), 0, 1); q = p-t[..., None]*e
            if n is not None: h = q@n; q = q+n*(h/plat-h)[..., None]
            m = np.linalg.norm(q, axis=-1) < ra+(rb-ra)*t; s.H[z] = s.H[z] | m if plus else s.H[z] & ~m
    def boite(s, c, R, a, b, plus=True):
        """Un pave oriente : axes R (lignes), de a a b autour de c."""
        a, b = np.asarray(a, float), np.asarray(b, float); m = (a+b)/2; z = s.zone(np.asarray(c)+m@np.asarray(R), np.linalg.norm(b-a)/2+1); p = (s.P[z]-np.asarray(c, float))@np.asarray(R).T; q = ((p > a) & (p < b)).all(-1); s.H[z] = s.H[z] | q if plus else s.H[z] & ~q
    def fut(s, c, axe, r, L, n=14, bruit=.0):
        """Un troncon de colonne cannelee, d'axe quelconque ; le bout est dechire."""
        d = unit(axe); u = unit(np.cross(d, (.13, .2, 1.))); w = np.cross(d, u); z = s.zone(c, L/2+r+1); p = s.P[z]-np.asarray(c, float); h = p@d; a, b = p@u, p@w; t = np.arctan2(b, a); q = np.hypot(a, b); k = np.cos(n*t); m = (q < r+.26*np.sign(k)) & (h > -L/2) & (h < L/2+bruit*(np.sin(t*2+1)+.6*np.sin(t*5))); s.H[z] |= m; s.ton[z] = np.where(m & (k < 0) & (q > r-.9), .80, s.ton[z])
    def acheve(s, mousse=.9, lierre=(), traits=None, racine=None, propre=True, fleurs=0.):
        """Passe au quart de bloc : gravures, mousse, lierre qui pend, racine ; puis l'ombre et le ton de chaque cube."""
        for _ in range(2*propre): v = ~s.H & (nd.convolve(s.H.astype(np.int16), np.ones((3, 3, 3), np.int16), mode="constant") > 19); s.H |= v   # les poches ou l'oeil n'entre pas
        if propre: s.H &= nd.convolve(s.H.astype(np.int16), np.ones((3, 3, 3), np.int16), mode='constant') > 6
        lab, k = nd.label(s.H, np.ones((3, 3, 3))) if propre else (None, 0)
        if k > 1: t = nd.sum(s.H, lab, np.arange(1, k+1)); s.H &= np.isin(lab, np.flatnonzero(t > 60)+1)   # rien ne flotte
        s.H[:, :max(0, int((-1-s.lo[1])*2))] = False   # sous terre, rien ne se voit
        s.M = M = np.kron(s.H, np.ones((2, 2, 2), np.uint8)).astype(np.uint8)*BOIS; s.cube = getattr(s, "cube0", np.zeros(M.shape, np.int32)); R = s.R; n = M.shape; grav = np.ones(n, np.float32)
        if traits is not None: traits(s, M, grav)
        if racine is not None:
            for p, r in racine:
                p = S.spline(p, .2)
                for q, e in zip(p, np.interp(np.linspace(0, 1, len(p)), np.linspace(0, 1, len(r)), r)):
                    i = ((q-s.lo)*Q4).astype(int); k = int(e*Q4)+1; sl = tuple(slice(max(0, i[a]-k), min(n[a], i[a]+k+1)) for a in range(3)); g = [(np.arange(sl[a].start, sl[a].stop)+.5)/Q4+s.lo[a]-q[a] for a in range(3)]; d = g[0][:, None, None]**2+g[1][None, :, None]**2+g[2][None, None, :]**2; M[sl][d <= e*e] = FLEUR; x, y, z = np.indices(d.shape); s.cube[sl][d <= e*e] = ((x//2)*37+(y//2)*41+(z//2)*7+int(q[0]*3)*101)[d <= e*e]
        pose = lambda x, y, z, c: 0 <= x < n[0] and 0 <= y < n[1] and 0 <= z < n[2] and M[x, y, z] == 0 and (M.__setitem__((x, y, z), FEUILLE), s.cube.__setitem__((x, y, z), c))
        dehors = nd.uniform_filter((M > 0).astype(np.float32), 5, mode="constant"); haut = (M == BOIS) & (np.roll(M, -1, 1) == 0); br = nd.gaussian_filter(R.random(n).astype(np.float32), (4, 2, 4)); br = (br-br.mean())/br.std(); pl = nd.uniform_filter(haut.astype(np.float32), (9, 3, 9), mode="constant")*3
        m = haut & (br+1.2*pl > 2.35-mousse); M[m] = MOUSSE; br2 = nd.gaussian_filter(R.random(n).astype(np.float32), 1.6); br2 = (br2-br2.mean())/br2.std(); T = np.argwhere(m & (br2 > .55)); [pose(x, y+1, z, int(x//2*7+z//2*13)) for x, y, z in T]   # la mousse s'epaissit en touffes
        for x0, z0, l, w, f in lierre:   # le lierre pend du haut d'une face ; f : le cote ou il descend
            ax = np.array(f); la = np.array((ax[1], ax[0])); i0, k0 = int((x0-s.lo[0])*Q4), int((z0-s.lo[2])*Q4)
            for c in range(-int(w*2), int(w*2)+1):
                L = int(l*Q4*R.uniform(.45, 1.)); a = np.array((i0, k0))+la*c
                if not (0 <= a[0] < n[0] and 0 <= a[1] < n[2]): continue
                col = np.flatnonzero(M[a[0], :, a[1]] == BOIS)
                if not len(col): continue
                y, b = int(col.max())+1, a.copy(); dur = lambda q, y: M[q[0], y, q[1]] in (BOIS, MOUSSE, FLEUR)
                for q in range(L+8):   # il rampe vers le bord, puis tombe
                    if y < 2 or y > n[1]-4 or not (2 < b[0] < n[0]-3 and 2 < b[1] < n[2]-3): break
                    k = c//2*31+y//3*7; R.random() < .88 and pose(b[0], y, b[1], k)
                    if R.random() < .20: e = b+ax*1; pose(e[0], y, e[1], k+1)
                    if not dur(b, y-1): y -= 1
                    elif dur(b+ax, y): y += 1
                    else: b = b+ax
        if fleurs: f = (M == FEUILLE) & (dehors < .45) & (np.kron(R.random(tuple(k//2 for k in n)), np.ones((2, 2, 2))) < fleurs); M[f] = FLEUR; x, y, z = np.nonzero(f); s.cube[f] = x//2*7+y//2*131+z//2*17
        o = nd.gaussian_filter((M > 0).reshape(n[0]//2, 2, n[1]//2, 2, n[2]//2, 2).mean((1, 3, 5)).astype(np.float32), 1.5); G_ = np.stack(np.gradient(o), -1); G_ = -G_/np.maximum(np.linalg.norm(G_, axis=-1, keepdims=True), 1e-5); lum = np.clip(.84+.30*(G_@unit((-.45, .75, .50)).astype(np.float32)), .52, 1.); lum = np.kron(lum, np.ones((2, 2, 2), np.float32))   # la lumiere d'une fin d'apres-midi, cuite dans la pierre : le relief se lit de loin
        s.mousse = 0; s.ombre(.10); o = (M > 0).astype(np.float32); t = 1.76-1.58*nd.gaussian_filter(o, 2.3)-.22*nd.gaussian_filter(o, 7.); q = tuple(k//2 for k in n); air = (1-o).reshape(q[0], 2, q[1], 2, q[2], 2); t = np.kron((t.reshape(air.shape)*air).sum((1, 3, 5))/np.maximum(1, air.sum((1, 3, 5))), np.ones((2, 2, 2), np.float32)); s.t = (np.clip(t, .30, 1)*255).astype(np.uint8); w = np.isin(M, (BOIS,)); x, y, z = np.nonzero(w); pal = np.random.default_rng(s.g+3).random(8192).astype(np.float32); b = s.b.astype(np.float32); b[w] = 255*(1-.055*pal[(x//2*73+y//2*1511+z//2*3019) % 8192]-.03*pal[(x//4*19+y//4*131+z//4*977) % 8192])*grav[w]*lum[w]*np.kron(s.ton, np.ones((2, 2, 2), np.float32))[w]; w = M == MOUSSE; x, y, z = np.nonzero(w); b[w] = 255*(1-.22*pal[(x//1*73+y*1511+z//1*3019) % 8192]); s.b = np.clip(b, 0, 255).astype(np.uint8); return s
CLE = ["#######.", "#.....#.", "#.###.#.", "#.#...#.", "#.#####.", "#.......", "########"]
def tete(s, ech, hc, A):
    """La tete du dieu : u vers la gauche de son visage, v vers le sommet du crane, w vers l'avant ; hc : le milieu, A : les trois axes, ech : la taille d'une unite en blocs."""
    R = s.R; m = lambda *p: hc+ech*(np.asarray(p, float)@A); mm = lambda L: [m(*p) for p in L]; e = ech
    s.boule(m(0, 2.6, -1.4), np.array((7.9, 8.8, 8.8))*e, A); s.boule(m(0, -1.2, 1.4), np.array((6.7, 7.8, 7.4))*e, A); s.boule(m(0, 4.8, 3.2), np.array((6.6, 4.6, 5.0))*e, A)   # le crane, la face, le front
    for g in (1, -1):
        s.boule(m(4.1*g, -1.6, 5.4), np.array((2.6, 2.4, 2.4))*e, A)   # la pommette
        s.boule(m(3.4*g, 1.0, 9.1), np.array((2.95, 2.35, 3.4))*e, A, False); s.tube(mm([(1.2*g, .2, 7.2), (1.5*g, .6, 6.9)]), .5*e)   # l'orbite
        z = s.boule(m(3.4*g, .75, 5.9), np.array((2.0, 1.25, 1.75))*e, A); p = (s.P[z]-hc)@A.T/e; s.ton[z] = np.where(((p-(3.4*g, .75, 5.9))**2/np.array((2.2, 1.45, 2.1))**2).sum(-1) < 1, 1.10, s.ton[z])   # l'oeil, lisse et clair
        s.tube(mm([(1.0*g, .6, 7.0), (2.0*g, 2.0, 7.55), (3.4*g, 2.5, 7.6), (4.9*g, 1.9, 6.7), (6.0*g, .4, 5.3)]), np.array((.35, .60, .68, .60, .35))*e); s.tube(mm([(1.1*g, .4, 7.0), (2.2*g, -.75, 7.4), (3.6*g, -1.0, 7.2), (5.1*g, -.45, 6.3), (5.9*g, .4, 5.4)]), np.array((.3, .48, .52, .46, .3))*e)   # les paupieres
        s.tube(mm([(.9*g, 2.9, 9.1), (2.2*g, 3.75, 9.2), (3.9*g, 3.8, 8.5), (5.7*g, 2.8, 6.9), (6.7*g, 1.4, 5.2)]), np.array((.8, 1.05, 1.1, .95, .6))*e)   # l'arcade
        s.boule(m(1.35*g, -2.6, 9.2), np.array((1.0, .95, 1.25))*e, A)   # l'aile du nez
    s.tube(mm([(0, 3.0, 8.0), (0, 1.6, 8.8), (0, -.4, 10.0), (0, -2.1, 11.0), (0, -2.7, 10.4)]), np.array((1.0, .95, 1.15, 1.45, 1.1))*e); s.boite(m(0, 0, 0), A, np.array((-.75, -2, 8.5))*e, np.array((.75, 2.8, 9.7))*e)   # le nez droit
    s.boule(m(-1.1, -2.9, 12.0), 1.25*e, plus=False, bruit=.3)   # le bout du nez est casse
    s.tube(mm([(-2.0, -5.9, 7.7), (0, -6.2, 8.6), (2.0, -5.9, 7.7)]), np.array((.5, .9, .5))*e)   # la levre
    onde = lambda P, a, k, ph, n=(0, 0, 1): (lambda Q, t: Q+np.outer(a*np.sin(t*k+ph)*np.minimum(1, t*3), np.cross(unit(Q[-1]-Q[0]), n)))(S.spline(P, .5), np.linspace(0, 1, len(S.spline(P, .5))))
    
    def meche(P, a, k, ph, r, n=(0, 0, 1)):
        """Une meche : deux cordons cote a cote, qui ondulent ensemble ; un sillon entre eux."""
        Q = onde(P, a, k, ph, n); d = np.gradient(Q, axis=0); c = np.cross(d, n); c /= np.maximum(np.linalg.norm(c, axis=1, keepdims=True), 1e-6); rr = np.interp(np.linspace(0, 1, len(Q)), np.linspace(0, 1, len(r)), r)
        for sg in (1, -1): s.tube([m(*q) for q in Q+c*(sg*.62*rr)[:, None]], rr*.66*e)
    for g in (1, -1):   # la moustache, puis la barbe : des rangs de meches qui ondulent et s'enroulent au bout
        meche([(.3*g, -4.0, 9.5), (2.4*g, -4.7, 9.4), (4.9*g, -6.9, 8.2), (6.3*g, -9.8, 6.9)], .45, 7, 0, (.85, 1.25, 1.1, .6)); meche([(.2*g, -3.6, 9.2), (2.6*g, -3.7, 8.6), (5.2*g, -5.1, 7.2), (7.2*g, -7.6, 5.6)], .4, 7, 1, (.6, 1.05, 1.05, .6))
    for rang, (n, y0, z0, L, ra, la) in enumerate(((4, -7.2, 7.6, 7.0, 1.30, 3.4), (5, -6.6, 5.6, 9.8, 1.40, 5.0), (6, -5.0, 3.2, 11.8, 1.45, 6.6), (5, -3.6, .4, 12.4, 1.5, 7.2))):
        for i in range(n):
            a = -1+2*i/(n-1); ph = R.uniform(0, 6.28); l = L*(1-.24*a*a)*R.uniform(.94, 1.06); x0 = a*la; y = y0+2.1*a*a*(1+rang*.3); z = z0-1.9*a*a; x1 = x0*(1.10-.04*rang)+R.uniform(-.3, .3); c = 1 if a > 0 else -1
            meche([(x0, y, z), (x0*1.07, y-l*.35, z+.9), (x1, y-l*.72, z+.3), (x1-c*.5, y-l, z+.1), (x1-c*1.9, y-l*1.04, z+.7), (x1-c*2.5, y-l*.88, z+1.1), (x1-c*1.6, y-l*.78, z+1.3)], .75, 8.5, ph, (ra*.9, ra, ra, ra*.9, ra*.8, ra*.65, ra*.5))
    for g in (1, -1):   # les cheveux : trois rangs de vagues qui encadrent le visage, puis la nuque
        for j in range(4): q = j*1.75; meche([(.5*g, 8.4+q*.35, 7.0-q*1.25), (3.6*g, 8.0+q*.4, 6.4-q*1.2), (6.7*g+g*j*.25, 5.2+q*.3, 4.0-q*1.1), (8.0*g+g*j*.3, 1.2, 1.8-q*.95), (8.1*g+g*j*.2, -3.2, .6-q*.8), (7.2*g, -7.4, .4-q*.7)], .55, 11, j*1.9, (1.0, 1.35, 1.5, 1.5, 1.45, 1.0), (0, 0, 1) if j < 2 else (g, 0, .3))
    z = s.zone(m(0, 2.6, -1.4), 12*e); p = (s.P[z]-hc)@A.T/e; d = np.sqrt((p[..., 0]/8.2)**2+((p[..., 1]-2.6)/9.3)**2+((p[..., 2]+1.4)/9.2)**2); f = (d-1)*8-.75*tri(p[..., 1]*1.5+1.1*np.sin(p[..., 0]*.7)+p[..., 2]*.35); s.H[z] |= (f < 0) & (p[..., 2] < 3.8) & (p[..., 1] > -5)
    # le laurier : de grandes feuilles de pierre, deux rangs qui se croisent, plus ouvertes vers le front
    for rang in (1, 0):
        for i in range(9 if rang else 8):   # elles suivent le haut du front, d'une tempe a l'autre, et se recouvrent en montant vers le milieu
            t = np.radians((-104+26*i if rang else -91+26*i)); sg = -1 if t > .02 else 1; ray = 10.4 if rang else 8.9; c = np.array((ray*np.sin(t), 1.9+(ray-.4)*np.cos(t), (1.4 if rang else 3.6)+1.2*np.cos(t))); de = unit((np.sin(t), np.cos(t), .25)); d = unit(np.array((np.cos(t), -np.sin(t), 0))*sg*.80+de*(.62 if rang else .34)); n = unit(np.array((0, 0, 1.))+de*.35); n = unit(n-d*(n@d)); w = np.cross(d, n); l = R.uniform(2.7, 3.1); o = c+d*.3
            z = s.zone(m(*o), l*e+1); p = ((s.P[z]-hc)@A.T/e-o); a, b, h = p@d, p@w, p@n; la = 1.42*np.sqrt(np.clip(1-(a/l)**2, 0, 1))*(1-.28*a/l); h = h+.10*a+.28*np.abs(b); q_ = (np.abs(b) < la) & (np.abs(h) < .52); fente = (np.abs(b) < la+.45) & (np.abs(a) < l+.3) & (h > .3) & (h < 1.8); s.H[z] = s.H[z] & ~fente | q_; s.ton[z] = np.where(q_, np.where((np.abs(b) < .17) | (np.abs(b) > la-.30), .72, 1.14), s.ton[z])
def essai():
    """La tete seule, debout, de face : pour la regler."""
    s = Taille((-16, -28, -18), (17, 22, 20), 5); tete(s, 1.34, np.array((.25, 2., 0)), np.eye(3)); return s.acheve(0., ())
def dieu():
    s = Taille((-37, -5, -18), (32, 26, 32), 5); R = s.R; v_ = unit((.80, .60, -.06)); w_ = np.array((.14, .10, .98)); w_ = unit(w_-v_*(w_@v_)); tete(s, 1.34, np.array((12.4, 8.4, -1.)), np.stack([np.cross(v_, w_), v_, w_]))
    # ------------------------------------------------ le corps : l'epaule monte derriere la tete, le drape rayonne de l'agrafe et tombe jusqu'au sol
    ag = np.array((-8.6, 16.6, -7.)); z = tuple(slice(0, k) for k in s.n2); X, Y, Z = (s.P[..., i] for i in range(3)); th = np.degrees(np.arctan2(Y-ag[1], X-ag[0])) % 360; rad = np.hypot(X-ag[0], Y-ag[1])
    base = (np.sqrt(((X+14)/17.5)**2+((Y+1.)/18.)**2+((Z+8.5)/10.2)**2)-1)*9.6; bras = (np.sqrt(((X+2.5)/10.)**2+((Y+1)/13.4)**2+((Z+4.)/8.6)**2)-1)*8.2
    pli = np.clip((rad-1.5)/7, 0, 1)*np.where(th > 90, np.clip((th-194)/14, 0, 1), 1)*(1.45*tri(np.radians(th)*17.5+.35*np.sin(rad*.35))+.35); pan = np.zeros_like(th)
    for c, l, r0, r1, ep in ((236, 6.6, 1.5, 17.0, 2.9), (216, 4.8, 2.5, 22.4, 2.5)): pan = np.maximum(pan, ep*(np.abs(th-c) < l)*(rad > r0)*(rad < r1))
    s.H |= (base-np.where(pan > 0, pan, pli) < 0) & (Y > -5); diag = 1.25*tri((X*.62+Y*.95+Z*.15)*1.15+.5*np.sin(Y*.6)); s.H |= bras-diag-.2 < 0
    s.boule((-5.2, 13.6, .2), (3.0, 2.5, 5.0), plus=False, bruit=.55); s.boule((-5.6, 11.8, -3.6), (3.4, 3.4, 3.0), plus=False, bruit=.5)   # l'epaule est crevee : la statue etait creuse
    s.boule((-6.2, 17.2, -4.2), (5.2, 3.9, 5.6), plus=False, bruit=.6)   # et le dessus s'est effondre
    s.tube([(-3, 6, -9), (3, 7, -7), (8, 6, -3)], (6.5, 6.0, 6.0))   # le cou
    for x, y, zz, r in ((-23, 13.2, -9, 1.7), (-28.5, 7.2, -3, 1.6)): s.boule((x, y, zz), r, plus=False, bruit=.6)
    # ------------------------------------------------ la main : l'avant-bras sort de terre, le dos est bombe, les doigts s'enfoncent dans l'herbe
    B = np.stack([unit((.93, -.05, -.36)), unit((.05, .97, .16)), unit((.36, -.16, .93))]); o = np.array((-22.5, 4.3, 15.0)); q = lambda *p: o+np.asarray(p, float)@B
    s.tube([(-33.5, -2.5, 5.5), (-29.8, 1.6, 8.8), q(-.4, .1, -4.4)], (4.6, 4.2, 3.7)); s.boule(q(0, -.3, 0), (6.3, 2.7, 5.4), B); s.boule(q(0, .2, 3.4), (6.6, 2.2, 2.8), B)
    for x, l, r, ouv, ch in ((-5.0, .80, 1.42, -.20, .5), (-1.75, 1.0, 1.62, -.07, 0), (1.65, 1.04, 1.68, .06, .1), (5.0, .93, 1.58, .20, .3)):
        P = [q(x, .55, 3.6), q(x+ouv*4*l, 1.05-ch*.4, 7.6*l), q(x+ouv*7*l, -.7-ch, 11.0*l), q(x+ouv*8.6*l, -4.3, 13.0*l), q(x+ouv*9*l, -6.2, 13.4*l)]; s.tube(P, (r*1.05, r*1.1, r, r*.86, r*.7)); [s.boule(k, r*1.22) for k in P[1:3]]; k = P[3]+B[2]*r*.72; s.boule(k, (r*.62, r*1.05, .55), B) if 0 else None
    P = [q(4.6, -.5, -2.6), q(8.2, -.2, .6), q(10.2, -1.4, 4.2), q(10.8, -4.4, 6.6)]; s.tube(P, (2.1, 1.9, 1.7, 1.2)); s.boule(P[1], 2.05); s.boule(q(5.2, -3.6, 6.8), (1.4, 2.0, 1.6), plus=False) if 0 else None
    for c, r in ((q(-6.2, 1.8, -1.5), 1.5), (q(1.4, 2.7, 1.2), 1.1), (q(.9, 1.6, 8.6), 1.0)): s.boule(c, r, plus=False, bruit=.5)
    # ------------------------------------------------ le socle d'ou il est tombe : trois assises rondes et le bas d'une colonne cannelee, tout en haut a gauche
    
    s.fut((20.5, .6, 21.5), (.42, 1, -.16), 1.9, 6.4, bruit=.5); s.fut((15.5, 1.3, 31.0), (1, .05, -.25), 1.8, 7.5, bruit=.4); s.fut((-7.5, 1.8, 20.5), (.62, .70, .12), 1.8, 5.0, bruit=.5); s.fut((-33, 2.4, -2.5), (.5, .75, .4), 1.9, 5.5, bruit=.5)
    for x, y, zz, a in ((-3, .6, 28.4, .2), (-2, .7, 24.0, .5), (8.6, .4, 30.0, -.3), (-11, .6, 27.4, .1)):   # des blocs tailles, epars
        c_, s_ = np.cos(a), np.sin(a); s.boite((x, y, zz), np.array(((c_, .18, s_), (-.18, .98, 0), (-s_, 0, c_))), (-1.5, -1.2, -1.0), (1.5, .9, 1.0))
    # ------------------------------------------------ les details au quart de bloc
    def traits(s, M, g):
        """La frise grecque des deux pans, gravee d'un quart de bloc, et quelques fissures."""
        n = M.shape; G = np.array([[c == "#" for c in l] for l in CLE]); P4 = [(np.arange(n[a])+.5)/Q4+s.lo[a] for a in range(3)]; x, y = np.meshgrid(P4[0], P4[1], indexing="ij"); th = np.degrees(np.arctan2(y-ag[1], x-ag[0])) % 360; rad = np.hypot(x-ag[0], y-ag[1]); av_ = lambda W: np.where(W.any(2), n[2]-1-np.argmax(W[:, :, ::-1], 2), -1); K = (M == BOIS); av = av_(K); K = K.copy(); K[:, :, int((7.5-s.lo[2])*Q4):] = False; av0 = av_(K)
        for c, l, r0, r1, sens in ((236, 6.6, 8.4, 16.2, 1), (216, 4.8, 15.4, 21.6, 0)):
            w = np.radians(th-c)*rad; m_ = (rad > r0) & (rad < r1) & (np.abs(w) < 1.6) & (np.abs(th-c) < l-.4) & (av0 > 0); i = np.floor((rad-r0)/.457).astype(int) % 8; j = np.clip(np.floor((w+1.6)/.4572).astype(int), 0, 6); on = m_ & G[j, i]; X_, Y_ = np.nonzero(on); g[X_, Y_, av0[X_, Y_]] = .46
        surf = np.argwhere((M[2:-2, 24:-2, 2:-2] == BOIS)[::3, ::3, ::3]); surf = surf[surf[:, 0]*3/Q4+s.lo[0] < 0]
        for _ in range(26):   # des fissures sombres courent d'un cube a l'autre
            if not len(surf): break
            p = surf[int(R.integers(len(surf)))]*3+(2, 24, 2); a = R.uniform(0, 6.28); 
            for _ in range(int(R.integers(14, 40))):
                xx, yy = int(p[0]), int(p[1]); 
                if not (0 <= xx < n[0] and 0 <= yy < n[1]) or av[xx, yy] < 0: break
                g[xx, yy, av[xx, yy]] = .62; a += R.normal(0, .5); p = p+np.array((round(np.cos(a)), round(np.sin(a)), 0))
    lierre = [(x, z_, l, w, (0, 1)) for x, z_, l, w in ((-16.5, -3, 6, 1.4), (-22, -3, 5, 1.0), (-8.3, -1, 7.5, .9), (-11.4, -2, 5, .8), (-1.5, 1, 7, 1.3), (3.2, 2, 6, 1.0), (1, 2, 4.5, .7), (6.4, 5, 5, .9), (17, 4, 4, .7), (20.6, 2, 6, .8), (12.4, 6, 3, .6), (-24.4, 11, 4.5, 1.1), (-17.5, 13, 3, .8), (-13.6, 14, 3.6, .7), (-26.5, -4, 6, 1.2))]+[(22, -3, 6, 1.0, (1, 0)), (21, -7, 5, .8, (1, 0)), (-28, -8, 6, 1.4, (-1, 0))]
    racine = [([(4.2, 10.2, -14.5), (4.0, 12.6, -9), (3.0, 12.8, -4.), (.6, 10.2, 1.2), (-1.8, 7.8, 4.4), (-4.4, 5.4, 6.0), (-6.6, 2.6, 7.4), (-7.6, -1.6, 8.6)], (.95, .85, .72, .60, .52, .42, .34, .22)), ([(.6, 10.2, 1.2), (.9, 7.4, 4.6), (.4, 4.0, 6.6), (.9, .6, 8.0), (.8, -2, 8.6)], (.46, .40, .32, .26, .18)), ([(-4.4, 5.4, 6.0), (-7.6, 5.6, 5.8), (-10.4, 3.4, 6.2), (-11.6, 0, 7.2)], (.36, .30, .24, .16)), ([(4.0, 12.6, -9), (7.0, 14.6, -6.6), (9.0, 15.4, -3.6)], (.6, .44, .2))]
    return s.acheve(1.05, lierre, traits, racine)
def socle():
    """Le socle d'ou il est tombe : trois assises rondes, et le bas d'une enorme colonne cannelee, rompue."""
    s = Taille((-12, -3, -12), (13, 17, 13), 9); R = s.R; X, Y, Z = (s.P[..., i] for i in range(3)); d = np.hypot(X-.5, Z-.5); t = np.arctan2(Z-.5, X-.5)
    for r, y0, y1 in ((10.4, -3, 1.5), (9.4, 1.5, 3), (8.4, 3, 4.5)): casse = 1.2*np.sin(t*3+y0)+.8*np.sin(t*7+y1*2); s.H |= (d < r-np.clip(casse-.9, 0, 2)) & (Y >= y0) & (Y < y1); s.ton = np.where((d > r-.8) & (Y >= y1-.5) & (Y < y1), 1.1, s.ton)
    k = np.cos(20*t); haut = 9.6+3.4*np.sin(t+2.2)+1.1*np.sin(t*4+1)+.7*np.sin(t*9); f = (d < 6.6+.30*np.sign(k)) & (Y < haut) & (Y >= 4); s.H |= f; s.ton = np.where(f & (k < 0) & (d > 5.8), .80, s.ton); s.H &= ~((d < 4.4) & (Y > haut-3.2+.5*np.sin(X)))
    L = [(x, z, l, w, f_) for x, z, l, w, f_ in ((1.5, 6.0, 7, 1.4, (0, 1)), (-4.5, 5.0, 5, .8, (0, 1)), (6.0, -1, 6, 1.1, (1, 0)), (-6.0, 1.5, 7, 1.2, (-1, 0)), (3, -6, 5, 1., (0, -1)), (7.5, 5, 3.5, 1.2, (0, 1)), (-8.4, -3, 3, 1.2, (-1, 0)))]; return s.acheve(1.05, L)
TOUT = {"dieu": dieu, "dieu_socle": socle}
if __name__ == "__main__":   # un apercu : python3 tools/vege/colosse.py az:el:zoom[:cx:cy:cz] ...
    import sys, time, os; sys.path.insert(0, "tools/ile0"); t0 = time.time(); import voir; from arbres_poses import Modele; from formes import DOUBLE; from PIL import Image
    a = essai() if "tete" in sys.argv else socle() if "socle" in sys.argv else dieu(); mo = Modele("dieu", a); F = mo.faces; print(len(mo.cases), "cases", len(F), "faces", round(time.time()-t0), "s"); Q = []; OM = (.70, .70, .56, 1., .85, .85); TX_ = (a.tb, a.tf, "mousse", "ecorce_olivier")
    for f in F[F["y"] >= (-99 if "tete" in sys.argv else 0)]:
        d, ax = int(f["d"]), int(f["d"]) >> 1; pl = f["plan"]/4; u0, u1, v0, v1 = f["u0"]/4, f["u1"]/4, f["v0"]/4, f["v1"]/4; p = []
        for k in range(4): e = 3-k if d in (1, 3, 4) else k; u = u1 if e in (1, 2) else u0; v = v1 if e > 1 else v0; p.append((pl if ax == 0 else u, pl if ax == 1 else v, u if ax == 0 else v if ax == 1 else pl))
        c = f["ton"]/13*OM[d]; uv = [(q[2] if ax == 0 else q[0], 1-(q[2] if ax == 1 else q[1])) for q in p]; col = np.array((.80, 1., .62)) if f["tex"] == 1 else np.ones(3); Q.append((np.array(p)+(f["x"], f["y"], f["z"]), np.array(uv), TX_[f["tex"]], np.tile(col*c, (4, 1)), None, 0))
    L = [[float(v) for v in q.split(":")] for q in sys.argv[1:] if q not in ('tete', 'socle')] or [[0, 12, .7]]; W = 900; o = Image.new("RGB", (W*min(2, len(L)), W*((len(L)+1)//2)))
    for i, l in enumerate(L): o.paste(voir.vue("d", l[0], l[1], W=W, z=l[2], D={"d": Q}, cible=l[3:] or None), (i % 2*W, i//2*W))
    o.save("/tmp/ile/sc.png")
