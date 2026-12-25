"""Les gestes du Predateur Jurassique : repos, marche, course, morsure, coup de queue, charge et transformation ; puis ceux de ses grandes attaques (JuraWild).

Degres ; X negatif = penche en avant pour le corps, tete levee si X est positif, queue levee si X est negatif. Les pieds sont places par le solveur de rig.py.
"""
from predateur import *
from rig import Rig, lisse, vire, mele
OSSATURE = J(); squelette(OSSATURE)
class Bete:
    """une animation : pose(t) decrit le corps, le solveur fait le reste"""
    def __init__(s, pose): s.rg = Rig(OSSATURE); s.pose = pose
    def __call__(s, t):
        e = dict(racine=(0, 0, 0), racine_p=(0, 0, 0), bassin=(0, 0, 0), bassin_p=(0, 0, 0), ventre=(0, 0, 0), poitrine=(0, 0, 0), cou1=(0, 0, 0), cou2=(0, 0, 0), tete=(0, 0, 0), gueule=18., langue=0., queue=[(0, 0, 0)]*6, pieds={}, bras={}, doigts=0., taille=None); e.update(s.pose(t)); g = s.rg; g.debut()
        g.mets('predateur', D=e['racine'], P=e['racine_p']); g.mets('bassin', D=e['bassin'], P=e['bassin_p'])
        for n, k in (('ventre', 'ventre'), ('poitrine', 'poitrine'), ('cou_1', 'cou1'), ('cou_2', 'cou2'), ('tete', 'tete')): g.mets(n, D=e[k])
        g.mets('machoire', D=(e['gueule'], 0, 0)); g.mets('langue', D=(e['langue'], 0, 0))
        for i, q in enumerate(e['queue']): g.mets(f'queue_{i+1}', D=q)
        G0, X0 = g.R['predateur'], g.X['predateur']
        for c, s_ in D2:
            m = V(s_, 1, 1); dx, dy, dz, pas = e['pieds'].get(c, (0, 0, 0, 0)); F_ = BALLE*m+V(dx*s_, dy, dz); A_ = F_+rx(pas)@((CHEVILLE-BALLE)*m); g.jambe(c, X0+G0@A_, G0@V(.32*s_, .1, -1), G0@rx(pas)); g.mets('orteils_'+c, D=(max(0, -pas)*.9, 0, 0))
            h, a, p_ = e['bras'].get(c, ((0, 0, 0), (0, 0, 0), (0, 0, 0))); g.mets('bras_'+c, D=h); g.mets('avant_bras_'+c, D=a); g.mets('main_'+c, D=p_)
            for i in range(3): g.mets(f'doigt{i+1}_{c}', D=(e['doigts'], 0, (i-1)*-.25*e['doigts']*s_))
        if e['taille'] is not None: g.ech['predateur'] = V(*([e['taille']]*3))
        return g.fin(OSSATURE.order[1:] if not np.any(np.abs(np.array(e['racine']+e['racine_p'])) > 1e-6) and not getattr(s, 'tourne', False) else OSSATURE.order)
def ondule(w, y=5., x=1.5, d=.75, base=0.): return [(base/6+x*sin(2*w-d*i), y*(.55+.17*i)*sin(w-d*i), 0) for i in range(6)]
def paire(h, a=(0, 0, 0), p_=(0, 0, 0)): return {c: ((h[0], h[1]*s, h[2]*s), (a[0], a[1]*s, a[2]*s), (p_[0], p_[1]*s, p_[2]*s)) for c, s in D2}
def repos(t):
    w = pi2*t/4; b = paire((2.5*sin(2*w), 0, 1.5*sin(2*w+1)), (3*sin(2*w+.8), 0, 0), (5*sin(2*w+1.6), 0, 0))
    return dict(bassin_p=(.35*sin(w), -.35+.35*cos(2*w), 0), bassin=(0, 1.2*sin(w), .9*sin(w)), ventre=(.6*sin(2*w), 0, 0), poitrine=(1.3*sin(2*w+.3), -1.2*sin(w), 0), cou1=(-1.4*sin(2*w+.6), 2.5*sin(w+.4), 0), cou2=(-1.2*sin(2*w+1), 3.5*sin(w+.2), 0), tete=(1.8*sin(2*w+1.2), 4*sin(w), 1.5*sin(w+.8)), gueule=20+5*sin(2*w+1), langue=4*sin(4*w), queue=ondule(w), bras=b, doigts=3*sin(2*w))
def pied_cycle(p, S, appui, leve, pousse=36., pointe=54.):
    """un pas : l'appui recule, la patte passe devant ; rend (0, hauteur, avance, angle du pied)"""
    p %= 1
    if p < appui: q = p/appui; return (0, 0, -S/2+S*q, -pousse*lisse(.70, 1, q))
    q = (p-appui)/(1-appui); e = lisse(0, 1, q); return (-.6*sin(math.pi*q), leve*sin(math.pi*min(1, q*1.04))**.9+2.0*(1-q)*lisse(0, .1, q)*(1-q), S/2-S*e, float(kf([(0, -pousse), (.30, -pointe), (.72, 16), (1, 0)], q)))
def marche(t):
    u = t/1.2; w = pi2*u; P_ = {c: pied_cycle(u+(0 if s > 0 else .5), 23, .60, 5.6) for c, s in D2}; b = {c: ((7*sin(w)*s, 0, 1.5*s), (-4+5*sin(w+.6)*s, 0, 0), (6*sin(w+1)*s, 0, 0)) for c, s in D2}
    return dict(bassin_p=(-1.1*sin(w), -1.0+.95*cos(2*w+.5), 0), bassin=(-1.5+1.2*sin(2*w), 4.5*cos(w), 2.6*sin(w)), ventre=(.8*sin(2*w+.5), -2.5*cos(w), -1.2*sin(w)), poitrine=(1.*sin(2*w+1), -2.5*cos(w), -1.2*sin(w)), cou1=(1.6*sin(2*w+1.4), -1.*cos(w), 0), cou2=(1.4*sin(2*w+1.9), 0, 0), tete=(-2.6*sin(2*w+1.2), .8*cos(w), 0), gueule=22+3*sin(2*w), queue=[(1.2*sin(2*w-.6*i), (3.2+.9*i)*sin(w+1.4-.75*i), 0) for i in range(6)], pieds=P_, bras=b)
def course(t, L=.62, tete_basse=0.):
    u = t/L; w = pi2*u; k = tete_basse; P_ = {c: pied_cycle(u+(0 if s > 0 else .5), 29, .40, 9.5, 46, 70) for c, s in D2}; b = {c: ((-14-26*k+9*sin(w)*s, 0, (4+7*k)*s), (-10+10*k+6*sin(w+.6)*s, 0, 0), (8+14*k, 0, 0)) for c, s in D2}
    return dict(bassin_p=(-1.*sin(w), -2.4-1.2*k+2.1*cos(2*w+2.2), -1.5), bassin=(-11-5*k+2.2*sin(2*w+.4), 5*cos(w), 3*sin(w)), ventre=(-3-3*k+1.4*sin(2*w+1), -3*cos(w), -1.5*sin(w)), poitrine=(-2-4*k+1.6*sin(2*w+1.5), -3*cos(w), -1.5*sin(w)), cou1=(4-6*k+2*sin(2*w+2), 0, 0), cou2=(5-2*k+1.6*sin(2*w+2.5), 0, 0), tete=(6+7*k-3.4*sin(2*w+1.6), 1*cos(w), 0), gueule=(12-24*k)+4*sin(2*w), queue=[((3.4, 2.2, 1, 0, -.5, -1)[i]+1.6*sin(2*w-.7*i), (2.6+.9*i)*sin(w+1.4-.8*i), 0) for i in range(6)], pieds=P_, bras=b, doigts=10*k)
def charge(t): return course(t, .5, 1.)
K0 = lambda *k: (lambda t: np.array(kf(list(k), t), float))
def morsure(t):
    """il se ramasse, puis la gueule claque a 0,36 s (tick 7) et secoue sa proie"""
    av = float(kf([(0, 0), (.20, 5), (.36, -13, hit), (.50, -11), (.68, -10), (.9, 0)], t)); bas = float(kf([(0, 0), (.20, -2.6), (.36, -3.4, hit), (.68, -3), (.9, 0)], t)); corps_ = float(kf([(0, 0), (.20, 9), (.36, -13, hit), (.68, -11), (.9, 0)], t)); cou = float(kf([(0, 0), (.20, 13), (.36, -9, hit), (.68, -7), (.9, 0)], t)); g = float(kf([(0, 18), (.18, -15), (.30, -17), (.37, 35, hit), (.66, 34), (.76, 8), (.9, 18)], t)); s_ = sin((t-.40)*36)*lisse(.40, .46, t)*(1-lisse(.60, .70, t))
    a = float(kf([(0, 0), (.20, -26), (.36, 30, hit), (.68, 24), (.9, 0)], t)); return dict(bassin_p=(0, bas, av), bassin=(corps_*.5, 0, 0), ventre=(corps_*.35, 3*s_, 0), poitrine=(corps_*.4, 5*s_, 0), cou1=(cou, 9*s_, 0), cou2=(cou*.8, 10*s_, 4*s_), tete=(cou*.35, 13*s_, 9*s_), gueule=g, langue=-g*.3, queue=[(-corps_*.35, -8*s_*(i > 1), 0) for i in range(6)], bras=paire((a*.8, 0, 6*lisse(0, .2, t)*(1-lisse(.7, .9, t))), (a*.5, 0, 0), (-a*.4, 0, 0)), doigts=float(kf([(0, 0), (.2, -16), (.38, 22), (.7, 18), (.9, 0)], t)))
def queue_(t):
    """il s'arme, puis tourne sur lui-meme : la queue balaie tout autour entre 0,26 et 0,60 s"""
    bas = float(kf([(0, 0), (.18, -4.2), (.40, -2.2), (.66, -3.6), (.95, 0)], t)); fou = float(kf([(0, 0), (.20, -13), (.32, 13), (.55, 15), (.70, -9), (.82, 3), (.95, 0)], t)); lev = float(kf([(0, 0), (.2, -3), (.4, 4.6), (.62, 3.6), (.95, 0)], t)); ecart = 1-abs(2*min(1, max(0, (t-.2)/.45))-1); P_ = {c: (-2.4*ecart, 1.6*ecart*(.5+.5*sin(18*t+(0 if s > 0 else math.pi))), 0, -14*ecart) for c, s in D2}
    return dict(racine=(0, tour(t), 0), bassin_p=(0, bas, 0), bassin=(-5*ecart, 0, float(kf([(0, 0), (.2, -5), (.4, 7), (.66, 3), (.95, 0)], t))), ventre=(0, -fou*.45, 0), poitrine=(0, -fou*.5, 0), cou1=(0, -fou*.6, 0), cou2=(0, -fou*.5, 0), tete=(0, -fou*.3, 0), gueule=float(kf([(0, 18), (.2, 6), (.4, -8), (.7, 10), (.95, 18)], t)), queue=[(lev*(1 if i < 3 else .4), fou*(.75+.12*i), 0) for i in range(6)], pieds=P_, bras=paire((-16*ecart, 0, 12*ecart), (-10*ecart, 0, 0), (0, 0, 0)))
queue_.tourne = True
def transforme(t):
    """il surgit tout petit de la lumiere, se deploie, rugit (0,55 a 1,2 s), puis se pose"""
    q = min(1, t/.50); taille = .42+.58*(1-(1-q)**2.4)+.05*sin(math.pi*min(1, max(0, (t-.38)/.3))); bloc = 1-lisse(.10, .50, t); cri = lisse(.52, .70, t)*(1-lisse(1.18, 1.45, t)); tr = cri*sin(t*70); dep = lisse(.30, .62, t)*(1-lisse(1.15, 1.5, t))
    return dict(taille=taille, bassin_p=(0, -5.5*bloc-1.2*cri, 1.5*cri), bassin=(-9*bloc+5*cri, 0, 0), ventre=(-8*bloc+4*cri, .6*tr, 0), poitrine=(-9*bloc+6*cri, .8*tr, 0), cou1=(-11*bloc+7*cri, 1*tr, 0), cou2=(-9*bloc+7*cri, 1.2*tr, 0), tete=(-10*bloc+7*cri, 1.5*tr, 1*tr), gueule=18+14*bloc-31*cri, langue=9*cri+2*tr, queue=[(5*bloc-3.4*cri*(i > 1), 24*bloc*(1 if i > 0 else .4)+5*cri*sin(9*t-.8*i), 0) for i in range(6)], bras=paire((24*bloc-20*dep, 0, -6*bloc+20*dep), (24*bloc-16*dep, 0, 0), (-10*dep, 0, 0)), doigts=16*bloc-22*dep)
# ------------------------------------------------------------------ les grandes attaques
def rugit(t):
    """il prend son souffle, puis rugit droit devant (0,40 a 1,45 s), tout le corps tendu"""
    ar = lisse(0, .30, t)*(1-lisse(.32, .42, t)); cri = lisse(.32, .44, t)*(1-lisse(1.42, 1.72, t)); tr = cri*sin(t*74); lent = cri*sin(t*10)
    return dict(bassin_p=(0, -1.4*ar-1.8*cri, 3.0*ar-2.6*cri), bassin=(8*ar-7*cri, 0, 0), ventre=(6*ar-4*cri, .5*tr, 0), poitrine=(8*ar-5*cri, .8*tr+2*lent, 0), cou1=(13*ar-9*cri, 1.2*tr+2*lent, 0), cou2=(11*ar-7*cri, 1.4*tr+2*lent, 0), tete=(6*ar+14*cri, 1.8*tr, 1.4*tr), gueule=18+10*ar-35*cri, langue=9*cri+3*tr,
        queue=[((-3.4 if i < 3 else -1.4)*cri+2*ar, 5*cri*sin(9*t-.8*i), 0) for i in range(6)], bras=paire((14*ar-24*cri, 0, 26*cri), (10*ar-22*cri, 0, 0), (-14*cri, 0, 0)), doigts=12*ar-22*cri)
def griffe(t):
    """le buste s'arme a droite, le bras droit leve, puis tout se detend : les griffes lacerent a 0,35 s (tick 7)"""
    v = float(kf([(0, 0), (.24, -1), (.35, 1, hit), (.52, 1.1), (.9, 0)], t)); lev = float(kf([(0, 0), (.24, 1), (.35, -.3, hit), (.52, -.4), (.9, 0)], t)); av = float(kf([(0, 0), (.24, 4), (.35, -9, hit), (.52, -8), (.9, 0)], t)); g_ = float(kf([(0, 18), (.22, -8), (.52, -14), (.9, 18)], t))
    return dict(bassin_p=(0, -1.6*abs(v), av), bassin=(-3-5*max(v, 0), 9*v, 0) if t < .9 else (0, 0, 0), ventre=(-3*max(v, 0), 10*v, 0), poitrine=(4*lev-6*max(v, 0), 14*v, -7*v), cou1=(5*lev, -9*v, 0), cou2=(4*lev, -8*v, 0), tete=(4*lev, -7*v, 0), gueule=g_, queue=[(-2*max(v, 0), -7*v*(.6+.15*i), 0) for i in range(6)],
        bras=dict(right=((46*lev+58*max(v, 0), 0, 34*lev-26*max(v, 0)), (-34*lev+30*max(v, 0), 0, 0), (26*lev-20*max(v, 0), 0, 0)), left=((18*max(v, 0), 0, -10*lev), (8*max(v, 0), 0, 0), (0, 0, 0))), doigts=-24*lev+6*max(v, 0))
def saute(t):
    """il se ramasse, bondit a 0,30 s, puis plane, les pattes repliees, pret a tout ecraser"""
    r = lisse(0, .22, t)*(1-lisse(.28, .36, t)); a = lisse(.30, .44, t); f = sin(9*t)*a; P_ = {c: (0, 7.5*a, (3.5 if s > 0 else -1.5)*a, 22*a) for c, s in D2}
    return dict(bassin_p=(0, -7.6*r+3*a, 1.6*r), bassin=(-9*r+9*a, 0, 0), ventre=(-7*r+4*a, 0, 0), poitrine=(-7*r+5*a, 0, 0), cou1=(9*r-3*a, 0, 0), cou2=(7*r-4*a, 0, 0), tete=(6*r-10*a, 0, 0), gueule=18-26*a, queue=[(3*r-5.5*a*(i < 3)+1.5*f, 4*f, 0) for i in range(6)], pieds=P_, bras=paire((-24*r+34*a, 0, 26*a), (-12*r+6*a, 0, 0), (10*a, 0, 0)), doigts=-18*a)
def retombe(t):
    """le choc : il s'ecrase sur ses pattes, tout le corps encaisse, puis il se redresse"""
    k = float(kf([(0, .55), (.07, 1, hit), (.30, .82), (.8, 0)], t)); s_ = math.exp(-t/.16)*sin(46*t); return dict(bassin_p=(0, -8.6*k+.6*s_, -1.2*k), bassin=(-11*k, 0, 1.2*s_), ventre=(-8*k, 0, 0), poitrine=(-7*k, 1.5*s_, 0), cou1=(8*k, 0, 0), cou2=(9*k, 0, 0), tete=(9*k+2*s_, 0, 2*s_), gueule=18-32*k, queue=[((2.4 if i < 3 else -3)*k+1.6*s_, 0, 0) for i in range(6)],
        pieds={c: (3*k, 0, 0, 0) for c, s in D2}, bras=paire((-26*k, 0, 34*k), (-14*k, 0, 0), (-10*k, 0, 0)), doigts=-16*k)
def tape(t):
    """il leve la patte droite, puis l'abat a 0,45 s (tick 9) en grondant : ce qui dort sous terre se reveille"""
    l_ = float(kf([(0, 0), (.32, 1), (.45, 0, hit), (1.1, 0)], t)); c_ = lisse(.40, .48, t)*(1-lisse(.8, 1.1, t)); s_ = math.exp(-max(0, t-.45)/.14)*sin(48*(t-.45))*(t > .45); return dict(bassin_p=(-4.4*l_, -.8*l_-3.4*c_+.6*s_, 1.4*l_-1.4*c_), bassin=(5*l_-8*c_, 0, -7*l_), ventre=(3*l_-5*c_, 0, 2*l_), poitrine=(5*l_-6*c_, 0, 3*l_), cou1=(7*l_-2*c_, 0, 0), cou2=(6*l_, 0, 0), tete=(5*l_+8*c_+2*s_, 0, 2*s_), gueule=18-12*l_-32*c_, queue=[(-2.6*c_+1.6*s_, 5*l_*(i > 1), 0) for i in range(6)],
        pieds=dict(right=(0, 15*l_, 5*l_, 14*l_)), bras=paire((22*l_-22*c_, 0, 14*l_+24*c_), (-10*c_, 0, 0), (0, 0, 0)), doigts=-16*c_)
def ciel(t):
    """la tete vers le ciel, il appelle (0,40 a 1,35 s)"""
    ar = lisse(0, .26, t)*(1-lisse(.30, .42, t)); cri = lisse(.28, .44, t)*(1-lisse(1.32, 1.66, t)); tr = cri*sin(t*70); lent = cri*sin(t*8); return dict(bassin_p=(0, -4.*ar-1.4*cri, 1.2*cri), bassin=(-7*ar+9*cri, 0, 0), ventre=(-5*ar+7*cri, .5*tr, 0), poitrine=(-6*ar+9*cri, .8*tr, 0), cou1=(-6*ar+14*cri, tr+3*lent, 0), cou2=(-5*ar+12*cri, tr+3*lent, 0), tete=(-4*ar+16*cri, 1.6*tr, tr), gueule=18+8*ar-37*cri, langue=10*cri+3*tr,
        queue=[((3.4 if i < 3 else 1.)*ar-(2.2 if i < 3 else -1.5)*cri, 5*lent, 0) for i in range(6)], bras=paire((-16*ar-18*cri, 0, 32*cri), (-16*cri, 0, 0), (-12*cri, 0, 0)), doigts=-22*cri)
def bete(f, L, loop, fps): b = Bete(f); b.tourne = getattr(f, 'tourne', False); return anime(L, loop, b, fps)
GESTES_J = lambda: dict(repos=bete(repos, 4., True, 20), marche=bete(marche, 1.2, True, 30), course=bete(course, .62, True, 50), charge=bete(charge, .5, True, 50), morsure=bete(morsure, .9, False, 40), queue=bete(queue_, .95, False, 50), transforme=bete(transforme, 1.55, False, 40),
    rugit=bete(rugit, 1.8, False, 40), griffe=bete(griffe, .9, False, 40), saute=bete(saute, 1.6, False, 20), retombe=bete(retombe, .8, False, 40), tape=bete(tape, 1.1, False, 40), ciel=bete(ciel, 1.7, False, 40))
# les effets et l'hybride ont leur propre fichier
from predateur_effets import EFFETS_J
MODELES = dict(jurassic_beast=(predateur, 1024, GESTES_J, .55), **EFFETS_J)
