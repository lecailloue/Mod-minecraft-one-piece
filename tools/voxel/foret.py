"""Le fruit de la foret, embelli : les chenes du jeu restent, on ajoute des racines torsadees, une cage de ronces, l'esprit de l'arbre, des feuilles en relief, le vent, un sceau de feuillage, un gland aile, un bosquet fleuri."""
from formes import *
MUS = hx('16240c 263c14 3e5c20 5c8230 80a848 aacc70 d6eca8'); CHA2 = hx('5a1010 8e1c18 c8322a ee5a48 ff9a86 ffdcd0 ffffff')
Y.update(f_mousse=(MUS, 1, 'mat'), f_sceau=(SEV, .92, 'sceau'), f_cercle=(hx('1c5208 48941a 8cd634 c2f674 e6ffb4 f6ffe0 ffffff'), .85, 'cercle2'), f_yeux=(hx('1c5208 48941a 8cd634 c2f674 e6ffb4 f6ffe0 ffffff'), 1, 'vif'), f_noir=(hx('050803 0a1206 142010 22341a 34502a'), 1, 'trou'), f_chapeau=(CHA2, 1, 'mat'), f_pied=(hx('6a5a44 94846a bcae92 dcd2ba f0e9d8 fbf7ec ffffff'), 1, 'mat'), f_lueurp=(FLR, .75, 'lueur'), f_rayonl=(SEV, .30, 'rayon'))
range_('f_', ('f_bois', 'f_boisc', 'f_fleur', 'f_mousse', 'f_chapeau', 'f_pied', 'f_noir'))
class B_(N):
    def torsade(s, n, bone, pts, r0, r1, brins=2, tour=1.2, k=.62, mat='f_bois', pas=3., den=3, **p):
        """des brins de bois enroules les uns autour des autres le long d'une courbe"""
        C = courbe(pts); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; m = max(5, int(L[-1]/4.)); I = np.stack([np.interp(np.linspace(0, L[-1], m+1), L, C[:, j]) for j in range(3)], 1)
        for b in range(brins):
            Q = []
            for i in range(m+1): v = norm(I[min(m, i+1)]-I[max(0, i-1)]); F = frame_zy(v, (.02, 0, 1) if abs(v[2]) < .9 else (0, 1, 0)); u = i/m; a = 2*math.pi*(b/brins+tour*u); q = (r0+(r1-r0)*u); Q.append(tuple(I[i]+F@V(math.cos(a), math.sin(a), 0)*q*k*.8))
            s.boudin(f'{n}{"xyz"[b]}', bone, Q, [r0*k, (r0+r1)/2*k, r1*k], mat, pas, 2, up=(0, 0, 1), den=den, **p)
    def rameau(s, n, bone, c, d, L_, nb, t=4., graine=1):
        """un brin et ses feuilles"""
        r = RS(graine); c, d = V(*c), norm(d); s.boudin(n, bone, [tuple(c), tuple(c+d*L_*.5+V(0, .4, 0)), tuple(c+d*L_)], [.5, .4, .2], 'f_boisc', 2.4, 2, up=(0, 0, 1), den=4)
        for i in range(nb): e = norm(d+r.uniform(-1, 1, 3)*.9); s.feuille(f'{n}_f{i}', bone, c+d*L_*(.3+.7*i/max(1, nb-1)), e, V(0, 1, .3)+r.uniform(-.4, .4, 3), t*r.uniform(.8, 1.3), t*.62, t=r.uniform(-.6, .6))
def racine():
    """les pieces des racines et de la liane : un troncon (16 vers -Z), la griffe du bout, la gaine du poignet ; un troncon de liane et son crochet"""
    M = B_(); B = M.bone; B('troncon', None, (0, 0, 0)); M.torsade('troncon', 'troncon', [(0, 0, .6), (0, 0, -8), (0, 0, -16.6)], 2.4, 2.4, 3, 1., .74); [M.boudin(f'epine_{i}', 'troncon', [tuple(rz(97*i)@V(0, 1.6, -2.6-3.4*i)), tuple(rz(97*i)@V(0, 4.4, -3.6-3.4*i))], [.75, .1], 'f_boisc', 1.6, 2, den=4) for i in range(4)]; [M.feuille(f'feuille_{i}', 'troncon', rz(130*i+40)@V(0, 1.8, -3-4.4*i), rz(130*i+40)@V(.3, 1, -.7), rz(130*i+40)@V(0, .4, 1), 4.4, 3., t=.4*(i%2)) for i in range(3)]
    M.filet('seve', 'troncon', [(3.4*math.sin(a), 3.4*math.cos(a), -16*u) for u in np.linspace(0, 1, 7) for a in [2*math.pi*u]], [2.2]*4, lambda m: V(m[0], m[1], .001), 'f_filet', 2.8, 3, croix=False)
    B('griffe', None, (0, 0, 0)); [M.boudin(f'ongle_{i}', 'griffe', [tuple(rz(90*i+45)@V(0, 1.4, 1)), tuple(rz(90*i+45)@V(0, 5.4, -4)), tuple(rz(90*i+45)@V(0, 5.2, -9)), tuple(rz(90*i+45)@V(0, 1.6, -13.4))], [2., 1.7, 1.1, .2], 'f_bois', 2.4, 2, den=4, t=.3) for i in range(4)]; M.rond('coeur', 'griffe', (0, 0, -2), 5, rz(45), 'f_bois', .26, 1); M.etincelle('griffe_l', 'griffe', (0, 0, -6), 20, 'f_lueur', 2, 6)
    B('gaine', None, (0, 0, 0)); M.torsade('gaine', 'gaine', [(0, 0, 7), (0, 0, 0), (0, 0, -7)], 3.6, 2.6, 3, 1.1, .56); [M.feuille(f'gaine_f{i}', 'gaine', rz(60*i)@V(0, 3, 2-(i%3)*3), rz(60*i)@V(.2, 1, .5), rz(60*i)@V(0, .3, 1), 5.6, 3.6, t=.5*(i%2)) for i in range(6)]
    B('liane', None, (0, 0, 0)); M.torsade('liane', 'liane', [(0, 0, .5), (0, 0, -8), (0, 0, -16.5)], 1.3, 1.3, 2, 1., .80, 'f_mousse', den=4, b=.5); [M.feuille(f'liane_f{i}', 'liane', rz(115*i)@V(0, 1., -2-3.6*i), rz(115*i)@V(.2, 1, -.6), rz(115*i)@V(0, .4, 1), 5.6, 3.8, t=.5*(i%2)) for i in range(4)]; M.rond('liane_b', 'liane', (0, 1.6, -10), 2., fromE((30, 20, 40)), 'f_fleur', .28, 1, t=.4)
    B('crochet', None, (0, 0, 0)); [M.boudin(f'crochet_{i}', 'crochet', [tuple(rz(120*i)@V(0, .8, 1)), tuple(rz(120*i)@V(0, 5, -2.4)), tuple(rz(120*i)@V(0, 6, -6.4)), tuple(rz(120*i)@V(0, 3, -9))], [1.2, 1.1, .8, .15], 'f_mousse', 2.2, 2, den=4, b=.5) for i in range(3)]; [M.feuille(f'crochet_f{i}', 'crochet', rz(72*i)@V(0, 1.4, 0), rz(72*i)@V(0, 1, .4), rz(72*i)@V(0, .4, -1), 7, 4.6, t=.4) for i in range(5)]; M.etincelle('crochet_l', 'crochet', (0, 0, -3), 18, 'f_lueur', 2, 6); return M
def cage():
    """l'entrave (pour un etre de 16 x 32) : huit racines qui s'enroulent et se referment, des epines, des feuilles, un sol qui se souleve, des bourgeons qui luisent"""
    M = B_(); B = M.bone; r = RS(7)
    for i in range(8):
        a = 45*i; l = 1 if i%2 else -1; h_ = 31+3*(i%3); o = f'racine_{i+1}'; B(o, None, pol(a, 0, 15)); M.torsade(o, o, [tuple(pol(a, -2, 16.5)), tuple(pol(a+16*l, h_*.30, 13.6)), tuple(pol(a+44*l, h_*.62, 11.6)), tuple(pol(a+70*l, h_*.92, 7)), tuple(pol(a+88*l, h_+1, 2.4))], 2.9, .8, 2, 1.1, .74, pas=3.4)
        for j in range(3): u = .2+.26*j; c = pol(a+(16+90*u)*l*.7, h_*(.1+u), 14.6-6*u); M.boudin(f'{o}_e{j}', o, [tuple(c), tuple(c+pol(a+70*u*l, 1.4, 4))], [.8, .1], 'f_boisc', 1.8, 2, den=4)
        for j in range(3): u = .14+.28*j; c = pol(a+(10+88*u)*l*.75, h_*(.1+u), 14-5*u); M.feuille(f'{o}_f{j}', o, c, pol(a+70*u*l+20, .5, 1), V(0, 1, .2), 6, 4, t=r.uniform(-.6, .6))
        M.boudin(f'pied_{i}', o, [tuple(pol(a, .6, 15)), tuple(pol(a-12*l, 1.2, 21)), tuple(pol(a-20*l, .2, 27))], [2.6, 1.7, .4], 'f_bois', 3., 2, den=3, t=-.2)
    B('sol', None, (0, 0, 0)); M.box('sol', 'sol', (62, 62, 0), (0, .5, 0), rx(90), 'f_sceau', 'n', 3, motif='foret'); M.box('sol_l', 'sol', (56, 56, 0), (0, .2, 0), rx(90), 'f_lueur', 'n', 1, dur=1.4, t=-1.); [M.rond(f'motte_{i}', 'sol', pol(30*i, .6, 17+1.4*(i%2)), (5+1.4*(i%3), 3, 4.6), ry(-30*i+12), 'f_mousse', .28, 1, t=-.4+.4*(i%2)) for i in range(12)]
    for i in range(6): a = 60*i+20; o = f'bourgeon_{i+1}'; c = pol(a, 8+4.4*(i%4), 14.4-1.4*(i%4)); B(o, None, c); M.rond(o, o, c, 2.4, fromE((20*i, 30, 40)), 'f_seve', .28, 1, t=.4); M.etincelle(o+'_l', o, c, 11, 'f_lueur', 2, 4)
    return M
def esprit():
    """l'esprit de l'arbre geant (le tronc du jeu fait 25,6 de cote, son pied a l'origine) : un masque de bois, ses yeux de seve, deux bras-branches, des pieds de racines, des lucioles"""
    M = B_(); B = M.bone; r = RS(11); Z = -17.; B('masque', None, (0, 0, 0)); q = lambda n, x, y, z, T2, E_=(0, 0, 0), mat='f_bois', **o: M.rond(n, 'masque', (x, y, Z+z), T2, fromE(E_), mat, .2, 1, den=2, **o)
    q('front', 0, 60, 1, (24, 9, 6), t=.2); q('front_b', 0, 66, 2.4, (17, 6, 5)); [q(f'arcade_{l}', 6.6*l, 56, -2.6, (11.4, 3.6, 5), (0, 0, 16*l), 'f_boisc') for l in (1, -1)]; [q(f'joue_{l}', 9.6*l, 44, .4, (6.4, 14, 6), (0, 0, 7*l), t=.1) for l in (1, -1)]; M.boudin('nez', 'masque', [(0, 56, Z-2), (.6, 50, Z-6), (1.4, 45, Z-10.4), (.4, 42.6, Z-13)], [2.4, 2.5, 2., .5], 'f_boisc', 2.6, 2, up=(0, 0, 1), den=3); q('menton', 0, 34.6, .6, (15, 6, 6)); q('levre', 0, 39.4, -.4, (15, 2.6, 5.4), t=.5)
    [M.box(f'orbite_{l}', 'masque', (7, 6.4, 2), (6.2*l, 51.6, Z+.2), rz(-10*l), 'f_noir', 'nsewud', 3) for l in (1, -1)]; M.box('bouche', 'masque', (13, 4.6, 2), (0, 36.9, Z+.4), I3, 'f_noir', 'nsewud', 3); [M.box(f'dent_{i}', 'masque', (1.5, 2.4, 1.2), (-4.8+3.2*i, 38 if i%2 else 35.6, Z-1.2), rz(8*(-1)**i), 'f_yeux', 'nsewud', 4, t=-1.2) for i in range(4)]
    for c_, l in (('d', 1), ('g', -1)): o = f'oeil_{c_}'; B(o, 'masque', (6.2*l, 51.6, Z-1)); M.rond(o, o, (6.2*l, 51.6, Z-1.), (4.2, 3.4, 1.8), rz(-12*l), 'f_yeux', .3, 1, t=.5); M.box(o+'_l', o, (22, 22, 0), (6.2*l, 51.6, Z-2.6), I3, 'f_lueur', 'n', 2, dur=1.6)
    [M.boudin(f'barbe_{i}', 'masque', [(x, 32.6, Z+1), (x*1.1, 29-2*(i%2), Z-1.4), (x*.9, 24.6-1.6*(i%3), Z+.4)], [1.8, 1.4, .3], 'f_mousse', 3., 2, up=(0, 0, 1), den=3, b=.46+.05*(i%3)) for i, x in enumerate((-6, -3, 0, 3, 6))]; [M.feuille(f'sourcil_{i}_{l}', 'masque', ((4+3*i)*l, 58.4+i*.8, Z-3.6), (l*.6, .9, -.2), (0, .3, -1), 7, 4.4, t=.4*(i%2)) for i in range(3) for l in (1, -1)]
    for c_, l in (('droit', 1), ('gauche', -1)):                       # les bras : deux grosses branches, des doigts de rameaux, des touffes
        o = f'bras_{c_}'; b2 = f'avant_{c_}'; B(o, None, (13*l, 58, 0)); B(b2, o, (33*l, 50, -6)); M.torsade(o, o, [(12*l, 58, 0), (22*l, 57, -1), (33*l, 50, -6)], 5.4, 4.2, 3, .8, .64, den=2); M.torsade(b2, b2, [(33*l, 50, -6), (39*l, 39, -13), (40*l, 29, -21)], 4.4, 3., 3, .8, .66, den=2)
        for k in range(4): e = (k-1.5)*3.; M.boudin(f'{b2}_d{k}', b2, [((40*l+e), 29, -21), (40*l+e*2.1, 23, -26), (40*l+e*2.2, 16.6, -26.4-(k%2)*2)], [2., 1.4, .25], 'f_bois', 2.8, 2, up=(0, 0, 1), den=3)
        [M.rameau(f'{o}_r{k}', o if k < 2 else b2, c, d, 9, 5, 6.4, 5*k+(l > 0)) for k, (c, d) in enumerate((((18*l, 60, -1), (.3*l, 1, .1)), ((27*l, 57, -4), (.8*l, .8, -.2)), ((36*l, 46, -9), (l, .5, .1)), ((39*l, 36, -16), (l, .2, -.5))))]
    BAS = {n for n in M.bones if n.startswith(('masque', 'oeil', 'bras', 'avant'))}      # tout ce qui precede descend sous la couronne du chene
    for b in M.boxes:
        if b.bone in BAS: b.c = b.c-V(0, 20, 0)
    for n in BAS: M.bones[n]['W'] = np.asarray(M.bones[n]['W'], float)-V(0, 20, 0)
    for i in range(8): a = 45*i+12; o = 'pieds'; i == 0 and B('pieds', None, (0, 0, 0)); M.torsade(f'pied_{i}', 'pieds', [tuple(pol(a, 9, 15)), tuple(pol(a+6, 4.6, 24)), tuple(pol(a-7, 2.2, 34+3*(i%3))), tuple(pol(a+8, -.6, 45+4*(i%3)))], 5., 1.4, 2, .9, .72, den=2)
    [M.rond(f'mousse_{i}', 'pieds', pol(40*i, 1.6, 21+4*(i%3)), (9+2*(i%3), 4, 8), ry(25*i), 'f_mousse', .28, 1, den=2, t=.3*(i%2)) for i in range(9)]; B('sol', None, (0, 0, 0)); M.box('sol', 'sol', (124, 124, 0), (0, .5, 0), rx(90), 'f_sceau', 'n', 1.5, motif='foret')
    for i in range(12): a = 137.5*i; o = f'luciole_{i+1}'; c = pol(a, 14+7.4*(i%8), 32+7*(i%3)); B(o, None, c); M.box(o, o, (1.7, 1.7, 1.7), c, fromE((30, 20*i, 0)), 'f_seve', 'nsewud', 4, t=.8); M.etincelle(o+'_l', o, c, 13, 'f_lueur', 1, 0)
    return M
def eclat_feuilles():
    """un arbre qui frappe (rayon 40) : l'eclair de seve, le sceau, des feuilles et des echardes qui partent ; et le sillage de vent d'un chene en vol (vers +Z)"""
    M = B_(); B = M.bone; r = RS(5); B('eclair', None, (0, 0, 0)); M.etincelle('eclair', 'eclair', (0, 0, 0), 84, 'f_lueur', 1, 10); B('sceau', None, (0, 0, 0)); M.box('sceau', 'sceau', (84, 84, 0), (0, 0, 0), I3, 'f_sceau', 'n', 2, motif='foret'); B('jets', None, (0, 0, 0)); M.etoile('jet', 'jets', 12, 6, 34, 11, 'f_plan', 7)
    for i in range(26): y = 1-2*(i+.5)/26; a = 137.5*i; q_ = math.sqrt(1-y*y); d = pol(a, 0, q_)+V(0, y, 0); o = f'feuille_{i+1}'; B(o, None, d*8); M.feuille(o, o, d*6, norm(d+r.uniform(-.6, .6, 3)), np.cross(d, (.3, 1, .2))+V(0, .3, 0), r.uniform(7, 12), r.uniform(5, 7.4), t=r.uniform(-.8, .8))
    for i in range(10): d = norm(r.normal(size=3)); o = f'echarde_{i+1}'; B(o, None, d*6); M.box(o, o, (1.6, 1.4, r.uniform(7, 14)), d*8, frame_zy(d, (.1, 1, .2)), 'f_boisc', 'nsewud', 3)
    B('sillage', None, (0, 0, 0)); [M.filet(f'sillage_{h}', 'sillage', [((26+5*u)*math.sin(a), (26+5*u)*math.cos(a), -20+88*u) for u in np.linspace(0, 1, 13) for a in [math.radians(120*h+300*u)]], [.4, 9, 12, 10, 6, .4], lambda m: V(m[0], m[1], .001), 'f_vent' if h else 'f_filet', 7., 2, croix=False) for h in range(3)]
    for i in range(12): a = 30*i; c = V(27*math.sin(math.radians(a)), 27*math.cos(math.radians(a)), -10+6*i); o = f'suit_{i+1}'; B(o, None, c); M.feuille(o, o, c, V(math.cos(math.radians(a)), -math.sin(math.radians(a)), .8), V(math.sin(math.radians(a)), math.cos(math.radians(a)), .2), 8+(i%3)*2, 6, t=.5*(i%3)-.4)
    return M
def tempete():
    """la tempete de feuilles (rayon 56) : trois couronnes de feuilles coupantes, des rubans de vent, un sol qui tourne"""
    M = B_(); B = M.bone; r = RS(9)
    for j, (R, y, nb, t) in enumerate(((20, 24, 9, 9), (36, 13, 13, 11), (52, 20, 16, 12.5))):
        o = f'couronne_{j+1}'; B(o, None, (0, y, 0))
        for i in range(nb): a = 360/nb*i+9*j; dy = 6*math.sin(2.4*i); c = pol(a, y+dy, R+3*math.cos(3.1*i)); M.feuille(f'{o}_{i}', o, c, pol(a-90, .3*math.sin(1.7*i), 1), pol(a, .8, .5), t*r.uniform(.8, 1.2), t*.62, t=r.uniform(-.8, .8))
        [M.cercle(f'{o}_v{k}', o, R*(1.02+.02*k), y-3+3*k, [.3, 5, 7.4, 6, .3], 'f_vent' if k%2 else 'f_filet', 120*k+40*j, 120*k+40*j+100, 6., 'cote') for k in range(3)]
    B('sol', None, (0, 0, 0)); M.box('sol', 'sol', (112, 112, 0), (0, .6, 0), rx(90), 'f_sceau', 'n', 2, motif='foret'); return M
def gland():
    """la graine : un gland aile qui vole vers -Z ; puis le sceau de germination sous la cible, ses pousses, ses volutes de seve"""
    M = B_(); B = M.bone; B('gland', None, (0, 0, 0)); M.rond('corps', 'gland', (0, 0, -1.4), (6.2, 6.2, 8), rz(45), 'f_boisc', .28, 2, t=.6); M.box('pointe', 'gland', (1.6, 1.6, 3), (0, 0, -6.4), rz(45), 'f_boisc', 'nsewud', 4, t=1.); M.rond('chapeau', 'gland', (0, 0, 3.4), (7.4, 7.4, 3.8), rz(22), 'f_bois', .26, 2, t=-.2); M.box('tige', 'gland', (1., 1., 3), (0, 0, 6.4), I3, 'f_bois', 'nsewud', 4); [M.box(f'veine_{i}', 'gland', (.7, .7, 6.4), rz(90*i)@V(0, 3.2, -1.6), rz(90*i), 'f_seve', 'nsewud', 5) for i in range(4)]
    for c_, l in (('right', 1), ('left', -1)): o = f'aile_{c_}'; B(o, 'gland', (1.6*l, 0, 4)); [M.feuille(f'{o}_{k}', o, (1.6*l, 0, 4), (l, .5-.45*k, .5+.25*k), (0, 1, -.2), 13-2.6*k, 6.4-.8*k, t=.6-.4*k) for k in range(3)]
    M.box('gland_l', 'gland', (30, 30, 0), (0, 0, 0), I3, 'f_lueur', 'n', 1, dur=1.6); [M.filet(f'queue_{l}', 'gland', [(2*l, 0, 7), (4*l, 2, 15), (1.4*l, -1, 24), (3*l, 1, 34)], [4, 4, 2.6, .3], (0, 1, .1), 'f_filet', 3., 3) for l in (1, -1)]
    B('sol', None, (0, 0, 0)); M.box('sol', 'sol', (56, 56, 0), (0, .6, 0), rx(90), 'f_sceau', 'n', 3, motif='foret'); M.box('sol_l', 'sol', (60, 60, 0), (0, .3, 0), rx(90), 'f_lueur', 'n', 1, dur=1.4, t=-.8)
    for i in range(8): a = 45*i; o = f'pousse_{i+1}'; B(o, None, pol(a, 0, 19)); M.boudin(o, o, [tuple(pol(a, -.6, 19)), tuple(pol(a+5, 4, 18)), tuple(pol(a-4, 7.6, 16.4))], [1., .8, .4], 'f_mousse', 2.2, 2, up=(0, 0, 1), den=4, b=.62); [M.feuille(f'{o}_{k}', o, pol(a-4, 7.4, 16.4), pol(a+(90 if k else -90), .6, 1), V(0, 1, 0), 5, 3.4, t=.8) for k in range(2)]
    for i in range(3): o = f'volute_{i+1}'; B(o, None, (0, 0, 0)); M.filet(o, o, [tuple(pol(120*i+230*u, 2+30*u, 13-3*u)) for u in np.linspace(0, 1, 9)], [.4, 3.4, 4.4, 3.4, .3], lambda m: V(m[0], .001, m[2]), 'f_filet', 4., 3, croix=False)
    return M
def bosquet():
    """le bosquet (rayon 64) : le sceau de feuillage, champignons, fleurs, touffes, colonnes de lumiere douce, pollen"""
    M = B_(); B = M.bone; r = RS(13); B('sol', None, (0, 0, 0)); M.box('sol', 'sol', (128, 128, 0), (0, .5, 0), rx(90), 'f_sceau', 'n', 2.5, motif='foret'); M.box('sol_l', 'sol', (140, 140, 0), (0, .2, 0), rx(90), 'f_lueur', 'n', .5, dur=1.2, t=-1.2)
    for i in range(10): a = 36*i+18; q_ = 60-6*(i%3); k = .8+.5*(i%3); o = f'plante_{i+1}'; c = pol(a, 0, q_); B(o, None, c); M.boudin(o+'_p', o, [tuple(c-V(0, 1, 0)), tuple(c+V(.6, 4*k, 0)), tuple(c+V(0, 8*k, .4))], [1.7*k, 1.3*k, 1.2*k], 'f_pied', 2.4, 2, up=(0, 0, 1), den=4); M.rond(o+'_c', o, c+V(0, 9.2*k, .4), V(9.4, 4., 9.4)*k, ry(a), 'f_chapeau', .30, 2, den=3, b=.44); M.rond(o+'_d', o, c+V(0, 11*k, .4), V(6, 2.4, 6)*k, ry(a+30), 'f_chapeau', .30, 1, den=3, b=.48); [M.box(f'{o}_t{j}', o, V(1.7, .6, 1.7)*k, c+V(0, 11*k+.6, .4)+pol(120*j+a, 0, 3.2*k), ry(20*j), 'f_pied', 'nsewud', 4, t=1.) for j in range(3)]
    for i in range(16): a = 22.5*i; q_ = 49+9*(i%2); o = f'fleur_{i+1}'; c = pol(a+r.uniform(-4, 4), 0, q_); h_ = r.uniform(5, 9); B(o, None, c); M.boudin(o+'_t', o, [tuple(c-V(0, 1, 0)), tuple(c+V(.4, h_, 0))], [.6, .4], 'f_mousse', 2.6, 2, up=(0, 0, 1), den=4, b=.6); e = c+V(.4, h_, 0); [M.box(f'{o}_p{j}', o, (2.7, .7, 2.), e+ry(72*j)@V(1.9, .3, 0), ry(72*j)@rz(20), 'f_fleur', 'nsewud', 4, t=.5*(i%3)) for j in range(5)]; M.box(o+'_c', o, (1.6, 1.2, 1.6), e+V(0, .6, 0), ry(45), 'f_seve', 'nsewud', 4, t=.4); [M.feuille(f'{o}_f{j}', o, c+V(0, 1, 0), pol(180*j+a, .7, 1), V(0, 1, 0), 5, 3, t=.2) for j in range(2)]
    for i in range(18): a = 20*i+7; c = pol(a, 0, 40+20*r.uniform()); [M.feuille(f'herbe_{i}_{j}', 'sol', c+pol(120*j, 0, .8), pol(120*j+a, 2.2, 1), pol(120*j+a+180, .3, 1), r.uniform(5, 9), 2.4, t=r.uniform(-.4, .8), pli=16) for j in range(3)]
    for i in range(8): a = 45*i; q_ = 30+14*(i%3); o = f'lumiere_{i+1}'; B(o, None, pol(a, 0, q_)); [M.box(f'{o}_{j}', o, (8, 46, 0), pol(a, 23, q_), ry(90*j+a), 'f_rayonl', 'n', 1, v0=0., v1=1.) for j in range(2)]
    for i in range(20): a = 137.5*i; q_ = 58*math.sqrt((i+.5)/20); o = f'pollen_{i+1}'; c = pol(a, 3, q_); B(o, None, c); (M.box(o, o, (1.3, 1.3, 1.3), c, fromE((30, 20*i, 0)), 'f_seve', 'nsewud', 4, t=.8), M.etincelle(o+'_l', o, c, 9, 'f_lueur' if i%3 else 'f_lueurp', 2, 0))
    return M
def sceau_ciel():
    """le sceau du ciel (rayon 64) d'ou tombe l'arbre, la cible au sol, et le vent de la chute autour du tronc"""
    M = B_(); B = M.bone; B('ciel', None, (0, 0, 0)); M.box('ciel', 'ciel', (128, 128, 0), (0, 0, 0), rx(90), 'f_sceau', 'n', 2, motif='foret'); B('ciel_b', None, (0, 0, 0)); M.box('ciel_b', 'ciel_b', (156, 156, 0), (0, 2.4, 0), rx(90), 'f_cercle', 'n', 1); M.box('ciel_l', 'ciel_b', (190, 190, 0), (0, 4, 0), rx(90), 'f_lueur', 'n', .5, rayons=16, dur=1.3)
    for i in range(12): a = 30*i; o = f'rayon_{i+1}'; B(o, None, (0, 0, 0)); M.box(o, o, (9, 120, 0), pol(a, -60, 56), ry(-a), 'f_rayonl', 'n', .5, v0=.1, v1=1.)
    B('cible', None, (0, 0, 0)); M.box('cible', 'cible', (96, 96, 0), (0, .6, 0), rx(90), 'f_sceau', 'n', 2, motif='foret'); M.box('cible_l', 'cible', (96, 96, 0), (0, .3, 0), rx(90), 'f_lueur', 'n', 1, dur=1.2)
    for i in range(10): a = 36*i; o = f'chute_{i+1}'; M.langue(o, None, [tuple(pol(a, -8, 30)), tuple(pol(a+4, 22, 40)), tuple(pol(a-3, 60, 38)), tuple(pol(a+5, 112, 28))], [14, 18, 12, .5], pol(a, 0, 1), 'f_plan', croix=.4, den=1, ep=1.)
    for i in range(14): a = 137.5*i; o = f'feuille_{i+1}'; c = pol(a, 4, 34+9*(i%3)); B(o, None, c); M.feuille(o, o, c, pol(a+60, .6, 1), V(0, 1, .2), 12, 8, t=.5*(i%3)-.4, den=2)
    return M
def bouge_r(t): g = G(t); L_ = .8; g.tourne('griffe', 0, 0, 20*S_(t, L_, 1)); k = 1+.14*S_(t, L_, 2); g.taille('griffe', k, k, 1); g.tourne('crochet', 0, 0, 90*t/L_*0); g.tourne('troncon', 0, 0, 0); return g.fin()
def pousse_c(t):
    """les racines jaillissent et se referment (.45 s)"""
    g = G(t); [(g.taille(f'racine_{i+1}', max(.05, snap((t-.02*i)/.26)), max(.02, snap((t-.02*i)/.34)), max(.05, snap((t-.02*i)/.26))), g.tourne(f'racine_{i+1}', 0, (26 if i%2 else -26)*(1-snap((t-.02*i)/.36)), 0)) for i in range(8)]; k = max(.02, snap(t/.2)); g.taille('sol', k, 1, k); [g.taille(f'bourgeon_{i+1}', max(.02, snap((t-.26-.02*i)/.12))) for i in range(6)]; return g.fin()
def serre_c(t):
    g = G(t); L_ = 2.; k = 1-.035*(.5+.5*S_(t, L_, 2)); [(g.taille(f'racine_{i+1}', k, 1, k), g.tourne(f'racine_{i+1}', 0, 3*S_(t, L_, 1, .8*i), 0)) for i in range(8)]; g.tourne('sol', 0, 45*t/L_, 0); [g.taille(f'bourgeon_{i+1}', .8+.3*S_(t, L_, 2, 1.3*i)) for i in range(6)]; return g.fin()
def vit(t):
    g = G(t); L_ = 3.; g.tourne('masque', 0, 2*S_(t, L_, 1), 0); cl = 1 if not 1.5 < t < 1.68 else .15; [g.taille(f'oeil_{c}', 1, cl, 1) for c in 'dg']; g.tourne('sol', 0, 45*t/L_, 0)
    for c, l in (('droit', 1), ('gauche', -1)): g.tourne('bras_'+c, 5*S_(t, L_, 1, l), 0, 5*l*S_(t, L_, 1, .6)); g.tourne('avant_'+c, 9*S_(t, L_, 1, l-1), 0, 4*l*S_(t, L_, 1, -.4))
    for i in range(12): g.bouge(f'luciole_{i+1}', 4*S_(t, L_, 1, i), 3*S_(t, L_, 2, 1.7*i), 4*S_(t, L_, 1, i+1.6)); g.taille(f'luciole_{i+1}', max(.1, .6+.6*S_(t, L_, 2, 2.1*i)))
    return g.fin()
def eclate_f(t):
    g = G(t); u = t/.8; g.taille('eclair', max(.02, 1.15*snap(t/.07)*(1-sm(.12, .44, t)))); k = max(.02, (.15+.95*snap(u*1.2))*(1-sm(.52, .78, t))); g.taille('sceau', k); g.tourne('sceau', 0, 0, 70*u); g.taille('jets', max(.02, (.3+.8*snap(t/.18))*(1-sm(.34, .62, t))))
    for i in range(26): y = 1-2*(i+.5)/26; q_ = math.sqrt(1-y*y); d = pol(137.5*i, 0, q_)+V(0, y, 0); g.bouge(f'feuille_{i+1}', *(d*42*snap(u)+V(3*sin(9*u+i), -14*u*u, 3*cos(9*u+i)))); g.tourne(f'feuille_{i+1}', 300*u, 240*u, 160*u); g.taille(f'feuille_{i+1}', max(.02, snap(t/.06)*(1-sm(.5, .78, t))))
    R_ = np.random.RandomState(6)
    for i in range(10): v = norm(R_.normal(size=3)); g.bouge(f'echarde_{i+1}', *(v*46*snap(u)+V(0, -20*u*u, 0))); g.tourne(f'echarde_{i+1}', *(R_.uniform(-1, 1, 3)*400*u)); g.taille(f'echarde_{i+1}', max(.02, 1-sm(.4, .74, t)))
    return g.fin()
def file_f(t):
    g = G(t); L_ = .5; g.tourne('sillage', 0, 0, 360*t/L_)
    for i in range(12): v = (t/L_+.618*i)%1; a = math.radians(30*i); w = a+2*math.pi*v*.6; g.bouge(f'suit_{i+1}', 27*(sin(w)-sin(a)), 27*(cos(w)-cos(a)), 40*v-6*i*.6); g.tourne(f'suit_{i+1}', 360*v, 0, 200*v); g.taille(f'suit_{i+1}', max(.02, min(1, 5*v, 3.4*(1-v))))
    return g.fin()
def tourne_f(t): g = G(t); L_ = .8; [(g.tourne(f'couronne_{j+1}', 4*S_(t, L_, 1, j), -360*t/L_, 4*S_(t, L_, 1, j+1.6)), g.bouge(f'couronne_{j+1}', 0, 2.4*S_(t, L_, 1, 2*j), 0)) for j in range(3)]; g.tourne('sol', 0, -45*t/L_, 0); return g.fin()
def vole_g(t): g = G(t); L_ = .3; [g.tourne(f'aile_{c}', 0, 0, 34*l*S_(t, L_, 1)) for c, l in (('right', 1), ('left', -1))]; g.tourne('gland', 0, 0, 10*S_(t, L_, 1, 1)); return g.fin()
def germe(t):
    """le temps que le chene perce (3 s)"""
    g = G(t); k = max(.02, snap(t/.4)); g.taille('sol', k*(1+.03*sin(9*t)), 1, k*(1+.03*sin(9*t))); g.tourne('sol', 0, 120*t, 0); [g.taille(f'pousse_{i+1}', max(.02, snap((t-.12*i-.2)/.6))*(.4+.8*min(1, t/2.4))) for i in range(8)]
    for i in range(3): q = max(.02, min(1, t/.6)*(.6+.5*min(1, t/2.6))); g.tourne(f'volute_{i+1}', 0, -300*t-40*t*t, 0); g.taille(f'volute_{i+1}', q, max(.02, min(1.2, t/1.6)), q)
    return g.fin()
def pousse_b(t):
    g = G(t); k = max(.02, snap(t/.6)); g.taille('sol', k, 1, k); [g.taille(f'plante_{i+1}', max(.02, snap((t-.05*i-.1)/.35)*(1+.15*sin(12*t)*(1-min(1, t))))) for i in range(10)]; [g.taille(f'fleur_{i+1}', max(.02, snap((t-.03*i-.2)/.35))) for i in range(16)]; [g.taille(f'lumiere_{i+1}', max(.02, snap((t-.4)/.5))) for i in range(8)]; [g.taille(f'pollen_{i+1}', max(.02, snap((t-.4)/.4))) for i in range(20)]; return g.fin()
def respire(t):
    g = G(t); L_ = 3.; g.tourne('sol', 0, 0, 0); [g.tourne(f'fleur_{i+1}', 5*S_(t, L_, 1, i), 0, 5*S_(t, L_, 1, i+1.4)) for i in range(16)]; [g.taille(f'plante_{i+1}', 1+.03*S_(t, L_, 1, i), 1-.04*S_(t, L_, 1, i), 1+.03*S_(t, L_, 1, i)) for i in range(10)]; [g.taille(f'lumiere_{i+1}', .7+.4*S_(t, L_, 1, 1.8*i), 1, .7+.4*S_(t, L_, 1, 1.8*i)) for i in range(8)]
    for i in range(20): v = (t/L_+.618*i)%1; g.bouge(f'pollen_{i+1}', 4*S_(t, L_, 1, i), 32*v, 4*S_(t, L_, 1, i+1.6)); g.taille(f'pollen_{i+1}', max(.02, min(1, 6*v, 5*(1-v))))
    return g.fin()
def tourne_c(t):
    g = G(t); L_ = 3.; g.tourne('ciel', 0, 90*t/L_, 0); g.tourne('ciel_b', 0, -90*t/L_, 0); [(g.tourne(f'rayon_{i+1}', 0, 90*t/L_, 0), g.taille(f'rayon_{i+1}', 1, .8+.24*S_(t, L_, 3, 1.9*i), 1)) for i in range(12)]; k = 1+.05*S_(t, L_, 6); g.tourne('cible', 0, -180*t/L_, 0); g.taille('cible', k, 1, k); flamboie(g, [f'chute_{i+1}' for i in range(10)], t, L_, 3, 6, .16, 9)
    for i in range(14): v = (t/L_*5+.618*i)%1; g.bouge(f'feuille_{i+1}', 6*S_(t, L_, 5, i), 110*v, 6*S_(t, L_, 5, i+1)); g.tourne(f'feuille_{i+1}', 360*v, 360*v, 0); g.taille(f'feuille_{i+1}', max(.02, min(1, 6*v, 4*(1-v))))
    return g.fin()
MODELES = dict(forest_root=(racine, 512, anim(bouge=(.8, True, bouge_r, 12)), CLAIR), forest_cage=(cage, 1024, anim(pousse=(.45, False, pousse_c, 20), serre=(2., True, serre_c, 10)), CLAIR), forest_spirit=(esprit, 1024, anim(vit=(3., True, vit, 12)), CLAIR), forest_burst=(eclat_feuilles, 512, anim(eclate=(.8, False, eclate_f, 20), file=(.5, True, file_f, 16)), CLAIR), forest_leaves=(tempete, 1024, anim(tourne=(.8, True, tourne_f, 15)), CLAIR), forest_seed=(gland, 512, anim(vole=(.3, True, vole_g, 20), germe=(3., False, germe, 10)), CLAIR), forest_grove=(bosquet, 1024, anim(pousse=(1., False, pousse_b, 15), respire=(3., True, respire, 10)), CLAIR), forest_seal=(sceau_ciel, 1024, anim(tourne=(3., True, tourne_c, 12)), CLAIR))
