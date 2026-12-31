"""Les sculptures d'Elyshimasi, au plus pres des images du joueur : la deesse assise, la fontaine de bambou, le brasero de bronze...
Usage : python3 tools/vege/sculptures.py [noms]   (retaille et range dans sculptures.pkl, lu par plantes.py)"""
import ctypes, os, pickle, sys; import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from atelier import Bloc, rot, frise, CLE, ANIM, FL, rg, TEX, matiere
from formes import ombre, unit, LUEUR, DOUBLE
S = {}
def sculpture(nom, fr, en, **k):
    def d(f): S[nom] = dict(f=f, fr=fr, en=en, **k); return f
    return d
A_ = lambda *v: np.array(v, float)
def courbe(cles, t):
    """Passe en douceur par des points cles (t de 0 a 1)."""
    c = np.asarray(cles, float); c = c.reshape(len(c), -1); x = np.linspace(0, 1, len(c)); t = np.atleast_1d(t); i = np.clip(np.searchsorted(x, t)-1, 0, len(c)-2); f = ((t-x[i])/(x[i+1]-x[i]))[:, None]; g = np.gradient(c, axis=0); h = f*f*(3-2*f); return c[i]*(1-h)+c[i+1]*h if len(c) < 3 else (2*f**3-3*f**2+1)*c[i]+(f**3-2*f**2+f)*g[i]+(-2*f**3+3*f**2)*c[i+1]+(f**3-f**2)*g[i+1]
def anneau(y, cx, cz, rx, rz, n=20, e=2.6, plis=0., k=7, ph=0., t0=0.):
    """Un anneau a plat, presque carre (e), avec des plis."""
    t = np.arange(n)*2*np.pi/n+t0; c, s = np.cos(t), np.sin(t); r = (np.abs(c)**e+np.abs(s)**e)**(-1/e); r = r*(1+plis*np.where(np.sin(k*t+ph) > 0, 1, -1)*.5); return np.stack([cx+rx*r*c, np.full(n, float(y)), cz-rz*r*s], 1)
rd = lambda P, q=.5: np.round(np.asarray(P)/q)*q
# ------------------------------------------------------------------ le socle a la grecque
def grecque(b, a, d, y0, y1, px, ep, mat, n, creux="sc_creux", bord="sc_marbre", lig=CLE):
    """Sur les quatre cotes d'un bloc (demi-cotes a en x et d en z) : un panneau creux et sa frise en relief."""
    for i in range(4):
        R = rot(ay=90*i); T = b.T; l, p = (a, d) if i % 2 == 0 else (d, a); b.pose(R); m = n; qx = (2*l-6.2)/(len(lig[0])*m-1); W = (len(lig[0])*m-1)*qx; H = len(lig)*px; ym = (y0+y1)/2; b.face([(-l+1, y0, p+.02), (l-1, y0, p+.02), (l-1, y1, p+.02), (-l+1, y1, p+.02)], creux)
        b.motif([q[:-1] if len(lig[0]) == 8 else q for q in frise(m, lig)] if len(lig[0]) == 8 else frise(m, lig), (-W/2, ym+H/2, p+.02), (1, 0, 0), (0, 1, 0), (qx, px), ep, mat); b.T = T
def socle(b, a=21, d=23, h=11.5, marche=(18.5, 20.5, 3.5)):
    b.boite((-a, 0, -d), (a, 1.6, d), "sc_marbre", bis=.35); b.boite((-a+1, 1.6, -d+1), (a-1, h-1.8, d-1), "sc_marbre_b"); grecque(b, a-1, d-1, 2.1, h-2.2, .92, .8, "sc_marbre", 5); b.boite((-a, h-1.8, -d), (a, h, d), "sc_marbre", bis=.4)
    for sx in (-1, 1):
        for sz in (-1, 1): b.boite((sx*a, 1.6, sz*d), (sx*(a-2.4), h-1.8, sz*(d-2.4)), "sc_marbre", bis=.2)
    if marche: b.boite((-marche[0], h, -marche[1]), (marche[0], h+marche[2], marche[1]), "sc_marbre", bis=.4)
def rameau(b, P, feuilles, L=5.4, l=1.5, r=(.5, .22), n=(0, 0, 1)):
    P = np.asarray(P, float); b.tube(P, np.linspace(*r, len(P)), "sc_tige", 5, haut="sc_tige")
    for t, sg, k in feuilles: i = min(int(t*(len(P)-1)), len(P)-2); o = P[i]+(P[i+1]-P[i])*(t*(len(P)-1)-i); d = unit(P[i+1]-P[i]); n_ = np.asarray(n, float); w = np.cross(d, n_); q = d*(.62 if abs(sg) < 2 else 1.)+w*(sg if abs(sg) < 2 else 0)*.86+n_*.12*k; b.feuille(o, q, n_*1.+w*sg*.5+A_(0, .35, 0), L*k, l*k)
# ------------------------------------------------------------------ la deesse assise
def tete(b, lauriers=True):
    """La tete, sans visage, sous une coiffe a ondes et sa couronne de laurier ; origine : le cou."""
    m = "sc_marbre_l"; F = lambda y, x, z0, z1, k, f=.7: np.array([(-x, y, z0), (x, y, z0), (x, y, z1-1.9), (k*x, y, z1), (0, y, z1+f), (-k*x, y, z1), (-x, y, z1-1.9)], float)[::-1]
    b.nappe([F(-4.5, 2.6, -2.4, 2.0, .6, .1), F(3, 2.8, -2.6, 2.2, .6, .1)], m); b.nappe([F(1.0, 2.4, -3, 4.4, .5, .3), F(2.1, 3.7, -3.4, 5.2, .5, .5), F(4.0, 4.5, -4, 5.4, .5, .55), F(5.2, 4.7, -4, 5.4, .5, .95), F(7.4, 4.8, -4.2, 5.2, .5, .75), F(8.2, 4.8, -4.2, 5.3, .5, .4), F(11.2, 4.7, -4.2, 5.0, .5, .3)], m, bas=m, haut=m)
    n = 22; T = np.arange(n)*2*np.pi/n+np.pi/n; Y = [0.4, 3.2, 6.2, 8.6, 10.6, 12.2, 13.3]; RX = [5.2, 5.9, 6.3, 6.4, 6.0, 4.7, 2.6]; RZ = [5.0, 5.8, 6.3, 6.5, 6.2, 5.0, 2.9]   # la coiffe : l'avant s'ouvre sur le visage
    P = []
    for i, y in enumerate(Y):
        A = []
        for t in T:
            c, s = np.cos(t), -np.sin(t); r = (abs(c)**2.6+abs(s)**2.6)**(-1/2.6); x, z = RX[i]*r*c, -.5+RZ[i]*r*s; av = z > 1.2; fr = 9.5+.55*np.cos(x*2.1)-abs(x)*.30; yy = max(y, fr) if av else y; yy = y if y >= fr else yy
            if av and y < fr: x *= 1.0; z = z+.1
            z += .35*np.sin(5*y+x*1.3)*(av and y > 8); A.append((x*(1+.03*np.sin(3*t*2+y)), yy, z))
        P.append(A)
    b.nappe(rd(P, .4), m, haut=m)
    for x, z, y0, y1, l in ((-5.1, 1.6, 1.0, 9.2, 1.5), (5.1, 1.6, 2.2, 9.2, 1.4), (-5.6, -.6, -2.2, 8, 1.7), (5.6, -.6, -1, 8, 1.7)): b.boite((x-l*.6, y0, z-l), (x+l*.6, y1, z+l), m, bis=.45, R=rot(az=3*np.sign(x)))
    for x in (-3.4, -1.15, 1.15, 3.4): b.nappe(rd([anneau(y, x*k, -6.2-.35*q, 1.35, 1.5+.3*q, 8, 3) for q, (y, k) in enumerate(((-9.5, .8), (-6, 1.02), (-2, 1.1), (3, 1.1), (8, .9)))], .25), m, bas=m, haut=m)
    b.boite((-4.8, -3.2, -8.6), (4.8, -1.2, -4.2), "sc_marbre_b", bis=.4)
    if lauriers:
        N = 40; t = np.arange(N+1)*2*np.pi/N; C = np.stack([6.75*np.cos(t), 9.4+2.0*np.sin(t)+.25*np.cos(3*t), -.4+7.0*np.sin(t)], 1); b.tube(C, .42, "sc_tige", 5); r = rg("laurier")
        for i in range(0, N, 1):
            if i % 3: continue
            o = C[i]; d = unit(C[i+1]-C[i])*(1 if np.sin(t[i]) > 0 and np.cos(t[i]) < 0 or np.sin(t[i]) <= 0 and np.cos(t[i]) < 0 else -1); e = unit(o-A_(0, o[1], -.4)); up = A_(0, 1, 0)
            for sg in (1, -1): k = r.uniform(.82, 1.12); b.feuille(o+e*.3, d*.75+up*sg*.72+e*r.uniform(.25, .75), e+up*.25*sg, 3.5*k, 1.05*k, c=r.uniform(.82, 1.02))
        for x, a in ((-6.6, -1), (6.6, 1)):   # les deux bouquets des tempes
            for y, dy, dz in ((8.6, 1.1, .4), (7.6, .1, .6), (6.9, -.9, .2), (8.2, .5, -.7), (7.2, -.5, -.6)): b.feuille((x, y+.4, .4), A_(a*.9, dy, dz), A_(a*.2, .4, 1), 4.2, 1.2, c=r.uniform(.92, 1.1))
def buste(b, y=0., z=0.):
    """Le buste drape, ceinture turquoise et boucle d'or ; y : la taille."""
    m = "sc_marbre_l"; an = lambda dy, dz, rx, rz, pl=0., e=2.4: anneau(y+dy, 0, z+dz, rx, rz, 28, e, pl, 9, .4)
    b.nappe(rd([an(-3, .4, 9.4, 7.2, .06), an(0, 0, 7.4, 5.9, .05), an(2, 0, 6.7, 5.3, .03)], .25), m); b.nappe(rd([an(7, 0, 6.6, 5.2, .03), an(10, 0, 7.6, 5.7, .03), an(13.6, -.2, 9.1, 5.7, .02), an(16.6, -.5, 9.7, 5.0, .0, 2.8), an(18.4, -.8, 7.6, 4.2), an(19.8, -.9, 4.2, 3.4)], .25), m, haut=m)
    e = "sc_etoffe"; b.nappe([an(1, 0, 7.1, 5.7), an(1.3, 0, 7.5, 6.0), an(8.2, 0, 7.3, 5.9), an(8.5, 0, 6.9, 5.5)], e, bas=e, haut=e); b.nappe([an(3.9, 0, 7.4, 5.95), an(3.9, 0, 7.75, 6.25), an(5.6, 0, 7.7, 6.2), an(5.6, 0, 7.3, 5.9)], "sc_or")
    b.boite((-1.9, y+2.9, z+5.6), (1.9, y+6.6, z+7.4), "sc_or", bis=.5, arete="sc_or", clair=1.2); b.nappe([[(-1.0, y+3.8, z+7.4), (1.0, y+3.8, z+7.4), (1.0, y+5.7, z+7.4), (-1.0, y+5.7, z+7.4)], [(0, y+4.75, z+8.1)]*4], "sc_or")
    for k, (la, ep) in enumerate(((3.4, 1.0), (2.3, 1.7), (1.1, 2.3))):   # le col croise : trois epaisseurs qui suivent la poitrine
        for sg in (-1, 1):
            d = .35 if sg > 0 else 0.; C = A_((sg*(3.6-k*.5), 20.9, .2), (sg*(4.3-k*.6), 18.9, 3.2), (sg*(3.9-k*.6), 16.2, 4.9+d*.6), (sg*(1.6-k*.55), 12.4, 5.6+d), (-sg*(1.9+k*.5), 8.2, 5.5+d))+A_(0, y, z)
            for i in range(4): e_ = unit(C[i+1]-C[i])*.35; b.latte(C[i]-e_, C[i+1]+e_, la, ep, [(0, 1, .8), (sg*.2, .8, 1), (sg*.1, .25, 1), (0, .1, 1)][i], m, .15)
    for sg in (1, -1): b.latte((sg*3.9, y+20.2, z-.6), (sg*3.2, y+19.4, z-4.6), 2.6, 1.2, (sg, .8, 0), m, .2)
def manche(b, C, RX, RZ, k=5, am=.22, n=20, mat="sc_marbre_l", bas=None, haut=None, inc=None):
    """Une manche ample et ses plis, du haut vers le bas ; inc : l'inclinaison de chaque anneau."""
    b.nappe(rd([np.array(C[i])+(anneau(0, 0, 0, RX[i], RZ[i], n, 2.3, am*(i+.6)/len(C), k, 1.)@(rot(*inc[i]).T if inc else np.eye(3))) for i in range(len(C))])[::-1], mat, bas=haut, haut=bas)
@sculpture("deesse", "Déesse assise", "Seated Goddess")
def deesse(b):
    m, e = "sc_marbre", "sc_etoffe"; socle(b); b.boite((-12.5, 15, -15), (12.5, 33.5, 7), "sc_marbre_b")   # le trone
    b.boite((-13.6, 15, -17), (13.6, 17.4, 8.4), m, bis=.35); b.boite((-13.2, 32, -16), (13.2, 34.6, 8), m, bis=.35); b.boite((-12.6, 34, -18), (12.6, 47, -12.6), "sc_marbre_b", bis=.3); b.boite((-14.2, 46.4, -18.8), (14.2, 48.6, -11.8), m, bis=.4); b.boite((-13.2, 48.6, -18.2), (13.2, 51.2, -12.4), m, bis=.4); b.boite((-8, 51, -17.6), (8, 57, -13.2), m, bis=.4)
    for sx in (-1, 1): b.boite((sx*11, 15, -18.2), (sx*14.8, 46.6, -12.4), m, bis=.35); b.boite((sx*12.2, 15, 4.6), (sx*16, 34.4, 8.8), m, bis=.35); b.boite((sx*11.6, 34.4, -13), (sx*16.6, 37.2, 9.8), m, bis=.4); b.boite((sx*11.8, 15, 4.2), (sx*16.5, 17.6, 9.3), m, bis=.3)
    zb = -4.; m = "sc_marbre_l"; buste(b, 41., zb)
    # la robe : un tube de tissu qui va de la taille aux genoux, puis tombe en plis jusqu'au socle et glisse vers la droite de la deesse
    H = A_((42.4, -1), (41.2, 3.5), (40.4, 8.5), (39.9, 13), (38.6, 16.8), (35, 19.2), (29.6, 19.7), (24.4, 19.9), (19.6, 20.6), (15.1, 21.6)); B_ = A_((34, -9), (33.6, -3), (33.4, 2), (33, 5), (31, 7), (27.5, 8.3), (23.8, 8.6), (20.2, 8.4), (17.4, 8), (15.1, 7.4)); L_ = A_(8.8, 10.8, 12.2, 12.8, 13, 12.7, 12.6, 13, 13.8, 14.8); X_ = A_(0, 0, 0, 0, 0, 0, -.4, -1, -1.9, -2.8)
    M, n = 23, 64; t = np.linspace(0, 1, M); h, bb = courbe(H, t), courbe(B_, t); l, xs = courbe(L_, t)[:, 0], courbe(X_, t)[:, 0]; th = np.arange(n)*2*np.pi/n
    def robe(t, h, bb, l, xs, gonfle=0., k=9, amp=(.4, 2.9), vr=1.5, th=th):
        c, s = np.cos(th), np.sin(th); e_ = 2.7; r = (np.abs(c)**e_+np.abs(s)**e_)**(-1/e_); u, v = c*r, s*r   # u : la largeur ; v : 1 dessus-devant, -1 dessous
        a = amp[0]+(amp[1]-amp[0])*np.clip((t-.30)/.6, 0, 1); f = k*u*1.55+vr*(t-.4)*5; pli = (np.abs((f/np.pi) % 2-1)*2-1)*a*(v > -.2); gen = (1.9*np.exp(-((u*l-6.2)/3.4)**2)+1.9*np.exp(-((u*l+6.2)/3.4)**2)-1.5*np.exp(-(u*l/2.2)**2))*np.exp(-((t-.42)/.17)**2)*np.clip(v, 0, 1)
        mi, ax = (h+bb)/2, (h-bb)/2; q = mi+ax*v[:, None]*(1+(gonfle+pli+gen)[:, None]/np.linalg.norm(ax)); return np.stack([xs+u*(l+gonfle+pli*.25), q[:, 0], q[:, 1]], 1)
    P = np.array([robe(t[i], h[i], bb[i], l[i], xs[i]) for i in range(M)]); P[-1, :, 1] = 15.05; b.nappe(rd(P, .2)[:, ::-1], m)
    # le pan de dessus : son bord descend en biais, du genou gauche au pied droit
    Q = []
    for i in range(M-3):
        u = np.cos(th); tm = .985-.36*np.clip((u+.75)/1.6, 0, 1); ti = np.minimum(t[i+2], 1)*0+.16+(tm-.16)*i/(M-4); R_ = np.empty((n, 3))
        for j in range(n): a = ti[j]; hh, b2, ll, xx = courbe(H, a)[0], courbe(B_, a)[0], courbe(L_, a)[0, 0], courbe(X_, a)[0, 0]; R_[j] = robe(a, hh, b2, ll, xx, .95, 7, (.7, 2.2), 2.6, th[j:j+1])[0]
        Q.append(R_)
    Q = np.array(Q); av = np.arange(4, n//2-3); b.nappe(np.maximum(rd(Q[:, av], .2), (-99, 15.2, -99)), m, ferme=False); E_ = rd(Q[-1, av], .2); b.nappe(np.array([E_, E_-(0, -.2, 1.2)]), m, ferme=False)
    for sx in (-1, 1): b.boite((sx*3.2-2-2, 15, 19), (sx*3.2+2-2, 17, 23), m, bis=.5)   # le bout des sandales
    # la manche droite : le bras est pose sur l'accoudoir, l'etoffe pend jusqu'au trone
    manche(b, [(-7.0, 59.2, zb-.6), (-10.4, 56.8, zb-.3), (-12.6, 52.2, zb+.4), (-13.8, 47.4, zb+1.6), (-15, 43, zb+2.6), (-15.8, 40.2, zb+3.2)], (2.9, 3.7, 3.9, 4.4, 5.3, 6.0), (3.6, 4.3, 4.5, 5.2, 6.6, 7.6), haut=m, bas="sc_creux", inc=[(0, 0, 55), (0, 0, 32), (0, 0, 18), (4, 0, 14), (8, 0, 10), (10, 0, 8)])
    manche(b, [(-14.4, 43.4, zb+2.4), (-15.2, 38.6, zb+4.4), (-16.4, 33.6, zb+6.6), (-17.6, 28.8, zb+8.6), (-18.4, 25.0, zb+10.4), (-18.8, 23.2, zb+11.6)], (3.4, 3.9, 3.9, 3.4, 2.7, 1.5), (4.6, 5.6, 6.2, 6.0, 5.0, 3.0), am=.24, haut=m, bas=m, inc=[(6, 0, 6), (14, 0, 8), (20, 0, 8), (24, 0, 8), (30, 0, 8), (38, 0, 8)])
    # le bras gauche, leve, et sa grande manche
    manche(b, [(7.0, 59.2, zb-.6), (10.4, 56.8, zb-.2), (12.2, 52.6, zb+.8), (13, 48.4, zb+2.4), (13.6, 45.4, zb+4.4)], (2.9, 3.7, 3.9, 4.0, 3.9), (3.6, 4.3, 4.4, 4.6, 4.5), haut=m, bas=m, inc=[(0, 0, -55), (0, 0, -32), (0, 0, -16), (-14, 0, -8), (-30, 0, -4)])
    manche(b, [(13.7, 50.4, zb+6.4), (13.9, 47.4, zb+5.6), (14, 43.6, zb+4.6), (14, 40.2, zb+4.2), (13.8, 37.4, zb+4.2)], (2.9, 3.3, 3.1, 2.8, 2.2), (2.9, 4.4, 5.6, 6.2, 6.0), am=.24, haut="sc_creux", bas=m, inc=[(24, 0, 0), (10, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0)])
    b.tube([(13.6, 46, zb+5), (14.1, 50, zb+7.4), (14.4, 53.6, zb+8.8)], (2.0, 1.9, 1.8), m, 8, phase=.4); R = rot(-12, 0, 0); pm = (14.5, 55.4, zb+9.4); b.boite((12.2, 53.2, zb+7.2), (16.8, 57.6, zb+11.6), m, R, pm, .5)
    for i in range(4): b.boite((12.4+1.1*i, 53.6, zb+10.6), (13.4+1.1*i, 57.2, zb+12.4), m, R, pm, .25)
    b.boite((11.4, 55.4, zb+8.6), (13, 57.2, zb+12), m, R, pm, .3); P = courbe([(14.2, 51.8, zb+8.8), (14.8, 58, zb+9.6), (16.6, 64.4, zb+10), (19.6, 70.4, zb+10)], np.linspace(0, 1, 12)); rameau(b, P, [(.44, 1, .95), (.54, -1, 1.), (.66, 1, 1.05), (.74, -1, 1.05), (.86, 1, 1.05), (.90, -1, .95), (.98, 9, 1.05)], 6.0, 1.55, (.62, .3), (-.42, 0, .9))
    # l'echarpe : de la boucle au socle, bordee d'or
    C = courbe([(0, 44.6, zb+7), (-.3, 42.6, zb+8.6), (-.8, 41.8, 9), (-1.6, 41.4, 14), (-2.4, 39.6, 19.4), (-3.4, 34.6, 21.6), (-4.8, 28.6, 22.4), (-7, 22.6, 22.9), (-10.4, 17.4, 23.8), (-12.6, 15.8, 25)], np.linspace(0, 1, 26)); C = rd(C, .2); la = np.linspace(2.0, 3.6, 26)
    dd = unit(np.gradient(C, axis=0)); W_ = unit(A_(1, .10, 0)-dd*(dd@A_(1, .10, 0))[:, None]); Nn = np.cross(W_, dd); Nn *= np.where(Nn[:, 1]+Nn[:, 2] > 0, 1, -1)[:, None]
    for w0, w1, ep, mt in ((-1, 1, .5, e), (-.92, -.72, .78, "sc_or"), (.72, .92, .78, "sc_or")):
        g = lambda w, h: C+W_*(w*la)[:, None]+Nn*h; b.nappe(np.stack([g(w0, -.7), g(w0, ep), g(w1, ep), g(w1, -.7)], 1), mt, bas=mt, haut=mt)
    def carre(t, r):   # les motifs d'or de l'echarpe
        i = int(t*25); d = unit(C[i+1]-C[i]); w = unit(A_(1, .10, .0)-d*(A_(1, .10, 0)@d)); nn = np.cross(w, d); sg = 1 if nn[2]+nn[1] > 0 else -1; nn = nn*sg; up = -d; w_ = np.cross(up, nn); b.motif(["#######", "#.....#", "#.###.#", "#.#.#.#", "#.#...#", "#.#####"], C[i]-w_*r*3.5+up*r*3+nn*.5, w_, up, r, .3, "sc_or")
    for t in (.62, .80): carre(t, .62)
    b.pose(None, (0, 58.6, zb-.6)); b.pose(rot(ay=14), (0, 59.4, zb-.4)); tete(b); b.pose()
@sculpture("porteuse", "Porteuse de flamme", "Flame Bearer", lum=13)
def porteuse(b, perle=False):
    m, e = "sc_marbre_l", "sc_etoffe"; socle(b, 14, 14, 11.5, (12, 12, 2.5)); Y = 14; n = 56; zb = 0.   # debout : la robe tombe droite, en longs plis
    b.nappe(rd([anneau(Y+y, x, z, rx, rz, n, 2.4, p, 13, .4+y*.012) for y, x, z, rx, rz, p in ((0, -.4, .5, 9.6, 9.0, .20), (3, -.4, .3, 8.9, 8.1, .19), (10, -.2, .2, 8.5, 7.5, .16), (18, 0, .2, 8.4, 7.2, .12), (25, 0, .1, 8.3, 7.0, .08), (30, 0, 0, 7.6, 6.2, .05))], .2), m, bas=m); buste(b, Y+29., zb)
    P = []   # la tunique, dont le bord monte et descend
    for i in range(7):
        t = i/6; A = anneau(0, 0, .2, 7.9+2.2*t**.5, 6.6+2.2*t**.5, n, 2.4, .13*t, 11, 1.); A[:, 1] = Y+30-t*(11.5+3.2*np.sin(np.arange(n)*2*np.pi/n*2+.6)+1.5*np.abs((np.arange(n)*4/n*2) % 2-1)); P.append(A)
    b.nappe(rd(P, .2), m); b.nappe(rd([P[-1], P[-1]*(.93, 1, .93)+(0, .2, 0)], .2), m, sens=False); b.nappe(rd([P[-1], P[-1]*(.93, 1, .93)+(0, .2, 0)], .2)[:, ::-1], m, sens=False)
    for sx in (-1, 1): b.boite((sx*3.4-2, Y, 7.5), (sx*3.4+2, Y+2, 11.4), m, bis=.5)
    S_ = Y+47.2   # les epaules
    manche(b, [(-7.0, S_, -.8), (-10.2, S_-2.6, -.4), (-12.2, S_-7.6, .2), (-13.2, S_-12.4, 1.2), (-13.8, S_-17, 2.6), (-14, S_-21, 3.6)], (2.9, 3.7, 3.7, 3.7, 4.2, 4.5), (3.6, 4.3, 4.3, 4.6, 5.4, 6.0), haut=m, bas="sc_creux", inc=[(0, 0, 55), (0, 0, 32), (0, 0, 16), (4, 0, 10), (8, 0, 6), (12, 0, 4)])
    b.tube([(-14, S_-18, 3.4), (-13.8, S_-23.5, 5.0), (-13.4, S_-26, 5.6)], (1.8, 1.6, 1.5), m, 8, bas=m); b.boite((-15.2, S_-30, 4.2), (-11.6, S_-25.4, 7.6), m, bis=.6)
    for i in range(3): b.boite((-15.1+1.2*i, S_-30.4, 6.6), (-14.0+1.2*i, S_-26.6, 8.2), m, bis=.25)
    manche(b, [(7.0, S_, -.8), (10.4, S_-1.8, 0), (13.2, S_-5, 1.6), (14.6, S_-7.6, 4.4), (15, S_-7, 7)], (2.9, 3.7, 3.7, 3.7, 3.6), (3.6, 4.3, 4.3, 4.2, 4.0), haut=m, bas=m, inc=[(0, 0, -55), (0, 0, -40), (-10, 0, -30), (-40, 0, -10), (-70, 0, 0)])
    manche(b, [(15, S_-1.4, 7.6), (15, S_-4.4, 7.4), (15, S_-9, 6.8), (15, S_-13.4, 6.2), (14.8, S_-16.6, 6)], (2.7, 3.2, 3.1, 2.8, 2.1), (2.7, 4.2, 5.4, 6.0, 5.6), am=.24, haut="sc_creux", bas=m, inc=[(8, 0, 0), (4, 0, 0), (0, 0, 0), (0, 0, 0), (0, 0, 0)])
    b.tube([(15, S_-6, 7.4), (15, S_-1, 8), (15, S_+4, 8.4)], (1.9, 1.7, 1.6), m, 8); b.boite((12.8, S_+3.6, 6.2), (17.2, S_+6.6, 10.8), m, bis=.6)
    c = A_(15, S_+6.4, 8.5); k8 = lambda y, r: anneau(c[1]+y, c[0], c[2], r, r, 8, 2, t0=np.pi/8); b.nappe([k8(0, 1.8), k8(.9, 2.0), k8(1.2, 3.4), k8(3.2, 5.0), k8(3.9, 5.2)], "sc_patine", bas="sc_bronze"); b.nappe([k8(3.7, 4.9), k8(3.7, 5.7), k8(4.8, 5.7), k8(4.8, 4.5), k8(4.2, 4.4)], "sc_or", haut="sc_braise")
    b.pose(None, c)
    if perle == 2: pass   # la perle est un bloc a part : on l'eteint de la main (world/Rite)
    elif perle: b.nappe([[A_(4.4*np.sin(f)*np.cos(a), 7.6+4.4*np.cos(f), 4.4*np.sin(f)*np.sin(a)) for a in np.arange(10)*np.pi/5] for f in np.linspace(3.05, .09, 7)], "sc_perle", bas="sc_perle", haut="sc_perle", fl=LUEUR)
    else: flamme(b, 4.3, e=(.98, 1.05))
    b.pose(rot(ay=10), (0, S_+.4, .2)); tete(b); b.pose()
@sculpture("buste_ely", "Buste de marbre", "Marble Bust")
def buste_(b):
    """Un buste sur sa colonne cannelee."""
    m = "sc_marbre"; b.boite((-7.5, 0, -7.5), (7.5, 2.4, 7.5), m, bis=.35); b.boite((-6.6, 2.4, -6.6), (6.6, 4, 6.6), m, bis=.35); b.nappe([anneau(y, 0, 0, r, r, 32, 2, .09, 16) for y, r in ((4, 5.7), (8, 5.6), (12, 5.4), (16, 5.3), (20, 5.1))], "sc_marbre_l")
    b.boite((-6, 19.8, -6), (6, 21.2, 6), "sc_or", bis=.35); b.boite((-7.6, 21.2, -7.6), (7.6, 24.6, 7.6), m, bis=.45)
    for i in range(4): b.pose(rot(ay=90*i)); b.motif(["#.#####.#", "#.#...#.#", "#.#.#.#.#", "#.#.###.#", "#.#.....#", "#.#######"], (-3.6, 24.1, 7.55), (1, 0, 0), (0, 1, 0), (.8, .42), .3, "sc_or")
    b.pose(); b.nappe([anneau(y, 0, 0, a, d, 20, 2.4) for y, a, d in ((24.6, 4.6, 4.2), (26, 4.4, 3.8), (27.4, 3.4, 3.2), (28.6, 5.6, 4.2))], "sc_marbre_l"); L = "sc_marbre_l"
    b.nappe(rd([anneau(y, 0, 0, a, d, 28, 2.4, p, 9, .4) for y, a, d, p in ((28.4, 8.0, 5.0, .05), (30, 9.6, 5.7, .05), (34, 10.8, 6.0, .05), (37.6, 11.2, 5.6, .03), (39.6, 10.2, 4.8, 0), (41.2, 6.8, 4.0, 0), (42.4, 4, 3.4, 0))], .25), L, bas=L, haut=L)
    for k, (la, ep) in enumerate(((3.2, 1.0), (2.1, 1.6), (1., 2.1))):
        for sg in (-1, 1):
            d = .35 if sg > 0 else 0.; C = A_((sg*(3.6-k*.5), 42.6, 1.0), (sg*(4.2-k*.6), 40.6, 4.0), (sg*(3.4-k*.6), 37.4, 5.6+d*.6), (sg*(.8-k*.5), 33.4, 5.9+d), (-sg*(1.8+k*.4), 30.4, 5.2+d))
            for i in range(4): e_ = unit(C[i+1]-C[i])*.35; b.latte(C[i]-e_, C[i+1]+e_, la, ep, [(0, 1, .8), (sg*.2, .8, 1), (sg*.1, .25, 1), (0, -.1, 1)][i], L, .15)
    b.pose(rot(ay=-8), (0, 41.6, .3)); tete(b); b.pose()
# ------------------------------------------------------------------ la fontaine de bambou
VAGUE = ["...#####.", "..##...##", "..#.....#", "..#..##.#", ".##...###", ".##......", "##.......", "#........"]
def chaume(b, a, d, r, n=8, noeuds=(), haut="sc_coeur", creux=False, m="sc_canne"):
    """Une canne taillee a pans, avec ses noeuds ; creuse au bout si on veut."""
    a, d = np.asarray(a, float), np.asarray(d, float); L = np.linalg.norm(d-a); u = (d-a)/L; b.tube([a, d], r, m, n, haut=None if creux else haut, bas=None if creux else haut, axe=u, phase=np.pi/n)
    for t in noeuds: p = a+u*L*t; b.tube([p-u*.75, p-u*.35, p+u*.35, p+u*.75], (r*.99, r*1.07, r*1.07, r*.99), "sc_noeud", n, axe=u, phase=np.pi/n)
    return u, L
@sculpture("fontaine_ely", "Fontaine de bambou", "Bamboo Fountain", dec=(.5, .5))
def fontaine(b):
    p, q = "sc_pierre", "sc_mousse"; W, h = 16, 17
    for s, (a, d) in enumerate((((-W, 0, -W), (W, h, -W+5)), ((-W, 0, W-5), (W, h, W)), ((-W, 0, -W+5), (-W+5, h, W-5)), ((W-5, 0, -W+5), (W, h, W-5)))): b.boite(a, d, p, bis=.0, mats={"y-": None, **({"z+": None} if s == 1 else {}), **({"z-": None} if s == 0 else {}), **({"x-": None} if s == 2 else {}), **({"x+": None} if s == 3 else {})})
    r = rg("margelle")   # le muret : des pierres une a une, le dessus un peu inegal
    for i in range(4):
        R = rot(ay=90*i); b.pose(R); y = 0
        for ye in (0, 4.4, 5.2, 11.4, 12.2, h):
            if ye == 0: y = 0; continue
            mt = {5.2: "sc_bleu", 11.4: "sc_bleu", 12.2: "sc_bleu"}.get(ye, p); re = {5.2: .22, 11.4: -.05, 12.2: .22}.get(ye, .1); b.boite((-W, y, W-1), (W, ye, W+re), mt, mats={"z-": None, "x-": None, "x+": None, "y-": None if y == 0 else mt}); y = ye
        px = 30/36; b.motif(frise(4, VAGUE), (-14.6, 11.0, W-.04), (1, 0, 0), (0, 1, 0), (px, .68), .3, "sc_marbre_l"); x = -W
        while x < W-5: l = min(r.uniform(4, 7), W-5-x); l = W-5-x if W-5-x-l < 2.5 else l; b.boite((x+.08, h-.5, W-5.3), (x+l-.08, h+r.uniform(.3, 1.), W+.35), p if r.random() < .8 else "sc_pierre_b", bis=.25); x += l
    b.pose()
    def mousse_(i, x0, x1, chute):
        """Un coussin de mousse sur le rebord i, et ses coulures."""
        b.pose(rot(ay=90*i)); x = x0
        while x < x1:
            l = r.uniform(1.6, 3.); b.boite((x, h+.2, W-r.uniform(3.2, 5.8)), (x+l, h+r.uniform(1.1, 1.7), W+.7), q, bis=.2); H_ = max(0, chute*r.uniform(.35, 1.)-abs(x-(x0+x1)/2)*.5); y = h+1
            while y > h-H_: k = r.uniform(1.6, 2.8); w = r.uniform(.0, .5); b.boite((x+w, y-k, W-.2), (x+l-w, y, W+r.uniform(.5, .95)), q if r.random() < .86 else "sc_feuille", bis=.15); y -= k
            x += l
        b.pose()
    mousse_(0, 5, 14, 17); mousse_(3, -13, -5, 15); mousse_(1, -14, -4, 13); mousse_(2, -4, 6, 11); mousse_(3, 9, 14, 7); mousse_(0, -15, -11, 5)
    for x, y in ((-12, 2.4), (-6, 0), (3, 1), (12, 3)): b.boite((x, y, W), (x+2.4, y+2.2, W+.45), q, bis=.1)
    b.boite((-W+4.8, 8, -W+4.8), (W-4.8, 13.6, W-4.8), None, mats={"y+": "sc_onde"})
    # le grand bambou, ses liens de corde, le bec
    P = A_(-6.4, 0, -6.4); r1 = 3.7; chaume(b, P+(0, 12, 0), P+(0, 54.5, 0), r1, 10, (.16, .42, .73)); a = np.arange(5)*2*np.pi/5
    for t in a: c, s = np.cos(t+.3), np.sin(t+.3); b.boite(P+(c*r1*.95-.35, 12, s*r1*.95-.35), P+(c*r1*.95+.35, 53, s*r1*.95+.35), "sc_canne", rot(ay=-np.degrees(t+.3)), None, .1, c=.82)
    b.tube([P+(0, 53, 0), P+(0, 53.4, 0), P+(0, 55.4, 0), P+(0, 55.8, 0)], (r1*.98, r1*1.12, r1*1.12, r1*1.0), "sc_bout", 10, haut="sc_coeur", phase=np.pi/10)
    for y in (25.4, 28.2, 41.4, 44.2):   # deux tours de corde torsadee, deux fois
        n = 14
        for i in range(n): t = 2*np.pi*i/n; c, s = np.cos(t), np.sin(t); o = P+(c*(r1+.45), y, s*(r1+.45)); b.boite(o-(1.15, .78, .85), o+(1.15, .78, .85), "sc_corde", rot(ay=-np.degrees(t)+90)@rot(az=24), o, .3)
    d = unit(A_(1, -.24, .10)); o = P+A_(2.6, 47.6, .4); L = 15.5; chaume(b, o, o+d*L, 2.75, 8, (.42,), creux=True); f = o+d*L; b.tube([f-d*.9, f-d*.4, f+d*.35], (2.75, 3.05, 3.05), "sc_coeur", 8, phase=np.pi/8); b.tube([f+d*.35, f+d*.34, f-d*3], (3.05, 2.05, 1.9), "sc_coeur", 8, phase=np.pi/8)
    b.tube([f-d*3.05, f-d*3], (1.95, 1.95), "sc_ebene", 8, haut="sc_ebene", phase=np.pi/8); b.boite(o-(1.6, 3.4, 3.4), o+(1.4, 3.2, 3.4), "sc_noeud", rot(az=-13), o, .5)
    # le balancier : une canne fendue au bec, posee sur son chevalet
    g, k = A_(-7.6, 24.8, -1.2), A_(13.4, 34.0, -1.2); u = unit(k-g); L = np.linalg.norm(k-g); up = np.cross(A_(0, 0, 1), u); r2 = 2.9; n = 10; th = np.arange(n+1)*np.pi/n+np.pi   # la moitie du dessous, puis celle du dessus la ou elle reste
    demi = lambda s, r_, t: np.array([g+u*s+(A_(0, 0, 1)*np.cos(a_)+up*np.sin(a_))*r_ for a_ in t])
    b.nappe([demi(L, r2, th), demi(0, r2, th)], "sc_canne", ferme=False, axe=u); b.nappe([demi(0, r2-.75, th), demi(L, r2-.75, th)], "sc_coeur", ferme=False, axe=u); b.nappe([demi(0, r2, th), demi(0, r2-.75, th)], "sc_coeur", ferme=False)
    ht = np.arange(n+1)*np.pi/n; c0, c1, c2 = 9.4, 13.6, L
    for a_, d_ in ((c1, c2),): b.nappe([demi(d_, r2, ht), demi(a_, r2, ht)], "sc_canne", ferme=False, axe=u); b.nappe([demi(a_, r2-.75, ht), demi(d_, r2-.75, ht)], "sc_coeur", ferme=False, axe=u); b.nappe([demi(a_, r2, ht), demi(a_, r2-.75, ht)], "sc_coeur", ferme=False)
    b.nappe([demi(L, r2, np.arange(2*n)*np.pi/n), demi(L+.5, r2+.3, np.arange(2*n)*np.pi/n), demi(L+1.4, r2+.3, np.arange(2*n)*np.pi/n)], "sc_coeur", haut="sc_coeur"); b.nappe([demi(L-.6, r2+.02, np.arange(2*n)*np.pi/n), demi(L-.6, r2+.3, np.arange(2*n)*np.pi/n), demi(L, r2+.3, np.arange(2*n)*np.pi/n)], "sc_coeur")
    for s in (0, 1):   # les levres claires de la fente
        zz = (1, -1)[s]; q0, q1 = g+A_(0, 0, zz*(r2-.38)), g+u*c1+A_(0, 0, zz*(r2-.38)); b.latte(q0, q1, .95, .5, up, "sc_coeur", .1)
    for t in (.36, .78): b.nappe([demi(L*t-.5, r2, th), demi(L*t-.3, r2+.28, th), demi(L*t+.3, r2+.28, th), demi(L*t+.5, r2, th)][::-1], "sc_noeud", ferme=False, axe=u)
    for z0, z1, y1 in ((-8.6, -5, 32.2), (3.0, 7.2, 34.6)): b.boite((9.0, h, z0), (12.8, y1-2.4, z1), "sc_bois", bis=.25); b.boite((8.8, y1-2.4, z0-.2), (13, y1, z1+.2), "sc_bout", bis=.3)
    b.boite((9.6, 27.0, -5.2), (12.2, 29.8, 3.2), "sc_bois", bis=.25, mats={}); b.boite((9.5, 29.4, -5.2), (12.3, 30.0, 3.2), "sc_bout")
    # l'eau : du bec au balancier, du balancier au bassin
    def jet(P, w, m="sc_chute"):
        P = np.array(P, float); w = np.broadcast_to(np.asarray(w, float), (len(P),))
        for i in range(len(P)-1):
            for a_ in (0, 1):
                e = A_(1, 0, 0) if a_ else A_(0, 0, 1); L = np.linalg.norm(P[i+1]-P[i]); v0 = (i*5) % 16/32
                for sg in (-1, 1): o_ = A_(0, 0, sg*w[i]*.5) if a_ else A_(sg*w[i]*.5, 0, 0); q_ = [P[i+1]-e*w[i+1]+o_, P[i+1]+e*w[i+1]+o_, P[i]+e*w[i]+o_, P[i]-e*w[i]+o_]; q_ = q_ if np.cross(q_[1]-q_[0], q_[2]-q_[0])@o_ > 0 else [q_[1], q_[0], q_[3], q_[2]]; b.face(q_, m, uv=[(0, v0+min(.5, L/16)), (w[i]/8, v0+min(.5, L/16)), (w[i]/8, v0), (0, v0)], fl=LUEUR*0)
    f0 = f+d*.2-A_(0, 1.0, 0); cible = g+u*10.6+up*-1.6; t = np.linspace(0, 1, 9); J = np.stack([f0[0]+(cible[0]-f0[0])*t**.7, f0[1]+(cible[1]-f0[1])*(t*.25+t*t*.75), f0[2]+(cible[2]-f0[2])*t], 1); J[:, 0] = f0[0]+(t**.6)*1.9; J[-1, 1] = (g+u*((J[-1, 0]-g[0])/u[0]))[1]-1.6; J[:, 2] = f0[2]+(-1.2-f0[2])*t; jet(J, np.linspace(1.35, 1.05, 9))
    e0 = g+u*c1-up*1.5; b.latte(e0+A_(0, 0, 0), g-u*.4-up*1.55, 3.4, .5, up, "sc_chute"); g0 = g-u*.3-up*1.5; t = np.linspace(0, 1, 7); J = np.stack([g0[0]-1.5*t**.5, g0[1]+(13.6-g0[1])*(t*.3+t*t*.7), np.full(7, g0[2])], 1); jet(J, np.linspace(1.5, 1.15, 7)); o = A_(J[-1, 0], 13.65, J[-1, 2])
    for i in range(9): t = i*2.4; b.boite(o+(np.cos(t)*2-.5, -.1, np.sin(t)*2-.5), o+(np.cos(t)*2+.5, r.uniform(.3, 1.1), np.sin(t)*2+.5), "sc_chute")
    for x, z in ((3, 4), (5.6, -1), (1, 8), (7, 7), (-8, 6)): b.boite((x, 13.6, z), (x+1.3, 13.75, z+1.3), "sc_nacre")   # des petales sur l'eau
# ------------------------------------------------------------------ le brasero de bronze
def flamme(b, y, r=1., e=(1.45, 1.55), m="sc_feu"):
    """La flamme de cubes : un plan par tranche et par sens, chacun avec son image animee."""
    X, Y = FL; ex, ey = e; o = A_(-X/2*ex, y, -X/2*ex); case = lambda i, w, h: (lambda x0, y0: (x0, y0, x0+w/32, y0+h/32))((i % 4)*8/32, (i//4)*16/32)
    for k in range(X):
        u0, v0, u1, v1 = case(k, 8, Y)
        for sg in (0, 1): z = o[2]+(k+sg)*ex; q = [(o[0], y, z), (o[0]+X*ex, y, z), (o[0]+X*ex, y+Y*ey, z), (o[0], y+Y*ey, z)]; uv = [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]; b.face(q if sg else q[::-1], m+"_z", uv=uv if sg else uv[::-1], fl=LUEUR)
        for sg in (0, 1): x = o[0]+(k+sg)*ex; q = [(x, y, o[2]+X*ex), (x, y, o[2]), (x, y+Y*ey, o[2]), (x, y+Y*ey, o[2]+X*ex)]; uv = [(u1, v1), (u0, v1), (u0, v0), (u1, v0)]; b.face(q if sg else q[::-1], m+"_x", uv=uv if sg else uv[::-1], fl=LUEUR)
    for k in range(Y):
        u0, v0, u1, v1 = case(k if k < 8 else k-8, 8, 8); t = m+"_y" if k < 8 else m+"_h"
        for sg in (0, 1): h = y+(k+sg)*ey; q = [(o[0], h, o[2]+X*ex), (o[0]+X*ex, h, o[2]+X*ex), (o[0]+X*ex, h, o[2]), (o[0], h, o[2])]; uv = [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]; b.face(q if sg else q[::-1], t, uv=uv if sg else uv[::-1], fl=LUEUR)
GR = ["######..######", "#....#..#....#", "#.##.#..#.##.#", "#.#..#..#..#.#", "#.####..####.#", "#............#", "##############"]
SP = ["#######", "#.....#", "#.###.#", "#.#...#", "#.#####"]
def anse(b, x, y, z, sg, R=3.6, ep=1.15):
    """Un anneau de bronze a huit pans, qui pend a son attache."""
    n = 8; t = np.arange(n+1)*2*np.pi/n+np.pi/8; P = [A_(x+sg*(R*.86+R*.86*np.cos(a)), y+R*1.12*np.sin(a), z) for a in t]
    for i in range(n): d = unit(P[i+1]-P[i]); b.latte(P[i]-d*.55, P[i+1]+d*.55, 2.5, 2.1, unit(np.cross(d, (0, 0, 1))), "sc_dore", .45, "sc_or")
    b.boite((x-sg*1., y+R*.55, z-1.7), (x+sg*2.2, y+R*1.5, z+1.7), "sc_dore", bis=.4, arete="sc_or")
@sculpture("brasero_ely", "Brasero de bronze", "Bronze Brazier", lum=15, col=True)
def brasero(b):
    br, pa, do, o = "sc_bronze", "sc_patine", "sc_dore", "sc_or"
    for i in range(4):   # quatre pieds qui s'ecartent, tournes vers les angles
        b.pose(rot(ay=45+90*i)); a, d = A_(0, 14.6, 5.2), A_(0, 2.6, 10.6); b.latte(d, a, 3.7, 3.7, (0, .4, 1), pa, .35, br); c = A_(0, 11.2, 6.9); R = rot(ax=-24); b.boite(c-(2.55, 2.1, 2.5), c+(2.55, 2.1, 2.5), do, R, c, .4, o)
        T = b.T; b.T = (T[0]@R, T[0]@(c-R@c)+T[1]); b.motif(["#####", "#...#", "#.#.#", "#...#", "#####"], c+A_(-1.55, 1.55, 2.5), (1, 0, 0), (0, 1, 0), .62, .22, o); b.T = T; b.boite((-2.7, 0, 8.4), (2.7, 3.1, 13.6), do, bis=.5, arete=o)
    b.pose(); b.boite((-4.6, 11.6, -4.6), (4.6, 14.2, 4.6), pa, bis=.4, arete=br); c4 = lambda y, r: A_((-r, y, r), (r, y, r), (r, y, -r), (-r, y, -r))
    b.nappe([c4(13.6, 5.0), c4(15.0, 6.4), c4(17.6, 8.9)], br, bas=br); b.boite((-9.3, 17.4, -9.3), (9.3, 18.7, 9.3), br, bis=.35, arete=do); b.boite((-9, 18.6, -9), (9, 26.2, 9), pa, mats={"y+": None}); b.boite((-9.2, 25.4, -9.2), (9.2, 26.6, 9.2), pa, bis=.3)
    for i in range(4):
        b.pose(rot(ay=90*i)); b.boite((-10.6, 26.4, 8.2), (10.6, 29.4, 10.8), do, bis=.45, arete=o); px = .74; w = 22*px; K = ["#"*22]+["#"+"."*20+"#"]+[f"#.{l}.#" for l in (GR[0][:6]+"."+"#######"+"."+GR[0][8:], GR[1][:6]+"."+"#.....#"+"."+GR[1][8:], GR[2][:6]+"."+"#.###.#"+"."+GR[2][8:], GR[3][:6]+"."+"#.#...#"+"."+GR[3][8:], GR[4][:6]+"."+"#.#####"+"."+GR[4][8:])]+["#"+"."*20+"#"]+["#"*22]
        K = [l[:22].ljust(22, ".") for l in K]; K = [l[:-1]+"#" if i_ not in (1, len(K)-2) else l for i_, l in enumerate(K)]; b.motif(K, (-w/2, 25.2, 9), (1, 0, 0), (0, 1, 0), (px, .72), .42, do, cote=o)
    b.pose(); b.boite((-8.4, 26, -8.4), (8.4, 27.9, 8.4), None, mats={"y+": "sc_ebene"}); r = rg("braises")
    for i in range(34): x, z = r.uniform(-7.6, 5.8, 2); k = r.uniform(1.3, 2.4); b.face([(x, 28.1+k*.2, z+k), (x+k, 28.1+k*.2, z+k), (x+k, 28.1+k*.2, z), (x, 28.1+k*.2, z)], "sc_braise", fl=LUEUR); b.boite((x, 27.9, z), (x+k, 28.1+k*.2, z+k), "sc_ebene", mats={"y+": None, "y-": None})
    b.pose(rot(ay=-45)); anse(b, -12.2, 20.4, 0, -1); anse(b, 12.2, 20.4, 0, 1); b.pose(); flamme(b, 28.0)
# ------------------------------------------------------------------ les petits feux de bronze, freres du brasero : sur un pilier, pendu, contre un mur
def flammeche(b, y, e=(1.02, 1.0), o=(0, 0)):
    """La meme flamme de cubes, en huit tranches seulement."""
    X, Y = FL; ex, ey = e; x0, z0 = o[0]-X/2*ex, o[1]-X/2*ex; case = lambda i, w, h: (lambda u, v: (u, v, u+w/32, v+h/32))((i % 4)*8/32, (i//4)*16/32)
    for k in (1, 3, 4, 6):
        u0, v0, u1, v1 = case(k, 8, Y); uv = [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]
        for sg in (0, 1): z = z0+(k+sg)*ex; q = [(x0, y, z), (x0+X*ex, y, z), (x0+X*ex, y+Y*ey, z), (x0, y+Y*ey, z)]; b.face(q if sg else q[::-1], "sc_feu_z", uv=uv if sg else uv[::-1], fl=LUEUR)
        for sg in (0, 1): x = x0+(k+sg)*ex; q = [(x, y, z0+X*ex), (x, y, z0), (x, y+Y*ey, z0), (x, y+Y*ey, z0+X*ex)]; w = [(u1, v1), (u0, v1), (u0, v0), (u1, v0)]; b.face(q if sg else q[::-1], "sc_feu_x", uv=w if sg else w[::-1], fl=LUEUR)
def vasque(b, y, o=(0, 0)):
    """La vasque carree : cuve a la grecque, rebord dore, braises."""
    x, z = o; c4 = lambda h, r: A_((x-r, h, z+r), (x+r, h, z+r), (x+r, h, z-r), (x-r, h, z-r)); b.nappe([c4(y, 2.6), c4(y+1.5, 4.3)], "sc_bronze", bas="sc_bronze"); b.boite((x-4.6, y+1.4, z-4.6), (x+4.6, y+5.4, z+4.6), "sc_patine", mats={"y+": None}); b.boite((x-4.9, y+1.3, z-4.9), (x+4.9, y+2.0, z+4.9), "sc_dore", bis=.2)
    for i in range(4): R = rot(ay=90*i); T = b.T; b.T = (T[0]@R, T[0]@A_(x, 0, z)+T[1]); b.boite((-5.7, y+5.1, 4.2), (5.7, y+6.8, 5.8), "sc_dore", bis=.35, arete="sc_or"); b.motif(["#####.#####", "#...#.#...#", "#.#.#.#.#.#", "#.###.###.#"], (-3.85, y+4.75, 4.62), (1, 0, 0), (0, 1, 0), (.7, .66), .28, "sc_dore", cote="sc_or"); b.T = T
    b.face([(x-4.4, y+6.0, z+4.4), (x+4.4, y+6.0, z+4.4), (x+4.4, y+6.0, z-4.4), (x-4.4, y+6.0, z-4.4)], "sc_braise", fl=LUEUR); flammeche(b, y+6.0, o=o)
@sculpture("feu_pilier", "Feu de bronze", "Bronze Fire Bowl", lum=15, col=True, une=True)
def feu_pilier(b):
    b.boite((-3.6, 0, -3.6), (3.6, 1.4, 3.6), "sc_dore", bis=.35, arete="sc_or")
    for i in range(4): b.pose(rot(ay=45+90*i)); b.latte((0, 1.0, 3.2), (0, 4.4, 2.0), 1.7, 1.7, (0, .3, 1), "sc_patine"); b.pose()
    vasque(b, 3.6)
    for sg in (-1, 1):
        n = 5; t = np.arange(n+1)*2*np.pi/n; P = [A_(sg*(6.5+1.5*np.cos(a)), 7.2+1.7*np.sin(a), 0) for a in t]
        for u, v in zip(P[:-1], P[1:]): d = unit(v-u); b.latte(u-d*.3, v+d*.3, 1.2, 1.0, unit(np.cross(d, (0, 0, 1))), "sc_dore")
@sculpture("feu_pendu", "Feu de bronze suspendu", "Hanging Fire Bowl", lum=15, col=True)
def feu_pendu(b):
    vasque(b, -2.6); b.boite((-1.3, 14.4, -1.3), (1.3, 16, 1.3), "sc_dore", bis=.3)
    for sx, sz in ((-1, -1), (1, -1), (-1, 1), (1, 1)): b.tube([(sx*5.2, 4.0, sz*5.2), (sx*.7, 15, sz*.7)], .42, "sc_or", 4)
@sculpture("feu_mural", "Feu de bronze mural", "Wall Fire Bowl", lum=15, col=True)
def feu_mural(b):
    b.boite((-2.4, 1.0, -8), (2.4, 9.4, -6.9), "sc_dore", bis=.3, arete="sc_or"); b.latte((0, 2.2, -7.2), (0, 1.6, -.4), 1.8, 1.8, (0, 1, 0), "sc_patine", .3, "sc_bronze"); b.latte((0, 7.6, -7.2), (0, 3.0, -2.6), 1.2, 1.2, (0, 1, 0), "sc_bronze", .2); vasque(b, 1.2, (0, -.6))
# ------------------------------------------------------------------ la plage : voile d'ombrage, transat, porte-banniere, bois flotte
def coussin(b, a, d, mat, R=None, pivot=None, bis=1.): b.boite(a, d, mat, R, pivot, bis, mat, clair=1.06)
@sculpture("voile_plage", "Voile d'ombrage", "Beach Shade Sail")
def voile(b):
    """Quatre poteaux de bois et une toile tendue qui creuse au milieu, bordee d'un filet noue et de franges."""
    A, D = 37, 24; h = {(-1, -1): 47, (1, -1): 50, (-1, 1): 43, (1, 1): 46}
    for (sx, sz), y in h.items(): b.boite((sx*A-1.7, 0, sz*D-1.7), (sx*A+1.7, y+3, sz*D+1.7), "sc_bois", rot(az=-1.6*sx, ax=1.4*sz), (sx*A, 0, sz*D), .35, "sc_bois", clair=1.25); b.boite((sx*A-2.1, y-1.5, sz*D-2.1), (sx*A+2.1, y+.6, sz*D+2.1), "sc_corde", bis=.4)
    n, m = 15, 11; u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing="ij"); Y = (h[-1, -1]*(1-u)+h[1, -1]*u)*(1-v)+(h[-1, 1]*(1-u)+h[1, 1]*u)*v; Y = Y-1.-26*u*(1-u)*(.35+v*(1-v)*1.3)-20*v*(1-v)*(.35+u*(1-u)*1.3)+.7*np.sin(u*21)*np.sin(v*3.1); ru, rv = 4*u*(1-u), 4*v*(1-v)
    G_ = np.stack([(-A+2*A*u)*(1-.07*rv), Y, (-D+2*D*v)*(1-.09*ru)], -1)
    for i in range(n-1):
        for j in range(m-1): q = [G_[i, j+1], G_[i+1, j+1], G_[i+1, j], G_[i, j]]; bord = i in (0, n-2) or j in (0, m-2); b.face(q, "sc_macrame" if bord else "sc_toile", fl=DOUBLE)
    for l in (G_[:, 0], G_[:, -1], G_[0], G_[-1]):
        for p, q in zip(l[:-1], l[1:]): b.face([p-(0, 5, 0), q-(0, 5, 0), q, p], "sc_frange", uv=[(0, 1), (.7, 1), (.7, 0), (0, 0)], fl=DOUBLE); b.latte(p, q, .7, .7, (0, 1, 0), "sc_corde")
@sculpture("transat", "Transat", "Sun Lounger", dec=(0, .5))
def transat(b):
    """Un lit de plage en bois et osier : matelas creme a boudins, dossier releve, coussin turquoise ; il s'allonge vers l'avant sur deux cases."""
    b.boite((-6.6, 1.6, -13), (6.6, 4.2, 14.6), "sc_osier", bis=.35)
    for x in (-6.8, 6.8): b.boite((x-.9, 0, -14.6), (x+.9, 5, 15.4), "sc_bois", bis=.3, clair=1.25, mats={})
    for z in (-14.2, 15): b.boite((-7.4, 1.2, z-.9), (7.4, 4.6, z+.9), "sc_bois", bis=.3, clair=1.25)
    for i in range(5): coussin(b, (-5.9, 4.2, -2.6+3.45*i), (5.9, 6.9, .8+3.45*i), "sc_toile", bis=.9)
    R = rot(ax=34); pv = (0, 4.6, -2.6); b.boite((-6.4, 3.6, -14.6), (6.4, 4.9, -2.6), "sc_osier", R, pv, .3)
    for i in range(3): coussin(b, (-5.9, 4.9, -14.2+3.9*i), (5.9, 7.4, -10.4+3.9*i), "sc_toile", R, pv, .9)
    b.boite((-5.6, 1.4, -13.6), (5.6, 8.4, -12.4), "sc_bois", bis=.2)
    coussin(b, (-4.6, 7.2, -12.2), (4.6, 9.9, -5.8), "sc_coussin", R, pv, 1.); T = b.T; c = np.array(pv, float); b.T = (T[0]@R, T[0]@(c-R@c)+T[1]); b.motif(["#######", "#.....#", "#.###.#", "#.#...#", "#.#####"], (-2.8, 9.9, -11), (1, 0, 0), (0, 0, -1), .8, .16, "sc_toile"); b.T = T
@sculpture("porte_banniere", "Portique à bannière", "Pier Banner")
def porte_banniere(b):
    """Deux mats au bout du ponton, une toile a frise bleue pendue entre eux."""
    for x in (-21, 21): b.boite((x-2, 0, -2), (x+2, 37, 2), "sc_bois", bis=.4, clair=1.3); b.boite((x-2.6, 0, -2.6), (x+2.6, 2.4, 2.6), "sc_bois", bis=.3, clair=1.2); b.boite((x-2.5, 34, -2.5), (x+2.5, 36, 2.5), "sc_corde", bis=.4)
    b.boite((-27, 32.6, -1.5), (27, 35.8, 1.5), "sc_bois", bis=.4, clair=1.3); n = 13; X = np.linspace(-16.5, 16.5, n); Z = .8*np.sin(X*.55)
    for y0, y1, mt in ((14, 31.6, "sc_toile"), (12.6, 14, "sc_bleu"), (8.4, 12.6, "sc_toile"), (7, 8.4, "sc_bleu"), (6, 7, "sc_toile")):
        for i in range(n-1): b.face([(X[i], y0, Z[i]), (X[i+1], y0, Z[i+1]), (X[i+1], y1, Z[i+1]), (X[i], y1, Z[i])], mt, fl=DOUBLE)
    for i in range(n-1): b.face([(X[i], 1.8, Z[i]), (X[i+1], 1.8, Z[i+1]), (X[i+1], 6, Z[i+1]), (X[i], 6, Z[i])], "sc_frange", uv=[(0, 1), (.4, 1), (.4, 0), (0, 0)], fl=DOUBLE)
    for sg in (1, -1): b.pose(rot(ay=0 if sg > 0 else 180)); b.motif([q[:-1] for q in frise(4)], (-15.6, 12.5, .95), (1, 0, 0), (0, 1, 0), (1.005, .57), .3, "sc_bleu"); b.pose()
    for x in np.linspace(-14, 14, 6): b.boite((x-.6, 31, -1.8), (x+.6, 36.2, 1.8), "sc_corde", bis=.2)
def branche_morte(b, P, r, bouts=True):
    P = np.array(P, float); n = len(P); A = b.tube(P, r, "sc_bois_mort", 8, haut="sc_aubier" if bouts else "sc_bois_mort", bas="sc_aubier" if bouts else "sc_bois_mort", axe=unit(P[-1]-P[0])); return A
@sculpture("bois_flotte", "Tronc échoué", "Driftwood Log")
def bois_flotte(b):
    r = rg("tronc"); t = np.linspace(0, 1, 13); P = np.stack([-33+66*t, 6.2+1.2*np.sin(t*5)-2*t, 2.4*np.sin(t*3.6)], 1); branche_morte(b, P, 6.4-3.0*t+.5*np.sin(t*17))
    for i in range(9): a, c = P[int(i*1.3)], P[int(i*1.3)+1]; g = r.uniform(.2, 2.9); k = (6.4-3*(i*1.3/12)); n = A_(0, np.sin(g), np.cos(g)); b.latte(a+n*k*.97, c+n*k*.94, r.uniform(1.2, 2.2), .9, n, "sc_bois_mort", c=r.uniform(.72, 1.18))
    for p0, d, L, r0 in ((P[7], (.55, 1.3, .35), 13, 2.0), (P[10], (.9, .75, -.6), 11, 1.6), (P[4], (.2, .35, 1.2), 10, 1.8), (P[9], (.6, .1, 1.1), 14, 1.5)): d = unit(A_(*d)); q = p0+d*L; branche_morte(b, [p0, p0+d*L*.5+(0, .6, 0), q], (r0, r0*.8, r0*.5)); e = unit(d+A_(.5, .4, -.5)); branche_morte(b, [p0+d*L*.55, p0+d*L*.55+e*5.5], (r0*.6, r0*.3))
@sculpture("branche_flottee", "Branche échouée", "Driftwood Branch")
def branche_flottee(b):
    P = A_((-13, 2, -2), (-5, 2.4, 0), (3, 2.2, 1), (12, 1.6, -1)); branche_morte(b, P, (2.3, 2.1, 1.8, 1.2)); branche_morte(b, [P[2], P[2]+(4, 2.4, 4.5), P[2]+(8, 3, 7)], (1.2, .9, .5)); branche_morte(b, [P[1], P[1]+(1, 3.4, -4)], (1.1, .5))
# ------------------------------------------------------------------ le petit chantier naval : une barque a trois ages, et ce qui traine autour
class Coque:
    """Une coque a clins de 150 de long, l'avant vers +z. t : de -1 (poupe) a 1 (proue) ; s : de 0 (quille) a 1 (plat-bord)."""
    def __init__(s, L=75, B=23, H_=27, bas=7, col=13): s.L, s.B, s.H, s.bas, s.col = L, B, H_, bas, col
    def pt(s, t, q, sg, dehors=0.):
        a = abs(t); b = max(.9, s.B*(1-a**2.5)**.72); y1 = s.H+s.bas-6+(12 if t > 0 else 8)*a**2.4; y0 = s.bas+9*a**6; x = b*(1-(1-q)**2.1)**.62; y = y0+(y1-y0)*(.10*q+.90*q**1.45); d = .012; x2 = b*(1-(1-min(q+d, 1))**2.1)**.62; y2 = y0+(y1-y0)*(.10*(q+d)+.90*(q+d)**1.45); n = A_(y2-y, -(x2-x)); n = n/max(1e-6, np.linalg.norm(n)); return A_(sg*(x+n[0]*dehors), y+n[1]*dehors, t*s.L*(1-.045*(1-q)*a))
    def bordages(s, b, n, rang, cotes=(1, -1), mats=None, m=22, r=None):
        """n rangs de planches ; rang(k, cote) dit si la planche est posee."""
        T = np.linspace(-.985, .985, m+1); r = r or rg("clins")
        for sg in cotes:
            for k in range(n):
                if not rang(k, sg): continue
                q0, q1 = k/n, (k+1)/n; mt = (mats or {}).get(k, "sc_bordage" if (k+(sg > 0)) % 3 else "sc_bordage_f"); c = r.uniform(.9, 1.09)
                for i in range(m):
                    a, d, e, f = s.pt(T[i], q0, sg, 1.1), s.pt(T[i+1], q0, sg, 1.1), s.pt(T[i+1], min(1, q1+.02), sg, .25), s.pt(T[i], min(1, q1+.02), sg, .25); g, h = s.pt(T[i], q0, sg, -.35), s.pt(T[i+1], q0, sg, -.35); u, v = s.pt(T[i], min(1, q1+.02), sg, -.6), s.pt(T[i+1], min(1, q1+.02), sg, -.6)
                    for q, cc in (([a, d, e, f], c), ([g, h, d, a], c*.7), ([u, v, h, g], c*.9)): q = q if sg < 0 else q[::-1]; b.face(q, mt, cc, axe=(0, .2, 1))
    def membrures(s, b, pas=11, haut=1.05, mat="sc_pin"):
        for z in np.arange(-s.L+13, s.L-10, pas):
            t = z/s.L
            for sg in (1, -1):
                Q = [s.pt(t, q, sg, -1.7) for q in np.linspace(.0, 1, 7)]+[s.pt(t, 1, sg, -1.7)+(0, (haut-1)*60, 0)]
                for u, v in zip(Q[:-1], Q[1:]): d = unit(v-u); b.latte(u-d*.3, v+d*.3, 2.6, 2.2, (sg*1., .15, 0) if abs(d[1]) > .3 else (0, 1, 0), mat, .25)
    def quille(s, b, mat="sc_bois", pointe=True):
        T = np.linspace(-1, 1, 25)
        for u, v in zip(T[:-1], T[1:]): p, q = s.pt(u, 0, 1), s.pt(v, 0, 1); p[0] = q[0] = 0; b.latte(p-(0, 1.6, 0), q-(0, 1.6, 0), 3.0, 3.4, (0, 1, 0), mat)
        for sg, h in ((1, s.H+s.bas+s.col), (-1, s.H+s.bas+s.col*.55)):   # l'etrave et l'etambot, qui se recourbent en haut
            z = s.L*sg; C = courbe([(0, s.bas+3, z*.93), (0, s.bas+(h-s.bas)*.28, z*1.0), (0, s.bas+(h-s.bas)*.58, z*1.035), (0, s.bas+(h-s.bas)*.86, z*1.03), (0, h, z*.985), (0, h+1.5, z*.93), (0, h-1.5, z*.905)], np.linspace(0, 1, 15))
            for u, v in zip(C[:-1], C[1:]): d = unit(v-u); b.latte(u-d*.4, v+d*.4, 3.2, 3.6, (0, 0, sg) if abs(d[1]) > .5 else (0, 1, 0), mat, .3)
    def lisse(s, b, q, mat="sc_bois", ep=1.6, e=.6, m=22):
        T = np.linspace(-.985, .985, m+1)
        for sg in (1, -1):
            for u, v in zip(T[:-1], T[1:]): b.latte(s.pt(u, q, sg, e), s.pt(v, q, sg, e), 2.2, ep, (sg, .2, 0), mat)
def berceau(b, c, etais=True):
    """Ce qui tient la coque debout sur le sable : traverses, bras et etais."""
    for z in (-46, -15, 16, 47):
        b.boite((-19, 0, z-2.2), (19, 3.2, z+2.2), "sc_bois", bis=.4, clair=1.2); t = z/c.L
        for sg in (1, -1): p = c.pt(t, .30, sg, 1.6); b.latte((sg*17, 2.4, z), p, 3.2, 2.6, (0, 0, 1), "sc_bois", .3)
    if etais:
        for z in (-34, 1, 33):
            for sg in (1, -1): p = c.pt(z/c.L, .80, sg, 1.4); b.latte((p[0]+sg*15, 0, z+3), p, 2.6, 2.6, (0, 0, 1), "sc_pin", .3); b.boite((p[0]+sg*12, 0, z), (p[0]+sg*18, 1.2, z+6), "sc_bois")
@sculpture("coque_carcasse", "Barque en chantier : la carcasse", "Boat Under Construction: Frame")
def coque_carcasse(b):
    c = Coque(); c.quille(b); c.membrures(b); c.bordages(b, 9, lambda k, sg: k < 2); c.lisse(b, .52, "sc_pin", 1.2, .9); c.lisse(b, .98, "sc_pin", 1.2, .9); berceau(b, c)
@sculpture("coque_bordee", "Barque en chantier : la coque", "Boat Under Construction: Hull")
def coque_bordee(b):
    c = Coque(); c.quille(b); c.membrures(b); c.bordages(b, 9, lambda k, sg: k < (7 if sg < 0 else 5)); c.lisse(b, .98, "sc_pin", 1.2, .9); berceau(b, c)
    T = np.linspace(-.55, .62, 11)   # la planche qu'on est en train de poser, tenue par des serre-joints
    for u, v in zip(T[:-1], T[1:]): b.latte(c.pt(u, .62, 1, 1.4), c.pt(v, .62, 1, 1.4+max(0, v-.2)*16), 5.4, 1.3, (1, .1, 0), "sc_pin", .15)
    for t in (-.45, -.1, .2): p = c.pt(t, .62, 1, 1.); b.boite(p-(3.4, 3.6, .9), p+(3, 3.6, .9), "sc_fer", bis=.2)
    for z in (-9, 0): b.latte((31, 0, 40+z*.0+z), (17.5, 33, 34+z), 1.8, 1.8, (0, 0, 1), "sc_pin", .2)   # une echelle appuyee au flanc
    for i in range(1, 7): f = i/7; b.latte((31-13.5*f, 33*f, 40-6*f), (31-13.5*f, 33*f, 31-6*f), 1.5, 1.2, (0, 1, 0), "sc_pin")
@sculpture("barque_neuve", "Barque neuve", "New Fishing Boat")
def barque_neuve(b):
    """Finie, peinte, sur ses rondins : l'oeil de proue, le mat et la voile ferlee."""
    c = Coque(bas=9); c.quille(b); c.bordages(b, 9, lambda k, sg: True, mats={8: "sc_peint", 7: "sc_peint", 6: "sc_creme", 0: "sc_goudron", 1: "sc_goudron", 2: "sc_goudron"}); c.lisse(b, 1., "sc_bois", 2.0, .5); c.membrures(b, 22, 1.0)
    for z in (-60, -36, -12, 14, 40, 62): b.tube([(-21, 3.1, z), (21, 3.1, z)], 3.1, "sc_bois_mort", 8, haut="sc_aubier", bas="sc_aubier")
    for x in (-9, 9): b.boite((x-1.6, 5.6, -70), (x+1.6, 7.2, 72), "sc_bois", bis=.2)
    for z in (-46, -24, 22, 44): p = c.pt(z/c.L, .70, 1, -1)[0]; y = c.pt(z/c.L, .70, 1)[1]; b.boite((-p, y, z-3), (p, y+1.6, z+3), "sc_pin", bis=.25)
    y = c.pt(0, .30, 1)[1]; b.boite((-15, y, -56), (15, y+1.2, 56), "sc_bordage_f"); b.tube([(0, 8, 4), (0, 60, 4), (0, 100, 3)], (2.2, 1.9, 1.3), "sc_pin", 8, haut="sc_or"); b.tube([(-33, 86, 6.6), (0, 88, 6.4), (33, 86, 6.6)], (1.0, 1.5, 1.0), "sc_bois", 6, haut="sc_bois", bas="sc_bois"); n = 12   # la vergue et la voile roulee dessous
    for i in range(n): x0, x1 = -30+60*i/n, -30+60*(i+1)/n; r = 2.6+.9*np.sin(i*2.1); yy = 83.6-1.0*np.sin(np.pi*(i+.5)/n); b.boite((x0, yy-r, 6.6-r), (x1, yy+r*.7, 6.6+r), "sc_toile" if i % 4 else "sc_peint", bis=1.)
    for i in range(1, n, 2): x = -30+60*i/n; b.boite((x-.5, 79.4, 3.4), (x+.5, 89.4, 9.8), "sc_corde", bis=.2)
    for sg in (1, -1): b.tube([(0, 97, 3.4), (sg*c.pt(-.3, 1, 1)[0], c.pt(-.3, 1, 1)[1], -22)], .45, "sc_corde", 4); b.tube([(0, 97, 3.4), (0, 45, sg*c.L*.96)], .45, "sc_corde", 4)
    for sg in (1, -1):   # l'oeil peint a la proue, qui guide la barque
        p = c.pt(.80, .80, sg, 1.5); d = unit(c.pt(.86, .80, sg, 1.5)-c.pt(.74, .80, sg, 1.5)); nn = np.cross(d, (0, 1, 0))*sg; nn = nn if nn[0]*sg > 0 else -nn; up = np.cross(nn, d); up = up if up[1] > 0 else -up
        for r1, r2, e, mt in ((5.4, 3.1, .5, "sc_creme"), (2.5, 2.5, .9, "sc_bleu"), (1.2, 1.2, 1.3, "sc_ebene")): t = np.arange(10)*2*np.pi/10; Q = [p+d*np.cos(a)*r1+up*np.sin(a)*r2+nn*e for a in t]; [b.face([p+nn*(e+.05), Q[i], Q[(i+1) % 10], Q[(i+1) % 10]], mt, fl=DOUBLE) for i in range(10)]
    for sg, z in ((1, -8), (-1, 8)): b.tube([(sg*4, y+2.4, z-34), (sg*6, y+3.0, z+34)], .9, "sc_pin", 6); b.boite((sg*6-2.2, y+2.4, z+28), (sg*6+2.2, y+3.6, z+42), "sc_pin", bis=.3)
@sculpture("barque_retournee", "Barque à calfater", "Upturned Dinghy")
def barque_retournee(b):
    """Une petite barque a l'envers sur ses treteaux, la moitie du fond deja goudronnee."""
    c = Coque(44, 15, 17, 2, 3); b.pose(rot(az=180), (0, 33, 0)); c.quille(b, "sc_bois"); r = rg("retournee"); c.bordages(b, 7, lambda k, sg: True, mats={0: "sc_goudron", 1: "sc_goudron", **{2: "sc_goudron"}}, m=16, r=r); c.lisse(b, 1., "sc_bois", 1.8, .5, 16); b.pose()
    for z in (-22, 22):
        b.boite((-17, 9.6, z-1.8), (17, 12.6, z+1.8), "sc_pin", bis=.3)
        for sx in (-1, 1): b.latte((sx*17, 0, z-5), (sx*13, 11, z), 2.4, 2.2, (1, 0, 0), "sc_pin", .2); b.latte((sx*17, 0, z+5), (sx*13, 11, z), 2.4, 2.2, (1, 0, 0), "sc_pin", .2)
def flamme_basse(b, y, r=.55, c=(0, 0)): T = b.T; b.T = (T[0], T[0]@A_(c[0], 0, c[1])+T[1]); flamme(b, y, e=(r*1.45, r*1.5)); b.T = T
@sculpture("marmite_goudron", "Marmite de goudron", "Tar Cauldron", lum=12)
def marmite(b):
    for i in range(9): t = i*2*np.pi/9; b.boite((7.6*np.cos(t)-2, 0, 7.6*np.sin(t)-2), (7.6*np.cos(t)+2, 2.6+(i % 3)*.5, 7.6*np.sin(t)+2), "sc_pierre_feu", rot(ay=i*37), None, .5)
    for i in range(4): t = i*np.pi/4; b.tube([(-6*np.cos(t), 1.2, -6*np.sin(t)), (6*np.cos(t), 1.6+.4*i, 6*np.sin(t))], 1.2, "sc_goudron", 6)
    flamme_basse(b, 1.2, .42); k = lambda y, r: anneau(y, 0, 0, r, r, 12, 2)
    b.nappe([k(9.6, 3.2), k(10.6, 5.6), k(13, 7.2), k(16.4, 7.4), k(18.6, 6.6)], "sc_fer", bas="sc_fer"); b.nappe([k(18.4, 6.6), k(18.4, 7.8), k(20, 7.8), k(20, 6.2), k(18.8, 6.1)], "sc_fer", haut="sc_goudron")
    for i in range(3): t = i*2*np.pi/3+.4; b.latte((10.5*np.cos(t), 0, 10.5*np.sin(t)), (0, 36, 0), 1.8, 1.8, (np.cos(t), 0, np.sin(t)), "sc_bois", .3)
    b.tube([(0, 34, 0), (0, 25, 0)], .5, "sc_fer", 4); [b.tube([(0, 25, 0), (s_*7, 19.6, 0)], .4, "sc_fer", 4) for s_ in (-1, 1)]; b.tube([(3, 18.6, 2), (8, 31, 6)], .7, "sc_pin", 5)
@sculpture("bigue", "Bigue et son palan", "Shear Legs Hoist")
def bigue(b):
    """Trois perches liees en haut, un palan, et une poutre qui pend au bout de la corde."""
    for t, r in ((.5, 30), (2.64, 30), (4.71, 36)): b.tube([(r*np.cos(t), 0, r*np.sin(t)), (-2*np.cos(t), 88, -2*np.sin(t))], (2.4, 1.7), "sc_bois_mort", 7, haut="sc_aubier")
    for y in (80, 82.4, 84.8): b.boite((-4, y-1.1, -4), (4, y+1.1, 4), "sc_corde", bis=.7)
    b.boite((-2, 70, -1.4), (2, 77, 1.4), "sc_bois", bis=.5); b.tube([(0, 80, 0), (0, 77, 0)], .5, "sc_corde", 4)
    for x in (-1.2, 1.2): b.tube([(x, 70, 0), (x*.6, 47, 0)], .4, "sc_corde", 4)
    b.boite((-1.8, 41, -1.3), (1.8, 47, 1.3), "sc_bois", bis=.5); [b.tube([(0, 41, 0), (s_*12, 33, 0)], .5, "sc_corde", 4) for s_ in (-1, 1)]; b.boite((-25, 27.6, -2.6), (25, 32.8, 2.6), "sc_pin", rot(ay=14, az=3), None, .4); [b.boite((s_*12-1, 26.6, -3.6), (s_*12+1, 33.8, 3.6), "sc_corde", rot(ay=14, az=3), (0, 30, 0), .3) for s_ in (-1, 1)]; b.tube([(1, 74, 0), (-16, 40, -14), (-19, 3, -17)], .4, "sc_corde", 4)
@sculpture("pile_planches", "Pile de planches", "Stack of Planks")
def pile_planches(b):
    r = rg("planches")
    for j in range(4):
        for i in range(5): w = r.uniform(4.4, 5.4); x = -12.6+5.3*i; b.boite((x, 3+4.6*j, -22+r.uniform(-2.5, 1)), (x+w, 5.4+4.6*j, 22+r.uniform(-1, 3)), "sc_pin" if r.random() < .7 else "sc_bordage", bis=.3, c=r.uniform(.9, 1.08)) if not (j == 3 and i in (0, 4)) else None
        for z in (-14, 14): b.boite((-13, .8+4.6*j, z-1.2), (13, 3+4.6*j, z+1.2), "sc_bois", bis=.2)
    for z in (-14, 14): b.boite((-14, 0, z-2), (14, 1, z+2), "sc_bois")
@sculpture("etabli_naval", "Établi de charpentier", "Shipwright's Bench")
def etabli_naval(b):
    b.boite((-21, 11.4, -7), (21, 14, 7), "sc_pin", bis=.3)
    for sx in (-1, 1):
        for sz in (-1, 1): b.latte((sx*18, 0, sz*7), (sx*15, 12, sz*4), 2.6, 2.6, (1, 0, 0), "sc_bois", .3)
        b.boite((sx*17-1, 4, -6), (sx*17+1, 6, 6), "sc_bois")
    b.boite((-18, 14, -2), (17, 15.6, 3.6), "sc_bordage", rot(ay=3), None, .2); b.boite((-9, 15.6, -1), (-1, 18.4, 2.6), "sc_bois", rot(ay=8), None, .4); b.boite((-3, 18, 0), (-1.4, 21, 1.6), "sc_bois", bis=.3)   # un rabot, un maillet, une scie
    b.boite((6, 14, -6), (12, 17.6, -2.6), "sc_bois", rot(ay=30), None, .5); b.tube([(9, 15.8, -4.4), (17, 14.8, -8.5)], .8, "sc_pin", 6); b.boite((-17, 14.1, 4.4), (-5, 14.5, 7.4), "sc_fer", rot(ay=-7)); b.boite((-20.5, 14.1, 4), (-16.5, 15.6, 7.6), "sc_bois", rot(ay=-7), None, .4)
    r = rg("copeaux"); [b.boite((x, 0, z), (x+r.uniform(1, 2.6), r.uniform(.3, 1.1), z+r.uniform(.7, 1.6)), "sc_pin", rot(ay=r.uniform(0, 180))) for x, z in zip(r.uniform(-20, 18, 16), r.uniform(-11, 9, 16))]
@sculpture("sechoir_filets", "Filets qui sèchent", "Drying Fishing Nets")
def sechoir_filets(b):
    P = (-38, -13, 13, 38)
    for i, x in enumerate(P): b.tube([(x, 0, 0), (x+(i % 2)*1.2, 40+i % 3, 0)], (1.9, 1.4), "sc_bois_mort", 6, haut="sc_aubier")
    r = rg("filets"); n = 8
    for x0, x1 in zip(P[:-1], P[1:]):
        U = np.linspace(0, 1, n+1); X = x0+(x1-x0)*U; Y = 36.5-7.5*4*U*(1-U); bas = Y-22-3*np.sin(U*7+x0); Z = 1.2*np.sin(U*9+x0)
        for i in range(n):
            for h0, h1 in ((0, .5), (.5, 1)): a = lambda i, h: (X[i], Y[i]+(bas[i]-Y[i])*h, Z[i]*(1+2*h)); b.face([a(i, h1), a(i+1, h1), a(i+1, h0), a(i, h0)], "sc_filet", fl=DOUBLE)
            b.tube([(X[i], Y[i], Z[i]), (X[i+1], Y[i+1], Z[i+1])], .5, "sc_corde", 4); i % 2 == 0 and b.boite((X[i]-1.6, Y[i]-1.4, Z[i]-1.6), (X[i]+1.6, Y[i]+1.4, Z[i]+1.6), "sc_rouge" if i % 4 else "sc_creme", bis=.7)
@sculpture("feu_de_plage", "Feu de plage", "Beach Campfire", lum=14)
def feu_de_plage(b):
    """Un feu entre des pierres, des brochettes de poisson plantees autour, deux rondins pour s'asseoir."""
    for i in range(10): t = i*2*np.pi/10; b.boite((8*np.cos(t)-2.1, 0, 8*np.sin(t)-2.1), (8*np.cos(t)+2.1, 2.4+(i % 3)*.6, 8*np.sin(t)+2.1), "sc_pierre_feu", rot(ay=i*41), None, .6)
    for i in range(5): t = i*2*np.pi/5; b.latte((6*np.cos(t), .6, 6*np.sin(t)), (0, 8, 0), 2, 2, (np.cos(t), 0, np.sin(t)), "sc_goudron", .3)
    b.boite((-4, 0, -4), (4, 1, 4), "sc_braise"); flamme_basse(b, 1, .62)
    for t in (.8, 2.3, 4.0): o = A_(10.5*np.cos(t), 0, 10.5*np.sin(t)); k = o*.62+(0, 15, 0); b.tube([o, k], .45, "sc_pin", 5); f = o*.72+(0, 11, 0); d = unit(k-o); b.latte(f-d*3.4, f+d*3.4, 3.2, 1.6, (np.cos(t), 0, np.sin(t)), "sc_ecaille", .6); b.latte(f+d*3.2, f+d*5.2, 2.4, .8, (np.cos(t), 0, np.sin(t)), "sc_ecaille")
    for z, a in ((-21, 6), (21, -9)): b.tube([(-15, 4.2, z+a*.3), (15, 4.2, z-a*.3)], 4.4, "sc_bois_mort", 8, haut="sc_aubier", bas="sc_aubier")
@sculpture("chateau_de_sable", "Château de sable", "Sandcastle")
def chateau_de_sable(b):
    m = "sc_sable"; b.nappe([anneau(0, 0, 0, 15, 14, 14, 2), anneau(1.6, 0, 0, 12.6, 11.8, 14, 2)], m, haut=m); b.boite((-6, 1.4, -6), (6, 7, 6), m, bis=.4)
    for x, z in ((-7, -7), (7, -7), (-7, 7), (7, 7)):
        b.nappe([anneau(y, x, z, r_, r_, 10, 2) for y, r_ in ((1.2, 3.4), (9, 2.8), (9.2, 3.4), (10.4, 3.4))], m, haut=m); [b.boite((x+2.6*np.cos(t)-.8, 10.3, z+2.6*np.sin(t)-.8), (x+2.6*np.cos(t)+.8, 11.8, z+2.6*np.sin(t)+.8), m) for t in np.arange(5)*1.2566]
    b.nappe([anneau(y, 0, 0, r_, r_, 10, 2) for y, r_ in ((6.6, 4.2), (13, 3.4), (13.2, 4.0), (14.4, 4.0))], m, haut=m); b.nappe([anneau(14.4, 0, 0, 3.4, 3.4, 10, 2), anneau(19, 0, 0, .3, .3, 10, 2)], m, haut=m); b.tube([(0, 18, 0), (0, 25, 0)], .35, "sc_pin", 4); b.face([(0, 21.6, 0), (5.4, 22.4, 0), (5.4, 24, 0), (0, 25, 0)], "sc_peint", fl=DOUBLE); b.boite((-1.6, 1.4, 5.8), (1.6, 4.6, 6.6), "sc_ebene")
    for i, (x, z) in enumerate(((-11, 3), (9, 10), (12, -4))): b.boite((x-1, 1, z-1), (x+1, 2, z+1), ("sc_nacre_rose", "sc_nacre_blanc", "sc_etoile")[i], bis=.4)
    b.nappe([anneau(0, -13, -9, 2.6, 2.6, 9, 2), anneau(5, -13, -9, 3.4, 3.4, 9, 2)], "sc_rouge", haut=m); b.latte((13.4, 0, 8), (15, 9, 10), .9, .9, (1, 0, 0), "sc_pin"); b.boite((12.2, 0, 6.8), (14.6, 3.2, 8.2), "sc_peint", rot(ay=20))
@sculpture("panier_poissons", "Panier de poissons", "Fish Basket")
def panier_poissons(b):
    k = lambda y, r_: anneau(y, 0, 0, r_, r_, 12, 2); b.nappe([k(0, 5.2), k(3, 6.0), k(7, 6.7)], "sc_osier", bas="sc_osier"); b.nappe([k(6.4, 6.6), k(6.4, 7.4), k(8, 7.4), k(8, 6.2), k(6.8, 6.1)], "sc_bout", haut="sc_osier"); r = rg("poissons")
    for i in range(7): t = r.uniform(0, 6.28); e = r.uniform(1.0, 3.4); o = A_(e*np.cos(t), 7.6+.7*(i % 3), e*np.sin(t)); g = r.uniform(0, 6.28); d = A_(np.cos(g), r.uniform(-.1, .5), np.sin(g)); d = unit(d); b.latte(o-d*3.2, o+d*3, 2.6, 1.9, (0, 1, 0), "sc_ecaille" if i % 3 else "sc_etoile", .7, c=r.uniform(.85, 1.15)); b.latte(o+d*2.8, o+d*4.8, 2.6, .6, (0, 1, 0), "sc_ecaille" if i % 3 else "sc_etoile")
# les petits coquillages : posses au hasard sur le sable humide (plantes.py)
COQUES = {}
def coquille(n):
    def d(f): COQUES[n] = f; return f
    return d
@coquille("saint_jacques")
def saint_jacques(b, m=("sc_nacre_rose", "sc_nacre_blanc")):
    """Un eventail a cotes, bombe, une oreille de chaque cote de la charniere."""
    n = 11; a = np.linspace(-1.25, 1.25, n); C = A_(0, .4, -3.4); L = [0, 2.2, 4.6, 6.6, 7.6]; Y = [1.1, 2.6, 3.1, 2.2, .3]
    P = np.array([[C+(np.sin(t)*l*(1+.05*(j % 2)), y*(1.12 if j % 2 else .86)*np.cos(t*.62), np.cos(t)*l) for j, t in enumerate(a)] for l, y in zip(L, Y)])
    for i in range(4):
        for j in range(n-1): q = [P[i+1, j], P[i+1, j+1], P[i, j+1], P[i, j]]; v = np.cross(q[2]-q[0], q[3]-q[1]); b.face(q if v[1] > 0 else q[::-1], m[(i+j//2) % 2] if i < 3 else m[1], 1.06 if j % 2 else .9)
    for sx in (-1, 1): b.boite((sx*.3, .1, -4.4), (sx*3.0, 1.2, -2.6), m[1], bis=.3)
@coquille("conque")
def conque(b):
    for i, (z, r) in enumerate(((-3.6, 2.6), (-1.4, 2.9), (.8, 2.3), (2.6, 1.7), (4.0, 1.1), (5.0, .6))): b.tube([(0, 2.1-.1*i, z-1.1), (0, 2.1-.1*i, z), (0, 2.1-.1*i, z+1.1)], (r*.82, r, r*.72), "sc_nacre_blanc" if i % 2 else "sc_ocre", 7, haut="sc_nacre_blanc", bas="sc_nacre_rose", aplat=.84)
    b.boite((.4, .1, -5.4), (3.2, 1.4, 0), "sc_nacre_rose", rot(ay=-14), None, .5)
@coquille("etoile_mer")
def etoile_mer(b):
    for i in range(5):
        t = 2*np.pi*i/5+.3; d, w = A_(np.cos(t), 0, np.sin(t)), A_(-np.sin(t), 0, np.cos(t)); o = A_(0, 1.9, 0); p = [d*.9+w*1.7+(0, .1, 0), d*6.6+(0, .2, 0), d*.9-w*1.7+(0, .1, 0)]; m = d*3.0+(0, 1.5, 0)
        for q in ([o, p[0], m, m], [p[0], p[1], m, m], [p[1], p[2], m, m], [p[2], o, m, m]): q = [np.asarray(e, float) for e in q]; v = np.cross(q[1]-q[0], q[2]-q[0]); b.face(q if v[1] > 0 else [q[1], q[0], q[2], q[2]], "sc_etoile")
        for l in (1.6, 3.0, 4.4): b.boite(d*l+(-.35, 1.35-l*.2, -.35), d*l+(.35, 2.05-l*.24, .35), "sc_ocre")
@coquille("praire")
def praire(b): saint_jacques(b, ("sc_ocre", "sc_nacre_blanc"))
def coquillages(s, v):
    """Une a trois coquilles sur la meme case ; v : la variante."""
    R = s.R; noms = list(COQUES); k = [("saint_jacques",), ("conque",), ("etoile_mer",), ("praire", "saint_jacques"), ("praire",), ("etoile_mer", "praire")][v % 6]
    for i, n in enumerate(k):
        b = Bloc(n+str(v)); b.var = .05; e = R.uniform(.62, .95)*(.8 if len(k) > 1 else 1); T = rot(ay=R.uniform(0, 360), ax=R.uniform(-9, 9)); COQUES[n](b); o = A_(*(R.uniform(-2.5, 2.5, 2) if len(k) == 1 else (R.uniform(2, 4)*(-1)**i, R.uniform(2, 4)*(-1)**i)))
        for p, uv, t, c, nn, fl in b.q: p2 = (p*e)@T.T; p2[:, 1] = np.maximum(p2[:, 1], .05); n2 = T@nn; s.q.append((np.stack([p2[:, 0]+8+o[0], p2[:, 1], p2[:, 2]+8+o[1]], 1)/16, np.asarray(uv), t, np.clip(c*(.3+.7*ombre(n2)), 0, 1), np.broadcast_to(n2, (4, 3)), fl))
    return s
# ------------------------------------------------------------------ le dernier roi, couche sur son tombeau (l'unite : un huitieme de bloc)
def tete_roi(b, R, o):
    """La tete du roi, tournee de trois quarts vers ses pieds : l'arcade, les yeux clos, le nez droit, la moustache, la barbe en grosses boucles, l'oreille, les cheveux tailles, le laurier vert et or.
    Repere : x vers la gauche de son visage, y vers le sommet du crane, z vers l'avant."""
    m, om = "sc_marbre_l", "sc_creux"; T0 = b.T; b.pose(R, o); r = rg("roi")
    X_ = (.0, 1.3, 2.6, 4.3, 6.1, 7.3)   # le visage : une nappe de facettes, rang par rang, du menton au front (profondeur de chaque colonne, puis le cote)
    F = lambda y, zs, x=7.9, zl=2.6, d=(0,)*6: np.array([(-x, y, -8), (-x, y, zl)]+[(-X_[i], y+d[i], zs[i]) for i in range(5, 0, -1)]+[(X_[i], y+d[i], zs[i]) for i in range(6)]+[(x, y, zl), (x, y, -8)], float)[::-1]
    b.nappe([F(-10, (5, 5, 4.6, 3.6, 2.4, 1.0), 5.6, -1), F(-7.6, (7.6, 7.5, 7.0, 5.8, 4.0, 2.4), 7.0, 0), F(-5.2, (8.2, 8.1, 7.8, 6.8, 5.0, 3.2), 7.7, 1.2), F(-3.6, (8.3, 8.3, 8.2, 7.6, 5.9, 4.0), 7.9, 1.8), F(-1.9, (8.0, 8.0, 7.9, 7.8, 6.6, 4.6), 8.0, 2.2, (0, 0, 0, .1, .5, .9)), F(-.9, (7.4, 7.2, 6.6, 6.7, 5.9, 4.4), 8.0, 2.4, (0, 0, 0, 0, .4, .8)),
        F(2.0, (7.8, 6.7, 5.7, 5.8, 5.0, 4.2), 8.0, 2.6, (0, .2, .4, .5, .1, -.5)), F(2.4, (9.5, 9.3, 9.1, 8.7, 7.2, 5.1), 8.1, 2.9, (0, 0, .3, .6, .2, -.5)), F(3.5, (9.5, 9.4, 9.2, 8.7, 7.2, 5.2), 8.1, 3.0, (0, 0, .2, .5, .2, -.3)), F(6.2, (9.1, 9.1, 8.9, 8.4, 7.0, 5.1), 8.0, 3.0), F(9.0, (8.8, 8.8, 8.6, 8.1, 6.8, 5.0), 7.9, 3.0)], m, bas=m, haut=m)
    tb = lambda P, q, n=6, ph=.5, k=5: b.tube(courbe(P, np.linspace(0, 1, k)), np.interp(np.linspace(0, 1, k), np.linspace(0, 1, len(q)), q), m, n, haut=m, bas=m, phase=ph)
    for sg in (1, -1):
        # l'oeil sans regard : une amande lisse et bombee, l'ourlet des paupieres au-dessus et au-dessous
        dome(b, (sg*4.15, .5, 6.35), (sg*.30, .04, 1), (1, -.10*sg, -.3*sg), 2.55, 1.35, 1.0, m, 10, 2.3, 1.2, ((1., .1), (.8, .7), (.45, 1.)))
        H_ = [(sg*x, y, z) for x, y, z in ((1.6, .7, 6.3), (2.6, 1.65, 7.0), (4.0, 1.95, 7.2), (5.7, 1.65, 6.5), (6.9, .6, 5.3))]; B_ = [(sg*x, y, z) for x, y, z in ((1.8, .4, 6.4), (2.7, -.55, 7.0), (4.4, -.8, 7.1), (6.2, -.3, 6.0))]; tb(H_, (.35, .55, .5, .35), k=6); tb(B_, (.2, .38, .3), k=5)
        b.boite((sg*.5, -3.2, 7.6), (sg*2.15, -1.3, 10.0), m, rot(ay=6*sg), None, .6)   # l'aile du nez
    b.nappe([[(-1.35, -3.0, 7.4), (1.35, -3.0, 7.4), (1.15, -2.6, 12.0), (-1.15, -2.6, 12.0)], [(-1.4, -1.5, 7.4), (1.4, -1.5, 7.4), (1.1, -1.3, 12.5), (-1.1, -1.3, 12.5)], [(-1.5, 1.2, 6.4), (1.5, 1.2, 6.4), (.85, 1.4, 10.7), (-.85, 1.4, 10.7)], [(-1.8, 2.7, 6.6), (1.8, 2.7, 6.6), (1.15, 2.9, 9.8), (-1.15, 2.9, 9.8)], [(-1.8, 4.6, 6.6), (1.8, 4.6, 6.6), (1.2, 4.6, 9.4), (-1.2, 4.6, 9.4)]], m, bas=m, haut=m)   # le nez droit, d'un trait depuis le front
    b.boite((-2.6, -5.5, 7.2), (2.6, -4.3, 8.7), om, bis=.2); b.boite((-1.9, -6.6, 7.4), (1.9, -5.4, 9.6), m, bis=.55)   # la bouche, la levre
    for sg in (1, -1):   # la moustache : deux grosses meches qui tombent et rebiquent
        tb([(sg*.3, -3.7, 9.6), (sg*2.4, -3.6, 9.9), (sg*4.6, -4.9, 8.7), (sg*5.4, -7.0, 7.5), (sg*6.2, -8.2, 6.9)], (1.0, 1.35, 1.45, 1.2, .5), k=7); tb([(sg*.6, -4.4, 9.3), (sg*2.8, -4.9, 9.2), (sg*3.9, -6.4, 8.7), (sg*3.6, -7.6, 8.9)], (.6, .95, .8, .4))
    for rang, (n, a1, y0, L, q, e) in enumerate(((11, 88, -4.6, 5.6, 1.5, 0.), (9, 74, -6.5, 5.2, 1.5, 1.0), (6, 42, -7.6, 4.8, 1.45, 1.9))):   # la barbe : trois rangs de grosses boucles serrees, du bord de l'oreille au menton
        for i in range(n):
            t = np.radians(-a1+2*a1*i/(n-1)); s_, c_ = np.sin(t), np.cos(t); ray = 6.4+e*.6; h = y0+3.2*abs(s_)**2.4*(1 if rang < 2 else .4); l = L*(1-.18*abs(s_))*r.uniform(.92, 1.08); ou = A_(s_, 0, c_); p = A_(s_*(ray+.6), h, c_*(ray+.4)-.6); w_ = A_(c_, 0, -s_)*(1 if s_ >= 0 else -1); g_ = r.uniform(.6, 1.1)
            tb([p-ou*.8, p+ou*.9-A_(0, l*.30, 0)+w_*.2, p+ou*1.0-A_(0, l*.62, 0)+w_*g_*.9, p+ou*.3-A_(0, l*.95, 0)+w_*g_*1.9, p-ou*.2-A_(0, l*.88, 0)+w_*g_*2.7], (q*.8, q*1.08, q*1.02, q*.72, q*.3), 6, r.uniform(0, 1), 6)
    for sg in (1, -1):   # les favoris, l'oreille en creux, les meches taillees derriere
        b.boite((sg*6.9, -2.2, .7), (sg*8.7, 7, 3.0), m, rot(ax=-5), None, .5)
        for y, z, k in ((-1.2, 1.9, 1.25), (-3.4, 2.4, 1.35)): b.boite((sg*7.0, y-1.3*k, z-1.1*k), (sg*8.9, y+1.2*k, z+1.2*k), m, rot(ax=r.uniform(-20, 20)), None, .7)
        b.boite((sg*7.2, -2.6, -3.2), (sg*8.0, 2.4, .6), om, bis=.1)
        tb([(sg*8.0, .4, .7), (sg*8.6, 2.3, -.2), (sg*8.9, 3.0, -1.9), (sg*8.9, 1.9, -3.5), (sg*8.6, -.6, -3.4), (sg*8.2, -2.8, -2.0), (sg*8.0, -3.3, -.8)], (.6, .85, .95, .95, .85, .85, .7), k=8); b.boite((sg*7.6, -1.0, -1.0), (sg*8.6, .9, .4), m, bis=.4)
        b.boite((sg*6.2, 2.2, -4.6), (sg*8.5, 8, 1.2), m, rot(ax=-6), None, .6)   # les cheveux sur l'oreille
        for z, y0, y1, l, a in ((-6.0, -8.4, 7.4, 3.2, 5), (-9.0, -9.8, 7.4, 3.4, 1), (-3.2, -8.4, -3.2, 2.7, 8), (-.8, -7.8, -3.8, 2.3, 10)): b.boite((sg*5.2, y0, z-l/2), (sg*(8.7+.3*(z < -5)), y1, z+l/2), m, rot(ax=a, az=2*sg), None, .75)
    for i in range(5): x = -5.2+2.6*i; b.boite((x-1.45, -10+.9*(i % 2), -12.2), (x+1.45, 7.5, -8.4), m, rot(az=(i-2)*1.2), None, .8)
    n = 16; an = lambda y, rx, rz, zc=-1.2, e=3.2, p=.13: anneau(y, 0, zc, rx, rz, n, e, t0=np.pi/n)+np.stack([np.zeros(n)]*3, 1)
    def pente(L, k=.16): L = np.array(L, float); L[:, 1] += (L[:, 2]+1)*k; return L   # la couronne monte sur le front et descend sur la nuque
    b.nappe([pente(an(6.0, 8.4, 9.9)), pente(an(8.2, 8.9, 10.5)), pente(an(12.0, 8.7, 10.3), .10), pente(an(14.6, 7.8, 9.3), .04), pente(an(15.4, 6.6, 8.0), .02)], m, bas=m, haut=m)
    N = 40; t = np.arange(N+1)*2*np.pi/N; C = pente(np.stack([9.0*np.sign(np.cos(t))*np.abs(np.cos(t))**.75, 7.9+.3*np.sin(3*t), -1.1+10.6*np.sign(np.sin(t))*np.abs(np.sin(t))**.75], 1), .2); b.tube(C, .6, "sc_tige", 5)   # la couronne de laurier
    M3 = ("sc_feuille_b", "sc_feuille", "sc_feuille_o")
    for i in range(N):
        o_ = C[i]; d = unit(C[i+1]-C[i-1 if i else N-1]); d = d*(1 if d[2] >= 0 else -1)
        if abs(o_[0]) < .8 and o_[2] > 0: continue
        e = unit(A_(o_[0]*1.2, 0, o_[2]+1.1)); up = A_(0, 1, 0); g_ = i % 3; k = r.uniform(.95, 1.25)
        v_ = d*.95+up*(.62, -.40, .12)[g_]*r.uniform(.8, 1.25)+e*(.30, .30, .62)[g_]; b.feuille(o_+e*.35, v_, e+up*(.35, -.35, 0)[g_], (5.6, 5.4, 5.2)[g_]*k, 1.2*k, M3[(0, 1, 0, 2, 1, 0, 2)[(i*3) % 7]], c=r.uniform(.92, 1.14))
        i % 2 and b.feuille(o_+e*.4+up*.2, d*r.uniform(.1, .6)+up*1.0+e*.3, e, 5.0*k, 1.05, M3[(1, 0, 2, 1)[i//2 % 4]], c=1.1)
    b.T = T0
def surface(X, H, Z, C, e=.78):
    """Une masse couchee le long de x : f(x, a) donne le point de sa peau, a de -1 (derriere, au sol) a 1 (devant, au sol)."""
    def f(x, a): t = np.radians(90*a); c, s_ = np.cos(t), np.sin(t); return A_(x, np.interp(x, X, H)*max(c, 0)**e, np.interp(x, X, C)+np.interp(x, X, Z)*np.sign(s_)*abs(s_)**e)
    def n(x, a): d = f(x+.5, a)-f(x-.5, a); g = f(x, min(1, a+.02))-f(x, max(-1, a-.02)); v = np.cross(g, d); v = v/(np.linalg.norm(v)+1e-9); return v if v@(f(x, a)-A_(x, 0, np.interp(x, X, C))) > 0 else -v
    return f, n
def dome(b, o, n, u, ru, rv, h, mat, k=10, e=2.6, creux=2., prof=((1.0, .25), (.84, .72), (.5, 1.))):
    """Un muscle, une paume : un coussin taille a facettes, pose en o, tourne vers n ; u : sa longueur."""
    n = unit(np.array(n, float)); u = np.array(u, float); u = unit(u-n*(u@n)); v = np.cross(n, u); t = np.arange(k)*2*np.pi/k+np.pi/k; c, s_ = np.cos(t), np.sin(t); C = np.stack([np.sign(c)*np.abs(c)**(2/e), np.sign(s_)*np.abs(s_)**(2/e)], 1); o = np.array(o, float)
    b.nappe([[o+u*x*ru*q+v*y*rv*q+n*z for x, y in C] for q, z in ((1.0, -creux), *((q_, h*z_) for q_, z_ in prof))], mat, haut=mat)
@sculpture("roi", "Le dernier roi", "The Last King")
def roi(b):
    """Couche sur son tombeau, a demi redresse : le drape file du genou jusqu'aux pieds, une main sur la hanche, l'autre bras plie sous la tete, la main qui pend au bord."""
    m, om = "sc_marbre_l", "sc_creux"; r = rg("corps du roi"); E = lambda *v: A_(*v)
    C_ = lambda P, k=7: courbe(P, np.linspace(0, 1, k)); I_ = lambda q, k=7: np.interp(np.linspace(0, 1, k), np.linspace(0, 1, len(q)), q)
    tb = lambda P, q, n=6, k=7, ph=.5, **kw: b.tube(C_(P, k), I_(q, k), m, n, haut=m, bas=m, phase=ph, **kw)
    # --- les jambes sous le drape
    J, Jn = surface((-73, -66, -58, -50, -43, -38, -30, -24, -16, -8, 0, 10), (4, 5, 6, 9.5, 13.6, 16, 16, 13.8, 12.2, 12, 12.8, 13.8), (6, 9, 12, 16, 19, 20.5, 21, 20.5, 20, 19, 18.5, 17.5), (3, 2.5, 2, 1, 1, 1, 1, 1, 0, 0, 0, 0))
    T, Tn = surface((0, 10, 16, 22, 30, 38, 46, 54, 62, 68), (12, 14.4, 16, 18.2, 20, 19.6, 18, 17, 16, 13), (17.5, 17.5, 18, 19, 20, 20.5, 20, 19, 17, 11), (0,)*10)
    an = lambda f, x, k=18: [f(x, -1+2*i/(k-1)) for i in range(k)]
    b.nappe([an(J, x) for x in (-73, -66, -58, -50, -43, -38, -30, -24, -16, -8, 0, 10)], m, bas=m, haut=m); b.nappe([an(T, x) for x in (2, 10, 16, 22, 30, 38, 46, 54, 62, 68)], m, bas=m, haut=m)
    def pli(f, fn, L, q, k=8, n=6, up=.25, fin=()):   # un pli : une grosse bande taillee, posee sur la masse
        P = C_([(x, a, 0) for x, a in L], k); w = I_(q, k); b.tube(np.array([f(x, a)+fn(x, a)*w[i]*up for i, (x, a, _) in enumerate(P)]+[E(*p) for p in fin]), np.r_[w, [w[-1]*.9]*len(fin)], m, n, haut=m, bas=m, phase=r.uniform(.3, .7))
    for x1, a1, xm, am, w in ((-68, .30, -52, .10, 2.0), (-65, .62, -52, .34, 2.1), (-61, .90, -50, .56, 2.2), (-54, 1., -46, .66, 2.3), (-47.5, 1., -42, .66, 2.2), (-41, 1., -38, .62, 2.3), (-34.5, 1., -34, .60, 2.3), (-28, 1., -30, .60, 2.3), (-21, 1., -26, .58, 2.4), (-13.5, 1., -21, .52, 2.4), (-6, .92, -17, .44, 2.3), (1, .74, -14, .32, 2.2), (4, .48, -12, .18, 2.0), (5, .16, -12, 0, 2.0), (4, -.22, -14, -.12, 2.0), (-4, -.62, -20, -.34, 2.2), (-14, -1, -26, -.55, 2.3), (-26, -1, -31, -.6, 2.3), (-38, -1, -37, -.6, 2.3), (-50, -1, -45, -.6, 2.3), (-62, -.8, -52, -.4, 2.1), (-68, -.2, -54, -.12, 1.9)):
        pli(J, Jn, [(-34+(-1.5 if x1 < -34 else 1.5)+(x1+34)*.05, .02+a1*.12), (xm, am), ((xm+x1)/2-(1 if x1 < -34 else -1), (am+a1)/2), (x1, a1)], (1.5, w*.9, w, w*1.08))
    for x0, x1, a in ((-44, -62, .2), (-22, -3, .62), (-26, -10, .30), (-47, -58, .74)): pli(J, Jn, [(x0, a*.7), ((x0+x1)/2, a), (x1, a*1.15)], (.6, 1.4, .9), up=.7)   # des plis fins entre les gros
    dome(b, J(-34, .06), (0, 1, .15), (1, 0, 0), 7, 6, 1.8, m, creux=3)   # le genou sous l'etoffe
    for x, y, z, l in ((-73, 0, 8, 12), (-69, 3.6, -3, 12)):   # les pieds
        b.boite((x, y, z), (x+l, y+5.2, z+6.6), m, rot(az=4), None, 1.4); [b.boite((x-2.1+.35*i, y+.1, z+.1+1.6*i), (x+1.4, y+2.6-.25*i, z+1.55+1.6*i), m, None, None, .55) for i in range(4)]
    # --- le torse : la poitrine, les cotes, le ventre
    for x, a, ru, rv, h, tw in ((30.5, .36, 8.4, 6.8, 2.7, -.12), (29.5, -.12, 8.2, 6.8, 2.2, .1), (19.2, .27, 3.7, 4.3, 1.3, -.05), (19.4, .60, 3.7, 4.0, 1.3, -.1), (12.3, .29, 3.2, 4.3, 1.2, -.05), (12.5, .62, 3.2, 3.9, 1.2, -.1), (5.9, .30, 2.9, 4.2, 1.0, 0), (5.9, .62, 2.9, 3.8, 1.0, 0), (19, -.06, 3.7, 4.3, 1.1, 0), (12.2, -.06, 3.2, 4.3, 1.0, 0)): dome(b, T(x, a), Tn(x, a), (1, tw, 0), ru, rv, h, m, 12, 5.5, prof=((1., .35), (.90, .85), (.72, 1.)) if ru < 4 else ((1.0, .2), (.88, .72), (.6, 1.)))
    tb([(37, 20.4, -6), (45, 19.5, 2), (49, 17, 10)], (1.0, 1.5, 1.0)); tb([(62, 11, -3), (57, 19, 0), (53, 26, 2)], (8.5, 8.0, 7.4), 8, 4)   # la clavicule, le cou
    def etoffe(bord0, bord1, plis_, creux, ep=1.5, k=11, tors=0.):   # une piece d'etoffe entre deux bords : des plis francs, une tranche epaisse
        A0, A1 = C_(bord0, k), C_(bord1, k); J_ = 4*plis_; R_ = []
        for i in range(k):
            d = unit((A0[min(i+1, k-1)]-A0[max(i-1, 0)])+(A1[min(i+1, k-1)]-A1[max(i-1, 0)])); l = A1[i]-A0[i]; nn = unit(np.cross(l, d)); nn = nn if nn@A_(0, .7, .7) > 0 else -nn; h = [creux*(1 if j % 4 in (1, 2) else -.35)*(0 if j in (0, J_) else 1)*(.75+.25*np.sin(j*1.7+i*.5+tors)) for j in range(J_+1)]
            t_ = (np.arange(J_+1)+np.array([.32*np.sin(j*2.1+i*.45) if 0 < j < J_ else 0 for j in range(J_+1)]))/J_; haut_ = [A0[i]+l*t_[j]+nn*(h[j]+.6) for j in range(J_+1)]; R_.append(haut_+[A1[i]-nn*ep, A0[i]-nn*ep])
        b.nappe(R_, m, bas=m, haut=m)
    P_ = lambda L, up=.9: [T(x, a)+Tn(x, a)*up for x, a in L]
    etoffe(P_([(-7, .30), (3, .46), (14, .57), (27, .62), (40, .50), (52, .28), (62, .05)]), P_([(-8, .62), (3, .84), (14, .93), (27, .95), (41, .86), (53, .66), (64, .40)]), 4, 1.25, k=13)   # le drape qui remonte de la hanche vers l'epaule
    etoffe([T(66, .02)+(0, 3, 0), T(56, .30)+(0, 3.2, 1), T(45, .56)+(0, 2.2, 2), T(35, .80)+(0, 1, 3), E(26, 2.4, 25.2), E(19.5, .4, 27.6), E(14.5, -5.0, 28.0)], [T(67, .46)+(0, 2.8, 2), T(60, .66)+(0, 2.4, 2.6), T(51, .86)+(0, 1, 3), E(43.5, 2.8, 25), E(37.5, 1.2, 26.6), E(34, -1.2, 28.0), E(30.5, -6.6, 28.2)], 4, 1.35, k=13, tors=1.)   # le pan de l'epaule, qui deborde du couvercle
    # --- le bras droit : le coude vers nous, la main a plat sur la hanche
    dome(b, (30, 17, -10), (0, 1, -.2), (1, 0, 0), 8, 7, 5, m, creux=6)
    tb([(29, 17, -8), (17, 18, -4), (6, 18.6, 2)], (6.4, 5.8, 5.2), 8, 5); b.tube([(9.5, 18.6, .4), (3, 18.6, 5.2), (-5.5, 17.6, 11.5)], (5.3, 5.2, 4.1), m, 8, haut=m, bas=m, phase=.39); b.tube([(-3.2, 17.9, 9.8), (-5.4, 17.6, 11.4)], (4.6, 4.5), m, 8, haut=m, bas=m, phase=.39)
    def main(o, L, paume, h=2.4):   # le dos de la main, quatre doigts en trois phalanges, le pouce
        dome(b, *paume, h, m, 8, 3.2, 2.6); [b.tube(np.array(P, float), (1.75, 1.7, 1.55, 1.2)[:len(P)], m, 6, haut=m, bas=m, phase=.52) for P in L]
    main(None, [[(-8.2-3.7*i, 15.4-.5*i, 15.2-.4*i), (-9.6-3.8*i, 13.4-.4*i, 19.4-.3*i), (-10.4-3.8*i, 9.8-.2*i, 21.2-.2*i), (-10.6-3.8*i, 6.9+.5*abs(i-1.4), 21.0-.2*i)] for i in range(4)]+[[(-3.6, 15.0, 14.0), (-3.4, 12.6, 17.4), (-5.0, 10.2, 19.4)]], ((-10.6, 15.0, 12.4), (-.18, .80, .58), (1, 0, -.1), 7.2, 5.0))
    # --- le bras gauche : plie sous la tete, la main au bord du couvercle
    dome(b, (67, 13, -5), (.35, 1, 0), (1, 0, .2), 9, 10, 8.5, m, creux=9)
    tb([(66, 14.5, -5), (74, 12.5, 2), (78, 7.5, 9)], (8.0, 7.4, 6.2), 8, 5); b.tube([(80, 6.4, 6.5), (76, 6.2, 13), (68, 6.2, 19), (59, 6.0, 23)], (5.6, 6.0, 5.4, 4.2), m, 8, haut=m, bas=m, phase=.39); b.tube([(62.4, 6.1, 21.6), (59.6, 6.0, 22.8)], (4.9, 4.8), m, 8, haut=m, bas=m, phase=.39)
    main(None, [[(52.6-3.6*i, 4.8-.2*i, 27.2), (51.4-3.7*i, 2.8-.2*i, 30.4), (50.8-3.7*i, -.9, 31.6), (50.6-3.7*i, -4.4+.6*abs(i-1.4), 31.2)] for i in range(4)]+[[(56.5, 4.2, 27.0), (56.2, 1.8, 29.2), (54.8, -.4, 30.4)]], ((50.6, 4.8, 25.4), (-.1, .84, .54), (1, 0, -.15), 7.2, 4.8))
    w = unit(A_(-.74, .22, .64)); v = A_(.42, .90, 0); v = unit(v-w*(v@w)); u = np.cross(v, w); tete_roi(b, np.stack([u, v, w], 1), (51.5, 27.8, 4))
# ------------------------------------------------------------------ l'aventure du roi : le feu sacre, les coffres, la porte scellee, le gardien
LAURIERS = ["....#...#....", "..##.....##..", ".##.......##.", "##.........##", "#..........##", "##.........##", "##.........##", ".##.......##.", "..###...###..", "....##.##...."]
FEU_ = ["....#....", "...##....", "...###.#.", ".#.####..", ".##.###..", "###.####.", "##...###.", "##.#..##.", ".#.##.##.", "..#####.."]
def feu_sacre_(b, allume):
    """Le grand brasero des anciens : un trepied a pattes, une cuve gravee du laurier, un cristal pris sous la cuve ; mort, il n'y reste que de la cendre."""
    br, pa, do, o = "sc_bronze", "sc_patine", "sc_dore", "sc_or"; r = rg("feu sacre")
    b.boite((-7.8, 0, -7.8), (7.8, 2.2, 7.8), "sc_marbre", bis=.5); b.boite((-6.4, 2.2, -6.4), (6.4, 3.8, 6.4), "sc_marbre_b", bis=.4)
    for i in range(4):
        b.pose(rot(ay=45+90*i)); P = courbe([(0, 3.4, 8.2), (0, 6.2, 9.0), (0, 10.5, 5.4), (0, 15.5, 6.6)], np.linspace(0, 1, 6))
        for u, v in zip(P[:-1], P[1:]): d = unit(v-u); b.latte(u-d*.4, v+d*.4, 2.7, 2.5, (0, .3, 1), pa, .35, br)
        b.boite((-2.1, 2.6, 7.0), (2.1, 5.2, 10.6), do, bis=.5, arete=o); [b.boite((-1.9+1.4*k, 2.6, 10.2), (-.9+1.4*k, 3.9, 11.6), do, bis=.25) for k in range(3)]; b.boite((-1.7, 12.6, 5.2), (1.7, 16.0, 8.4), do, rot(ax=-16), None, .4, o)
    b.pose(); an = lambda y, R_, n=8: anneau(y, 0, 0, R_, R_, n, 2., t0=np.pi/8)
    b.nappe([an(9.0, .5), an(10.4, 2.3), an(12.6, 1.6), an(14.4, 2.6)], "sc_cristal" if allume else "sc_cristal_mort", bas="sc_cristal" if allume else "sc_cristal_mort", fl=LUEUR if allume else 0)
    b.nappe([an(13.6, 4.4), an(15.6, 7.6), an(18.4, 10.0), an(21.6, 11.0)], pa, bas=br); b.nappe([an(21.2, 11.0), an(21.4, 12.4), an(24.0, 12.8), an(24.6, 12.0), an(24.6, 9.6)], do); b.nappe([an(24.6, 9.8), an(21.8, 9.4)], "sc_ebene", sens=False)
    b.face([(-9, 22.2, 9), (9, 22.2, 9), (9, 22.2, -9), (-9, 22.2, -9)], "sc_braise" if allume else "sc_cendre", fl=LUEUR if allume else 0)
    for i in range(8):
        b.pose(rot(ay=45*i)); b.boite((-3.0, 16.6, 8.6), (3.0, 20.8, 10.2), br, rot(ax=22), (0, 18.6, 9.4), .3, do) if i % 2 == 0 else None
        T = b.T; R = rot(ax=22); c = A_(0, 18.6, 9.4); b.T = (T[0]@R, T[0]@(c-R@c)+T[1]); i % 2 == 0 and b.motif(FEU_, (-1.6, 20.5, 10.2), (1, 0, 0), (0, 1, 0), .36, .3, o, cote=do); b.T = T
        b.boite((-1.0, 21.8, 12.2), (1.0, 23.8, 13.4), o, bis=.4)
    b.pose()
    for i in range(26): t, R_ = r.uniform(0, 6.28), 7.6*r.random()**.5; x, z = R_*np.cos(t), R_*np.sin(t); k = r.uniform(1.4, 3.0); b.boite((x-k/2, 21.9, z-k/2), (x+k/2, 22.6+k*.35, z+k/2), "sc_braise" if allume and i % 3 else "sc_ebene", rot(ay=r.uniform(0, 90), ax=r.uniform(-20, 20)), None, .2)
    for i in range(5): t = r.uniform(0, 6.28); b.latte((3*np.cos(t), 22.4, 3*np.sin(t)), (6.5*np.cos(t+2.6), 25.2, 6.5*np.sin(t+2.6)), 1.5, 1.5, (0, 1, 0), "sc_ebene", .3)
    if allume: flamme(b, 22.6, e=(1.75, 1.85))
    else:
        for x, z, k in ((-6.6, 6.9, 2.2), (6.2, 6.4, 1.6), (-3.0, 7.2, 1.4), (6.9, -6.3, 2.0)): b.boite((x-k, 2.1, z-k*.6), (x+k*.6, 2.7, z+k*.5), "sc_mousse")
@sculpture("feu_sacre", "Feu sacré des anciens", "Sacred Fire of the Ancients", col=True, une=True)
def feu_sacre(b): feu_sacre_(b, False)
@sculpture("feu_sacre_allume", "Feu sacré des anciens", "Sacred Fire of the Ancients", lum=15, col=True, une=True)
def feu_sacre_allume(b): feu_sacre_(b, True)
def brasero_vent_(b, allume):
    """Le brasero du parvis : un pied de marbre, une cuve de fer sombre, le losange de l'homme pegase sur chaque face. Allume, la braise est verte (la flamme : client/PegaseRenderer)."""
    fe, cl, ar, r = "sc_fer_n", "sc_fer_c", "sc_fer_a", rg("brasero du vent")
    b.boite((-7.4, 0, -7.4), (7.4, 2.4, 7.4), "sc_marbre", bis=.5); b.boite((-5.6, 2.4, -5.6), (5.6, 4.0, 5.6), "sc_marbre_b", bis=.4); an = lambda y, R_: anneau(y, 0, 0, R_, R_, 8, 2., t0=np.pi/8)
    b.nappe([an(4.0, 4.6), an(5.4, 3.0), an(9.0, 2.5), an(11.0, 3.4)], fe); b.nappe([an(6.6, 3.0), an(7.0, 3.5), an(8.0, 3.5), an(8.4, 3.0)], cl)
    b.nappe([an(10.6, 3.2), an(12.4, 6.8), an(15.6, 9.0), an(18.6, 9.6)], fe, bas=fe); b.nappe([an(18.2, 9.6), an(18.4, 10.8), an(20.6, 11.0), an(21.0, 10.4), an(21.0, 8.4)], cl); b.nappe([an(21.0, 8.6), an(18.8, 8.2)], "sc_ebene", sens=False)
    b.face([(-8, 19.4, 8), (8, 19.4, 8), (8, 19.4, -8), (-8, 19.4, -8)], "sc_braise_v" if allume else "sc_cendre", fl=LUEUR if allume else 0)
    for i in range(4):
        b.pose(rot(ay=45+90*i)); P = courbe([(0, 4.2, 5.4), (0, 8.6, 7.4), (0, 13.6, 10.6), (0, 20.6, 12.4)], np.linspace(0, 1, 5))
        for u, v in zip(P[:-1], P[1:]): d = unit(v-u); b.latte(u-d*.3, v+d*.3, 1.9, 1.9, (0, .3, 1), cl, .35, ar)
        b.boite((-1.3, 19.6, 11.0), (1.3, 23.4, 13.4), cl, rot(ax=12), None, .4, ar)
        b.pose(rot(ay=90*i)); T = b.T; R = rot(ax=24); c = A_(0, 15.4, 8.6); b.T = (T[0]@R, T[0]@(c-R@c)+T[1])
        for q, w in ((0, 2.3), (1, 1.0)):   # le losange
            for s in range(4): k = np.pi/2*s; f = lambda a: (np.cos(a)*w, 15.4+np.sin(a)*w, 9.2); b.latte(f(k), f(k+np.pi/2), .62, .7, (0, 0, 1), "sc_braise_v" if allume else "sc_vert_m", 0)
        b.T = T
    b.pose()
    for i in range(24): t, R_ = r.uniform(0, 6.28), 6.8*r.random()**.5; x, z = R_*np.cos(t), R_*np.sin(t); k = r.uniform(1.3, 2.7); b.boite((x-k/2, 19.1, z-k/2), (x+k/2, 19.8+k*.35, z+k/2), "sc_braise_v" if allume and i % 3 else "sc_ebene", rot(ay=r.uniform(0, 90), ax=r.uniform(-20, 20)), None, .2)
matiere("sc_fer_n", (62, 58, 70)); matiere("sc_fer_c", (118, 111, 130)); matiere("sc_fer_a", (176, 168, 188)); matiere("sc_vert_m", (24, 86, 70)); matiere("sc_braise_v", (70, 238, 164), .22, .06)
@sculpture("brasero_vent", "Brasero du parvis", "Brazier of the Winds", col=True, une=True)
def brasero_vent(b): brasero_vent_(b, False)
@sculpture("brasero_vent_allume", "Brasero du parvis", "Brazier of the Winds", lum=13, col=True, une=True)
def brasero_vent_allume(b): brasero_vent_(b, True)
def coffre_(b, ouvert, roi_=False):
    """Un coffre des anciens : bois sombre, ferrures de bronze, frise a la grecque ; ouvert, l'or deborde. Celui du roi est de marbre et de bronze dore, un cristal pour serrure."""
    corps, fer, ar = ("sc_marbre", "sc_dore", "sc_or") if roi_ else ("sc_bois", "sc_bronze", "sc_dore"); L, D, Hc = (9.4, 6.6, 8.6) if roi_ else (7.2, 5.4, 6.6); r = rg("coffre")
    for sx in (-1, 1):
        for sz in (-1, 1): b.boite((sx*(L-2.6), 0, sz*(D-2.4)), (sx*(L+.5), 2.0, sz*(D+.5)), fer, bis=.4, arete=ar)
    b.boite((-L, 1.0, -D), (L, Hc, D), corps, bis=.3, mats={"y+": None} if ouvert else {})
    for x in (-L+.9, 0, L-.9) if not roi_ else (-L+1, L-1): b.boite((x-.9, .8, -D-.35), (x+.9, Hc+.1, D+.35), fer, bis=.25, arete=ar, mats={"y+": None} if ouvert else {})
    b.boite((-L-.3, Hc-1.5, -D-.3), (L+.3, Hc, D+.3), fer, bis=.25, arete=ar, mats={"y+": None} if ouvert else {})
    px = .62 if not roi_ else .74
    for sg in ((-1, 1) if not roi_ else (-1, 1)): w = 8*px; x0 = sg*L/2-w/2+(-sg*.1); b.motif(CLE, (x0, Hc-1.9, D+.02), (1, 0, 0), (0, 1, 0), px, .22, ar if not roi_ else "sc_patine")
    for sg in (-1, 1): b.boite((sg*(L+.2), Hc*.42, -1.6), (sg*(L+1.0), Hc*.42+1.1, 1.6), fer, bis=.2); b.boite((sg*(L+.8), Hc*.28, -2.4), (sg*(L+1.5), Hc*.28+.8, 2.4), ar, bis=.2)
    def couvercle():
        n = 7; t = np.linspace(0, np.pi, n); P = [(np.cos(a)*(D+.2), np.sin(a)*(D*.78)) for a in t]; an_ = lambda x, k=1.: [A_(x, y*k, z*k) for z, y in P]+[A_(x, -.01, -D*k), A_(x, -.01, D*k)]
        b.nappe([an_(-L-.1), an_(L+.1)], corps if roi_ else "sc_bois", bas=corps, haut=corps)
        for x in (-L+.9, 0, L-.9): b.nappe([an_(x-.95, 1.07), an_(x+.95, 1.07)], fer, bas=ar, haut=ar)
        b.boite((-L-.3, -.2, D-.5), (L+.3, 1.1, D+.55), fer, bis=.2, arete=ar); b.boite((-L-.3, -.2, -D-.55), (L+.3, 1.1, -D+.5), fer, bis=.2)
        if roi_: b.motif(LAURIERS, (-4.0, D*.80+.35, 3.4), (1, 0, 0), (0, 0, -1), .62, .3, "sc_or")
        k = 2.0 if roi_ else 1.5; b.boite((-k, -2.6, D+.3), (k, 1.7, D+1.3), "sc_or", bis=.35); b.nappe([anneau(y, 0, 0, R_, R_, 6, 2.)[:, [0, 2, 1]]*(1, 1, 1)+(0, -.5, 0) for y, R_ in ((D+1.0, 1.25*k/2+.2), (D+1.9, .9*k/2+.1), (D+2.2, .3))], "sc_cristal", haut="sc_cristal", fl=LUEUR)
    T = b.T
    if not ouvert: b.T = (T[0], T[0]@A_(0, Hc, 0)+T[1]); couvercle(); b.T = T
    else:
        R = rot(ax=-104); b.T = (T[0]@R, T[0]@(A_(0, Hc+.2, -D)-R@A_(0, 0, -D))+T[1]); couvercle(); b.face([(-L, -.05, -D), (L, -.05, -D), (L, -.05, D), (-L, -.05, D)], "sc_ebene"); b.T = T
        b.boite((-L+.7, 2, -D+.7), (L-.7, Hc-1.2, D-.7), None, mats={"y+": "sc_or"}); b.boite((-L+.6, Hc-2.4, -D+.6), (L-.6, Hc, D-.6), None, mats={})
        for a, d in (((-L+.6, 1.5, -D+.6), (L-.6, Hc, -D+.6)), ((-L+.6, 1.5, D-.6), (L-.6, Hc, D-.6))): z = a[2]; q = [(a[0], a[1], z), (d[0], a[1], z), (d[0], d[1], z), (a[0], d[1], z)]; b.face(q if z < 0 else q[::-1], "sc_ebene")
        for x in (-L+.6, L-.6): q = [(x, 1.5, D), (x, 1.5, -D), (x, Hc, -D), (x, Hc, D)]; b.face(q if x < 0 else q[::-1], "sc_ebene")
        for i in range(70 if roi_ else 46):   # le tas d'or, des pieces, quelques gemmes
            x, z = r.uniform(-L+1.6, L-1.6), r.uniform(-D+1.5, D-1.5); h = Hc-1.4+2.3*(1-(x/L)**2)*(1-(z/D)**2)*r.uniform(.6, 1.1); k = r.uniform(.8, 1.3); m = "sc_cristal" if i % 11 == 0 else "sc_rubis" if i % 13 == 0 else "sc_or"; R_ = rot(ay=r.uniform(0, 90), ax=r.uniform(-28, 28), az=r.uniform(-28, 28))
            b.boite((x-k, h-.35, z-k), (x+k, h+.35, z+k), m, R_, None, .28) if m == "sc_or" else b.boite((x-k*.7, h-.5, z-k*.7), (x+k*.7, h+.9, z+k*.7), m, R_, None, .45)
        b.boite((-L+.8, Hc-1.9, -D+.8), (L-.8, Hc-.9, D-.8), "sc_or", bis=.6)
        for x, z in ((3.4, 1.0), (-4.2, -1.2)): b.nappe([anneau(Hc+y, x, z, R_, R_, 6, 2.) for y, R_ in ((-.4, .8), (.5, .5), (1.2, 1.7), (2.4, 1.9), (2.5, 1.5), (1.4, 1.2))], "sc_or", bas="sc_or")
@sculpture("coffre_antique", "Coffre des anciens", "Ancient Chest", col=True, une=True, fin=3.)
def coffre_antique(b): coffre_(b, False)
@sculpture("coffre_antique_ouvert", "Coffre des anciens", "Ancient Chest", col=True, une=True, fin=3.)
def coffre_antique_ouvert(b): coffre_(b, True)
@sculpture("coffre_roi", "Coffre du dernier roi", "Last King's Chest", lum=7, col=True, une=True, fin=3.)
def coffre_roi(b): coffre_(b, False, True)
@sculpture("coffre_roi_ouvert", "Coffre du dernier roi", "Last King's Chest", lum=7, col=True, une=True, fin=3.)
def coffre_roi_ouvert(b): coffre_(b, True, True)
SOLEIL = lambda n, R0, R1: [(2*np.pi*i/n, R0, R1 if i % 2 else R1*.82) for i in range(n)]
@sculpture("porte_roi", "Porte scellée du roi", "King's Sealed Door", fin=6., scelle=True)
def porte_roi(b):
    """Cinq blocs sur six : deux vantaux de pierre, un cadre a la grecque, le laurier du roi autour d'une flamme, des rayons, la mer en bas ; des clous de bronze."""
    m, f, do, o, pa = "sc_marbre", "sc_marbre_b", "sc_dore", "sc_or", "sc_patine"; W, H, z = 40, 96, 3.0; r = rg("porte roi")
    for sg in (-1, 1):
        x0, x1 = (0.25, W) if sg > 0 else (-W, -0.25); b.boite((x0, 0, -4), (x1, H, z), m, bis=.5)
        a0, a1 = min(abs(x0), abs(x1)), max(abs(x0), abs(x1)); bx = lambda u0, u1, y0, y1, z0, z1, mat, **k: b.boite((sg*u0, y0, z0), (sg*u1, y1, z1), mat, **k)
        for u0, u1, y0, y1 in ((a0+.2, a0+4.2, 0, 30.2), (a0+.2, a0+4.2, 70.8, H), (a1-4.4, a1, 0, H), (a0, a1, 0, 5), (a0, a1, H-5, H), (a0, a1, 76, 79), (a0, a1, 22, 25)): bx(u0, u1, y0, y1, z-1, z+2.2, f, bis=.5)
        bx(a0+4.2, a1-4.4, 79, 91, z, z+.35, pa); b.motif(frise(3, [q for q in CLE]), (sg*20.1-15.2, 89.6, z+.35), (1, 0, 0), (0, 1, 0), (30.4/24, 1.3), 1.0, o, cote=do)
        for i, (u, v) in enumerate([(a1-2.2, 8+10*k) for k in range(9)]+[(a0+2.2, 8+10*k) for k in (0, 1, 2, 7, 8)]): b.pose(rot(ax=90), (sg*u, v, z+2.0)); b.nappe([ov_(0, 1.5), ov_(1.0, 1.4), ov_(1.8, .7)], do, haut=o); b.pose()
        for k, (y, h) in enumerate(((6, 4.4), (11, 4.0), (16, 3.4))):   # la mer : des vagues en ecailles
            for i in range(-1, 5):
                cx = sg*(a0+7+i*8.4+(k % 2)*4.2); t = np.linspace(0, np.pi, 8)
                for R_, zz, mat in ((4.3, 1.8, pa), (2.7, 2.3, f), (1.2, 2.8, pa)):
                    P = [A_(cx+R_*np.cos(q), y+R_*.92*np.sin(q), 0) for q in t]
                    if min(abs(p[0]) for p in P) < a0+4.2 or max(abs(p[0]) for p in P) > a1-4.2 or any(p[0]*sg < 0 for p in P): continue
                    b.nappe([[p*(1, 1, 0)+(0, 0, z-.5) for p in P][::-1], [p*(1, 1, 0)+(0, 0, z+zz*.55) for p in P][::-1]], mat, haut=mat)
        cy = 50.5
        for i in range(18):   # les rayons
            a = np.radians(5+10*i)-np.pi/2; u = A_(sg*np.cos(a), np.sin(a), 0); R1 = 34 if i % 2 else 29; e = lambda R_: A_(0, cy, 0)+u*R_; p1 = e(R1)
            if abs(p1[0]) > a1-5: p1 = e(R1*(a1-5)/abs(p1[0]))
            if not 26.5 < p1[1] < 75: p1 = e(np.linalg.norm(p1-A_(0, cy, 0))*((75 if p1[1] > 75 else 26.5)-cy)/(p1[1]-cy))
            abs(e(20.5)[0]) > 1.6 and np.linalg.norm(p1-A_(0, cy, 0)) > 22 and b.latte(e(20.2)+(0, 0, z+.4), p1+(0, 0, z+.4), 2.0 if i % 2 else 1.4, 1.4, (0, 0, 1), do if i % 2 else f, .3)
        N = 14; t = np.linspace(-np.pi/2+.06, np.pi/2-.06, N); ar = lambda R_, zz: [A_(sg*R_*np.cos(q), cy+R_*np.sin(q), zz) for q in t]   # le disque et son anneau, coupes en deux par la fente
        for i in range(N-1):
            for R0, R1, z0, z1, mat in ((0.3, 17, z, z+.7, pa), (17, 19.6, z, z+2.6, do)):
                A, B = [(sg*R_*np.cos(q), cy+R_*np.sin(q)) for R_ in (R0, R1) for q in t[i:i+2]][:2], [(sg*R1*np.cos(q), cy+R1*np.sin(q)) for q in t[i:i+2]]; q_ = [A[0], B[0], B[1], A[1]]; q_ = q_ if sg > 0 else q_[::-1]; b.face([(*p, z1) for p in q_], mat); mat == do and [b.face([(*c, z0), (*d, z0), (*d, z1), (*c, z1)][::s_], do) for (c, d), s_ in (((B[0], B[1]), sg), ((A[0], A[1]), -sg))]
        for i in range(9):   # le laurier
            a = np.radians(-74+19*i); c = A_(sg*13.2*np.cos(a), cy+13.2*np.sin(a), z+1.2); d = A_(-sg*np.sin(a), np.cos(a), 0)
            for s_ in (1, -1): b.feuille(c, d*.8+A_(sg*np.cos(a), np.sin(a), 0)*s_*.62, (0, 0, 1), 6.4, 1.9, o, c=r.uniform(.94, 1.1))
            b.latte(c-d*2.4, c+d*2.4, 1.0, 1.0, (0, 0, 1), do)
        # la moitie de la flamme
        fl = [(0, 41), (3.6, 41.4), (5.6, 44.4), (5.4, 47.4), (3.4, 50.4), (4.4, 54.6), (0, 61.5)]; P = [A_(sg*(u+.35), y, z+.6) for u, y in fl]; P2 = [A_(sg*(u*.55+.35), 41.6+(y-41)*.9, z+3.4) for u, y in fl]; b.nappe([P if sg > 0 else P[::-1], P2 if sg > 0 else P2[::-1]], o, haut=o)
        for i in range(3): x, y = r.uniform(a0+6, a1-6), r.uniform(0, 3); b.boite((sg*x-2.2, y, z+1.6), (sg*x+2.2, y+1.6, z+3.2), "sc_mousse", bis=.3)
def ov_(y, R_, n=8): return anneau(y, 0, 0, R_, R_, n, 2., t0=np.pi/n)
# ------------------------------------------------------------------ le sanctuaire des abysses : la sirene, les colonnes, le lustre, l'or, les panneaux
def bord_(b, f, d, mat):
    """La tranche d'un eventail : du bord de devant f au bord de derriere d."""
    f, d = np.asarray(f, float), np.asarray(d, float); hors = f.mean(0)-f[0]*0
    for i in range(len(f)-1):
        q = [f[i], f[i+1], d[i+1], d[i]]; n = np.cross(q[1]-q[0], q[3]-q[0]); c = (f[i]+f[i+1])/2-(f[0]+f[-1])/2; b.face(q if n@c > 0 else q[::-1], mat)
def coquille_(b, o, rx, ry, n=13, a1=80., ep=1.8, z0=0.):
    """Une grande coquille en eventail, cannelee, bordee d'or ; o : la charniere, l'ouverture vers z +."""
    N = 2*n+1; th = np.radians(np.linspace(-a1, a1, N)); Q = (.05, .22, .42, .62, .80, .93, 1.0); F_, D_ = [], []
    for q in Q:
        cr = np.where(np.arange(N) % 2 == 1, 1., 0.); k = q*(1-.055*(1-cr)*(q > .9)); z = z0-7.*np.sin(np.pi*q*.92)+6.*q**3; F_.append(np.stack([o[0]+rx*k*np.sin(th), o[1]+ry*k*np.cos(th)*(1-.10*np.abs(th/th[-1])**3), o[2]+z+cr*(.5+2.1*q)], 1)); D_.append(F_[-1]-(0, 0, ep)-np.outer(cr*(.5+2.1*q), (0, 0, 1)))
    b.nappe([np.concatenate([f, d[::-1]]) for f, d in zip(F_, D_)], lambda i, j: ("sc_nacre_rose" if i >= 4 else "sc_nacre_blanc" if (j//2) % 2 else "sc_nacre") if j < N-1 else "sc_marbre_b"); bord_(b, F_[-1], D_[-1], "sc_or")
    E_ = F_[-1]+(0, .3, -.4); b.tube(E_, 1.15, "sc_or", 5, haut="sc_or", bas="sc_or")
def corail_(b, o, d, L, r, k=2, m="sc_corail", graine=0):
    """Une branche de corail taillee, qui se divise."""
    g = rg(f"corail{graine}{o}{k}"); d = unit(np.array(d, float)); o = np.array(o, float); p = o+d*L; b.tube([o-d*.3, o+d*L*.5+g.uniform(-.1, .1, 3)*L, p], (r, r*.85, r*.7), m, 5, haut=m, bas=m)
    if k:
        for sg in (-1, 1): w = unit(np.cross(d, A_(.2, .1, 1))); corail_(b, p-d*L*.12, d+w*sg*g.uniform(.45, .85)+g.uniform(-.2, .2, 3), L*g.uniform(.55, .8), r*.7, k-1, m, graine+sg)
@sculpture("sirene", "Reine des abysses", "Queen of the Deep", lum=15, fin=8.)
def sirene(b):
    """Assise sur son rocher devant une coquille geante, la queue enroulee, une perle qui luit dans une main, le trident dans l'autre."""
    m = "sc_marbre_l"; r = rg("sirene"); coquille_(b, (0, 12, -13), 45, 73)
    # le rocher et les vagues
    n = 15; jit = r.uniform(-1, 1, (7, n)); b.nappe(np.array([anneau(y, 0, z, rx*1., rz, n, 2.3)*(1, 1, 1)+np.stack([jit[i]*2.4, jit[i-1]*(.0 if i in (0, 6) else 1.3), jit[i-2]*1.8], 1) for i, (y, z, rx, rz) in enumerate(((0, 0, 31, 20), (4, 0, 30, 19), (9, -.5, 26, 16.5), (13, -1.5, 21, 14), (18, -2.5, 16, 11.5), (23, -3, 12.5, 9.5), (26, -3, 10, 7.6)))]), "sc_pierre_b", bas="sc_pierre_b", haut="sc_pierre_b")
    for i, (x, z, k, a) in enumerate(((-24, 15, 1.0, 20), (-33, 5, 1.25, 60), (24, 17, 1.15, -25), (34, 6, 1.3, -60), (0, 23, .85, 0), (-13, 21, .8, 8), (13, 24, .8, -8))):
        b.pose(rot(ay=-a), (x, 0, z)); P = [(-7*k, .4, 0), (-3*k, 2.6*k, .4), (1.5*k, 6.6*k, .8), (5.6*k, 8.6*k, 1), (8.6*k, 7.2*k, 1), (8.4*k, 4.6*k, 1), (6.2*k, 4.4*k, 1)]; q = courbe(P, np.linspace(0, 1, 10)); b.tube(q, np.linspace(3.2, .8, 10)*k, "sc_ecaille_mer", 6, haut="sc_nacre_blanc", bas="sc_ecaille_mer"); b.tube(q[2:]+(0, 1.0*k, .5), np.linspace(1.7, .5, 8)*k, "sc_nacre_blanc", 5, haut="sc_nacre_blanc", bas="sc_nacre_blanc")
    b.pose(); [corail_(b, (x, y, z), (dx, 1, .25), L, 1.5, 3, c, i) for i, (x, y, z, dx, L, c) in enumerate(((-21, 11, 9, -.35, 7, "sc_corail"), (22, 10, 10, .4, 7.5, "sc_corail"), (-28, 5, 13, -.3, 5, "sc_or"), (29, 5, 12, .35, 5, "sc_or")))]
    # la queue : une longue courbe d'ecailles, qui passe devant le rocher et finit en nageoire
    K = 30; t = np.linspace(0, 1, K); P = courbe([(0, 36, 0), (.5, 30, 3.5), (5, 26, 11), (13, 20, 17), (18.5, 12.5, 21), (14, 7.4, 26), (2, 6.4, 29.5), (-11, 7.4, 29), (-20, 11.5, 26), (-26, 19, 23.5)], t); R_ = np.interp(t, np.linspace(0, 1, 10), (7.6, 8.8, 8.6, 7.6, 6.4, 5.2, 4.3, 3.5, 2.7, 1.9)); b.tube(P, R_*.95, "sc_ecaille_mer", 12, haut="sc_ecaille_mer", bas="sc_ecaille_mer")
    d = unit(np.gradient(P, axis=0)); u = unit(A_(1, 0, 0)-d[0]*d[0][0])
    for i in range(1, K-1):
        u = unit(u-d[i]*(u@d[i])); w = np.cross(d[i], u); k = 11; pas = np.linalg.norm(P[i+1]-P[i])
        for j in range(k):
            a = (j+.5*(i % 2))*2*np.pi/k; nn = u*np.cos(a)+w*np.sin(a); o = P[i]+nn*R_[i]*.92; b.latte(o-d[i]*.3, o+d[i]*pas*1.35+nn*.75, 2*np.pi*R_[i]/k*.94, .9, nn, "sc_ecaille_mer" if (i*5+j*3) % 11 else "sc_or", c=(.84, 1.0, 1.16)[(i+j) % 3])
    e = P[-1]; de = unit(A_(-.55, .82, -.05))
    for a, L, l, c in ((-62, 15, 2.8, .92), (-42, 20, 3.2, 1.08), (-22, 19, 3.0, .96), (0, 14, 2.4, 1.1), (22, 18, 3.0, .96), (42, 20, 3.2, 1.08), (62, 15, 2.8, .92)): b.feuille(e-de*1.4, rot(az=a)@de+A_(0, 0, .12), (0, 0, 1), L, l, "sc_ecaille_mer", c)
    b.boite(e-1.6, e+1.6, "sc_or", rot(az=34), None, .5)
    for sg in (-1, 1): [b.feuille((sg*6.4, 33.5, 1), A_(sg*(1-.3*q), -.55+.5*q, -.3+.2*q), (0, .3, 1), 9-q, 1.9, "sc_ecaille_mer", .95+.08*q) for q in range(3)]
    # le buste, les bras, le trident, la perle
    buste(b, 37., 0.); b.nappe([anneau(y, 0, 0, a, c_, 20, 2.4) for y, a, c_ in ((33.6, 8.4, 7.2), (34.0, 9.0, 7.8), (35.4, 8.6, 7.4), (35.8, 8.0, 6.8))], "sc_or", bas="sc_or", haut="sc_or")
    br = lambda P, q: b.tube(courbe(P, np.linspace(0, 1, 7)), np.interp(np.linspace(0, 1, 7), np.linspace(0, 1, len(q)), q), m, 8, haut=m, bas=m, phase=.4); an_ = lambda p, dr, R0: b.tube([np.array(p)-unit(A_(*dr))*.9, np.array(p)+unit(A_(*dr))*.9], R0, "sc_or", 8, haut="sc_or", bas="sc_or")
    br([(-6.6, 54.6, -.6), (-12.4, 52, 0), (-15.8, 46.6, 3), (-17.4, 45.8, 8.6)], (3.2, 2.9, 2.3, 1.8)); an_((-13.4, 50.6, .8), (-.5, -.8, .3), 3.2); an_((-16.9, 46, 6.4), (-.2, -.1, 1), 2.5)
    br([(6.6, 54.6, -.6), (12.6, 51.6, 1.6), (16.6, 54.4, 6.4), (17.6, 60.6, 8.6)], (3.2, 2.9, 2.3, 1.8)); an_((11.6, 51.8, 1.2), (.7, -.4, .3), 3.2); an_((17.3, 58.4, 8), (.1, 1, .3), 2.5)
    b.boite((-20.2, 43.2, 7.6), (-15.2, 48.0, 12.4), m, bis=.8); [b.boite((-20.6, 43.4+1.15*i, 11.4), (-15.4, 44.4+1.15*i, 13.4), m, bis=.35) for i in range(4)]
    T = b.T; x, z = -17.8, 10.6; b.tube([(x, 6, z), (x, 40, z), (x, 72, z)], 1.0, "sc_or", 6, haut="sc_or", bas="sc_or"); [b.boite((x-1.7, y-.9, z-1.7), (x+1.7, y+.9, z+1.7), "sc_dore", rot(ay=45), None, .4) for y in (9, 36, 54, 70)]; b.boite((x-2.2, 71.2, z-2.2), (x+2.2, 74.4, z+2.2), "sc_or", rot(ay=45), None, .6)
    lam = lambda x_, y0, y1, l: b.nappe([[A_(x_-l*k, y, z), A_(x_, y, z+.9*k), A_(x_+l*k, y, z), A_(x_, y, z-.9*k)] for k, y in ((.7, y0), (1., y0+3), (1.3, y1-5), (.05, y1))], "sc_or", bas="sc_or", haut="sc_or"); lam(x, 74, 92, 1.5)
    for sg in (1, -1): q = courbe([(x+sg*1, 73.4, z), (x+sg*5, 74.4, z), (x+sg*7, 78, z), (x+sg*6.6, 81, z)], np.linspace(0, 1, 6)); [b.latte(q[i]-unit(q[i+1]-q[i])*.3, q[i+1]+unit(q[i+1]-q[i])*.3, 1.7, 1.8, (0, 0, 1), "sc_or", .35) for i in range(5)]; lam(x+sg*6.6, 80, 89.5, 1.2)
    b.boite((14.8, 60.4, 6.2), (20.6, 63.0, 11.4), m, bis=.8); [b.latte((17.7+3.0*np.cos(a), 62, 8.9+2.8*np.sin(a)), (17.7+4.4*np.cos(a), 65.6, 8.9+4.2*np.sin(a)), 1.5, 1.4, (np.cos(a), -.3, np.sin(a)), m, .3) for a in np.linspace(.3, 5.9, 5)]
    N = 12; [b.nappe([[A_(17.7+6.3*np.sin(f)*np.cos(a), 69.2+6.3*np.cos(f), 8.9+6.3*np.sin(f)*np.sin(a)) for a in np.arange(N)*2*np.pi/N] for f in np.linspace(3.05, .09, 8)], "sc_perle", bas="sc_perle", haut="sc_perle", fl=LUEUR)]
    # la chevelure, longue et ondulee, la tete, la couronne de corail
    for i in range(9): x = -8+2*i; q = r.uniform(.8, 1.2); P = [(x*.55, 63, -4.6), (x*.9, 55, -6.4), (x*1.15+q, 47, -7.6), (x*1.25-q, 39, -7.2), (x*1.4+q, 31, -8.6-.3*abs(x))]; b.tube(courbe(P, np.linspace(0, 1, 8)), np.linspace(2.1, .8, 8), m, 6, haut=m, bas=m)
    for sg in (-1, 1): [b.tube(courbe([(sg*(5.0+k), 62-k, 2.2-k), (sg*(6.6+k), 55, 4.4-k), (sg*(5.6+1.6*k), 49, 6.6-.8*k), (sg*(6.8+k), 43.5, 6.6-k)], np.linspace(0, 1, 7)), np.linspace(1.6, .6, 7), m, 6, haut=m, bas=m) for k in (0, 1.4)]
    b.pose(rot(ay=6, ax=4), (0, 55.6, -.2)); tete(b, False); b.nappe([anneau(y, 0, -.3, a, a*1.02, 16, 2.3) for y, a in ((8.6, 6.7), (8.9, 7.3), (11.0, 7.4), (11.4, 6.8))], "sc_or", bas="sc_or", haut="sc_or")
    for i in range(9): a = np.radians(-10+25*i); c, s_ = np.cos(a), np.sin(a); corail_(b, (7.0*c, 10.8, -.3+7.0*s_), (c*.35, 1, s_*.35), 3.4+1.6*(i % 2 == 0), .75, 1 if i % 2 else 2, "sc_corail" if i % 2 == 0 else "sc_or", 40+i); b.boite((7.5*c-.8, 9.2, -.3+7.5*s_-.8), (7.5*c+.8, 10.8, -.3+7.5*s_+.8), "sc_perle", rot(ay=45), None, .5)
    b.pose()
@sculpture("colonne_mer", "Colonne des abysses", "Column of the Deep", fin=8.)
def colonne_mer(b):
    """Sept blocs de haut : un fut cannele, trois anneaux, un chapiteau de vagues et de coquilles."""
    m, b_, do, pa = "sc_marbre_l", "sc_marbre", "sc_dore", "sc_patine"; b.boite((-10.5, 0, -10.5), (10.5, 3, 10.5), b_, bis=.5); b.boite((-9.4, 3, -9.4), (9.4, 5.2, 9.4), b_, bis=.4); c8 = lambda y, R_: anneau(y, 0, 0, R_, R_, 16, 2., t0=np.pi/16)
    b.nappe([c8(5.2, 8.0), c8(5.8, 8.8), c8(7.4, 8.8), c8(8.2, 7.6)], do, haut=do); n = 32; k = lambda y, R_: anneau(y, 0, 0, R_, R_, n, 2., .16, 16, .1); b.nappe([k(8, 6.9), k(20, 7.0), k(36, 6.8), k(52, 6.6), k(68, 6.4), k(84, 6.1), k(92, 5.9)], m)
    for y in (24, 74): b.nappe([c8(y, 7.2), c8(y+.5, 7.9), c8(y+4.5, 7.9), c8(y+5, 7.2)], pa, bas=pa, haut=pa); [b.nappe([c8(y+d, 7.6), c8(y+d+.2, 8.3), c8(y+d+.9, 8.3), c8(y+d+1.1, 7.6)], do, bas=do, haut=do) for d in (-.6, 4.4)]; [(b.pose(rot(ay=45*i)), b.boite((-.9, y+1.5, 7.2), (.9, y+3.4, 8.8), "sc_or", rot(az=45), None, .3)) for i in range(8)]; b.pose()
    b.nappe([c8(91, 6.0), c8(91.6, 7.2), c8(93, 7.2), c8(94, 6.4), c8(100, 8.2), c8(105, 10.6)], m, haut=m)
    for i in range(4):
        b.pose(rot(ay=90*i)); N = 11; th = np.radians(np.linspace(-84, 84, N)); F_ = [[A_(9.0*q*np.sin(a), 94.6+10*q*np.cos(a)*(1 if q else 1), 7.4+2.2*q+(.9 if j % 2 else 0)*q) for j, a in enumerate(th)] for q in (.08, .5, 1.)]; b.nappe([np.array(f+[p-(0, 0, 1.4) for p in f[::-1]]) for f in F_], lambda i_, j: "sc_nacre" if j % 4 < 2 else "sc_nacre_blanc"); bord_(b, F_[-1], np.array(F_[-1])-(0, 0, 1.4), "sc_or")
        b.pose(rot(ay=45+90*i)); q = courbe([(0, 96, 7.6), (0, 101.5, 10.4), (0, 105, 13.0), (0, 103.4, 14.8), (0, 101.6, 13.6)], np.linspace(0, 1, 8)); [b.latte(q[j]-unit(q[j+1]-q[j])*.3, q[j+1]+unit(q[j+1]-q[j])*.3, 3.2, 2.0, (1, 0, 0), do, .4) for j in range(0)]; b.tube(q, np.linspace(2.1, 1.0, 8), m, 6, haut=m, bas=m)
    b.pose(); b.boite((-11.4, 105.4, -11.4), (11.4, 108.6, 11.4), b_, bis=.5); b.boite((-10.4, 108.6, -10.4), (10.4, 112, 10.4), pa, bis=.3, arete=do)
@sculpture("lustre_mer", "Lustre de cristal", "Crystal Chandelier", lum=15)
def lustre_mer(b):
    """Pendu a la coupole : deux couronnes de bronze, des cristaux qui descendent, des chaines ; y = 0 : le bas."""
    do, o, br = "sc_dore", "sc_or", "sc_bronze"; r = rg("lustre"); an = lambda y, R_, n=16: anneau(y, 0, 0, R_, R_, n, 2., t0=np.pi/n)
    def cristal(p, L, R_, d=(0, -1, 0)): d = unit(A_(*d)); u = unit(np.cross(d, A_(.3, .1, 1))); w = np.cross(d, u); b.nappe([[np.array(p)+d*L*q+(u*np.cos(a)+w*np.sin(a))*R_*k for a in np.arange(6)*np.pi/3] for q, k in ((-.12, .3), (0, .9), (.25, 1.), (.62, .8), (1., .04))], "sc_cristal", bas="sc_cristal", haut="sc_cristal", fl=LUEUR)
    for y, R_, n in ((22, 25, 12), (38, 14, 8)):
        b.nappe([an(y, R_-1.2), an(y-.2, R_+.9), an(y+3.4, R_+.9), an(y+3.2, R_-1.2), an(y, R_-1.2)], do); b.nappe([an(y+.9, R_+.8), an(y+1.0, R_+1.5), an(y+2.2, R_+1.5), an(y+2.3, R_+.8)], o)
        for i in range(n): a = 2*np.pi*i/n; c, s = np.cos(a), np.sin(a); cristal((c*R_, y-1.6, s*R_), 11 if i % 2 else 15, 2.1); b.boite((c*R_-1.5, y-1.8, s*R_-1.5), (c*R_+1.5, y+.3, s*R_+1.5), br, rot(ay=-np.degrees(a)), None, .4, do); b.latte((c*R_, y+3, s*R_), (c*(R_+2.4), y+8.4, s*(R_+2.4)), 2.0, 1.2, (c, .3, s), o, .3)
        for i in range(4): a = 2*np.pi*(i+.5)/4; b.latte((np.cos(a)*(R_-.5), y+1.6, np.sin(a)*(R_-.5)), (0, y+1.6, 0), 1.8, 1.8, (0, 1, 0), br, .3)
    for i in range(8): a = 2*np.pi*i/8; b.tube([(np.cos(a)*24, 25, np.sin(a)*24), (np.cos(a)*14, 41, np.sin(a)*14), (0, 60, 0)], .55, o, 4)
    b.nappe([an(12, .5, 8), an(16, 3.4, 8), an(20, 4.6, 8), an(26, 2.6, 8), an(40, 1.9, 8), an(58, 1.6, 8)], br, bas=o, haut=br); b.nappe([an(56, 1.6, 8), an(59, 4.6, 8), an(63, 6, 8), an(64, 6, 8)], do, haut=do); cristal((0, 13, 0), 13, 3.4)
    [cristal((np.cos(a)*4, 15, np.sin(a)*4), 9, 1.7, (np.cos(a)*.35, -1, np.sin(a)*.35)) for a in np.arange(6)*np.pi/3]
def piece_(b, p, k, g): b.nappe([anneau(y, 0, 0, k, k, 8, 2.) for y in (0, .55)], "sc_or", bas="sc_or", haut="sc_or") if 0 else b.boite((p[0]-k, p[1]-.3, p[2]-k), (p[0]+k, p[1]+.3, p[2]+k), "sc_or", rot(ay=g.uniform(0, 90), ax=g.uniform(-24, 24), az=g.uniform(-24, 24)), None, 0, c=g.uniform(.80, 1.18))
def tas_(b, R_, H_, n, graine):
    """Un tas d'or : un cone de pieces, des coupes, des gemmes, un collier de perles."""
    g = rg(f"tas{graine}"); h = lambda x, z: H_*max(0, 1-np.hypot(x, z)/R_)**.8; K = 12; b.nappe([[A_(R_*q*np.cos(a), max(0, H_*(1-q)**.8-.8), R_*q*np.sin(a)) for a in np.arange(K)*2*np.pi/K] for q in (1., .75, .5, .25, .04)], "sc_or", haut="sc_or")
    for i in range(n): a, q = g.uniform(0, 6.28), R_*1.05*g.random()**.5; x, z = q*np.cos(a), q*np.sin(a); piece_(b, (x, h(x, z)+.1, z), g.uniform(1.0, 1.5), g)
    for i in range(max(3, n//34)): a, q = g.uniform(0, 6.28), R_*.8*g.random()**.5; x, z = q*np.cos(a), q*np.sin(a); y = h(x, z); k = g.uniform(1.1, 1.8); b.boite((x-k, y-.3, z-k), (x+k, y+1.7*k, z+k), ("sc_cristal", "sc_rubis", "sc_ecaille_mer")[i % 3], rot(ay=g.uniform(0, 90), az=g.uniform(-25, 25)), None, k*.55)
    for i in range(max(1, n//110)): a = g.uniform(0, 6.28); x, z = R_*.42*np.cos(a), R_*.42*np.sin(a); y = h(x, z)-.4; b.pose(rot(az=g.uniform(-38, 38), ax=g.uniform(-30, 30)), (x, y, z)); b.nappe([anneau(y_, 0, 0, q, q, 8, 2.) for y_, q in ((-1, 2.0), (.2, 1.6), (1.0, .7), (3.0, .7), (4.0, 2.4), (6.8, 3.0), (7.0, 2.5), (4.8, 2.0))], "sc_or", bas="sc_or", haut="sc_dore"); b.pose()
    a = np.linspace(.4, 4.4, 14); [b.boite(A_(R_*.72*np.cos(q)-.65, h(R_*.72*np.cos(q), R_*.72*np.sin(q))+.2, R_*.72*np.sin(q)-.65), A_(R_*.72*np.cos(q)+.65, h(R_*.72*np.cos(q), R_*.72*np.sin(q))+1.5, R_*.72*np.sin(q)+.65), "sc_nacre_blanc", None, None, .4) for q in a]
@sculpture("tas_or_petit", "Tas d'or", "Gold Pile", col=True, une=True)
def tas_or_petit(b): tas_(b, 8.4, 5.5, 130, 1)
@sculpture("tas_or_grand", "Monceau d'or", "Great Gold Pile")
def tas_or_grand(b): tas_(b, 21, 14, 460, 2)
DAUPHIN = ["............####............", "..........########..........", ".........###########........", "........#############.......", ".......###############......", "......#################.....", "......####.#############....", ".....##################.....", "..##################.#......", ".#####..############........", "..........##########........", "...........#########........", "............########........", ".............#######........", "..............######........", "...............#####........", "................####........", ".............##.###.##......", "............###########.....", "...........####.....####....", "............#..........#...."]
POULPE = [".........########.........", ".......############.......", "......##############......", "......##############......", "......###..####..###......", "......###..####..###......", "......##############......", ".......############.......", "........##########........", ".......############.......", "..##..##############..##..", ".####.######..######.####.", ".#..######......######..#.", ".#...####........####...#.", ".##..###..##..##..###..##.", "..#####..####.####.#####..", "...###...#..#.#..#...###..", "........##..#.#..##.......", "........#..##.##..#.......", ".......##..#...#..##......", ".......#..##...##..#......", ".......####.....####......"]
def panneau_(b, dessin, bas_):
    """Un panneau de trois blocs sur trois : un cadre, un fond sarcelle, une bete de la mer en relief sur deux epaisseurs, des vagues ; adosse a z = -8."""
    m, pa, do, o = "sc_marbre", "sc_patine", "sc_dore", "sc_or"; z = -8; b.boite((-23.6, .4, z), (23.6, 47.6, z+2), m, bis=.3)
    for a, d in (((-24, 0, z), (24, 4, z+4.6)), ((-24, 44, z), (24, 48, z+4.6)), ((-24, 4, z), (-20, 44, z+4.6)), ((20, 4, z), (24, 44, z+4.6))): b.boite(a, d, m, bis=.6)
    b.boite((-20, 4, z+1.6), (20, 44, z+2.4), pa); [b.boite((sx*22-1.3, sy-1.3, z+4.2), (sx*22+1.3, sy+1.3, z+5.6), o, rot(az=45), None, .4) for sx in (-1, 1) for sy in (2, 46)]
    w = len(dessin[0]); px = 1.24; b.motif(dessin, (-w*px/2, 42.4, z+2.4), (1, 0, 0), (0, 1, 0), px, 2.0, m); dedans = [[l[i] == "#" for i in range(w)] for l in dessin]; H_ = len(dessin); g2 = ["".join("#" if all(0 <= y+dy < H_ and 0 <= x+dx < w and dedans[y+dy][x+dx] for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, 1))) else "." for x in range(w)) for y in range(H_)]; b.motif(g2, (-w*px/2, 42.4, z+4.4), (1, 0, 0), (0, 1, 0), px, 1.1, "sc_marbre_l")
    for k, y in enumerate((bas_, bas_-4.4)):
        for i in range(-3, 4):
            cx = i*8+(k % 2)*4; t = np.linspace(0, np.pi, 7)
            if abs(cx) > 16.2: continue
            for R1, zz, mat in ((4.0, 2.2, do), (2.7, 2.7, pa), (1.4, 3.2, m)): P = [A_(cx+R1*np.cos(q), y+R1*np.sin(q), 0) for q in t]; b.nappe([[p+(0, 0, z+2.2) for p in P][::-1], [p+(0, 0, z+2.2+zz) for p in P][::-1]], mat, haut=mat)
@sculpture("panneau_dauphin", "Bas-relief au dauphin", "Dolphin Relief", fin=8.)
def panneau_dauphin(b): panneau_(b, DAUPHIN, 9.4)
@sculpture("panneau_poulpe", "Bas-relief au poulpe", "Octopus Relief", fin=8.)
def panneau_poulpe(b): panneau_(b, POULPE, 9.4)
@sculpture("applique_mer", "Applique de cristal", "Crystal Wall Lamp", lum=13, col=True, une=True)
def applique_mer(b):
    """Contre un mur (z = -8) : une coquille de bronze, un cristal qui luit."""
    b.boite((-3.4, 1, -8), (3.4, 14, -6.8), "sc_dore", bis=.4, arete="sc_or"); b.latte((0, 3, -7), (0, 4.6, -1), 2.2, 2.0, (0, 1, 0), "sc_bronze", .4, "sc_dore"); N = 9; th = np.radians(np.linspace(-90, 90, N)); F_ = [[A_(5.6*q*np.sin(a), 4.2+3.4*q*(1-.25*abs(np.sin(a))), -1+4.6*q*np.cos(a)+(.5 if j % 2 else 0)) for j, a in enumerate(th)] for q in (.2, .7, 1.)]; b.nappe([np.array(f+[p-(0, 1.2, 0) for p in f[::-1]]) for f in F_], "sc_or"); bord_(b, F_[-1], np.array(F_[-1])-(0, 1.2, 0), "sc_dore")
    for x, z, L, R_, a in ((0, -1, 10, 2.2, 0), (-2.4, -1.4, 6.6, 1.5, 16), (2.4, -1.2, 7.4, 1.5, -16), (0, 1.2, 5.4, 1.3, 0)): d = rot(az=a)@A_(0, 1, .08); u = A_(1, 0, 0); w = np.cross(d, u); b.nappe([[A_(x, 5, z)+d*L*q+(u*np.cos(t)+w*np.sin(t))*R_*k for t in np.arange(6)*np.pi/3] for q, k in ((0, .9), (.2, 1.), (.65, .8), (1., .05))], "sc_cristal", bas="sc_cristal", haut="sc_cristal", fl=LUEUR)
@sculpture("porteuse_mer", "Porteuse de perle", "Pearl Bearer")
def porteuse_mer(b): porteuse(b, 2)
# ------------------------------------------------------------------ la crypte de la Sibylle : les perles, le trepied, l'autel au S
def perle_(b, vive):
    c = A_(-1, -4.8, -7.5); R_ = 4.4; b.nappe([[c+R_*A_(np.sin(f)*np.cos(a), np.cos(f), np.sin(f)*np.sin(a)) for a in np.arange(12)*np.pi/6] for f in np.linspace(3.05, .09, 9)], "sc_perle" if vive else "sc_nacre", bas="sc_perle" if vive else "sc_nacre", haut="sc_perle" if vive else "sc_nacre", fl=LUEUR if vive else 0)
@sculpture("perle_sibylle", "Perle de la Sibylle", "Sibyl's Pearl", col=True, une=True)
def perle_sibylle(b): perle_(b, False)
@sculpture("perle_sibylle_vive", "Perle de la Sibylle", "Sibyl's Pearl", lum=14, col=True, une=True)
def perle_sibylle_vive(b): perle_(b, True)
def trepied_(b, allume):
    """Le trepied des oracles : une cuve plate gravee a la grecque, quatre pattes de blocs, de l'algue ; allume, un feu froid."""
    br, ar, pa = "sc_bronze_v", "sc_bronze_c", "sc_patine"; r = rg("trepied"); an = lambda y, R_, n=8: anneau(y, 0, 0, R_, R_, n, 2., t0=np.pi/8)
    for i in range(4):
        b.pose(rot(ay=45+90*i))
        for (y0, z0), (y1, z1), l in (((18.4, 9.2), (13.0, 8.4), 4.0), ((13.4, 8.2), (8.0, 9.6), 3.4), ((8.4, 9.4), (3.4, 11.4), 3.8)): b.latte((0, y0, z0), (0, y1, z1), l, l*.9, (0, .2, 1), br, .5, ar)
        b.boite((-2.6, 0, 9.0), (2.6, 3.8, 14.0), br, bis=.6, arete=ar); b.boite((-2.4, 11.6, 6.6), (2.4, 14.6, 10.8), br, bis=.6, arete=ar); b.boite((-2.2, 18.0, 10.2), (2.2, 24.4, 14.4), br, bis=.6, arete=ar); b.boite((-1.2, 23.8, 11.2), (1.2, 26.2, 13.4), ar, bis=.4); b.boite((-1.0, 20.2, 14.0), (1.0, 22.4, 15.0), pa, bis=.3)
        b.latte((0, 10.2, 8.4), (0, 10.2, 0), 1.8, 1.8, (0, 1, 0), br, .3)
    b.pose(); b.nappe([an(14.6, 5.4), an(16.6, 9.8), an(18.0, 11.4), an(18.6, 12.2), an(22.6, 12.4), an(23.4, 11.8), an(23.4, 9.8)], lambda i, j: ar if i in (2, 4, 5) else br, bas=br); b.nappe([an(23.4, 9.9), an(20.0, 9.0)], "sc_ebene", sens=False); b.face([(-8.6, 20.4, 8.6), (8.6, 20.4, 8.6), (8.6, 20.4, -8.6), (-8.6, 20.4, -8.6)], "sc_fil" if allume else "sc_ebene", fl=LUEUR if allume else 0)
    for i in range(8): b.pose(rot(ay=45*i)); b.motif(CLE, (-1.8, 21.9, 11.55 if i % 2 == 0 else 11.4), (1, 0, 0), (0, 1, 0), .45, .35, ar) if i % 2 == 0 else None
    b.pose(); [b.boite((x-k, 20.2, z-k), (x+k, 21.2+k*.5, z+k), "sc_ebene", rot(ay=r.uniform(0, 90)), None, .3) for x, z, k in ((3.2, -2.4, 1.6), (-3.6, 2.2, 1.9), (.6, 4.4, 1.3), (-1.4, -4.2, 1.5))]
    for i in range(9): a = r.uniform(0, 6.28); x, z = 12.6*np.cos(a), 12.6*np.sin(a); L = r.uniform(3, 9); b.latte((x, 22.6, z), (x*1.02, 22.6-L, z*1.02), r.uniform(.8, 1.5), .6, (x, 0, z), "sc_algue", c=r.uniform(.85, 1.15))
    if allume: flamme(b, 20.6, e=(1.7, 1.75), m="sc_feu_mer")
@sculpture("trepied_sibylle", "Trépied de la Sibylle", "Sibyl's Tripod", col=True, une=True)
def trepied_sibylle(b): trepied_(b, False)
@sculpture("trepied_sibylle_allume", "Trépied de la Sibylle", "Sibyl's Tripod", lum=15, col=True, une=True)
def trepied_sibylle_allume(b): trepied_(b, True)
S_MOT = ["..####..", ".##..##.", "##....##", "##......", ".##.....", "..###...", "....###.", "......##", "......##", "##....##", ".##..##.", "..####.."]
@sculpture("autel_sibylle", "Autel de la Sibylle", "Sibyl's Altar", fin=8.)
def autel_sibylle(b):
    """Deux marches, un de de marbre ou l'S se lit entre deux lauriers, une table fendue ; dessus, un tonneau creve, un rameau de bronze, des coquillages, de l'algue."""
    m, m2, br, ar, al = "sc_marbre", "sc_marbre_l", "sc_bronze_v", "sc_bronze_c", "sc_algue"; r = rg("autel")
    b.boite((-23, 0, -17), (23, 5, 17), m, bis=.8); b.boite((-20, 5, -14.5), (20, 9.4, 14.5), m2, bis=.7)
    for i in range(9): b.motif(CLE, (-18.4+4.1*i, 8.7, 14.5), (1, 0, 0), (0, 1, 0), .48, .35, ar)
    b.boite((-16.5, 9.4, -11.5), (16.5, 32, 11.5), m2, bis=.6); [b.boite((sx*14.4-1.8, 9.4, sz*9.6-1.8), (sx*14.4+1.8, 32, sz*9.6+1.8), m, bis=.4) for sx in (-1, 1) for sz in (-1, 1)]; b.boite((-13, 11.6, 11.2), (13, 30.4, 11.9), "sc_marbre_b")
    b.motif(S_MOT, (-4.6, 28.4, 11.9), (1, 0, 0), (0, 1, 0), 1.15, .6, "sc_patine")
    for sg in (1, -1): P = courbe([(sg*3.0, 12.4, 12.3), (sg*9.4, 14.4, 12.3), (sg*11.0, 21, 12.3), (sg*8.6, 27.6, 12.3)], np.linspace(0, 1, 8)); [b.latte(u, v, .8, .7, (0, 0, 1), ar) for u, v in zip(P[:-1], P[1:])]; [b.feuille(P[i]+(0, 0, .3), unit(unit(P[i+1]-P[i])+k*A_(unit(P[i+1]-P[i])[1], -unit(P[i+1]-P[i])[0], 0)*.9), (0, 0, 1), 3.6, .9, ar if k > 0 else "sc_dore", 1.05) for i in range(7) for k in (-1, 1)]
    b.boite((-19, 32, -13.8), (19, 36.4, 13.8), m, bis=.8); b.boite((-17.6, 30.6, -12.6), (17.6, 32.2, 12.6), m2, bis=.4)
    # le tonneau creve, couche : ses douves, ses cercles, les morceaux
    b.pose(rot(ay=24), (3.0, 43.4, -1.0)); n = 12
    for i in range(n):
        a = 2*np.pi*i/n
        if i in (2, 3): continue
        L = 11 if i not in (1, 4) else 5; q = lambda x, R_: A_(x, R_*np.sin(a), R_*np.cos(a)); [b.latte(q(x0, R0), q(x1, R1), 3.6, 1.1, q(0, 1), "sc_bois", .2, c=r.uniform(.8, 1.1)) for x0, R0, x1, R1 in ((-10, 5.6, -3, 6.9), (-3, 6.9, min(3, L), 6.9), (3, 6.9, L, 5.6)) if x1 > x0]
        [b.latte(A_(x, R_*np.sin(a-.27), R_*np.cos(a-.27)), A_(x, R_*np.sin(a+.27), R_*np.cos(a+.27)), 1.5, .5, q(0, 1), br, c=1.05) for x, R_ in ((-8, 6.7), (-2.6, 7.6), (5.5, 7.1)) if x < L]
    b.boite((-9.4, -5, -5), (-8.6, 5, 5), "sc_bois", bis=2.0); b.pose()
    for x, y, z, L, a in ((13, 37.2, 6, 8, 30), (9, 37.2, 9.5, 7, -20), (15, 37.3, -4, 6, 70)): b.boite((x-L/2, y-.7, z-1.4), (x+L/2, y+.6, z+1.4), "sc_bois", rot(ay=a, az=r.uniform(-8, 8)), None, .25)
    P = courbe([(-6, 37, 9), (-12, 41, 8), (-16, 48, 6), (-17.4, 55, 4)], np.linspace(0, 1, 8)); [b.latte(u, v, 1.0, 1.0, (0, .3, 1), ar, .2) for u, v in zip(P[:-1], P[1:])]
    for i in range(1, 8): d = unit(P[min(i+1, 7)]-P[i-1]); w = unit(np.cross(d, A_(0, .2, 1))); [b.feuille(P[i], unit(d+k*w*.9), (0, .3, 1), 6.2-.3*i, 1.5, ar if k > 0 else "sc_dore", r.uniform(.95, 1.08)) for k in (-1, 1)]; i == 7 and b.feuille(P[i], d, (0, .3, 1), 6, 1.5, ar)
    [b.boite((x-k, 36.2, z-k), (x+k, 36.2+1.7*k, z+k), "sc_osseux" if "sc_osseux" in TEX else "sc_nacre_blanc", rot(ay=30*x), None, k*.4) for x, z, k in ((-2, 10.5, 1.3), (1.4, 11.4, .9), (-14, -8, 1.4))]
    for i in range(26): x = r.uniform(-19, 19); L = r.uniform(2, 11); z = 14.1; b.latte((x, 36.3, z), (x+r.uniform(-.3, .3), 36.3-L, z), r.uniform(1.0, 2.2), .6, (0, 0, 1), al, c=r.uniform(.8, 1.15))
    for i in range(16): z = r.uniform(-13, 13); sg = r.choice((-1, 1)); L = r.uniform(2, 12); b.latte((sg*19.3, 36.3, z), (sg*19.3, 36.3-L, z), r.uniform(1.0, 2.2), .6, (sg, 0, 0), al, c=r.uniform(.8, 1.15))
    [b.boite((x-k, y, z-k*.6), (x+k, y+.7, z+k*.6), "sc_mousse") for x, y, z, k in ((-12, 36.2, 9, 4), (8, 36.2, -9, 5), (-20, 4.9, 15, 3), (17, 9.2, 13, 3), (21, 4.9, -6, 2.4))]
# ------------------------------------------------------------------ cuisson : l'ombre douce, puis le partage en cases
def affiner(b, m):
    """Coupe les grandes facettes en carreaux de m unites au plus : l'ombre des creux reste au bord au lieu de ternir toute la face."""
    L = []
    for p, uv, t, c, n, f in b.q:
        a = max(np.linalg.norm(p[1]-p[0]), np.linalg.norm(p[2]-p[3])); d = max(np.linalg.norm(p[2]-p[1]), np.linalg.norm(p[3]-p[0])); i, j = max(1, int(np.ceil(a/m-.01))), max(1, int(np.ceil(d/m-.01)))
        if f & LUEUR or i*j == 1 or np.allclose(p[2], p[3]): L.append([p, uv, t, c, n, f]); continue
        B = lambda q, u, v: (q[0]*(1-u)+q[1]*u)*(1-v)+(q[3]*(1-u)+q[2]*u)*v
        for x in range(i):
            for y in range(j): U = ((x/i, y/j), ((x+1)/i, y/j), ((x+1)/i, (y+1)/j), (x/i, (y+1)/j)); L.append([np.array([B(q, u, v) for u, v in U]) if k < 3 else None for k, q in enumerate((p, uv, c))]); q_ = L[-1]; L[-1] = [q_[0], q_[1], t, q_[2], n, f]
    b.q = L
def cuire(nom, rays=40, R=9.):
    b = Bloc(nom); S[nom]["f"](b); S[nom].get("fin") and affiner(b, S[nom]["fin"]); P = np.array([q[0] for q in b.q], np.float32); N_ = np.array([q[4] for q in b.q], np.float32); fl = np.array([q[5] for q in b.q]); ex = np.array([q[2].startswith(("sc_feu", "sc_chute")) for q in b.q])
    so = ctypes.CDLL("/tmp/ile/occ.so"); g = lambda a: a.ctypes.data_as(ctypes.c_void_p); C = P*.94+P.mean(1, keepdims=True)*.06; pts = np.ascontiguousarray(C.reshape(-1, 3)); nn = np.ascontiguousarray(np.repeat(N_, 4, 0)); o = np.zeros(len(pts), np.float32); m = np.ascontiguousarray(P[~ex]); so.occ(g(m), ctypes.c_long(len(m)), g(pts), g(nn), ctypes.c_long(len(pts)), rays, ctypes.c_float(R), g(o)); o = o.reshape(-1, 4)
    F = []; f3 = rg("veines"); K = f3.normal(0, 1, (5, 3))*.13; h3 = f3.random(5)*6.28
    def veine(p): w = sum(np.sin(p@K[i]+h3[i]) for i in range(5)); a = np.abs(np.sin(p@A_(.10, .16, .07)+.9*w)); d = np.abs(np.sin(p@A_(-.21, .09, .13)+1.3*w+1)); return 1-.17*np.clip(1-a/.16, 0, 1)[:, None]*A_(.85, 1., 1.25)-.09*np.clip(1-d/.13, 0, 1)[:, None]*A_(.85, 1., 1.25)
    for i, (p, uv, t, c, n, f) in enumerate(b.q): c = c*veine(p) if t == "sc_marbre_l" else c; k = np.ones(4) if ex[i] or f & LUEUR else (.36+.64*np.clip(o[i]*1.06, 0, 1)**.9)*(.24+.76*ombre(n)); F.append((np.stack([-p[:, 0]/16+.5, p[:, 1]/16, -p[:, 2]/16+.5], 1), uv, t, np.clip(c*k[:, None], 0, 1), n*(-1, 1, -1), f))
    return F
FICHIER = os.path.dirname(os.path.abspath(__file__))+"/sculptures.npz"
def lire():
    if not os.path.exists(FICHIER): return {"_icones": {}}
    z = np.load(FICHIER); D = {"_icones": {k[3:]: z[k] for k in z if k[:3] == "ic_"}}
    for n in {k[2:] for k in z if k[:2] == "p_"}: tx = [str(t) for t in z["t_"+n]]; D[n] = [(p, uv, tx[t], c, nn, int(f)) for p, uv, t, c, nn, f in zip(z["p_"+n].astype(float), z["u_"+n].astype(float), z["i_"+n], z["c_"+n]/255., z["n_"+n].astype(float), z["f_"+n])]
    return D
def ranger(D):
    o = {"ic_"+n: a for n, a in D["_icones"].items()}
    for n, F in D.items():
        if n[0] == "_": continue
        tx = sorted({q[2] for q in F}); o["t_"+n] = np.array(tx); o["i_"+n] = np.array([tx.index(q[2]) for q in F], np.uint8); o["f_"+n] = np.array([q[5] for q in F], np.uint8); o["p_"+n] = np.array([q[0] for q in F], np.float32).round(4); o["u_"+n] = np.array([q[1] for q in F], np.float16); o["c_"+n] = np.array([np.round(q[3]*255) for q in F], np.uint8); o["n_"+n] = np.array([q[4] for q in F], np.float16)
    np.savez_compressed(FICHIER, **o)
if __name__ == "__main__":
    import sibylle   # ses matieres et celles du gardien servent aussi a la crypte
    D = lire()
    for n in sys.argv[1:] or S: D[n] = cuire(n); print(n, len(D[n]), "facettes")
    D = {n: D[n] for n in [*S, "_icones"] if n in D}; from voir import vue
    D["_icones"] = {n: vue(n, -33, 12, W=32, alpha=True, D=D) for n in S if n in D}; ranger(D)
