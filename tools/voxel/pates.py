"""Matieres et formes des attaques de Katakuri (mochi), de Mr. 3 (cire) et de Monet (neige) : pate, fluide noir, cire qui coule, flammes, neige, glace.

16 unites = 1 bloc multiplie par l'echelle donnee au dessin ; l'avant est -Z, la droite +X.
"""
import matieres, pm, pg
from sable import *
from matieres import TEINTE
I3 = np.eye(3); V = lambda *a: np.array(a, float); pol = lambda a, y, q: V(q*math.sin(math.radians(a)), y, -q*math.cos(math.radians(a)))
MOC = hx('8a5058 b07a80 d0a2a2 e6c2ba f3d8cc fae7dc fdf1e8 fff9f2 ffffff'); INK = hx('05040a 0c0a16 16122a 241c44 382c68 57489a 8274cc b8aef0 f2eeff')
CIR = hx('6a4a2c 94703f b89560 d3b684 e6d0a4 f1e2c2 f8f0dc fdfaf0 ffffff'); CRE = hx('6c1c3c 98304f c24c68 e07086 f094a2 f8b4ba fccfd0 ffe6e3 fff8f5'); ROU = hx('3a0408 660a12 951622 c42632 e24446 f2706a fa9e92 fdcabd fff0e6')
FLA = hx('8a1c00 c83c00 f26606 ff8c14 ffb22e ffd450 ffec88 fff9cc ffffff'); NEI = hx('3c5688 587aae 7ea0cc a4c0e2 c4d9f0 dceaf9 edf5fe f9fcff ffffff'); GLA = hx('0a2c60 12508e 1c7cc0 38a4e2 68c8f6 9ce2fc c8f2ff e8fbff ffffff'); LAI = hx('0a1c44 123066 1c4a92 2c68ba 4688d6 6ea8e8 9cc8f4 c8e2fb eef7ff')
TEINTE.update(n_spk=('spk', GLA, 'STL', 0), c_spk=('spk', hx('b08a58 ccae7c e2cb9e efdfbe f7eed9 fcf7ec ffffff ffffff ffffff'), 'STL', 0), k_spk=('spk', INK, 'STL', 0), laine=('shirt', LAI, 'shirt', 0), carotte=('shirt', hx('5a1c04 8a3008 b84a0c dc6812 f28a26 faa848 ffc678 ffe2b0 fff4de'), 'shirt', 0), charbon=('dark', pm.DRK, 'dark', 0), ruban=('shirt', ROU, 'shirt', 0), k_vio=('vio', INK, 'VIO', 0))
PATES = {'mochi': MOC, 'haki': INK, 'cire': CIR, 'creme': CRE, 'rouge': ROU, 'flamme': FLA, 'neige': NEI, 'glace': GLA, 'givre': GLA, 'vent_n': NEI, 'vent_c': CIR, 'vent_m': MOC}
pg.ALPHA |= {'n_spk', 'c_spk', 'k_spk', 'vent_n', 'vent_c', 'vent_m'}; pg.NOSOLID |= {'n_spk', 'c_spk', 'k_spk', 'vent_n', 'vent_c', 'vent_m', 'flamme', 'givre'}
AVANT = pm.paint
def paint(b, f, X):
    m = b.mat
    if m not in PATES: return AVANT(b, f, X)
    p = b.p; R = PATES[m]; sd = seed(b.name)+ord(f); U, W, w, h, A = X['U'], X['V'], X['w'], X['h'], X['ao']; sh = U.shape; al = np.ones(sh); gl = np.zeros(sh); iu, iv = X['iu'], X['iv']; one = np.full(sh, sd); nz = h2(iu, iv, one)-.5; n2 = vn(U, W, 1.3, sd)-.5; ny = float(X['n'][1]); hau, bas = max(ny, 0), max(-ny, 0); lt = p.get('lt', 0.)-p.get('dk', 0.)
    Q = X['P']; doux = .55*vn(Q[..., 0]+.7*Q[..., 2]+400, Q[..., 1]+400, 5., 11)+.45*vn(Q[..., 2]-.6*Q[..., 0]+400, Q[..., 1]+.4*Q[..., 0]+400, 3.1, 12)-.5; eT, eB, eS = W, h-W, np.minimum(U, w-U); px = 1/b.den+.02; fin = min(w, h) < 1.1; k = W/max(h, .1)
    def bord(s, t, l, d):
        if fin: return s+.35*t
        s = np.where(eB < px, s-d, s); s = np.where((eS < px) & (eT >= px), s+l, s); return np.where(eT < px, s+t, s)
    def reflet(s, force, lim=4.5):                                      # tache de lumiere en haut a gauche : ca brille
        if min(w, h) < lim: return s
        a, c = (U-.14*w)/(.30*w), (W-.12*h)/(.13*h); g = (a > 0) & (a < 1) & (c > 0) & (c < 1); a2, c2 = (U-.14*w)/(.07*w), (W-.12*h)/(.30*h); return np.where(g | ((a2 > 0) & (a2 < 1) & (c2 > 0) & (c2 < 1)), s+force, s)
    if m == 'mochi':                                                    # pate lisse et lourde : ombres roses, plis d'etirement, farine
        s = 5.7+1.2*hau-1.5*bas+1.9*doux+.25*n2+.5*(.5-k)*(abs(ny) < .8)+lt; g = p.get('pli', 0)
        if g: q = (U if g == 2 else W)/2.3+.9*vn(U, W, 3., sd+2); fr = q-np.floor(q); s = np.where(fr < .13, s-.7, np.where(fr > .86, s+.4, s))
        s = np.where(h2(iu, iv, np.full(sh, sd+9)) > .986, s+.9, s); s = reflet(bord(s, .3, .08, .2), 1.1); col = rampf(R, s*(.52+.48*np.clip((A-.10)/.66, 0, 1)))
    elif m == 'haki':                                                   # noir brillant du fluide : reflets violets en biais
        q = (U*.62+W)/5.2+.5*vn(U, W, 4., sd+3)+.37*(sd % 7); fr = q-np.floor(q); s = 1.5+1.3*hau-.6*bas+.7*doux+.4*n2+.8*(.5-k)+lt; s = np.where((fr > .70) & (fr < .92), s+1.7, np.where((fr > .60) & (fr <= .70), s+.7, s)); s = reflet(bord(s, 2.1, .9, .3), 2.4, 3.4); col = rampf(R, s*(.55+.45*np.clip((A-.16)/.6, 0, 1)))
        if p.get('arc'):
            r = np.random.RandomState(sd); d = pdist(U, W, jag([(r.uniform(.1, .9)*w, 0), (r.uniform(.2, .8)*w, h*.5), (r.uniform(.1, .9)*w, h)], r, 1.1)); g = d < .30; col = np.where(g[..., None], rampf(hx('4a0a5c 8a1ea0 c43cd0 ec6ae8 ff9cf4 ffc4fa ffe4fd fff6ff ffffff'), 5.4+1.8*(d < .15)), col); gl = np.where(d < .42, 1., gl)
    elif m in ('cire', 'creme', 'rouge'):                               # cire : longues coulures, haut translucide, chaude pres des flammes
        c = vn(U*1.25+sd % 90, W*.17, 1., sd+4)-.5; s = {'cire': 5.7, 'creme': 4.5, 'rouge': 3.7}[m]+1.3*hau-1.5*bas+1.1*doux*(.5 if m != 'cire' else 1)+(1.5*c if abs(ny) < .8 else 0)+.3*n2+.9*(.45-k)*(abs(ny) < .8)+lt; s = reflet(bord(s, .8, .25, .55), .9 if m == 'cire' else 1.5, 3.2); col = rampf(R, s*((.76 if m == 'cire' else .62)+(.24 if m == 'cire' else .38)*np.clip((A-.14)/.62, 0, 1)))
        if p.get('chaud'): col = mix(col, np.broadcast_to(FLA[5], col.shape), np.clip(p['chaud']*(1-k)**1.4, 0, .85))
    elif m == 'flamme':                                                 # flamme de bougie : pointe orange, coeur presque blanc, pied bleute
        v = p.get('v0', 0.)+(p.get('v1', 1.)-p.get('v0', 0.))*k; s = 1.9+4.9*pg.sm(.02, .82, v)-1.9*(1-np.clip(2.6*np.minimum(U, w-U)/max(w, .1), 0, 1))*(1.15-v)+2.6*(vn(U*1.7, W*.42, 1., sd+6)-.5)*(1.1-v)+lt; col = rampf(R, s); gl = np.ones(sh)
        if p.get('v1', 1.) > .95: col = np.where((v > .90)[..., None], rampf(hx('0a1c60 1838a0 3460d8 5c90f4 8cbcff b8dcff dcf0ff f4fbff ffffff'), 3.8+2*n2), col)
    elif m == 'neige':                                                  # neige : grain, ombres bleues, paillettes
        g = h2(iu, iv, np.full(sh, sd+21)); s = 6.0+1.6*hau-1.9*bas+1.4*doux+.6*n2+.55*nz+.8*(.45-k)*(abs(ny) < .8)+lt; s = np.where(g > .982, s+1.5, np.where(g < .03, s-.8, s)); s = bord(s, .8, .15, .6); col = rampf(R, s*(.62+.38*np.clip((A-.14)/.62, 0, 1)))
    elif m in ('glace', 'givre'):                                       # glace : facettes en biais, fissures claires, aretes vives
        q = (U*.8-W*.55)/3.6+.35*(sd % 11)+.6*vn(U, W, 3., sd+3); fr = q-np.floor(q); s = 3.9+1.5*hau-.9*bas+1.3*doux+1.4*(.5-k)*(abs(ny) < .8)+lt+np.where(fr < .30, 1.0, np.where(fr > .82, -.7, 0)); r = np.random.RandomState(sd)
        if min(w, h) > 2.4:
            for _ in range(1+int(w*h > 70)): d = pdist(U, W, jag([(r.uniform(.05, .95)*w, 0), (r.uniform(.2, .8)*w, h*r.uniform(.3, .7)), (r.uniform(.05, .95)*w, h)], r, 1.2)); s = np.where(d < .20, s+2.3, np.where(d < .45, s-.6, s))
        s = reflet(bord(s, 2.4, 1.5, .2), 1.8, 3.); col = rampf(R, s*(.66+.34*np.clip((A-.16)/.6, 0, 1)))
        if m == 'givre': col = rampf(R, 5.2+1.4*n2+1.6*(eT < px)+lt); gl = np.ones(sh)
    else:                                                               # nappes dechiquetees emportees par le vent : neige, vapeur de cire, souffle du mochi
        d = p.get('d', .5); t = .62*vn(U*.20+7, W*1.25, 1., sd)+.38*vn(U*.5+3, W*2.1, 1., sd+9); q = np.clip(1.7*np.minimum(U, w-U)/max(w, .1), 0, 1); e = np.clip(2.2*np.minimum(W, h-W)/max(h, .1), 0, 1); al = (t > .84-d*q*(.35+.65*e)).astype(float); col = rampf(R, {'vent_n': 6.6, 'vent_c': 6.0, 'vent_m': 6.7}[m]+2.4*(t-.5)+.5*nz+lt)
    return col, al, gl
pm.paint = paint
def boucle(fn, n=96): return np.array([fn(k/n) for k in range(n)])
class D(S):
    raie = .22                                                          # un anneau sur deux plus clair
    def rond(s, n, bone, c, t, R=I3, mat='mochi', r=.22, niv=1, **p):
        """bloc aux aretes adoucies : trois boites croisees, six au niveau 2"""
        t = V(*t) if np.ndim(t) else V(t, t, t); e = r*min(t); q = .32*e; L = [(0, e, e), (e, 0, e), (e, e, 0)]+([(q, q, e), (q, e, q), (e, q, q)] if niv > 1 else []); den = p.pop('den', 4)
        for k, d in enumerate(L): s.box(f'{n}_{"abcdef"[k]}', bone, t-2*V(*d)-.02*k, c, R, mat, 'nsewud', den, **p)
    def boudin(s, n, bone, pts, ray, mat='mochi', pas=2., sec=3, ferme=False, tour=0., plat=1., up=(0, 1, 0), libre=False, **p):
        """tube souple le long d'une courbe ; ray : rayon ou rayons successifs, ou fonction de 0 a 1 ; bone : os, ou fonction de 0 a 1"""
        C = np.array(pts, float) if ferme else courbe(pts); C = np.vstack([C, C[:1]]) if ferme else C; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; N = max(2, int(round(L[-1]/pas))); I = np.stack([np.interp(np.linspace(0, L[-1], N+1), L, C[:, j]) for j in range(3)], 1); f = ray if callable(ray) else (lambda u: np.interp(u, np.linspace(0, 1, len(ray)), ray)) if np.ndim(ray) else lambda u: ray; larg = {2: 1.52, 3: 1.10, 4: .82}[sec]; den = p.pop('den', 4); g = p.pop('lt', 0)
        for i in range(N):
            v = I[i+1]-I[i]; l = np.linalg.norm(v); u_ = up if abs(np.dot(norm(v), norm(up))) < .92 else (0, 0, 1) if abs(norm(v)[2]) < .9 else (1, 0, 0); F = frame_zy(v, u_)@rz(tour*i); u = (i+.5)/N; q = f(u)
            for j in range(sec): s.box(f'{n}_{i+1}{"abcd"[j]}', bone(u) if callable(bone) else bone, (q*larg, q*(1.88 if sec > 2 else 1.52)*(plat if j == 0 else 1), l*1.15-.03*j), (I[i]+I[i+1])/2, F@rz(180/sec*j if sec > 2 else 45*j), mat, 'nsewud', den, lt=g+(.06 if mat == 'mochi' else s.raie)*(i%2), **p)
        return I
    def goutte(s, n, bone, c, L, r, mat='mochi', **p):
        """une goutte qui pend"""
        c = V(*c); s.box(n+'_cou', bone, (r*.95, L*.62, r*.95), c-V(0, L*.31, 0), I3, mat, 'nsewd', 4, **p); s.box(n+'_col', bone, (r*1.35, L*.3, r*1.35), c-V(0, L*.10, 0), ry(45), mat, 'nsewud', 4, **p)
        for j in range(2): s.box(f'{n}_ventre{j+1}', bone, (r*1.55, r*1.75, r*1.55-.04*j), c-V(0, L*.72, 0), ry(45*j), mat, 'nsewud', 4, lt=.2, **p)
        s.box(n+'_bout', bone, (r*.9, r*.9, r*.9), c-V(0, L*.72+r*1.05, 0), ry(20), mat, 'nsewud', 4, **p)
    def coulure(s, n, bone, c, R, L, w, e, mat='cire', **p):
        """une coulure contre une paroi (Z local = vers l'exterieur) : c est son sommet"""
        c = V(*c); q = lambda k, y, t, z, a=0, **o: s.box(f'{n}_{k}', bone, t, c+R@V(0, y, z), R@rz(a), mat, 'nsewud', 4, **{**p, **o}); q('a', -L/2, (w, L, e), e*.2); q('b', -L+w*.1, (w*1.3, w*1.35, e*1.5), e*.42, lt=p.get('lt', 0)+.4); q('c', -L-w*.72, (w*.8, w*.6, e*1.1), e*.36)
    def feu(s, n, parent, c, h, r=None, R=I3, eclat=0., bleu=True):
        """une flamme et son os : l'animation la fait trembler"""
        r = r or h*.24; c = V(*c); s.bone(n, parent, c); T = ((.0, .26, 1.6, 0), (.0, .26, 1.6, 45), (.18, .48, 1.95, 22), (.18, .48, 1.95, 67), (.42, .68, 1.4, 10), (.42, .68, 1.35, 55), (.62, .86, .86, 40), (.80, 1.06, .42, 5))
        for k, (a, b_, w_, t) in enumerate(T): s.box(f'{n}_{k+1}', n, (r*w_, h*(b_-a), r*w_-.02*k), c+R@V(.34*r*math.sin(4.4*b_), h*(a+b_)/2, .2*r*math.sin(3*b_)), R@ry(t), 'flamme', 'nsewud', 5, v0=1-b_, v1=(1-a)*(1 if bleu else .9), lt=eclat)
    def bougie(s, n, bone, c, r, h, R=I3, mat='cire', graine=1, flamme=None, feu=None, larmes=3, tors=0., os_feu=None):
        """bougie entamee : corps, bourrelet de cire fondue, larmes, meche, flamme (os n_feu)"""
        c = V(*c); g = RS(graine); K = max(1, int(round(h/6))) if tors else 1
        for k in range(K):
            for j in range(3): s.box(f'{n}_corps{k+1}{"abc"[j]}', bone, (r*1.12, h/K+.05, r*1.92-.02*j), c+R@V(0, h*(k+.5)/K, 0), R@ry(60*j+tors*k), mat, 'nsewud', 4, chaud=.55 if k == K-1 else 0)
        for j in range(6): a = 60*j+g.uniform(-9, 9); s.box(f'{n}_bord{j+1}', bone, (r*1.15, r*g.uniform(.55, .95), r*.62), c+R@V(0, h+r*.05, 0)+R@ry(a)@V(0, 0, r*.86), R@ry(a), mat, 'nsewud', 4, chaud=.8, lt=.4)
        for j in range(larmes): a = 360/larmes*j+g.uniform(-30, 30); s.coulure(f'{n}_larme{j+1}', bone, c+R@V(0, h+r*.2, 0)+R@ry(a)@V(0, 0, r*.9), R@ry(a), h*g.uniform(.25, .7), r*.52, r*.34, mat, lt=.35)
        s.box(n+'_meche', bone, (r*.26, r*1.0, r*.26), c+R@V(0, h+r*.45, 0), R@ry(20), 'charbon', 'nsewu', 5); H = feu or r*3.4; s.feu(flamme or n+'_feu', os_feu or bone, c+R@V(0, h+r*.6, 0), H, H*.25, R)
    def flocon(s, n, bone, c, F, r, e=.9, mat='glace', ram=2, **p):
        """cristal a six branches dans le plan X-Y du repere F"""
        c = V(*c); w = r*.115
        for j in range(3): s.box(f'{n}_coeur{j+1}', bone, (r*.22, r*.40, e*1.3-.03*j), c, F@rz(60*j), mat, 'nsewud', 4, **p)
        for i in range(6):
            G_ = F@rz(60*i); s.box(f'{n}_bras{i+1}', bone, (w, r*.86, e), c+G_@V(0, r*.55, 0), G_, mat, 'nsewud', 4, **p); s.box(f'{n}_bout{i+1}', bone, (w*1.6, w*1.6, e*1.1), c+G_@V(0, r*.96, 0), G_@rz(45), mat, 'nsewud', 4, **p)
            for k in range(ram):
                y = r*(.44+.24*k); l = r*(.30-.09*k)
                for q in (1, -1): s.box(f'{n}_ram{i+1}{k+1}{"d" if q > 0 else "g"}', bone, (w*.82, l, e*.86), c+G_@V(0, y, 0)+G_@rz(-55*q)@V(0, l/2, 0), G_@rz(-55*q), mat, 'nsewud', 4, **p)
    def tas(s, n, bone, c, t, graine, mat='neige', k=3, **p):
        """un paquet de neige : blocs ronds de travers"""
        g = RS(graine); t = V(*t) if np.ndim(t) else V(t, t, t)
        for i in range(k): s.rond(f'{n}_{i+1}', bone, V(*c)+g.uniform(-.17, .17, 3)*t, t*g.uniform(.66, .96, 3), fromE(g.uniform(-24, 24, 3)*[1, 2, 1]), mat, r=.2, lt=.3*i, **p)
    def glacon(s, n, bone, c, R, w, h, a=32): s.pic(n, bone, c, R, w, h, 'n_spk', 'glace', a)
    def vent(s, n, bone, r, y, N, w, h, mat, d=.5, a0=0., incl=0., pente=14., **p):
        """une couronne de nappes de vent autour de l'axe Y"""
        for i in range(N): a = a0+360/N*i; s.box(f'{n}_{i+1}', bone, (w, h, 0), pol(a, y+(i%3-1)*h*.12, r), ry(-a)@rx(incl)@rz(pente), mat, 'n', p.get('den', 3), d=d)
def vacille(g, noms, t, L, amp=.16):
    """les flammes tremblent"""
    for i, n in enumerate(noms): w = pi2*t/L; g.taille(n, 1+amp*.45*sin(2*w+1.9*i), 1+amp*sin(3*w+2.3*i)+amp*.5*sin(5*w+i), 1+amp*.45*cos(2*w+1.1*i)); g.tourne(n, 5*sin(2*w+1.3*i), 0, 6*sin(w+2.1*i))
CLAIR = .55                                                             # part de la lumiere du haut : les ombres sont deja peintes
