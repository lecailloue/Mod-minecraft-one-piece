"""Animations des ames de Brook (modeles : ames.py). Secondes ; X negatif = penche en avant ; pour le titan, on dit ou vont les mains et le solveur (rig.py) trouve les bras."""
from ames import *
from rig import Rig, mele
from titan_gestes import cles, change
snap = lambda q: 1-(1-min(1., max(0., q)))**3                          # part vite, se pose (et y reste)
TAU = 2*math.pi; o_ = lambda t, L, k=1, ph=0.: math.sin(TAU*k*t/L+ph)
def langues(g, noms, t, L, a=5., b=12., h=.12, k=2):
    """les langues de feu ondulent : la base un peu, la pointe beaucoup, en retard"""
    for i, n in enumerate(noms): p = 1.7*i; g.tourne(n, .6*a*o_(t, L, k, p+1), 0, a*o_(t, L, k, p)); g.tourne(n+'_b', .6*b*o_(t, L, k, p+.1), 0, b*o_(t, L, k, p-.9)); g.taille(n, 1+.35*h*o_(t, L, k+1, p), 1+h*o_(t, L, k+1, 2.1*i), 1)
# ------------------------------------------------------------------ l'ame errante
def ame_flotte(t):
    g = G(t); L = 3.; g.bouge('ame', 0, .9*o_(t, L), 0); g.tourne('crane', 2.2*o_(t, L, 1, .6), 3*o_(t, L, 1, 2), 2.4*o_(t, L, 1, 1)); g.tourne('aura', 0, 0, 2*o_(t, L, 1, .4)); langues(g, ['feu_'+n for n in FLAMMES], t, L); u = t/L; g.taille('arc', max(.02, sin(math.pi*u)**2)); g.bouge('arc', 0, 3*u-1, 0)
    for i in range(7): g.tourne(f'queue_{i+1}', 3*o_(t, L, 1, -.5*i), 0, (2.5+.9*i)*o_(t, L, 1, -.6*i))
    for i in range(4): n = f'follet_{i+1}'; g.bouge(n, 1.4*o_(t, L, 1, i), 2.2*o_(t, L, 1, 2*i+1), 1.4*o_(t, L, 1, i+1.6)); g.taille(n, 1+.05*o_(t, L, 4, i), 1+.13*o_(t, L, 5, 2*i), 1); g.tourne(n, 0, 0, 7*o_(t, L, 2, i))
    for i in range(12): v = (u+.618*i)%1; n = f'pixel_{i+1}'; g.bouge(n, 0, 10*v-4, 0); g.taille(n, max(.02, sin(math.pi*v))); g.tourne(n, 0, 90*v, 0)
    return g.fin()
def ame_file(t):
    """elle avance : la queue et les flammes trainent derriere (a doser avec la vitesse)"""
    g = G(t); g.tourne('crane', -7, 0, 0); [g.tourne(f'queue_{i+1}', -13+.8*i, 0, 0) for i in range(7)]; [(g.tourne('feu_'+n, 14, 0, 0), g.tourne('feu_'+n+'_b', 16, 0, 0)) for n in FLAMMES]; return g.fin()
def feu_brule(t):
    g = G(t); L = .8; g.taille('follet', 1-.05*o_(t, L), 1+.13*o_(t, L), 1-.05*o_(t, L)); g.tourne('follet', 4*o_(t, L, 1, 1.4), 0, 6*o_(t, L, 1, 2.6))
    for i in range(5): v = (t/L+.4*i)%1; g.bouge(f'braise_{i+1}', .9*sin(6*v+i), 7*v, .9*cos(6*v+i)); g.taille(f'braise_{i+1}', max(.02, sin(math.pi*v)**.7))
    return g.fin()
# ------------------------------------------------------------------ coup glace, .5 s
def coupe(t):
    g = G(t); fin = 1-sm(.36, .5, t); g.taille('coeur', max(.02, 1.25*snap(t/.08)*(1-sm(.10, .30, t)))); g.tourne('coeur', 0, 0, 160*t)
    for j, n in enumerate('ab'): a = .05*j; k = max(.02, snap((t-a)/.10)*fin) if t > a else .02; g.taille('lame_'+n, k*(1+.25*t), k*(1+.25*t), 1); g.tourne('lame_'+n, 0, 0, (-1)**j*(-16*(1-snap((t-a)/.12))+10*t))
    for i in range(9): n = f'eclat_{i+1}'; a = math.radians(40*i); v = 1-(1-min(1, t/.5))**2; g.bouge(n, 12*v*sin(a), 12*v*cos(a)-30*t*t, 0); g.taille(n, max(.02, snap(t/.09)*(1-sm(.24, .5, t))))
    R_ = np.random.RandomState(2)
    for i in range(10): v = R_.uniform(-1, 1, 3)*V(44, 40, 26); n = f'givre_{i+1}'; g.bouge(n, *(v*t-V(0, 90*t*t, 0))); g.tourne(n, 500*t, 300*t, 0); g.taille(n, max(.02, snap(t/.06)*(1-sm(.25, .5, t))))
    return g.fin()
# ------------------------------------------------------------------ tourbillon et eclat
def tourbillonne(t):
    g = G(t); L = 1.2; g.tourne('tourbillon', 0, 360*t/L, 0); g.tourne('sol', 0, -720*t/L, 0); langues(g, [f'gerbe_{i+1}' for i in range(8)], t, L, 5, 12, .16, 1)
    for i in range(3): g.taille(f'helice_{i+1}', 1+.05*o_(t, L, 1, i), 1+.08*o_(t, L, 1, 2.1*i), 1+.05*o_(t, L, 1, i))
    for i in range(14): v = (t/L+.618*i)%1; n = f'grain_{i+1}'; g.bouge(n, 0, 36*v, 0); g.taille(n, max(.02, sin(math.pi*v)))
    return g.fin()
def eclate(t):
    g = G(t); u = t/.7; g.taille('eclat_coeur', max(.02, 1.2*snap(t/.10)*(1-sm(.16, .62, t)))); g.tourne('eclat_coeur', 0, 60*t, 40*t); R_ = np.random.RandomState(5)
    for i in range(18): a = .012*(i%5); g.taille(f'rayon_{i+1}', max(.02, (snap((t-a)/.12) if t > a else 0)*(1+.35*u)*(1-sm(.22+.02*(i%4), .66, t))))
    for i in range(12): v = norm(R_.normal(size=3))*30; n = f'pixel_{i+1}'; q = 1-(1-u)**2; g.bouge(n, *(v*q)); g.tourne(n, 400*t, 300*t, 0); g.taille(n, max(.02, 1-sm(.35, .7, t)))
    return g.fin()
def coule(t): g = G(t); [(g.bouge(f'maillon_p{i+1}', 0, 0, -8*((t+.5*i)%1)+3+3*i), g.taille(f'maillon_p{i+1}', max(.02, sin(math.pi*((t+.5*i)%1))))) for i in range(2)]; return g.fin()
# ------------------------------------------------------------------ effets du titan
def invoque(t):
    g = G(t); L = 1.7; k = max(.02, snap(t/.22)*(1-sm(1.45, 1.7, t))); g.taille('cercle', k, 1, k); g.tourne('cercle', 0, 70*t, 0); g.taille('cercle_lueur', max(.02, .75+.25*sin(9*t)), 1, max(.02, .75+.25*sin(9*t)))
    for i in range(20): a = .10+.035*((i*7)%20); d = .55+.03*(i%6); u = (t-a)/d; q = snap(u/.35)*(1-sm(.55, 1, u)) if 0 < u < 1 else 0; n = f'pilier_{i+1}'; g.taille(n, max(.02, min(1, 1.6*q)), max(.02, q*(1+.3*max(0, u))), max(.02, min(1, 1.6*q))); g.bouge(n, 0, 10*max(0, min(1, u)), 0)
    for i in range(10): v = (t/.85+.618*i)%1; n = f'braise_{i+1}'; g.bouge(n, 0, 46*v, 0); g.tourne(n, 200*v, 160*v, 0); g.taille(n, max(.02, sin(math.pi*v)*(1-sm(1.3, 1.7, t))))
    return g.fin()
def balaie(t):
    g = G(t); u = t/.5; g.tourne('balayage', 0, -64*(1-snap(t/.22))+14*u, 0)
    for i in range(5): a = .012*i; k = max(.02, (.72+.28*snap((t-a)/.14))*(1-sm(.30+.02*i, .5, t))) if t > a else .02; g.taille(f'griffe_{i+1}', k, 1, k)
    for i in range(16): n = f'copeau_{i+1}'; a = math.radians(88-9.4*i); g.bouge(n, 12*u*sin(a), 9*u-22*u*u, -12*u*cos(a)); g.taille(n, max(.02, snap(t/.08)*(1-sm(.22, .48, t))))
    return g.fin()
def flambe(t): g = G(t); langues(g, [f'flamme_{i+1}' for i in range(5)], t, .8, 5, 13, .16, 1); return g.fin()
# ------------------------------------------------------------------ le titan
AURAS = [f'aura_{i+1}_{c}' for c in ('right', 'left') for i in range(8)]+[f'dorsale_{i+1}' for i in range(4)]+[f'lueur_{i+1}_{c}' for c in ('right', 'left') for i in range(3)]; PICS = [f'pic_{i+1}' for i in range(8)]; ECL = [f'eclat_{i+1}' for i in range(8)]
def titan_flotte(t):
    g = G(t); L = 3.; langues(g, AURAS, t, L, 5, 13, .13); langues(g, PICS, t, L, 6, 15, .14, 3); langues(g, ECL, t, L, 6, 12, .18, 3); g.taille('coeur', 1+.09*o_(t, L, 2)+.04*o_(t, L, 5)); g.bouge('titan', 0, 1.1*o_(t, L), 0); g.tourne('poitrine', 1.4*o_(t, L, 1, .5), 0, 0); g.tourne('tete', -1.2*o_(t, L, 1, .1), 3*o_(t, L, 1, 1), 0)
    for i in range(6): g.tourne(f'fumee_{i+1}', 3*o_(t, L, 1, -.7*i), 0, (3+i)*o_(t, L, 1, -.8*i))
    for c, s in D2:
        g.tourne('bras_'+c, 1.6*o_(t, L, 1, .4*s), 0, 1.4*o_(t, L, 1, 1))
        for i, n in enumerate(DOIGTS): [g.tourne(f'{n}_{k+1}_{c}', 0, 0, s*3.2*o_(t, L, 2, .6*i+.5*k)) for k in range(3)]
    return g.fin()
def repos():
    e = dict(titan=V(0, 0, 0), titan_d=V(0, 0, 0), buste=V(0, 0, 0), poitrine=V(0, 0, 0), cou_1=V(0, 0, 0), cou_2=V(0, 0, 0), tete=V(0, 0, 0), aura=V(1, 1, 1))
    for c, s in D2: e.update({'poignet_'+c: POIGNET*V(s, 1, 1), 'coude_'+c: V(.12*s, -1, .2), 'main_'+c: I3, 'ferme_'+c: V(0, 0, 0)})
    return e
def pose(**k):
    """les cles sans cote valent pour les deux mains (donnees pour la droite)"""
    e = repos()
    for n, v in k.items():
        if n in ('poignet', 'coude', 'main', 'ferme'):
            for c, s in D2: e[f'{n}_{c}'] = (v if s > 0 else MX@v@MX) if np.shape(v) == (3, 3) else V(v, 0, 0) if np.ndim(v) == 0 else V(*v)*V(s, 1, 1)
        else: e[n] = v if np.shape(v) == (3, 3) else V(v, 0, 0) if np.ndim(v) == 0 and n.startswith('ferme') else V(v, v, v) if np.ndim(v) == 0 else V(*v)
    return e
CORPS_T = ['titan', 'buste', 'poitrine', 'cou_1', 'cou_2', 'tete']+[f'{n}_{c}' for c in ('right', 'left') for n in ['bras', 'avant_bras', 'main']+[f'{d}_{k+1}' for d in DOIGTS for k in range(3)]]
def applique(g, e):
    g.debut(); g.mets('titan', D=e['titan_d'], P=e['titan'])
    for n in ('buste', 'poitrine', 'cou_1', 'cou_2', 'tete'): g.mets(n, D=e[n])
    for c, s in D2:
        q = g.p['bras_'+c]; A_ = g.X[q]+g.R[q]@g.off['bras_'+c]; B_ = e['poignet_'+c]+e['titan']; d = B_-A_; L_ = np.linalg.norm(d); B_ = A_+d*min(1, 1.02*sum(g.L[c][:2])/L_); e = {**e, 'poignet_'+c: B_-e['titan']}
        g.bras(c, e['poignet_'+c]+e['titan'], e['coude_'+c], e['main_'+c]); f = e['ferme_'+c][0]
        for n in DOIGTS: [g.mets(f'{n}_{k+1}_{c}', D=(0, 0, s*f*(.6, 1, .8)[k]*(.5 if n == 'pouce' else 1))) for k in range(3)]
    for n in AURAS:
        if not n.startswith('lueur') and abs(e['aura'][0]-1) > 1e-3: g.ech[n] = tuple(e['aura'])
POING = repere(V(-.25, -.30, -.92), V(0, 1, 0)); SOL = repere(V(.35, -.12, -.93), V(-.93, 0, -.35))
P0 = repos(); N0 = dict(poignet=(9, 45, -17), coude=(1, -.7, .5), ferme=30., poitrine=(-12, 0, 0), tete=(-20, 0, 0), aura=.55)
INVOC = [(0, pose(titan=(0, -96, 0), **N0)), (.66, pose(titan=(0, 4, 0), **N0)), (.86, pose(titan=(0, 0, 0), **{**N0, 'poitrine': (-17, 0, 0), 'tete': (-24, 0, 0), 'aura': .7})), (1.06, pose(titan=(0, 5, 0), poignet=(48, 62, 7), poitrine=(13, 0, 0), cou_1=(5, 0, 0), tete=(12, 0, 0), ferme=-26., aura=1.5, coude=(.2, -1, .3))), (1.24, pose(titan=(0, 4, 0), poignet=(47, 61, 6), poitrine=(11, 0, 0), tete=(10, 0, 0), ferme=-20., aura=1.35)), (1.5, P0)]
CHARGE = pose(titan=(0, -5, 4), buste=(0, -9, 0), poitrine=(5, -27, 0), tete=(0, 28, 0), poignet_right=(41, 72, 19), coude_right=(.8, -.3, .7), main_right=fromE((14, -25, -12)), ferme_right=-14., poignet_left=(-33, 46, -17), coude_left=(-.6, -1, .2), aura=1.15)
FRAPPE = pose(titan=(0, -19, -9), buste=(-24, 14, 0), poitrine=(-20, 28, 0), tete=(30, -22, 0), poignet_right=(7, 20, -47), coude_right=(.9, -.2, .3), main_right=POING, ferme_right=-22., poignet_left=(-46, 52, 17), coude_left=(-.4, -1, .3), ferme_left=10., aura=1.35)
SUITE = pose(titan=(0, -18, -7), buste=(-20, 20, 0), poitrine=(-17, 36, 0), tete=(24, -34, 0), poignet_right=(-31, 24, -34), coude_right=(.9, -.2, -.3), main_right=repere(V(-.86, -.05, -.5), V(0, 1, 0)), ferme_right=-8., poignet_left=(-44, 48, 22), coude_left=(-.4, -1, .3), aura=1.2)
COUP = [(0, P0), (.46, CHARGE), (.66, change(CHARGE, poignet_right=V(43, 74, 21))), (.90, FRAPPE), (1.04, SUITE), (1.2, SUITE), (1.5, P0)]
LEVE = pose(titan=(0, 9, 2), poignet=(27, 88, 6), coude=(1, -.1, .3), main=fromE((16, 0, 0)), ferme=-20., poitrine=(13, 0, 0), cou_1=(4, 0, 0), tete=(10, 0, 0), aura=1.35)
ABAT = pose(titan=(0, -20, -5), buste=(-27, 0, 0), poitrine=(-25, 0, 0), cou_1=(8, 0, 0), tete=(26, 0, 0), poignet=(25, 28, -38), coude=(1, .1, .2), main=SOL, ferme=-34., aura=1.6)
VAGUE = [(0, P0), (.56, LEVE), (.80, change(LEVE, titan=V(0, 11, 3))), (1.0, ABAT), (1.26, change(ABAT, titan=V(0, -19, -5))), (1.7, P0)]
def gestes_titan(M):
    g = Rig(M); vif = lambda u: u*u*(3-2*u)
    def joue(L, K_, fps=15):
        g.prec = {}; return anime(L, False, lambda t: (applique(g, cles(K_, t)), g.fin(CORPS_T))[1], fps)
    def part(t):
        q = G(t); u = t/.6; q.taille('titan', max(.02, 1-sm(.12, .6, t)), 1+.5*u, max(.02, 1-sm(.12, .6, t))); q.bouge('titan', 0, 20*u*u, 0); return q.fin()
    return dict(flotte=anime(3., True, titan_flotte, 10), invocation=joue(1.5, INVOC), frappe=joue(1.5, COUP), deferlante=joue(1.7, VAGUE), part=anime(.6, False, part, 10))
MODELES = dict(wandering_soul=(ame, 512, lambda: dict(flotte=anime(3., True, ame_flotte, 10), file=anime(1., True, ame_file, 2)), CLAIR), soul_wisp=(feu_follet, 256, lambda: dict(brule=anime(.8, True, feu_brule, 15)), CLAIR), soul_slash=(coup_glace, 512, lambda: dict(coupe=anime(.5, False, coupe, 20)), CLAIR),
               soul_fx=(effets_ame, 512, lambda: dict(tourbillonne=anime(1.2, True, tourbillonne, 15), eclate=anime(.7, False, eclate, 20), coule=anime(1., True, coule, 10)), CLAIR), spectral_titan=(titan_spectral, 1024, lambda: gestes_titan(titan_spectral()), CLAIR), spectral_fx=(effets_titan, 1024, lambda: dict(invoque=anime(1.7, False, invoque, 15), balaie=anime(.5, False, balaie, 20), flambe=anime(.8, True, flambe, 12)), CLAIR))
