"""Petit solveur commun aux grandes creatures : on dit ou vont les mains, les pieds et le buste, il retrouve l'angle de chaque os.

Un os de bras ou de jambe est cree avec repere(haut-bas, ...) : son axe -Y va vers l'articulation suivante.
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit"))
import numpy as np
from dg import *
from pg import sm
V = lambda *a: np.array(a, float)
def repere(y, z):
    """colonnes X, Y, Z : Y suit y, Z au plus pres de z"""
    y = norm(y); z = np.asarray(z, float); z = norm(z-y*np.dot(y, z)); return np.stack([np.cross(y, z), y, z], 1)
def lisse(a, b, x): return float(sm(a, b, np.array(float(x))))
class Rig:
    """retrouve les angles de chaque os a partir de l'endroit ou l'on veut les mains, les pieds et le buste"""
    def __init__(s, M):
        s.o = M.order; B = M.bones; s.p = {n: B[n]['parent'] for n in s.o}; s.R0 = {n: B[n]['R'] for n in s.o}; s.W0 = {n: B[n]['W'] for n in s.o}; Rp = lambda n: s.R0[s.p[n]] if s.p[n] else np.eye(3); s.E0 = {n: euler(Rp(n).T@s.R0[n]) for n in s.o}; s.off = {n: Rp(n).T@(s.W0[n]-s.W0[s.p[n]]) if s.p[n] else s.W0[n] for n in s.o}; s.prec = {}
        s.L = {c: (np.linalg.norm(s.W0['avant_bras_'+c]-s.W0['bras_'+c]), np.linalg.norm(s.W0['main_'+c]-s.W0['avant_bras_'+c]), *((np.linalg.norm(s.W0['tibia_'+c]-s.W0['cuisse_'+c]), np.linalg.norm(s.W0['pied_'+c]-s.W0['tibia_'+c])) if 'tibia_'+c in s.W0 else ())) for c in ('right', 'left')}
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
