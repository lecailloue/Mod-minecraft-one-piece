"""Les gestes du Titan solaire : un petit solveur (bras et jambes a deux os), des poses-cles, et les effets de lumiere."""
import math
import numpy as np
from titan import *
from anims import anime
def lisse(a, b, x): return float(sm(a, b, np.array(float(x))))
class Rig:
    """retrouve les angles de chaque os a partir de l'endroit ou l'on veut les mains, les pieds et le buste"""
    def __init__(s, M):
        s.o = M.order; B = M.bones; s.p = {n: B[n]['parent'] for n in s.o}; s.R0 = {n: B[n]['R'] for n in s.o}; s.W0 = {n: B[n]['W'] for n in s.o}; Rp = lambda n: s.R0[s.p[n]] if s.p[n] else np.eye(3); s.E0 = {n: euler(Rp(n).T@s.R0[n]) for n in s.o}; s.off = {n: Rp(n).T@(s.W0[n]-s.W0[s.p[n]]) if s.p[n] else s.W0[n] for n in s.o}; s.prec = {}
        s.L = {c: (np.linalg.norm(s.W0['avant_bras_'+c]-s.W0['bras_'+c]), np.linalg.norm(s.W0['main_'+c]-s.W0['avant_bras_'+c]), np.linalg.norm(s.W0['tibia_'+c]-s.W0['cuisse_'+c]), np.linalg.norm(s.W0['pied_'+c]-s.W0['tibia_'+c])) for c in ('right', 'left')}
    def debut(s): s.R, s.X, s.rot, s.pos, s.ech = {}, {}, {}, {}, {}
    def mets(s, n, W=None, D=None, P=None):
        """W : orientation dans le monde ; D : degres ajoutes au repos ; P : deplacement dans le repere du parent"""
        if n in s.R: return s.X[n]
        q = s.p[n]
        if q and q not in s.R: s.mets(q)
        Rp, Xp = (s.R[q], s.X[q]) if q else (np.eye(3), np.zeros(3)); P = np.zeros(3) if P is None else np.asarray(P, float)
        if W is not None:
            E = euler(Rp.T@W)-s.E0[n]; pr = s.prec.get(n, np.zeros(3)); w = lambda e: pr+((e-pr+180) % 360-180); e0 = s.E0[n]; a, b = w(E), w(np.array([E[0]+180, 180-2*e0[1]-E[1], E[2]+180])); D = a if np.abs(a-pr).sum() <= np.abs(b-pr).sum()+1e-6 else b
        D = np.zeros(3) if D is None else np.asarray(D, float); s.prec[n] = D; s.R[n] = Rp@fromE(s.E0[n]+D); s.X[n] = Xp+Rp@(s.off[n]+P)
        if np.abs(D).max() > 1e-3: s.rot[n] = D
        if np.abs(P).max() > 1e-3: s.pos[n] = P
        return s.X[n]
    def fin(s, os_):
        """tous les os suivis dans cette animation ont une cle, meme nulle"""
        for n in s.o: s.mets(n)
        return ({n: s.rot.get(n, np.zeros(3)) for n in os_ if n in s.o}, dict(s.pos), dict(s.ech))
    def deux(s, A, B, l1, l2, vers):
        """articulation du milieu : A la hanche ou l'epaule, B le bout voulu, le coude ou le genou part du cote "vers" """
        d = B-A; L = np.linalg.norm(d); d = d/L; m = min(L, (l1+l2)*.998); x = (l1*l1-l2*l2+m*m)/(2*m); h = math.sqrt(max(0, l1*l1-x*x)); v = np.asarray(vers, float); v = norm(v-d*np.dot(v, d)); return A+d*x+v*h, A+d*m
    def suit(s, n, d):
        """l'os n vise d avec le moins de torsion possible par rapport a son repos"""
        q = s.p[n]; G = s.R[q]@s.R0[q].T; a = G@s.R0[n]@V(0, -1, 0); return vire(a, d)@G@s.R0[n]
    def bras(s, c, poignet, coude, main, decal=(0, 0, 0), etire=True):
        q = s.p['bras_'+c]; s.mets(q); A = s.X[q]+s.R[q]@s.off['bras_'+c]; l1, l2 = s.L[c][:2]; B = np.asarray(poignet, float); k = max(1., np.linalg.norm(B-A)/(l1+l2)/.998) if etire else 1.; E, F = s.deux(A, B, l1*k, l2*k, coude)
        s.mets('bras_'+c, W=s.suit('bras_'+c, E-A)); s.mets('avant_bras_'+c, W=s.suit('avant_bras_'+c, F-E), P=(0, -l1*(k-1), 0)); s.mets('main_'+c, W=main, P=V(0, -l2*(k-1), 0)+s.R['avant_bras_'+c].T@np.asarray(decal, float)); return E, F
    def jambe(s, c, cheville, genou, pied):
        q = s.p['cuisse_'+c]; s.mets(q); A = s.X[q]+s.R[q]@s.off['cuisse_'+c]; l1, l2 = s.L[c][2:]; E, F = s.deux(A, np.asarray(cheville, float), l1, l2, genou); s.mets('cuisse_'+c, W=s.suit('cuisse_'+c, E-A)); s.mets('tibia_'+c, W=s.suit('tibia_'+c, F-E)); s.mets('pied_'+c, W=pied@s.R0['pied_'+c]); return E
    def doigts(s, c, ouvert, ecart=1., pouce=None, serre=0.):
        """0 : le poing du repos ; 1 : main grande ouverte"""
        e = 1 if c == 'right' else -1; o = ouvert; s.mets('main_'+c)
        for i in range(4):
            for k in range(3):
                n = f'doigt{i+1}_{k+1}_{c}'; plie = -s.E0[n][2]*o*(1.03 if k == 0 else .95); s.mets(n, D=((13, 0, -18, -38)[i]*ecart*o if k == 0 else 0, 0, plie))
                if k == 0 and o > .01: s.ech[n] = (1, 1-.20*o, 1)
        # le pouce s'ecarte du cote de l'index
        q1 = s.R['main_'+c]; f = V(0, -1, 0); a = norm(V(-.10*e, -.42, -.9)); b = norm(V(-.12*e, -.6, -.8)); s.mets(f'pouce_1_{c}', W=mele(q1@M_(s, f'pouce_1_{c}'), q1@repere(-a, V(e, 0, 0))@ry(0), o), P=V(6.2*e, -4.8, .2)*o); s.mets(f'pouce_2_{c}', W=mele(s.R[f'pouce_1_{c}']@(s.R0[f'pouce_1_{c}'].T@s.R0[f'pouce_2_{c}']), q1@repere(-b, V(e, 0, 0)), o))
def vire(a, b):
    """la plus petite rotation qui amene a sur b"""
    a, b = norm(a), norm(b); v = np.cross(a, b); c = float(np.dot(a, b)); K_ = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3)+K_+K_@K_/(1+max(c, -.9999))
def M_(s, n): return s.R0[s.p[n]].T@s.R0[n]
def mele(A, B, t):
    """d'une orientation a l'autre, par le plus court chemin"""
    if t <= 0: return A
    if t >= 1: return B
    Q = A.T@B; c = max(-1, min(1, (np.trace(Q)-1)/2)); a = math.acos(c)
    if a < 1e-5: return A
    if a > math.pi-1e-3: w, v = np.linalg.eigh((Q+Q.T)/2); x = v[:, -1]
    else: x = V(Q[2, 1]-Q[1, 2], Q[0, 2]-Q[2, 0], Q[1, 0]-Q[0, 1])/(2*math.sin(a))
    a *= t; K_ = np.array([[0, -x[2], x[1]], [x[2], 0, -x[0]], [-x[1], x[0], 0]]); return A@(np.eye(3)+math.sin(a)*K_+(1-math.cos(a))*K_@K_)
def main(c, doigts, paume):
    """orientation d'une main : vers ou pointent les doigts, vers ou regarde la paume"""
    e = 1 if c == 'right' else -1; y = -norm(doigts); x = np.asarray(paume, float)*-e; x = norm(x-y*np.dot(x, y)); return np.stack([x, y, np.cross(x, y)], 1)
# ------------------------------------------------------------------ poses : un etat complet, que l'on melange d'une pose a l'autre
def debout():
    e = dict(bassin=V(0, 0, 0), bassin_d=V(0, 0, 0), ventre=V(0, 0, 0), poitrine=V(0, 0, 0), cou=V(0, 0, 0), tete=V(0, 0, 0), cheveux=V(0, 0, 0))
    for c, s_ in (('right', 1), ('left', -1)): k = V(s_, 1, 1); e.update({'clavicule_'+c: V(0, 0, 0), 'poignet_'+c: POIGNET*k, 'coude_'+c: V(1, .45, .3)*k, 'main_'+c: (R_MAIN if s_ > 0 else MX@R_MAIN@MX), 'decal_'+c: V(0, 0, 0), 'ouvert_'+c: 0., 'ecart_'+c: 1., 'cheville_'+c: CHEVILLE*k, 'genou_'+c: V(.18, 0, -1)*k, 'pied_'+c: np.eye(3), 'jupe_'+c: V(0, 0, 0)})
    e['pagne'] = V(0, 0, 0); e['pagne_dos'] = V(0, 0, 0); return e
def melange(a, b, t):
    if t <= 0: return dict(a)
    if t >= 1: return dict(b)
    return {k: (mele(v, b[k], t) if np.shape(v) == (3, 3) else v+(b[k]-v)*t) for k, v in a.items()}
def applique(g, e):
    g.debut(); g.mets('bassin', D=e['bassin_d'], P=e['bassin'])
    for n in ('ventre', 'poitrine', 'cou', 'tete', 'cheveux'): g.mets(n, D=e[n])
    m = {}
    for c in ('right', 'left'):
        g.mets('epaule_'+c, P=e['clavicule_'+c]); g.bras(c, e['poignet_'+c], e['coude_'+c], e['main_'+c], e['decal_'+c]); g.doigts(c, e['ouvert_'+c], e['ecart_'+c]); g.jambe(c, e['cheville_'+c], e['genou_'+c], e['pied_'+c])
        # la jupe s'ecarte toute seule devant (ou derriere) la cuisse qui bouge
        d = g.R['bassin'].T@(g.X['tibia_'+c]-g.X['cuisse_'+c]); a = math.degrees(math.atan2(-d[2], -d[1]))-4.3; m[c] = a
        for n, (k, p) in dict(avant=(1, max(0, a)*.72), cote=(.5, abs(a)*.42), dos=(.35, max(0, -a)*.62)).items(): g.mets(f'jupe_{n}_{c}', D=e['jupe_'+c]*k+V(p, 0, 0))
    g.mets('pagne', D=e['pagne']+V(.42*max(0, *m.values()), 0, 0)); g.mets('pagne_dos', D=e['pagne_dos']-V(.42*max(0, *[-a for a in m.values()]), 0, 0))
def repos_eff(g, **vu):
    """les effets restent ranges, sauf ceux que l'on nomme : effet = taille (1 : grandeur nature) ou (x, y, z)"""
    for n in EFFETS:
        k = np.asarray(vu.get(n, 0), float)*np.ones(3); racine = g.p[n] == 'titan'; oui = k.max() > 1e-3; g.ech[n] = tuple(np.maximum(k*ECH, .001)) if oui else 1.
        if racine: g.pos[n] = -CACHE if oui else V(0, 0, 0)
def cles(L, t):
    """poses-cles : (instant, pose) ; on passe de l'une a l'autre en douceur"""
    if t <= L[0][0]: return dict(L[0][1])
    for (a, p, *_), (b, q, *z) in zip(L, L[1:]):
        if t <= b: u = (t-a)/(b-a); f = z[0] if z else lisse; return melange(p, q, f(0, 1, u) if f is lisse else f(u))
    return dict(L[-1][1])
vif = lambda u: 1-(1-u)**3                                             # part tres vite, se pose
elan = lambda u: u*u*(1+1.2*(u-1)) if u < 1 else 1.                    # se charge, puis file
def change(e, **k): q = dict(e); q.update(k); return q
# ------------------------------------------------------------------ les poses de la planche (jupe : positif = le pan s'ecarte)
def pose_paume():
    """l'image principale : la main gauche tendue, paume ouverte"""
    return change(debout(), bassin=V(-.5, -1, 0), bassin_d=V(0, -4, 0), ventre=V(-1, -5, 0), poitrine=V(0, -8, 1), cou=V(0, 12, 0), tete=V(2, 14, 0), clavicule_left=V(-3, 2, -5), poignet_left=V(-68, 93, -27), decal_left=V(-1, -8, -12), coude_left=V(-.5, -1, .25), main_left=main('left', (-.02, 1, -.10), (-.06, -.10, -1)), ouvert_left=1., poignet_right=V(60.5, 55, 0), coude_right=V(1, .3, .5), main_right=main('right', (.06, -1, -.05), (-1, 0, .12)), cheville_right=V(28, 9.5, 3), cheville_left=V(-29, 9.5, -5), pied_right=ry(-6), pied_left=ry(6), genou_right=V(.3, 0, -1), genou_left=V(-.3, 0, -1), jupe_left=V(5, 0, 0), jupe_right=V(3, 0, 0))
def pose_paume_arme():
    return change(debout(), bassin=V(-1, -3.5, 3), bassin_d=V(0, 6, 0), ventre=V(2, 8, 0), poitrine=V(2, 14, 0), cou=V(0, -10, 0), tete=V(0, -14, 0), clavicule_left=V(1, 0, 5), poignet_left=V(-50, 72, 8), coude_left=V(-.6, -.1, 1), main_left=main('left', (-.1, .9, -.25), (.1, 0, -1)), ouvert_left=.8, poignet_right=V(56, 58, -12), cheville_right=V(28, 9.5, 3), cheville_left=V(-29, 9.5, -5), pied_right=ry(-6), pied_left=ry(6), genou_right=V(.3, 0, -1), genou_left=V(-.3, 0, -1), jupe_left=V(6, 0, 0), jupe_right=V(6, 0, 0))
def pose_onde(k=1.):
    """les bras grands ouverts, les paumes vers l'avant"""
    e = debout()
    for c, s_ in (('right', 1), ('left', -1)): e.update({'clavicule_'+c: V(3*s_, 2, 0), 'poignet_'+c: V(76*s_, 79, -11), 'coude_'+c: V(.25*s_, -.7, .8), 'main_'+c: main(c, (.93*s_, .02, -.36), (-.30*s_, .10, -1)), 'ouvert_'+c: 1., 'cheville_'+c: V(27*s_, 9.5, 0), 'pied_'+c: ry(-5*s_), 'genou_'+c: V(.3*s_, 0, -1), 'jupe_'+c: V(4, 0, 0)})
    e.update(bassin=V(0, -.5, 0), poitrine=V(7, 0, 0), ventre=V(3, 0, 0), tete=V(-6, 0, 0)); return e
def pose_onde_arme():
    """ramasse sur lui-meme, les poings contre le ventre"""
    e = debout()
    for c, s_ in (('right', 1), ('left', -1)): e.update({'clavicule_'+c: V(-3*s_, -3, -6), 'poignet_'+c: V(42*s_, 62, -29), 'coude_'+c: V(1*s_, .1, .5), 'main_'+c: main(c, (-.75*s_, -.25, -.55), (-.2*s_, .9, .2)), 'cheville_'+c: V(27*s_, 9.5, 0), 'pied_'+c: ry(-5*s_), 'genou_'+c: V(.3*s_, 0, -1), 'jupe_'+c: V(4, 0, 0)})
    e.update(bassin=V(0, -6.5, 3), bassin_d=V(-5, 0, 0), ventre=V(-7, 0, 0), poitrine=V(-10, 0, 0), cou=V(6, 0, 0), tete=V(8, 0, 0), pagne=V(2, 0, 0)); return e
def pose_frappe():
    """le poing gauche lance loin devant, tout le corps derriere"""
    return change(debout(), bassin=V(2, -4.5, -8), bassin_d=V(-3, -12, 0), ventre=V(-5, -10, 0), poitrine=V(-4, -13, 0), cou=V(5, 15, 0), tete=V(5, 18, 0), clavicule_left=V(-1, 0, -9), poignet_left=V(-27, 90, -57), coude_left=V(-.8, -.6, 0), main_left=main('left', (.10, -.04, -1), (.10, -1, .05)), poignet_right=V(52, 74, 24), coude_right=V(.6, .1, 1), main_right=main('right', (-.25, -.35, -1), (-1, .1, .2)), cheville_right=V(29, 9.8, 25), cheville_left=V(-29, 9.5, -23), pied_right=ry(-24), pied_left=ry(4), genou_right=V(.3, 0, -1), genou_left=V(-.2, 0, -1), jupe_left=V(4, 0, 0), jupe_right=V(3, 0, 0), pagne=V(2, 0, 0), pagne_dos=V(-2, 0, 0))
def pose_frappe_arme():
    return change(debout(), bassin=V(-2, -4, 6), bassin_d=V(2, 14, 0), ventre=V(3, 12, 0), poitrine=V(4, 18, 0), cou=V(-3, -16, 0), tete=V(-3, -22, 0), clavicule_left=V(2, 1, 6), poignet_left=V(-58, 80, 26), coude_left=V(-.8, .3, 1), main_left=main('left', (.35, .1, -1), (.4, -1, 0)), poignet_right=V(44, 84, -25), coude_right=V(1, -.4, -.1), main_right=main('right', (-.55, .5, -.6), (-.6, -.2, .7)), cheville_right=V(28, 9.5, 14), cheville_left=V(-28, 9.5, -14), pied_right=ry(-18), genou_right=V(.3, 0, -1), genou_left=V(-.3, 0, -1), jupe_left=V(3, 0, 0), jupe_right=V(3, 0, 0))
def pose_garde():
    """les bras croises"""
    return change(debout(), bassin=V(0, -.4, 0), poitrine=V(-3, 0, 0), cou=V(3, 0, 0), tete=V(3, 0, 0), clavicule_right=V(-7, -3, -11), clavicule_left=V(7, -3, -11), poignet_right=V(15, 85, -40), poignet_left=V(-17, 78, -34), coude_right=V(1, -.25, -.3), coude_left=V(-1, -.3, -.2), main_right=main('right', (-1, -.10, .16), (.1, 0, 1)), main_left=main('left', (1, .14, .10), (-.1, 0, 1)), ouvert_right=.3, ouvert_left=.3, ecart_right=0., ecart_left=0., cheville_right=V(26, 9.5, 0), cheville_left=V(-26, 9.5, 0), genou_right=V(.3, 0, -1), genou_left=V(-.3, 0, -1), jupe_left=V(3, 0, 0), jupe_right=V(3, 0, 0))
# ------------------------------------------------------------------ animations
def gestes(M):
    g = Rig(M); os_ = list(M.order); D0 = debout(); tau = 2*math.pi; L_ = lisse
    def joue(L, loop, f, fps=20): g.prec = {}; return anime(L, loop, f, fps)
    def finit(e, **eff): applique(g, e); repos_eff(g, **eff)
    def fin(): return g.fin(os_)
    def grossit(n, k): g.ech[n] = k
    def tourne(n, *a): g.rot[n] = V(*a)
    def respire(e, t, k=1.): u = tau*t/4; return change(e, poitrine=e['poitrine']+V(1.2*math.sin(u), 0, 0)*k, tete=e['tete']+V(-.9*math.sin(u-.5), 0, 0)*k, cheveux=V(1.*math.sin(u-1.2), 0, .7*math.sin(u-.4))*k, poignet_right=e['poignet_right']+V(.5*math.sin(u-.3), .8*math.sin(u-.3), 0)*k, poignet_left=e['poignet_left']+V(-.5*math.sin(u-.3), .8*math.sin(u-.3), 0)*k)
    def idle(t): u = tau*t/4; finit(change(respire(D0, t), bassin=V(0, -.45+.45*math.cos(u), 0), tete=V(-.9*math.sin(u-.5), 2.5*math.sin(u), 0))); return fin()
    def walk(t):
        p = t/2.; e = dict(D0); c0 = math.sin(tau*p)
        for c, s_, q in (('right', 1, 0.), ('left', -1, .5)):
            v = (p+q) % 1
            if v < .6: a = v/.6; z, y, f = -13+26*a, 9.5+3.2*L_(.8, 1, a), -14*L_(.78, 1, a)+9*(1-L_(0, .16, a))
            else: a = (v-.6)/.4; z, y, f = 13-26*L_(0, 1, a), 9.5+3.2*(1-a)+5*math.sin(math.pi*a), -14*(1-L_(0, .5, a))+9*L_(.6, 1, a)
            e.update({'cheville_'+c: V(23*s_, y, z), 'pied_'+c: rx(f), 'genou_'+c: V(.22*s_, 0, -1), 'jupe_'+c: V(3, 0, 0)})
        k = math.cos(tau*(p-.02)); b = math.cos(2*tau*p)
        for c, s_ in (('right', 1), ('left', -1)): w = s_*k; e['poignet_'+c] = POIGNET*V(s_, 1, 1)+V(0, 1.6*abs(w), 15*w-3); e['main_'+c] = rx(-15*w)@D0['main_'+c]; e['coude_'+c] = V(s_, .2, .6)
        e.update(bassin=V(2.6*math.sin(tau*(p-.05)), -1.1-.8*b, 0), bassin_d=V(-2, 5*k, 2.2*math.sin(tau*(p-.05))), ventre=V(-1, -5*k, -1.5*math.sin(tau*p)), poitrine=V(-1+1.2*b, -7*k, -1.5*math.sin(tau*p)), cou=V(1, 3*k, 0), tete=V(1-1.*b, 3.5*k, 0), cheveux=V(1.8*b, 0, -1.6*math.sin(tau*(p-.12))), pagne=V(4+3*b, 0, 3*math.sin(tau*p)), pagne_dos=V(-2, 0, -3*math.sin(tau*p))); finit(e); return fin()
    def run(t):
        """grandes foulees : les deux pieds quittent le sol entre deux appuis (5,6 blocs par boucle)"""
        p = t/1.2; e = dict(D0); A = .40; k = math.cos(tau*(p-.02)); b = math.cos(2*tau*(p-.20))
        for c, s_, q in (('right', 1, 0.), ('left', -1, .5)):
            v = (p+q) % 1
            if v < A: a = v/A; z, y, f = -18+36*a, 9.5+4*L_(.75, 1, a), -22*L_(.7, 1, a)+12*(1-L_(0, .2, a))
            else: a = (v-A)/(1-A); z, y, f = 18-36*L_(0, 1, a), 9.5+4*(1-a)+9*math.sin(math.pi*a), -22*(1-L_(0, .55, a))+12*L_(.55, 1, a)
            e.update({'cheville_'+c: V(23*s_, y, z), 'pied_'+c: rx(f), 'genou_'+c: V(.2*s_, 0, -1), 'jupe_'+c: V(4, 0, 0)})
        for c, s_ in (('right', 1), ('left', -1)): w = s_*k; e['poignet_'+c] = POIGNET*V(s_, 1, 1)+V(-3*s_, 5+4*abs(w), 21*w-7); e['main_'+c] = rx(-26*w+14)@D0['main_'+c]; e['coude_'+c] = V(s_, .1, .9)
        e.update(bassin=V(2*math.sin(tau*(p-.05)), -4.4+2.2*b, -2), bassin_d=V(-5, 8*k, 2.4*math.sin(tau*(p-.05))), ventre=V(-3, -7*k, -1.5*math.sin(tau*p)), poitrine=V(-3+1.6*b, -10*k, -1.5*math.sin(tau*p)), cou=V(4, 4*k, 0), tete=V(5-1.4*b, 5*k, 0), cheveux=V(3*b, 0, -2*math.sin(tau*(p-.12))), pagne=V(8+5*b, 0, 4*math.sin(tau*p)), pagne_dos=V(-8-4*b, 0, -4*math.sin(tau*p))); finit(e); return fin()
    def sun_palm(t):
        P = pose_paume(); loin = change(P, poignet_left=P['poignet_left']+V(-1, 1, -7)); e = cles([(0, D0), (.5, pose_paume_arme()), (.72, loin, vif), (.95, P), (2.1, respire(P, 1.)), (2.8, D0)], t); h = 1.14*L_(.6, .82, t)-.14*L_(.82, 1., t)-1.*L_(2.15, 2.5, t); k = 1+.14*L_(.55, .75, t)*(1-L_(2.2, 2.7, t))
        finit(e, halo=h/k if h > .02 else 0, paume_feu_left=1 if .42 < t < 2.5 else 0); grossit('main_left', k)
        if .42 < t < .62: g.ech['paume_feu_left'] = tuple(V(1, 1, 1)*ECH*max(.05, L_(.42, .62, t)))
        if 2.3 < t < 2.5: g.ech['paume_feu_left'] = tuple(V(1, 1, 1)*ECH*max(.05, 1-L_(2.3, 2.5, t)))
        tourne('halo_grand', 38*(t-.6), 0, 0); tourne('halo_petit', -64*(t-.6), 0, 0); tourne('halo_eclats', 22*(t-.6), 0, 0); grossit('halo_rayons', 1+.10*math.sin(9*t)); grossit('halo_eclats', .55+.6*L_(.6, 1.6, t)); return fin()
    def shockwave(t):
        P = pose_onde(); haut = change(P, bassin=V(0, .4, 0), poitrine=V(12, 0, 0)); e = cles([(0, D0), (.55, pose_onde_arme()), (.78, haut, vif), (1.0, P), (1.9, respire(P, 1.)), (2.6, D0)], t); feu = L_(.55, .74, t)*(1-L_(1.9, 2.2, t)); vu = .72 < t < 2.3; finit(e, onde=1 if vu else 0, paume_feu_right=feu, paume_feu_left=feu)
        for k in range(3): u = vif(max(0, min(1, (t-.72-.09*k)/.62))); f = 1-L_(1.75, 2.2, t); grossit(f'onde_{k+1}', (.12+.88*u+.08*L_(1.3, 2.2, t), max(.02, f), .12+.88*u+.08*L_(1.3, 2.2, t))); tourne(f'onde_{k+1}', 0, (10, -14, 8)[k]*(t-.7), 0)
        j = L_(.9, 1.15, t)*(1-L_(1.45, 2.05, t)); grossit('onde_traits', (1, j, 1) if j > .03 else .001); return fin()
    def solar_punch(t):
        P = pose_frappe(); loin = change(P, poignet_left=P['poignet_left']+V(1, 0, -9), bassin=P['bassin']+V(0, 0, -3)); e = cles([(0, D0), (.55, pose_frappe_arme()), (.73, loin, vif), (.9, P), (1.4, P), (2.2, D0)], t); k = 1+.5*L_(.45, .72, t)*(1-L_(1.45, 1.95, t)); f = L_(.55, .72, t)*(1-L_(1.4, 1.75, t)); finit(e, poing_feu=(.92*f, .92*f, .92*f) if f > .03 else 0); grossit('avant_bras_left', k)
        z = .35+.95*L_(.6, .8, t)-.25*L_(.9, 1.6, t); grossit('poing_trainee', (1, max(.05, z), 1)); g.pos['poing_trainee'] = V(0, 10*L_(.6, 1.5, t)/ECH, 0); tourne('poing_trainee', 0, 60*(t-.6), 0); return fin()
    def golden_guard(t):
        P = pose_garde(); e = cles([(0, D0), (.5, P), (2.8, respire(P, 1.)), (3.4, D0)], t); u = L_(.38, .85, t); d = 1.05*u-.05*L_(.85, 1.05, t)+.012*math.sin(5*t)*u; f = L_(2.75, 3.1, t); finit(e, dome=(d*(1+.10*f), d*(1-f)*(.25+.75*L_(.45, .9, t)), d*(1+.10*f)) if .38 < t < 3.1 and f < .985 else 0); return fin()
    def guard_loop(t): d = 1+.012*math.sin(tau*t); finit(respire(pose_garde(), 2*t), dome=d); return fin()
    def transform(t):
        ouvre = change(pose_onde(), bassin=V(0, 0, 0)); e = cles([(0, pose_onde_arme()), (1.45, pose_onde_arme()), (1.95, ouvre, vif), (2.4, ouvre), (3.2, D0)], t); k = max(.001, 1.07*L_(1.3, 1.85, t)-.07*L_(1.85, 2.1, t)); a = L_(0, .4, t); f = L_(1.45, 2.05, t); vu = t < 2.02
        finit(e, colonne=(a*(1+1.1*L_(1.2, 1.7, t))*(1-f*.98), .25*a+.75*L_(.1, .7, t), a*(1+1.1*L_(1.2, 1.7, t))*(1-f*.98)) if vu and t > .02 else 0, spirale=(.55+.45*L_(0, .8, t))*(1+1.5*L_(1.2, 1.9, t)) if .05 < t < 1.9 else 0, spirale_eclats=(.6+.4*a)*(1+.9*L_(1.2, 2.2, t)) if .05 < t < 2.6 else 0, onde=1 if 1.4 < t < 2.5 else 0)
        if vu and k < .999 or t < 2.2: g.ech['bassin'] = k; g.pos['bassin'] = g.pos.get('bassin', V(0, 0, 0))+V(0, -50*(1-k), 0)
        tourne('spirale', 0, -300*t, 0); tourne('spirale_eclats', 0, 40*t, 0); g.pos['spirale'] = g.pos['spirale']+V(0, 14*t-10, 0) if .05 < t < 1.9 else V(0, 0, 0)
        if .05 < t < 2.6: g.pos['spirale_eclats'] = -CACHE+V(0, -46+38*t, 0); g.ech['spirale_eclats'] = tuple(V(1, 1, 1)*ECH*max(.02, (.6+.4*a)*(1+.9*L_(1.2, 2.2, t))*(1-.9*L_(2.1, 2.6, t))))
        for k_ in range(3): u = vif(max(0, min(1, (t-1.42-.07*k_)/.6))); q = .10+.95*u; grossit(f'onde_{k_+1}', (q, max(.02, 1-L_(1.95, 2.45, t)), q))
        j = L_(1.55, 1.75, t)*(1-L_(1.9, 2.4, t)); grossit('onde_traits', (1, j, 1) if j > .03 else .001); return fin()
    return dict(idle=joue(4., True, idle, 10), walk=joue(2., True, walk), run=joue(1.2, True, run), sun_palm=joue(2.8, False, sun_palm), shockwave=joue(2.6, False, shockwave), solar_punch=joue(2.2, False, solar_punch), golden_guard=joue(3.4, False, golden_guard), guard_loop=joue(2., True, guard_loop, 10), transform=joue(3.2, False, transform))
