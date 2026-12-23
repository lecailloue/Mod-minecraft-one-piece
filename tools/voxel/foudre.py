"""Les attaques de foudre d'Ener : boule, tambours, decharge, impact, petit nuage, dragon, Raigo, grand orage.

L'eclair lui-meme change sans arret de forme : il est trace dans le jeu (VoltBits). 16 unites = 1 bloc multiplie par l'echelle du dessin.
"""
from matieres import *
from pieces import *
from gestes import *
UP = rx(-90)
def sphere(n):
    """n directions bien reparties"""
    return [np.array([math.sqrt(1-y*y)*math.cos(i*2.39996), y, math.sqrt(1-y*y)*math.sin(i*2.39996)]) for i, y in ((i, 1-2*(i+.5)/n) for i in range(n))]
def vers(v, a=0.):
    """repere dont Z regarde v"""
    return frame_zy(v, (0, 1, 0) if abs(norm(v)[1]) < .95 else (1, 0, 0))@rz(a)
class E(P):
    ECLAIR, ONDE, ETINCELLE = 'e_bolt', 'e_ring', 'j_spark'
    def pic(s, n, bone, c, R, w, h, mat='e_spk', coeur='e_beam', a=32):
        R = R@ry(a); t = math.degrees(math.atan2(w/2, h)); L = math.hypot(h, w/2); c = np.array(c, float)
        for i in range(4): Q = R@ry(90*i); s.box(f'{n}_f{i+1}', bone, (w, L, 0), c+Q@np.array([0, h/2, -w/4]), Q@rx(t), mat, 'n', 5)
        s.box(f'{n}_c', bone, (w*.55, h*.55, w*.55), c+R@np.array([0, h*.16, 0]), R, coeur, 'nsewu', 4, **(dict(lv=6.4) if coeur[1:2] == '_' and coeur != 'or_' else {}))
    def bosse(s, n, bone, c, t, graine, dk=0., veine=0., den=4):
        """une bosse de nuage : quatre boites tournees, arrondies a l'oeil"""
        r = RS(graine); a = r.uniform(0, 60); c = np.array(c, float)
        for i in range(3): s.box(f'{n}_{i+1}', bone, (t*r.uniform(.95, 1.05), t*(.56+.05*i), t*.60), c+[0, .02*i, 0], ry(a+60*i), 'nuage', 'nsewud', den, dk=dk, veine=veine)
        s.box(f'{n}_4', bone, (t*.74, t*.80, t*.74), c+[0, t*.03, 0], ry(a+22), 'nuage', 'nsewud', den, dk=dk-.2, veine=veine)
    def tambour(s, n, bone, c, F, q, e=None):
        """tambour d'or a trois virgules, une peau de chaque cote (axe Z de F)"""
        e = e or q*.8; c = np.array(c, float); s.bague(n+'_caisse', bone, c, F, 8, q*1.02, q*.30, e, 'or_s'); s.galette(n+'_peau', bone, c, F, 8, q*.80, e*.86, 'peau', lt=.6)
        for i, d in enumerate((1, -1)):
            G_ = F if d > 0 else F@ry(180); z = e/2; s.bague(f'{n}_jante{i+1}', bone, c+G_@np.array([0, 0, z]), G_, 8, q*1.12, q*.26, q*.20, 'or_', a0=0, lt=.35)
            for k in range(3): Q = G_@rz(120*k+20); s.box(f'{n}_virgule{i+1}_{k+1}a', bone, (q*.30, q*.30, .3), c+Q@np.array([0, q*.36, z*.9]), Q@rz(20), 'e_vio', 'nsewu', 4, lv=3.4); s.box(f'{n}_virgule{i+1}_{k+1}b', bone, (q*.34, q*.14, .3), c+Q@np.array([q*.24, q*.46, z*.9]), Q@rz(-34), 'e_vio', 'nsewu', 4, lv=3.4)
        for k in range(8): Q = F@rz(45*k+22.5); s.box(f'{n}_clou{k+1}', bone, (q*.16, q*.14, q*.16), c+Q@np.array([0, q*1.12, 0]), Q, 'or_', 'nsewu', 4, lt=1.2)
    def branche(s, n, bone, D, r0, r1, l0, graine, noeuds=7, ram=2, mat='e_bolt', jag_=.16):
        """bras de foudre en zigzag : coeur blanc, ailettes bleues, petites branches"""
        r = RS(graine); D = norm(D); X = norm(np.cross(D, [.13, 1, .2])); Y = np.cross(D, X); L = r1-r0; Z = [D*(r0+L*k/noeuds)+(X*r.uniform(-1, 1)+Y*r.uniform(-1, 1)*.7)*L*jag_*(0 < k < noeuds) for k in range(noeuds+1)]
        for k, (a, b) in enumerate(zip(Z, Z[1:])):
            w = l0*(1-.78*k/noeuds); s.bar(f'{n}_c{k+1}', bone, a, b, w*.5, w*.5, 'e_beam', up=(.13, 1, .2), ext=w*.45, lv=7.8, edge=0); s.bar(f'{n}_a{k+1}', bone, a, b, w, w*.26, mat, up=(.13, 1, .2), ext=w*.3, lv=5.6); s.bar(f'{n}_b{k+1}', bone, a, b, w*.26, w, mat, up=(.13, 1, .2), ext=w*.3, lv=4.8)
            if ram and k in (2, 4) and k < noeuds-1:
                e = b+(X*r.uniform(-1, 1)+Y*r.uniform(-1, 1)+D*.8)*L*.16; m = (b+e)/2+X*L*.03; s.bar(f'{n}_r{k+1}', bone, b, m, w*.36, w*.36, mat, up=(.1, 1, .3), ext=.3, lv=6.6); s.bar(f'{n}_s{k+1}', bone, m, e, w*.22, w*.22, mat, up=(.1, 1, .3), ext=.2, lv=7.2)
        return Z
# ===================================================================== Raikyu : la boule (echelle 1)
def boule():
    M = E(); B = M.bone; B('boule', None, (0, 0, 0)); [B(n, 'boule', (0, 0, 0)) for n in ('coeur', 'coque_1', 'coque_2', 'anneau_1', 'anneau_2', 'pointes_1', 'pointes_2')]
    for i, e in enumerate(((0, 0, 0), (45, 30, 10), (20, 60, 45))): M.box(f'coeur_{i+1}', 'coeur', (5.4, 5.4, 5.4), (0, 0, 0), fromE(e), 'e_beam', 'nsewud', 4, lv=7.8, edge=.2)
    for i, v in enumerate(sphere(18)): M.box(f'ecaille{i+1}', f'coque_{1+i%2}', (3.3, 3.3, 1.3), v*4.9, vers(v, 40*i), 'e_plate', 'nsewud', 4, lt=.4); M.box(f'ecaille_b{i+1}', f'coque_{1+i%2}', (1.5, 1.5, 1.), v*5.6, vers(v, 40*i+45), 'e_vio', 'nsewud', 4, lv=6.6)
    M.bague('cercle_a', 'anneau_1', (0, 0, 0), rx(70), 14, 8.2, .7, .8, 'e_ring', lv=6.4); M.bague('cercle_b', 'anneau_2', (0, 0, 0), rx(20)@ry(35), 14, 9.2, .6, .7, 'j_ring', lv=6.)
    for i, v in enumerate(sphere(10)): M.branche(f'pointe{i+1}', f'pointes_{1+i%2}', v, 4.6, 11.5+(i%3), 1.3, 20+i, 3, 0)
    return M
# ===================================================================== les tambours du dos (echelle 1, origine : les pieds ; derriere lui)
NT, RT, CT = 6, 18., np.array([0, 23., 12.])
def tambours():
    M = E(); B = M.bone; B('cercle', None, CT); I3 = np.eye(3); M.bague('arceau', 'cercle', CT, I3, 18, RT+1, 1.8, 2., 'or_s', dz=.06); M.bague('arceau_fil', 'cercle', CT, I3, 18, RT+.5, .7, 2.5, 'or_', a0=10, lt=.8); M.bague('moyeu', 'cercle', CT, I3, 8, 5, 1.6, 2., 'or_', lt=.3); M.bague('moyeu_feu', 'cercle', CT, I3, 8, 3.4, .8, 1.4, 'e_vio', lv=6)
    for k in range(NT):
        a = 60*k+30; o = CT+rz(a)@np.array([0, RT, 0]); n = f'tambour_{k+1}'; B(n, 'cercle', o); M.tambour(n, n, o, rz(a), 6., 4.8); Q = rz(a+30); M.pic(f'pointe{k+1}', 'cercle', CT+Q@np.array([0, RT+.6, 0]), Q, 3.4, 6., 'o_spk', 'or_'); M.box(f'rayon{k+1}', 'cercle', (1.2, RT-11, 1.2), CT+rz(a)@np.array([0, 8.4, 0]), rz(a), 'or_s', 'nsewud', 4, lt=.3)
        v = rz(a); M.eclair(f'arc_{k+1}', 'cercle', [CT+v@np.array(q) for q in ((0, 3, 0), (1.6, 5.4, .8), (-1.2, 7.8, -.6), (1.2, 10, .6), (0, 12.4, 0))], .7)
    return M
# ===================================================================== Hoden (echelle 2) : la foudre jaillit du corps
def decharge():
    M = E(); B = M.bone; O_ = (0, 8, 0); B('nova', None, O_); r = RS(3)
    for k in range(14):
        n = f'bras_{k+1}'; B(n, 'nova', O_); a = 360/9*k+r.uniform(-9, 9) if k < 9 else 72*k+20; el = r.uniform(-9, 14) if k < 9 else r.uniform(38, 62); v = np.array([math.sin(math.radians(a))*math.cos(math.radians(el)), math.sin(math.radians(el)), math.cos(math.radians(a))*math.cos(math.radians(el))]); i0 = len(M.boxes); M.branche(n, n, v, 2, 39 if k < 9 else 31, 3.6 if k < 9 else 2.8, 50+k, 8)
        for b in M.boxes[i0:]: b.c = b.c+np.array(O_, float)
    for i, v in enumerate(q for q in sphere(46) if q[1] > -.12):
        n = f'dome_{1+i%3}'; n in M.bones or B(n, 'nova', O_); F = vers(v, 13*i); M.galette(f'ecu{i+1}', n, np.array(O_)+v*33, F, 6, 3.7, .9, 'e_plate', lt=.3); M.bague(f'ecu_bord{i+1}', n, np.array(O_)+v*33, F, 6, 4.5, .7, 1.2, 'e_ring', lv=6.8)
    M.etoile('eclat', 'nova', O_, 7, 26, 1., (.8, 2.6), (1, .8, 1), .24, 4); B('coeur', 'nova', O_)
    for i, e in enumerate(((0, 0, 0), (45, 30, 10), (20, 60, 45))): M.box(f'coeur_{i+1}', 'coeur', (7, 7, 7), O_, fromE(e), 'e_beam', 'nsewud', 4, lv=8, edge=0)
    for k in range(2): M.onde(f'onde_{k+1}', 'nova', (0, .5, 0), UP)
    B('fissures', 'nova', (0, .4, 0))
    for k in range(9): a = 40*k+12; Z = [(q*math.sin(math.radians(a+d)), .35, q*math.cos(math.radians(a+d))) for q, d in ((3, 0), (9, 7), (15, -5), (22, 6), (29, -2), (35, 3))]; [M.bar(f'fissure{k+1}_{j+1}', 'fissures', p, q, 1.5-.22*j, .5, 'e_vio', ext=.6, lv=6.8-.4*j) for j, (p, q) in enumerate(zip(Z, Z[1:]))]
    return M
# ===================================================================== l'impact d'un grand eclair (echelle 2)
def impact():
    M = E(); B = M.bone; B('impact', None, (0, 0, 0)); B('fissures', 'impact', (0, .4, 0)); r = RS(5)
    for k in range(10): a = 36*k+r.uniform(-8, 8); Z = [(q*math.sin(math.radians(a+d)), .35, q*math.cos(math.radians(a+d))) for q, d in ((1, 0), (5, 12), (9, -9), (14, 8), (18+4*(k%2), 0))]; [M.bar(f'fissure{k+1}_{j+1}', 'fissures', p, q, 1.7-.32*j, .6, 'e_vio', ext=.6, lv=7.2-.5*j) for j, (p, q) in enumerate(zip(Z, Z[1:]))]
    for g in (1, 2):
        B(f'pics_{g}', 'impact', (0, 0, 0))
        for k in range(7): a = 360/7*k+25*g; q = 3+4.4*g; M.pic(f'pic{g}_{k+1}', f'pics_{g}', (q*math.sin(math.radians(a)), 0, q*math.cos(math.radians(a))), ry(a)@rx(20+16*g)@rz(r.uniform(-8, 8)), 2.8, 11-2.5*g+r.uniform(0, 4))
    M.onde('onde_1', 'impact', (0, .8, 0), UP); M.onde('onde_2', 'impact', (0, 3, 0), UP); M.etoile('eclat', 'impact', (0, 3, 0), 8, 24, 1., (.8, 2.4), (1, .7, 1), .22, 3); B('coeur', 'impact', (0, 2, 0))
    for i in range(3): M.box(f'coeur_{i+1}', 'coeur', (6, 6, 6), (0, 2, 0), fromE((45*i, 30*i, 20*i)), 'e_beam', 'nsewud', 4, lv=8, edge=0)
    return M
# ===================================================================== Raiun : le petit nuage (echelle 1)
def petit_nuage():
    M = E(); B = M.bone; B('nuage', None, (0, 0, 0)); r = RS(9); G4 = [(-9, 0, -5), (9, 1, -4), (-5, 1, 8), (7, 0, 8), (0, 5, 0)]
    for k, o in enumerate(G4): B(f'masse_{k+1}', 'nuage', o)
    for k, (o, t) in enumerate((((-9, 0, -5), 15), ((9, .5, -5), 16), ((-6, 0, 8), 15), ((7, 0, 8), 14), ((0, 6, 0), 19))): M.bosse(f'grosse{k+1}', f'masse_{k+1}', o, t, 60+k, .4 if k < 4 else -.5, .8)
    for k in range(11): g = k%5; o = np.array(G4[g], float); a = r.uniform(0, 360); M.bosse(f'petite{k+1}', f'masse_{g+1}', o+[8*math.cos(a), r.uniform(-2.5, 4.5), 7*math.sin(a)], r.uniform(7, 10.5), 80+k, r.uniform(-.5, 1.1), .4)
    B('orbe', 'nuage', (0, -7.4, 0)); M.galette('orbe_a', 'orbe', (0, -7.4, 0), I_ := np.eye(3), 8, 3, 3.4, 'e_beam', lv=7.8, edge=0); M.galette('orbe_b', 'orbe', (0, -7.4, 0), ry(90), 8, 2.9, 3.2, 'e_beam', lv=7.6, edge=0); M.bague('orbe_c', 'orbe', (0, -7.4, 0), UP, 10, 6, .8, .8, 'e_ring', lv=6.4)
    for g in (1, 2):
        for k in range(4): a = 90*k+45*g; x, z = 9*math.cos(math.radians(a)), 8*math.sin(math.radians(a)); b = f'arcs_{g}'; b in M.bones or B(b, 'nuage', (0, -5, 0)); M.eclair(f'arc{g}_{k+1}', b, [(x, -3, z), (x*.8+1.5, -6, z*.9), (x*.9-1.2, -8.4, z*.7), (x*.5+1, -11.4, z*.6)], .7, bone=False)
    return M
# ===================================================================== Rairyu : tete, troncon, patte et queue du dragon (echelle 2, chacun a son origine)
def dragon():
    M = E(); B = M.bone; c, q = M.c, M.r; I3 = np.eye(3); B('tete', None, (0, 0, 0)); B('crane', 'tete', (0, 0, 0)); B('machoire', 'tete', (0, 0, 0)); H, J = 'crane', 'machoire'
    M.bone2('moustache_right', 'crane', (3, 4, -15)); [B(f'criniere_{k+1}', 'crane', (0, 5, 5)) for k in range(3)]; i0 = len(M.boxes)
    q('crane_a_right', H, (0, 5.2), (1, 8.4), (-4, 6), 'e_plate'); q('crane_b_right', H, (0, 3.8), (7.6, 9.8), (-3, 5), 'e_plate', lt=.4); c('museau_a_right', H, (1.9, 4.2, -8.6), (3.8, 4.8, 10), 'e_plate', e=(5, 3, 0)); c('museau_b_right', H, (1.6, 3.9, -14.6), (3.4, 4.2, 6), 'e_plate', lt=.3); c('nez_right', H, (2., 6., -16.4), (3.2, 2.8, 3.4), 'e_plate', e=(0, 8, 0), lt=.8); c('naseau_right', H, (2.5, 6.4, -18.2), (1.4, 1.2, .5), 'e_beam', lv=8); c('arete_right', H, (.9, 7.2, -9.4), (1.8, 1.4, 9), 'e_beam', e=(9, 0, 0), lv=6.4)
    c('joue_right', H, (5.4, 3.2, 1.4), (2, 5.6, 7), 'e_plate', e=(0, 8, 0), dk=.4); c('orbite_right', H, (4.4, 6.4, -3.8), (4.4, 3.2, 2), 'e_dark', e=(0, 48, 0), dk=2.2); c('oeil_right', H, (5., 6.3, -4.6), (3.4, 1.8, 1.2), 'j_eye', e=(0, 48, -14)); c('sourcil_right', H, (4.5, 8.5, -4.8), (5, 1.7, 3), 'j_plate', e=(0, 22, -20), lt=.4); c('sourcil_b_right', H, (7, 9.8, -2.4), (2, 1.4, 5.4), 'j_plate', e=(10, 18, -20), lt=.8)
    M.effile('corne_right', H, [(3, 9, 1.6), (5.4, 13, 5), (6.6, 15.4, 11), (6, 15.6, 18)], 1.7, .3, 'j_plate', 1.5); M.effile('corne_b_right', H, [(5.9, 14, 7), (8.6, 17.4, 8), (9.4, 20.4, 11)], .95, .25, 'j_plate', 1.5); c('oreille_right', H, (7.4, 7.4, 4.4), (5.4, 2.6, 1.2), 'e_plate', e=(0, 40, 24), lt=.4)
    for k in range(3): M.branche(f'piquant{k+1}_right', H, (.75, .22-.4*k, .8), 6, 14-1.6*k, 1.9, 120+k, 3, 0)
    for k in range(6): z = -5.6-2.2*k; h = (1.9, 2.3, 1.8, 2.4, 4.2, 2.6)[k]; M.pic(f'dent_h{k+1}_right', H, (3.3-.12*k, 1.9, z), rx(180)@rz(7), 1.2, h); k < 5 and M.pic(f'dent_b{k+1}_right', J, (2.8-.1*k, -.3, z-1), rz(-7), 1.1, h*.8 if k != 3 else 3.4)
    M.eclair('fil_right', 'moustache_right', [(3.4, 4, -15.6), (7, 5.6, -16.6), (9.4, 4, -13.4), (12.4, 5.4, -9), (12.6, 3.4, -3.4), (15, 4.6, 2.6), (14.4, 2.8, 9)], .8, bone=False)
    q('gorge_right', J, (0, 4.4), (-4, -.6), (-7, 4), 'e_plate', dk=.5); c('menton_a_right', J, (1.5, -2.2, -10.4), (3, 2.8, 8), 'e_plate', dk=.2); c('menton_b_right', J, (1.2, -1.9, -15.4), (2.4, 2.4, 3.6), 'e_plate', lt=.4); M.mirror(i0)
    c('langue_a', J, (0, -.4, -6), (2.8, .9, 9), 'j_beam', e=(3, 0, 0), lv=5.4); c('langue_b', J, (0, .4, -12), (2, .8, 5), 'j_beam', e=(12, 0, 0), lv=6); c('souffle', H, (0, .6, -2.6), (4.6, 3, 4), 'e_beam', lv=8, edge=0)
    for k in range(5): M.branche(f'barbe{k+1}', J, (.25*(-1)**k, -1, .45+.1*k), 3.4, 9.4-.7*k, 1.6, 140+k, 3, 0)
    for b in M.boxes[-45:]:
        if b.name.startswith('barbe'): b.c = b.c+np.array([0, 0, -13+2.6*int(b.name[5])])
    for k in range(17):                                                 # criniere : eclairs jetes en arriere
        a = -40+260/16*k; v = np.array([math.cos(math.radians(a)), math.sin(math.radians(a)), 0]); i1 = len(M.boxes); M.branche(f'meche{k+1}', f'criniere_{1+k%3}', v*.62+[0, .1, 1], 1, 13+3*(k%3), 2.4, 160+k, 4, 0, 'j_bolt' if k%2 else 'e_bolt', .12)
        for b in M.boxes[i1:]: b.c = b.c+v*4.4+np.array([0, 4.4, 4.4])
    # troncon du corps : ecailles autour d'un coeur blanc, crete jaune
    B('corps', None, (0, 0, 0)); C = 'corps'; M.galette('moelle', C, (0, 0, 0), I3, 8, 2.6, 9, 'e_beam', lv=7.6, edge=0)
    for k in range(2): z = 2.3-4.4*k; M.bague(f'ecaille{k+1}', C, (0, 0, z), I3@rz(22.5*k), 8, 4.7-.3*k, 1.4, 3.7, 'e_plate', dk=.3*k); M.bague(f'ecaille_bord{k+1}', C, (0, 0, z+1.7), I3@rz(22.5*k), 8, 5.1-.3*k, 1., .7, 'e_ring', lv=6.6)
    c('ventre', C, (0, -4.4, 0), (4.4, 1.2, 8), 'e_beam', lv=6.6); M.pic('crete', C, (0, 4.2, -.6), rx(32), 3., 6.4, 'j_spk', 'j_beam'); M.eclair('corps_arc', C, [(5, -2, -4), (6.2, 0, -2), (5.2, 1.4, .4), (6.4, 3, 2.4), (4.8, 4, 4.6)], .6); M.eclair('corps_arc_b', C, [(-5, 3, -4), (-6.4, 1.6, -1.6), (-5.2, 0, 0), (-6.2, -1.8, 2), (-4.8, -3, 4)], .6)
    # patte et queue
    B('patte', None, (0, 0, 0)); T = 'patte'; M.bar('cuisse', T, (0, 0, 0), (5, -4.6, 2.4), 3.2, 3.6, 'e_plate'); M.bar('avant', T, (5, -4.4, 2.4), (7.6, -9, -2.4), 2.4, 2.6, 'e_plate', lt=.4); c('paume', T, (7.8, -9.8, -3.4), (4, 2, 3.6), 'e_plate')
    for k, a in enumerate((-32, 0, 32, 160)): F = ry(-a)@rx(112); M.pic(f'griffe{k+1}', T, np.array([7.8, -9.8, -3.4])+ry(-a)@np.array([0, 0, -1.8]), F@ry(0)@rx(180), 1.5, 5., 'j_spk', 'j_beam')
    B('queue', None, (0, 0, 0)); Q = 'queue'; M.galette('queue_a', Q, (0, 0, 1), I3, 8, 2.6, 6, 'e_plate')
    for k in range(9): a = 40*k; v = np.array([math.cos(math.radians(a))*.5, math.sin(math.radians(a))*.62, 1]); i1 = len(M.boxes); M.branche(f'plume{k+1}', Q, v, 1.4, 15+4*(k%2), 2.2, 190+k, 4, 0, 'j_bolt' if k%3 == 0 else 'e_bolt', .12); [setattr(b, 'c', b.c+np.array([0, 0, 2.])) for b in M.boxes[i1:]]
    return M
# ===================================================================== Raigo (echelle 4) : un noyau de foudre sous une ecorce d'orage, un cercle de tambours d'or
DR = sphere(20)
def raigo():
    M = E(); B = M.bone; O_ = (0, 0, 0); B('raigo', None, O_); B('coeur', 'raigo', O_); r = RS(17); I3 = np.eye(3)
    for k in range(7): y = -11.4+3.8*k; M.galette(f'noyau{k+1}', 'coeur', (0, y, 0), UP@rz(13*k), 8, math.sqrt(14.2**2-y*y), 3.9, 'e_beam', lv=7.2+.8*(k%2), edge=.3)
    for k, v in enumerate(DR): B(f'ecorce_{k+1}', 'raigo', v*18)
    for i, v in enumerate(sphere(104)):
        k = int(np.argmax([v@d for d in DR])); n = f'ecorce_{k+1}'; t = r.uniform(4.6, 6.2); M.box(f'plaque{i+1}', n, (t, t*r.uniform(.8, 1.05), 3.4), v*(17.4+r.uniform(-.5, .7)), vers(v, r.uniform(0, 90)), 'nuage', 'nsewud', 4, dk=r.uniform(.4, 1.8), veine=.7); i%2 == 0 and M.box(f'plaque_b{i+1}', n, (t*.55, t*.5, 1.6), v*(19.4+r.uniform(0, .6)), vers(v, r.uniform(0, 90)), 'nuage', 'nsewud', 4, dk=r.uniform(-.6, .8))
        if i%5 == 0: M.pic(f'pic{i+1}', n, v*18.6, vers(v)@rx(90), 3.2, 6+3.4*r.rand())
    B('tambours', 'raigo', O_); F = rx(74); M.bague('cerceau', 'tambours', O_, F, 24, 27.6, 1.8, 2., 'or_'); M.bague('cerceau_fil', 'tambours', O_, F, 24, 26.4, .8, 2.6, 'e_vio', a0=7.5, lv=5.6)
    for k in range(8): Q = F@rz(45*k); M.tambour(f'tambour{k+1}', 'tambours', Q@np.array([0, 28, 0]), Q@rx(-90), 4.2, 3.6); M.pic(f'pointe{k+1}', 'tambours', F@rz(45*k+22.5)@np.array([0, 27.2, 0]), F@rz(45*k+22.5), 2.4, 4.6, 'o_spk', 'or_')
    for k, F in enumerate((rx(24)@ry(20), rx(-48)@ry(-30))): B(f'orbite_{k+1}', 'raigo', O_); M.bague(f'orbite{k+1}', f'orbite_{k+1}', O_, F, 26, 23.6+1.8*k, .8, 1., ('e_ring', 'j_ring')[k], lv=6.6, only=[i for i in range(26) if i%6])
    for g in range(3):
        B(f'arcs_{g+1}', 'raigo', O_)
        for k in range(5): a = np.array(sphere(15)[3*k+g]); b = norm(a+np.array(sphere(15)[(3*k+g+4)%15])*.9); Z = [norm(a*(1-u)+b*u)*(20.4+1.4*(j%2)+1.6*math.sin(math.pi*u)) for j, u in enumerate(np.linspace(0, 1, 7))]; M.eclair(f'arc{g+1}_{k+1}', f'arcs_{g+1}', Z, .9, bone=False)
    B('sol', None, (0, -20, 0)); [M.onde(f'onde_{k+1}', 'sol', (0, -19.4+2*k, 0), UP) for k in range(2)]; B('colonne', 'sol', (0, -20, 0))
    for k in range(3): M.box(f'colonne_{k+1}', 'colonne', (7-2*k, 60, 7-2*k), (0, 10, 0), ry(30*k), 'e_beam', 'nsew', 1, lv=6.4+.8*k, edge=.4)
    for k in range(12): a = 30*k; M.pic(f'jet{k+1}', 'sol', (15*math.sin(math.radians(a)), -20, 15*math.cos(math.radians(a))), ry(a)@rx(34+8*(k%2)), 5, 15+6*(k%3))
    return M
# ===================================================================== Mamaragan (echelle 4) : un orage de 10 blocs sur 10, son oeil et ses tambours
GA = [(x, z) for x in (-12.6, 0, 12.6) for z in (-12.6, 0, 12.6)]
def orage():
    M = E(); B = M.bone; B('orage', None, (0, 0, 0)); r = RS(21)
    for k, (x, z) in enumerate(GA):
        n = f'amas_{k+1}'; B(n, 'orage', (x, 0, z)); mid = x == 0 and z == 0
        M.bosse(f'{n}_a', n, (x, 1.4, z), 15.6, 300+k, .7, 1.2, 3); M.bosse(f'{n}_b', n, (x+r.uniform(-3, 3), 6.4 if not mid else 9.4, z+r.uniform(-3, 3)), 12.4 if not mid else 17, 320+k, -.3, .5, 3); mid and M.bosse(f'{n}_c', n, (1, 15, -1), 12, 340, -1.1, .3, 3)
        for j in range(4): a = r.uniform(0, 360); M.bosse(f'{n}_p{j}', n, (x+7.6*math.cos(math.radians(a)), r.uniform(-3.4, 5), z+7.6*math.sin(math.radians(a))), r.uniform(5.4, 8.4), 350+10*k+j, r.uniform(-.4, 1.4), .5, 3)
    B('oeil', 'orage', (0, -5, 0))
    for k in range(12): a = 30*k; M.box(f'tourbillon{k+1}', 'oeil', (6.4, 4, 5), (8.4*math.sin(math.radians(a)), -5.2, 8.4*math.cos(math.radians(a))), ry(a+22)@rx(-16), 'nuage', 'nsewud', 4, dk=1.3, veine=1.6)
    M.bague('iris', 'oeil', (0, -5.6, 0), UP, 10, 6, 1.4, 1.4, 'e_vio', lv=6); M.galette('pupille', 'oeil', (0, -5, 0), UP, 8, 4.6, 1.6, 'e_beam', lv=8, edge=0)
    B('tambours', 'orage', (0, -6, 0)); M.bague('cerceau', 'tambours', (0, -6, 0), UP, 20, 16.6, 1.4, 1.4, 'or_')
    for k in range(6): a = 60*k; Q = ry(a); o = np.array([16*math.sin(math.radians(a)), -7.6, 16*math.cos(math.radians(a))]); M.tambour(f'tambour{k+1}', 'tambours', o, Q@rx(24), 4.4, 3.8)
    for g in range(3):
        B(f'arcs_{g+1}', 'orage', (0, -5, 0))
        for k in range(4): a = 90*k+30*g; x, z = 15*math.cos(math.radians(a)), 15*math.sin(math.radians(a)); M.eclair(f'arc{g+1}_{k+1}', f'arcs_{g+1}', [(x, -4, z), (x*.9+2, -7, z*.8), (x*.7-2, -8, z*.9+2), (x*.6+1, -11, z*.6), (x*.3, -9.6, z*.5+2)], .9, bone=False)
    return M
# ===================================================================== gestes
def boule_tourne(t):
    g = G(t); w = pi2*t/.5; g.tourne('coque_1', 0, 360*t/.5, 0); g.tourne('coque_2', -360*t/.5, 0, 0); g.taille('coque_1', 1+.08*sin(w)); g.taille('coque_2', 1-.08*sin(w)); g.taille('coeur', 1+.12*sin(2*w)); g.tourne('coeur', 0, 360*t/.5, 0); g.tourne('anneau_1', 0, 360*t/.5, 0); g.tourne('anneau_2', 0, -360*t/.5, 0); k = int(t*20+1e-6)
    g.taille('pointes_1', (1, .02, .8, .02, 1.1)[k%5]); g.taille('pointes_2', (.02, 1, .02, 1.1, .7)[k%5]); g.tourne('pointes_1', 0, 90*k, 0); g.tourne('pointes_2', 90*k, 0, 0); return g.fin()
def tambours_joue(t):
    """un coup tous les deux ticks, chacun son tour"""
    g = G(t)
    for k in range(NT): u = ((t-.1*k)/.6)%1; h = math.exp(-u*.6/.05); g.taille(f'tambour_{k+1}', 1+.30*h, 1+.30*h, 1-.25*h); g.taille(f'arc_{k+1}', 1.2 if u < .2 else .02)
    return g.fin()
def tambours_arrive(t):
    g = G(t); q = snap(min(1, t/.2)); g.taille('cercle', q); g.tourne('cercle', 0, 0, 200*(1-q))
    for k in range(NT): v = snap(min(1, max(0, (t-.03*k)/.14))); g.taille(f'tambour_{k+1}', max(.02, v*(1.3-.3*v))); g.taille(f'arc_{k+1}', .02)
    return g.fin()
def tambours_part(t):
    g = G(t); q = sm(.04, .3, t); g.taille('cercle', 1-q); g.tourne('cercle', 0, 0, -160*q); [g.taille(f'arc_{k+1}', flick(t*2, k, .4)) for k in range(NT)]; return g.fin()
def nova_jaillit(t):
    g = G(t); k = int(t*20+1e-6); g.gerbe('eclat', 0, .5, 8); g.taille('coeur', 1.5*snap(min(1, t/.08))*(1-sm(.25, .7, t))); g.tourne('coeur', 300*t, 500*t, 0)
    for i in range(14): q = quick(min(1, t/.12)); v = q*(1-sm(.42+.012*i, .74, t)); on = ((k*7+i*5)%4) != 0; g.taille(f'bras_{i+1}', v if on else .02); g.tourne(f'bras_{i+1}', 0, ((k*13+i*29)%7-3)*3.4, 0)
    for i in range(3): u = min(1, max(0, (t-.03*i)/.34)); g.taille(f'dome_{i+1}', max(.02, (.25+.80*snap(u)) if u < 1 else 1.05*(1-sm(.40+.05*i, .6+.05*i, t)))); g.tourne(f'dome_{i+1}', 0, (-1)**i*70*t, 0)
    for i in range(2): u = (t-.07*i)/.5; g.taille(f'onde_{i+1}', *((.02+15.6*snap(u), 7*(1-u), .02+15.6*snap(u)) if 0 < u < 1 else (.02,)))
    v = snap(min(1, t/.14)); w = 1-sm(.45, .78, t); g.taille('fissures', max(.02, v*(.4+.6*w) if w > .02 else .02), max(.02, w), max(.02, v*(.4+.6*w) if w > .02 else .02)); return g.fin()
def impact_frappe(t):
    g = G(t); g.gerbe('eclat', 0, .34, 7); v = snap(min(1, t/.08)); w = 1-sm(.2, .4, t); g.taille('fissures', v, max(.02, w), v); g.taille('fissures', 1-.9*sm(.32, .4, t)); g.taille('coeur', 1.7*v*w); g.tourne('coeur', 500*t, 700*t, 0)
    for i in (1, 2): u = min(1, max(0, (t-.03*i)/.09)); g.taille(f'pics_{i}', max(.02, .6+.4*u), max(.02, 1.25*snap(u)*w), max(.02, .6+.4*u)); g.tourne(f'pics_{i}', 0, 30*i*t, 0)
    for i in range(2): u = (t-.05*i)/.32; g.taille(f'onde_{i+1}', *((.02+(9.5-2*i)*snap(u), 6*(1-u), .02+(9.5-2*i)*snap(u)) if 0 < u < 1 else (.02,)))
    return g.fin()
def nuage_flotte(t):
    g = G(t); w = pi2*t/2; k = int(t*20+1e-6)
    for i in range(5): g.bouge(f'masse_{i+1}', .7*sin(w+i), .8*sin(w+1.7*i), .7*cos(w+i)); z = 1+.045*sin(2*w+2*i); g.taille(f'masse_{i+1}', z, 2-z, z); g.tourne(f'masse_{i+1}', 0, 5*sin(w+i), 0)
    g.tourne('orbe', 0, 360*2*t/2, 0); g.taille('orbe', 1+.12*sin(4*w)); g.taille('arcs_1', 1 if (k*7)%11 < 3 else .02); g.taille('arcs_2', 1 if (k*5)%13 < 3 else .02); return g.fin()
def dragon_nage(t):
    g = G(t); w = pi2*t; k = int(t*20+1e-6)
    for i in range(3): g.tourne(f'criniere_{i+1}', 7*sin(w+2*i), 8*cos(w+1.6*i), 5*sin(2*w+i)); z = 1+.10*sin(2*w+2.1*i); g.taille(f'criniere_{i+1}', 1, 1, z)
    for d, s_ in D2: g.tourne(f'moustache_{d}', 7*sin(2*w+s_), 9*s_*sin(w), 6*cos(w))
    g.taille('corps_arc', 1 if (k*3)%5 < 2 else .02); g.taille('corps_arc_b', 1 if (k*3+1)%5 < 2 else .02); g.tourne('patte', 14*sin(w), 10*cos(w), 0); g.tourne('queue', 0, 0, 14*sin(w)); return g.fin()
def raigo_tombe(t):
    g = G(t); w = pi2*t; k = int(t*20+1e-6); g.tourne('raigo', 0, 360*t/1*0, 0); g.taille('coeur', 1+.05*sin(4*w)); g.tourne('coeur', 0, 360*t, 0); g.taille('sol', .02); g.tourne('tambours', 0, -360*t, 0)
    for i, v in enumerate(DR): h = .8*sin(2*w+1.9*i)+.5; g.bouge(f'ecorce_{i+1}', *(v*h)); g.tourne(f'ecorce_{i+1}', 3*sin(w+i), 3*cos(w+2*i), 0)
    g.tourne('orbite_1', 360*t, 0, 0); g.tourne('orbite_2', 0, 0, -360*t); [g.taille(f'arcs_{i+1}', 1 if (k*7+4*i)%11 < 5 else .02) for i in range(3)]; return g.fin()
def raigo_eclate(t):
    g = G(t); k = int(t*20+1e-6); g.taille('coeur', (1+.5*snap(min(1, t/.12)))*(1-sm(.18, .7, t))); u = min(1, t/.75); e = snap(u); R = np.random.RandomState(6)
    for i, v in enumerate(DR): w = R.uniform(-1, 1, 3); h = (18+15*R.rand())*e; g.bouge(f'ecorce_{i+1}', v[0]*h, v[1]*h+9*sin(math.pi*u)-16*u*u, v[2]*h); g.tourne(f'ecorce_{i+1}', *(w*170*e)); g.taille(f'ecorce_{i+1}', 1-sm(.35+.1*R.rand(), 1., t))
    q = snap(min(1, t/.4)); g.taille('tambours', (1+.55*q)*(1-sm(.6, 1., t))); g.tourne('tambours', 30*q, -260*q, 0); [g.taille(f'orbite_{i+1}', (1+1.1*q)*(1-sm(.25, .6, t))) for i in range(2)]; [g.taille(f'arcs_{i+1}', (1+.8*q)*(1 if (k*7+4*i)%11 < 7 and t < .55 else .02)) for i in range(3)]
    v = snap(min(1, t/.16)); g.taille('sol', 1); z = 1-sm(.3, .85, t); g.taille('colonne', max(.02, 1.9*v*z), 1.2*v, max(.02, 1.9*v*z))
    for i in range(2): q = (t-.08*i)/.7; g.taille(f'onde_{i+1}', *((.02+(19-4*i)*snap(q), 12*(1-q), .02+(19-4*i)*snap(q)) if 0 < q < 1 else (.02,)))
    return g.fin()
def raigo_sol(M): return M
def orage_gronde(t):
    g = G(t); w = pi2*t/2; k = int(t*20+1e-6)
    for i in range(9): z = 1+.035*sin(2*w+1.9*i); g.bouge(f'amas_{i+1}', .6*sin(w+i), .7*sin(w+2.3*i), .6*cos(w+1.4*i)); g.taille(f'amas_{i+1}', z, 2-z, z); g.tourne(f'amas_{i+1}', 0, 4*sin(w+i), 0)
    g.tourne('oeil', 0, -360*2*t/2, 0); g.taille('oeil', 1, 1+.18*sin(4*w), 1); g.tourne('tambours', 0, 360*t/2, 0); g.bouge('tambours', 0, .5*sin(2*w), 0); [g.taille(f'arcs_{i+1}', 1 if (k*7+5*i)%13 < 5 else .02) for i in range(3)]; return g.fin()
def orage_arrive(t):
    g = G(t)
    for i, (x, z) in enumerate(GA): a = .03*((i*4)%9); q = snap(min(1, max(0, (t-a)/.36))); d = norm([x, 0, z]) if x or z else V3(0, 1, 0); g.bouge(f'amas_{i+1}', *(d*30*(1-q))); g.taille(f'amas_{i+1}', max(.02, .2+.8*q if q > 0 else .02)); g.tourne(f'amas_{i+1}', 0, 160*(1-q), 0)
    v = sm(.4, .66, t); g.taille('oeil', v); g.tourne('oeil', 0, 500*(1-v), 0); g.taille('tambours', v); g.tourne('tambours', 0, -260*(1-v), 0); [g.taille(f'arcs_{i+1}', flick(t*2, i, .5) if t > .3 else .02) for i in range(3)]; return g.fin()
def orage_part(t):
    g = G(t); R = np.random.RandomState(8)
    for i, (x, z) in enumerate(GA): a = .1*R.rand(); q = sm(a, a+.28, t); g.bouge(f'amas_{i+1}', x*.5*q, 5*q, z*.5*q); g.taille(f'amas_{i+1}', 1-q)
    v = 1-sm(0, .22, t); g.taille('oeil', v); g.taille('tambours', v); g.tourne('tambours', 0, 200*(1-v), 0); [g.taille(f'arcs_{i+1}', .02) for i in range(3)]; return g.fin()
MODELES = dict(volt_ball=(boule, 512, lambda: dict(tourne=anime(.5, True, boule_tourne))), volt_drums=(tambours, 512, lambda: dict(arrive=anime(.3, False, tambours_arrive, 40), joue=anime(.6, True, tambours_joue), part=anime(.3, False, tambours_part, 40))),
    volt_nova=(decharge, 512, lambda: dict(jaillit=anime(.8, False, nova_jaillit))), volt_impact=(impact, 512, lambda: dict(frappe=anime(.4, False, impact_frappe, 40))), volt_cloud=(petit_nuage, 1024, lambda: dict(flotte=anime(2., True, nuage_flotte))),
    volt_dragon=(dragon, 512, lambda: dict(nage=anime(1., True, dragon_nage))), volt_raigo=(raigo, 1024, lambda: dict(tombe=anime(1., True, raigo_tombe), eclate=anime(1.1, False, raigo_eclate, 30))),
    volt_storm=(orage, 1024, lambda: dict(arrive=anime(.7, False, orage_arrive, 40), gronde=anime(2., True, orage_gronde), part=anime(.4, False, orage_part, 40))))
