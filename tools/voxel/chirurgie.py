"""Les operations de Law : la Room et ses cercles gradues, la levitation, le grand coup, le coeur dans son cube, le couteau gamma, l'echange. Bleu clair, traits de chirurgien, cubes de verre."""
from formes import *
OPB = hx('06325e 0c62a8 1e9ade 58ccf6 9ee8ff d6f8ff ffffff'); CHA = hx('24040a 560a16 96182a d02e3a f25e58 ffa08c ffdccc'); GAM = hx('05401e 0b7c36 1cc458 62f28c b4ffc2 f2fff4 ffffff')
Y.update(o_vif=(OPB, 1, 'vif'), o_trait=(OPB, .85, 'trait'), o_film=(OPB, .10, 'film'), o_verre=(OPB, .26, 'nacre'), o_coque=(OPB, .26, 'coque'), o_filet=(OPB, .60, 'filet'), o_plan=(OPB, .54, 'plan'), o_lueur=(OPB, .85, 'lueur'), o_cercle=(OPB, .85, 'cercle2'), o_sceau=(OPB, .90, 'sceau'), o_pointille=(OPB, .95, 'pointille'), o_rayon=(OPB, .40, 'rayon'), o_chair=(CHA, 1, 'mat'), o_sang=(CHA, 1, 'vif'), o_lueurs=(CHA, .8, 'lueur'),
         o_gvif=(GAM, 1, 'vif'), o_gcoque=(GAM, .30, 'coque'), o_gfilet=(GAM, .66, 'filet'), o_gplan=(GAM, .60, 'plan'), o_glueur=(GAM, .88, 'lueur'), o_gcercle=(GAM, .90, 'cercle2'))
range_('o_', ('o_chair',))
class O_(N):
    def arete(s, n, bone, c, t, e, mat='o_vif', R=I3):
        """les douze aretes d'un cube de cote t"""
        i = 0
        for ax in range(3):
            for a in (-.5, .5):
                for b in (-.5, .5): v = [a, b]; v.insert(ax, 0); T_ = [e, e, e]; T_[ax] = t+e; i += 1; s.box(f'{n}_{i}', bone, T_, V(*c)+R@(V(*v)*t), R, mat, 'nsewud', 4)
    def cube(s, n, bone, c, t, R=I3): s.box(n, bone, (t, t, t), c, R, 'o_verre', 'nsewud', 3); s.arete(n+'_a', bone, c, t, max(.35, t*.07), R=R)
    def scalpel(s, n, bone, c, k=1., R=I3):
        """la pointe vers le bas"""
        q = lambda j, y, T_, mat='o_vif', **o: s.box(f'{n}_{j}', bone, V(*T_)*k, V(*c)+R@V(0, y*k, 0), R, mat, 'nsewud', 4, **o); q('lame', -3.4, (.5, 4., 1.6), t=1.4); q('pointe', -5.6, (.4, 1.6, .9), t=1.8); q('col', -.9, (.9, 1.4, 1.2), t=-1.); q('manche', 2.4, (1., 5.6, 1.4), t=-.4); q('gaine', 1.2, (2.2, 12, 2.6), 'o_coque')
def salle():
    """la Room (rayon 56) : une membrane presque invisible, des meridiens, le cercle gradue au sol, des croix qui tournent, une onde qui balaie"""
    M = O_(); B = M.bone; R = 56; B('film', None, (0, 0, 0)); M.sphere('film', 'film', (0, 0, 0), R, 'o_film', 6, 20, 1, (0., 90.), bord=1.)
    for i in range(10):
        a = 36*i; o = f'meridien_{i+1}'; B(o, None, (0, 0, 0)); P_ = [tuple(pol(a, R*math.sin(q), R*math.cos(q))) for q in np.radians(np.linspace(0, 90, 13))]; M.filet(o, o, P_, [2.6, 2., 1.6, 1.], lambda m: V(*m), 'o_filet', 7.5, 2, croix=False)
    for j, h_ in enumerate((24, 50)): o = f'parallele_{j+1}'; q = math.radians(h_); B(o, None, (0, 0, 0)); M.cercle(o, o, R*math.cos(q), R*math.sin(q), 1.8, 'o_filet', 0, 360, 8., 'cote', 2)
    B('sol', None, (0, 0, 0)); M.box('sol', 'sol', (118, 118, 0), (0, .5, 0), rx(90), 'o_sceau', 'n', 2, motif='ope'); B('sol_b', None, (0, 0, 0)); M.box('sol_b', 'sol_b', (92, 92, 0), (0, 1., 0), rx(90), 'o_cercle', 'n', 1)
    B('onde', None, (0, 0, 0)); M.cercle('onde', 'onde', 55, 0, 3.4, 'o_filet', 0, 360, 8., 'cote', 2, t=1.); B('eclair', None, (0, 0, 0)); M.box('eclair', 'eclair', (120, 120, 0), (0, 2, 0), rx(90), 'o_lueur', 'n', 1, rayons=12, dur=1.)
    for i in range(12): a = 30*i; h_ = (14, 34, 58, 24)[i%4]; q = math.radians(h_); c = pol(a, R*math.sin(q), R*math.cos(q)); d = norm(c); F = frame_zy(-d, (0, 1, 0)); o = f'croix_{i+1}'; B(o, None, (0, 0, 0)); [M.box(f'{o}_{j}', o, T_, c, F, 'o_vif', 'nsewud', 3, t=.6) for j, T_ in enumerate(((1.1, 5.4, .7), (5.4, 1.1, .7)))]
    return M
def levee():
    """sous une cible qui s'eleve : un plateau gradue, des anneaux, des traits qui montent, des scalpels et des cubes en orbite ; puis l'ecrasement"""
    M = O_(); B = M.bone; r = RS(4); B('plateau', None, (0, 0, 0)); M.box('plateau', 'plateau', (40, 40, 0), (0, .4, 0), rx(90), 'o_sceau', 'n', 4, motif='ope')
    for i in range(3): o = f'anneau_{i+1}'; B(o, None, (0, 0, 0)); M.box(o, o, (30, 30, 0), (0, 1, 0), rx(90), 'o_cercle', 'n', 3)
    for i in range(10): a = 36*i; c = pol(a, 10, 12+3*(i%2)); o = f'trait_{i+1}'; B(o, None, c); [M.box(f'{o}_{j}', o, (1.5, 16, 0), c, ry(90*j+a), 'o_trait', 'n', 3) for j in range(2)]
    for i in range(4): a = 90*i+20; o = f'scalpel_{i+1}'; c = pol(a, 14, 15); B(o, None, (0, 0, 0)); M.scalpel(o, o, c, 1., ry(-a)@rx(-14))
    for i in range(6): a = 60*i; o = f'cube_{i+1}'; c = pol(a, 6+5*(i%3), 17); B(o, None, c); M.cube(o, o, c, 2.4+.7*(i%3), fromE(r.uniform(-40, 40, 3)))
    B('choc', None, (0, 0, 0)); M.box('choc', 'choc', (92, 92, 0), (0, 1, 0), rx(90), 'o_lueur', 'n', 1, rayons=12, dur=1.1); M.box('choc_c', 'choc', (76, 76, 0), (0, 1.4, 0), rx(90), 'o_cercle', 'n', 2); B('jets', None, (0, 0, 0)); [M.langue(f'jet_{i+1}', 'jets', [tuple(pol(a, .5, 8)), tuple(pol(a+5, 5, 15)), tuple(pol(a-4, 9, 22)), tuple(pol(a+6, 8, 30))], [6.4, 7, 4.4, .3], pol(a+90, 0, 1), 'o_plan', croix=.6, den=2, ep=.6) for i, a in enumerate(range(0, 360, 36))]
    return M
def grand_coup():
    """Amputate (rayon 64, le ventre vers -Z) : un fil blanc, la nappe d'air tranche, la ligne de coupe en pointilles et ses croix, des cubes qui s'envolent"""
    M = O_(); B = M.bone; r = RS(5); B('lame', None, (0, 0, 0)); M.croissant('lame', 'lame', 64, 1.8, 7, 'o_vif', 'o_vif', 'o_filet', 150., pas=7., den=2)
    B('nappe', None, (0, 0, 0)); [M.cercle(f'nappe_{j}', 'nappe', R_, -.4*j, [.4, l*.6, l, l*.6, .4], 'o_filet', -72+4*j, 72-4*j, 8., 'haut', 2, noyau=0, t=-.5*j) for j, (R_, l) in enumerate(((56, 15), (46, 11), (37, 8)))]
    B('ligne', None, (0, 0, 0)); n = 26
    for i in range(n):
        a = -78+156*(i+.5)/n; M.box(f'ligne_{i}', 'ligne', (4.6, .5, .9), pol(a, .3, 71), ry(-a), 'o_vif', 'nsewud', 3, t=1.) if i%2 == 0 else None
        if i%6 == 3: [M.box(f'marque_{i}_{j}', 'ligne', (5, .5, 1.), pol(a, .3, 71), ry(-a+45+90*j), 'o_vif', 'nsewud', 3, t=1.4) for j in range(2)]
    for i in range(14): a = -70+140*(i+.5)/14; o = f'cube_{i+1}'; c = pol(a, 0, 60-9*(i%3)); B(o, None, c); M.cube(o, o, c, 2.6+1.1*(i%4), fromE(r.uniform(-40, 40, 3)))
    for i in range(3): a = -46+46*i; o = f'eclat_{i+1}'; c = pol(a, 0, 65); B(o, None, c); M.etincelle(o, o, c, 24, 'o_lueur', 1)
    return M
def coeur():
    """un coeur qui bat dans un cube de verre (18 de cote)"""
    M = O_(); B = M.bone; B('coeur', None, (0, 0, 0)); q = lambda n, c, T_, E_=(0, 0, 0), **o: M.rond(n, 'coeur', c, T_, fromE(E_), 'o_chair', .28, 2, **o)
    q('ventricule', (-.6, -1.6, 0), (7.4, 7.8, 6.6), (0, 0, 24)); q('pointe', (.9, -4.9, -.4), (4.2, 4.2, 4), (0, 0, 30), t=.3); q('oreillette_d', (-3., 2.4, .3), (4.4, 4.2, 4.4), t=-.4); q('oreillette_g', (2.7, 2.6, 0), (4.2, 3.8, 4.4), t=.3)
    M.boudin('aorte', 'coeur', [(.2, 2.4, 0), (.2, 5.4, .2), (2., 7., .4), (4.4, 6.2, .6), (5., 4.4, .6)], [1.8, 1.6, 1.4, 1.2, .9], 'o_sang', 1.6, 2, den=4, t=-.9); M.boudin('veine', 'coeur', [(-2.6, 2.8, .6), (-2.8, 5.8, .8), (-2.4, 7.6, .8)], [1.3, 1.1, .8], 'o_vif', 1.6, 2, den=4, t=-2.2); M.boudin('artere', 'coeur', [(.6, 3, -1.6), (-.6, 5.2, -2.2), (-3.2, 5.8, -1.8)], [1.2, 1., .7], 'o_vif', 1.5, 2, den=4, t=-1.8)
    [M.boudin(f'fil_{i}', 'coeur', P_, [.42, .34, .15], 'o_sang', 1.5, 2, den=5, t=-1.6) for i, P_ in enumerate(([(1.4, 1.4, -3.3), (.6, -1.4, -3.9), (1.8, -4.2, -3.)], [(-1.2, 1., -3.4), (-1.6, -1.8, -3.8), (-.4, -4.4, -3.2)], [(.6, -1.4, -3.9), (-1.2, -2.6, -3.9), (-2.6, -4., -2.9)]))]; M.box('lueur', 'coeur', (24, 24, 0), (0, 0, 4), I3, 'o_lueurs', 'n', 2, dur=1.5)
    B('cube', None, (0, 0, 0)); M.box('verre', 'cube', (17, 17, 17), (0, 0, 0), I3, 'o_verre', 'nsewud', 3); M.arete('arete', 'cube', (0, 0, 0), 17.4, 1.1); [M.box(f'coin_{i}', 'cube', (2.2, 2.2, 2.2), V((i & 1)-.5, ((i >> 1) & 1)-.5, ((i >> 2) & 1)-.5)*17.4, I3, 'o_vif', 'nsewud', 4, t=1.2) for i in range(8)]
    B('cercle', None, (0, 0, 0)); M.box('cercle', 'cercle', (34, 34, 0), (0, 0, 0), rx(90), 'o_cercle', 'n', 3)
    B('choc', None, (0, 0, 0)); M.etincelle('choc', 'choc', (0, 0, 0), 44, 'o_lueurs', 1, 9)
    for i in range(10): y = 1-2*(i+.5)/10; k = math.sqrt(1-y*y); c = pol(137.5*i, 5*y, 5*k); o = f'goutte_{i+1}'; B(o, None, c); M.rond(o, o, c, 1.4+.5*(i%3), fromE((20*i, 30, 0)), 'o_sang', .28, 1, t=-.6)
    return M
def gamma():
    """le couteau gamma : une lame de rayons vers -Z (40 de long), des anneaux qui tournent, trois arcs autour du poing"""
    M = O_(); B = M.bone; B('lame', None, (0, 0, 0)); k = len(M.boxes); M.lame('lame', 'lame', [(0, 0, -3), (0, 0, -12), (0, 0, -26), (0, .6, -35), (0, 1.8, -42)], [3., 4.6, 4.2, 3., .3], 1.5, (1, 0, 0), 1, 3., True)
    for b in M.boxes[k:]: b.mat = 'o_gvif'; b.p['t'] = {'a': -.8, 'b': .2, 'c': .2}.get(b.name.split('_')[1][0], 1.4)
    M.box('ame', 'lame', (1.9, 1.1, 32), (0, 0, -18), I3, 'o_gvif', 'nsewud', 4, t=2.); M.gaine('gaine', 'lame', [(0, 0, -1), (0, 0, -20), (0, 1, -40)], [4., 3.8, 1.6], 'o_gcoque', 8., (0, 1, 0), arete=0); [M.box(f'lueur_{j}', 'lame', (18, 58, 0), (0, 0, -21), rz(90*j)@rx(90), 'o_glueur', 'n', 2, dur=1.3, t=-.4) for j in range(2)]
    B('spirale', None, (0, 0, 0)); [M.filet(f'spirale_{h}', 'spirale', [((7-4.4*u)*math.sin(a), (7-4.4*u)*math.cos(a), -2-36*u) for u in np.linspace(0, 1, 11) for a in [math.radians(180*h+420*u)]], [.3, 3, 4, 3, .3], lambda m: V(m[0], m[1], .001), 'o_gfilet', 4., 3, croix=False) for h in range(2)]
    for i in range(3): o = f'anneau_{i+1}'; z = -5-10*i; B(o, None, (0, 0, z)); M.box(o, o, (24-5*i, 24-5*i, 0), (0, 0, z), I3, 'o_gcercle', 'n', 4)
    B('garde', None, (0, 0, 0)); [M.rond(f'garde_{i}_{j}', 'garde', rz(120*i+18*(j-1))@V(0, 8, 0), (4.6, 2.2, 2.6), rz(120*i+18*(j-1)), 'o_gvif', .26, 1, t=-.6+.5*(j == 1)) for i in range(3) for j in range(3)]; M.box('garde_l', 'garde', (34, 34, 0), (0, 0, .6), I3, 'o_glueur', 'n', 2, rayons=3, dur=1.4)
    B('impact', None, (0, 0, -44)); M.etincelle('impact', 'impact', (0, 0, -44), 62, 'o_glueur', 1, 9); B('jets', None, (0, 0, -40)); [M.langue(f'jet_{i+1}', 'jets', [tuple(d*3+V(0, 0, -40)), tuple(d*8+V(0, 0, -45)), tuple(d*11+V(0, 0, -52)), tuple(d*18+V(0, 0, -60))], [5, 5.4, 3.4, .3], tuple(np.cross(d, (0, 0, 1))), 'o_gplan', croix=.6, den=2, ep=.6) for i in range(8) for d in [rz(45*i)@V(0, 1, 0)]]; return M
def echange():
    """Shambles : la ou il etait, tout se defait en cubes ; deux fleches qui s'enroulent, trois anneaux (le milieu du corps a l'origine)"""
    M = O_(); B = M.bone; r = RS(6)
    for i in range(22): a = 137.5*i; y = -15+30*(i+.5)/22; c = pol(a, y, 5+3*(i%3)); o = f'cube_{i+1}'; B(o, None, c); M.cube(o, o, c, 2.4+1.1*(i%4), fromE(r.uniform(-30, 30, 3)))
    for i in range(3): o = f'anneau_{i+1}'; y = -11+11*i; B(o, None, (0, y, 0)); M.box(o, o, (38, 38, 0), (0, y, 0), rx(90), 'o_cercle', 'n', 3)
    B('fleches', None, (0, 0, 0))
    for h in range(2):                                                  # deux fleches en rond : l'un prend la place de l'autre
        M.cercle(f'fleche_{h}', 'fleches', 19, 0, [1., 4.6, 5.4, 5.4], 'o_filet', 180*h, 180*h+136, 5., 'haut', 3, t=.6); a = 180*h+146; F = np.stack([pol(a, 0, 1), V(0, 1, 0), np.cross(pol(a, 0, 1), V(0, 1, 0))], 1); [M.box(f'pointe_{h}_{j}', 'fleches', (8., 1.2, 2.4), pol(a, 0, 19)+F@V(2.6*l, 0, 0)*1., F@ry(38*l), 'o_vif', 'nsewud', 3, t=.8) for j, l in enumerate((1, -1))]
    B('eclair', None, (0, 0, 0)); M.etincelle('eclair', 'eclair', (0, 0, 0), 70, 'o_lueur', 1, 8); B('colonne', None, (0, 0, 0)); [M.box(f'colonne_{j}', 'colonne', (16, 40, 0), (0, 0, 0), ry(60*j), 'o_rayon', 'n', 2) for j in range(3)]; return M
def scan(t):
    g = G(t); L_ = 4.; g.tourne('sol', 0, 360*t/L_, 0); g.tourne('sol_b', 0, -360*t/L_, 0); [g.tourne(f'meridien_{i+1}', 0, 36*t/L_, 0) for i in range(10)]; [g.tourne(f'croix_{i+1}', 0, (360 if i%2 else -360)*t/L_, 0) for i in range(12)]; h_ = math.pi/2*(.5-.5*cos(2*math.pi*t/L_))*.94; k = cos(h_); g.taille('onde', max(.05, k), 1, max(.05, k)); g.bouge('onde', 0, 56*sin(h_), 0); g.taille('eclair', .02); return g.fin()
def ouvre(t):
    g = G(t); u = snap(t/.5); k = max(.02, u); [g.taille(n, k) for n in ['film', 'sol', 'sol_b', 'parallele_1', 'parallele_2', 'onde']+[f'meridien_{i+1}' for i in range(10)]+[f'croix_{i+1}' for i in range(12)]]; g.tourne('sol', 0, 120*(1-u), 0); g.taille('eclair', max(.02, 1.1*snap(t/.14)*(1-sm(.2, .5, t)))); return g.fin()
def leve(t):
    g = G(t); L_ = .8; g.tourne('plateau', 0, 90*t/L_, 0)
    for i in range(3): v = (t/L_+i/3)%1; g.bouge(f'anneau_{i+1}', 0, 30*v, 0); k = max(.02, (1.1-.5*v)*min(1, 6*v, 5*(1-v))); g.taille(f'anneau_{i+1}', k, 1, k)
    for i in range(10): v = (t/L_+.618*i)%1; g.bouge(f'trait_{i+1}', 0, 24*v-8, 0); g.taille(f'trait_{i+1}', 1, max(.02, min(1, 5*v, 4*(1-v))), 1)
    [(g.tourne(f'scalpel_{i+1}', 0, 90*t/L_, 0), g.bouge(f'scalpel_{i+1}', 0, 2*S_(t, L_, 1, 1.5*i), 0)) for i in range(4)]; [(g.tourne(f'cube_{i+1}', 360*t/L_, 360*t/L_, 0), g.bouge(f'cube_{i+1}', 0, 2.4*S_(t, L_, 1, i), 0)) for i in range(6)]; g.taille('choc', .02); g.taille('jets', .02); return g.fin()
def ecrase(t):
    g = G(t); u = t/.45; [g.taille(n, .02) for n in ['plateau']+[f'anneau_{i+1}' for i in range(3)]+[f'trait_{i+1}' for i in range(10)]+[f'scalpel_{i+1}' for i in range(4)]]; k = max(.02, (.2+.9*snap(u*1.3))*(1-sm(.28, .45, t))); g.taille('choc', k, 1, k); g.taille('jets', max(.02, (.4+.7*snap(t/.12))*(1-sm(.24, .45, t))))
    for i in range(6): d = pol(60*i, .7, 1); g.bouge(f'cube_{i+1}', *(d*26*snap(u)+V(0, -14*u*u, 0))); g.tourne(f'cube_{i+1}', 400*u, 300*u, 0); g.taille(f'cube_{i+1}', max(.02, 1-sm(.26, .44, t)))
    return g.fin()
def tranche(t):
    g = G(t); u = t/.7; f = 1-sm(.40, .70, t); g.taille('lame', 1, max(.02, f), 1); g.taille('nappe', 1, max(.02, f), 1); g.taille('ligne', max(.02, snap(t/.12)*(1-sm(.46, .68, t)))); R_ = np.random.RandomState(9)
    for i in range(14): v = R_.uniform(-1, 1, 3); a = -70+140*(i+.5)/14; g.bouge(f'cube_{i+1}', *(pol(a, 0, 1)*-18*u+V(0, 26*v[1]*u+6*u, 0))); g.tourne(f'cube_{i+1}', *(v*300*u)); g.taille(f'cube_{i+1}', max(.02, snap(t/.1)*(1-sm(.40, .68, t))))
    [g.taille(f'eclat_{i+1}', max(.02, max(0, sin(math.pi*min(1, max(0, (t-.08*i)/.34))))*1.2)) for i in range(3)]; return g.fin()
def bat(t):
    """deux coups rapproches, puis le repos (.7 s)"""
    g = G(t); p_ = lambda c, l: math.exp(-((t-c)/l)**2); k = 1+.17*p_(.12, .05)+.10*p_(.30, .06); g.taille('coeur', k, 1+.6*(k-1), k); g.tourne('coeur', 0, 0, 3*(k-1)*10); g.tourne('cube', 0, 0, 0); g.tourne('cercle', 0, 360*t/.7, 0); g.taille('choc', .02); [g.taille(f'goutte_{i+1}', .02) for i in range(10)]; return g.fin()
def serre(t):
    g = G(t); u = t/.5; k = 1-.52*sm(.0, .20, t); k2 = max(.02, k*(1-sm(.34, .5, t))); g.taille('coeur', k2, k2*1.1, k2); g.tourne('coeur', 0, 0, 7*sin(60*t)); q = 1-.22*sm(.02, .2, t); g.taille('cube', max(.02, q*(1-sm(.36, .5, t)))); g.taille('cercle', max(.02, 1-u)); g.taille('choc', max(.02, 1.2*snap((t-.18)/.06)*(1-sm(.26, .48, t))) if t > .18 else .02)
    for i in range(10): y = 1-2*(i+.5)/10; d = pol(137.5*i, y, math.sqrt(1-y*y)); v = max(0, t-.18)/.32; g.bouge(f'goutte_{i+1}', *(d*18*snap(v)+V(0, -10*v*v, 0))); g.taille(f'goutte_{i+1}', max(.02, 1-sm(.36, .5, t)) if t > .18 else .02)
    return g.fin()
def plante(t):
    g = G(t); u = snap(t/.14); f = 1-sm(.50, .70, t); g.bouge('lame', 0, 0, 14*(1-u)); g.taille('lame', max(.02, u*f), max(.02, u*f), max(.02, u*(.4+.6*f))); g.tourne('spirale', 0, 0, 900*t); g.taille('spirale', max(.02, u*f)); g.tourne('garde', 0, 0, -520*t); g.taille('garde', max(.02, u*f))
    for i in range(3): v = max(0, min(1, (t-.05*i)/.45)); g.taille(f'anneau_{i+1}', max(.02, (.4+1.3*snap(v))*min(1, 6*v)*(1-sm(.4, .66, t)))); g.tourne(f'anneau_{i+1}', 0, 0, 400*t*(1 if i%2 else -1))
    g.taille('impact', max(.02, 1.2*snap((t-.10)/.06)*(1-sm(.24, .50, t))) if t > .10 else .02); g.taille('jets', max(.02, (.4+.7*snap((t-.10)/.14))*(1-sm(.32, .56, t))) if t > .10 else .02); return g.fin()
def echange_g(t):
    g = G(t); u = t/.6; R_ = np.random.RandomState(3)
    for i in range(22): v = R_.uniform(-1, 1, 3); y = -15+30*(i+.5)/22; a = 137.5*i; d = pol(a, 0, 1); w = snap(u*1.1); g.bouge(f'cube_{i+1}', *(d*13*w+np.cross(d, (0, 1, 0))*9*u+V(0, 12*u*(.5+.5*v[1]), 0))); g.tourne(f'cube_{i+1}', *(v*340*u)); g.taille(f'cube_{i+1}', max(.02, snap(t/.07)*(1-sm(.26+.01*(i%8), .58, t))))
    for i in range(3): k = max(.02, (.5+.8*snap(u*1.2))*(1-sm(.36, .58, t))); g.taille(f'anneau_{i+1}', k, 1, k); g.tourne(f'anneau_{i+1}', 0, (300 if i%2 else -300)*u, 0)
    g.tourne('fleches', 0, -260*snap(u), 0); q = max(.02, snap(t/.1)*(1-sm(.40, .6, t))); g.taille('fleches', q); g.taille('eclair', max(.02, 1.15*snap(t/.06)*(1-sm(.10, .34, t)))); g.taille('colonne', max(.02, 1-u), 1, max(.02, 1-u)); return g.fin()
MODELES = dict(ope_room=(salle, 1024, anim(ouvre=(.5, False, ouvre, 20), scan=(4., True, scan, 10)), CLAIR), ope_lift=(levee, 512, anim(leve=(.8, True, leve, 15), ecrase=(.45, False, ecrase, 20)), CLAIR), ope_slash=(grand_coup, 1024, anim(tranche=(.7, False, tranche, 20)), CLAIR), ope_heart=(coeur, 512, anim(bat=(.7, True, bat, 20), serre=(.5, False, serre, 20)), CLAIR), ope_gamma=(gamma, 512, anim(plante=(.7, False, plante, 20)), CLAIR), ope_swap=(echange, 512, anim(echange=(.6, False, echange_g, 20)), CLAIR))
