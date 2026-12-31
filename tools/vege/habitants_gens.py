"""Les trente-six habitants d'Elyshimasi, d'apres les planches : corps, coiffures, habits, puis chacun son metier. L'atelier (nappes, draps, peinture) : habitants.py."""
from habitants import *
# ------------------------------------------------------------------ les teintes des planches
CLAIR, MATE, BRUNE = (255, 180, 120), (222, 146, 98), (200, 124, 80)
CREME, CREME2, LIN = V3(250, 220, 188), V3(234, 202, 166), V3(220, 188, 148); SARC, SARC2, PETROLE = V3(50, 92, 98), V3(66, 104, 106), V3(40, 68, 74); OLIVE, MOUSSE = V3(108, 100, 74), V3(160, 128, 78); CHARBON = V3(94, 78, 69); ROSE, PALE, ROUGE, BRIQUE = V3(204, 116, 100), V3(246, 186, 166), V3(190, 88, 72), V3(202, 102, 58); PRUNE = V3(110, 58, 58); OCRE = V3(216, 144, 58); INDIGO = V3(50, 74, 94)
CUIR, CUIR2, SOMBRE = V3(136, 90, 60), V3(110, 76, 58), V3(76, 55, 46); BOIS, BOIS2, MIEL = V3(208, 138, 78), V3(150, 98, 62), V3(228, 160, 80); OR, OR2, BRONZE, FER, ACIER = V3(226, 154, 60), V3(188, 122, 50), V3(166, 108, 60), V3(112, 100, 98), V3(206, 200, 200); PAILLE, OSIER = V3(238, 178, 116), V3(198, 134, 78); CLE = V3(170, 108, 48); ECUME = V3(252, 226, 190); FLEUR, FLEUR2 = V3(254, 180, 166), V3(255, 222, 204)
NOIR, GRIS, BLANC = V3(78, 59, 52), V3(158, 136, 124), V3(236, 212, 196)
# ------------------------------------------------------------------ les corps
G_ = 1.06; pr = lambda *L: Profil(*[(l[0], l[1]*G_, l[2]*G_, *l[3:]) for l in L])   # un peu plus trapus que les vrais gens
TH = pr((33, 8.8, 5.9, 3.4), (38, 9.0, 6.0, 3.4), (43, 9.8, 6.4, 3.4), (46.4, 9.2, 6.0, 3.2), (48.6, 6.2, 4.7, 2.8), (49.8, 3.3, 3.2, 2.4)); TF = pr((33, 7.4, 5.2, 3.2), (37, 7.4, 5.2, 3.2), (42.6, 8.2, 5.8, 3.2), (46.2, 7.8, 5.4, 3), (48.4, 5.4, 4.3, 2.8), (49.8, 3.0, 2.9, 2.4))
JH = pr((36, 9.0, 6.1, 3.2), (30, 9.9, 7.0, 3.2), (20, 11.6, 8.4, 3.1), (7, 13.0, 9.6, 3)); JF = pr((36, 7.6, 5.4, 3.1), (30, 8.9, 6.5, 3.1), (20, 11.0, 8.2, 3), (6, 13.2, 10.0, 2.9)); JL = pr((36, 7.6, 5.4, 3.1), (30, 8.9, 6.6, 3.1), (18, 12.8, 9.8, 2.8), (0, 17.8, 13.8, 2.7))
def carre(hx, hz, ch, y, cx=0., cz=0.):
    """Un anneau carre aux coins coupes ; il commence derriere, a sa droite."""
    return np.array([(cx+a, y, cz+b) for a, b in ((-hx+ch, -hz), (-hx, -hz+ch), (-hx, hz-ch), (-hx+ch, hz), (hx-ch, hz), (hx, hz-ch), (hx, -hz+ch), (hx-ch, -hz))])
milieu = lambda hx, hz, ch: 2*ch*2**.5+2*(hz-ch)+(hx-ch)   # l'abscisse du milieu de sa face avant
def corps(C, sexe="h", peau_=CLAIR, chaussure="sandale", bas=None, jambes=24):
    """Le cou, les jambes, les pieds. bas : la matiere d'un pantalon qui depasse (y, matiere)."""
    C.sexe, C.peau = sexe, peau_; C.T, C.J = (TH, JH) if sexe == "h" else (TF, JF); P = peau(peau_); C.os("torse").nappe(np.array([carre(2.7, 2.7, .8, y) for y in (47.6, 51)]), P)
    for sg, o in ((-1, "jambe_d"), (1, "jambe_g")):
        C.os(o); x = sg*5.6
        if chaussure == "geta":   # chaussettes blanches et socques de bois
            B = etoffe((240, 236, 230)); C.nappe(np.array([carre(2.9, 2.9, .8, y, x) for y in (5.4, 12)]), B); C.boite((x, 5.0, .9), (6.2, 3.0, 9.6), B); C.boite((x, 2.9, .9), (7.2, 1.3, 11), bois(CUIR2, "a")); [C.boite((x, 1.1, z), (6.8, 2.3, 1.9), bois(CUIR2*.8)) for z in (-2.4, 3.4)]
            [C.boite((x+q*1.5, 6.5, 2.6), (3.4, .7, 1.1), cuir(ROUGE), (0, q*34, -q*14)) for q in (-1, 1)]; C.boite((x, 6.3, 4.2), (.7, 1.0, 1.4), cuir(ROUGE)); continue
        C.nappe(np.array([carre(2.7, 2.7, .7, y, x) for y in (2.6, jambes)]), P); S = cuir(SOMBRE); C.boite((x, .8, 1.2), (7.0, 1.6, 11.2), S); C.boite((x, 3.0, -.2), (5.9, 3.0, 6.6), P); C.boite((x, 2.6, 3.9), (6.2, 2.1, 2.4), P)
        for i, w in enumerate((1.9, 1.3, 1.25, 1.2)): C.boite((x-sg*(3.0-(0, 1.75, 3.1, 4.4)[i]-w/2), 2.4-.1*i, 5.5-.25*i), (w-.12, 1.8-.15*i, 1.9), P)
        C.boite((x, 3.9, 3.0), (6.7, .9, 2.0), S, (14, 0, 0)); C.boite((x-sg*1.0, 3.8, 4.8), (.8, .9, 2.6), S, (18, 0, 0)); [C.boite((x+q*3.05, 3.3, .3), (.6, 1.0, 5.4), S, (-26, 0, 0)) for q in (-1, 1)]
        C.nappe(np.array([carre(3.1, 3.1, .8, y, x) for y in (6.0, 7.3)]), S, bas=S, haut=S)
        if chaussure == "lacets": [C.nappe(np.array([carre(3.05, 3.05, .8, q, x) for q in (y, y+1.0)]), S, bas=S, haut=S) for y in (9.2, 11.8)]
    if bas: y, m = bas; [C.os(o).nappe(np.array([carre(3.9+e, 3.9+e, 1., q, sg*5.4) for q, e in ((y, .4), (22, 0))]), m, bas=uni((40, 32, 30))) for sg, o in ((-1, "jambe_d"), (1, "jambe_g"))]
def visage(C, barbe=None, poil_=NOIR, sourcil=None, age=0, ombre=0, levre=None):
    """La tete carree, les yeux, les sourcils, les oreilles ; barbe : 'pleine', 'longue' (blanche, tombante), 'bouc', 'fine'."""
    C.os("tete"); hx_, hz, ch = 5.5, 5.7, .55; F, B, p = V3(*C.peau), poil(poil_, sens="a"), un; lv = V3(*C.peau)*V3(.70, .56, .50) if levre is None else levre
    r = lambda S, a, b, w, h: np.clip((w/2-abs(S.a-a))*C.res+.5, 0, 1)*np.clip((h/2-abs(S.b-b))*C.res+.5, 0, 1)
    L = [peau(C.peau)]
    for q in (-1, 1): L += [zone(lambda S, q=q: r(S, q*2.8, 6.2, 2.3, 2.3), V3(248, 214, 190)), zone(lambda S, q=q: r(S, q*2.5, 6.2, 1.75, 2.3), V3(66, 42, 40)), zone(lambda S, q=q: r(S, q*2.5, 5.4, 1.2, .7), V3(104, 66, 58))]
    L += [zone(lambda S: r(S, 0, 2.6, 2.1, .5), lv)]
    if ombre: L += [zone(lambda S: ombre*np.clip((3.6-S.b)*2, 0, 1)*(np.abs(S.a) < 5.6)*(1-r(S, 0, 2.6, 2.4, 1.0)), V3(120, 92, 80)), zone(lambda S: ombre*r(S, 0, 4.0, 3.6, .8), V3(120, 92, 80))]
    C.nappe(np.array([carre(hx_, hz, ch, y) for y in (50.2, 63)]), peint(*L), a0=milieu(hx_, hz, ch), bas=peau(F*.86), haut=B, res=2.5)
    s_ = poil(poil_ if sourcil is None else sourcil, sens="a"); [C.boite((q*2.75, 58.4, 5.85), (3.9, 1.5, .9), s_) for q in (-1, 1)]; [C.boite((q*6.0, 55.9, -.6), (1.0, 3.2, 2.4), peau(F*.96)) for q in (-1, 1)]
    if barbe in ("pleine", "longue"):
        m = peint(B, zone(lambda S: r(S, 0, S.h-1.15, 2.7, 1.1), F*.92), zone(lambda S: r(S, 0, S.h-1.55, 2.3, .45), lv)); C.boite((0, 51.7, 5.9), (11.6, 3.9, 1.6), B, mats={"a": m}); [C.boite((q*5.6, 52.2, 3.2), (1.5, 4.8, 5.4), poil(poil_*.96)) for q in (-1, 1)]; [C.boite((q*5.75, 55.0, 1.2), (1.1, 3.4, 1.9), poil(poil_)) for q in (-1, 1)]
        C.boite((0, 54.2, 6.2), (6.2, 1.3, 1.5), B); [C.boite((q*3.1, 52.9, 6.3), (1.5, 2.6, 1.5), poil(poil_*1.05)) for q in (-1, 1)]; C.boite((0, 49.6, 5.4), (8.6, 1.4, 2.8), poil(poil_*.95)); C.boite((0, 50.5, 6.7), (4.6, 1.9, 1.0), poil(poil_*1.06))
    if barbe == "bouc": C.boite((0, 50.6, 6.0), (3.2, 1.7, .9), B); C.boite((0, 54.0, 6.0), (4.6, 1.0, .9), B); [C.boite((q*2.2, 52.7, 6.0), (.9, 2.2, .8), B) for q in (-1, 1)]
    if barbe == "fine": C.boite((0, 50.4, 5.7), (10.4, 1.5, 1.1), B); [C.boite((q*5.5, 51.4, 4.0), (1.0, 3.2, 3.8), B) for q in (-1, 1)]; C.boite((0, 54.0, 6.0), (5.4, 1.0, .9), B); [C.boite((q*2.9, 52.6, 5.9), (1.1, 2.8, .8), B) for q in (-1, 1)]
def meche(C, c, d, t, R=None, k=1., sens="b"): C.boite(c, d, poil(np.asarray(t)*k*(1+.05*C.r.normal()), sens=sens), R, res=1.6)
def cheveux_f(C, t=NOIR, chignon=(-3.0, 62.6, -11.4, 5.7), nuque=True, meches=True, part=0.):
    """La chevelure relevee des femmes : des bandeaux tires en arriere, la frange ouverte au milieu, deux meches devant les oreilles, un chignon de grosses boucles."""
    C.os("tete"); r = C.r
    for q in (-1, 1):
        for i, (y, h, w, z0, z1) in enumerate(((57.9, 2.3, 1.5, -6.4, -1.6), (60.0, 2.4, 1.9, -6.6, 4.6), (62.0, 2.2, 1.7, -6.6, 5.4))): meche(C, (q*(6.2-.12*i), y, (z0+z1)/2), (w, h, z1-z0), t, (-7+3*i, 0, q*(4+5*i)), .92+.06*i, "a")
        for i, (x, h, y) in enumerate(((1.15, 1.7, 62.5), (3.0, 2.5, 62.0), (4.7, 3.4, 61.4))): meche(C, (part+q*x, y, 6.2+.12*(i % 2)), (1.95, h, 1.7), t, (0, 0, q*(16-5*i)), 1.02+.03*(i % 2))
        if meches: meche(C, (q*5.75, 56.0, 5.2), (1.9, 11.4, 2.1), t, (0, 0, 0), 1.0); meche(C, (q*6.15, 58.0, 3.6), (1.5, 7.2, 1.8), t, None, .9)
    for i, x in enumerate((-4.9, -2.5, 0, 2.5, 4.9)): meche(C, (x, 64.0-.10*x*x*.55, -.6), (2.6, 1.9, 13.4), t, (3, 0, -x*3.2), .95+.05*(i % 2), "a")
    C.boite((0, 57.6, -5.9), (11.6, 11.6, 2.2), poil(np.asarray(t)*.86), res=1.6)
    if nuque:
        for y, n in ((52.4, 4), (55.4, 4), (58.6, 4)): [meche(C, ((i-(n-1)/2)*3.2+r.normal()*.2, y+r.normal()*.3, -7.6-.5*(y > 54)+.25*r.normal()), (3.2, 3.2, 2.6), t, (r.normal()*6, 0, r.normal()*8), .94+.1*r.random()) for i in range(n)]
        for q in (-1, 1): [meche(C, (q*6.2, y, z), (2.0, 3.2, 3.4), t, (r.normal()*8, 0, r.normal()*7), .9+.1*r.random()) for y, z in ((52.6, -4.4), (55.2, -5.0))]
    if chignon: boule(C, chignon[:3], chignon[3], t)
def boule(C, c, R, t, n=15):
    """Un chignon : de gros paves poses sur une boule."""
    C.boite(c, (R*1.5, R*1.5, R*1.4), poil(np.asarray(t)*.7), res=1.)
    for i in range(n): z = 1-2*(i+.5)/n; a = 2.39996*i+.6; k = np.sqrt(1-z*z); d = V3(k*np.cos(a), z, k*np.sin(a)); meche(C, V3(*c)+d*R*.80, (R*.86, R*.62, R*.78), t, rot(-np.degrees(np.arcsin(d[1])), np.degrees(np.arctan2(d[0], d[2])), C.r.uniform(-14, 14)), .90+.16*C.r.random(), "a")
def cheveux_h(C, t=NOIR, chignon=None, front=61.2, haut=True, bas=52.6, vol=.6):
    """Des boucles courtes et carrees tout autour du crane."""
    C.os("tete"); r = C.r; H = Profil((49, 5.8, 5.8, 6), (65, 5.8, 5.8, 6)); C.boite((0, 58.0, -5.6), (11.4, 11.0, 1.2), poil(np.asarray(t)*(.8 if np.mean(t) < 180 else .94)), res=1.4)
    for j, y in enumerate(np.arange(bas, 63.6, 2.7)):
        n = 17
        for i in range(n):
            f = -1+2*(i+.5*(j % 2)+.25)/n; av = abs(f) < .30
            if av and y < front or abs(f) < .42 and y < 57.6 or .30 < abs(f) < .52 and 54 < y < 57.6: continue
            v = vol*(1 if y < 61 else .55 if y < 63 else 0)-(.8 if y > 62.4 else 0); p, q = H.pt(y, f, v+.35*r.random()), H.pt(y, f, v+2.); d = un(q-p); meche(C, p+(0, .2*r.normal(), 0), (2.8+.4*r.random()+.5*vol, 2.8+.4*r.random(), 1.7+vol*.7), t, rot(r.normal()*4, np.degrees(np.arctan2(d[0], d[2])), r.normal()*5), .88+.20*r.random())
    if haut:
        for i in range(4):
            for k in range(4): x, z = (i-1.5)*3.0, (k-1.5)*3.1; meche(C, (x, 63.9-.055*(x*x+z*z)+.25*r.random()+.4*vol, z), (3.1, 1.9+.4*r.random(), 3.1), t, (r.normal()*4+z*1.6, r.normal()*6, -x*1.8), .92+.2*r.random())
    if chignon: boule(C, chignon[:3], chignon[3], t, 13)
# ------------------------------------------------------------------ les habits
def rangs(p, ys, n, f0=-1., f1=1., d=0., ferme=True):
    f = np.linspace(f0, f1, n, endpoint=not ferme); return np.stack([p.pt(y, f, d(y, f) if callable(d) else d) for y in ys])
def buste(C, m, col=6.6, ouvert=2.9, y0=33., decollete=True, n=20):
    """Le haut : un tissu ajuste, et le V de peau entre les revers."""
    F = peau(C.peau); v = zone(lambda S: np.clip(((S.X[..., 1]-(50.7-col))/col*ouvert-np.abs(S.X[..., 0]+.1))*2.+.5, 0, 1)*(S.X[..., 2] > 0), F); C.os("torse").nappe(rangs(C.T, (y0, 38, 42.6, 46.2, 48.4, 49.8), n), peint(m, v) if decollete else m, haut=F if decollete else m)
def ruban3(C, c, N, w, m, e=.7, os="torse", res=None, bombe=.22):
    """Une bande epaisse le long de points de l'espace, N le dehors en chacun."""
    c, N = np.array(c, float), un(np.array(N, float)); T = un(np.gradient(c, axis=0)); s_ = un(np.cross(N, T)); w = np.broadcast_to(np.asarray(w, float), (len(c),))[:, None]/2; P = np.stack([c-s_*w, c+N*bombe, c+s_*w], 1)
    if np.cross(P[0, 2]-P[0, 0], P[1, 1]-P[0, 1])@N[0] < 0: P = P[:, ::-1]
    C.os(os).drap(P, m, e, res=res, haut=True)
def bande(C, pts, w, m, prof=None, d=.35, e=.7, os="torse", res=None, col=0, epaule=False):
    """Une bande de tissu posee sur le devant, le long de points (x, y). col : elle vient de derriere le cou, de ce cote ; epaule : elle passe par-dessus l'epaule et redescend dans le dos."""
    prof = prof or C.T; q = np.array(pts, float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; t = np.linspace(0, l[-1], max(4, int(l[-1]/2.6)+1)); q = np.stack([np.interp(t, l, q[:, i]) for i in (0, 1)], 1); c = devant(prof, q[:, 0], q[:, 1], d); N = devant(prof, q[:, 0], q[:, 1], d+1)-c; c, N = list(c), list(N); k = d-.25
    if col: g = col; h = 1. if C.sexe == "h" else .92; A = [((0, 50.4, -4.0-k), (0, .35, -1)), ((g*(2.5+k*.7), 50.5, -3.2-k*.7), (g*.7, .4, -.7)), ((g*(3.7+k), 50.3, -.6), (g, .45, 0)), ((g*(3.7+k), 49.6, 1.8), (g*.8, .55, .5))]; c = [V3(a[0]*h, a[1], a[2]*h) for a, _ in A]+c; N = [V3(*n) for _, n in A]+N
    if epaule: x = q[-1, 0]; dos = [(x*.96, 45.5), (x*.86, 40), (x*.7, 35)]; b = np.array([devant(prof, a, y, d) for a, y in dos])*(1, 1, -1); bN = np.array([devant(prof, a, y, d+1) for a, y in dos])*(1, 1, -1)-b; y_ = 48.9+d*.8-(abs(x)-5)*.5; c = c+[V3(x*.99, y_, 1.6), V3(x*.98, y_, -1.6)]+list(b); N = N+[V3(np.sign(x)*.3, 1, .25), V3(np.sign(x)*.3, 1, -.25)]+list(bN)
    ruban3(C, c, N, w, m, e, os, res)
def devant(p, x, y, d=0., arr=False):
    """Un point du devant de la surface, donne par x et y."""
    x, y = np.asarray(x, float), np.asarray(y, float); hx_, hz, pp, cz = [np.interp(y, p.y, p.c[:, k]) for k in range(4)]; u = np.clip(np.abs(x/hx_), 0, .985); z = hz*(1-u**pp)**(1/pp); nx, nz = np.sign(x)*u**(pp-1)/hx_, (z/hz)**(pp-1)/hz; ny = -np.interp(y+.5, p.y, p.c[:, 1])+np.interp(y-.5, p.y, p.c[:, 1]); n = np.sqrt(nx**2+nz**2)+1e-9; return np.stack([x+d*nx/n, y+d*np.clip(ny, -.2, .8), z+cz+d*nz/n], -1)
def revers(C, m, large=2.7, y1=35., dessous=None, x1=-3.6, col=6.6, ouvert=2.9):
    """Le col croise : le pan de sa gauche passe par-dessus."""
    h = 49.9-col; bande(C, [(-3.3, 47.8), (-2.0, h+2.2), (.6, h-.6), (2.4, 40.4)], large, dessous or m, d=.3, e=.55, col=-1); bande(C, [(3.3, 47.8), (2.0, h+2.2), (-.8, h-1.0), (x1, y1)], large, m, d=.8, e=.8, col=1)
def ceinture(C, m, y=35, h=2.4, d=.45, prof=None, n=20):
    p = prof or C.T; C.os("torse" if y > 34.5 else "bassin"); q = lambda k: rangs(p, (y-h/2, y+h/2), n, d=k); C.nappe(q(d), m); a, b = q(d), q(-1.6); C.nappe(np.stack([a[1], b[1]]), m); C.nappe(np.stack([b[0], a[0]]), m)
def corde(C, m, y=33.4, r=.62, d=.75, n=20): C.os("bassin"); P = rangs(C.J, (y,), n, d=d)[0]; C.tube(P[::-1], r, m, 6, ferme=True)
def noeud(C, m, x=0., y=33.2, L=(8, 6.6), large=1.7, d=1.1, boucle=2.6, prof=None, ecart=1.1, m2=None):
    """Un noeud : le coeur, deux boucles, deux pans qui tombent."""
    p = prof or C.J; o = devant(p, x, y, d+.5); C.os("bassin").boite(o+(0, 0, .2), (2.1, 2.3, 1.7), m, (0, 0, 10)); [C.boite(o+V3(q*boucle*.66, .3, -.1), (boucle*1.05, 1.9, 1.3), m, (0, q*14, q*22)) for q in (-1, 1)] if boucle else None
    for q, l in zip((-1, 1), L): pan(C, m2 or m, y-l, y-.4, x+q*ecart*.55-large/2+q*ecart*.5, x+q*ecart*.55+large/2+q*ecart*.5, d=d-.35, e=.6, prof=p, x_=True, incl=q*ecart*.5)
def plisse(n, creux=.5, k=.24):
    """L'ombre peinte au fond de chaque pli : n plis sur la largeur, le fond a creux (0 a 1)."""
    return lambda S, o: o*(1-k*np.exp(-((((S.a/S.w+.5)*n-creux+.5) % 1-.5)/.13)**2)*(.55+.45*np.clip(1-S.b/S.h, 0, 1))+.05*np.exp(-((((S.a/S.w+.5)*n-creux) % 1-.5)/.12)**2))[..., None]
def pan(C, m, y0, y1, a0, a1, d=.6, e=.6, prof=None, x_=False, n=None, r=None, incl=0., plis=None, res=None, os="bassin", ev=0., dedans=None, tranche=None, haut=False):
    """Un pan de tissu pendu sur la jupe : de y0 (bas) a y1, entre a0 et a1 (en f, ou en x si x_). plis=(nombre, creux). ev : il s'evase."""
    p = prof or C.J; m, dedans = (peint(m, plisse(plis[0], 0.)), dedans or m) if plis else (m, dedans); n = n or (2*plis[0]+1 if plis else 3 if x_ else max(3, int(abs(a1-a0)*14)+1)); r = r or max(2, int((y1-y0)/7)+1); L = []
    for y in np.linspace(y0, y1, r):
        k = (y1-y)/max(1e-6, y1-y0); a = np.linspace(a0-ev*k, a1+ev*k, n)+incl*k; dd = d+(plis[1]*(.25+.75*k)*(np.arange(n) % 2) if plis else 0); L.append(devant(p, a, np.full(n, y), dd) if x_ else p.pt(y, a, dd))
    C.os(os).drap(np.array(L), m, e, res=res, dedans=dedans, tranche=tranche, haut=haut)
def jupe(C, m, y0, y1=35., plis=14, creux=1.0, d=0., prof=None, r=3, dedans=(58, 46, 42), f0=-1., f1=1.):
    """Une jupe plissee : les plis naissent a la taille et s'ouvrent vers le bas."""
    p = prof or C.J; m = peint(m, plisse(plis, .5, .18+.08*creux)); n = 2*plis; ys = np.linspace(y0, y1, r); g = lambda y, f: d-creux*((y1-y)/(y1-y0))**.7*(np.arange(len(f)) % 2); P = rangs(p, ys, n, d=g) if f0 == -1. else rangs(p, ys, n+1, f0, f1, g, False); C.os("bassin")
    if f0 != -1.: return C.drap(P, m, .5, dedans=uni(dedans))
    C.nappe(P, m, res=3.6); C.bouchon(P[0][::-2], uni(dedans), 1.)
def anneau_(c, T, rx, rz, n=12, p=2.8, vz=0.):
    """Un anneau en travers d'un bras : T sa direction (dans le plan x y), rx en travers, rz devant derriere."""
    T = un(T); u = V3(-T[1], T[0], 0); u = u if u[0] > 0 else -u; a = np.linspace(-np.pi, np.pi, n, endpoint=False); s, c_ = np.sin(a), np.cos(a); r = (np.abs(s)**p+np.abs(c_)**p)**(-1/p); return np.asarray(c)+(r*s)[:, None]*u*rx+(r*c_)[:, None]*V3(0, 0, 1)*rz+V3(0, 0, vz)
def manche(C, sg, m, bas=37., r=(4.9, 5.5, 5.5), rz=None, revers_=None, dedans=(70, 54, 48), n=12, pointe=0., ouv=0., h=3., res=3.8):
    """Une manche, de l'epaule au bras : r ses demi-largeurs en haut, au milieu, en bas. revers_ : la matiere d'un large rebord retrousse. pointe : le bas pend plus au dehors (manches de kimono). ouv : l'ouverture part en arriere."""
    C.os("bras_g" if sg > 0 else "bras_d"); rz = rz or r; k = 0 if C.sexe == "h" else -1.1; yy = lambda t: 47.4-(47.4-bas)*t; xx = lambda y: np.interp(47.4-y, (0, 3.6, 7, 10.4), (9.2+k, 11.0+k*.8, 11.8+k*.6, 12.3+k*.4)); A = [((6.4+k, 48.2), 2.8), ((9.2+k, 47.4), 4.2*r[0]/4.9), *[((xx(yy(t)), yy(t)), None) for t in (.36, .68, 1.)]]; L = []; ys = [q[0][1] for q in A]
    for i, ((x, y), r0) in enumerate(A):
        t = V3(sg*(A[min(i+1, 4)][0][0]-A[max(i-1, 0)][0][0]), A[min(i+1, 4)][0][1]-A[max(i-1, 0)][0][1], 0); w = (i-2)/2; a, b = (r0, r0*1.12) if r0 else (np.interp(w, (0, .5, 1), r), np.interp(w, (0, .5, 1), rz)); q = anneau_((sg*x, y, 0), t if i < 4 else (0, -1, 0), a, b, n)
        if pointe and i >= 2: q[:, 1] -= pointe*w*np.clip((sg*(q[:, 0]-sg*x)/a+.2), 0, 1.2)
        if ouv and i >= 2: q[:, 2] -= ouv*w
        L.append(q)
    L = np.array(L[::-1]); C.nappe(L, m, bas=uni(dedans), haut=None, res=res)
    if revers_:
        t = L[1]*(1-0)+0; k2 = min(1., h/np.linalg.norm(L[0].mean(0)-L[1].mean(0))); hh = L[0]+(L[1]-L[0])*k2; c0, c1 = L[0].mean(0), hh.mean(0); g = lambda q, c, e: c+(q-c)*(1+e/np.linalg.norm((q-c)[:, [0, 2]], axis=1).mean()); a, b, mi = g(L[0], c0, .55)-V3(0, .25, 0), g(hh, c1, .35), g((L[0]+hh)/2, (c0+c1)/2, .95); C.nappe(np.stack([a, mi, b]), revers_, res=res); C.nappe(np.stack([g(L[0], c0, -.5)-V3(0, .25, 0), a]), revers_); C.nappe(np.stack([b, hh]), revers_)
def bras(C, sg, haut=True, bracelet=None, poing=False, haut2=None, gant=None, nu=False):
    """La peau du bras : l'avant-bras et sa main carree ; bracelet=(y, hauteur, couleur) ; haut2 : un brassard sur le bras."""
    P = peau(C.peau); k = 0 if C.sexe == "h" else -.5; x = sg*(11.4+k); w = 3.2 if C.sexe == "h" else 2.9; C.os("bras_g" if sg > 0 else "bras_d")
    if haut or nu: C.nappe(np.array([carre(w+.1, w+.1, .6, 34.6, x), carre(w+.2, w+.2, .6, 41, x), carre(w-.1 if nu else w-.6, w if nu else w-.6, .6, 46.5 if nu else 42.6, x-sg*.8*nu)]), P, haut=P, bas=P)
    if haut2: y, h, c = haut2; [C.nappe(np.array([carre(w+.55, w+.55, .7, q, x) for q in (a, a+h/2-.15)]), cuir(c), bas=cuir(c), haut=cuir(c)) for a in (y, y+h/2)]
    C.os("avant_g" if sg > 0 else "avant_d"); G = cuir(gant) if gant is not None else P; C.nappe(np.array([carre(w+.25, w+.25, .6, 23.0, x), carre(w+.15, w+.15, .6, 28, x), carre(w, w, .6, 37.2, x)]), P if gant is None else G, bas=G, haut=P)
    if poing: C.boite((x-sg*1.9, 24.8, w+.5), (2.4, 3.2, 1.5), G)
    if bracelet: y, h, c = bracelet; [C.nappe(np.array([carre(w+.75, w+.75, .8, q, x) for q in (a, a+h/2-.12)]), cuir(c), bas=cuir(c), haut=cuir(c)) for a in (y, y+h/2)]
def bandeau(C, m, y=61.2, h=2.7, d=1.5, noeud_=True, cote=-1, pente=.0, L=(6.5, 5), ruban=2.2):
    """Un bandeau autour du front, noue derriere, a sa droite."""
    C.os("tete"); H = Profil((49, 5.8, 5.8, 5), (66, 5.8, 5.8, 5)); f = np.linspace(-1, 1, 20, endpoint=False); q = lambda yy, dd: H.pt(yy, f, dd)+np.stack([0*f, pente*np.cos(f*np.pi), 0*f], 1); C.nappe(np.stack([q(y-h/2, d-.2), q(y, d+.15), q(y+h/2, d-.2)]), m); C.nappe(np.stack([q(y+h/2, d-.2), q(y+h/2, 0.)]), m); C.nappe(np.stack([q(y-h/2, 0.), q(y-h/2, d-.2)]), m)
    if noeud_: noeud_tete(C, m, (cote*3.4, y-.2-pente*.8, -7.6), L, ruban)
def noeud_tete(C, m, o, L=(6.5, 5), w=2.2, boucles=True):
    C.os("tete"); o = V3(*o); s = np.sign(o[0]) or -1; C.boite(o, (1.9, 2.0, 1.6), m); boucles and [C.boite(o+V3(q*2.3, .7*q, -.4), (3.2, 2.7, 1.5), m, (0, -q*22, 20*q)) for q in (-1, 1)]
    for q, l in zip((-1, 1), L): a = o+V3(q*.7, -.6, -.5); t = np.linspace(0, 1, 4)[::-1, None]; c = a+t*V3(q*1.4+s*.8, -l, -1.4)+np.sin(t*3.1)*V3(0, 0, -.5); lw = w*(.6+.5*t); P = np.concatenate([c+lw*(.5, 0, 0), c+lw*(-.5, 0, 0)], 1).reshape(4, 2, 3); C.drap(P, m, .5)
def chapeau(C, m=None, y=60.6, r=15.2, h=8.4, n=20, incl=(-4, 0, 3), corde_=None):
    """Le grand chapeau de paille."""
    C.os("tete"); m = m or osier(PAILLE, 2.6, 2.0, .80, .12); A = rot(*incl); a = np.linspace(-np.pi, np.pi, n, endpoint=False); q = lambda rr, yy: (np.stack([rr*np.sin(a), np.full(n, yy), rr*np.cos(a)], 1))@A.T+(0, y, 0); C.nappe(np.array([q(r, 0), q(r*.97, 1.2), q(r*.80, h*.44), q(r*.56, h*.70), q(r*.32, h*.90), q(r*.18, h*.98), q(r*.14, h*1.10)]), m, haut=m); C.nappe(np.array([q(r*1.0, -.9), q(r*1.025, -.3), q(r*1.0, .5)]), osier(PAILLE*1.04, 2.0, 1.6, .86)); C.nappe(np.array([q(r*.42, h*.40), q(r*1.0, -.9)]), osier(PAILLE*.62, 2.3, 1.7, .74, 0))
    if corde_ is not None: C.tube([(-6.3, 60.5, 1.0), (-6.4, 55, 2.4), (-5.2, 50.6, 4.6), (0, 49.2, 6.6), (5.2, 50.6, 4.6), (6.4, 55, 2.4), (6.3, 60.5, 1.0)], .38, cuir(corde_), 5)
def fleur3(C, o, N, r, c=FLEUR, coeur=OR, os="tete", ep=.55, a0=20.):
    """Une fleur de cerisier en relief : cinq petales epais et un coeur dore."""
    os and C.os(os); N = un(N); u = un(np.cross((0, 1, 0), N)); v = np.cross(N, u); o = V3(*o); B = np.stack([u, v, N], 1)
    for i in range(5): a = a0+72*i; R = B@rot(0, 0, a); C.boite(o+R@V3(0, r*.60, 0), (r*.74, r*.80, ep), peint(etoffe(c, bord=.05), zone(lambda S: np.clip(1-S.b/(r*.45), 0, 1)*.7, np.asarray(c)*V3(.96, .74, .70)), zone(lambda S: np.clip((S.b/S.h-.75)*3, 0, 1)*.35, V3(255, 236, 224))), R, sans="r")
    C.boite(o+N*ep*.6, (r*.40, r*.40, ep), metal(coeur), B, sans="r")
def epingles(C, o, L, c=MIEL, r=.55, tetes=False):
    """Des baguettes piquees dans le chignon : L = (depart, arrivee) relatifs."""
    C.os("tete"); o = V3(*o); [C.tube([o+V3(*a), o+V3(*b)], r, bois(c, "b") if not tetes else metal(OR), 4) for a, b in L]
def pendants(C, o, n=2, L=8., c=OR, pas=1.3, os="tete"):
    """Des chainettes d'or et leur gland."""
    C.os(os); o = V3(*o); [(C.boite(o+V3(0, -(L*(1-.16*i))*.36, i*pas), (.42, L*.72*(1-.16*i), .42), metal(c)), C.boite(o+V3(0, -L*(1-.16*i)*.86, i*pas), (.95, L*.28, .95), metal(np.asarray(c)*.95))) for i in range(n)]
def boucle_oreille(C, c=OR, anneau=False):
    C.os("tete")
    for q in (-1, 1):
        if anneau: a = np.linspace(0, 2*np.pi, 9)[:-1]; C.tube([(q*6.5, 52.7+1.35*np.cos(t), -.4+1.35*np.sin(t)) for t in a], .42, metal(c), 5, ferme=True)
        else: C.boite((q*6.4, 53.7, -.2), (.8, .8, .8), metal(c)); C.boite((q*6.4, 52.3, -.2), (1.0, 1.7, 1.0), metal(c))
def sacoche(C, c, d, m=None, rabat=None, attache=OR, R=None, os="bassin"):
    """Une petite sacoche de cuir, son rabat, son fermoir."""
    m = m or cuir(CUIR); c = V3(*c); d = V3(*d); R_ = np.eye(3) if R is None else rot(*R); C.os(os).boite(c, d, m, R_); C.boite(c+R_@V3(0, d[1]*.27, 0), (d[0]*1.06, d[1]*.52, d[2]*1.10), rabat or m, R_); attache is not None and C.boite(c+R_@V3(-d[0]*.5 if d[2] > d[0] else 0, d[1]*.02, 0 if d[2] > d[0] else d[2]*.56), (.6, 1.5, 1.2) if d[2] > d[0] else (1.2, 1.5, .6), metal(attache), R_)
def cote(C, f, y, d=1.6, prof=None):
    """Un point sur le cote de la jupe, et l'angle de ce qui y pend."""
    p = prof or C.J; a, b = p.pt(y, f, d), p.pt(y, f, d+1); n = un(b-a); return a, np.degrees(np.arctan2(n[0], n[2]))
def outils(C, o, R, n=3, m=None, tete=None, pas=1.5, h=4., r=.55, os="bassin"):
    """Des manches qui depassent d'une poche."""
    R = rot(*R) if np.ndim(R) == 1 else R; [(C.os(os).boite(V3(*o)+R@V3((i-(n-1)/2)*pas, h/2-.3*(i % 2), 0), (r*2, h, r*2), m or bois(MIEL, "b"), R), tete is not None and C.boite(V3(*o)+R@V3((i-(n-1)/2)*pas, h+.3-.3*(i % 2), 0), (r*2.5, 1.0, r*2.5), metal(tete), R)) for i in range(n)]
def main_g(C): """Le creux de sa main gauche, dans le monde."""; return C.monde("avant_g", V3(11.4 if C.sexe == "h" else 10.9, 22.8, 0))
PORTE = dict(bras_g=(-24, 0, 4), avant_g=(-62, -14, 0), bras_d=(4, 0, -8), avant_d=(-8, 0, 0))   # le coude plie, la main en avant : il porte quelque chose
LEVE = dict(bras_g=(-14, 0, 8), avant_g=(-104, 0, 0), bras_d=(4, 0, -8), avant_d=(-8, 0, 0))   # la main haute : il tient un outil
GENS = {}
def gens(nom, fr, en, **p):
    def f(g): GENS[nom] = (g, fr, en, p); return g
    return f
def fais(nom, **k): g, fr, en, p = GENS[nom]; C = Perso(nom, **p); g(C); return C.fini(**k)
from habitants_metiers import *   # les personnages, un par un
