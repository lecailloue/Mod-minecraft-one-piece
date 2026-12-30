"""La Sibylle engloutie : une prophetesse noyee, qui flotte dans la crypte du sanctuaire. Un voile bleu nuit en lambeaux, bords a la grecque ; une robe de lin defaite ; un masque de marbre a moitie brise,
un oeil turquoise dans le noir ; une aureole de bronze rompue ou pousse le corail ; un monde fendu entre les mains.
Tout est taille dans le repere du corps entier (un seizieme de bloc, les pieds a y = 0, le devant vers z +) ; chaque os tourne autour de son articulation. client/SibylleRenderer l'anime.
Usage : python3 tools/vege/sibylle.py"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gardien as G_, sculptures as SC
from gardien import *
from sculptures import corail_
OS, PIVOT = {}, {}
def os_(nom, parent, x, y, z, fin=14.):
    def f(g):
        P = PIVOT.get(parent, (0, 0, 0)); PIVOT[nom] = (x, y, z); OS[nom] = (parent, (x-P[0], y-P[1], z-P[2]), g)
        def h(b): b.pose(None, (-x, -y, -z)); g(b)
        S["sibylle_"+nom] = dict(f=h, fr="", en="", fin=fin); return g
    return f
# ------------------------------------------------------------------ les matieres
VO, LI, AL, CH, MA, BR, BZ, CR, OB = "sc_voile", "sc_lin", "sc_algue", "sc_cheveu", "sc_masque", "sc_brise", "sc_bronze_v", "sc_corail_r", "sc_orbe"
dalles(VO, (64, 66, 100), (4, 7), (4, 8), (55, 57, 88), .13, 1.07, (84, 88, 124), 2); dalles(LI, (176, 168, 153), (4, 7), (4, 8), (156, 148, 133), .10, 1.05, (128, 134, 84), 3, ((130, 138, 86), .03))
matiere(AL, (112, 128, 52), .16, .10, .16, ((78, 96, 40), .30)); matiere(CH, (46, 46, 52), .12, .08, .22, ((30, 30, 36), .25)); dalles(MA, (206, 199, 189), (6, 10), (6, 11), (172, 164, 154), .07, 1.05, (150, 142, 134), 3); dalles(BR, (56, 57, 64), (4, 8), (4, 8), (24, 25, 30), .25, 1.35)
matiere("sc_laurier", (178, 148, 92), .08, .05, 0, ((150, 120, 70), .2)); matiere("sc_laurier_c", (208, 180, 120), .05, .04); matiere(CR, (178, 124, 116), .10, .08, .10, ((206, 160, 148), .22)); dalles(BZ, (142, 104, 74), (8, 12), (6, 11), (92, 66, 48), .08, 1.14, None, 0, ((84, 140, 128), .26)); BC = "sc_bronze_c"; matiere(BC, (172, 128, 88), .07, .05, 0, ((132, 94, 66), .2))
def _orbe():
    r = rg("orbe 3"); a = np.zeros((G, G, 3)); pts = r.random((9, 2))*G; y, x = np.mgrid[0:G, 0:G]; D = np.stack([np.hypot((x-p[0]+G/2) % G-G/2, (y-p[1]+G/2) % G-G/2) for p in pts], -1); i = D.argmin(-1); d = np.sort(D, -1); fente = (d[..., 1]-d[..., 0]) < 1.5
    a[:] = np.array((58, 86, 112))*(1+.22*(r.random(9)-.5))[i][..., None]; a *= 1+.10*(2*r.random((G, G, 1))-1); m = r.random((G, G)) < .05; a[m] = (168, 122, 78); m = r.random((G, G)) < .10; a[m] = (92, 130, 156); a[fente] = (20, 26, 36); image(OB, a, []); f = np.zeros((G, G, 3)); f[fente] = (70, 214, 204); f[np.roll(fente, 1, 0) & ~fente] = (14, 60, 58); image("sc_fentes", f, [])
_orbe()
f_ = np.zeros((G, G, 3)); f_[:] = np.array(TEX[VO][..., :3], float); image("sc_bande_v", f_, [(0, 1, [l*4 for l in CLE], (186, 144, 98)), (0, 0, ["#"*32], (150, 112, 76)), (0, 8, ["#"*32], (168, 126, 84)), (0, 9, ["#"*32], (120, 88, 62))])
# ------------------------------------------------------------------ les etoffes : des etages de pans etroits, qui s'evasent et finissent en lambeaux
def pt_(phi, y, r, zc=-1.5, k0=.80, k1=.96): f = np.radians(phi); c = np.cos(f); return A_(r*np.sin(f), y, zc+r*c*(k0 if c > 0 else k1))
def lame2(b, a, c, w0, w1, n, e, mat, k=1., dos=True, bas=False):
    """Un pan d'etoffe : la face, les deux tranches, et l'envers si on peut le voir."""
    a, c = np.array(a, float), np.array(c, float); d = unit(c-a); n = np.array(n, float); n = unit(n-d*(n@d)); w = np.cross(d, n); A = [a+w*s_*w0/2+n*z*e/2 for s_, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; C = [c+w*s_*w1/2+n*z*e/2 for s_, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; L = np.linalg.norm(c-a)/16; m = (a+c)/2; o = (abs(a@A_(7, 3, 5))*.037) % 1
    for i in range(4):
        if i == 2 and not dos: continue
        q = (i+1) % 4; f = [A[i], A[q], C[q], C[i]]; nn = np.cross(f[1]-f[0], f[3]-f[0]); u = np.linalg.norm(A[q]-A[i])/16; v0 = o*(1-min(1, L)); t = [(0, v0), (u, v0), (u, v0+min(1, L)), (0, v0+min(1, L))]; out = sum(f)/4-m; f, t = (f, t) if nn@out > 0 else (f[::-1], t[::-1]); b.face(f, mat, uv=t, c=k)
    if bas: f = C if np.cross(C[1]-C[0], C[3]-C[0])@d > 0 else C[::-1]; b.face(f, mat, c=k)
def etage(b, graine, phi0, phi1, n, y0, ourlet, r0, r1, mat=VO, frise=.85, seg=2, algue=.16, bruit=2.4, pli=.42, trou=.05, dents=(.6, 2.6), ventre=.0, e=1.0, pente=1.0):
    """Un etage d'etoffe entre deux angles : il part de y0 au rayon r0, et finit au rayon r1. L'ourlet se compose de quelques pans coupes en biais, chacun borde de la meme frise."""
    r = rg(f"etage {graine}"); P = np.linspace(phi0, phi1, n); da = P[1]-P[0]; fin = lambda q: q if callable(q) else (lambda _: q); R0, R1 = fin(r0), fin(r1); H_ = np.zeros(n); B_ = np.zeros(n, bool); Q_ = np.zeros(n); i = 0
    while i < n:   # les biais : de trois a six pans, une pente, parfois sans frise et plus dechire
        g = min(int(r.integers(3, 7)), n-i); g = n-i if n-i-g < 2 else g; m = ourlet(P[i]+(g-1)*da/2)+r.uniform(-bruit, bruit); t = pente*r.choice((-1, 1))*r.uniform(.35, 1.25); f = r.random() < frise
        for k in range(g): H_[i+k] = m+(k-(g-1)/2)*t+r.uniform(-.25, .25); B_[i+k] = f; Q_[i+k] = r.uniform(-.1, .1)+(.35 if len(P) and (i//3) % 2 else 0)
        i += g
    for i, p in enumerate(P):
        h = H_[i]; Y = np.linspace(y0, h, seg+1); s = pli*(1 if i % 2 else -.7)+Q_[i]; ray = lambda q, y: R0(q)+(R1(q)-R0(q))*(t := np.clip((y0-y)/max(1, y0-h), 0, 1.3))**1.1+ventre*np.sin(np.pi*min(1, t)); pos = lambda q, y: pt_(q, y, ray(q, y)); nor = lambda q, y: (lambda u: u if u@(pos(q, y)-A_(0, y, -1.5)) > 0 else -u)(unit(np.cross(pos(q+2, y)-pos(q-2, y), pos(q, y+1)-pos(q, y-1)))); lar = lambda y: np.linalg.norm(pos(p+da/2, y)-pos(p-da/2, y))*1.12; k = r.uniform(.92, 1.05)*(1.0 if i % 2 else .93); bord = i < 2 or i > n-3
        for z, (a, c) in enumerate(zip(Y[:-1], Y[1:])): lame2(b, pos(p, a)+nor(p, a)*s, pos(p, c)+nor(p, c)*s, lar(a), lar(c), nor(p, (a+c)/2), e, mat, k, bord or z == seg-1)
        n1 = nor(p, h); w = unit(pos(p+2, h)-pos(p-2, h)); o = pos(p, h)+n1*s; d = unit(pos(p, h)-pos(p, h+3)); l = lar(h); q = o+n1*(e/2+.08); g = (H_[min(i+1, n-1)]-H_[max(i-1, 0)])/2 if 0 < i < n-1 and abs(H_[min(i+1, n-1)]-H_[max(i-1, 0)]) < 3 else 0; v = A_(0, g/2, 0)
        if B_[i]: b.face([q-w*l/2-v, q+w*l/2+v, q+w*l/2+v-d*3.0, q-w*l/2-v-d*3.0], "sc_bande_v", uv=[((i % 2)*.125, .31), ((i % 2)*.125+.375, .31), ((i % 2)*.125+.375, 0), ((i % 2)*.125, 0)], c=k*1.02)
        for sg in (-1, 1):
            L = r.uniform(*dents)*(1 if B_[i] else 1.9)*(.4 if r.random() < .35 else 1); g = o+w*sg*l/4-d*.2; d2 = unit(d*.35+A_(0, -1, 0)); lame2(b, g, g+d2*L, l*.47, l*.42, n1, e*.95, mat, k*.97, True, True)
            if L > dents[1]*.7: lame2(b, g+d2*(L-.1)+w*.3, g+d2*(L+dents[1]*.45)+w*.3, l*.24, l*.18, n1, e*.85, mat, k*.94, True, True)
        if r.random() < trou and seg > 1: y = Y[1]+r.uniform(-2, 2); u = pos(p, y)+nor(p, y)*(s+e/2+.06); v = unit(pos(p, y+1)-pos(p, y-1)); [b.face([u+w*x0+v*z0, u+w*x1+v*z0, u+w*x1+v*z1, u+w*x0+v*z1], "sc_ebene") for x0, x1, z0, z1 in ((-1.3, 1.0, -2.0, .7), (-.4, 1.7, -.6, 1.8))]
        if r.random() < algue: L = r.uniform(5, 12); d2 = unit(d*.3+A_(0, -1, 0)); g = o+w*r.uniform(-1, 1)+n1*.5-d*r.uniform(1, 6); lame2(b, g, g+d2*L*.6+A_(0, -.5, 0), 1.4, 1.1, n1, .7, AL, r.uniform(.85, 1.15)); lame2(b, g+d2*L*.6+A_(.4, -.5, 0), g+d2*L*.6+A_(.4, -.5-L*.45, 0), .8, .5, n1, .6, AL, r.uniform(.8, 1.1), True, True)
ond = lambda a, f, p: (lambda phi: a*np.sin(np.radians(phi*f+p)))
# ------------------------------------------------------------------ le corps : le buste croise de lin, la ceinture, le premier voile des epaules
@os_("corps", None, 0, 60, 0)
def corps(b):
    b.nappe([anneau(y, 0, -1.0, a, c, 14, 2.4) for y, a, c in ((48, 7.6, 5.4), (56, 6.6, 4.8), (62, 7.6, 5.4), (68, 8.4, 5.4), (70.4, 6.6, 4.6), (71.6, 4.4, 3.6))], LI, haut=LI); b.nappe([anneau(y, 0, -.4, a, a, 8, 2.2, t0=np.pi/8) for y, a in ((70.5, 2.3), (73, 1.75), (78, 1.9))], MA)
    for i in range(6):   # le lin croise sur la poitrine
        for sg in (1, -1): y = 60.5+2.0*i; b.latte((sg*6.6, y+3.6, 2.6), (-sg*(5.4-.6*i), y-2.4+.4*i, 4.9-.12*i+.18*(sg > 0)), 2.3, .8, (0, .1, 1), LI, .2, c=.94+.05*((i+(sg > 0)) % 3))
    b.nappe([anneau(y, 0, -1.0, a, a*.80, 16, 2.4) for y, a in ((55.6, 7.4), (55.8, 8.1), (58.2, 8.1), (58.4, 7.4))], BZ, bas=BZ, haut=BZ); [b.boite((x-1.0, 55.9, 4.7-abs(x)*.16), (x+1.0, 58.1, 5.7-abs(x)*.16), BZ, rot(ay=x*4), None, .3, BC) for x in (-6.6, -3.9, 3.9, 6.6)]
    b.boite((-2.2, 54.6, 5.0), (2.2, 59.2, 7.0), BZ, bis=.5, arete=BC); b.boite((-1.0, 56.0, 6.6), (1.0, 57.8, 7.7), "sc_osseux", rot(az=45), None, .4)
    # la coquille de bronze : cinq cotes en eventail
    for i in range(7): a = np.radians(-69+23*i); d = A_(np.sin(a), -np.cos(a), .16); w = A_(np.cos(a), np.sin(a), 0); o = A_(0, 55.4, 6.2); b.nappe([[o+d*q-w*l, o+d*q+A_(0, 0, h), o+d*q+w*l, o+d*q-A_(0, 0, .8)] for q, l, h in ((.3, .15, .3), (3.2, .66, .8), (6.0, 1.24, 1.1), (6.8, .9, .8))], BZ, bas=BC, haut=BC, c=np.full((4, 4), 1.06 if i % 2 else .92)); b.latte(o+d*6.1-w*1.15+A_(0, 0, .5), o+d*6.1+w*1.15+A_(0, 0, .5), .8, .9, (0, 0, 1), BC, .15)
    etage(b, "T2", 47, 313, 25, 76.5, lambda p: 60-2.5*np.cos(np.radians(p)), 8.0, lambda p: 17.4+.8*np.sin(np.radians(p*2+30)))
# ------------------------------------------------------------------ les etages de la robe, l'un sous l'autre
@os_("jupe_1", "corps", 0, 60, -1)
def jupe_1(b):
    etage(b, "T3", 48, 316, 25, 65, lambda p: 47, 13.4, 20.2); etage(b, "C1", -62, 62, 15, 55.6, lambda p: 41, 7.0, 11.4, LI, 0, algue=.34, trou=.10, dents=(1.2, 3.6), bruit=3.6)
    # la bande bleue qui pend de la ceinture, ses plaques de bronze
    P = [(1.6, 54.5, 5.6), (2.2, 46, 8.6), (3.0, 38, 11.2), (3.6, 30, 13.2), (4.0, 23, 13.6)]; [lame2(b, u, v, 4.4, 4.4, (0, .25, 1), .9, VO, .98) for u, v in zip(P[:-1], P[1:])]; [lame2(b, A_(4.0+x, 23.2, 13.6), A_(4.0+x, 23.2-L, 13.6), 1.4, 1.1, (0, 0, 1), .8, VO, .95) for x, L in ((-1.4, 4), (0, 6.5), (1.4, 3))]
    for t, k in ((.07, 1.), (.20, .8), (.33, 1.2), (.50, .8), (.64, 1.25), (.80, .8), (.93, 1.1)): q = t*4; i = min(3, int(q)); o = A_(*P[i])+(A_(*P[i+1])-P[i])*(q-i)+A_(0, .1, .9); b.boite(o-A_(1.25*k, 1.7*k, .5), o+A_(1.25*k, 1.7*k, .5), BC, rot(ax=-14), None, .35); b.boite(o-A_(.6*k, .8*k, .2)+A_(0, 0, .5), o+A_(.6*k, .8*k, .2)+A_(0, 0, .5), "sc_ebene", rot(ax=-14))
    [b.boite((x-1.05, y-1.05, z-.7), (x+1.05, y+1.05, z+.7), "sc_osseux", rot(az=22), None, .5) for x, y, z in ((-6.0, 51.4, 7.4), (-7.8, 50.2, 7.0), (6.4, 33.0, 13.0), (7.8, 34.6, 12.8))]
@os_("jupe_2", "jupe_1", 0, 48, -1)
def jupe_2(b):
    etage(b, "T4", 58, 204, 14, 53, lambda p: 36, 14.4, 20.8); etage(b, "T4 b", 262, 304, 5, 53, lambda p: 36.5, 14.4, 20.6); etage(b, "C2", -72, 72, 17, 47, lambda p: 29.5, 9.4, 13.8, LI, 0, algue=.34, trou=.10, dents=(1.4, 4), bruit=3.6); etage(b, "C2 b", 198, 268, 8, 54, lambda p: 38, 13.6, 20.0, LI, 0, algue=.2, dents=(1.2, 3.4)); etage(b, "C2 d", 130, 270, 14, 44, lambda p: 28, 13.6, 18.2, LI, 0, algue=.2, dents=(1.2, 3.6), bruit=3)
def vague_(b, phi, y, r, sens=1):
    """La volute de mer cousue de lin sur le bas de la robe."""
    D = ["........####..", ".......##..##.", "......##....##", ".....##.....##", "....###....##.", "...###........", ".####.........", "###..........."]; o = pt_(phi, y, r); n = unit(o-A_(0, y, -1.5)); w = unit(np.cross(A_(0, 1, 0), n)); w = w*sens; b.motif(D, o-w*7*.95+A_(0, 4, 0)+n*.6, w if sens > 0 else w, (0, 1, 0), .95, .7, "sc_osseux", cote=LI)
@os_("jupe_3", "jupe_2", 0, 36, -1)
def jupe_3(b):
    etage(b, "T5", 50, 150, 10, 42, lambda p: 23.5, 14.2, 18.6); etage(b, "T5 b", 240, 312, 8, 42, lambda p: 23, 14.2, 18.4); etage(b, "B1", -44, 44, 11, 34, lambda p: 18.6+p*.07, 11.4, 13.2, VO, 1., bruit=0, trou=0, algue=.2, pli=.22, pente=0); etage(b, "B1 b", 140, 232, 11, 36, lambda p: 18, 12.4, 14.6, VO, 1., bruit=0, trou=0, algue=.25, pli=.22, pente=0); etage(b, "C3", 40, 320, 24, 33, lambda p: 16.5, 11.4, 12.8, LI, 0, algue=.3, dents=(1.4, 4), bruit=3); vague_(b, -8, 25, 15.0); vague_(b, 188, 25, 15.2)
@os_("traine", "jupe_3", 0, 22, -1)
def traine(b):
    etage(b, "C4", 0, 340, 18, 25, lambda p: 9.5, 9.4, 6.6, LI, 0, algue=.45, dents=(2, 5), bruit=3.4); etage(b, "C5", 10, 330, 9, 16, lambda p: 4.5, 5.0, 2.2, LI, 0, algue=.6, dents=(1.4, 4), bruit=2.5)
    r = rg("algues")
    for i in range(16): a = r.uniform(0, 360); q = r.uniform(1.5, 7.5); y = 15-q*.2; o = pt_(a, y, q); L = r.uniform(7, 14); lame2(b, o, o+A_(-.06*o[0], -L*.6, -.06*o[2]), 1.7, 1.3, o-A_(0, y, -1.5), .8, AL, r.uniform(.85, 1.15)); lame2(b, o+A_(-.06*o[0]+.3, -L*.6+.1, -.06*o[2]), o+A_(-.1*o[0]+.3, -L, -.1*o[2]), 1.0, .6, o-A_(0, y, -1.5), .7, AL, r.uniform(.85, 1.1))
# ------------------------------------------------------------------ la tete : le masque, la moitie brisee, les cheveux, le voile, les lauriers
@os_("tete", "corps", 0, 74, -.5)
def tete_(b):
    # le masque : un relief continu, taille en facettes ; en haut a gauche de l'image il manque, on voit le noir dessous
    # le masque, mesure sur le dessin : le front tient la moitie du visage, l'arcade fait une marche, le nez est droit ; des plans, pas des rondeurs
    r = rg("masque"); X = (-3.3, -2.55, -1.7, -.78, -.36, .36, .78, 1.7, 2.55, 3.3); Y = (87.2, 85.6, 84.1, 82.6, 81.3, 80.85, 80.75, 80.3, 79.7, 78.8, 78.2, 77.85, 77.4, 77.05, 76.85, 76.4, 75.9, 75.3); ZF = (4.9, 5.6, 5.9, 6.05, 6.15, 6.2, 5.35, 5.3, 5.45, 5.7, 5.75, 5.7, 5.6, 5.72, 5.58, 5.75, 5.6, 5.1)
    larg = lambda y: np.interp(y, (75.3, 75.9, 76.4, 77.05, 77.85, 78.8, 80.3, 84, 87.2), (.38, .58, .70, .80, .89, .96, 1.0, 1.0, .97)); nez = lambda y: np.interp(y, (77.85, 78.2, 78.8, 79.7, 80.75, 80.85, 81.3), (.1, 1.75, 1.75, 1.42, 1.1, .3, 0))
    def rel(x, y):   # x : sans l'effilement du menton
        a = abs(x); z = np.interp(y, Y[::-1], ZF[::-1])-max(0, a-1.7)*.9-max(0, a-2.55)*.9; z += nez(y)*(1 if a <= .37 else np.interp(y, (77.8, 78.8, 80.8), (.55, .42, .25)) if a <= .79 else 0); z += np.interp(a, (0, .78, 1.3), (1, .8, 0))*np.interp(y, (76.4, 76.41, 76.85, 77.05, 77.4), (.28, .28, -.02, .32, 0) if y >= 76.4 else (0, 0, 0, 0, 0)); return A_(x*larg(y), y, z)
    LIM = [(84.1, 1.7), (81.3, .78), (79.7, .36), (77.85, .78), (77.4, 1.7), (77.05, 2.55), (0, 9)]; casse = lambda i, j: X[j] >= next(l for y, l in LIM if Y[i+1] >= y-.01)-.01; I, Jn = len(Y)-1, len(X)-1; P = [[rel(x, y) for x in X] for y in Y]
    for i in range(I):
        for j in range(Jn):
            if casse(i, j): continue
            q = [P[i+1][j], P[i+1][j+1], P[i][j+1], P[i][j]]; b.face(q, MA, c=1+.09*(r.random()-.5))
            for di, dj, u, v in ((0, 1, q[1], q[2]), (0, -1, q[3], q[0]), (-1, 0, q[2], q[3]), (1, 0, q[0], q[1])):   # la tranche du marbre
                a, c = i+di, j+dj
                if not (0 <= a < I and 0 <= c < Jn) or casse(a, c): w = A_(0, 0, -1.3 if 0 <= a < I and 0 <= c < Jn else -4.2); b.face([u, u+w, v+w, v], MA, c=.84)
    for x, y, w, h in ((1.95, 84.5, .25, .4), (2.0, 85.6, .3, .45), (1.0, 83.7, .22, .4), (1.05, 82.5, .27, .3), (.52, 81.0, .16, .3), (.95, 78.4, .17, .3), (1.1, 77.75, .32, .2), (1.95, 77.45, .25, .2)): z = rel(min(x, 1.7), y)[2]-(.0 if x < 1.7 else .2); b.boite((x-w, y-h, z-1.1), (x+w, y+h, z), MA)
    # le noir derriere le masque : des eclats de pierre brulee, du creux de l'oeil jusqu'a la joue
    b.boite((-2.9, 75.9, -4.6), (3.2, 87.0, 2.6), BR, bis=.5)
    for i in range(9):
        for j in range(18): x, y = .35+.36*i+r.uniform(-.08, .08), 76.9+.58*j+r.uniform(-.1, .1); z = 4.35-.12*x*x+r.choice((-.5, -.2, 0, .25, .5)); k = r.uniform(.22, .36); (np.hypot((x-1.72)/1.0, (y-80.5)/.62) > 1.15) and b.boite((x-k, y-.32, z-1.6), (x+k, y+.32, z), BR, c=r.uniform(.8, 1.9))
    trait = lambda L, e=.24, h=.05: [b.latte(rel(*u)+(0, 0, h), rel(*v)+(0, 0, h), e, .16, (0, 0, 1), "sc_ebene") for u, v in zip(L[:-1], L[1:])]
    trait([(-3.1, 80.32), (-2.5, 80.28), (-1.7, 80.28), (-.8, 80.36)], .26, .10); trait([(-.82, 76.86), (.82, 76.86)], .17, .09); b.boite((-.42, 77.78, 5.9), (.42, 77.96, 7.0), "sc_ebene")
    trait([(-1.15, 87.0), (-1.2, 86.3), (-.95, 86.1), (-1.0, 85.4), (-.7, 85.1), (-.75, 84.6), (-.35, 84.3), (-.3, 83.9)], .19); trait([(-.3, 83.9), (.1, 83.85), (.2, 83.6), (.55, 83.5), (.7, 83.2)], .17); trait([(-.3, 83.9), (-.55, 83.5), (-.5, 83.1), (-.7, 82.8), (-.5, 82.3), (-.6, 81.7), (-.5, 81.4), (-.6, 81.0)], .15); trait([(-.7, 82.8), (-1.1, 82.75), (-1.2, 82.5), (-1.6, 82.45), (-1.7, 82.25), (-2.1, 82.25)], .10); trait([(-.7, 85.1), (-.35, 85.3), (-.3, 85.7), (0, 85.9)], .09); trait([(-2.7, 79.2), (-2.4, 78.7), (-2.5, 78.2)], .09)
    b.boite((-5.2, 64, -4.4), (5.2, 84, -1.6), CH, bis=1.)
    # les cheveux : de longues meches noires qui sortent du voile, jusqu'a la taille
    for sg in (-1, 1):
        for i in range(11): x = 3.0+.30*i; L = r.uniform(17, 28)-(i < 2)*4; z = 3.6-.30*i+r.uniform(-.2, .3); P_ = courbe([(sg*(x+.1), 85.5-.3*i, z-.8), (sg*(x+.5), 80, z), (sg*(x+.3+r.uniform(-.4, .4)), 73.5, z+1.6), (sg*(x+.6+r.uniform(-.9, .9)), 86-L, z+1.6)], np.linspace(0, 1, 7)); [lame2(b, u, v, w0, w1, (sg*.35, 0, 1), .75, CH, r.uniform(.8, 1.35)) for u, v, w0, w1 in zip(P_[:-1], P_[1:], (.9, 1.0, 1.0, .9, .8, .6), (1.0, 1.0, .9, .8, .6, .35))]
    # le voile : la calotte en facettes, puis l'etoffe qui tombe sur les epaules
    N = 14
    for i in range(N):
        a = 2*np.pi*(i+.5)/N; d = A_(np.sin(a), 0, np.cos(a)); k = r.uniform(.92, 1.08); O = A_(0, 0, -.9)
        for q0, y0, q1, y1, w0, w1 in ((.4, 90.7, 3.2, 90.2, .7, 1.7), (3.0, 90.3, 5.2, 89.0, 1.7, 2.5), (5.1, 89.1, 6.1, 87.0 if np.cos(a) > .55 else 84.6, 2.5, 2.9)): lame2(b, O+d*q0+A_(0, y0, 0), O+d*q1+A_(0, y1, 0), w0, w1, d+A_(0, 2.2-q0*.3, 0), 1.2, VO, k)
    etage(b, "T1", 58, 306, 24, 87.4, lambda p: 71+3.0*np.cos(np.radians(p)), 6.2, lambda p: 12.8+1.4*np.sin(np.radians(p))**2, frise=.95, bruit=2.2)
    # les pans qui encadrent le visage : courts a sa droite, ou l'ourlet descend en biais, longs a sa gauche
    for sg, F in ((-1, ((3.95, 81.0, 4.7), (4.75, 79.2, 5.7), (5.6, 77.0, 6.9), (6.4, 74.2, 8.2))), (1, ((4.1, 75.6, 5.5), (4.8, 73.4, 6.5), (5.6, 72.0, 7.7), (6.4, 71.4, 8.8)))):
        for i, (x0, h, x1) in enumerate(F):
            A, C = A_(sg*x0*.92, 87.8-.35*i, 4.3-.55*i), A_(sg*x1, h, 5.3-.35*i+(87-h)*.10); m = (A+C)/2+A_(sg*.3, 0, .5); n = unit(A_(sg*(.35+.12*i), .05, 1)); s_ = .3*(i % 2); k = .95+.05*(i % 2); [lame2(b, u+n*s_, v+n*s_, w0, w1, n, 1.0, VO, k) for u, v, w0, w1 in ((A, m, 1.35, 1.75), (m, C, 1.75, 2.1))]; d = unit(C-m); w = unit(np.cross(d, n)); w = w if w[0] > 0 else -w; q = C+n*(s_+.58); t = .30*sg*(1 if sg < 0 else .8); v = A_(0, t, 0); b.face([q-w*1.1-v, q+w*1.1+v, q+w*1.1+v-d*2.7, q-w*1.1-v-d*2.7], "sc_bande_v", uv=[(.09*(i % 4), .31), (.09*(i % 4)+.18, .31), (.09*(i % 4)+.18, 0), (.09*(i % 4), 0)])
            for x, L in ((-.5, r.uniform(.4, 2.2)), (.5, r.uniform(.4, 2.6))): lame2(b, C+w*x+n*s_, C+w*x+n*s_+A_(0, -L, 0), 1.0, .85, n, .9, VO, k*.97, True, True)
    # les lauriers : noues derriere, bas sur les cotes, ils se rejoignent haut sur le front, de part et d'autre d'une plaque d'or
    for sg in (1, -1):
        Q_ = lambda t: (lambda c, q: A_(sg*7.1*q, 83.7+(4.5*c**1.15 if c > 0 else 1.5*c), -.9+(6.8 if c > 0 else 8.6)*c))(np.cos(np.radians(176-163*t)), np.sin(np.radians(176-163*t))); P_ = [Q_(t) for t in np.linspace(0, 1, 11)]; [b.latte(u, v, .5, .5, (u+v)/2*(1, 0, 1), "sc_laurier", .12) for u, v in zip(P_[:-1], P_[1:])]
        for i, t in enumerate(np.linspace(.03, .95, 13)): o = Q_(t); dv = unit(Q_(t+.02)-Q_(t-.02)); de = unit((o+A_(0, 0, .9))*(1, 0, 1)); up = unit(np.cross(de, dv)); up = up if up[1] > 0 else -up; L = r.uniform(2.4, 3.1); laurier_(b, o+de*.3, dv*.85+up*.55+de*.16, de, L, .62, "sc_laurier", r.uniform(.95, 1.08), False, "sc_laurier_c"); laurier_(b, o+de*.35, dv*.85-up*.52+de*.18, de, L*.95, .60, "sc_laurier", r.uniform(.88, 1.02), False, "sc_laurier_c")
    b.boite((-1.5, 87.7, 4.6), (1.5, 88.7, 6.1), "sc_laurier", rot(ax=-24), None, .2, "sc_laurier_c")
    [lame2(b, A_(x, y, z), A_(x*1.04, y-L, z+.2), .9, .5, (x, 0, z), .6, AL, .95, True, True) for x, y, z, L in ((-7.4, 83.4, .8, 6), (-7.0, 83.8, 1.8, 4), (1.6, 82, -9.4, 9), (-.4, 82, -9.5, 12), (3.0, 82.2, -9.2, 6))]
@os_("oeil", "tete", 0, 74, -.5)
def oeil(b):
    b.boite((1.15, 80.3, 2.6), (2.25, 80.72, 4.1), "sc_fil"); b.boite((1.5, 80.38, 3.9), (1.9, 80.64, 4.16), "sc_perle")
    for q in b.q: q[5] |= LUEUR
@os_("oeil_2", "tete", 0, 74, -.5)
def oeil_2(b):
    """L'autre oeil, qui s'ouvre quand elle entre en fureur."""
    b.boite((-2.6, 80.05, 4.2), (-.95, 80.55, 5.62), "sc_fil", rot(ay=-8))
    for q in b.q: q[5] |= LUEUR
# ------------------------------------------------------------------ l'aureole de bronze, rompue ; le corail ; les pendeloques
def arc_(b, a0, a1, R_, l, e, mat=BZ, z=-9.):
    n = max(2, int(abs(a1-a0)/11)); A = np.radians(np.linspace(a0, a1, n+1)); c = A_(-1.0, 83, 0); q = lambda a, k=R_: c+A_(k*np.cos(a), k*np.sin(a), z)
    for i in range(n): m = (A[i]+A[i+1])/2; d = q(A[i+1])-q(A[i]); b.latte(q(A[i])-d*.02, q(A[i+1])+d*.02, l, e, (0, 0, 1), mat, .25, c=.94+.12*(i % 2))
def barre_(b, a, r0, r1, l=1.35, bout=True, z=-9.):
    c = A_(-1.0, 83, 0); d = A_(np.cos(np.radians(a)), np.sin(np.radians(a)), 0); p = c+d*r0+A_(0, 0, z); q = c+d*r1+A_(0, 0, z); b.latte(p, q, l, 1.7, (0, 0, 1), BZ, .25)
    if bout: b.boite(q-A_(1.35, 1.35, 1.2), q+A_(1.35, 1.35, 1.2), BZ, rot(az=a), None, .35, BC)
    m = c+d*16.6+A_(0, 0, z); b.boite(m-A_(1.25, 1.25, 1.2), m+A_(1.25, 1.25, 1.2), BZ, rot(az=a), None, .3, BC); b.boite(m-A_(.7, .7, 0)+A_(0, 0, 1.2), m+A_(.7, .7, .7)+A_(0, 0, 1.0), "sc_patine", rot(az=a)); return q
@os_("aureole", "corps", 0, 82, -8)
def aureole(b):
    arc_(b, 84, 222, 16.6, 1.9, 1.5); arc_(b, 226, 236, 16.6, 1.7, 1.4); arc_(b, 52, 14, 16.6, 1.8, 1.5); arc_(b, 8, -38, 16.6, 1.8, 1.5); arc_(b, 88, 136, 11.6, 1.4, 1.3)
    for a, r0, r1, bout in ((90, 9.4, 23.0, True), (180, 11.5, 23.4, True), (135, 11.0, 18.0, False), (214, 12.0, 18.6, True), (30, 11.0, 20.0, True), (-8, 11.6, 20.6, True), (-34, 12.4, 18.2, False), (112, 11.0, 16.0, False)): barre_(b, a, r0, r1, bout=bout)
    b.latte((-5.4, 101.4, -9), (4.6, 101.4, -9), 1.6, 1.5, (0, 0, 1), BZ, .25); b.latte((-1, 94.6, -9), (3.2, 94.6, -9), 1.4, 1.4, (0, 0, 1), BZ, .25)
    # le corail : chaque pied est pris dans le bronze, sur l'anneau ou sur la barre de gauche ; les polypes et les algues aussi
    pc = lambda a, R_: A_(-1.0+R_*np.cos(np.radians(a)), 83+R_*np.sin(np.radians(a)), -8.7)
    for i, (o, d, L) in enumerate(((A_(-20.6, 83.4, -8.8), (-.35, 1, .2), 2.9), (A_(-23.0, 83.6, -8.8), (-.7, .8, .15), 2.0), (pc(152, 16.8), (-1, .55, .2), 3.4), (pc(139, 16.8), (-.75, .85, .2), 3.8), (pc(126, 16.8), (-.35, 1, .25), 2.7))): b.boite(o-1.05, o+1.05, CR, rot(az=25), None, .35); corail_(b, o, d, L, .9, 2, CR, 60+i)
    [b.boite(pc(a, 16.9)-.95, pc(a, 16.9)+A_(.95, .95, 1.3), "sc_osseux", rot(az=30, ay=20), None, .45) for a in (163, 116, 206, 24)]
    r = rg("algues 2"); [lame2(b, pc(a, R_)-A_(0, .3, -.6), pc(a, R_)+A_(r.uniform(-.3, .3), -L, .7), 1.0, .5, (0, 0, 1), .6, AL, r.uniform(.85, 1.15), True, True) for a, R_, L in ((180, 21.5, 5), (180, 17.6, 4.4), (152, 16.6, 6), (100, 16.6, 5), (122, 11.6, 5), (196, 16.6, 4), (30, 18, 6), (22, 16.6, 4), (-8, 18.6, 4), (90, 11, 4), (132, 11.6, 5), (-20, 16.6, 4))]
def pendeloque_(b, x, y, L, z=-9.):
    b.boite((x-.35, y-L, z-.35), (x+.35, y, z+.35), BZ); [b.boite((x-w, y-t*L-h, z-w*.9), (x+w, y-t*L, z+w*.9), BZ, None, None, .3, BC) for t, w, h in ((.20, .8, 1.6), (.52, 1.25, 4.4), (.92, .7, 1.4))]; b.boite((x-.5, y-.52*L-3.2, z+.9), (x+.5, y-.52*L-1.2, z+1.35), "sc_patine"); lame2(b, A_(x+.5, y-.7*L, z+.8), A_(x+.6, y-.7*L-4.6, z+.8), .9, .5, (0, 0, 1), .6, AL)
@os_("pend_d", "aureole", -21, 81, -9)
def pend_d(b): pendeloque_(b, -22.2, 81.8, 10.5); pendeloque_(b, -18.8, 81.8, 13.5)
@os_("pend_g", "aureole", 18, 79, -9)
def pend_g(b): pendeloque_(b, 18.4, 79.8, 12.5)
# ------------------------------------------------------------------ les bras, qui portent ensemble le monde fendu
@os_("porte", "corps", 0, 70, 0)
def porte(b): b.boite((-.2, 69.8, -2.2), (.2, 70.2, -1.8), LI)
CO_ = A_(0, 64.6, 11.4); RO_ = 4.5
def boule_(b, R_, mat, k=1.):
    N, M = 14, 9; f = np.linspace(.06, np.pi-.06, M)[::-1]
    for i in range(M-1):
        for j in range(N):
            a = [2*np.pi*(j+q)/N for q in (0, 1)]; p = [CO_+R_*A_(np.sin(x)*np.sin(y), np.cos(x), np.sin(x)*np.cos(y)) for x, y in ((f[i], a[0]), (f[i], a[1]), (f[i+1], a[1]), (f[i+1], a[0]))]; w = [((j+q)/7 % 1.0001, t/(M-1)) for q, t in ((0, i), (1, i), (1, i+1), (0, i+1))]; w = [(u if u > 1e-6 or q in (0, 3) else 1., v) for q, (u, v) in enumerate(w)]; b.face(p, mat, uv=w, c=k)
@os_("orbe", "porte", 0, 64.6, 11.4, fin=20.)
def orbe(b): boule_(b, RO_, OB)
@os_("fentes", "orbe", 0, 64.6, 11.4, fin=20.)
def fentes(b):
    """Les fentes du monde, quand la mer s'y reveille : de la pure lumiere."""
    boule_(b, RO_+.12, "sc_fentes")
    for q in b.q: q[5] |= LUEUR | HALO
def bras_(b, sg): P = [(sg*7.4, 70.5, -1.4), (sg*10.0, 66, .2), (sg*11.6, 61.2, 2.2)]; b.tube(P, (3.0, 2.8, 2.4), LI, 7, haut=LI, bas=LI)
@os_("bras_d", "porte", -7.6, 70, -1)
def bras_d(b): bras_(b, -1)
@os_("bras_g", "porte", 7.6, 70, -1)
def bras_g(b): bras_(b, 1)
def avant_(b, sg):
    b.tube([(sg*11.6, 60.8, 2.0), (sg*9.6, 61.4, 5.4), (sg*7.6, 62.2, 8.0)], (2.6, 2.5, 2.2), LI, 7, haut=LI, bas=LI); b.tube([(sg*8.2, 62.0, 7.4), (sg*6.2, 62.8, 9.6)], (1.5, 1.25), MA, 7, haut=MA, bas=MA); b.latte((sg*7.6, 63.2, 8.8), (sg*6.7, 63.4, 9.7), .25, .3, (0, .5, 1), "sc_ebene")
    # la main : la paume contre le monde, quatre longs doigts dessous et devant, le pouce dessus
    M = lambda a, h, q: CO_+(RO_+q)*A_(sg*np.cos(np.radians(h))*np.cos(np.radians(a)), np.sin(np.radians(h)), np.cos(np.radians(h))*np.sin(np.radians(a))); d = lambda p: p-CO_
    b.latte(M(-16, -24, .8), M(22, -25, .8), 5.0, 1.5, d(M(5, -30, 1)), MA, .45)
    for i, h in enumerate((-3, -18, -33, -48)):
        for a0, a1, w, k in ((18, 42, 1.28, 1.), (41, 60, 1.18, .97), (59, 74-3*i, 1.0, 1.02)): b.latte(M(a0, h-2, .72), M(a1, h-(a1-22)*.10, .66), w, .95, d(M((a0+a1)/2, h, 1)), MA, .22, c=k)
    b.latte(M(0, -8, .8), M(8, 12, .75), 1.2, 1.0, d(M(4, 2, 1)), MA, .25); b.latte(M(8, 11, .75), M(20, 28, .7), 1.15, .95, d(M(14, 20, 1)), MA, .22)
@os_("avant_d", "bras_d", -11.6, 61.2, 2.2)
def avant_d(b): avant_(b, -1)
@os_("avant_g", "bras_g", 11.6, 61.2, 2.2)
def avant_g(b): avant_(b, 1)
def manche_(b, sg):
    """La manche defaite : des pans de lin qui pendent de l'avant-bras."""
    r = rg(f"manche {sg}"); O, E = A_(sg*11.0, 61.6, 2.4), A_(sg*6.6, 62.6, 9.0); n = unit(A_(sg*.75, 0, .66))
    for c in (0, 1):
        for i in range(6):
            t = (i+.5)/6; o = O+(E-O)*t+n*(1.9-3.4*c); L = (19-8.5*abs(t-.35))*(1 if c == 0 else .82)+r.uniform(-2, 2); s = .35*(1 if i % 2 else -1); q = o+A_(sg*1.6*(1-t), -L*.5, 0)+n*(s+.5); f = o+A_(sg*2.4*(1-t), -L, 0)+n*s; k = r.uniform(.9, 1.06); lame2(b, o+n*s, q, 1.9, 2.2, n, .95, LI, k); lame2(b, q, f, 2.2, 1.9, n, .95, LI, k*.98); [lame2(b, f+A_(x, .1, 0), f+A_(x, -M_, 0), .85, .7, n, .85, LI, k*.95) for x, M_ in ((-.5, r.uniform(1, 5)), (.5, r.uniform(.4, 3)))]
            r.random() < .3 and lame2(b, q+n*.7, q+n*.7+A_(0, -r.uniform(6, 11), 0), 1.2, .7, n, .6, AL, r.uniform(.85, 1.15))
@os_("manche_d", "avant_d", -10, 62, 4)
def manche_d(b): manche_(b, -1)
@os_("manche_g", "avant_g", 10, 62, 4)
def manche_g(b): manche_(b, 1)
PEND = ("pend_d", "pend_g", "manche_d", "manche_g")   # ce qui pend tout droit, quoi que fasse le reste
# ------------------------------------------------------------------ les poses (degres : x, y, z)
POSES = {"flotte": dict(tete=(6, 0, 0)),
    "offre": dict(corps=(-8, 0, 0), tete=(2, 0, 0), porte=(-40, 0, 0), jupe_1=(6, 0, 0), jupe_2=(6, 0, 0), jupe_3=(6, 0, 0)), "lance": dict(corps=(12, 0, 0), tete=(-8, 0, 0), porte=(-20, 0, 0), avant_d=(-10, 0, 0), avant_g=(-10, 0, 0), jupe_1=(8, 0, 0), jupe_2=(8, 0, 0), jupe_3=(10, 0, 0)),
    "leve": dict(corps=(-14, 0, 0), tete=(-22, 0, 0), porte=(-138, 0, 0), jupe_1=(8, 0, 0), jupe_2=(8, 0, 0), jupe_3=(8, 0, 0), traine=(10, 0, 0)), "abat": dict(corps=(24, 0, 0), tete=(-14, 0, 0), porte=(16, 0, 0), jupe_1=(-6, 0, 0), jupe_2=(4, 0, 0), jupe_3=(14, 0, 0), traine=(20, 0, 0)),
    "regarde": dict(corps=(-4, 0, 0), tete=(-2, 0, 0), porte=(6, 0, 0), bras_g=(-30, 0, 26), avant_g=(-34, 0, 0), jupe_1=(3, 0, 0)),
    "ecarte": dict(corps=(-10, 0, 0), tete=(-16, 0, 0), porte=(-10, 0, 0), bras_d=(6, 0, -82), avant_d=(-10, 0, -34), bras_g=(6, 0, 82), avant_g=(-10, 0, 34), jupe_1=(6, 0, 0), jupe_2=(6, 0, 0)),
    "implore": dict(corps=(4, 0, 0), tete=(18, 0, 0), porte=(-52, 0, 0), jupe_1=(-3, 0, 0), jupe_2=(-3, 0, 0)),
    "lasse": dict(corps=(26, 0, 4), tete=(30, 0, 8), porte=(22, 0, 0), bras_g=(24, 0, 10), jupe_1=(-16, 0, 0), jupe_2=(-8, 0, 0), jupe_3=(-4, 0, 0)),
    "meurt": dict(corps=(-20, 0, 0), tete=(-34, 0, 10), porte=(-30, 0, 0), bras_d=(10, 0, -44), bras_g=(10, 0, 44), jupe_1=(12, 0, 0), jupe_2=(10, 0, 0), jupe_3=(10, 0, 0), traine=(12, 0, 0))}
# les gestes : (tick, pose) ; les durees sont celles de Sibylle.java
ANIMS = {"emerge": [(0, "implore"), (62, "implore"), (78, "ecarte"), (90, "ecarte"), (104, "flotte")],
    "orbes": [(0, "flotte"), (10, "offre"), (14, "lance"), (19, "offre"), (23, "lance"), (28, "offre"), (32, "lance"), (44, "lance"), (60, "flotte")],
    "vague": [(0, "flotte"), (15, "leve"), (20, "leve"), (24, "abat"), (36, "abat"), (54, "flotte")], "regard": [(0, "flotte"), (14, "regarde"), (76, "regarde"), (88, "flotte")],
    "geysers": [(0, "flotte"), (14, "ecarte"), (60, "ecarte"), (74, "flotte")], "plonge": [(0, "flotte"), (10, "implore"), (50, "implore"), (62, "flotte")], "lasse": [(0, "flotte"), (9, "lasse"), (54, "lasse"), (66, "flotte")], "mort": [(0, "flotte"), (22, "meurt"), (70, "meurt")]}
FICHIER_S = os.path.dirname(os.path.abspath(__file__))+"/sibylle.npz"
def cuire_tout(seuls=None):
    SC.FICHIER, D = FICHIER_S, (charger() if seuls else {"_icones": {}})
    for n in seuls or OS: D["sibylle_"+n] = cuire("sibylle_"+n, 40, 7.); print(n, len(D["sibylle_"+n]), "facettes")
    ranger(D); return D
def charger():
    f = SC.FICHIER; SC.FICHIER = FICHIER_S; D = lire(); SC.FICHIER = f; return D
def matrices(p):
    R = {}
    for n, (par, o, _) in OS.items():
        A = rot(*p.get(n, (0, 0, 0))); o = np.array(o, float)
        if par is None: R[n] = (A, o+(0, p.get("_y", 0), 0))
        else: P, t = R[par]; R[n] = (np.eye(3) if n in PEND else P@A, P@o+t)
    return R
def assemble(D, pose, sans=("fentes", "oeil_2")):
    R = matrices(POSES[pose] if isinstance(pose, str) else pose); F = []; K = np.diag((-1, 1, -1))
    for n in OS:
        if n in sans: continue
        A, t = R[n]; A_m = K@A@K; tm = K@t/16
        for p, uv, tx, c, nn, fl in D["sibylle_"+n]: F.append(((p-(.5, 0, .5))@A_m.T+tm+(.5, 0, .5), uv, tx, c, A_m@nn, fl))
    return F
def ecrire(dossier):
    """maillages/sibylle_*.bin et sibylle.json, comme le gardien ; puis l'orbe, l'objet qu'elle laisse, et son icone."""
    from formes import Forme; D = charger(); L = []; X = lambda q, M, o, k=1.: [((p-(.5, 0, .5))*(-1, 1, -1)@M.T*k+o, uv, t, np.clip(c/(.24+.76*ombre(nn)), 0, 1), np.broadcast_to((0., 1., 0.) if fl & LUEUR else M@(nn*(-1, 1, -1)), (4, 3)), fl) for p, uv, t, c, nn, fl in q]; E = np.eye(3)
    for n, (par, o, _) in OS.items(): f = Forme(); f.q = X(D["sibylle_"+n], E, np.zeros(3)); open(f"{dossier}/sibylle_{n}.bin", "wb").write(f.octets()); L.append(dict(nom=n, parent=par or "", o=[v/16 for v in o], images=list(f.textures())))
    f = Forme(); f.q = [(p, uv, t, c, n, 0) for p, uv, t, c, n, fl in X(D["sibylle_orbe"], E, np.array((.5, .5, .5)), 1.25)]; open(f"{dossier}/orbe_sibylle.bin", "wb").write(f.octets())
    if os.path.exists('/tmp/ile/vege.so'):
        import sys as _s; _s.path[:0] = ['tools/ile0']; from voir import vue; from PIL import Image; Q = [(p+(0, 0, 0), uv, t, np.clip(c*1.3, 0, 1), n[0], fl) for p, uv, t, c, n, fl in f.q]; Image.fromarray(vue('t', 205, 24, W=16, dist=2.4, fov=20, cible=(.5, .5, .5), alpha=True, D={'t': Q})).save('src/main/resources/assets/onepiecemod/textures/item/orbe_sibylle.png')
    json.dump(dict(os=L, poses=POSES, gestes=ANIMS, pend=PEND), open(f"{dossier}/sibylle.json", "w"), separators=(",", ":")); return sum(len(D["sibylle_"+n]) for n in OS)
if __name__ == "__main__": cuire_tout(sys.argv[1:] or None)
