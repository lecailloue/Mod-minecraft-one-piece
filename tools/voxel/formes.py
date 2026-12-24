"""Formes et matieres communes a Perona, la glisse, la Lune, Law, la terre et la foret : matiere mate, ecorce, feuille, lune a crateres, vide etoile, nacre, bulles, sceaux."""
import re as regex
from lumieres import *
import seismes
BOI = hx('1a1009 321f10 503519 71502a 94703f b8935a dcbd84'); FEL = hx('0a2208 184010 2c6418 469026 6cb83c a0dc64 dcf9aa'); SEV = hx('1c5208 48941a 8cd634 c2f674 e6ffb4 ffffff'); FLR = hx('7c2050 c8487e f28ab0 ffc2d8 ffe8f0 ffffff')
Y.update(f_bois=(BOI, 1, 'bois'), f_boisc=(BOI, 1, 'bois'), f_feuille=(FEL, 1, 'feuille'), f_fleur=(FLR, 1, 'mat'), f_seve=(SEV, 1, 'vif'), f_lueur=(SEV, .80, 'lueur'), f_filet=(SEV, .56, 'filet'), f_vent=(hx('8ac070 b4dc98 d4f0c0 ecfbe0 fafff6 ffffff'), .42, 'filet'), f_plan=(SEV, .56, 'plan'), f_coque=(SEV, .24, 'coque'), f_rayon=(SEV, .40, 'rayon'))
def debut(m): return Y[m]
GENRES = {'mat', 'bois', 'feuille', 'lune', 'etoiles', 'nacre', 'sol', 'bulle', 'sceau', 'pointille', 'film'}
NAC2 = {}                                                               # nacre : la seconde couleur, par matiere
def range_(prefixe, plein=()):
    """les matieres d'un module : transparentes pour l'image, et sans ombre portee sauf celles de "plein" """
    pg.ALPHA.update(m for m, v in Y.items() if m.startswith(prefixe) and (v[1] < 1 or v[2] in ('feuille', 'etoiles')) and v[2] not in ('coque', 'voile')); pg.NOSOLID.update(m for m in Y if m.startswith(prefixe) and m not in plein)
range_('f_', ('f_bois', 'f_boisc', 'f_fleur'))
_r = RS(5); CRATERES = [(norm(_r.normal(size=3)), .05+.26*_r.uniform()**2.2) for _ in range(46)]
def motif(k, x, y, r_, an, n2):
    """un sceau dans le disque unite : (transparence, clarte de 0 a 1)"""
    al = np.zeros(x.shape); s = np.full(x.shape, .55); dg_ = np.degrees(an) % 360
    def met(m_, a, c): nonlocal al, s; al = np.where(m_, np.maximum(al, a), al); s = np.where(m_, c, s)
    cr = lambda a, b: (r_ > a) & (r_ < b); dent = lambda n, l, d=0.: np.abs(((dg_+d) % (360/n))-180/n)*math.pi/180*r_ < l
    def poly(n, R_, l, tour=0., pas=1):
        for i in range(n):
            a, b = [2*math.pi*(j/n)+math.radians(tour) for j in (i, i+pas)]; p0, p1 = V(R_*math.sin(a), R_*math.cos(a)), V(R_*math.sin(b), R_*math.cos(b)); v = p1-p0; L_ = np.hypot(*v); v = v/L_; u = (x-p0[0])*v[0]+(y-p0[1])*v[1]; d = np.abs((x-p0[0])*v[1]-(y-p0[1])*v[0]); met((d < l) & (u > 0) & (u < L_), .84, .86)
    met(r_ < .985, .13, .30)
    if k == 'lune':
        met(cr(.955, .985), .95, .98); met(cr(.905, .92), .75, .8); met(cr(.68, .70), .85, .9); met(cr(.33, .345), .7, .8); met(cr(.70, .74) & dent(60, .008), .75, .8); poly(12, .68, .008, 0, 5); poly(4, .33, .008)
        for i in range(8):
            a = 2*math.pi*i/8; u, v = x-.81*math.sin(a), y-.81*math.cos(a); d = np.hypot(u, v); q = (i-4)/4*.17; met(d < .080, .32, .25); met((d < .080) & (np.hypot(u-q, v) > (.080 if i else 9) if i != 4 else d < 9), .95, 1.); met((d > .080) & (d < .092), .9, .95)
        met((r_ < .20) & (np.hypot(x-.085, y) > .165), .95, 1.)
    elif k == 'sang':
        met(cr(.955, .985), .95, .85); met(cr(.90, .915), .8, .7); met(cr(.915, .955) & dent(72, .006), .8, .75); met(cr(.60, .622), .9, .85); poly(6, .60, .011, 0, 2); poly(6, .60, .006, 30, 2); met(cr(.30, .315), .8, .8); met(cr(.622, .90) & (np.abs(((dg_+15) % 30)-15)*math.pi/180*r_ < .055*(.90-r_)/.28), .88, .62); met(r_ < .12, .9, .95); met(cr(.12, .30) & dent(12, .010), .6, .6)
    elif k == 'terre':
        met(cr(.955, .985), .95, .95); met(cr(.80, .815), .8, .82); q = np.abs(((dg_ % 15)/15)-.5)*2; met(cr(.815, .955) & (np.abs((r_-.825)/.12-(1-q)) < .16), .9, .9); poly(6, .80, .012); poly(6, .46, .012, 30); met(cr(.18, .20), .85, .9)
        for i in range(6):
            a = 2*math.pi*(i+.5)/6; u = x*math.cos(a)-y*math.sin(a); v = x*math.sin(a)+y*math.cos(a)-.585; met((np.abs(u)+np.abs(v) < .075), .95, 1.); met((np.abs(u)+np.abs(v) > .095) & (np.abs(u)+np.abs(v) < .112), .8, .8)
        met((np.abs(x)+np.abs(y) < .10), .95, 1.)
    elif k == 'foret':
        met(cr(.965, .985), .85, .85)
        for f_ in (0, math.pi): met(np.abs(r_-(.895+.036*np.sin(18*an+f_))) < .011, .95, .9)
        met(cr(.44, .455), .8, .8); met(cr(.20, .214), .8, .85); met(cr(.30, .312), .5, .6)
        for i in range(8):
            a = 2*math.pi*i/8; u = np.abs(x*math.cos(a)-y*math.sin(a)); v = x*math.sin(a)+y*math.cos(a); L_ = .38 if i%2 == 0 else .28; w = (v-.46)/L_; b_ = .115*np.sin(np.pi*np.clip(w, 0, 1))**.8; m_ = (w > 0) & (w < 1); met(m_ & (u < b_), .42, .5); met(m_ & (np.abs(u-b_) < .012), .95, .95); met(m_ & (u < .008), .9, .9); met(m_ & (u < b_) & (np.abs(((w*7-u*9) % 1)-.5) < .10), .7, .75)
    else:                                                               # Law : un cercle gradue, des croix
        met(cr(.965, .985), .95, .95); met(cr(.93, .965) & dent(120, .003), .7, .8); met(cr(.89, .965) & dent(24, .005), .95, .95); met(cr(.80, .808), .6, .7); met(cr(.40, .409), .7, .8); met(cr(.809, .86) & (np.floor(dg_/7.5) % 4 == 0), .42, .6)
        for i in range(4): a = math.pi/2*i+math.pi/4; u, v = x-.60*math.sin(a), y-.60*math.cos(a); met((np.abs(u) < .014) & (np.abs(v) < .075) | (np.abs(v) < .014) & (np.abs(u) < .075), .95, 1.)
        met(((np.abs(x) < .006) | (np.abs(y) < .006)) & (r_ > .10) & (r_ < .80), .5, .6); met((np.abs(x) < .03) & (np.abs(y) < .10) | (np.abs(y) < .03) & (np.abs(x) < .10), .95, 1.)
    return al, s
AVANT_N = pm.paint
def paint(b, f, X):
    m = b.mat
    if m not in Y or Y[m][2] not in GENRES: return AVANT_N(b, f, X)
    R, A_, g = Y[m]; p = b.p; sd = seed(b.name)+ord(f); sb = seed(regex.sub(r'_\d+[abcd]?$', '', b.name)); U, W, w, h = X['U'], X['V'], X['w'], X['h']; sh = U.shape; n = X['n']; P = X['P']; M_ = len(R)-1; px = 1/b.den+.02; t = p.get('t', 0.); eS, eT, eB = np.minimum(U, w-U), W, h-W; d = np.minimum(eS, np.minimum(eT, eB)); k = W/max(h, .1); aot = np.clip((X['ao']-.14)/.64, 0, 1); n2 = vn(U, W, 1.5, sd)-.5; ny = float(n[1]); un = np.ones(sh); petit = min(w, h) < 1.1; ombre = 1.0*max(ny, 0)-1.3*max(-ny, 0)-.4*abs(n[0])
    if g == 'mat': s = p.get('b', .62)*M_+t+ombre+(.5-k)*.7+.6*n2+.5*(vn(P[..., 0]*.5+90, P[..., 1]*.5+P[..., 2]*.4+90, 1., 7)-.5); s = s if petit else np.where(eT < px, s+.7, np.where(eB < px, s-.5, s)); return rampe(R, np.clip(s*(.66+.34*aot), 0, M_)), un, np.full(sh, float(p.get('gl', 0)))
    if g == 'bois':                                                     # ecorce : sillons dans la longueur (Z de la boite), noeuds, mousse sur le dessus
        q = X['ly'] if f in 'ew' else X['lx']; z = X['lz'] if f not in 'ns' else X['ly']; c = vn(q*1.35+60, z*.22+40+(sb % 23), 1., sb % 97); s = 2.7+t+(1.0 if m == 'f_boisc' else 0)+ombre*.9+2.0*(c-.5)+.6*n2; s = np.where(c < .30, s-1.1, np.where(c > .74, s+.8, s)); s = s if petit else np.where(eS < px, s+.3, s); col = rampe(R, np.clip(s*(.60+.40*aot), 0, M_)); mo = vn(P[..., 0]*.30+90, P[..., 2]*.30+P[..., 1]*.12+90, 1., 31)+.35*max(ny, 0)-p.get('mousse', .80)
        return np.where((mo > 0)[..., None], rampe(FEL, np.clip(2.4+1.6*n2+ombre*.6+6*np.clip(mo, 0, .2), 0, 6)*(.6+.4*aot)), col), un, np.zeros(sh)
    if g == 'feuille':                                                  # une demi-feuille : U court depuis la nervure, W va de la pointe a la tige
        u = (U if p.get('cote', 1) > 0 else w-U)/w; v = 1-k; bo = np.clip(np.sin(np.pi*np.clip(v*.94+.03, 0, 1))**.72*(1-.12*(np.modf(v*5.5)[0] > .62)), 0, 1); s = p.get('b', 3.8)+t+ombre*.6+.8*n2+1.1*(v-.4); s = np.where(u < .10, s+1.4, s); s = np.where(np.abs(((v*6-u*2.2) % 1)-.5) < .12, s+.8, s); s = np.where((u > bo-.16) & (u > .10), s-.8, s); return rampe(R, np.clip(s, 0, M_)), np.where(u < bo, 1., 0.), np.full(sh, float(p.get('gl', 0)))
    if g == 'lune':                                                     # crateres en relief, mers sombres : calcules sur la sphere
        D_ = P-V(*p['centre']); D_ = D_/np.maximum(np.linalg.norm(D_, axis=-1, keepdims=True), 1e-6); L_ = norm(V(-.45, .75, -.6)); s = M_*.66+t+.55*(vn(D_[..., 0]*9+40, D_[..., 1]*9+D_[..., 2]*5+40, 1., 3)-.5)+.5*n2; me = .6*vn(D_[..., 0]*2.4+20, D_[..., 1]*2.4+20, 1., 11)+.4*vn(D_[..., 2]*2.6+30, D_[..., 0]*2.+D_[..., 1]*1.4+30, 1., 12); s = s-1.5*np.clip((me-.52)/.12, 0, 1)
        for c, ra in CRATERES:
            co = np.clip(D_@c, -1, 1); q = np.arccos(co)/ra; cote = ((D_-c)@L_)/ra; s = np.where(q < .86, s-.8+.5*q*q-.7*cote, np.where(q < 1.12, s+1.3-.6*np.abs(q-1)/.14-.9*cote, s)); s = np.where((q > 1.12) & (q < 1.5) & (ra > .16), s+.35, s)
        return rampe(R, np.clip(s+.6*(D_@L_), 0, M_)), un*A_, un
    if g == 'etoiles':                                                  # le vide derriere le ciel dechire : nebuleuses, etoiles, bord dechiquete
        x, y = (2*U-w)/w, (2*W-h)/h; bo = np.clip(1-np.abs(x)**2.2, 0, 1)**.8*(.80+.42*(vn(x*17+60, x*0+(y > 0)*9, 1., 5)-.5)); q = np.abs(y)/np.maximum(bo, .02); ne = .6*vn(U*.10+30, W*.10+30, 1., 21)+.4*vn(U*.26+30, W*.26+30, 1., 22); et = h2(X['iu'], X['iv'], np.full(sh, 77)); s = .5+3.*np.clip(ne-.44, 0, 1)*2.2+t; s = np.where(et > .988, 6, np.where(et > .972, 4.2, s)); return rampe(R, np.clip(s, 0, M_)), np.where(q < 1, 1., 0.), un
    if g in ('nacre', 'sol', 'film'):                                   # irise : deux couleurs qui glissent l'une dans l'autre
        R2 = NAC2.get(m, R); q = np.clip(.5+.55*np.sin(P[..., 0]*.17+P[..., 1]*.23+P[..., 2]*.14+2.6*(vn(P[..., 0]*.09+40, P[..., 2]*.09+P[..., 1]*.07+40, 1., 9)-.5)+p.get('phase', 0.)), 0, 1); q = np.round(q*6)/6
        if g == 'nacre':
            s = M_*.60+t+ombre*.8+(.5-k)*.6+.5*n2; re = np.abs((U*.8+W*.55+sd % 7) % 8.-2.) < .6; s = np.where(re, s+.9, s); ar = (d < px) if p.get('bord', 1) == 1 else (eT < px) if p.get('bord') == 2 else np.zeros(sh, bool); s = s if petit else np.where(ar, s+1.1, s); al = un*A_
            if A_ < 1: al = np.where(re, A_+.16, al); al = np.where(ar, min(.95, A_+.34), al)
        elif g == 'film': re = np.abs((U*.7+W*.5+sd % 9) % 13.-3.) < .55; s = M_*.62+t+.7*n2; al = np.where(re, A_*2.2, A_*(1+.4*n2)); al = np.where(d < px, A_*p.get('bord', 2.4), al); s = np.where(re | (d < px), s+1.3, s); al = np.maximum(al, .11)
        else:
            x, y = (2*U-w)/w, (2*W-h)/h; r_ = np.hypot(x, y); u = (x*1.0+y*.62)*p.get('ray', 5.); re = np.abs((u+20) % 3.1-1.) < .34; re2 = np.abs((u+20) % 3.1-1.75) < .10; s = M_*.58+t+.6*n2+.5*r_; al = np.where(re, A_+.26, np.where(re2, A_+.34, A_*(.80+.30*r_))); s = np.where(re | re2, M_-.2, s); bo = 1-.035*(1+np.sin(np.arctan2(x, y)*17+2*np.sin(np.arctan2(x, y)*5)))*.5; al = np.where((r_ > bo-.035) & (r_ < bo), .95, np.where((r_ > bo-.10) & (r_ < bo-.075), .7, al)); s = np.where(r_ > bo-.035, M_, s); al = np.where(r_ < bo, al, 0)
        c = rampe(R, np.clip(s, 0, M_))*(1-q[..., None])+rampe(R2, np.clip(s, 0, len(R2)-1))*q[..., None]; return c, np.clip(al, 0, 1), un
    if g == 'bulle':                                                    # une bulle de savon : un cercle fin irise, un reflet, presque rien dedans
        R2 = NAC2.get(m, R); x, y = (2*U-w)/w, (2*W-h)/h; r_ = np.hypot(x, y); an = np.arctan2(x, y); e = max(.10, 2.2*px/w); q = (.5+.5*np.sin(2*an+1))[..., None]; bo = (r_ < .97) & (r_ > .97-e); rf = (np.hypot(x+.40, y+.42) < .20) | (np.hypot(x+.12, y+.66) < .09); al = np.where(r_ < .97, .16+.20*r_**4, 0); al = np.where(bo, .80, al); al = np.where(rf & (r_ < .97), .95, al); s = np.where(rf, M_, np.where(bo, M_*.72, M_*.55)); return rampe(R, s)*(1-q)+rampe(R2, np.clip(s, 0, len(R2)-1))*q, al, un
    if g == 'pointille': z = (X['lx']/p.get('pas', 3.)+40) % 1; al = np.where(z < .58, A_, 0); return rampe(R, np.full(sh, M_*.95)), al, un
    x, y = (2*U-w)/w, -(2*W-h)/h; r_ = np.hypot(x, y); al, s = motif(p['motif'], x, y, r_, np.arctan2(x, y), n2); al = np.clip(al*A_, 0, 1); al = np.where(al < .11, 0, al); return rampe(R, np.clip(s*M_+t+.4*n2, 0, M_)), al, un
pm.paint = paint
class N(E):
    def sphere(s, n, bone, c, R, mat, nlat=8, nlon=16, den=2, cap=(0., 180.), **p):
        """une sphere en facettes tournees vers l'exterieur ; cap : bande de latitude, du haut (0) vers le bas (180)"""
        c = V(*c); a0, a1 = cap
        for i in range(nlat):
            th = math.radians(a0+(a1-a0)*(i+.5)/nlat); dt = math.radians((a1-a0)/nlat); m = max(8, int(round(nlon*math.sin(th))))
            for j in range(m):
                ph = 2*math.pi*(j+.5*(i%2))/m; d = V(math.sin(th)*math.sin(ph), math.cos(th), -math.sin(th)*math.cos(ph)); haut = V(-math.cos(th)*math.sin(ph), math.sin(th), math.cos(th)*math.cos(ph)); F = np.stack([np.cross(haut, -d), haut, -d], 1); bas = math.sin(max(th, 0)+dt/2) if th < math.pi/2 else math.sin(th-dt/2); s.box(f'{n}_{i+1}_{j+1}', bone, (2*R*math.tan(math.pi/m)*min(1, bas)*1.02, 2*R*math.tan(dt/2)*1.02, 0), c+d*R, F, mat, 'n', den, centre=tuple(c), **p)
    def lune_(s, n, bone, c, R, mat, **p): s.sphere(n, bone, c, R, mat, **p)
    def feuille(s, n, bone, c, d, haut, L_, w, mat='f_feuille', pli=26, den=3, **p):
        """une feuille pliee sur sa nervure : c est la tige, d la direction, haut le dessus"""
        d = norm(d); z = norm(np.asarray(haut, float)-d*np.dot(haut, d)); x = np.cross(d, z)
        for q in (1, -1): a = math.radians(pli); e = x*q*math.cos(a)+z*math.sin(a); nz = np.cross(e, d)*q; F = np.stack([e*q, d, np.cross(e*q, d)], 1); s.box(f'{n}_{"ab"[q < 0]}', bone, (w/2, L_, 0), V(*c)+d*L_/2+e*w/4, F, mat, 'ns', den, cote=q, **p)
    def etincelle(s, n, bone, c, t, mat, den=2, rayons=4, **p): [s.box(f'{n}_{j}', bone, (t, t, 0), c, (I3, ry(90), rx(90))[j], mat, 'n', den, rayons=rayons, **{'dur': 1.1, **p}) for j in range(3)]
    def bulle(s, n, bone, c, t, mat, den=3): [s.box(f'{n}_{j}', bone, (t, t, 0), c, (I3, ry(90), rx(90))[j], mat, 'n', den) for j in range(3 if t > 3 else 2)]
    def cercle(s, n, bone, R, y, larg, mat, a0=0., a1=360., pas=5., face='haut', den=2, c=(0, 0, 0), **p):
        """une bande peinte le long d'un cercle horizontal ; face : 'haut' (a plat) ou 'cote' (debout)"""
        k = max(6, int(abs(a1-a0)/20)); P_ = [tuple(V(*c)+pol(a, y, R)) for a in np.linspace(a0, a1, k+1)]; larg = larg if np.ndim(larg) else [larg]*4; return s.filet(n, bone, P_, larg, (.02, 1, .02) if face == 'haut' else (lambda m: V(m[0]-c[0], .001, m[2]-c[2])), mat, pas, den, croix=False, **p)
    def croissant(s, n, bone, R, ep, larg, mat_corps, mat_fil, mat_voile=None, ouvert=150., C=(0, 0, 0), F=I3, pas=5., den=3, sens=1):
        """un croissant de lune : une lame epaisse le long d'un arc, son tranchant dehors ; dans le plan XZ du repere F, le ventre vers -Z"""
        C = V(*C); a = np.radians(np.linspace(-ouvert/2, ouvert/2, 13)); P_ = [tuple(C+F@V(R*math.sin(q), 0, -R*math.cos(q))) for q in a]; k = len(s.boxes); s.lame(n, bone, P_, [.3, larg*.45, larg*.8, larg, larg*.8, larg*.45, .3], ep, tuple(F@V(0, 1, 0)), sens, pas, False, den)
        for b in s.boxes[k:]: b.mat = mat_fil if regex.search(r'_f\d+$', b.name) else mat_corps; b.p['b'] = {'a': .60, 'b': .74, 'd': .42}.get(regex.search(r'_([a-z])\d+$', b.name).group(1), .7)
        if mat_voile: s.filet(n+'_voile', bone, P_, [.4, larg*1.1, larg*1.9, larg*2.3, larg*1.9, larg*1.1, .4], tuple(F@V(0, 1, 0)), mat_voile, pas*1.2, 2, croix=False)
