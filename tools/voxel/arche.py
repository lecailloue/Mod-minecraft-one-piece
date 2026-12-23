"""L'arche d'or d'Ener (echelle 4 : 1 unite = un quart de bloc). Memes places que l'ancienne : pont a la hauteur 0, 100 blocs de long, proue vers -Z."""
from foudre import *
HL, HW = 200., 48.
def large(z):
    """demi-largeur du pont (comme MaximEntity.halfWidth) ; z negatif : vers la proue"""
    t = max(-1, min(1, -z/HL)); return HW*(1-t**2.2)**.8 if t >= 0 else HW*(1-.45*(-t)**3)
def flanc(z, a):
    """point de la coque : a = 0 au ras du pont, 90 a la quille"""
    a = math.radians(a); t = abs(z)/HL; return np.array([max(0, math.cos(a))**.7*large(z), -math.sin(a)*(40-30*t**3)-1.1, z])
def arche():
    M = E(); B = M.bone; r = RS(2); I3 = np.eye(3); c = lambda n, b, q, sz, mat, e=(0, 0, 0), den=2, **p: M.c(n, b, q, sz, mat, e=e, den=den, **p); B('arche', None, (0, 0, 0)); B('coque', 'arche', (0, 0, 0)); B('pont', 'arche', (0, 0, 0)); B('greement', 'arche', (0, 0, 0)); B('chateau', 'arche', (0, 0, 152)); B('proue', 'arche', (0, 0, -180)); K_ = 'coque'
    Zs = np.linspace(-196, 196, 25); AN_ = (0, 17, 37, 60, 90)
    for s_ in (1, -1):                                                  # bordes rivetes, en quatre rangs qui se recouvrent
        for i, (z0, z1) in enumerate(zip(Zs, Zs[1:])):
            zc = (z0+z1)/2
            for k in range(4):
                P0 = (flanc(z0, AN_[k])+flanc(z1, AN_[k]))/2; P1 = (flanc(z0, AN_[k+1])+flanc(z1, AN_[k+1]))/2; T_ = flanc(z1, AN_[k]*.5+AN_[k+1]*.5)-flanc(z0, AN_[k]*.5+AN_[k+1]*.5); y = P0-P1; Z = norm(T_); X = norm(np.cross(y, Z)); Y = np.cross(Z, X); R = np.stack([X, Y, Z], 1)@MX if 0 else np.stack([X, Y, Z], 1); m = (P0+P1)/2+X*(1.6-.5*k)*(1 if X[0] > 0 or k == 3 else -1)*1.; S_ = np.diag([s_, 1, 1]); n = f'borde{i+1}_{k+1}_{"d" if s_ > 0 else "g"}'
                b = M.box(n, K_, (3.4, np.linalg.norm(y)+2.2, np.linalg.norm(T_)+.6), S_@m, S_@R@S_, ('or_', 'or_s', 'or_', 'or_b')[(k+i)%4 if (i*5+k)%3 else 0], 'nsewud', 2, lt=r.uniform(-.2, .4))
                if k in (1, 2) and i%2 == k-1 and 1 < i < 23: M.hexa(n+'_boulon', K_, S_@(m+X*1.7*(1 if X[0] > 0 else -1)), vers(S_@(X*(1 if X[0] > 0 else -1))), 2.6, 1.6, 'or_', 'or_s')
            a, d = [np.array([s_*(large(z)+1.2), 0.2, z]) for z in (z0, z1)]; M.bar(f'lisse{i+1}_{s_}', K_, a, d, 5, 4.4, 'or_', ext=1, den=2, lt=.5); a, d = [np.diag([s_, 1, 1])@(flanc(z, 38)+np.array([2.2, 0, 0])) for z in (z0, z1)]; M.bar(f'ceinture{i+1}_{s_}', K_, a, d, 3, 3.4, 'or_s', ext=1, den=2, lt=.8)
            h = lambda z: 7+17*(abs(z)/HL)**4; a, d = [np.array([s_*(large(z)-.5), h(z), z]) for z in (z0, z1)]; M.bar(f'main_courante{i+1}_{s_}', 'pont', a, d, 2.2, 2, 'or_', ext=.6, den=2, lt=.8); c(f'balustre{i+1}_{s_}', 'pont', (a[0], h(z0)/2, z0), (1.8, h(z0), 1.8), 'or_s', lt=.4); c(f'balustre_b{i+1}_{s_}', 'pont', (a[0], h(z0)+1.8, z0), (3, 3, 3), 'or_', e=(0, 45, 0), lt=.8)
            if 3 <= i <= 21 and i%2: q = np.diag([s_, 1, 1])@(flanc(zc, 27)+np.array([2.6, 0, 0])); F = vers((s_, .12, 0)); M.bague(f'hublot{i+1}_{s_}', K_, q, F, 8, 4.6, 1.5, 2.6, 'or_', lt=.6); M.galette(f'hublot_feu{i+1}_{s_}', K_, q, F, 6, 3.2, 1.4, 'e_vio', lv=6)
    for i, (z0, z1) in enumerate(zip(Zs, Zs[1:])):
        w = min(large(z0), large(z1)); zc = (z0+z1)/2; l = z1-z0+.3; w > 14 and c(f'pont{i+1}', 'pont', (0, -1.1, zc), (2*w*.66, 2.2, l), 'bois', lt=.9); w > 3 and c(f'pont_bord{i+1}', 'pont', (0, -1.6, zc), (2*w, 2.6, l), 'or_', dk=.1); M.bar(f'quille{i+1}', K_, flanc(z0, 90)-[0, 1.4, 0], flanc(z1, 90)-[0, 1.4, 0], 6, 5, 'or_s', ext=1, den=2, dk=.4)
        if w > 20 and i%3 == 1: c(f'traverse{i+1}', 'pont', (0, -.7, zc), (2*w*.7, 2, 2.4), 'or_', lt=.5)
    c('tableau', K_, (0, -7.4, 197), (2*large(196)*.92, 14, 5), 'or_s'); c('tableau_b', K_, (0, -17, 196), (2*large(196)*.62, 9, 5), 'or_s', dk=.4)
    # proue : col recourbe, un tambour soleil au bout, volutes
    M.effile('col', 'proue', [(0, -10, -176), (0, -2, -206), (0, 16, -226), (0, 42, -222), (0, 60, -206)], 9.6, 3.6, 'or_', 6.4, ); o = np.array([0, 66., -207.]); F = vers((0, .12, -1)); M.tambour('soleil', 'proue', o, F, 15, 9)
    for k in range(12): Q = F@rz(30*k+15); M.pic(f'soleil_rayon{k+1}', 'proue', o+Q@np.array([0, 17, 0]), Q, 7, 11 if k%2 else 16, 'o_spk', 'or_')
    for s_ in (1, -1): M.effile(f'volute_av{s_}', 'proue', [(8*s_, 0, -178), (30*s_, 6, -204), (36*s_, 24, -200), (22*s_, 34, -178)], 4.6, 1., 'or_', 5); M.effile(f'volute_ar{s_}', 'chateau', [(28*s_, 0, 184), (46*s_, 14, 204), (44*s_, 42, 214), (22*s_, 62, 200)], 5.6, 1.2, 'or_', 5.4)
    # chateau de poupe : trois etages a huit pans, un dome
    for k, (w, h, y) in enumerate(((32, 18, 0), (24, 16, 18), (16, 14, 34))):
        o = np.array([0, y, 152.]); M.galette(f'etage{k+1}', 'chateau', o+[0, h/2, 0], UP, 8, w, h, 'or_s', lt=.2); M.bague(f'corniche{k+1}', 'chateau', o+[0, h-.6, 0], UP, 8, w*1.14, w*.2, 3.4, 'or_', a0=0, lt=.6); M.bague(f'plinthe{k+1}', 'chateau', o+[0, 1.4, 0], UP, 8, w*1.07, w*.12, 2.8, 'or_', lt=.2)
        for i in range(8): v = np.array([math.sin(math.radians(45*i+22.5)), 0, math.cos(math.radians(45*i+22.5))]); c(f'colonne{k+1}_{i+1}', 'chateau', o+v*w*1.10+[0, h/2, 0], (3, h-2, 3), 'or_', e=(0, 45*i+22.5, 0), lt=.5); v = ry(45*i)@np.array([0, 0, 1.]); M.box(f'fenetre{k+1}_{i+1}', 'chateau', (w*.24, h*.42, 1.2), o+v*(w+.4)+[0, h*.52, 0], ry(45*i), 'e_vio', 'nsewud', 2, lv=5.8)
    for k in range(5): M.galette(f'dome{k+1}', 'chateau', (0, 49.4+3.*k, 152), UP@rz(11*k), 8, (13.4, 12.4, 10.4, 7.4, 3.8)[k], 3.2, 'or_', lt=.2*k)
    M.pic('fleche', 'chateau', (0, 63, 152), I3, 7, 26, 'o_spk', 'or_'); M.bague('fleche_anneau', 'chateau', (0, 70, 152), UP, 8, 6.4, 1.6, 1.8, 'or_', lt=.8)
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
    for i in range(11):
        z = 120-24*i; n = f'rame_{i+1}_right'; o = np.array([large(z)-3, -20, z]); M.bone2(n, 'arche', o); i0 = len(M.boxes); M.bar(n+'_manche', n, o, o+[20, -4, 0], 2, 2, 'or_s', den=2, lt=.4); M.bar(n+'_pale', n, o+[17, -3.4, 0], o+[33, -9.6, 0], 7, 1.6, 'or_', up=(0, 1, 0), den=2, lt=.2); M.bar(n+'_bout', n, o+[32, -9.2, 0], o+[37, -11.6, 0], 4.4, 1.4, 'or_', up=(0, 1, 0), den=2, lt=.8); M.hexa(n+'_tolet', K_, o+[2.6, 0, 0], ry(90), 3.4, 1.6, 'or_', 'or_s'); M.mirror(i0)
    M.bone2('aile_right', 'arche', (47, -4, -40)); i0 = len(M.boxes); A = 'aile_right'; o = np.array([47., -4, -40]); os_ = courbe([(0, 0, 0), (9, 34, -3), (15, 54, 14), (18, 58, 44), (19, 54, 78), (20, 46, 104)]); I = M.effile('aile_os_right', A, [o+p for p in ((0, 0, 0), (9, 34, -3), (15, 54, 14), (18, 58, 44), (19, 54, 78), (20, 46, 104))], 5., 1.4, 'or_', 6.)
    for k in range(13):
        q = os_[int((.16+.84*k/12)*(len(os_)-1))]+o; L = 24+3.6*k-1.1*max(0, k-8)**2; D = norm([.10, -.92+.055*k, .30+.055*k]); R = frame_zy(-D, (1, 0, 0)); w = 9.6; x = .5*(k%2)
        for j, (a, l, wj) in enumerate(((0, .5, 1.), (.46, .34, .86), (.76, .26, .56))): M.box(f"plume{k+1}_{chr(97+j)}_right", A, (wj*w, 1.5-.2*j, L*l), q+[x+.35*j, 0, 0]+D*L*(a+l/2), R, ('or_', 'toile')[k%2] if j < 2 else 'or_', 'nsewud', 2, lt=.3*j+.2)
        M.box(f'plume{k+1}_rachis_right', A, (1.3, 2.6, L*.9), q+[x, 0, 0]+D*L*.46, R, 'or_s', 'nsewud', 2, lt=.8)
        k%3 == 0 and M.hexa(f'aile_boulon{k}_right', A, q+[2, 0, 0], ry(90), 2.8, 2, 'or_', 'or_s')
    M.mirror(i0)
    # socle du coeur d'energie : gradins, quatre cornes et leurs tambours
    for k, (w, h, y) in enumerate(((25, 4, 0), (20.5, 4, 3.6), (13, 3.4, 7))): M.galette(f'socle{k+1}', 'pont', (0, y+h/2, -16), UP@rz(22.5*k), 8, w, h, ('or_s', 'or_', 'or_s')[k], lt=.3); M.bague(f'socle_fil{k+1}', 'pont', (0, y+h, -16), UP@rz(22.5*k), 8, w*.96, 1.4, 1, 'e_vio', lv=6)
    for i in range(4): v = ry(90*i+45)@np.array([0, 0, 1.]); o = np.array([0, 0, -16.]); M.effile(f'pylone{i+1}', 'pont', [o+v*28, o+v*38+[0, 20, 0], o+v*35+[0, 44, 0], o+v*15+[0, 62, 0]], 4.6, 1.1, 'or_', 4.6); M.tambour(f'pylone_tambour{i+1}', 'pont', o+v*41+[0, 27, 0], ry(90*i+45), 7.4, 5)
    for b in M.boxes:
        if max(b.size) > 7 and b.den > 2: b.den = 2
    return M
def vogue(t):
    g = G(t); w = pi2*t/4
    for k in range(5): g.tourne(f'helice_{k+1}', 0, 360*(8 if k < 3 else 10)*t/4*(-1)**k, 0)
    for i in range(11):
        a = 2*w-.5*i
        for d, s_ in D2: g.tourne(f'rame_{i+1}_{d}', 0, 17*cos(a)*s_, 15*sin(a)*s_)
    for d, s_ in D2: g.tourne(f'aile_{d}', 0, 3*s_*sin(w-.8), -(5+8*sin(w))*s_)
    return g.fin()
MODELES = dict(maxim_ark=(arche, 2048, lambda: dict(vogue=anime(4., True, vogue, 30))))
