"""Les ames du fruit de Brook : l'ame errante (un crane anguleux dans sa flamme verte), les feux follets, le titan spectral (couronne de feu, longs bras
griffus, coeur de lumiere, queue de fumee) et leurs effets. Tout eclaire de lui-meme ; l'aura, la fumee et les voiles sont a demi transparents.
"""
from pates import *
from rig import repere, lisse
OSE = hx('06180c 14401f 2f7440 5cab6c 8fcf9f a6e2b4 bdf2c8 dcf9e6 f6fff9'); AUR = hx('1c5a1c 3c8c30 5cb844 86dc58 a8f070 c8fa8c e6ffb8 fbffe4'); TRA = hx('1f6a4c 3c9468 62b884 86d49c aae8b4 cdf6d2 effff2'); SPE = hx('0a4a36 13674e 2c8f5e 4cb676 6cd48c 8ee8a6 b4f5c2 d8fcdc f8fff4'); AUT = hx('0c5a3e 1d7f50 2ea75c 4fcf74 7fed98 b2f8c2 e2fee4')
COU = hx('14803a 2cb052 5cd87a 8cee9e bcf9c6 e2fde2 fbfff6'); TRO = hx('020a06 05160d 0a2416 123822 1c5032'); DEN = hx('7ea860 a8cc80 cce8a4 e6f8c4 f8fee8'); GLC = hx('0c4a5a 1c7c8c 3cb0b4 74dcd4 a8f4e8 d4fff6 ffffff'); ROC = hx('101a15 1e2c25 31433a 48604f 628070 86a896')
#             palette, transparence (1 : plein), genre de dessin
Y = dict(y_crane=(OSE, 1, 'os'), y_noir=(TRO, 1, 'trou'), y_dent=(DEN, 1, 'os'), y_corps=(SPE, 1, 'fibre'), y_tete=(SPE, 1, 'os'), y_couronne=(COU, 1, 'vif'), y_coeur=(AUR, 1, 'vif'), y_clair=(SPE, 1, 'vif'), y_roche=(ROC, 1, 'os'),
         y_aura=(AUR, .50, 'feu'), y_flamme=(AUR, .82, 'feu'), y_voile=(AUR, .24, 'voile'), y_fumee=(TRA, .44, 'fumee'), y_aurat=(AUT, .50, 'feu'), y_brume=(SPE, .34, 'fumee'), y_vif=(COU, .80, 'feu'), y_rayon=(AUR, .42, 'rayon'), y_pilier=(COU, .40, 'rayon'), y_glace=(GLC, .72, 'fumee'), y_arc=(COU, .85, 'arc'), y_givre=(GLC, .9, 'arc'), y_plan=(AUR, .50, 'plan'), y_plant=(AUT, .46, 'plan'), y_planc=(COU, .62, 'plan'), y_coque=(OSE, .20, 'coque'), y_coquet=(SPE, .16, 'coque'), y_coquel=(AUR, .20, 'coque'), y_filet=(TRA, .54, 'filet'), y_filetl=(AUR, .50, 'filet'), y_filett=(AUT, .50, 'filet'), y_filetc=(COU, .74, 'filet'), y_lueur=(COU, .92, 'lueur'), y_lueurl=(AUR, .85, 'lueur'), y_anneau=(COU, .80, 'anneau'), y_note=(AUR, 1, 'os'), y_lueurg=(GLC, .85, 'lueur'), y_anneaul=(AUR, .75, 'anneau'), y_lueurs=(AUT, .40, 'lueur'), y_trait=(GLC, .75, 'trait'), y_ligne=(AUR, 1, 'vif'), y_plang=(GLC, .6, 'plan'))
pg.ALPHA |= {m for m, v in Y.items() if v[2] in ('arc', 'plan', 'filet', 'lueur', 'anneau', 'trait')}; pg.NOSOLID |= {m for m, v in Y.items() if v[1] < 1}|{'y_coeur', 'y_clair', 'y_couronne'}
snap = lambda q: 1-(1-min(1., max(0., q)))**3                          # part vite, se pose (et y reste)
def rampe(R, s, q=8): m = len(R)-1; s = np.clip(np.round(np.asarray(s, float)*q)/q, 0, m); i = np.minimum(s.astype(int), m-1); f = (s-i)[..., None]; return R[i]*(1-f)+R[i+1]*f
COEUR = V(0, 44.5, -7)
AVANT = pm.paint
def paint(b, f, X):
    m = b.mat
    if m not in Y: return AVANT(b, f, X)
    R, A_, g = Y[m]; p = b.p; sd = seed(b.name)+ord(f); U, W, w, h = X['U'], X['V'], X['w'], X['h']; sh = U.shape; gl = np.ones(sh); al = np.full(sh, float(A_)); aot = np.clip((X['ao']-.14)/.64, 0, 1); px = 1/b.den+.02; M_ = len(R)-1; t = p.get('t', 0.); n = X['n']
    eT, eB, eS = W, h-W, np.minimum(U, w-U); k = W/max(h, .1); n2 = vn(U, W, 1.5, sd)-.5; petit = min(w, h) < 1.1; v = p.get('v0', 0.)+(p.get('v1', 1.)-p.get('v0', 0.))*(1-k)
    if g == 'os':                                                       # os lisse : facettes claires devant et dessus, flancs plus verts
        s = ({'y_crane': .73, 'y_tete': .70, 'y_dent': .62, 'y_note': .60}.get(m, 0)*M_ if m != 'y_roche' else 2.2)+t+.85*max(n[1], 0)-1.5*max(-n[1], 0)-.85*abs(n[0])-(.7 if n[2] > .5 else 0)+(.5-k)*.8+.45*n2+(np.clip(X['P'][..., 1]*.10, -.8, .8) if m == 'y_crane' else 0)+(0 if petit else 1.05*(np.modf(np.abs(np.sin(np.floor((U+sd%5)/2.9)*12.9+np.floor((W+sd%3)/2.3)*78.2+sd%50)*437.5))[0]-.5)); s = s if petit else np.where(eB < px, s-.6, np.where(eT < px, s+.8, np.where(eS < px, s+.35, s))); col = rampe(R, np.clip(s*(.66+.34*aot), 0, M_))
    elif g == 'trou': d = np.minimum(eS, np.minimum(eT, eB)); col = rampe(R, np.clip(2.6-1.6*np.clip(d/(.35*min(w, h)+1e-6), 0, 1)+.5*n2+t, 0, M_))
    elif g == 'fibre':                                                  # chair de lumiere : fils dans la longueur, de plus en plus claire vers le coeur
        d = np.linalg.norm(X['P']-COEUR, axis=-1); sf = p.get('fil', sd); c = vn((U-w/2)*1.5+40+sf % 50, (X['P'][..., 1]+60)*.12, 1., sf+4)-.5; s = 4.0+t+3.4*np.clip(1-d/p.get('portee', 19.), 0, 1)**1.2+1.9*c+.5*max(n[1], 0)-.9*max(-n[1], 0)-.5*(n[2] > .4)+.4*n2; s = s+1.7*(1-np.abs(2*U/w-1)**1.7)-1.05 if w > 1.3 else s+.4; col = rampe(R, np.clip(s*(.76+.24*aot), 0, M_))
    elif g == 'vif': d = np.minimum(eS, np.minimum(eT, eB)); s = M_*.62+t+1.3*np.clip(d/(min(w, h)*.32+1e-6), 0, 1)+.4*n2; col = rampe(R, np.clip(s, 0, M_))
    elif g == 'feu':                                                    # langue de feu : bords vifs, coeur transparent, quelques crans
        s = M_*.36+t+M_*.34*v+1.0*(vn(U*.7, W*.4, 1., sd+3)-.5); bord = eS < max(px, .16*w); s = np.where(bord, s+1.25, s); al = np.where(bord, min(1, A_+.26), al*(1-.18*v)); al = np.where((eS < px) & (vn(W*1.1, W*0, 1., sd+7) > .80) & (w > 1.6), 0, al); col = rampe(R, np.clip(s, 0, M_))
    elif g == 'plan':                                                   # des langues de feu peintes : contour vif, interieur transparent, halo
        x, y = X['lx']+p['centre'][0], X['ly']+p['centre'][1]; q0 = 1.5*(vn(x+200, y+200, 3.4, p.get('graine', 3))-.5); D_ = np.full(sh, 99.); Vv = np.zeros(sh); H_ = np.ones(sh)
        for P_, l_ in p['traits']:
            for (cx, cy), hw, vv in zip(P_, l_, np.linspace(0, 1, len(P_))): d = np.hypot(x-cx, y-cy)-hw; m_ = d < D_; D_ = np.where(m_, d, D_); Vv = np.where(m_, vv, Vv); H_ = np.where(m_, hw, H_)
        D_ = D_+q0*.42*np.clip(H_, .2, 1.4); q = np.clip(-D_/np.maximum(H_, .4), 0, 1); f_ = vn(x*.9+60, y*.34+60, 1.3, p.get('graine', 3)+4)-.5; dedans = D_ < 0
        if p.get('noyau'): s = M_*(.56+.30*Vv)+t+1.5*f_+1.3*q; al = np.where(dedans, A_*np.clip(.45+1.4*q, 0, 1.12), 0)
        else:
            bord = dedans & (D_ > -max(px, p.get('trait', .45))); s = M_*(.40+.26*Vv)+t+1.4*f_+np.where(q > .52, .8, 0); s = np.where(bord, s+1.5, s); al = np.where(dedans, A_*(1+.25*(q > .52)-.15*Vv), 0); al = np.where(bord, min(.92, A_+.28), al)
            halo = (~dedans) & (D_ < 1.5); al = np.where(halo, .18*(1-D_/1.5)+.07, al); s = np.where(halo, M_*.42, s)
        if p.get('fondu'): al = al*np.clip(.18+Vv/p['fondu'], 0, 1)
        al = np.where(al < .11, 0, al); col = rampe(R, np.clip(s, 0, M_))
    elif g == 'coque':                                                  # la legere couche transparente posee par-dessus le modele : a peine teintee, aretes claires, un reflet
        d = np.minimum(eS, np.minimum(eT, eB)) if p.get('arete', 1) else eS; s = M_*.70+t+.8*n2; re = np.abs((U*.8+W*.55+sd%7)%9.-2.2) < .55; al = A_*(1+.5*n2)*(p.get('creux', 1.) if p.get('creux', 1.) == 1 else np.where(d < 2.2, 1., p['creux'])); al = np.where(re & (d > px*1.5), al*1.7, al); ar = (d < px) & (p.get('arete', 1) > 0); al = np.where(ar, A_+.15, al); s = np.where(ar, s+1.0, np.where(re, s+.8, s)); col = rampe(R, np.clip(s, 0, M_)); al = np.maximum(al, .11)
    elif g == 'filet':                                                  # fumee lisse : la largeur est peinte, sans cran d'un troncon a l'autre
        x, y = X['lx'], X['ly']+p['lg']/2; a = p['a0']+y; gr = p.get('graine', 3); l = np.maximum(p['l0']+(p['l1']-p['l0'])*y/p['lg'], .05); v = p['v0']+(p['v1']-p['v0'])*np.clip(y/p['lg'], 0, 1); l = l*(1+.22*(vn(a*.42+30+50*(x > 0), a*0+5, 1., gr)-.5)); d = l-np.abs(x); d = np.where((y >= -x*p['m0']-.15) & (y < p['lg']+x*p['m1']+.15), d, -9.); f_ = vn(x*.9+50, a*.15+20, 1., gr+2)-.5; dedans = d > 0
        if p.get('noyau'): q = np.clip(d/np.maximum(l, .3), 0, 1); s = M_*.66+t+1.3*f_+1.2*q; al = np.where(dedans, A_*np.clip(.4+1.3*q, 0, 1.1)*(1-.4*v), 0)
        else: s = M_*.52+t+1.6*f_; bord = dedans & (d < np.maximum(px, .16*l)); s = np.where(bord, s+1.6, s); al = np.where(bord, A_+.24, np.where(dedans, A_*(1+.5*f_), 0))*(1-.25*v)
        al = np.where(al < .11, 0, al); col = rampe(R, np.clip(s, 0, M_))
    elif g == 'lueur':                                                  # une lumiere ronde, avec ou sans rayons
        x, y = (2*U-w)/w, (2*W-h)/h; r_ = np.hypot(x, y); an = np.arctan2(x, y); q = np.clip(1-r_, 0, 1); br = p.get('rayons', 0); e = np.ones(sh) if not br else .35+.65*np.clip(.5+.5*np.cos(br*an+1.3*np.sin(3*an))+.35*np.cos(2.7*br*an+2), 0, 1); al = np.clip(A_*np.clip(q*1.25, 0, 1)**p.get('dur', 1.5)*np.where(q > .62, 1, e), 0, 1); al = np.round(al*12)/12; al = np.where(al < .11, 0, al); s = M_*(.34+.72*q)+t+.5*n2; col = rampe(R, np.clip(s, 0, M_))
    elif g == 'anneau':                                                 # le cercle d'invocation : deux cercles, des marques, une lueur
        x, y = (2*U-w)/w, (2*W-h)/h; r_ = np.hypot(x, y); an = (np.degrees(np.arctan2(x, y))+360)%360; se = np.floor(an/7.5); ha = np.modf(np.abs(np.sin(se*12.9+3.1)*437.5))[0]; in_ = np.abs(an/7.5-se-.5) < .30; cr = lambda a_, b_: (r_ > a_) & (r_ < b_); al = np.where(r_ < .97, .10+.16*np.clip((r_-.45)/.5, 0, 1), 0); s = np.full(sh, M_*.34)+n2
        for m_, a_, s_ in ((cr(.93, .985), .92, .92), (cr(.885, .90), .7, .7), (cr(.70, .722), .8, .8), (cr(.745, .855) & in_ & (ha > .30) & ~(cr(.785, .815) & (ha > .65)), .85, .86), (cr(.40, .418), .55, .6), (cr(.985, 1.0), .3, .5)): al = np.where(m_, a_, al); s = np.where(m_, M_*s_+.6*n2, s)
        for q_ in range(3): u_ = np.abs(((an-60*q_) % 180)-90); ta = np.abs(np.sin(np.radians(an-60*q_)))*r_; m_ = (np.abs(ta-.35) < .011) & (r_ < .70); al = np.where(m_, .7, al); s = np.where(m_, M_*.75, s)
        al = np.where(al < .11, 0, al); col = rampe(R, np.clip(s, 0, M_))
    elif g == 'fumee': s = M_*.42+t+1.1*(vn(U*.9+sd % 50, W*.2, 1., sd+3)-.5); bord = eS < max(px, .14*w); s = np.where(bord, s+2.0, s); al = np.where(bord, min(1, A_+.32), al); col = rampe(R, np.clip(s, 0, M_))
    elif g == 'voile': s = M_*.45+t+.9*n2; d = np.minimum(eS, np.minimum(eT, eB)); s = np.where(d < px, s+1.2, s); al = np.where(d < px, A_+.20, al); col = rampe(R, np.clip(s, 0, M_))
    elif g == 'trait': x = np.abs(2*U/w-1); d = vn(U*1.6+9, W*.22+sd%40, 1., sd)-.5; al = np.where(x < .95*(1-(1-k)*.0)*np.clip(k*6, 0, 1)*np.clip((1-k)*5, 0, 1)+.1*d, A_*(.45+.75*(1-x)), 0); al = np.where(al < .11, 0, al); s = M_*(.45+.5*(1-x))+1.2*d+t; col = rampe(R, np.clip(s, 0, M_))
    elif g == 'rayon': al = np.clip(A_*(1.5-1.5*v), .10, 1); s = M_*.95-1.6*v+.4*n2; col = rampe(R, np.clip(s, 0, M_)); al = np.where(eS < px, al*.7, al)
    else:                                                               # trainee d'un coup : bord exterieur vif, arriere dechiquete
        q = 1-k; d = .60*vn(U*.35+7, W*1.1, 1., 5)+.40*vn(U*.8, W*2., 1., 9); al = np.where(d < 1.15*q**.6-.02+p.get('d', 0), np.clip(A_*(.35+.9*q), .2, 1), 0); s = M_*(.30+.70*q**1.4)+.7*(d-.5)+t; col = rampe(R, np.clip(s, 0, M_))
    return col, al, gl
pm.paint = paint
class A(D):
    def rond(s, n, bone, c, taille, R=I3, mat='y_crane', r=.22, niv=1, **p):
        T_ = V(*taille) if np.ndim(taille) else V(taille, taille, taille); e = r*min(T_); q = .32*e; den = p.pop('den', 4)
        for k, d in enumerate([(0, e, e), (e, 0, e), (e, e, 0)]+([(q, q, e), (q, e, q), (e, q, q)] if niv > 1 else [])): s.box(f'{n}_{"abcdef"[k]}', bone, T_-2*V(*d)-.02*k, c, R, mat, 'nsewud', den, **p)
    def ruban(s, n, os_, pts, larg, ep=1.3, face=(0, 0, -1), mat='y_aura', pas=2.4, coeur=None, faces='nsew', marge=1.05, den=4, **p):
        """un ruban le long d'une courbe, de la base a la pointe ; os_ : nom, ou fonction de 0 a 1 ; coeur : matiere d'un second ruban plus etroit au milieu"""
        C = courbe(pts); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; N = max(2, int(round(L[-1]/pas))); I = np.stack([np.interp(np.linspace(0, L[-1], N+1), L, C[:, j]) for j in range(3)], 1); f_ = np.asarray(face, float)
        for i in range(N):
            u = (i+.5)/N; y = I[i+1]-I[i]; l = np.linalg.norm(y); y = y/l; z = f_-y*np.dot(f_, y); z = norm(z) if np.linalg.norm(z) > .05 else norm(np.cross(y, (1, .1, .2))); F = np.stack([np.cross(y, -z), y, -z], 1); w = float(np.interp(u, np.linspace(0, 1, len(larg)), larg)); e = ep*(1-.55*u); o = os_(u) if callable(os_) else os_; q = dict(p); q.setdefault('v0', i/N); q.setdefault('v1', (i+1)/N); q.setdefault('fil', seed(n))
            s.box(f'{n}_{i+1}', o, (w, l*marge, e), (I[i]+I[i+1])/2, F, mat, faces, den, **q)
            if coeur and w > 1.2: s.box(f'{n}_{i+1}c', o, (w*.42, l*1.0, e*.62), (I[i]+I[i+1])/2, F, coeur, faces, den, **q)
        return I
    def plan(s, n, os_, traits, O, F, mat='y_plan', coupe=None, den=4, **p):
        """un plan de repere F (Z : normale) passant par O, ou sont peintes des flammes ; traits : (points dans le monde, demi-largeurs) ; coupe : hauteur ou l'on passe du premier os au second"""
        O = V(*O); T_ = []
        for P_, l_ in traits: C = courbe(P_, 10); Q = (C-O)@F; T_.append((Q[:, :2], np.interp(np.linspace(0, 1, len(C)), np.linspace(0, 1, len(l_)), l_)))
        A_ = np.concatenate([np.c_[q, l] for q, l in T_]); x0, x1, y0, y1 = (A_[:, 0]-A_[:, 2]).min()-1.6, (A_[:, 0]+A_[:, 2]).max()+1.6, (A_[:, 1]-A_[:, 2]).min()-1.6, (A_[:, 1]+A_[:, 2]).max()+1.6; Y_ = [y0, y1] if coupe is None else [y0, coupe, y1]; O_ = [os_] if coupe is None else os_
        for i, (a, c) in enumerate(zip(Y_, Y_[1:])): m = ((x0+x1)/2, (a+c)/2); s.box(f'{n}_{i+1}', O_[i], (x1-x0, c-a, 0), O+F@V(*m, 0), F, mat, 'n', den, centre=m, traits=T_, graine=seed(n)%97, **p)
    def langue(s, n, parent, pts, larg, face=(0, 0, -1), mat='y_plan', croix=0., bones=True, ep=1., noyau=.56, **p):
        """une langue de feu : une enveloppe a demi transparente, deux noyaux plus clairs devant et derriere (l'epaisseur) ; un os a la base (n), un autre pour la pointe (n_b) qui fouette ; larg : largeurs de la base a la pointe"""
        C = courbe(pts); m = C[len(C)//2]; P0, P1 = V(*pts[0]), C[-1]; haut = norm(P1-P0); f_ = np.asarray(face, float); p.setdefault('den', 3); h = float(np.dot(m-P0, haut)); o = (n, n+'_b')
        if bones: s.bone(n, parent, P0); s.bone(n+'_b', n, m)
        for j, fa in enumerate((f_,)+((np.cross(haut, f_),) if croix else ())):
            z = norm(fa-haut*np.dot(fa, haut)); cx = np.cross(haut, z); F = np.stack([cx, haut, z], 1); Q = pts if j == 0 else [P0+haut*np.dot(V(*q)-P0, haut)+cx*np.dot(V(*q)-P0, np.cross(haut, f_))*croix for q in pts]; x = '' if j == 0 else 'x'
            s.plan(n+x, o, [(Q, [l/2 for l in larg])], P0, F, mat, h, **p)
            if noyau: Ci = courbe(Q, 6); Ci = Ci[:max(3, int(len(Ci)*.86))]; [s.plan(f'{n}{x}n{k}', o, [([tuple(c) for c in Ci[::max(1, len(Ci)//5)]], [l/2*noyau for l in larg])], P0+z*ep*(1-2*k)*(.5+.09*max(larg)), F, mat, h, noyau=1, **p) for k in range(1 if j else 2)]
    def filet(s, n, os_, pts, larg, face=(0, 0, -1), mat='y_filet', pas=1.9, den=3, croix=True, noyau=.5, **p):
        """un filet de fumee lisse le long d'une courbe : deux bandes croisees dont la largeur est peinte et les joints coupes en biais, et un noyau plus clair ; face : direction, ou fonction d'un point"""
        C = courbe(pts); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; N = max(2, int(round(L[-1]/pas))); I = np.stack([np.interp(np.linspace(0, L[-1], N+1), L, C[:, j]) for j in range(3)], 1); H = np.interp(np.linspace(0, 1, N+1), np.linspace(0, 1, len(larg)), larg)/2; g_ = seed(n)%97; Dr = [norm(I[i+1]-I[i]) for i in range(N)]; a0 = 0.
        def repere_(i): m = (I[i]+I[i+1])/2; y = Dr[i]; f0 = np.asarray(face(m) if callable(face) else face, float); z = f0-y*np.dot(f0, y); z = norm(z) if np.linalg.norm(z) > .05 else norm(np.cross(y, (1, .1, .2))); return np.stack([np.cross(y, -z), y, -z], 1)
        for i in range(N):
            l = np.linalg.norm(I[i+1]-I[i]); o = os_((i+.5)/N) if callable(os_) else os_; hw = max(H[i], H[i+1]); m = (I[i]+I[i+1])/2; F0 = repere_(i)
            for q_, (rot, k, z_) in {'': (0, 1., 0), 'x': (90, 1., 0), 'n': (45, noyau, 1)}.items():
                if (q_ == 'x' and not croix) or (q_ == 'n' and not noyau): continue
                F = F0@ry(rot); tan = lambda j: 0. if not 0 <= j < N else math.tan(max(-1.1, min(1.1, math.atan2(-np.dot(Dr[j], F[:, 0]), np.dot(Dr[j], F[:, 1]))))/2); m1, m0 = tan(i+1), -tan(i-1); w = 2*hw*k*1.25+.8; e = w/2*max(abs(m0), abs(m1))+.02
                s.box(f'{n}{q_}_{i+1}', o, (w, l+2*e, 0), m, F, mat, 'n', den, l0=H[i]*k, l1=H[i+1]*k, lg=l, a0=a0, m0=m0, m1=m1, v0=i/N, v1=(i+1)/N, graine=g_, **({'noyau': 1} if z_ else {}), **p)
            a0 += l
        return I
    def gaine(s, n, bone, pts, ray, mat='y_coquet', pas=5., up=(0, 0, 1), den=3, **p):
        """la couche transparente d'un membre : un etui a quatre pans, sans fond, le long d'une courbe"""
        C = courbe(pts); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; N = max(1, int(round(L[-1]/pas))); I = np.stack([np.interp(np.linspace(0, L[-1], N+1), L, C[:, j]) for j in range(3)], 1)
        for i in range(N): v = I[i+1]-I[i]; l = np.linalg.norm(v); u_ = up if abs(np.dot(norm(v), norm(up))) < .92 else (0, 1, 0); q = 1.8*float(np.interp((i+.5)/N, np.linspace(0, 1, len(ray)), ray)); s.box(f'{n}_{i+1}', bone, (q, q, l*1.02), (I[i]+I[i+1])/2, frame_zy(v, u_), mat, 'ewud', den, **p)
    def coque(s, n, bone, etages, R=I3, C0=(0, 0, 0), mat='y_coque', den=3, **p):
        """la legere couche transparente : des etages (x0, x1, y0, y1, z0, z1, faces) autour du modele, dans le repere (C0, R)"""
        for i, (x0, x1, y0, y1, z0, z1, f) in enumerate(etages): s.box(f'{n}_{i+1}', bone, (x1-x0, y1-y0, z1-z0), V(*C0)+R@V((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), R, mat, f, den, **p)
    def follet(s, n, parent, c, k=1., bone=True):
        """un feu follet : un coeur de lumiere a facettes, des flammes qui se tordent"""
        c = V(*c); bone and s.bone(n, parent, c); s.rond(n+'_coeur', n, c, V(3.4, 3.0, 3.4)*k, ry(45), 'y_coeur', .28, 1, t=.4); s.box(n+'_coeur2', n, V(2.2, 3.6, 2.2)*k, c+V(0, .3, 0)*k, ry(12), 'y_coeur', 'nsewud', 4, t=1.)
        P_ = lambda *v: [c+V(*q)*k for q in v]; T1 = [(P_((0, -.6, 0), (-.8, 2.6, 0), (1.0, 5.4, 0), (-.2, 8.2, 0), (1.2, 10.4, 0)), [2.5*k, 2.6*k, 1.7*k, .9*k, .15*k])]+[(P_((1.0*q, -.6, 0), (2.8*q, 1.2, 0), (2.5*q, 3.6, 0), (3.6*q, 5.4+.8*q, 0)), [1.5*k, 1.4*k, .85*k, .15*k]) for q in (1, -1)]; T2 = [(P_((0, -.6, 0), (0, 2.6, -.9), (0, 5.2, .9), (0, 8.6, -.3)), [2.4*k, 2.4*k, 1.4*k, .15*k]), (P_((0, -.6, .8), (0, 1.4, 2.7), (0, 3.8, 2.3), (0, 5.6, 3.2)), [1.4*k, 1.3*k, .8*k, .12*k])]
        d_ = max(3, int(round(2.6/k))); mince = lambda T, q: [(P_l[:-1] if len(P_l) > 3 else P_l, [w*q for w in l_]) for P_l, l_ in T]
        for j, (T, F) in enumerate(((T1, I3), (T2, ry(90)))): s.plan(f'{n}_f{j+1}', n, T, c, F, 'y_plan', den=d_, trait=.42*k, t=.4); [s.plan(f'{n}_n{j+1}{q}', n, mince(T, .6), c+F@V(0, 0, .9*k*(1-2*q)), F, 'y_plan', den=d_, noyau=1, t=.7) for q in range(2)]
# ===================================================================== l'ame errante : le milieu du crane est a l'origine, le visage vers -Z
FLAMMES = dict(  # nom : (points, largeurs, plan)
    haut_d=([(3, 0, 4.2), (7, 5, 4.4), (10.4, 10.4, 4.6), (10.4, 15, 4.6), (6.6, 18.4, 4.4)], [8.5, 8.6, 6.4, 3.6, .3], (0, 0, -1)), milieu_d=([(3.4, -2, 3.4), (9.4, -.4, 3.6), (13., 3, 3.8), (14., 7, 3.8), (11.6, 10.8, 3.8)], [7.6, 6.8, 4.8, 2.6, .3], (0, 0, -1)), bas_d=([(3, -4, 3), (8.4, -5.6, 3.2), (12.6, -4.2, 3.4), (14.4, -.4, 3.4)], [5.6, 4.8, 3.0, .3], (0, 0, -1)),
    haut_g=([(-1, 2, 4.4), (-4.8, 7.6, 4.6), (-6, 12, 4.8), (-3, 15.2, 4.8), (2.4, 14.2, 4.8)], [8., 7.6, 5.6, 3.2, .3], (0, 0, -1)), milieu_g=([(-3.4, -2, 3.4), (-9.2, -.2, 3.6), (-12.6, 3.6, 3.8), (-12.4, 8.2, 3.8), (-8.8, 12, 3.8)], [7.6, 6.8, 5., 2.8, .3], (0, 0, -1)), bas_g=([(-3, -4, 3), (-8.2, -5.8, 3.2), (-12.2, -4.2, 3.4), (-13.2, -.2, 3.4)], [5.4, 4.6, 2.9, .3], (0, 0, -1)),
    fond=([(.4, 1, 6.4), (1.8, 8, 6.6), (4.2, 13, 6.8), (2.4, 19, 6.8)], [12, 10, 5.6, .3], (0, 0, -1)), fond_g=([(-1, 0, 7.6), (-6, 5, 7.8), (-8.4, 10, 8), (-7.4, 15.4, 8)], [11, 8.6, 4.8, .3], (0, 0, -1)), fond_d=([(1, 0, 8.4), (6.4, 4, 8.6), (9.6, 8, 8.8), (12.2, 13, 8.8)], [10, 8, 4.4, .3], (0, 0, -1)),
    nuque=([(.3, 1, 3), (.3, 5.4, 8.6), (.3, 10.4, 12.8), (.3, 15.6, 13.4), (.3, 19, 10.8)], [8.6, 8.4, 6., 3.2, .3], (1, 0, 0)), dos=([(-.4, -1, 3), (-.4, 1, 10.6), (-.4, 5.6, 15), (-.4, 11, 15.4)], [8, 7.4, 4.6, .3], (1, 0, 0)), dos_bas=([(.2, -3, 3), (.2, -5, 9), (.2, -3.4, 13.6), (.2, 1.6, 15.6)], [6, 5.4, 3.4, .3], (1, 0, 0)), cote_d=([(4.6, 1, 2), (4.6, 5, 6.6), (4.6, 10, 9), (4.6, 14.6, 7.6)], [7, 6.4, 4., .3], (1, 0, 0)), cote_g=([(-4.8, 0, 2.4), (-4.8, 3.4, 7.8), (-4.8, 8.6, 10.6), (-4.8, 13, 10)], [7, 6.2, 3.8, .3], (1, 0, 0)))
QUEUE_E = [(0, -4.6, 3), (3., -8.4, 4.2), (4.4, -12, 4.2), (2.4, -15.6, 3.4), (-1.2, -18.4, 2.6), (-2.6, -21.6, 2.2), (-1., -25, 2.2), (.4, -28, 2.4)]
def crane(M, o, faces_=True):
    b = lambda n, c, t_, e=(0, 0, 0), mat='y_crane', **p: M.box(n, o, t_, c, fromE(e), mat, 'nsewud', p.pop('den', 4), **p)
    b('boite', (0, 1.5, .9), (13, 7.2, 8.2)); b('boite_h', (0, 5.7, .3), (10.6, 1.7, 7.8), t=.3); b('boite_hh', (.3, 7.0, .1), (6.8, 1.5, 6.0), t=.5); b('boite_c', (-.5, 8.0, -.3), (3.2, 1.1, 3.8), t=.7); b('boite_ar', (0, 1.4, 5.3), (11.4, 6.6, 1.6), t=-.4); b('tempe', (0, 1.2, .8), (13.9, 4.6, 6.0), t=-.1); b('joues', (0, -2.9, .2), (11.4, 2.4, 7.4), t=-.2); b('base', (0, -4.4, .2), (8.6, 1.6, 6.6), t=-.5)
    # le visage : front, arcades en colere, arete du nez, pommettes ; les orbites sont creusees derriere
    b('orbites', (0, -.2, -3.55), (12.2, 5.0, .7), mat='y_noir', t=-.6); b('front', (0, 3.8, -4.3), (12.8, 2.6, 1.9), t=.55); b('front_c', (0, 2.6, -4.45), (3.4, 2.6, 2.0), t=.65); b('nez', (0, -.1, -4.35), (2.7, 4.6, 1.8), t=.45); b('machoire', (0, -4.1, -3.9), (8.2, 2.0, 2.4), t=.3)
    for s_ in (1, -1):
        q = 'd' if s_ > 0 else 'g'; b(f'arcade_{q}', (3.75*s_, 2.25, -4.42), (6.2, 2.4, 1.9), (0, 0, 17*s_), t=.6); b(f'bord_{q}', (6.0*s_, .2, -4.0), (1.2, 5.6, 2.2), t=.1); b(f'pommette_{q}', (3.8*s_, -2.75, -4.25), (4.8, 1.7, 2.0), t=.4); b(f'pommette_b{q}', (5.2*s_, -1.9, -4.15), (1.6, 1.2, 1.9), t=.3); b(f'narine_{q}', (.82*s_, -2.9, -5.2), (1.0, 2.0, .5), (0, 0, -5*s_), 'y_noir', den=5)
    for i, (x, h) in enumerate(((-3.2, 1.5), (-1.6, 2.1), (0, 1.7), (1.6, 2.3), (3.2, 1.6))): b(f'dent_{i+1}', (x, -5.0-h/2, -4.3), (1.3, h, 1.3), mat='y_dent', t=.2*(i%2))
def ame():
    M = A(); B = M.bone; r = RS(5); B('ame', None, (0, 0, 0)); B('crane', 'ame', (0, 0, 0)); crane(M, 'crane'); B('aura', 'ame', (0, 0, 3))
    for n, (P_, L_, f_) in FLAMMES.items(): M.langue('feu_'+n, 'aura', P_, L_, f_, fondu=.62 if 'fond' in n else .42, noyau=.42 if 'fond' in n else .56)
    B('arc', 'aura', (0, 16, 4)); M.plan('arc', 'arc', [([(-4, 18.4, 4), (-.6, 20.6, 4), (3.2, 20, 4)], [.3, 1.1, .2])], (0, 19, 4), I3)
    M.box('masse', 'aura', (15.6, 11.8, 6.0), (0, .7, 3.4), I3, 'y_coquel', 'sewud', 3, t=-.4)
    for i in range(16): a = r.uniform(0, 6.283); q = r.uniform(.96, 1.1); t = r.uniform(1.2, 2.3); M.box(f'cran_{i+1}', 'aura', (t, t, t), (8.2*q*math.sin(a), .8+7.0*q*math.cos(a), r.uniform(0, 6.4)), I3, 'y_voile', 'nsewud', 3, t=.8)
    M.coque('voile', 'crane', [(-6.5, 6.5, -5.9, -1.7, -6.0, 5.4, 'nsewd'), (-7.7, 7.7, -1.7, 5.2, -6.4, 7.1, 'nsewud'), (-6.2, 6.2, 5.2, 7.4, -4.5, 5.2, 'nsewu'), (-3.9, 4.5, 7.4, 9.6, -3.9, 4.1, 'nsewu')], creux=.55)
    p = 'ame'; C = QUEUE_E; W_ = [5.4, 5., 4.2, 3.4, 2.6, 1.9, 1.2, .4]
    for i in range(7): B(f'queue_{i+1}', p, C[i]); p = f'queue_{i+1}'
    M.filet('queue', lambda u: f'queue_{min(7, 1+int(u*7))}', C, [6.2, 5.8, 4.8, 3.8, 2.9, 2., 1.2, .4], pas=1.5)
    for i, (c, k) in enumerate((((-15, 9, 1), .52), ((15.5, -5.4, -1), .5), ((-9.4, -13, 2), .46), ((11, 15.5, 6), .36))): M.follet(f'follet_{i+1}', None, c, k)
    for i in range(12): a = 30*i+r.uniform(-12, 12); c = V(r.uniform(11, 17)*math.sin(math.radians(a)), r.uniform(-15, 15), r.uniform(-6, 8)); B(f'pixel_{i+1}', None, c); t = r.uniform(.7, 1.3); M.box(f'pixel_{i+1}', f'pixel_{i+1}', (t, t, t), c, I3, 'y_coeur', 'nsewud', 4, t=.6)
    return M
def feu_follet(): M = A(); M.follet('follet', None, (0, 0, 0), 1.); [(M.bone(f'braise_{i+1}', None, (0, 2, 0)), M.box(f'braise_{i+1}', f'braise_{i+1}', (.9-.1*(i%3),)*3, (1.6*math.sin(2.1*i), 2+i, 1.6*math.cos(2.1*i)), ry(20*i), 'y_coeur', 'nsewud', 4)) for i in range(5)]; return M
# ===================================================================== le titan spectral (la queue de fumee touche le sol a y = 0 ; 82 unites de haut, 106 d'envergure)
EPAULE, COUDE, POIGNET = V(17, 52.4, 1.4), V(30, 38.6, 3), V(41.5, 57.2, -1.6)
DOIGTS = dict(pouce=[(46.2, 61, -2.4), (51.2, 63.6, -3.6), (53.2, 68.8, -5.8), (51.2, 73.4, -8.2)], doigt1=[(45.2, 64.6, -3.4), (47.6, 71.8, -5), (44.4, 77.2, -7.2), (36.4, 77, -10)], doigt2=[(43.2, 65.2, -4), (43.8, 72.4, -6.2), (39.6, 76.2, -8.8), (32.6, 74, -11.4)], doigt3=[(41.2, 64.6, -4.4), (40.2, 70.6, -7), (35.8, 73, -9.4), (30.4, 69.6, -11.6)], doigt4=[(39.6, 63.2, -4.6), (37.4, 67.6, -7.2), (33.4, 68.4, -9.2), (29.4, 65.2, -11)])
FUMEE = [(0, 24, .8), (3.4, 19, 1.8), (1.8, 14, 2.4), (-2.8, 9.6, 2), (-1.8, 5.6, 1.2), (1., 2.6, .8), (0, 0, .4)]
AURA_T = [([(6, 54, 5), (8.4, 60.6, 6.6), (6.6, 67, 7.2), (9.4, 73, 7)], [5.4, 6., 4., .7]), ([(11.4, 54, 5), (15, 61.6, 6.2), (13.4, 68, 6.8), (17, 74.6, 6.6)], [5.4, 6., 4.2, .7]), ([(16, 53, 4.6), (21.6, 58.6, 5.6), (20.6, 65, 6.2), (25, 70.4, 6)], [5., 5.6, 3.8, .7]), ([(19, 49, 4), (25, 51.6, 5), (26.4, 57.4, 5.4), (31.4, 60.4, 5.2)], [4.6, 5., 3.4, .6]), ([(14, 43, 3.6), (20.6, 41.8, 4.4), (23.6, 46.6, 4.6), (28.4, 47, 4.4)], [4.8, 5.2, 3.4, .6]), ([(11, 37, 3), (17, 34, 3.8), (20.6, 37.8, 4), (25, 36.6, 3.8)], [4.4, 4.8, 3.2, .6]), ([(7, 31, 2.4), (11.8, 26.8, 3), (15.6, 29.4, 3.2), (18.8, 26.6, 3)], [3.8, 4.2, 2.8, .5]), ([(4, 27, 2), (7.2, 21.8, 2.4), (11, 22.6, 2.4), (13, 18.8, 2.2)], [3., 3.4, 2.2, .5])]
def squelette_t(M):
    B = M.bone; B('titan', None, (0, 0, 0)); B('buste', 'titan', (0, 30, .6)); B('poitrine', 'buste', (0, 43, 0)); B('cou_1', 'poitrine', (0, 54.4, 2.2)); B('cou_2', 'cou_1', (0, 58.4, .4)); B('tete', 'cou_2', (0, 62.2, -1.4)); B('couronne', 'tete', (0, 71, -2.8), rx(7)); B('coeur', 'poitrine', COEUR); q = 'titan'
    for i in range(6): B(f'fumee_{i+1}', 'buste' if i == 0 else q, FUMEE[i]); q = f'fumee_{i+1}'
    for c, s in D2:
        m = V(s, 1, 1); X_ = lambda R: R if s > 0 else MX@R@MX; B('bras_'+c, 'poitrine', EPAULE*m, X_(repere(EPAULE-COUDE, (0, 0, 1)))); B('avant_bras_'+c, 'bras_'+c, COUDE*m, X_(repere(COUDE-POIGNET, (0, 0, 1)))); B('main_'+c, 'avant_bras_'+c, POIGNET*m)
        for n, P_ in DOIGTS.items(): p = 'main_'+c; [(B(f'{n}_{k+1}_{c}', f'{n}_{k}_{c}' if k else p, V(*P_[k])*m)) for k in range(3)]
def titan_spectral():
    M = A(); squelette_t(M); r = RS(9); L3 = lambda a, b, t: V(*a)*(1-t)+V(*b)*t; rub = lambda n, o, P_, L_, ep, f_, mat='y_corps', **p: M.ruban(n, o, P_, L_, ep, f_, mat, p.pop('pas', 3.2), marge=1.10, faces='nsewud', den=3, **p)
    haut = lambda u: 'poitrine' if u < .42 else 'buste'
    for n, c, t_, o in (('ame_a', (0, 48.6, .4), (22, 9, 7.6), 'poitrine'), ('ame_b', (0, 41.4, .4), (16, 8.4, 7.8), 'poitrine'), ('ame_c', (0, 34.6, .6), (10, 8, 6.4), 'buste'), ('ame_d', (0, 28.6, .8), (5.4, 7, 4), 'buste')): M.rond(n, o, c, t_, I3, 'y_corps', .26, 1, t=-1.9, den=2)
    for s in (1, -1):                                                   # fils du torse : des epaules jusqu'a la pointe, puis en eventail depuis le coeur
        q = 'd' if s > 0 else 'g'; m = V(s, 1, 1)
        for i in range(6):
            x = 2.2+3.1*i; P_ = [V(x, 55-.35*i, -1.4)*m, V(x*.98, 48.6, -5.8+.35*i)*m, V(x*.70+.6, 40.4, -6.6+.4*i)*m, V(x*.38+.5, 32.6, -3.9+.2*i)*m, V(.7, 24.4, -.1)*m]; rub(f'fil_{q}{i+1}', haut, P_, [2.8, 4.2, 3.6, 2.6, 1.], 2.6, V(.12*i*s, .1, -1), t=.35*(i%2)-.1)
            P_ = [V(x, 55-.35*i, 4.2)*m, V(x*1., 48.6, 6.4-.4*i)*m, V(x*.72+.6, 40.4, 6.6-.45*i)*m, V(x*.38+.5, 32.6, 4.2-.2*i)*m, V(.7, 24.4, 1.4)*m]; rub(f'dos_{q}{i+1}', haut, P_, [2.8, 4.2, 3.6, 2.6, 1.], 2.6, V(.12*i*s, .1, 1), t=.3*((i+1)%2)-.6)
        rub(f'flanc_{q}', haut, [V(17.4, 50, 1.4)*m, V(15.4, 44, 1.2)*m, V(10.4, 36, .9)*m, V(4.6, 28.6, .8)*m, V(1, 24, .7)*m], [4., 5.4, 4.6, 3., 1.], 3., (s, 0, .05), t=-.5)
        for i in range(5): rub(f'pec_{q}{i+1}', 'poitrine', [V(.8, 45.4-1.8*i, -7.6)*m, V(6.4, 48.2-2.7*i, -8.4+.3*i)*m, V(12.6, 51.4-3.4*i, -5.8+.4*i)*m, V(17, 53-3.9*i, -1.4)*m], [1.3, 2.8, 2.8, 1.1], 1.7, V(.25*s, .25, -1), t=.7-.12*i, pas=2.8)
        rub(f'clavicule_{q}', 'poitrine', [V(1.4, 55, -2.4)*m, V(8, 56, -2.8)*m, V(15.6, 54.8, -.6)*m], [1.6, 2.6, 2.], 2.2, V(0, .6, -1), t=.9); rub(f'trapeze_{q}', 'poitrine', [V(1.6, 59.6, 1.6)*m, V(6, 56.6, 2.8)*m, V(14, 54.8, 2.4)*m], [2.6, 4.4, 3.], 3.4, V(0, 1, .3), t=.3)
    # cou et tete
    for i in range(6): a = 60*i+30; q = 2.5; rub(f'cou_{i+1}', lambda u: 'cou_1' if u < .5 else 'cou_2', [V(q*1.7*math.sin(math.radians(a)), 53.6, 2.4+q*1.3*math.cos(math.radians(a))), V(q*math.sin(math.radians(a)), 57.6, .8+q*math.cos(math.radians(a))), V(q*.9*math.sin(math.radians(a)), 63, -1.8+q*.9*math.cos(math.radians(a)))], [3.4, 2.7, 2.5], 1.8, V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))), t=.35*(i%2), portee=26.)
    M.rond('cou_ame', 'cou_1', (0, 57, 1.2), (4, 9, 4), rx(-16), 'y_corps', .24, 1, t=-1.6); o = 'tete'; b = lambda n, c, t_, e=(0, 0, 0), mat='y_tete', **p: M.box(n, o, t_, c, fromE(e), mat, 'nsewud', p.pop('den', 4), **p)
    b('boite', (0, 68.8, -2.4), (9.4, 6.0, 8.8)); b('dessus', (0, 72.0, -2.2), (7.6, 1.2, 7.2), t=.3); b('arriere', (0, 68.0, 2.4), (7.8, 5.2, 2.2), t=-.4); b('orbites', (0, 67.2, -6.65), (8.6, 3.2, .5), mat='y_noir', t=-.8); b('front', (0, 70.5, -7.0), (9.2, 2.7, 1.6), t=.7); b('arete', (0, 67.2, -7.35), (1.8, 4.6, 1.7), (4, 0, 0), t=.8); b('visage', (0, 64.4, -5.6), (7.6, 2.8, 4.4), t=.35); b('gencive', (0, 62.4, -5.5), (6.2, 2.9, 4.2), t=.45); b('menton', (0, 60.4, -5.3), (4.8, 1.7, 3.8), t=.1); b('fond_m', (0, 63.4, -2.6), (6.6, 5.4, 3.6), t=-.8)
    for s in (1, -1): q = 'd' if s > 0 else 'g'; b(f'arcade_{q}', (2.75*s, 69.1, -7.3), (4.7, 1.5, 1.6), (0, 0, 19*s), t=.9); b(f'tempe_{q}', (4.6*s, 67.2, -5.4), (1.0, 5.4, 4.0), t=0); b(f'pommette_{q}', (3.0*s, 65.6, -7.0), (3.4, 1.3, 1.7), (0, 0, 9*s), t=.8); b(f'joue_{q}', (3.4*s, 63.4, -5.3), (1.2, 3.6, 3.2), (0, 0, -9*s), t=-.3); b(f'nez_{q}', (.5*s, 65.1, -8.3), (.55, 1.5, .3), (0, 0, 20*s), 'y_noir', den=6)
    b('bouche', (0, 62.6, -7.65), (4.6, .36, .25), mat='y_noir', den=6); [b(f'couture_{i+1}', (-1.8+.9*i, 62.6, -7.7), (.34, 1.7, .25), mat='y_noir', den=6) for i in range(5)]
    # la couronne : un bandeau, des langues de feu, un losange de lumiere devant
    T0, Rc = M.bones['couronne']['W'], M.bones['couronne']['R']; o = 'couronne'; at = lambda a, y, q: T0+Rc@pol(a, y, q)
    for i in range(18): a = 20*i; M.box(f'bandeau_{i+1}', o, (2.9, 1.7, 1.0), at(a, 0, 7.9), Rc@ry(-a), 'y_couronne', 'nsewud', 4, t=.3*(i%2)); i%3 == 0 and M.box(f'bandeau_b{i+1}', o, (1.2, 2.2, .7), at(a, -1.5, 8.1), Rc@ry(-a)@rz(8), 'y_couronne', 'nsewud', 4, t=-.6)
    for i in range(8):
        a = 40*(i+1); g = (1.12, .86, 1.02, .92)[i%4]*(1.08 if 100 < a < 260 else 1); k = 1 if i%2 else -1
        M.langue(f'pic_{i+1}', o, [at(a, -.4, 7.9), at(a+9*k, 3.8*g, 9.6), at(a-7*k, 8.*g, 10.2), at(a+8*k, 13.2*g, 12.6)], [2.2, 3.8, 2.4, .2], Rc@pol(a, 0, 1), 'y_planc', croix=.7, t=.5, trait=.5, ep=.6); M.langue(f'eclat_{i+1}', o, [at(a-13*k, 0, 8), at(a-17*k, 3., 9.8), at(a-24*k, 5.8, 10.6)], [1.5, 2., .2], Rc@pol(a-13*k, 0, 1), 'y_planc', croix=.7, t=.2, trait=.45, ep=.5, noyau=0)
        M.bar(f'epine_{i+1}', o, at(a+20*k, -.4, 8.2), at(a+20*k, 3.4+1.2*(i%3), 8.9), 1.1, .9, 'y_couronne', up=(0, 0, 1), t=.6)
    c = at(0, 4.2, 9.2); [M.bar(f'losange_{i+1}', o, c+Rc@V(*p1), c+Rc@V(*p2), 1.25, 1.6, 'y_couronne', ext=.9, up=(0, 0, 1), t=.9) for i, (p1, p2) in enumerate((((0, 6.2, 0), (3.6, 0, 0)), ((3.6, 0, 0), (0, -5.2, 0)), ((0, -5.2, 0), (-3.6, 0, 0)), ((-3.6, 0, 0), (0, 6.2, 0))))]; M.box('gemme', o, (2.1, 3.4, .9), c, Rc, 'y_coeur', 'nsewud', 4, t=.8); [M.bar(f'pointe_{s}{j}', o, at((16+13*j)*s, .4, 8.2), at((22+13*j)*s, 5.8-1.6*j, 9.6), 1.4, 1.1, 'y_couronne', up=(0, 0, 1), t=1.) for s in (1, -1) for j in range(2)]
    # le coeur de lumiere
    M.rond('coeur', 'coeur', COEUR+V(0, .6, .2), (2.8, 7.4, 2.0), I3, 'y_clair', .3, 1, t=2.2); M.box('halo_a', 'coeur', (23, 27, 0), COEUR+V(0, 1.2, -3.0), I3, 'y_lueur', 'n', 2, rayons=9, dur=1.6); M.box('halo_b', 'coeur', (12, 17, 0), COEUR+V(0, .8, -3.3), I3, 'y_lueur', 'n', 2, dur=1.1, t=.6); M.box('halo_c', 'coeur', (13, 20, 0), COEUR+V(0, .8, 13.6), I3, 'y_lueur', 'n', 2, dur=1.6)
    # la queue : trois filets de fumee torsades
    for j in range(3):
        C = courbe(FUMEE); K_ = 9; P_ = []
        for k in range(K_+1): u = k/K_; c = C[int(u*(len(C)-1))]; a = 2.094*j+5.2*u; q = 2.5*(1-u)**.8+.15; P_.append(c+V(q*math.cos(a), 0, q*math.sin(a)))
        fo = lambda u: f'fumee_{min(6, 1+int(u*6))}'
        if j == 0: M.ruban('filet_1', fo, P_, [4.2, 3.8, 3.2, 2.6, 2., 1.4, .5], 2.4, (1, 0, -1), 'y_corps', 2.4, marge=1.08, faces='nsewud', den=3, t=.6, portee=60.)
        else: M.filet(f'filet_{j+1}', fo, P_, [6., 5.6, 4.8, 4., 3., 2., .6], (math.cos(2.1*j), 0, -1), pas=2.2)
    M.coque('voile_t', 'tete', [(-4.1, 4.1, 59.2, 64.6, -8.4, .2, 'nsewd'), (-5.9, 5.9, 64.6, 72.0, -9.0, 4.5, 'nsewud')], mat='y_coquet', creux=.5)
    for s in (1, -1):                                                   # sur le torse : de larges pans, un peu au large des fils
        q = 'd' if s > 0 else 'g'; m = V(s, 1, 1)
        for i, (x, l) in enumerate(((3.6, 8.4), (11.4, 8.6))): [rub(f'voile_{q}{i+1}{"ab"[j]}', haut, [V(x*1.04, 56.4, z0)*m, V(x*1.05, 49, z1+.3*i*g)*m, V(x*.78+.7, 40.6, z1*1.02+.3*i*g)*m, V(x*.42+.6, 32.4, z2)*m, V(.9, 24.6, .3)*m], [l*.8, l, l*.86, l*.6, 1.6], .9, V(.28*i*s, .1, g), 'y_coquet', pas=5.4, arete=0) for j, (z0, z1, z2, g) in enumerate(((-3., -8.2, -5.4, -1), (5.6, 8., 5.4, 1)))]
        rub(f'voile_{q}3', haut, [V(19.4, 51, 1.4)*m, V(17.2, 44, 1.2)*m, V(12, 36, .9)*m, V(6, 28.6, .8)*m], [7., 9.4, 8., 5.], .9, (s, 0, .05), 'y_coquet', pas=5.4, arete=0)
    bras_t(M)
    for i, (P_, L_) in enumerate(AURA_T): i0 = len(M.boxes); M.langue(f'aura_{i+1}_right', 'poitrine' if i < 5 else 'buste', [P_[0]]+list(P_[1:3])+[tuple(V(*P_[3])+(V(*P_[3])-V(*P_[2]))*.5)], [1.7*L_[0], 1.6*L_[1], 1.25*L_[2], .3], (.45*(-1)**i, 0, -1), 'y_plant', den=3, trait=.8); i1 = len(M.boxes); miroir(M, i0, i1, f'aura_{i+1}_right')
    for i in range(4): x = -9+6*i; M.langue(f'dorsale_{i+1}', 'poitrine', [(x*.7, 48, 6), (x*.9, 53, 9.4), (x*1.05, 60, 11), (x*1.2, 68+3*(i%2), 11.4)], [9., 9.4, 6., .3], (.5*(-1)**i, 0, 1), 'y_plant', den=3, trait=.8)
    return M
def miroir(M, i0, i1, n):
    """recopie a gauche les boites i0..i1, et les os n et n_b"""
    for q in (n, n+'_b'): g = q.replace('right', 'left'); b = M.bones[q]; M.bone(g, b['parent'].replace('right', 'left'), b['W']*[-1, 1, 1])
    reste = M.boxes[i1:]; M.boxes[i1:] = []; M.mirror(i0); M.boxes += reste
def bras_t(M):
    i0 = len(M.boxes); E, C, W_ = EPAULE, COUDE, POIGNET; o = 'bras_right'; tub = lambda n, bone, P_, ray, **p: M.boudin(n, bone, P_, ray, 'y_corps', p.pop('pas', 3.), 3, up=(0, 0, 1), den=3, portee=p.pop('portee', 30.), **p)
    tub('deltoide_right', o, [E+V(-4, 2.2, .2), E+V(.6, .8, 0), E+V(3.4, -2.8, .4)], [2.6, 4.1, 3.3], lt=0, t=.4); tub('haut_right', o, [E+V(1.4, -1, .2), (E+C)/2+V(.9, .7, -.4), C], [3.3, 2.7, 2.2]); M.rond('coude_right', 'avant_bras_right', C, (5.0, 5.0, 4.8), rz(40), 'y_corps', .28, 1, t=.6, portee=40.)
    M.ruban('eperon_right', 'avant_bras_right', [C+V(0, -.6, .4), C+V(.5, -3.6, .8), C+V(.3, -7., 1.2)], [3.6, 2.4, .5], 2.6, mat='y_corps', pas=1.8, faces='nsewud', t=.8, portee=40.)
    a = 'avant_bras_right'; tub('radius_right', a, [C+V(.6, .8, -1.2), (C+W_)/2+V(1.1, -.6, -1.8), W_+V(.5, -.6, -.8)], [2.0, 1.75, 1.35], t=.5, portee=44.); tub('cubitus_right', a, [C+V(-.6, .2, 1.2), (C+W_)/2+V(-1.0, .6, 1.2), W_+V(-.8, -.2, .8)], [2.2, 1.6, 1.25], t=.1, portee=44.); M.gaine('gaine_right', a, [C, (C+W_)/2, W_], [3.3, 3.3, 2.5]); M.gaine('gaine_b_right', 'bras_right', [E+V(-1, 1.4, .2), (E+C)/2+V(.6, .6, -.2), C], [4.8, 4.0, 3.3])
    h = 'main_right'; M.rond('poignet_right', h, W_, (4.2, 3.4, 3.6), rz(-30), 'y_corps', .28, 1, t=.8, portee=50.)
    for i, (n, P_) in enumerate(DOIGTS.items()):
        P_ = [V(*q) for q in P_]; tub(f'meta_{n}_right', h, [W_+(P_[0]-W_)*.05, W_+(P_[0]-W_)*.55+V(0, 0, .3), P_[0]], [1.5, 1.35, 1.25], pas=2.6, t=.4, portee=52.)
        for k in range(3):
            k < 2 and M.gaine(f'{n}_{k+1}_gaine_right', f'{n}_{k+1}_right', [P_[k], P_[k+1]], [1.85-.2*k, 1.85-.2*k], pas=99.)
            q = f'{n}_{k+1}_right'; g = 1-.10*k-(.12 if n == 'pouce' else 0); M.rond(f'{q}_n', q, P_[k], 2.7*g, fromE((20, 30, 40)), 'y_corps', .28, 1, t=1.1, portee=52.)
            if k < 2: tub(q, q, [P_[k], (P_[k]+P_[k+1])/2, P_[k+1]], [1.15*g, .92*g, 1.05*g], pas=2.4, t=.8, portee=52.)
            else: d = norm(P_[3]-P_[2]); M.ruban(q, q, [P_[2], P_[2]*.5+P_[3]*.5+V(0, .7, -.2), P_[3]], [2.1*g, 1.5*g, .3], 1.7*g, mat='y_corps', pas=1.7, faces='nsewud', t=1.6, portee=60.)
    M.ruban('paume_right', h, [W_, W_+V(1.4, 4.4, -1.), V(43, 65, -3.6)], [4., 7.6, 7.2], 1.3, V(.1, .1, -1), 'y_brume', 2.6, faces='ns'); M.mirror(i0); q = []
    for i, (P_, L_, p) in enumerate((([(27, 41, 4), (31, 45, 5.4), (30, 50, 5.8), (33.4, 54, 5.6)], [3.6, 4., 2.6, .5], 'bras_right'), ([(36, 48, 1), (40.6, 49.6, 2), (42.6, 54, 2.2), (47, 55.4, 2)], [3.4, 3.6, 2.4, .5], 'avant_bras_right'), ([(31, 37, 4), (34.6, 34.4, 4.6), (36.6, 37.6, 4.8), (40, 37, 4.6)], [3., 3.2, 2.2, .5], 'avant_bras_right'))): i0 = len(M.boxes); n = f'lueur_{i+1}_right'; M.langue(n, p, P_, [1.4*l for l in L_], (.4, 0, -1), 'y_plant', croix=.7, den=3, trait=.7); miroir(M, i0, len(M.boxes), n)

# ===================================================================== les effets
CR = lambda c, r, a0, a1, F=I3, n=9: [tuple(V(*c)+F@V(r*math.sin(a), r*math.cos(a), 0)) for a in np.radians(np.linspace(a0, a1, n))]
def eclat_glace(M, n, o, c, d, L, w, **p):
    """un eclat de glace d'outre-tombe : deux prismes effiles, un coeur clair"""
    d = norm(d); F = frame_zy(np.cross(d, (.3, .2, 1)), d); c = V(*c); [M.box(f'{n}_{j}', o, (w*q, L*h, w*q), c+d*L*y, F@ry(45*j), 'y_glace', 'nsewud', 4, **p) for j, (q, h, y) in enumerate(((1., .62, .36), (.62, .86, .5), (.3, 1.06, .6)))]
def coup_glace():
    """le coup glace : la trainee de la charge (16 de long, vers -Z), deux lames d'ame croisees, des eclats de glace"""
    M = A(); B = M.bone; r = RS(8); B('trait', None, (0, 0, 0))
    for i in range(7): a = 51*i; q = (0, 3.2, 4.2, 2.6, 5., 3.6, 4.6)[i]; c = V(q*math.sin(math.radians(a)), q*1.2*math.cos(math.radians(a)), -8); w = (4.4, 1.7, 1.2, 1.9, 1., 1.4, 1.1)[i]; [M.box(f'trait_{i+1}{j}', 'trait', (w, 16, 0), c, rz(90*j+12*i)@rx(90), 'y_trait', 'n', 3, v0=.12*(i%3)) for j in range(2 if i == 0 else 1)]
    B('croix', None, (0, 0, 0))
    for j, (e, n) in enumerate((((0, 0, 42), 'a'), ((0, 0, -46), 'b'))):
        o = f'lame_{n}'; F = fromE(e); B(o, 'croix', (0, 0, 0)); c = F@V(0, -15, 0); P_ = [tuple(V(*q)+V(0, 0, 1.2*j)) for q in CR(c, 25, -66, 66, F)]
        M.plan(o, o, [(P_, [.15, 1.9, 3.5, 4.3, 3.5, 1.9, .15])], (0, 0, 1.2*j), F, 'y_plang', t=.4); [M.plan(f'{o}_n{k}', o, [(P_[1:-1], [.1, 1., 2., 2.5, 2., 1., .1])], (0, 0, 1.2*j+.7*(1-2*k)), F, 'y_plang', noyau=1, t=1.4) for k in range(2)]
    for i in range(9): a = 40*i+r.uniform(-12, 12); o = f'eclat_{i+1}'; B(o, 'croix', (0, 0, 0)); d = V(math.sin(math.radians(a)), math.cos(math.radians(a)), r.uniform(-.5, .5)); eclat_glace(M, o, o, d*5, d, r.uniform(5, 9), r.uniform(.9, 1.5))
    for i in range(10): o = f'givre_{i+1}'; c = V(*r.uniform(-9, 9, 3))*[1, 1, .5]; B(o, 'croix', c); t = r.uniform(.5, 1.0); M.box(o, o, (t, t, t), c, fromE(r.uniform(-40, 40, 3)), 'y_glace', 'nsewud', 4, t=1.5)
    B('coeur', 'croix', (0, 0, 0)); [M.box(f'coeur_{j}', 'coeur', (22, 22, 0), (0, 0, 0), ry(90*j)@rz(0), 'y_lueurg', 'n', 2, rayons=7) for j in range(2)]; return M
NOTES = dict(note_1=1, note_2=2, note_3=0)
def effets_ame():
    """tourbillon (l'ame quitte ou retrouve le corps), eclat spectral, maillon du lien, notes et portee de la berceuse"""
    M = A(); B = M.bone; r = RS(4); B('tourbillon', None, (0, 0, 0))
    for i in range(3):
        o = f'helice_{i+1}'; B(o, 'tourbillon', (0, 0, 0)); P_ = [tuple(pol(120*i+310*u, 1+40*u, 15-6.5*u)) for u in np.linspace(0, 1, 12)]; M.filet(o, o, P_, [.6, 5.6, 6.4, 4.6, 2.4, .4], lambda m: V(m[0], 0, m[2]), 'y_filetl', 5., croix=False)
    for i in range(8): a = 45*i; o = f'gerbe_{i+1}'; M.langue(o, 'tourbillon', [tuple(pol(a, 0, 12)), tuple(pol(a+14, 4, 13.6)), tuple(pol(a+6, 8.4, 13)), tuple(pol(a+22, 13+3*(i%2), 14.4))], [4.4, 5., 3.2, .3], pol(a, 0, 1), croix=.6, ep=.6)
    B('sol', 'tourbillon', (0, .3, 0)); M.box('sol', 'sol', (44, 44, 0), (0, .3, 0), rx(90), 'y_anneaul', 'n', 2)
    for i in range(14): a = 25.7*i; o = f'grain_{i+1}'; c = pol(a, 0, 8+6*(i%3)/2); B(o, 'tourbillon', c); t = r.uniform(1.1, 2.); M.box(o, o, (t, t, t), c, ry(a), 'y_coeur', 'nsewud', 4, t=.5)
    B('eclat', None, (0, 0, 0)); B('eclat_coeur', 'eclat', (0, 0, 0)); [M.box(f'eclat_coeur_{j}', 'eclat_coeur', (46, 46, 0), (0, 0, 0), (I3, ry(90), rx(90))[j], 'y_lueurl', 'n', 2, rayons=11, dur=1.3) for j in range(3)]
    for i in range(18):                                                 # les rayons, dans toutes les directions
        y = 1-2*(i+.5)/18; a = 137.5*i; q = math.sqrt(1-y*y); d = V(q*math.sin(math.radians(a)), y, q*math.cos(math.radians(a))); o = f'rayon_{i+1}'; B(o, 'eclat', (0, 0, 0)); L = r.uniform(17, 30); w = r.uniform(1.4, 3.); F = frame_zy(np.cross(d, (.31, .2, 1)), d)
        [M.box(f'{o}_{j}', o, (w, L, 0), d*(5+L/2), F@ry(90*j), 'y_rayon', 'n', 2, v0=0, v1=1) for j in range(2)]
    for i in range(12): d = norm(r.normal(size=3)); o = f'pixel_{i+1}'; B(o, 'eclat', d*7); t = r.uniform(1., 1.9); M.box(o, o, (t, t, t), d*7, fromE(r.uniform(-30, 30, 3)), 'y_coeur', 'nsewud', 4, t=.6)
    # un maillon du lien (8 de long, vers -Z)
    B('maillon', None, (0, 0, 0)); [M.box(f'maillon_{j}', 'maillon', (6, 8, 0), (0, 0, -4), rz(90*j)@rx(90), 'y_filetl', 'n', 3, l0=1.7, l1=1.7, a0=0, v0=.2, v1=.2, graine=11, lg=8., m0=0., m1=0.) for j in range(2)]; M.box('maillon_n', 'maillon', (4, 8, 0), (0, 0, -4), rz(45)@rx(90), 'y_filetl', 'n', 3, l0=.8, l1=.8, a0=0, v0=.1, v1=.1, graine=11, noyau=1, lg=8., m0=0., m1=0.)
    for i in range(2): o = f'maillon_p{i+1}'; B(o, 'maillon', (2.4*(1-2*i), .6, -3-3*i)); M.box(o, o, (.9, .9, .9), (2.4*(1-2*i), .6, -3-3*i), ry(20), 'y_coeur', 'nsewud', 4, t=.4)
    # notes de musique : tete, hampe, crochet, et leur couche transparente
    for o, k in NOTES.items():
        B(o, None, (0, 0, 0)); T_ = [(-2.2, 0), (4.2, 1.2)] if k == 2 else [(0, 0)]
        for j, (x, y) in enumerate(T_):
            M.rond(f'{o}_tete{j}', o, (x, y, 0), (4.4, 3.2, 2.4), rz(18), 'y_note', .26, 1, t=.6); M.box(f'{o}_hampe{j}', o, (.9, 9.4, .9), (x+1.7, y+5, 0), I3, 'y_note', 'nsewud', 4, t=1.2); M.box(f'{o}_gel{j}', o, (5.8, 4.6, 3.8), (x, y, 0), rz(18), 'y_coquel', 'nsewud', 3); M.box(f'{o}_gelh{j}', o, (2.2, 9., 2.2), (x+1.7, y+6.2, 0), I3, 'y_coquel', 'nsewu', 3)
        if k == 2: M.box(f'{o}_barre', o, (7.6, 1.9, 1.1), (2.7, 10.2, 0), rz(10.6), 'y_note', 'nsewud', 4, t=1.4); M.box(f'{o}_barre2', o, (6.4, 1.2, 1.0), (2.7, 7.4, 0), rz(10.6), 'y_note', 'nsewud', 4, t=1.)
        if k == 1: [M.bar(f'{o}_crochet{j}', o, a_, b_, 1.3, 1.0, 'y_note', up=(0, 0, 1), t=1.) for j, (a_, b_) in enumerate((((1.7, 9.4, 0), (4.2, 7.4, 0)), ((4.2, 7.6, 0), (4.4, 4.6, 0))))]
    # un seizieme de la portee : cinq lignes de lumiere a 32 de rayon
    B('portee', None, (0, 0, 0)); [M.box(f'portee_{i+1}', 'portee', (12.9, .55 if i%2 else .75, .3), (0, 2.6*i, -32), I3, 'y_ligne', 'ns', 4, t=.3*(i%2)) for i in range(5)]; M.box('portee_voile', 'portee', (12.8, 13, 0), (0, 5.2, -32), I3, 'y_coquel', 'n', 3, arete=0); return M
def effets_titan():
    """le cercle d'invocation et ses piliers, la trainee de la frappe, un pan de la vague (24 de large) et les rochers qu'elle souleve"""
    M = A(); B = M.bone; r = RS(6); B('cercle', None, (0, .4, 0)); M.box('cercle', 'cercle', (104, 104, 0), (0, .4, 0), rx(90), 'y_anneau', 'n', 2); B('cercle_lueur', 'cercle', (0, .8, 0)); M.box('cercle_lueur', 'cercle_lueur', (84, 84, 0), (0, .8, 0), rx(90), 'y_lueurs', 'n', 1, dur=.8, t=-1.2)
    for i in range(20):
        a = 18*i+r.uniform(-6, 6); q = (49, 36, 49, 22)[i%4]; c = pol(a, 0, q); h = r.uniform(26, 62)*(1.1 if q > 40 else .85); w = r.uniform(2.4, 5.2); o = f'pilier_{i+1}'; B(o, None, c); [M.box(f'{o}_{j}', o, (w, h, 0), c+V(0, h/2, 0), ry(a+90*j), 'y_pilier', 'n', 2, v0=0, v1=1) for j in range(2)]; M.box(o+'_n', o, (w*.4, h*.7, w*.4), c+V(0, h*.35, 0), ry(a), 'y_pilier', 'nsew', 3, v0=0, v1=.8, t=1.)
    for i in range(10): o = f'braise_{i+1}'; a = 36*i+11; c = pol(a, 2, 18+3*(i%7)); B(o, None, c); t = r.uniform(1.2, 2.2); M.box(o, o, (t, t, t), c, ry(a), 'y_couronne', 'nsewud', 4)
    B('balayage', None, (0, 0, 0))                                      # la griffe : cinq trainees concentriques, a plat, de la droite (+X) vers la gauche en passant devant
    for i in range(3): P_ = [tuple(pol(a, -3.*i, 60-9*i)) for a in np.linspace(98-4*i, -64+10*i, 15)]; o = f'griffe_{i+1}'; B(o, 'balayage', (0, 0, 0)); M.filet(o, o, P_, [.4, 2., 4., 6.2, 7.6-1.2*i, 6.2, .4], (0, 1, 0), 'y_filetc', pas=9., den=2)
    for i in range(2): q = 55-9*i; P_ = [tuple(pol(a, -1.5-3*i, q)) for a in np.linspace(92, -50+6*i, 15)]; o = f'griffe_{i+4}'; B(o, 'balayage', (0, 0, 0)); M.plan(o, o, [(P_, [.2, 1.2, 2.2, 3.2, 3.8, 3.2, .25])], (0, -1.5-3*i, 0), rx(-90), 'y_planc', den=2, t=.3)
    for i in range(16): a = 88-9.4*i; o = f'copeau_{i+1}'; c = pol(a, r.uniform(-7, 5), r.uniform(38, 58)); B(o, 'balayage', c); t = r.uniform(.5, 1.1); M.box(o, o, (t, t, t*r.uniform(1, 3)), c, ry(-a+90), 'y_couronne', 'nsewud', 3)
    B('vague', None, (0, 0, 0))
    for i, (x, z, h, w, mat, d_) in enumerate(((-8.6, 0, 27, 9.4, 'y_plant', 1), (7.8, 1.6, 32, 10, 'y_plant', -1), (-.6, -2.6, 21, 8.4, 'y_planc', -1), (12.8, -2.2, 15, 6, 'y_planc', 1), (-13, -2.4, 13, 5.6, 'y_planc', -1))): M.langue(f'flamme_{i+1}', 'vague', [(x, -2, z), (x+2.6*d_, h*.34, z+.6), (x-1.8*d_, h*.68, z+1.8), (x+3.4*d_, h, z+3.4)], [w*.9, w, w*.62, .4], (0, 0, -1), mat, den=2, trait=.8, ep=1.2, t=.3, croix=.45 if i < 3 else 0)
    for v in range(4):                                                  # des rochers sombres, fendus de lumiere
        o = f'roche_{v+1}'; B(o, None, (0, 0, 0)); T_ = (9.6, 7.6, 11.4, 6.4)[v]*V(1, .8, .9); F = fromE((14*v, 40*v, 22)); M.rond(o, o, (0, 0, 0), T_, F, 'y_roche', .2, 1, t=.3*v-.3); M.rond(o+'_b', o, F@(T_*[.34, .30, .1]), T_*.62, F@rz(24), 'y_roche', .2, 1, t=.4); [M.box(f'{o}_f{j}', o, (T_[0]*.10, T_[1]*(.7-.2*j), T_[2]*1.03), F@V(T_[0]*(.22-.4*j), 0, 0), F@rz(24-50*j), 'y_couronne', 'ns', 3, t=-.6) for j in range(2)]
    return M
