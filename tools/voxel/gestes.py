"""Animations des modeles de metal de Kidd. Secondes ; rotations en degres, X negatif = penche en avant. Une fonction par geste : t -> (rotations, deplacements, tailles)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit"))
from anims import *
from pieces import RC_
V3 = lambda *v: np.array(v, float)
class G:
    """un geste en cours de calcul"""
    def __init__(s, t): s.t = t; s.r = {}; s.p = {}; s.s = {}
    def tourne(s, n, *v): s.r[n] = s.r.get(n, V3(0, 0, 0))+V3(*v)
    def bouge(s, n, *v): s.p[n] = s.p.get(n, V3(0, 0, 0))+V3(*v)
    def taille(s, n, *v): v = np.maximum(V3(*(v if len(v) == 3 else v*3)), .02); s.s[n] = s.s.get(n, V3(1, 1, 1))*v
    def arrive(s, P, graine):
        """les pieces arrivent en tournoyant et se verrouillent : (os, debut, fin, d'ou)"""
        R = np.random.RandomState(graine)
        for n, a, b, o in P:
            w = R.uniform(-1, 1, 3)*[170, 200, 150]; q = min(1, max(0, (s.t-a)/(b-a))); e = q*q*(2.2-1.2*q); o = V3(*o); s.bouge(n, *(o*(1-e)+np.cross(o, [0, 1, 0])*.45*sin(math.pi*q)*(1-e))); s.tourne(n, *(w*(1-e))); s.taille(n, sm(a, a+min(.1, (b-a)*.6), s.t))
    def part(s, noms, t0, t1, graine, force=60., haut=26., chute=190.):
        """l'aimant lache tout : chaque piece part de son cote, tombe et disparait"""
        R = np.random.RandomState(graine); u = max(0, s.t-t0)
        for n in noms: v = R.uniform(-1, 1, 3)*[force, 0, force]+[0, R.uniform(.2, 1)*haut, 0]; w = R.uniform(-1, 1, 3)*420; s.bouge(n, *(v*u-V3(0, chute*u*u, 0))); s.tourne(n, *(w*u)); u > 0 and s.taille(n, 1-sm(t0+(t1-t0)*.35, t1, s.t))
    def gerbe(s, n, t0, duree, S): u = (s.t-t0)/duree; s.taille(n, S*snap(u)*(1-.6*u*u) if 0 < u < 1 else .02)
    def fin(s): return s.r, s.p, s.s
D2 = (('right', 1), ('left', -1))
# ------------------------------------------------------------------ ferraille : chaque piece tourne a sa facon
TOURS = dict(boulon=(0, 0, 1080), ecrou=(720, 360, 0), engrenage=(-1080, 0, 0), cle=(-1080, 0, 0), scie=(-1440, 0, 0), vis=(0, 0, 1440), ressort=(-360, 0, 360), plaque=(720, 0, 360))
def vol(t):
    g = G(t)
    for i, (n, w) in enumerate(TOURS.items()): g.tourne(n, *(V3(*w)*t)); g.taille(f'arc_{n}', flick(t%1., i, .6))
    g.taille('ressort', 1, 1, 1+.22*sin(4*pi2*t)); return g.fin()
# ------------------------------------------------------------------ pistolets : tirs aux ticks 4, 6, 8... 20, a droite puis a gauche
TIRS = dict(right=(.2, .4, .6, .8, 1.), left=(.3, .5, .7, .9))
def salve(t):
    g = G(t)
    for d, s_ in D2:
        g.arrive([(f'arme_{d}', 0, .10, (8*s_, -20, 14)), (f'tube_{d}', .03, .16, (0, 0, -30)), (f'tremie_{d}', .05, .18, (0, 26, 4)), (f'roue_{d}', .05, .18, (-20*s_, 4, 8)), (f'bande_{d}', .08, .2, (0, -18, 4))], 3+s_)
        rec = sum(math.exp(-(t-a)/.045) for a in TIRS[d] if t >= a); feu = max([1-((t-a)/.1)**2 for a in TIRS[d] if 0 <= t-a < .1], default=0)
        g.bouge(f'tube_{d}', 0, 0, 4.2*rec); g.bouge(f'arme_{d}', 0, .5*rec, 2.*rec); g.tourne(f'arme_{d}', 5*rec, 0, 0); g.taille(f'feu_{d}', 3.6*feu); g.tourne(f'feu_{d}', 0, 0, 900*t); g.tourne(f'roue_{d}', -sum(80*sm(a, a+.09, t) for a in TIRS[d]), 0, 0); g.bouge(f'tremie_{d}', 0, .9*rec, 0); g.tourne(f'bande_{d}', 9*sin(17*t+s_)-10*rec, 0, 6*sin(13*t))
        for k, n in enumerate('ab'): g.taille(f'arc_{n}_{d}', flick(t, 3*k+s_, .75))
        g.part([f'arme_{d}'], 1.14, 1.5, 11+s_, 26, 14); g.part([f'tube_{d}', f'tremie_{d}', f'roue_{d}', f'bande_{d}'], 1.12, 1.5, 21+s_, 44, 34)
    return g.fin()
# ------------------------------------------------------------------ bras geant : arme a 0,38 s, impact a 0,50 s (tick 10)
def coup(t):
    g = G(t); g.arrive([('epaule', 0, .10, (12, 24, 10)), ('bras', .02, .13, (24, -8, 14)), ('coude', .04, .15, (-16, -22, 8)), ('avant_bras', .06, .18, (32, 16, 22)), ('poing', .09, .22, (18, -28, -34))], 8)
    k = float(kf([(0, 0), (.22, 0), (.38, -.10), (.5, 1, hit), (.78, .97), (1.0, 0)], t)); im = math.exp(-(t-.5)/.07) if t >= .5 else 0.
    g.bouge('gibson', .6*im*sin(80*t), .7*im*sin(95*t), float(kf([(0, 8), (.2, 10), (.38, 21), (.5, -4, hit), (.8, -2), (1.02, 9), (1.3, 9)], t))); g.tourne('gibson', float(kf([(0, 0), (.38, 5), (.5, -1, hit), (.6, 0)], t)), float(kf([(0, 0), (.2, -3), (.38, -11), (.5, 0, hit)], t)), 0)
    g.bouge('bras', 0, 0, -4*k); g.bouge('coude', 0, 0, -8*k); g.bouge('avant_bras', 0, 0, -26*k); g.bouge('poing', 0, 0, -46*k); g.tourne('poing', 0, 0, float(kf([(0, 0), (.22, 8), (.38, 48), (.5, 0, hit), (.62, -5), (.8, 0)], t))); g.tourne('doigts', float(kf([(0, 0), (.3, 8), (.5, -4, hit), (.7, 0)], t)), 0, 0)
    g.tourne('roue_coude', -1100*sm(.2, .62, t), 0, 0); g.tourne('roue_epaule', 700*sm(.1, .7, t), 0, 0); g.tourne('roue_bras', 1300*sm(.2, .7, t), 0, 0); f = sm(.26, .34, t)*(1-sm(.54, .7, t))
    for i, (d, s_) in enumerate(D2): z = 1+.25*sin(75*t+i); g.taille(f'flamme_{d}', 1.15*f, 1.15*f, 2.1*f*z)
    on = sm(.42, .5, t)*(1-sm(.9, 1., t)); lie = max(k, 0)
    for i, z in enumerate((-4.4, -10.2, -42.4, -47.2, -52.)): g.bouge(f'anneau_{i+1}', 0, 0, z*lie); g.taille(f'anneau_{i+1}', on*(1+.05*sin(40*t+i))); g.tourne(f'anneau_{i+1}', 0, 0, (260 if i%2 else -260)*t)
    for i, (z, l) in enumerate(((-29, 1.65), (-68, 1.8))): h = on*flick(t*2, i+4, .8); g.bouge(f'arc_{i+1}', 0, 0, z*lie); g.taille(f'arc_{i+1}', h, h, l*h); g.tourne(f'arc_{i+1}', 0, 0, 90*int(t*20))
    g.gerbe('eclat', .5, .32, 9.5); u = (t-.5)/.36; g.taille('choc', *((13*snap(u), 13*snap(u), 8*(1-u)) if 0 < u < 1 else (.02,))); g.part(['epaule', 'bras', 'coude', 'avant_bras', 'poing'], 1.0, 1.3, 5, 50, 40); return g.fin()
# ------------------------------------------------------------------ taureau
def reste(g, t, feu=1.):
    """ce qui tourne tout le temps"""
    g.tourne('coeur', 0, 0, 360*t/.5)
    for i, (d, s_) in enumerate(D2): z = 1+.3*sin(pi2*t/.25+i); g.taille(f'flamme_{d}', feu, feu, feu*1.5*z); g.taille(f'arc_corne_{d}', flick(t%.5, i+2, .7)); g.tourne(f'oreille_{d}', 0, 0, 10*s_*sin(pi2*t/.25)); g.taille(f'naseau_{d}', .7+.5*sin(pi2*t/.5+1), .7+.5*sin(pi2*t/.5+1), 1.2+.8*sin(pi2*t/.5+1))
def course(t):
    """grand galop, cornes baissees : une foulee toutes les 0,5 s"""
    g = G(t); w = pi2*t/.5; reste(g, t); g.bouge('corps', 0, 1.6+2.4*sin(w), 0); g.tourne('corps', -3-5.5*sin(w+.7), 0, 0); g.tourne('cou', -15+5*sin(w+1.4), 0, 0); g.tourne('tete', -13+4*sin(w+1.7), 0, 0); g.tourne('machoire', -5-4*sin(w), 0, 0); g.tourne('queue_1', -58+12*sin(w+.4), 0, 8*sin(w)); g.tourne('queue_2', -26+20*sin(w-.6), 0, 10*sin(w-.7))
    for d, s_ in D2:
        a = w+.42*s_; b = w+math.pi+.36*s_; g.tourne(f'cuisse_av_{d}', 6+40*sin(a), 0, 0); g.tourne(f'jambe_av_{d}', -34*(1+cos(a-.5)), 0, 0); g.tourne(f'sabot_av_{d}', 14*cos(a), 0, 0); g.tourne(f'cuisse_ar_{d}', -4+38*sin(b), 0, 0); g.tourne(f'jambe_ar_{d}', 24*(1+cos(b-.2)), 0, 0); g.tourne(f'sabot_ar_{d}', -20*cos(b), 0, 0); g.tourne(f'roue_av_{d}', -360*t/.5, 0, 0); g.tourne(f'roue_ar_{d}', -720*t/.5, 0, 0)
    g.taille('eclat', .02); return g.fin()
def monte(t):
    """la ferraille se rassemble en taureau, qui gratte le sol et baisse la tete"""
    g = G(t); P = [('corps', 0, .16, (0, -24, 0)), ('cou', .05, .22, (0, 12, -36)), ('tete', .09, .27, (0, 28, -34))]
    for d, s_ in D2: P += [(f'cuisse_ar_{d}', .04+.02*(s_ < 0), .21, (32*s_, -8, 18)), (f'cuisse_av_{d}', .07+.02*(s_ < 0), .25, (34*s_, -6, -16)), (f'jambe_ar_{d}', .1, .27, (18*s_, -12, 6)), (f'jambe_av_{d}', .12, .3, (18*s_, -12, -6)), (f'roue_av_{d}', .16, .33, (32*s_, 8, 0)), (f'roue_ar_{d}', .18, .35, (30*s_, 6, 6)), (f'corne_{d}', .22+.03*(s_ < 0), .4, (28*s_, 26, -18))]
    g.arrive(P+[('queue_1', .16, .34, (0, 12, 36)), ('coeur', .2, .36, (0, 0, -30))], 14); f = sm(.38, .46, t); reste(g, t, f)
    for d, s_ in D2: g.taille(f'naseau_{d}', sm(.42, .5, t))
    b = sm(.4, .6, t); g.tourne('cou', -15*b+16*sin(math.pi*sm(.34, .5, t)), 0, 0); g.tourne('tete', -13*b, 0, 0); g.tourne('cuisse_av_right', 34*sin(math.pi*sm(.38, .58, t)), 0, 0); g.tourne('jambe_av_right', -46*sin(math.pi*sm(.38, .58, t)), 0, 0); g.tourne('queue_1', -30*b, 0, 0); g.taille('eclat', .02); return g.fin()
MORCEAUX = ['cou', 'tete', 'corne_right', 'corne_left', 'cuisse_av_right', 'cuisse_av_left', 'cuisse_ar_right', 'cuisse_ar_left', 'jambe_av_right', 'jambe_av_left', 'jambe_ar_right', 'jambe_ar_left', 'roue_av_right', 'roue_av_left', 'roue_ar_right', 'roue_ar_left', 'queue_1', 'queue_2', 'coeur']
def eclate(t):
    """au bout de sa course, il se disloque"""
    g = G(t); g.gerbe('eclat', 0, .34, 11); g.part(MORCEAUX, 0, .7, 17, 62, 52, 170); g.bouge('corps', 0, -14*sm(.05, .55, t), -9*snap(min(1, t/.3))); g.tourne('corps', -16*sm(0, .4, t), 0, 14*sm(.1, .6, t)); g.taille('corps', 1-sm(.36, .7, t))
    for d, s_ in D2: g.taille(f'flamme_{d}', .02); g.taille(f'naseau_{d}', .02); g.taille(f'arc_corne_{d}', flick(t, 5+s_, .5))
    return g.fin()
# ------------------------------------------------------------------ aimant : il s'assemble, tire tout a lui (tick 5), puis lache
def attire(t):
    g = G(t); g.arrive([('culasse', 0, .14, (0, 8, 36)), ('branche_right', .03, .18, (36, 0, 0)), ('branche_left', .03, .18, (-36, 0, 0)), ('pole_right', .07, .22, (12, 0, -32)), ('pole_left', .07, .22, (-12, 0, -32)), ('reacteur', .07, .22, (0, 32, 0))], 23); v = sm(.2, .3, t)*(1-sm(1., 1.08, t)); R = np.random.RandomState(29)
    g.bouge('aimant', .3*v*sin(88*t), .3*v*sin(101*t), -2.2*v+1.*sin(9*t)*v); g.tourne('coeur', 0, 540*t, 0); g.taille('coeur', 1+.28*v*abs(sin(16*t)))
    for d, s_ in D2: g.tourne(f'roue_{d}', 0, 560*s_*t, 0)
    for i in range(3): g.taille(f'arc_{i+1}', v*flick(t*1.6, i, .75) if v > .1 else .02)
    for i in range(3):
        u = max([w for w in ((t-.16-.15*i-.45*j)/.42 for j in (0, 1)) if 0 < w < 1], default=None); g.taille(f'onde_{i+1}', *((13*(1-u)+1.9, 13*(1-u)+1.9, 7*sin(math.pi*u)**.6) if u else (.02,))); u and g.bouge(f'onde_{i+1}', 0, 0, -104*(1-u)**1.2)
    for i in range(10):
        n = f'debris_{i+1}'; o = V3(R.uniform(-34, 34), R.uniform(-18, 40), -62-R.uniform(0, 66)); w = R.uniform(-1, 1, 3)*600; a = .16+.03*i; b = .42+.055*i; q = min(1, max(0, (t-a)/(b-a))); e = q*q*q; g.bouge(n, *(o*(1-e))); g.tourne(n, *(w*(1-q))); g.taille(n, sm(a, a+.06, t))
    g.part(['culasse', 'branche_right', 'branche_left', 'pole_right', 'pole_left', 'reacteur']+[f'debris_{i+1}' for i in range(10)], 1.06, 1.4, 31, 46, 30); return g.fin()
# ------------------------------------------------------------------ couronne : elle se referme, puis tout part (tick 5)
def repousse(t):
    g = G(t); u = max(0, (t-.25)/.5); e = snap(min(1, u)); d = 28*(1-sm(0, .17, t))-2.4*sm(.17, .24, t)*(1-sm(.24, .27, t))+110*e; g.tourne('couronne', 0, -150*(1-sm(0, .2, t))+70*e, 0)
    for k in range(8): a = math.radians(45*k); n = f'seg_{k+1}'; g.bouge(n, d*sin(a), 9*sin(math.pi*min(1, u))*(1 if k%2 else .4)-10*u*u, -d*cos(a)); g.tourne(n, *(V3(*((-1)**k*150*cos(a), 0, (-1)**k*150*sin(a)))*e)); g.taille(n, sm(0, .1, t)*(1-sm(.52, .78, t)))
    for i in (1, 2): g.taille(f'arcs_{i}', flick(t*2, i, .8) if .06 < t < .27 else .02)
    for i in range(3): q = (t-.25-.07*i)/.55; g.taille(f'onde_{i+1}', *((.02+(47-5*i)*snap(q), 11*(1-q), .02+(47-5*i)*snap(q)) if 0 < q < 1 else (.02,))); g.bouge(f'onde_{i+1}', 0, (-14, -2, -8)[i], 0); g.tourne(f'onde_{i+1}', 0, 80*(-1)**i*max(q, 0), 0)
    g.gerbe('eclat', .25, .36, 11); return g.fin()
GESTES = dict(magnet_scrap=lambda: dict(vol=anime(1., True, vol)), magnet_pistols=lambda: dict(salve=anime(1.5, False, salve, 40)), magnet_gibson=lambda: dict(coup=anime(1.3, False, coup, 40)), magnet_bull=lambda: dict(assemble=anime(.6, False, monte, 40), course=anime(.5, True, course, 32), eclate=anime(.7, False, eclate, 30)), magnet_horseshoe=lambda: dict(attire=anime(1.4, False, attire, 40)), magnet_crown=lambda: dict(repousse=anime(1.2, False, repousse, 40)))
