"""Le feu du phenix, turquoise et or : une plume de feu, son pique, la tornade, les chaines, les flammes de vie, le cocon, l'oiseau de flammes et l'explosion."""
from flammes import *
AZ = hx('0a3a5c 10658c 1f93b4 3cbccc 78dcdc b4f2ee f0fffc'); OF = hx('7c3404 b85c08 e8860e fbac24 ffcf50 ffe894 fffbe0'); PLU = hx('0c3350 14567c 1f7fa0 37a6ba 62c6cc 9ae4e0')
for c_, (R_, a_) in dict(azur=(AZ, .72), or_=(OF, .74)).items(): Y.update({f'p_{c_}': (R_, a_, 'plan'), f'p_filet_{c_}': (R_, a_, 'filet'), f'p_vif_{c_}': (R_, 1, 'vif'), f'p_lueur_{c_}': (R_, .75, 'lueur'), f'p_coque_{c_}': (R_, .24, 'coque'), f'p_corps_{c_}': (R_, 1, 'braise'), f'p_mur_{c_}': (R_, .6, 'mur'), f'p_onde_{c_}': (R_, .8, 'disque')})
Y.update(p_plume=(PLU, 1, 'plume')); P_M = [m for m in Y if m[:2] == 'p_' and m != 'p_plume']; pg.NOSOLID |= set(P_M); pg.ALPHA |= {m for m in P_M if Y[m][2] in ('plan', 'filet', 'lueur', 'mur', 'disque')}
rad = math.radians; C2 = ('p_azur', 'p_or_'); tour = lambda a: V(math.sin(rad(a)), math.cos(rad(a)), 0)
class F(E):
    def plume(s, n, bone, P, d, haut, L_, w, fin=True, axe=True, den=3, t=0., mat='p_plume'):
        """une plume : barbes turquoise pliees en deux, axe d'or"""
        P = V(*P); d = norm(V(*d)); x = norm(np.cross(d, haut)); z = np.cross(x, d); R0 = np.stack([x, d, z], 1)
        for i, (a, l, k) in enumerate(((0, .2, .5), (.17, .25, .86), (.39, .25, 1.), (.61, .2, .8), (.78, .15, .52), (.9, .11, .24)) if fin else ((.02, .36, .78), (.36, .36, 1.), (.7, .3, .55))):
            for c, s_ in (('g', 1), ('d', -1)) if fin else (('m', 0),): R = R0@ry(-13*s_); q = w*k/2+.15 if s_ else w*k; s.box(f'{n}_{i}{c}', bone, (q, L_*l, .5+.02*i), P+d*L_*(a+l/2)+R@V(s_*q/2, 0, 0), R, mat, 'nsewud', den, t=t+.5*(i%2)-(.5 if i > 3 else 0))
        if axe: s.box(n+'_axe', bone, (.17*w, L_*.94, 1.), P+d*L_*.46, R0, 'p_vif_or_', 'nsewud', den, t=-.6)
    def maillon(s, n, bone, c, R, k=1.): w, h, e = 3.6*k, 6.2*k, 1.25*k; [s.box(f'{n}{"abcd"[j]}', bone, ((e, h, e), (w, e, e))[j > 1], V(*c)+R@V(*((w/2-e/2, 0, 0), (e/2-w/2, 0, 0), (0, h/2-e/2, 0), (0, e/2-h/2, 0))[j]), R, 'h_or', 'nsewud', 3, t=.5*(j%2)) for j in range(4)]
    def braises(s, N, c, t0, t1, graine=1, parent=None, **k):
        r = RS(graine)
        for i in range(N): o = f'braise_{i+1}'; t = r.uniform(t0, t1); s.bone(o, parent, c); s.box(o, o, (t, t, t), c, fromE(r.uniform(-40, 40, 3)), ('p_vif_azur', 'p_vif_or_')[i%2], 'nsewud', 3)
def plume_():
    """une plume de feu, vers -Z"""
    M = F(); B = M.bone; B('plume', None, (0, 0, 0)); M.plume('plume', 'plume', (0, 0, 9), (0, 0, -1), (0, 1, 0), 25, 7.4); M.box('pointe', 'plume', (1.7, 1.7, 5), (0, 0, -16.4), rz(45), 'p_vif_or_', 'nsewud', 4, t=1.); B('feu', None, (0, 0, 0))
    for i in range(6): d = tour(60*i+15); k = (1, .72, .86)[i%3]; M.langue(f'flamme_{i+1}', 'feu', [tuple(d*1.4+V(0, 0, -8)), tuple(d*4+V(0, 0, 2)), tuple(d*3+V(0, 0, 13*k)), tuple(d*(4.4-2*(i%2))+V(0, 0, 27*k))], [4, 5.6, 3.8, .3], tuple(np.cross(d, (0, 0, 1))), C2[i%2], croix=.6, den=2, ep=.6)
    M.box('lueur', 'feu', (24, 24, 0), (0, 0, -2), I3, 'p_lueur_azur', 'n', 2, dur=1.7); return M
def pique():
    """l'enveloppe du phenix qui pique, vers -Z : un bec d'or, une coque transparente, de longues flammes et trois spirales"""
    M = F(); B = M.bone; B('nez', None, (0, 0, -24)); M.box('nez_lueur', 'nez', (50, 50, 0), (0, 0, -27), I3, 'p_lueur_or_', 'n', 2, dur=1.8, t=-.6)
    for i in range(8): d = tour(45*i); M.langue(f'bec_{i+1}', 'nez', [tuple(d*.6+V(0, 0, -46)), tuple(d*6.6+V(0, 0, -37)), tuple(d*12.4+V(0, 0, -24)), tuple(d*17+V(0, 0, -7+5*(i%2)))], [.6, 6.4, 9, .3], tuple(np.cross(d, (0, 0, 1))), 'p_or_', croix=.3, den=2, ep=.7, t=.4)
    B('coque', None, (0, 0, 0)); M.rond('coque', 'coque', (0, 0, 2), (36, 36, 72), I3, 'p_coque_azur', .30, 2, den=2, arete=0); M.rond('coque_b', 'coque', (0, 0, -8), (28, 28, 56), rz(30), 'p_coque_or_', .30, 1, den=2, arete=0)
    for i in range(14): d = tour(360/14*i+9); k = (1, .72, .88)[i%3]; q = np.cross(d, (0, 0, 1)); M.langue(f'flamme_{i+1}', None, [tuple(d*13+V(0, 0, -20)), tuple(d*21+V(0, 0, 4)+q*2), tuple(d*18+V(0, 0, 32*k)-q*2.4), tuple(d*(24-9*(i%2))+V(0, 0, 78*k)+q*4)], [8, 13, 9.4, .4], tuple(q), C2[i%3 == 1], croix=.5, den=2, ep=.7)
    for h in range(3): o = f'spirale_{h+1}'; B(o, None, (0, 0, 0)); M.filet(o, o, [tuple(tour(120*h+400*u)*(13+9*u)+V(0, 0, -28+92*u)) for u in np.linspace(0, 1, 13)], [.5, 5, 7, 6, 3.4, .4], lambda m: V(m[0], m[1], 0), ('p_filet_azur', 'p_filet_or_')[h%2], 5., 2, croix=False)
    for i in range(6): d = tour(60*i+30); o = f'plume_{i+1}'; B(o, None, tuple(d*21+V(0, 0, 26))); M.plume(o, o, d*21+V(0, 0, 21), d*.25+V(0, 0, 1), d, 13, 4.6, False, den=3)
    M.braises(14, (0, 0, 10), 1.6, 3.2, 5); return M
def tornade():
    """la tornade de feu (rayon 46 en haut, 130 de haut) : cinq nappes en helice, des plumes qui tournent, une couronne au sol"""
    M = F(); B = M.bone; r = RS(8); R_ = lambda u: 11+37*u**1.25
    for h in range(5):
        o = f'nappe_{h+1}'; B(o, None, (0, 0, 0)); P_ = [tuple(pol(72*h+310*u, 2+(118+9*(h%2))*u, R_(u)*(1 if h < 3 else .8))) for u in np.linspace(0, 1, 15)]
        M.filet(o, o, P_, [7, 17, 25, 30, 27, 17, .8], lambda m: V(m[0], 0, m[2]), ('p_filet_azur', 'p_filet_or_')[h > 2], 7., 2, croix=False)
    B('voile', None, (0, 0, 0)); [M.box(f'voile_{j}', 'voile', (74, 124, 0), (0, 62, 0), ry(60*j), ('p_mur_azur', 'p_mur_or_')[j == 1], 'n', 1, haut=1., t=-.4) for j in range(3)]
    for i in range(12): a = 30*i; k = (1, .7, .86)[i%3]; M.langue(f'flamme_{i+1}', None, [tuple(pol(a, -1, 17)), tuple(pol(a+9, 9*k, 22)), tuple(pol(a+16, 19*k, 21)), tuple(pol(a+30, 32*k, 26))], [12, 11, 7, .4], tuple(pol(a, 0, 1)), C2[i%3 == 0], croix=.5, den=2, ep=.7)
    B('sol', None, (0, .6, 0)); M.box('sol', 'sol', (92, 92, 0), (0, .6, 0), rx(90), 'p_onde_azur', 'n', 1); M.box('sol_b', 'sol', (64, 64, 0), (0, 1.1, 0), rx(90), 'p_lueur_or_', 'n', 1, rayons=12, dur=1.)
    for i in range(9): u = (i+.5)/9; o = f'plume_{i+1}'; c = pol(137.5*i, 14+100*u, R_(u)+3); B(o, None, (0, 14+100*u, 0)); M.plume(o, o, c, pol(137.5*i+96, .3, 1), (0, 1, .2), 15, 5.4, False)
    M.braises(16, (0, 4, 0), 2, 4, 8); return M
def chaines():
    """les chaines d'or qui tiennent un etre (torse a 14 de haut) : deux boucles, quatre chaines ancrees au sol, un sceau, des flammes"""
    M = F(); B = M.bone
    for h, (y, q, inc) in enumerate(((9.4, 11.4, 9), (19, 10.8, -8))):
        o = f'boucle_{h+1}'; B(o, None, (0, y, 0)); T_ = rz(inc)@rx(inc*.6)
        for i in range(12): a = 30*i; c = pol(a, 0, q); d = norm(np.cross((0, 1, 0), c)); z = norm(c); M.maillon(f'{o}_{i}', o, V(0, y, 0)+T_@c, T_@np.stack([np.cross(d, z), d, z], 1)@ry(0 if i%2 else 90), 1.02)
    for i in range(4):
        a = 90*i+45; A = pol(a, 1.5, 42); Z_ = pol(a, 14.2, 12); o = f'chaine_{i+1}'; B(o, None, A); v = Z_-A; L_ = np.linalg.norm(v); d = norm(v); x = norm(np.cross(d, (0, 1, 0))); R0 = np.stack([x, d, np.cross(x, d)], 1); N = 8
        for j in range(N): u = (j+.5)/N; M.maillon(f'{o}_{j}', o, A+v*u-V(0, 3.4*math.sin(math.pi*u), 0), R0@ry(90*(j%2)), 1.)
        q = f'ancre_{i+1}'; B(q, None, pol(a, 0, 42)); M.box(q+'_pieu', q, (3.4, 9, 3.4), pol(a, 1.4, 42), ry(-a)@rx(-22), 'h_or', 'nsewud', 3, t=.4); M.box(q+'_col', q, (5.4, 1.8, 5.4), pol(a, 3.6, 41.2), ry(-a)@rx(-22), 'p_corps_azur', 'nsewud', 3); M.box(q+'_sol', q, (26, 26, 0), pol(a, .4, 42), rx(90), 'p_lueur_azur', 'n', 2, dur=1.4)
        for j in range(3): b = 120*j+a; e = pol(b, 0, 1); c = pol(a, 0, 42); M.langue(f'feu_{3*i+j+1}', q, [tuple(c+e*3.4), tuple(c+e*5.4+V(0, 6, 0)), tuple(c+e*3.6+V(0, 11, 0)), tuple(c+e*5+V(0, 17-3*j, 0))], [5.4, 5.6, 3.6, .3], tuple(e), C2[j == 1], croix=.6, den=2, ep=.6)
    B('sceau', None, (0, 14.2, -12)); [M.box(f'sceau_{j}', 'sceau', (7.6, 7.6, 1.5+.3*j), (0, 14.2, -12.4), rz(45*j), 'h_or', 'nsewud', 4, t=.4*j) for j in range(2)]; [M.box(f'sceau_g{j}', 'sceau', (3.6, 3.6, 2.6), (0, 14.2, -12.6), rz(45*j), 'p_corps_azur', 'nsewud', 4, t=1.) for j in range(2)]
    for i in range(6): a = 60*i+15; k = (1, .74, .88)[i%3]; y = 8 if i%2 else 18; M.langue(f'flamme_{i+1}', None, [tuple(pol(a, y, 12)), tuple(pol(a+6, y+4*k, 14.6)), tuple(pol(a-4, y+8*k, 13)), tuple(pol(a+6, y+13*k, 14.8))], [3.8, 4.2, 2.8, .3], tuple(pol(a, 0, 1)), C2[i%3 == 1], croix=.5, den=2, ep=.6)
    B('voile', None, (0, 14, 0)); M.rond('voile', 'voile', (0, 15, 0), (26, 32, 26), ry(20), 'p_coque_azur', .28, 1, den=2, arete=0); M.braises(8, (0, 4, 0), 1.2, 2.2, 9); return M
def vie():
    """les flammes de vie (rayon 64) : un cercle de plumes couche au sol, une ronde de flammes bleues, des plumes et des lueurs qui montent"""
    M = F(); B = M.bone; r = RS(6); B('cercle', None, (0, .4, 0))
    M.box('disque', 'cercle', (150, 150, 0), (0, .3, 0), rx(90), 'p_onde_azur', 'n', 1); M.box('disque_b', 'cercle', (70, 70, 0), (0, .7, 0), rx(90), 'p_lueur_or_', 'n', 1, rayons=12, dur=1.2, t=-.4)
    for i in range(16): a = 22.5*i; M.plume(f'rayon_{i+1}', 'cercle', pol(a, .9, 40 if i%2 else 34), pol(a, 0, 1), (0, 1, 0), 18 if i%2 else 25, 6.4 if i%2 else 8.4, False, den=2)
    for i in range(20): a = 18*i; k = (1, .66, .84)[i%3]; M.langue(f'flamme_{i+1}', None, [tuple(pol(a, -1, 63)), tuple(pol(a+3, 9*k, 66)), tuple(pol(a-2, 18*k, 63)), tuple(pol(a+4, 31*k, 66))], [12, 11, 7, .4], tuple(pol(a, 0, 1)), C2[i%5 == 2], croix=.45, den=2, ep=.7)
    B('voile', None, (0, 0, 0)); [M.box(f'voile_{i+1}', 'voile', (26.6, 30, 0), pol(22.5*i+11, 14, 65), ry(-(22.5*i+11)), 'p_mur_azur', 'n', 1, haut=1., t=-.6) for i in range(16)]
    for i in range(8): o = f'plume_{i+1}'; c = pol(45*i+20, 0, 26+22*(i%2)); B(o, None, c); M.plume(o, o, c+V(0, -6, 0), (.25, 1, 0), pol(45*i+20, 0, 1), 13, 4.8, False)
    for i in range(14): o = f'braise_{i+1}'; c = pol(137.5*i, 0, 14+44*r.uniform()); B(o, None, c); t = r.uniform(1.6, 3.2); M.box(o, o, (t, t, t), c, fromE(r.uniform(-40, 40, 3)), ('p_vif_azur', 'p_vif_or_')[i%2], 'nsewud', 3)
    return M
def cocon():
    """le cocon (56 de haut, rayon 22) : un oeuf de plumes serrees, sa lumiere d'or entre elles, une coque transparente et des flammes"""
    M = F(); B = M.bone; B('oeuf', None, (0, 0, 0)); Q = lambda y: 22*math.sqrt(max(0, 1-((y-24)/(30 if y > 24 else 27))**2)); M.rond('coeur', 'oeuf', (0, 24, 0), (30, 46, 30), ry(20), 'p_corps_or_', .30, 2, den=2, t=.8)
    for j in range(6):
        y = 53-8.2*j; N = (5, 8, 10, 11, 10, 7)[j]
        for i in range(N): a = 360*(i+.5*(j%2))/N; p0 = pol(a, y, Q(y-1)*.92+1.2); p1 = pol(a, y-15, max(3., Q(y-15))+1.6); o = f'plume_{j+1}_{i+1}'; B(o, 'oeuf', p0); M.plume(o, o, p0, p1-p0, pol(a, .25, 1), 17.6, 13.4, True, den=2, t=.5*((i+j)%3)-.3)
    B('coque', None, (0, 24, 0)); M.rond('coque', 'coque', (0, 24, 0), (52, 66, 52), ry(10), 'p_coque_azur', .30, 2, den=2, arete=0); B('halo', None, (0, 24, 0)); [M.box(f'halo_{j}', 'halo', (108, 108, 0), (0, 24, 0), ry(60*j), 'p_lueur_azur', 'n', 1, dur=1.7, t=-.4) for j in range(3)]
    for i in range(12): a = 30*i; k = (1, .66, .84)[i%3]; M.langue(f'flamme_{i+1}', None, [tuple(pol(a, -2, 17)), tuple(pol(a+5, 7*k, 25)), tuple(pol(a-4, 15*k, 27)), tuple(pol(a+6, 28*k, 31))], [12, 11, 7, .4], tuple(pol(a, 0, 1)), C2[i%2], croix=.5, den=2, ep=.7)
    for h in range(2): o = f'spirale_{h+1}'; B(o, None, (0, 0, 0)); M.filet(o, o, [tuple(pol(180*h+420*u, 60*u, 27+3*math.sin(math.pi*u)-14*u*u)) for u in np.linspace(0, 1, 13)], [.5, 5, 6.4, 5, 3, .4], lambda m: V(m[0], 0, m[2]), 'p_filet_or_', 5., 2, croix=False)
    M.braises(12, (0, 4, 0), 1.6, 3., 12); return M
def oiseau():
    """l'oiseau de flammes (envergure 128, la tete vers -Z) : bleu au coeur, or au bout des plumes"""
    M = F(); B = M.bone; B('corps', None, (0, 0, 0)); M.boudin('corps', 'corps', [(0, 1, 20), (0, 0, 8), (0, 1, -6), (0, 6, -17), (0, 12, -23)], [2.4, 6.4, 8., 5., 3.4], 'p_corps_azur', 4., 3, den=2, t=.6); M.rond('coque', 'corps', (0, 1, 1), (23, 20, 46), rx(-6), 'p_coque_azur', .3, 1, den=2, arete=0)
    B('tete', 'corps', (0, 12, -23)); M.rond('tete', 'tete', (0, 13.6, -25), (7.4, 7.4, 9), rx(-4), 'p_corps_azur', .26, 1, den=2, t=1.); [M.box(f'bec_{j}', 'tete', (3.6-1.3*j, 3.4-1.2*j, 5.4), (0, 12.8-.9*j, -31.4-4.2*j), rx(10+12*j), 'p_corps_or_', 'nsewud', 3, t=1.) for j in range(2)]; [M.box(f'oeil_{s_}', 'tete', (.8, 1.8, 2.6), (3.7*s_, 14.8, -27), rz(14*s_), 'p_vif_or_', 'nsewud', 4, t=1.6) for s_ in (1, -1)]
    for i in range(5): u = i/4; M.langue(f'huppe_{i+1}', 'tete', [(0, 16.4, -26+2*i), (0, 22-1.4*i, -23+3*i), (0, 26.4-2.6*i, -19+4.4*i), (0, 32-5*i, -17+7*i)], [4.4, 4.8, 3.4, .3], (1, 0, 0), C2[i%2 == 0], croix=.5, den=2, ep=.6)
    for s_, c in ((1, 'd'), (-1, 'g')):
        A = [V(5*s_, 4, -7), V(22*s_, 12, -14), V(42*s_, 13, -10), V(58*s_, 8, 0)]; o, q = f'aile_{c}', f'avant_{c}'; B(o, 'corps', A[0]); B(q, o, A[2]*.5+A[1]*.5); C = courbe(A); M.boudin(o+'_bras', o, [tuple(A[0]), tuple(A[0]*.5+A[1]*.5+V(0, 1, -1)), tuple(A[1]), tuple(A[1]*.5+A[2]*.5)], [4.4, 3.8, 3.2, 3], 'p_corps_azur', 4., 2, den=2, t=.8); M.boudin(q+'_bras', q, [tuple(A[1]*.5+A[2]*.5), tuple(A[2]), tuple(A[3])], [3, 2.6, 1.2], 'p_corps_azur', 4., 2, den=2, t=.8)
        for i in range(13):
            u = i/12; r0 = C[int(u*(len(C)-1))]; d = norm(V((.12+1.35*u**1.8)*s_, -.10+.14*u, 1.05-.35*u)); L_ = 22+24*math.sin(math.pi*min(1, .22+.72*u)); b = o if u < .5 else q; h = norm(np.cross(d, V(s_, .2, 0)))
            M.langue(f'penne_{c}{i+1}', b, [tuple(r0), tuple(r0+d*L_*.35+V(0, .8, 0)), tuple(r0+d*L_*.7), tuple(r0+d*L_*1.04+V(0, 2, 0))], [7, 9, 6.6, .4], (0, 1, 0), 'p_azur', croix=.25, den=2, ep=.7); M.box(f'penne_{c}{i+1}_or', f'penne_{c}{i+1}_b', (2., L_*.5, .8), r0+d*L_*.72, frame_zy((0, 1, 0), d), 'p_vif_or_', 'nsewud', 3, t=-.4)
        for i in range(6): u = i/5; r0 = C[int((.06+.86*u)*(len(C)-1))]; M.langue(f'duvet_{c}{i+1}', o if u < .5 else q, [tuple(r0), tuple(r0+V(1.4*s_, 5, 1)), tuple(r0+V(.6*s_, 9, 3)), tuple(r0+V(3*s_, 15-4*(i%2), 6))], [6, 6, 4, .3], (0, 0, 1), 'p_or_', croix=.5, den=2, ep=.6)
    for i in range(5): x = i-2; o = f'queue_{i+1}'; B(o, 'corps', (.8*x, 1, 19)); L_ = 62-7*abs(x); P_ = [(.8*x, 1, 18), (4*x, 3, 18+L_*.33), (7.4*x, -1, 18+L_*.7), (10*x, 3, 18+L_)]; M.filet(o, o, P_, [3, 7, 6, .6], (0, 1, 0), ('p_filet_azur', 'p_filet_or_')[i%2], 5., 2, croix=False); M.box(o+'_oeil', o, (4.4, .8, 6), V(*P_[2])+V(0, .6, 0), I3, 'p_vif_or_', 'nsewud', 3)
    M.box('lueur', 'corps', (90, 90, 0), (0, 2, 4), I3, 'p_lueur_azur', 'n', 1, dur=1.8, t=-.6); return M
def nova():
    """l'explosion (rayon 64) : un coeur d'or, une coque, des jets bleus et or, deux anneaux, des plumes et des braises"""
    M = F(); B = M.bone; r = RS(12); B('boule', None, (0, 0, 0)); M.rond('boule', 'boule', (0, 0, 0), 40, fromE((20, 30, 10)), 'p_corps_or_', .27, 2, t=1.4, den=2); B('coque', None, (0, 0, 0)); M.rond('coque', 'coque', (0, 0, 0), 76, fromE((10, 40, 20)), 'p_coque_azur', .29, 2, den=1, arete=0)
    B('eclair', None, (0, 0, 0)); [M.box(f'eclair_{j}', 'eclair', (150, 150, 0), (0, 0, 0), (I3, ry(90), rx(90))[j], ('p_lueur_or_', 'p_lueur_azur', 'p_lueur_or_')[j], 'n', 1, rayons=11, dur=1.1) for j in range(3)]
    B('jets', None, (0, 0, 0)); M.etoile('jet', 'jets', 18, 12, 52, 20, 'p_azur', 5); M.etoile('jeta', 'jets', 12, 10, 38, 17, 'p_or_', 15, t=.2)
    B('onde', None, (0, 0, 0)); M.box('onde', 'onde', (150, 150, 0), (0, 0, 0), rx(90), 'p_onde_azur', 'n', 1); M.box('onde_b', 'onde', (104, 104, 0), (0, .8, 0), rx(90), 'p_onde_or_', 'n', 1)
    for i in range(14): y = 1-2*(i+.5)/14; a = 137.5*i; q = math.sqrt(1-y*y); d = V(q*math.sin(rad(a)), y, q*math.cos(rad(a))); o = f'plume_{i+1}'; B(o, None, tuple(d*14)); M.plume(o, o, d*8, d, np.cross(d, (.3, 1, .2)), 17, 6.4, False)
    for i in range(18): d = norm(r.normal(size=3)); o = f'braise_{i+1}'; B(o, None, tuple(d*10)); t = r.uniform(2, 4.4); M.box(o, o, (t, t, t), d*10, fromE(r.uniform(-40, 40, 3)), ('p_vif_azur', 'p_vif_or_')[i%2], 'nsewud', 3)
    return M
L6 = lambda n, k: [f'{n}_{i+1}' for i in range(k)]
def tour2(t, L_, i, n): return (t/L_+.618*i)%1
def file_f(t): g = G(t); L_ = .4; g.tourne('plume', 0, 0, 16*S_(t, L_)); flamboie(g, L6('flamme', 6), t, L_, 6, 14, .16, 1); return g.fin()
def fonce_p(t):
    g = G(t); L_ = .4; flamboie(g, L6('flamme', 14), t, L_, 5, 12, .14, 1); flamboie(g, L6('bec', 8), t, L_, 3, 5, .10, 1); [g.tourne(f'spirale_{h+1}', 0, 0, -360*t/L_) for h in range(3)]; k = 1+.05*S_(t, L_); g.taille('coque', k, k, 1); g.tourne('nez', 0, 0, 90*t/L_)
    for i in range(6): v = (t/L_+i/6)%1; n = f'plume_{i+1}'; g.bouge(n, 0, 0, 60*v-24); g.tourne(n, 0, 0, 0); g.taille(n, max(.02, sin(math.pi*v)))
    for i in range(14): v = tour2(t, L_, i, 14); a = 2.4*i; n = f'braise_{i+1}'; g.bouge(n, 20*sin(a), 20*cos(a), 76*v-26); g.taille(n, max(.02, sin(math.pi*v)))
    return g.fin()
def tourne_t(t):
    g = G(t); L_ = 1.; [g.tourne(f'nappe_{h+1}', 0, -(360 if h < 3 else 720)*t/L_, 0) for h in range(5)]; g.tourne('voile', 0, -180*t/L_, 0); flamboie(g, L6('flamme', 12), t, L_, 5, 12, .2, 2); g.tourne('sol', 0, -360*t/L_, 0)
    for i in range(9): g.tourne(f'plume_{i+1}', 0, -360*(2 if i < 4 else 1)*t/L_, 0); g.bouge(f'plume_{i+1}', 0, 4*S_(t, L_, 1, i), 0)
    for i in range(16): v = tour2(t, L_, i, 16); n = f'braise_{i+1}'; q = 14+34*v; a = -9*v-2.4*i; g.bouge(n, q*sin(a), 112*v, q*cos(a)); g.taille(n, max(.02, sin(math.pi*v)**.7))
    return g.fin()
def liees(g, t, L_):
    flamboie(g, L6('flamme', 6), t, L_, 5, 12, .16, 2); flamboie(g, L6('feu', 12), t, L_, 5, 12, .16, 2); k = 1+.04*S_(t, L_, 2); g.taille('voile', k)
    for i in range(8): v = tour2(t, L_, i, 8); n = f'braise_{i+1}'; a = 2.4*i; g.bouge(n, 13*sin(a), 30*v, 13*cos(a)); g.taille(n, max(.02, sin(math.pi*v)))
def prend_c(t):
    g = G(t); u = snap(t/.2); w = snap((t-.14)/.2); L_ = 1.; liees(g, t, L_); [g.taille(f'chaine_{i+1}', max(.02, u)) for i in range(4)]; [g.taille(f'ancre_{i+1}', max(.02, snap(t/.1))) for i in range(4)]
    for h in range(2): k = max(.02, w*(1.9-.9*w)); g.taille(f'boucle_{h+1}', k, max(.02, w), k); g.tourne(f'boucle_{h+1}', 0, (1-w)*150*(1-2*h), 0)
    g.taille('sceau', max(.02, snap((t-.26)/.12)*(1.5-.5*snap((t-.28)/.12)))); return g.fin()
def tient_c(t):
    g = G(t); L_ = 1.; liees(g, t, L_); [g.tourne(f'boucle_{h+1}', 0, 3*S_(t, L_, 2, h), 1.4*S_(t, L_, 3, 2*h)) for h in range(2)]; [g.tourne(f'chaine_{i+1}', 1.2*S_(t, L_, 3, i), 0, 1.2*S_(t, L_, 2, i)) for i in range(4)]; g.taille('sceau', 1+.08*S_(t, L_, 2)); return g.fin()
def soigne(t):
    g = G(t); L_ = 2.; g.tourne('cercle', 0, 22.5*2*t/L_, 0); flamboie(g, L6('flamme', 20), t, L_, 4, 10, .24, 4); g.tourne('voile', 0, -22.5*2*t/L_, 0); g.taille('voile', 1, 1+.12*S_(t, L_, 2), 1)
    for i in range(8): v = (t/L_+i/8)%1; n = f'plume_{i+1}'; g.bouge(n, 0, 46*v, 0); g.tourne(n, 0, 200*v, 14*sin(9*v)); g.taille(n, max(.02, sin(math.pi*v)**.6))
    for i in range(14): v = tour2(t, L_, i, 14); n = f'braise_{i+1}'; g.bouge(n, 3*sin(7*v+i), 40*v, 3*cos(7*v+i)); g.taille(n, max(.02, sin(math.pi*v)))
    return g.fin()
def couve(t):
    g = G(t); L_ = 1.; k = 1+.035*(S_(t, L_)+.5*S_(t, L_, 2, 1)); g.taille('oeuf', k, 1+.02*S_(t, L_, 1, 1), k); g.taille('coque', 1+.05*S_(t, L_, 1, 1)); g.taille('halo', 1+.12*S_(t, L_, 1, .5)); flamboie(g, L6('flamme', 12), t, L_, 5, 12, .2, 2); [g.tourne(f'spirale_{h+1}', 0, -360*t/L_, 0) for h in range(2)]
    for j in range(6): [g.tourne(f'plume_{j+1}_{i+1}', *(2.6*S_(t, L_, 1, .8*j)*V(math.cos(rad(360*(i+.5*(j%2))/N)), 0, math.sin(rad(360*(i+.5*(j%2))/N))))) for N in ((5, 8, 10, 11, 10, 7)[j],) for i in range(N)]
    for i in range(12): v = tour2(t, L_, i, 12); n = f'braise_{i+1}'; a = 2.4*i-3*v; g.bouge(n, 28*sin(a), 62*v, 28*cos(a)); g.taille(n, max(.02, sin(math.pi*v)))
    return g.fin()
def bat(g, t, L_, amp, k=1):
    for c, s_ in (('d', 1), ('g', -1)): g.tourne(f'aile_{c}', 0, 0, s_*amp*S_(t, L_, k)); g.tourne(f'avant_{c}', 0, 0, s_*amp*.7*S_(t, L_, k, -.9)); flamboie(g, [f'penne_{c}{i+1}' for i in range(13)], t, L_, 1.6, 4, .10, 2*k); flamboie(g, [f'duvet_{c}{i+1}' for i in range(6)], t, L_, 5, 12, .2, 2*k)
    flamboie(g, L6('huppe', 5), t, L_, 4, 10, .16, 2*k); [g.tourne(f'queue_{i+1}', 6*S_(t, L_, k, -i), 5*S_(t, L_, k, i), 0) for i in range(5)]
def plane(t): g = G(t); L_ = .8; bat(g, t, L_, 24); g.bouge('corps', 0, -2.4*S_(t, L_), 0); return g.fin()
def jaillit(t):
    g = G(t); u = snap(t/.5); bat(g, t, 1.6, 16); f = 62*(1-u)-10*sm(.5, 1.6, t); [(g.tourne(f'aile_{c}', 0, 0, s_*(f+16*S_(t, 1.6))), g.tourne(f'avant_{c}', 0, 0, s_*f*.6)) for c, s_ in (('d', 1), ('g', -1))]; g.taille('corps', max(.02, .15+.85*u)); return g.fin()
def explose_n(t):
    g = G(t); L_ = 1.; u = t/L_; fin = 1-sm(.62, 1., t); g.taille('boule', max(.02, 1.5*snap(t/.14)*(1-sm(.24, .6, t)))); g.taille('coque', max(.02, (.2+1.*snap(t/.5))*(1-sm(.5, .86, t)))); g.taille('eclair', max(.02, 1.2*snap(t/.08)*(1-sm(.14, .5, t)))); g.taille('jets', max(.02, (.25+.95*snap(t/.34))*(1-sm(.5, .92, t)))); k = max(.02, (.12+.98*snap(u*1.3))*fin); g.taille('onde', k, 1, k); g.tourne('onde', 0, 160*u, 0); R_ = np.random.RandomState(12)
    for i in range(14): y = 1-2*(i+.5)/14; a = 137.5*i; q = math.sqrt(1-y*y); d = V(q*math.sin(rad(a)), y, q*math.cos(rad(a))); n = f'plume_{i+1}'; g.bouge(n, *(d*52*snap(u*1.1)-V(0, 16*u*u, 0))); g.taille(n, max(.02, snap(t/.12)*fin)); g.tourne(n, 30*u*sin(i), 0, 30*u*cos(i))
    for i in range(18): d = norm(R_.normal(size=3)); R_.uniform(2, 4.4); R_.uniform(-40, 40, 3); q = 1-(1-u)**2; n = f'braise_{i+1}'; g.bouge(n, *(d*56*q-V(0, 34*u*u, 0))); g.tourne(n, 400*t, 300*t, 0); g.taille(n, max(.02, fin))
    return g.fin()
MODELES = dict(phoenix_feather=(plume_, 256, anim(file=(.4, True, file_f, 20)), CLAIR), phoenix_dive=(pique, 1024, anim(fonce=(.4, True, fonce_p, 20)), CLAIR), phoenix_twister=(tornade, 1024, anim(tourne=(1., True, tourne_t, 12)), CLAIR), phoenix_chains=(chaines, 512, anim(prend=(.45, False, prend_c, 20), tient=(1., True, tient_c, 12)), CLAIR), phoenix_life=(vie, 1024, anim(soigne=(2., True, soigne, 10)), CLAIR),
    phoenix_egg=(cocon, 1024, anim(couve=(1., True, couve, 12)), CLAIR), phoenix_bird=(oiseau, 1024, anim(vole=(.8, True, plane, 15), jaillit=(1.6, False, jaillit, 15)), CLAIR), phoenix_nova=(nova, 1024, anim(explose=(1., False, explose_n, 20)), CLAIR))
