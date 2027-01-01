"""Les morts de la prison et du vieux chateau : neuf squelettes, d'apres la planche du joueur (1000020128.png). Assis, accoudes, etendus, recroquevilles ; les uns nus, les autres dans ce qui reste de leur armure.
L'unite et les matieres sont celles du geolier (0,052 bloc) ; ils regardent z+, le sol est a y = 0. On donne ou sont le bassin, les mains et les pieds : les coudes et les genoux se placent tout seuls.
Usage : python3 tools/vege/squelettes.py [--vue]   (ecrit maillages/squelette_*.bin et leurs images ; les blocs : tools/ile23_squelettes.py)"""
import json, os, struct, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import geolier as G
from geolier import *
U = .052; NOIR = lambda S: base(S, (30, 22, 20))*(1+.25*brume(S.X, 1.5)*.5)[..., None]
# ------------------------------------------------------------------ les matieres
OSC, OSB = V3(226, 198, 164), V3(198, 166, 132)
def os_(c=OSC, sale=.30):
    """Un vieil os : l'ivoire qui jaunit, le grain, quelques fentes, la terre dans les creux et en bas."""
    c = np.asarray(c, float)
    def f(S):
        r = np.random.default_rng(S.graine); X = S.X; k = 1+.07*brume(X, 5., 1)+.065*brume(X, 1.7, 2)+.04*(r.random(S.a.shape)-.5)+.05*(S.b/max(S.h, 1e-6)-.5); k = k-.10*np.exp(-np.maximum(S.bd-1, 0)/1.8); o = base(S, c)*k[..., None]
        v = np.abs(brume(X*np.array((1., .5, 1.)), 3.3, 6)); o = o*(1-.30*np.clip(1-v/.045, 0, 1)*(brume(X, 4., 7) > .05))[..., None]   # des fentes fines
        o = melange(o, (122, 92, 62), sale*np.clip(brume(X, 2.8, 3)+.25, 0, 1)); o = melange(o, (112, 104, 70), .13*np.clip(brume(X, 4.5, 8)-.35, 0, 1)*2); e = np.clip(1.3-S.bd, 0, 1)*(.6+.4*brume(X, 1.4, 4)); return o*(1+.13*e)[..., None]+(7*e)[..., None]
    return f
def dents(S):   # des dents : l'os, et les traits d'ombre entre elles
    o = os_(OSC*1.03, .22)(S); o[np.abs(((S.a+30)/1.25) % 1-.5) > .40] *= .46; return o
def rouille(c, k=.62, bord=.26):
    """Un fer oublie la depuis un siecle : la rouille mange les aretes et coule sous les rivets."""
    m = fer(c, bord, True, k, 1.3)
    def f(S):
        o = m(S); e = np.clip(1.9-S.bd, 0, 1)*np.clip(brume(S.X, 2.1, 9)+.62, 0, 1); o = melange(o, V3(176, 98, 50)*(1+.2*brume(S.X, .9, 3))[..., None], .60*e); return melange(o, (120, 66, 42), .42*np.clip(brume(S.X*np.array((1.3, .35, 1.3)), 2.4, 10)-.12, 0, 1)*np.clip(1.15-S.b/max(S.h, 1e-6)*.6, 0, 1))
    return f
FE, FE2, CU2, RG, MAIL_ = rouille(V3(92, 84, 90)), rouille(V3(70, 64, 70), .5, .26), cuir_(V3(104, 58, 44)), drap(V3(132, 26, 34), .26, (.34, .34, .34), .08), None
def mailles_(S):
    """Une cotte de mailles : des anneaux enfiles, rang par rang, mange de rouille."""
    p = 1.05; j = np.floor(S.b/p*1.25); u, v = (S.a/p+.5*(j % 2)) % 1-.5, (S.b/p*1.25) % 1-.5; d = np.hypot(u, v*.9); k = np.where(np.abs(d-.33) < .14, 1.18-.5*(v < -.05), .42)*(1+.12*brume(S.X, 3., 2)); return melange(base(S, (104, 102, 112))*k[..., None], (128, 74, 46), .5*np.clip(brume(S.X, 2.6, 5)-.05, 0, 1))
def bois_(S): r = np.random.default_rng(S.graine); k = 1+.13*np.sin(S.a*3.1+1.4*brume(S.X, 3., 1)*3)+.08*brume(S.X*np.array((1, 1, .3)), 1., 2)+.05*(r.random(S.a.shape)-.5)-.45*(np.abs(((S.a+40)/2.5) % 1-.5) > .45); return base(S, (116, 74, 48))*k[..., None]
OS1, OS2, OR_ = os_(), os_(OSB, .42), dore(V3(206, 138, 44))
# ------------------------------------------------------------------ les os
def axe(d, avant=(0, 0, 1)):
    """Un repere : y le long de d, z au plus pres de « avant »."""
    y = un(V3(*d)); z = V3(*avant)-y*(V3(*avant)@y); z = un(z) if np.linalg.norm(z) > 1e-3 else un(np.cross(V3(1, 0, 0), y)+1e-6); return np.stack([np.cross(y, z), y, z], 1)
def long_(C, a, b, e=2.2, avant=(0, 0, 1), bouts=(2.9, 2.9), m=None, res=None):
    """Un os long : un fut qui s'amincit au milieu, une tete a chaque bout."""
    a, b = V3(*a), V3(*b); d = b-a; L = np.linalg.norm(d); R = axe(d, avant); m = m or OS1; o = (a+b)/2
    for s in (-1, 1): bloc(C, o+R@V3(0, s*L*.22, 0), (e, L*.44+.02, e), m, R@(np.diag((1, 1, 1)) if s < 0 else np.diag((-1., -1., 1.))) if 0 else R, sans="hb") if 0 else hexa(C, lambda x, y, z, s=s: o+R@V3(x*e/2*(.84 if y*s < 0 else 1.), s*L*.22+y*L*.221, z*e/2*(.84 if y*s < 0 else 1.)), m, res=res)
    for p, k, s in ((a, bouts[0], 1), (b, bouts[1], -1)):
        if k: bloc(C, p+R@V3(0, s*.35, 0), (k, k*.92, k*.96), m, R, res=res)
def plie(a, b, l1, l2, pole):
    """Le coude : deux os de longueur l1 et l2 entre a et b, plies vers pole. Rend le coude, et ou va vraiment le bout."""
    a, b, p = V3(*a), V3(*b), V3(*pole); d = b-a; L = np.linalg.norm(d); u = d/max(L, 1e-6); L = min(L, (l1+l2)*.995); b = a+u*L; x = (l1*l1-l2*l2+L*L)/(2*L); h = np.sqrt(max(0, l1*l1-x*x)); n = un(p-u*(p@u)); return a+u*x+n*h, b
def crane(C, o, R, ouvert=6., casque=False):
    """Un crane : la boite, les orbites creuses, le nez, les pommettes, les dents, la machoire."""
    o = V3(*o); q = lambda x, y, z: o+R@V3(x, y, z); B = lambda c, d, m=OS1, **k: bloc(C, q(*c), d, m, R, **k); B((0, 6.3, -1.0), (9.0, 7.4, 7.6), haut=(.93, .93)); B((0, 9.9, -1.0), (7.4, .9, 6.2), haut=(.86, .86), sans="b"); B((0, 8.6, 3.2), (8.8, 2.8, 1.9), haut=(.94, .8), dec=(0, -.3)); B((0, 5.3, 3.3), (1.5, 4.4, 1.5)); [B((s*4.0, 5.4, 3.2), (1.2, 4.2, 1.7)) for s in (-1, 1)]; B((0, 3.5, 3.3), (8.2, 1.9, 1.7)); [B((s*2.05, 5.9, 2.72), (2.8, 3.4, .3), NOIR) for s in (-1, 1)]; B((0, 4.35, 4.0), (1.3, 1.5, .34), NOIR); B((0, 2.2, 2.9), (6.2, 1.5, 2.2), dents); [B((s*3.6, 2.6, .6), (1.3, 2.2, 3.6), OS2) for s in (-1, 1)]
    J = R@rot(ouvert, 0, 0); j = q(0, 2.2, -1.2); p = lambda x, y, z: j+J@V3(x, y, z); bloc(C, p(0, -1.7, 4.0), (5.8, 1.5, 1.9), dents, J); bloc(C, p(0, -2.6, 3.7), (6.2, 1.1, 2.4), OS1, J); [bloc(C, p(s*3.1, -1.9, .9), (1.2, 2.2, 5.6), OS1, J, sans="") for s in (-1, 1)]
def cage(C, o, R, casse=(), cuir=None):
    """La cage : la colonne, le sternum, quatre rangs de cotes, les clavicules ; o : sous la derniere cote."""
    o = V3(*o); q = lambda x, y, z: o+R@V3(x, y, z); [bloc(C, q(0, y, -2.9), (2.3, 1.5, 2.1), OS2, R) for y in (.5, 2.4, 4.3, 6.2, 8.1)]; bloc(C, q(0, 4.9, 2.9), (1.9, 7.0, 1.2), OS1, R)
    for i, y in enumerate((1.3, 3.5, 5.7, 7.7)):
        w = (4.3, 4.9, 5.0, 4.6)[i]
        for s in (-1, 1):
            if (i, s) in casse: bloc(C, q(s*(w-.8), y+.3, -2.2), (2.6, 1.3, 1.3), OS1, R@rot(0, 0, 0)); continue
            bloc(C, q(s*w*.55, y-.35, 2.75), (w*.92, 1.35, 1.25), OS1, R@rot(0, -s*6, s*5)); bloc(C, q(s*w, y, 0), (1.25, 1.4, 6.0), OS1, R@rot(5, 0, 0)); bloc(C, q(s*w*.55, y+.3, -2.8), (w*.9, 1.3, 1.2), OS1, R)
    [bloc(C, q(s*2.9, 9.4, .6), (5.8, 1.4, 1.7), OS1, R@rot(0, s*10, s*4)) for s in (-1, 1)]; [bloc(C, q(s*3.9, 7.4, -3.7), (3.4, 4.0, .8), OS1, R@rot(0, 0, s*8), haut=(1.2, 1)) for s in (-1, 1)]; bloc(C, q(0, 10.3, -.9), (1.9, 2.0, 1.9), OS2, R)
def bassin_(C, o, R):
    o = V3(*o); q = lambda x, y, z: o+R@V3(x, y, z); [bloc(C, q(s*2.9, 1.0, -.4), (3.8, 3.0, 2.9), OS1, R@rot(0, s*14, -s*12), haut=(1.15, .8)) for s in (-1, 1)]; bloc(C, q(0, .9, -1.2), (3.2, 3.0, 2.2), OS2, R); bloc(C, q(0, -1.3, .4), (3.0, 2.2, 2.4), OS1, R, haut=(1.25, 1.1)); [bloc(C, q(s*2.0, -1.0, .6), (2.2, 1.3, 2.0), OS1, R@rot(0, 0, s*24)) for s in (-1, 1)]
def main_(C, o, R, doigts=12., s=1):
    """Une main : la paume dans le sens de y, le dos vers z ; quatre doigts en deux phalanges, le pouce."""
    o = V3(*o); q = lambda x, y, z: o+R@V3(x, y, z); bloc(C, q(0, 1.3, 0), (3.2, 2.6, 1.2), OS1, R)
    for i in range(4):
        x = -1.25+i*.84; l = (1.5, 1.75, 1.7, 1.35)[i]; A = R@rot(-doigts*.6, 0, (i-1.5)*-5); a = q(x, 2.5, .05); bloc(C, a+A@V3(0, l/2, 0), (.68, l, .8), OS1, A); B = A@rot(-doigts*1.5, 0, 0); bloc(C, a+A@V3(0, l, 0)+B@V3(0, l*.42, 0), (.62, l*.9, .72), OS1, B)
    A = R@rot(-10, 0, -s*38); bloc(C, q(s*1.7, .7, 0)+A@V3(0, 1.0, 0), (.74, 2.0, .8), OS1, A)
def pied_(C, o, R): o = V3(*o); q = lambda x, y, z: o+R@V3(x, y, z); bloc(C, q(0, -.9, .2), (3.0, 1.9, 3.2), OS1, R); [bloc(C, q(x, -1.1, 2.9+.25*(i == 0)), (.78, 1.3, 2.6), OS1, R) for i, x in enumerate((-1.1, -.27, .56, 1.32))]
# ------------------------------------------------------------------ ce qu'ils portaient
def epauliere(C, o, R, s=1, m=None, or_=False, pics=0):
    """Trois lames qui coiffent l'epaule ; y : vers le haut, x : vers le dehors."""
    m = m or FE; o = V3(*o); q = lambda x, y, z: o+R@V3(s*x, y, z); [bloc(C, q(x, y, 0), d, m, R@rot(0, 0, -s*a), haut=(.86, .88)) for x, y, d, a in ((.4, 1.7, (5.8, 2.2, 6.4), 10), (1.2, .1, (5.6, 2.2, 7.0), 22), (1.9, -1.7, (4.8, 2.0, 6.4), 30))]
    if or_: bloc(C, q(1.5, -.9, 3.3), (5.2, .8, .7), OR_, R@rot(0, 0, -s*22)); bloc(C, q(1.5, -.9, -3.3), (5.2, .8, .7), OR_, R@rot(0, 0, -s*22)); bloc(C, q(3.9, -1.9, 0), (.8, .9, 7.0), OR_, R@rot(0, 0, -s*22)); bloc(C, q(.3, 2.9, 0), (4.4, .7, 5.0), OR_, R@rot(0, 0, -s*10))
def cuirasse(C, o, R, or_=False):
    o = V3(*o); q = lambda x, y, z: o+R@V3(x, y, z); m = FE; a_ = np.radians(np.arange(8)*45-157.5); P_ = np.array([[q(w*np.sign(np.sin(t))*min(1, abs(np.sin(t))*1.12), y, d*np.sign(np.cos(t))*min(1, abs(np.cos(t))*1.10)-.1) for t in a_] for y, w, d in ((-.2, 5.3, 3.9), (2.6, 5.2, 4.2), (6.4, 6.0, 5.0), (9.7, 5.6, 4.0))]); C.nappe(P_, m, True, haut=FE2, bas=FE2); bloc(C, q(0, 5.0, 4.75), (1.5, 9.2, .8), FE2, R, haut=(.8, .7)); [bloc(C, q(s*2.9, 7.4, 4.6), (4.0, 1.0, .7), FE2, R@rot(0, s*14, s*10)) for s in (-1, 1)]; bloc(C, q(0, -.2, 0), (11.4, 1.7, 8.8), FE2, R); bloc(C, q(0, 10.0, 0), (7.6, 1.3, 7.0), FE2, R, haut=(.9, .9)); [bloc(C, q(s*4.1, 10.1, 0), (2.2, .8, 8.2), CU2, R) for s in (-1, 1)]
    if or_: bloc(C, q(0, 6.2, 5.3), (1.6, 5.4, .8), OR_, R); bloc(C, q(0, 6.9, 5.3), (5.0, 1.6, .8), OR_, R); bloc(C, q(0, .9, 4.3), (8.4, .9, .9), OR_, R); bloc(C, q(0, 9.9, 3.6), (7.4, .9, 1.0), OR_, R)
def greve(C, a, b, avant, or_=False, pied=None):
    """Une jambiere de a a b (et le soulier, si on donne le repere du pied)."""
    a, b = V3(*a), V3(*b); R = axe(b-a, avant); L = np.linalg.norm(b-a); bloc(C, a+(b-a)*.62, (4.6, L*.62, 4.8), FE, R, haut=(.86, .9)); bloc(C, a+(b-a)*.30, (5.2, 1.3, 5.3), OR_ if or_ else FE2, R); bloc(C, a+(b-a)*.60+R@V3(0, 0, 2.4), (2.0, L*.5, .8), FE2, R)
    if pied is not None: o, P = V3(*pied[0]), pied[1]; q = lambda x, y, z: o+P@V3(x, y, z); bloc(C, q(0, -1.0, 1.5), (4.6, 2.9, 7.2), FE, P, haut=(.9, .86), dec=(0, -.5)); bloc(C, q(0, -2.3, 1.5), (4.9, .7, 7.6), FE2, P); bloc(C, q(0, .2, 4.0), (4.0, 1.3, 1.9), FE2, P)
def brassard(C, a, b, avant, m=None, or_=False): a, b = V3(*a), V3(*b); R = axe(b-a, avant); L = np.linalg.norm(b-a); bloc(C, a+(b-a)*.5, (4.3, L*.62, 4.3), m or FE, R, haut=(.9, .9)); [bloc(C, a+(b-a)*t, (4.8, 1.1, 4.8), OR_ if or_ else CU2, R) for t in (.24, .78)]
def casque(C, o, R):
    """Un casque a nervure, son bandeau, ses joues."""
    o = V3(*o); q = lambda x, y, z: o+R@V3(x, y, z); [bloc(C, q(0, y, -.6), d, FE, R, haut=h) for y, d, h in ((8.9, (11.0, 2.6, 11.4), (.96, .96)), (11.0, (10.2, 2.0, 10.6), (.84, .84)), (12.5, (7.8, 1.3, 8.2), (.66, .66)))]; bloc(C, q(0, 7.8, -.6), (11.8, 1.7, 12.2), FE2, R); bloc(C, q(0, 11.3, -.6), (1.7, 4.4, 11.6), FE2, R, haut=(1, .72)); [bloc(C, q(s*5.3, 4.6, -.8), (1.2, 5.6, 4.6), FE, R@rot(0, 0, s*5), haut=(1, 1.15)) for s in (-1, 1)]; bloc(C, q(0, 4.4, -5.9), (9.6, 5.4, 1.2), FE, R@rot(8, 0, 0))
def heaume(C, o, R):
    o = V3(*o); q = lambda x, y, z: o+R@V3(x, y, z); hexa(C, lambda x, y, z: q(x*(5.5 if y > 0 else 5.2), 11.2 if y > 0 else .6, (5.4 if y > 0 else 5.9)*z-.2), FE); hexa(C, lambda x, y, z: q(x*(4.2 if y > 0 else 5.5), 12.6 if y > 0 else 11.1, (4.0 if y > 0 else 5.4)*z-.2), FE); bloc(C, q(0, 6.0, 5.6), (1.7, 11.2, .9), FE2, R); bloc(C, q(0, 7.4, 5.5), (11.3, 1.3, .9), FE2, R); [bloc(C, q(x, 4.7, 5.72), (1.2, 3.6, .3), NOIR, R) for x in (-3.9, -2.0, 2.0, 3.9)]; [bloc(C, q(s*3.0, 8.9, 5.5), (3.0, .9, .3), NOIR, R) for s in (-1, 1)]
def couronne(C, o, R):
    o = V3(*o); q = lambda x, y, z: o+R@V3(x, y, z); [bloc(C, q(0, y, -.6), d, FE, R, haut=h) for y, d, h in ((9.2, (10.6, 3.0, 11.0), (.96, .96)), (11.2, (9.6, 1.8, 10.0), (.74, .74)))]; bloc(C, q(0, 8.2, -.6), (11.6, 1.9, 12.0), OR_, R); [bloc(C, q(s*5.2, 4.8, -2.6), (1.2, 5.6, 6.0), FE, R) for s in (-1, 1)]; bloc(C, q(0, 4.8, -5.8), (10, 5.6, 1.2), FE, R); bloc(C, q(0, 10.6, -.6), (1.5, 3.4, 11.5), OR_, R, haut=(1, .8))
    for x, z in ((-4.9, 4.7), (0, 5.2), (4.9, 4.7), (-5.5, -.6), (5.5, -.6), (-4.9, -5.9), (0, -6.4), (4.9, -5.9)): bloc(C, q(x, 10.4, z), (1.7, 2.9, 1.2), OR_, R, haut=(.55, .8))
def etoffe_sol(C, L, m, y=.16, e=.34):
    """Une etoffe etalee par terre : des lés qui partent d'un point, dechires au bout. L : (angle, debut, longueur, largeur)."""
    for i, (x0, z0, a, l, w) in enumerate(L): R = rot(0, a, 0); bloc(C, V3(x0, y+.05*(i % 3), z0)+R@V3(0, 0, l/2), (w, e, l), m, R); [bloc(C, V3(x0, y+.05*(i % 3), z0)+R@V3(w*(t-.5), 0, l+q/2-.2), (w*.27, e*.95, q), m, R) for t, q in ((.16, 1.6+(i*37 % 5)*.35), (.52, .8+(i*23 % 7)*.35), (.86, 1.9+(i*13 % 4)*.5))]
# ------------------------------------------------------------------ le corps entier
HUM, RAD, FEM, TIB = 7.8, 7.6, 9.6, 9.2
def corps(C, bas, Rb, Rt, Rc, mains, pieds, tete=True, casse=(), ouvert=6., cote=None):
    """bas : le bassin ; Rb, Rt, Rc : les reperes du bassin, du torse, du crane ; mains et pieds : {cote: (ou, vers ou pointe le coude, repere du bout)}. Rend les articulations."""
    J = {}; bas = V3(*bas); bassin_(C, bas, Rb); t0 = bas+Rb@V3(0, 3.0, -.8)+Rt@V3(0, 1.6, .8); J["torse"] = (t0, Rt); long_(C, bas+Rb@V3(0, 1.6, -1.), t0+Rt@V3(0, .6, -2.4), 2.0, Rt[:, 2], (0, 0), OS2); [bloc(C, bas+Rb@V3(0, 1.6, -1.)+((t0+Rt@V3(0, .6, -2.4))-(bas+Rb@V3(0, 1.6, -1.)))*k, (2.6, 1.2, 2.5), OS2, Rt) for k in (.25, .7)]; cage(C, t0, Rt, casse)
    if tete: c = t0+Rt@V3(0, 11.0, -.4); J["tete"] = (c, Rc); crane(C, c, Rc, ouvert)
    for s, (H, p, Rm, d) in mains.items():
        k = 1 if s == "g" else -1; S = t0+Rt@V3(k*6.2, 8.9, 0); E, H = plie(S, H, HUM, RAD, p); J["bras_"+s] = (S, E, H); av = V3(*p)*-1; long_(C, S, E, 2.1, av, (3.1, 2.8)); long_(C, E, H, 1.9, av, (2.6, 2.5)); main_(C, H, axe(H-E, av) if Rm is None else Rm, d, -k)
    for s, (F, p, Rp) in pieds.items():
        k = 1 if s == "g" else -1; S = bas+Rb@V3(k*3.3, -.9, .2); K, F = plie(S, F, FEM, TIB, p); J["jambe_"+s] = (S, K, F); long_(C, S, K, 2.3, p, (2.9, 3.0)); long_(C, K, F, 2.1, p, (2.8, 2.6)); Rp = axe(K-F, p) if Rp is None else Rp; J["pied_"+s] = (F+un(F-K)*.9, Rp); pied_(C, *J["pied_"+s])
    return J
MORTS = {}
def mort(nom, fr, en, boite):
    def d(f): MORTS[nom] = (f, fr, en, boite); return f
    return d
P0 = V3(0, 1, 0)
plat = lambda a, s=1: np.stack([rot(0, a, 0)@V3(-1, 0, 0), rot(0, a, 0)@V3(0, 0, 1), V3(0, 1, 0)], 1)   # une main a plat : les doigts vers l'angle a, le dos en haut
@mort("assis", "Squelette assis", "Sitting Skeleton", [3, 0, 1, 13, 13, 15])
def assis(C):
    corps(C, (0, 3.0, -5.5), rot(-12, 0, 0), rot(10, 0, 4), rot(38, 10, 12), dict(d=((-9.6, 1.2, -2.0), (-.6, 0, -1), plat(-24), 20), g=((9.8, 1.2, -3.2), (.5, 0, -1), plat(18), 24)), dict(d=((-7.2, 1.7, 12.2), (0, 1, 0), rot(-88, -12, 0)@np.eye(3)), g=((3.6, 1.7, 13.0), (0, 1, 0), rot(-88, 6, 0))), casse=((0, -1),))
@mort("accoude", "Squelette casqué", "Helmeted Skeleton", [1, 0, 1, 15, 13, 15])
def accoude(C):
    J = corps(C, (1.5, 3.0, -4.0), rot(-20, 18, 0), rot(-14, 14, 10), rot(12, 20, 16), dict(d=((-10.6, 1.2, -7.2), (-.3, 0, -1), plat(-50), 14), g=((7.6, 12.0, 5.0), (.7, .2, .2), None, 34)), dict(d=((-3.0, 1.7, 14.2), (0, 1, 0), rot(-88, -6, 0)), g=((8.4, 2.6, 3.0), (.1, 1, .5), rot(0, 24, 0)))); casque(C, *J["tete"])
@mort("plastron", "Soldat étendu", "Fallen Soldier", [0, 0, 0, 16, 6, 16])
def plastron(C):
    R = rot(-88, 0, 0); J = corps(C, (0, 3.6, 2.0), R, rot(-86, 4, 0), rot(-64, 10, 6), dict(d=((-16.6, 1.5, -5.0), (0, .3, 1), rot(0, 0, 0)@plat(-96), 16), g=((16.8, 1.4, -8.0), (0, .3, 1), plat(84), 10)), dict(d=((-5.6, 1.9, 20.0), (-.2, 1, 0), rot(-84, -20, 0)), g=((8.8, 1.9, 19.0), (.2, 1, 0), rot(-84, 26, 0))))
    t, Rt = J["torse"]; cuirasse(C, t, Rt); [epauliere(C, t+Rt@V3(k*6.6, 9.0, 0), Rt@rot(0, 0, k*30), k) for k in (-1, 1)]
    for s in "dg": S, K, F = J["jambe_"+s]; greve(C, K, F, (0, 1, 0), False, J["pied_"+s])
@mort("recroqueville", "Squelette au bouclier brisé", "Curled Skeleton with Broken Shield", [0, 0, 1, 16, 8, 15])
def recroqueville(C):
    R = rot(0, 90, 0)@rot(0, 0, 84) if 0 else np.stack([V3(0, -1, 0), V3(-1, 0, 0), V3(0, 0, 1)], 1); R = R if np.linalg.det(R) > 0 else np.stack([V3(0, 1, 0), V3(-1, 0, 0), V3(0, 0, 1)], 1)
    Rt = R@rot(16, 0, -4); J = corps(C, (4.5, 4.6, -4.0), R@rot(6, 0, 0), Rt, R@rot(26, 10, 6), dict(d=((-9.5, 1.2, 6.4), (.5, .4, 1), plat(-72), 14), g=((-10.6, 1.3, 7.8), (1, .2, 1), plat(-60), 16)), dict(d=((13.6, 2.0, 7.0), (-.4, 0, 1), rot(-20, 60, 0)), g=((15.0, 3.2, 3.6), (-.5, .5, 1), rot(-20, 74, 0))))
    t, Rt = J["torse"]; q = lambda x, y, z: t+Rt@V3(x, y, z)
    bloc(C, q(0, 8.6, -.2), (12.6, 5.0, 8.4), CU2, Rt, haut=(.9, .9)); [bloc(C, q(x, 5.4+.5*(i % 2), z), (3.0, 2.6+i % 3*.7, .7), CU2, Rt) for i, (x, z) in enumerate(((-4.6, 4.0), (-1.6, 4.1), (1.6, 4.0), (4.6, 3.9), (-4.4, -4.2), (-1.4, -4.3), (1.8, -4.2), (4.8, -4.1)))]; bloc(C, q(-2.6, 4.2, 3.7), (2.2, 9.4, 1.0), CU2, Rt@rot(0, 0, 12)); bloc(C, q(0, -1.0, -.2), (11.0, 2.4, 7.8), CU2, Rt)
    B = J["torse"][1]@rot(-8, 0, 0); b = lambda x, y, z: V3(4.5, 4.6, -4.0)+B@V3(x, y, z); [bloc(C, b(0, 3.2, 4.0)+B@V3(*d), e, OR_, B) for d, e in (((-1.7, 0, .5), (.9, 4.0, 1.0)), ((1.7, 0, .5), (.9, 4.0, 1.0)), ((0, 1.6, .5), (2.6, .9, 1.0)), ((0, -1.6, .5), (2.6, .9, 1.0)))]; [bloc(C, b(x, -1.0-.4*(i % 3), z), (3.4, 5.0+i % 3*.9, .8), CU2, B@rot(-8 if z > 0 else 8, 0, 0)) for i, (x, z) in enumerate(((-4.2, 3.4), (-.9, 3.7), (2.4, 3.6), (4.9, 3.2), (-4.0, -3.8), (-.7, -4.0), (2.7, -3.9), (5.0, -3.5)))]
    # le bouclier, en deux morceaux
    for (x, z, a), P, F_ in (((-7.0, 14.6, 16), [(-6.0, -4.2, 2.9, 8.4), (-3.0, -5.0, 2.9, 10.8), (0, -5.0, 2.9, 11.2), (2.6, -3.6, 2.1, 6.6)], [(-7.6, -.2, 1.5, 9.0, 0), (-5.9, -5.2, 5.2, 1.5, 28), (-.6, -6.4, 7.6, 1.5, 0), (-5.6, 5.6, 6.6, 1.5, -42), (-1.6, 7.8, 4.6, 1.5, -10)]), ((3.6, 17.6, -34), [(-1.6, -2.2, 2.9, 4.6), (1.3, -3.2, 2.7, 6.0)], [(3.0, -1.2, 1.5, 7.6, 8), (.2, 3.0, 5.4, 1.5, 30)])):
        R_ = rot(4, a, 0); [bloc(C, V3(x, .75, z)+R_@V3(u+w/2-1.4, 0, v+l/2-1), (w-.15, .9, l), bois_, R_) for u, v, w, l in P]; [bloc(C, V3(x, .95, z)+R_@V3(u, 0, v), (w, 1.5, l), FE, R_@rot(0, b_, 0)) for u, v, w, l, b_ in F_]
    R_ = rot(4, 16, 0); [bloc(C, V3(-7.0, 1.3, 14.6)+R_@V3(u, 0, v), (w, .6, l), dore(V3(150, 84, 40)), R_) for u, v, w, l in ((-2.6, .6, 1.5, 7.6), (-2.6, -.4, 6.4, 1.5))]
@mort("cotte", "Squelette en cotte de mailles", "Chainmail Skeleton", [0, 0, 0, 16, 5, 16])
def cotte(C):
    R = rot(88, 180, 0); J = corps(C, (0, 3.4, 3.0), R, rot(84, 180, 0), rot(64, 168, 8), dict(d=((8.6, 1.2, -16.6), (1, .3, .4), plat(168), 14), g=((-9.0, 1.2, -18.4), (-1, .3, .3), plat(192), 14)), dict(d=((4.0, 1.7, 21.0), (0, .3, -.2), rot(60, 8, 0)), g=((-5.4, 1.7, 20.6), (0, .3, -.2), rot(60, -10, 0))))
    for i, x in enumerate(np.arange(-7.2, 7.3, 1.8)):   # la cotte, posee sur le dos : elle epouse les cotes et traine d'un cote
        h = 7.4-.055*x*x; l = (11.0, 14.6, 16.8, 13.0, 15.4, 12.4, 14.0, 9.6, 7.6)[i]; bloc(C, (x, h, -9.0+l/2), (1.95, .8, l), mailles_, (1.5, 0, -6.3*x*.9 if 0 else -x*6.5))
    for i, (x, z, a, l) in enumerate(((8.6, -7.0, 0, 9.6), (9.6, -4.0, 8, 7.4), (-8.4, -7.6, 0, 7.0))): bloc(C, (x, 3.6-.5*(i % 2), z+l/2), (.9, 4.4, l), mailles_, (0, a, 12*np.sign(x)))
    for i, (x, z) in enumerate(((10.6, 1.4), (12.2, 3.0), (11.4, 5.0), (13.6, 5.6))): bloc(C, (x, .45, z), (2.6, .7, 2.9), mailles_, (0, 20*i, 0))
@mort("ossements", "Tas d'ossements", "Scattered Bones", [1, 0, 1, 15, 8, 15])
def ossements(C):
    crane(C, (-5.0, .4, -5.0), rot(-4, 16, 5), 0)
    for i in range(4): a = -32+i*17; R_ = rot(0, 22, 0); o = V3(7.0, 0, -5.6)+R_@V3(-3.9+i*2.5, 0, 0); pts = [o+R_@V3(.5*np.sin(t*1.3+i), 7.6*np.sin(t), -4.6*np.cos(t)) for t in np.linspace(.12, 2.75, 7)]; [hexa(C, (lambda A, B: lambda x, y, z: (B if y > 0 else A)+R_@V3(x*.62, 0, 0)+un(np.cross(R_@V3(1, 0, 0), B-A))*z*.62)(pts[k], pts[k+1]), OS1) for k in range(6)]
    long_(C, (8.9, .9, -4.0), (3.0, .9, -7.4), 1.9, (0, 1, 0), (0, 0), OS2)
    for a, b, e in (((-12.6, 1.5, 6.6), (-1.0, 1.5, 1.4), 2.4), ((-2.6, 1.5, 7.2), (7.6, 1.5, 13.0), 2.4), ((11.0, 1.5, 1.6), (17.0, 1.5, 6.8), 2.2), ((5.4, 1.3, 2.8), (11.2, 1.3, 7.6), 1.8), ((11.2, 1.2, 7.8), (7.0, 1.2, 9.6), 1.7)): long_(C, a, b, e, (0, 1, 0), (e*1.5, e*1.5))
    for x, z, a, d in ((-13.4, -.6, 20, (2.9, 1.7, 2.0)), (-12.4, 2.4, -14, (3.4, 2.2, 2.3)), (13.8, -2.2, 30, (2.4, 1.8, 2.2)), (2.6, 4.9, 8, (2.3, 2.4, 2.3)), (1.1, 6.0, 12, (2.3, 2.0, 2.2)), (3.6, 6.4, -20, (2.2, 2.2, 2.4))): bloc(C, (x, d[1]/2, z), d, OS2, (0, a, 0), (.84, .84))
@mort("roi", "Roi déchu", "Fallen King", [0, 0, 0, 16, 7, 16])
def roi(C):
    r = np.random.default_rng(5); etoffe_sol(C, [(x, -7.0+abs(x)*.25, a, l, 4.0) for x, a, l in ((-11.0, -34, 13), (-8.4, -24, 17), (-5.6, -15, 20), (-2.6, -7, 17), (.6, 2, 18), (3.8, 9, 15), (6.8, 19, 18), (9.4, 30, 14))]+[(-7.5, -6, -66, 8, 5), (7.5, -6, 62, 9, 5)], RG); bloc(C, (0, .55, -7), (17, .9, 7), RG)
    R = rot(-88, 0, 0); J = corps(C, (.5, 4.0, 2.0), R, rot(-84, 3, 0), rot(-46, -12, -4), dict(d=((-15.4, 1.9, .8), (-.4, .3, -1), plat(-50), 14), g=((16.6, 1.8, -7.2), (0, .3, 1), plat(80), 44)), dict(d=((-3.0, 2.0, 21.0), (-.2, 1, 0), rot(-86, -8, 0)), g=((9.4, 2.0, 19.0), (.2, 1, 0), rot(-84, 24, 0))))
    couronne(C, *J["tete"]); t, Rt = J["torse"]; cuirasse(C, t, Rt, True); [epauliere(C, t+Rt@V3(k*6.8, 9.0, 0), Rt@rot(0, 0, k*26), k, None, True) for k in (-1, 1)]; S, E, H = J["bras_d"]; brassard(C, E, H, (0, 1, 0), None, True); S, K, F = J["jambe_g"]; greve(C, K, F, (0, 1, 0), True, J["pied_g"])
@mort("heaume", "Chevalier assis", "Sitting Knight", [2, 0, 1, 14, 14, 15])
def heaume_(C):
    J = corps(C, (1.5, 3.0, -4.5), rot(-14, -8, 0), rot(6, -10, -5), rot(26, -6, 14), dict(d=((-5.4, 8.4, 6.0), (-.9, .3, .2), None, 46), g=((11.0, 1.2, -3.4), (.5, 0, -1), plat(26), 20)), dict(d=((-7.4, 2.6, 4.6), (-.2, 1, .4), rot(0, -16, 0)), g=((-2.4, 1.8, 13.6), (.3, 1, 0), rot(-86, -14, 0)))); heaume(C, *J["tete"]); S, E, H = J["bras_g"]; A = axe(S-E, (0, 0, 1)); epauliere(C, S+V3(.6, .2, 0), A@rot(0, 0, -10), 1); bloc(C, S+(E-S)*.55, (4.4, 4.2, 4.6), CU2, A)
@mort("sanglier", "Mercenaire adossé", "Leaning Mercenary", [0, 0, 0, 16, 13, 16])
def mercenaire(C):
    J = corps(C, (0, 3.0, -3.0), rot(-24, 10, 0), rot(-22, 8, 9), rot(4, 16, 10), dict(d=((-11.6, 1.2, -8.0), (-.4, 0, -1), plat(-46), 12), g=((7.2, 1.3, -13.6), (.9, .1, -.4), plat(150), 14)) if 0 else dict(d=((-11.6, 1.2, -8.0), (-.4, 0, -1), plat(-46), 12)), dict(d=((-3.0, 1.9, 15.0), (0, 1, 0), rot(-86, -6, 0)), g=((12.0, 2.4, 6.0), (.3, 1, .1), rot(0, 46, 0))), casse=((0, 1), (1, 1)))
    t, Rt = J["torse"]; q = lambda x, y, z: t+Rt@V3(x, y, z); S, E, H = J["bras_d"]; epauliere(C, S+V3(-.4, .2, 0), axe(S-E, (0, 0, 1))@rot(0, 0, 10), -1, None, True); epauliere(C, q(6.6, 9.2, 0), Rt@rot(0, 0, -14), 1); bloc(C, q(6.6, 6.4, 0), (4.2, 3.8, 5.0), CU2, Rt@rot(0, 0, 8)); [bloc(C, q(5.2+i*1.3, 3.6-.5*(i % 2), 1.6-i*1.2), (1.3, 3.0, .7), CU2, Rt) for i in range(3)]
    bloc(C, q(1.0, 5.2, 3.5), (2.5, 11.0, .9), CU2, Rt@rot(0, 0, -36)); bloc(C, q(1.0, 5.2, -3.9), (2.5, 11.0, .9), CU2, Rt@rot(0, 0, 36)); [bloc(C, q(.6, 5.6, 4.1)+Rt@V3(*d), e, FE2, Rt) for d, e in (((-1.3, 0, 0), (.7, 2.8, .7)), ((1.3, 0, 0), (.7, 2.8, .7)), ((0, 1.1, 0), (2.0, .7, .7)), ((0, -1.1, 0), (2.0, .7, .7)))]
    B = rot(-24, 10, 0); b = lambda x, y, z: V3(0, 3.0, -3.0)+B@V3(x, y, z); bloc(C, b(0, 2.0, -.2), (10.6, 2.2, 6.6), CU2, B); [bloc(C, b(0, 2.0, 3.4)+B@V3(*d), e, OR_, B) for d, e in (((-1.5, 0, 0), (.8, 3.2, .8)), ((1.5, 0, 0), (.8, 3.2, .8)), ((0, 1.2, 0), (2.4, .8, .8)), ((0, -1.2, 0), (2.4, .8, .8)))]; [bloc(C, b(x, -1.2-.3*(i % 3), 3.1-abs(x)*.12), (2.5, 4.6+i % 3*.9, .7), CU2, B@rot(-34, x*4, 0)) for i, x in enumerate((-4.2, -1.8, .7, 3.2, 5.2))]
    for s in "dg": S, K, F = J["jambe_"+s]; greve(C, K, F, (0, 1, .2), False, None)
    a, b2 = V3(-12.6, 1.2, 10.4), V3(-5.4, 1.2, 13.4); long_(C, a, b2, 1.9, (0, 1, 0), (2.5, 2.5)); bloc(C, a+(b2-a)*.28, (3.2, 2.0, 3.2), CU2, axe(b2-a, (0, 1, 0))); main_(C, b2+V3(.6, 0, .3), np.stack([-np.cross(un(b2-a), P0)*-1, un(b2-a), P0], 1), 10); [bloc(C, (x, .7, z), (1.5, 1.4, 1.5), OS2, (0, a_, 0)) for x, z, a_ in ((-1.0, 15.2, 20), (.6, 12.8, 44))]
# ------------------------------------------------------------------ l'ecriture
def taille(nom):
    C = Geant("squelette_"+nom, SEUL); C.res = {"roi": 2.35, "recroqueville": 3.2, "plastron": 3.2}.get(nom, 3.4); C.os("corps"); MORTS[nom][0](C); return C
def ecrire():
    """maillages/squelette_*.bin, au format des plantes (client/Vegetation, « maille ») ; l'image, 200 teintes."""
    from formes import ombre, unit
    for n in MORTS:
        C = jolie(taille(n)); h, w = C.atlas.shape[:2]; H = 512 if h > 256 else 256; assert h <= 512, (n, h); A = np.concatenate([C.atlas, np.tile(C.atlas[-1:], (H-h, 1, 1))]); o = [struct.pack(">4sii", b"MAIL", 1, 0)]; k = 0
        for _, P, uv in C.quads:
            N = un(np.cross(P[1]-P[0], P[2]-P[0])+np.cross(P[2]-P[0], P[3]-P[0]))
            if not np.isfinite(P).all() or not np.isfinite(N).all() or P[:, 1].max() < -.05: continue
            P = np.maximum(P, (-999, .02, -999)); p = P*U*(-1, 1, -1)+(.5, 0, .5); N = N*(-1, 1, -1); c = np.clip(ombre(N[None])[0]*.86+.14, 0, 1); k += 1; o.append(struct.pack(">BB", 0, 0))
            for i in range(4): o.append(struct.pack(">hhhHHBBBbbb", *np.clip(np.rint(p[i]*1024), -32767, 32767).astype(int), *np.clip(np.rint(uv[i]/(w, H)*4096), 0, 4096).astype(int), *([int(round(c*255))]*3), *np.rint(N*127).astype(int)))
        o[0] = struct.pack(">4sii", b"MAIL", 1, k); open(AS+f"maillages/squelette_{n}.bin", "wb").write(b"".join(o)); p = AS+f"textures/block/ville/squelette_{n}.png"; Image.fromarray(A).convert("RGB").quantize(160, method=0, dither=0).save(p, optimize=True); print(n, k, "facettes", w, H, os.path.getsize(p)//1024, "Ko")
def jolie(C):
    """Une image de 256 sur 512 au plus (les images des blocs vont par puissances de deux) : on taille plus gros s'il le faut."""
    C.ombre_(.70); C.range_(256); return C
def planche(chemin="/tmp/a/sq.png", noms=None, W=512, H=340, az=-28, el=26):
    noms = noms or list(MORTS); S = Image.new("RGB", (W*3, H*((len(noms)+2)//3)))
    for i, n in enumerate(noms):
        C = taille(n); jolie(C); P = np.concatenate([q for _, q, _ in C.quads]); print(n, len(C.Q), "facettes, image", C.atlas.shape[:2], "de", P.min(0).round(1), "a", P.max(0).round(1)); lo, hi = P.min(0), P.max(0); im = image([(C, (0, 0, 0))], W, H, (-28, -24, -34, -18, 150, -24, -30, 20, -22)[list(MORTS).index(n)], el, (lo+hi)/2-(0, .5, 0), ht=(36, 38, 42, 38, 42, 27, 46, 38, 38)[list(MORTS).index(n)]); S.paste(im, (W*(i % 3), H*(i//3)))
    S.save(chemin)
if __name__ == "__main__" and len(sys.argv) == 1: ecrire()
if __name__ == "__main__" and "--vue" in sys.argv: planche(noms=[a for a in sys.argv[1:] if a in MORTS] or None)
