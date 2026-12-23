"""L'arche d'or d'Ener (echelle 4 : 1 unite = un quart de bloc). Pont a la hauteur 0, 100 blocs de long, proue vers -Z.

Coque a facettes : flancs droits, fond plat, poupe carree, proue en coin (le contour du pont est celui de MaximEntity.halfWidth).
"""
from foudre import *
PAS, NB, NR = 28., 14, 10                                                  # travees de sept blocs : onze droites, trois pour la proue ; dix rames par bord
ST = [196-PAS*i for i in range(NB+1)]
def large(z): return 48. if z >= -112 else 48-(-112-z)*36/84
def fond(z): return 40. if z >= -112 else 40-(-112-z)*22/84
def bord(z, k):
    """points d'une demi-section : 0 le pont, 1 a mi-flanc, 2 le bouchain, 3 le bord du fond plat"""
    w, d = large(z), fond(z); return np.array([(w, 0, z), (w, -.27*d, z), (w, -.54*d, z), (.62*w, -d, z)][k], float)
def dalle(M, n, bone, a, b, c, d, ep, mat, s_=1, dehors=0., marge=(.6, .6), **p):
    """plaque epaisse posee sur le quadrilatere a (arriere haut), b (avant haut), c (arriere bas), d (avant bas) ; s_ = -1 : l'autre bord"""
    u = (a+c-b-d)/2; v = (a+b-c-d)/2; Z = norm(u); X = norm(np.cross(v, Z)); Y = np.cross(Z, X); S_ = np.diag([s_, 1, 1]); q = (a+b+c+d)/4+X*dehors; R = S_@np.stack([X, Y, Z], 1)@S_
    return M.box(n, bone, (ep, np.linalg.norm(v)+marge[0], np.linalg.norm(u)+marge[1]), S_@q, R, mat, 'nsewud', 2, **p), S_@q, S_@X
def bouclier(M, n, bone, c, X, q):
    """tambour d'or accroche a une paroi (X : vers l'exterieur)"""
    F = vers(X); c = np.array(c, float); M.bague(n+'_jante', bone, c+F@np.array([0, 0, 1.6]), F, 8, q*1.12, q*.28, 3.6, 'or_', lt=.4); M.galette(n+'_peau', bone, c+F@np.array([0, 0, 1.2]), F, 8, q*.9, 2.6, 'peau', lt=.6)
    for k in range(3): Q = F@rz(120*k+20); M.box(f'{n}_virgule{k+1}a', bone, (q*.32, q*.32, .6), c+Q@np.array([0, q*.38, 2.6]), Q@rz(20), 'e_vio', 'nsewu', 2, lv=3.6); M.box(f'{n}_virgule{k+1}b', bone, (q*.38, q*.16, .6), c+Q@np.array([q*.26, q*.5, 2.6]), Q@rz(-34), 'e_vio', 'nsewu', 2, lv=3.6)
def fenetre(M, n, bone, c, X, w, h):
    """fenetre eclairee, a cadre et a montant"""
    F = vers(X); b = lambda m, q, sz, mat, **p: M.box(f'{n}_{m}', bone, sz, np.array(c, float)+F@np.array(q, float), F, mat, 'nsewud', 2, **p); b('jour', (0, 0, .5), (w, h, 1.4), 'e_vio', lv=5.8); b('haut', (0, h/2+.7, 1), (w+4, 2, 2.6), 'or_', lt=.7); b('bas', (0, -h/2-.7, 1), (w+4, 2, 3), 'or_', lt=.3); b('g', (-w/2-.6, 0, .9), (1.8, h, 2.2), 'or_', lt=.4); b('d', (w/2+.6, 0, .9), (1.8, h, 2.2), 'or_', lt=.4); b('montant', (0, 0, 1), (1.1, h, 1.4), 'or_s', lt=.6)
def arche():
    M = E(); B = M.bone; r = RS(2); I3 = np.eye(3); c = lambda n, b, q, sz, mat, e=(0, 0, 0), den=2, **p: M.c(n, b, q, sz, mat, e=e, den=den, **p); B('arche', None, (0, 0, 0)); B('coque', 'arche', (0, 0, 0)); B('pont', 'arche', (0, 0, 0)); B('greement', 'arche', (0, 0, 0)); B('chateau', 'arche', (0, 0, 156)); B('proue', 'arche', (0, 0, -196)); K_ = 'coque'
    # ---------------------------------------------------------------- flancs : deux rangs de plaques, un pan coupe, des membrures boulonnees
    for s_ in (1, -1):
        t = 'd' if s_ > 0 else 'g'
        for i in range(NB):
            z0, z1 = ST[i], ST[i+1]; zc = (z0+z1)/2; P = [(bord(z0, k), bord(z1, k)) for k in range(4)]; droit = i < 11
            for k in (0, 1): dalle(M, f'flanc{k+1}_{i+1}{t}', K_, *P[k], *P[k+1], 4, ('or_', 'or_s')[(i+k)%2], s_, -1.4, lt=r.uniform(-.1, .3))
            b, q, X = dalle(M, f'pan{i+1}{t}', K_, *P[2], *P[3], 4, ('or_s', 'or_')[i%2], s_, -1.4, lt=r.uniform(0, .5)); F = b.R; M.box(f'pan_cadre{i+1}{t}', K_, (1.6, 7, PAS*.62), q+X*1.6, F, 'or_', 'nsewud', 2, lt=.7); M.box(f'pan_feu{i+1}{t}', K_, (2.4, 3, PAS*.5), q+X*1.7, F, 'e_vio', 'nsewud', 2, lv=6)
            for k, (w, h, mat, d) in enumerate(((7, 6, 'or_', 1.4), (5, 4.6, 'or_', 1.2), (4.6, 4.6, 'or_s', 0))): a, e = [np.diag([s_, 1, 1])@(p+[d, .4 if k == 0 else 0, 0]) for p in P[(0, 2, 3)[k]]]; M.bar(f'lisse{k+1}_{i+1}{t}', K_, a, e, w, h, mat, ext=1.4, den=2, lt=.5)
            m = (P[0][0]+P[0][1]+P[2][0]+P[2][1])/4; X = norm(np.array([PAS, 0, -(large(z0)-large(z1))])); S_ = np.diag([s_, 1, 1]); X = S_@X; T_ = np.array([X[2]*s_, 0, -X[0]*s_])
            if droit and i%2 == 0: bouclier(M, f'bouclier{i+1}{t}', K_, S_@m+X*.6, X, 8.8)
            elif droit: [fenetre(M, f'jour{i+1}{t}{j+1}', K_, S_@m+T_*6.8*d+X*.6, X, 7, 10) for j, d in enumerate((-1, 1))]
            else: M.eclair(f'trait{i+1}{t}', K_, [S_@m+X*1.6+np.array([0, y, 0])+T_*u*s_ for u, y in ((-12, -5), (-2, 2.4), (-1, -2.6), (12, 5))], 2.4, bone=False, lv=6.2)
            # membrure a l'arriere de la travee
            p0, p2, p3 = [S_@bord(z0, k) for k in (0, 2, 3)]; X = norm(S_@np.array([1, 0, 0 if i < 12 else -.43])); M.box(f'membrure{i+1}{t}', K_, (5, .54*fond(z0)+3, 6), (p0+p2)/2+X*1.4, vers(X)@ry(-90), 'or_', 'nsewud', 2, lt=.3); M.bar(f'membrure_bas{i+1}{t}', K_, p2+X*1.2, p3+[0, -1.6, 0], 6, 5, 'or_', up=X, ext=2, den=2, lt=.1)
            for j, y in enumerate((-4.4, -.54*fond(z0)+4)): M.hexa(f'membrure_boulon{i+1}{t}{j+1}', K_, (p0[0], y, z0)+X*3.9, vers(X), 2.2, 1.5, 'or_', 'or_s')
            # parapet droit, poteaux a pointe
            a, e = [S_@np.array([large(z)-1.4, 0, z]) for z in (z0, z1)]; M.bar(f'parapet{i+1}{t}', 'pont', a+[0, 3.6, 0], e+[0, 3.6, 0], 2.4, 6.6, 'or_s', ext=.4, den=2, lt=.4); M.bar(f'main_courante{i+1}{t}', 'pont', a+[0, 7.8, 0], e+[0, 7.8, 0], 4.4, 2, 'or_', ext=.8, den=2, lt=.7); c(f'poteau{i+1}{t}', 'pont', a+[0, 6, 0], (5, 12, 5), 'or_', lt=.4); c(f'poteau_tete{i+1}{t}', 'pont', a+[0, 12.6, 0], (6.6, 1.8, 6.6), 'or_', lt=.8); M.pic(f'poteau_pic{i+1}{t}', 'pont', a+[0, 13.4, 0], I3, 4.4, 6, 'o_spk', 'or_', 45)
            for j, u in enumerate((.25, .5, .75)): M.box(f'creneau{i+1}{t}{j+1}', 'pont', (2.6, 3.4, 4), a*(1-u)+e*u+[0, 10, 0], I3 if droit else vers(X)@ry(-90), 'or_', 'nsewud', 2, lt=.5)
    # ---------------------------------------------------------------- fond plat, quille et quatre turbines de foudre
    TU = (1, 4, 7, 10)
    for i in range(NB):
        z0, z1 = ST[i], ST[i+1]; zc = (z0+z1)/2; a, e = [np.array([0, -fond(z)-.2, z]) for z in (z0, z1)]; w = .62*(large(z0)+large(z1)); M.bar(f'fond{i+1}', K_, a, e, w, 4, ('or_s', 'or_b')[i%2], ext=.6, den=2, lt=.5)
        i in TU or M.bar(f'quille{i+1}', K_, a-[0, 3.6, 0], e-[0, 3.6, 0], 8, 6, 'or_', ext=.8, den=2, lt=.2)
        for s_ in (1, -1): i in TU or M.bar(f'longeron{i+1}_{s_}', K_, a+[s_*w*.3, -2, 0], e+[s_*w*.3, -2, 0], 4, 3.4, 'or_', ext=.8, den=2, lt=.3)
        if i in TU:
            n = f'turbine_{TU.index(i)+1}'; o = np.array([0, -42.6, zc]); B(n, K_, o); D = rx(90); M.bague(n+'_jante', K_, o-[0, 1, 0], D, 12, 16, 3.4, 6, 'or_', lt=.5); M.galette(n+'_feu', K_, o+[0, .6, 0], D, 12, 12.8, 1.4, 'e_vio', lv=5.2); M.galette(n+'_moyeu', n, o-[0, 2.4, 0], D, 8, 4, 4, 'or_', lt=.4); M.hexa(n+'_vis', n, o-[0, 4.2, 0], D, 2.4, 1.6, 'or_', 'or_s')
            for k in range(6): R = D@rz(60*k); M.box(f'{n}_pale{k+1}', n, (4.4, 9.4, 1), o-[0, 2, 0]+R@np.array([0, 8, 0]), R@ry(28), 'or_', 'nsewud', 2, lt=.6)
    # ---------------------------------------------------------------- pont
    Zp = [(ST[i], ST[i+1]) for i in range(11)]+[(-112-7*k, -119-7*k) for k in range(12)]
    for i, (z0, z1) in enumerate(Zp):
        zc = (z0+z1)/2; w = large(zc); l = z0-z1+.3; c(f'pont{i+1}', 'pont', (0, -1.1, zc), (1.42*w, 2.2, l), 'bois', lt=.9); c(f'pont_bord{i+1}', 'pont', (0, -1.6, zc), (2*w, 2.6, l), 'or_', dk=.1)
        if i < 11: c(f'traverse{i+1}', 'pont', (0, -.7, z1), (1.44*w, 2, 2.6), 'or_', lt=.5); [c(f'filet{i+1}_{s_}', 'pont', (s_*21, -.7, zc), (1.8, 2, l), 'or_', lt=.4) for s_ in (1, -1)]
    # ---------------------------------------------------------------- poupe carree : tableau, fenetres, tambour, deux tuyeres
    c('tableau_a', K_, (0, -11, 198), (100, 23, 5), 'or_s', lt=.3); c('tableau_b', K_, (0, -26.6, 197.4), (80, 9, 5), 'or_'); c('tableau_c', K_, (0, -35.4, 197), (64, 10, 5), 'or_s'); c('tableau_h', K_, (0, 1, 199.4), (104, 6, 6), 'or_', lt=.5); c('tableau_m', K_, (0, -22.4, 199.6), (98, 4, 5), 'or_', lt=.4); bouclier(M, 'tableau_tambour', K_, (0, -10.6, 200.6), (0, 0, 1), 10.5)
    for s_ in (1, -1):
        for j in range(3): fenetre(M, f'tableau_jour{s_}{j+1}', K_, (s_*(17.6+11.6*j), -10.8, 200.6), (0, 0, 1), 6.6, 11)
        o = np.array([s_*19., -32.4, 201.]); F = I3; M.bague(f'tuyere{s_}', K_, o, F, 10, 8.4, 2.2, 9, 'or_', lt=.4); M.bague(f'tuyere_col{s_}', K_, o+[0, 0, 4.6], F, 10, 9.4, 1.8, 2.6, 'or_s', lt=.8); M.galette(f'tuyere_feu{s_}', K_, o+[0, 0, 1.4], F, 10, 6.4, 1.6, 'e_vio', lv=6.4); n = f'flux_{"right" if s_ > 0 else "left"}'; B(n, K_, o+[0, 0, 3])
        for k, (w, l, lv) in enumerate(((9, 12, 6.2), (6.4, 21, 7), (3.4, 30, 8))): M.box(f'{n}_{k+1}', n, (w, w, l), o+[0, 0, 3+l/2], rz(45*k), 'e_beam', 'nsewud', 2, lv=lv, edge=.4)
        c(f'tour{s_}', K_, (s_*49, -2, 196), (12, 40, 12), 'or_', lt=.2); c(f'tour_bague{s_}', K_, (s_*49, 14, 196), (15, 4, 15), 'or_s', lt=.8); c(f'tour_tete{s_}', K_, (s_*49, 20, 196), (11, 9, 11), 'or_', lt=.4); [M.box(f'tour_jour{s_}{k+1}', K_, (4, 5.6, 1.2), np.array([s_*49., 20, 196])+ry(90*k)@np.array([0, 0, 5.6]), ry(90*k), 'e_vio', 'nsewud', 2, lv=6) for k in range(4)]; c(f'tour_toit{s_}', K_, (s_*49, 25.6, 196), (15, 2.6, 15), 'or_', lt=.8); M.pic(f'tour_pic{s_}', K_, (s_*49, 26.6, 196), I3, 10, 17, 'o_spk', 'or_', 45)
    # ---------------------------------------------------------------- proue en coin : etrave, eperon, soleil-tambour sur un mat droit
    V_ = 'proue'; c('etrave_face', V_, (0, -8.6, -197), (26, 21, 6), 'or_s', lt=.4); M.bar('etrave', V_, (0, -21, -193), (0, 5, -212), 10, 11, 'or_', den=2, lt=.5); M.bar('etrave_feu', V_, (0, -17.6, -201.4), (0, 1.6, -215.4), 3, 7, 'e_vio', den=2, lv=6.2)
    for k in range(6): z = -204-9*k; q = 17-2.5*k; M.box(f'eperon{k+1}', V_, (q, q, 9.6), (0, 3.4+.5*k, z-4.5), rz(45), ('or_', 'or_s')[k%2], 'nsewud', 2, lt=.4); k%2 == 0 and M.box(f'eperon_bague{k+1}', V_, (q+3, q+3, 2.4), (0, 3.4+.5*k, z-1), rz(45), 'or_', 'nsewud', 2, lt=.9)
    M.pic('eperon_pointe', V_, (0, 6.4, -258), rx(-90), 6, 22, 'o_spk', 'or_', 45); o = np.array([0, 58., -214.]); F = vers((0, .06, -1)); M.bar('mat_proue', V_, (0, 2, -194), (0, 46, -211), 8, 8, 'or_s', up=(1, 0, 0), den=2, lt=.4); M.tambour('soleil', V_, o, F, 15, 9)
    for s_ in (1, -1): M.bar(f'jambe_proue{s_}', V_, (s_*13, 2, -182), (s_*3, 34, -205), 5, 5, 'or_', up=(1, 0, 0), den=2, lt=.4); M.bar(f'arete_proue{s_}', V_, (s_*12, 1, -196), (0, 5, -222), 5, 6, 'or_', den=2, lt=.6)
    for k in range(12): Q = F@rz(30*k+15); M.pic(f'soleil_rayon{k+1}', V_, o+Q@np.array([0, 17, 0]), Q, 7, 11 if k%2 else 16, 'o_spk', 'or_')
    # ---------------------------------------------------------------- temple de poupe : trois etages carres, toits debordants a coins releves
    C_ = 'chateau'; y = 0
    for k, (w, d, h) in enumerate(((33, 27, 19), (24, 19, 16), (15.5, 12, 13))):
        o = np.array([0, y, 156.]); c(f'etage{k+1}', C_, o+[0, h/2, 0], (2*w, h, 2*d), 'or_s', lt=.4); c(f'plinthe{k+1}', C_, o+[0, 1.6, 0], (2*w+4, 3.2, 2*d+4), 'or_', lt=.3); c(f'frise{k+1}', C_, o+[0, h-3, 0], (2*w+2.4, 3, 2*d+2.4), 'or_b', lt=.4)
        for a in (1, -1):
            for e in (1, -1): c(f'pilier{k+1}_{a}{e}', C_, o+[a*w, h/2, e*d], (5.4, h, 5.4), 'or_', lt=.5)
        J = 4 if k == 0 else 3 if k == 1 else 2
        for a, X in enumerate(((0, 0, -1), (0, 0, 1), (1, 0, 0), (-1, 0, 0))):
            L, D_ = (w, d) if a < 2 else (d, w); T_ = np.array([1., 0, 0]) if a < 2 else np.array([0, 0, 1.])
            for j in range(J):
                u = (j+.5)/J*2-1
                if k == 0 and a == 0 and j in (1, 2): continue
                fenetre(M, f'temple_jour{k+1}_{a+1}{j+1}', C_, o+np.array(X, float)*(D_+.2)+T_*u*L*.8+[0, h*.47, 0], X, L*.62/J*1.5, h*.42)
        for m, (dw, e_, l) in enumerate(((9, 2.6, .8), (6, 2.4, .3), (2.6, 2.2, .6))): c(f'toit{k+1}_{m+1}', C_, o+[0, h+1.2+2.1*m, 0], (2*w+2*dw, e_, 2*d+2*dw), ('or_', 'or_s', 'or_')[m], lt=l)
        for a in (1, -1):
            for e in (1, -1): V = np.array([a, 0, e])/math.sqrt(2); M.bar(f'coin{k+1}_{a}{e}', C_, o+[a*(w+5), h+1.6, e*(d+5)], o+np.array([a*(w+9), h+2, e*(d+9)])+V*4+[0, 4.4, 0], 4.4, 2.8, 'or_', den=2, lt=.9)
        y += h+6
    for m in range(4): c(f'pyramide{m+1}', C_, (0, y+1.4+2.8*m, 156), (25-6*m, 3.2, 20-4.6*m), 'or_', lt=.2*m)
    M.pic('fleche', C_, (0, y+11.6, 156), I3, 7, 26, 'o_spk', 'or_', 45); c('fleche_anneau', C_, (0, y+18, 156), (10, 2.4, 10), 'or_', e=(0, 45, 0), lt=.8)
    c('porte_feu', C_, (0, 8, 128.6), (15, 13.6, 1.6), 'e_vio', lv=5.4); [c(f'porte_montant{s_}', C_, (s_*9.4, 8.6, 127.6), (4.4, 17, 5), 'or_', lt=.6) for s_ in (1, -1)]; c('porte_linteau', C_, (0, 17.4, 127.4), (27, 4, 6), 'or_', lt=.8); bouclier(M, 'porte_tambour', C_, (0, 25.4, 131), (0, .1, -1), 7.4)
    for k in range(3): c(f'marche{k+1}', C_, (0, .8+1.1*(2-k)/1.4, 125-4*k), (26+5*k, 1.6+1.4*(2-k), 4.6), 'or_', lt=.3*k)
    # trois mats, leurs vergues, leurs voiles gonflees et leurs helices
    HE = []
    for k, (z, h) in enumerate(((-104, 120), (72, 136), (-152, 80))):
        for j in range(4): y0 = h*j/4; M.galette(f'mat{k+1}_{j+1}', 'greement', (0, y0+h/8, z), UP, 8, 3.8-.55*j, h/4+.6, 'or_s', lt=.3); M.bague(f'mat_bague{k+1}_{j+1}', 'greement', (0, y0+2, z), UP, 8, 4.9-.5*j, 1.6, 2.6, 'or_', lt=.5)
        f = min(1, h/120+.2)
        for j, a in enumerate((.45, .8)): w = (36, 24)[j]*f; c(f'vergue{k+1}_{j+1}', 'greement', (0, h*a, z), (2*w, 2.6, 2.6), 'or_', lt=.5); [M.hexa(f'vergue_bout{k+1}_{j+1}_{s_}', 'greement', (s_*w, h*a, z), ry(90*s_), 2.6, 2.2, 'or_', 'or_s') for s_ in (1, -1)]
        for i in range(5):
            for j in range(4):
                v = (j+.5)/4; w = (34+(23-34)*v)*f; u = (i+.5)/5*2-1; g = lambda u, v: np.array([(34+(23-34)*v)*f*u, h*(.45+.35*v), z-10.4*(1-u*u)*math.sin(math.pi*(.15+.7*v))]); q = g(u, v); X = norm(g(min(1, u+.2), v)-g(max(-1, u-.2), v)); Y = norm(g(u, min(1, v+.12))-g(u, max(0, v-.12))); Z = norm(np.cross(X, Y)); Y = np.cross(Z, X); M.box(f'voile{k+1}_{i+1}_{j+1}', 'greement', (2*w/5+1.4, h*.35/4+1.2, 1.2), q, np.stack([X, Y, Z], 1), 'toile' if 0 < i < 4 else 'or_', 'nsewud', 2, lt=.2*(j%2))
        q = np.array([0, h*.625, z-10.4*math.sin(math.pi*.5)-.4]); M.bague(f'embleme{k+1}', 'greement', q, AV, 10, 9.4*f, 1.8, 2, 'or_', lt=.6)
        for i in range(3): Q = AV@rz(120*i); M.box(f'embleme{k+1}_a{i+1}', 'greement', (4.4*f, 4.4*f, 1.6), q+Q@np.array([0, 4*f, 0]), Q@rz(20), 'e_vio', 'nsewu', 2, lv=4); M.box(f'embleme{k+1}_b{i+1}', 'greement', (4.6*f, 2*f, 1.6), q+Q@np.array([3*f, 5.4*f, 0]), Q@rz(-34), 'e_vio', 'nsewu', 2, lv=4.6)
        HE.append((0, h+10, z))
    HE += [(-36, 28, 104), (36, 28, 104)]
    for k, o in enumerate(HE):
        o = np.array(o, float); n = f'helice_{k+1}'; B(n, 'greement', o); k > 2 and M.galette(f'pied{k}', 'greement', o-[0, 14, 0], UP, 8, 2, 28, 'or_s'); k < 3 and M.galette(f'pivot{k}', 'greement', o-[0, 5, 0], UP, 8, 1.8, 10, 'or_s'); M.galette(n+'_moyeu', n, o, UP, 8, 4, 4, 'or_', lt=.4); M.hexa(n+'_vis', n, o+[0, 2, 0], UP, 2.2, 1.6, 'or_', 'or_s')
        for i in range(4): R = ry(90*i); [M.box(f'{n}_pale{i+1}{j}', n, (l, 1., w), o+R@np.array([x, .2+.5*j, 0]), R@rx(16), 'or_', 'nsewud', 2, lt=.3+.3*j) for j, (x, l, w) in enumerate(((8, 11, 6), (17, 10, 8), (25, 7, 5.4)))]
    # rames et ailes
    for i in range(NR):
        z = 154-PAS*i; n = f'rame_{i+1}_right'; o = np.array([large(z)-3, -20, z]); M.bone2(n, 'arche', o); i0 = len(M.boxes); M.bar(n+'_manche', n, o, o+[20, -4, 0], 2, 2, 'or_s', den=2, lt=.4); M.bar(n+'_pale', n, o+[17, -3.4, 0], o+[33, -9.6, 0], 7, 1.6, 'or_', up=(0, 1, 0), den=2, lt=.2); M.bar(n+'_bout', n, o+[32, -9.2, 0], o+[37, -11.6, 0], 4.4, 1.4, 'or_', up=(0, 1, 0), den=2, lt=.8); M.hexa(n+'_tolet', K_, o+[2.6, 0, 0], ry(90), 3.4, 1.6, 'or_', 'or_s'); M.mirror(i0)
    M.bone2('aile_right', 'arche', (47, -4, -40)); i0 = len(M.boxes); A = 'aile_right'; o = np.array([47., -4, -40]); os_ = courbe([(0, 0, 0), (9, 34, -3), (15, 54, 14), (18, 58, 44), (19, 54, 78), (20, 46, 104)]); I = M.effile('aile_os_right', A, [o+p for p in ((0, 0, 0), (9, 34, -3), (15, 54, 14), (18, 58, 44), (19, 54, 78), (20, 46, 104))], 5., 1.4, 'or_', 6.)
    for k in range(13):
        q = os_[int((.16+.84*k/12)*(len(os_)-1))]+o; L = 24+3.6*k-1.1*max(0, k-8)**2; D = norm([.10, -.92+.055*k, .30+.055*k]); R = frame_zy(-D, (1, 0, 0)); w = 9.6; x = .5*(k%2)
        for j, (a, l, wj) in enumerate(((0, .5, 1.), (.46, .34, .86), (.76, .26, .56))): M.box(f"plume{k+1}_{chr(97+j)}_right", A, (wj*w, 1.5-.2*j, L*l), q+[x+.35*j, 0, 0]+D*L*(a+l/2), R, ('or_', 'toile')[k%2] if j < 2 else 'or_', 'nsewud', 2, lt=.3*j+.2)
        M.box(f'plume{k+1}_rachis_right', A, (1.3, 2.6, L*.9), q+[x, 0, 0]+D*L*.46, R, 'or_s', 'nsewud', 2, lt=.8)
        k%3 == 0 and M.hexa(f'aile_boulon{k}_right', A, q+[2, 0, 0], ry(90), 2.8, 2, 'or_', 'or_s')
    M.mirror(i0)
    # socle du coeur d'energie : trois gradins carres, quatre griffes coudees et leurs tambours
    for k, (w, h, y) in enumerate(((25, 4, 0), (19.5, 4, 3.6), (13, 3.4, 7))): c(f'socle{k+1}', 'pont', (0, y+h/2, -16), (2*w, h, 2*w), ('or_s', 'or_', 'or_s')[k], lt=.3); [M.box(f'socle_fil{k+1}_{a+1}', 'pont', (2*w-2, 1, 1.2), np.array([0, y+h, -16.])+ry(90*a)@np.array([0, 0, w-1.6]), ry(90*a), 'e_vio', 'nsewud', 2, lv=6) for a in range(4)]
    for i in range(4):
        v = ry(90*i+45)@np.array([0, 0, 1.]); o = np.array([0, 0, -16.]); Z = [o+v*30, o+v*40+[0, 24, 0], o+v*36+[0, 46, 0], o+v*17+[0, 62, 0]]
        for k, (a, b, w) in enumerate(zip(Z, Z[1:], (9, 7, 5))): M.bar(f'griffe{i+1}_{k+1}', 'pont', a, b, w, w, ('or_', 'or_s', 'or_')[k], up=ry(90*i+135)@np.array([0, 0, 1.]), ext=w*.6, den=2, lt=.3+.2*k)
        for k, q in enumerate(Z[1:3]): M.box(f'griffe_noeud{i+1}_{k+1}', 'pont', (10-2*k, 10-2*k, 10-2*k), q, ry(90*i+45), 'or_', 'nsewud', 2, lt=.7)
        M.tambour(f'griffe_tambour{i+1}', 'pont', o+v*47+[0, 24, 0], ry(90*i+45), 7.4, 5)
    for b in M.boxes:
        if max(b.size) > 7 and b.den > 2: b.den = 2
    return M
def vogue(t):
    g = G(t); w = pi2*t/4
    for k in range(5): g.tourne(f'helice_{k+1}', 0, 360*(8 if k < 3 else 10)*t/4*(-1)**k, 0)
    for k in range(4): g.tourne(f'turbine_{k+1}', 0, 360*6*t/4*(-1)**k, 0)
    for d, s_ in D2: g.taille(f'flux_{d}', 1+.06*sin(14*w+s_), 1+.06*sin(14*w+s_), 1+.22*sin(10*w+s_))
    for i in range(NR):
        a = 2*w-.5*i
        for d, s_ in D2: g.tourne(f'rame_{i+1}_{d}', 0, 17*cos(a)*s_, 15*sin(a)*s_)
    for d, s_ in D2: g.tourne(f'aile_{d}', 0, 3*s_*sin(w-.8), -(5+8*sin(w))*s_)
    return g.fin()
MODELES = dict(maxim_ark=(arche, 2048, lambda: dict(vogue=anime(4., True, vogue, 30))))
