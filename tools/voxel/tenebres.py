"""Les tenebres de Barbe Noire : le tourbillon qui aspire, le trou noir au sol et ses griffes, les cometes noires, l'eruption, le poing."""
from elements import *
TEB = hx('020103 05020a 0b0513 150926 271140 5a2a8c b47ce8')
Y.update(z_flamme=(TEB, .86, 'plan'), z_filet=(TEB, .84, 'filet'), z_brume=(TEN, .30, 'coque'), z_lueur=(TEN, .72, 'lueur'), z_vif=(TEN, 1, 'vif'), z_pierre=(TEN, 1, 'os'))
pg.ALPHA |= {'z_flamme', 'z_filet', 'z_lueur'}; pg.NOSOLID |= {'z_flamme', 'z_filet', 'z_brume', 'z_lueur', 'z_vif'}
def tourbillon():
    """le trou noir au bout de la main (il regarde -Z), l'entonnoir, et un troncon du flux (16 vers -Z) avec une bouffee"""
    M = E(); B = M.bone; r = RS(3); B('disque', None, (0, 0, 0)); M.box('disque', 'disque', (34, 34, 0), (0, 0, 0), I3, 'e_spirale', 'n', 4); B('disque_b', None, (0, 0, 2.4)); M.box('disque_b', 'disque_b', (26, 26, 0), (0, 0, 2.4), I3, 'e_spirale', 'n', 4, bras=3, coeur=.2); B('noyau', None, (0, 0, 0)); M.rond('noyau', 'noyau', (0, 0, .6), 7.4, I3, 'e_noir', .28, 2, t=-1.); M.box('halo', 'noyau', (44, 44, 0), (0, 0, 4), I3, 'z_lueur', 'n', 1, dur=1.6)
    for i in range(3): o = f'anneau_{i+1}'; z = -5-6.5*i; B(o, None, (0, 0, z)); M.box(o, o, (30+9*i, 30+9*i, 0), (0, 0, z), I3, 'z_anneau', 'n', 2)
    for i in range(12): a = 30*i; q = 13+4*(i%3); o = f'eclat_{i+1}'; c = V(q*math.sin(math.radians(a)), q*math.cos(math.radians(a)), -3*(i%4)); B(o, None, c); t = r.uniform(.8, 2.); M.box(o, o, (t, t, t), c, fromE(r.uniform(-50, 50, 3)), 'z_vif' if i%3 == 0 else 'e_noir', 'nsewud', 4)
    B('flux', None, (0, 0, 0))
    for h in range(3): P_ = [(q*math.sin(a), q*math.cos(a), -16*u) for u in np.linspace(0, 1, 7) for q, a in [(3.2, math.radians(120*h+360*u))]]; M.filet(f'flux_{h+1}', 'flux', P_, [3.8]*4 if h < 2 else [2., 2., 2., 2.], lambda m: V(m[0], m[1], .001), 'z_filet', 2.8, 3, croix=False, t=1.8 if h == 2 else 0)
    B('bouffee', None, (0, 0, 0)); M.rond('bouffee', 'bouffee', (0, 0, 0), 6, fromE((20, 30, 10)), 'e_noir', .27, 1); M.rond('bouffee_b', 'bouffee', (0, 0, 0), 8.6, fromE((50, 10, 30)), 'z_brume', .27, 1); return M
def trou():
    """le trou noir au sol (rayon 64), ses volutes, les bras griffus qui en sortent, des pierres avalees"""
    M = E(); B = M.bone; r = RS(7); B('sol', None, (0, .4, 0)); M.box('sol', 'sol', (128, 128, 0), (0, .5, 0), rx(90), 'e_spirale', 'n', 2, bras=5, coeur=.20, tour=7.); B('sol_b', None, (0, 1.4, 0)); M.box('sol_b', 'sol_b', (100, 100, 0), (0, 1.8, 0), rx(90), 'e_spirale', 'n', 1.5, bras=3, coeur=.16, tour=6.); B('oeil', None, (0, 0, 0)); M.box('oeil', 'oeil', (44, 44, 0), (0, 3, 0), rx(90), 'z_lueur', 'n', 1, rayons=5, dur=1.5)
    for i in range(7):
        o = f'bras_{i+1}'; B(o, None, (0, 0, 0)); h_ = (20, 27, 23, 31, 19, 25, 29)[i]; l = (1, -1)[i%2]; P_ = [(0, -2, 0), (2.6*l, h_*.34, 1.4), (-1.6*l, h_*.68, .4), (2.2*l, h_, -2.4)]; M.boudin(o, o, P_, [3.4, 2.7, 2.1, 1.7], 'e_noir', 3., 2, up=(0, 0, 1), den=3); m = o+'_main'; c = V(*P_[-1]); B(m, o, c); M.rond(m, m, c+V(0, 1.6, -.2), (6.2, 5, 3.4), I3, 'e_noir', .24, 1)
        for k in range(4): x = -3+2*k; M.boudin(f'{m}_d{k}', m, [c+V(x*.8, 3.4, 0), c+V(x*1.25, 7, -.6), c+V(x*1.15, 9.4, -3.4)], [1.1, .85, .3], 'e_noir', 2.2, 2, den=4, t=.6)
        M.boudin(f'{m}_p', m, [c+V(3*l, .8, 0), c+V(5.6*l, 3.2, -1), c+V(5.4*l, 6, -2.6)], [1.1, .8, .3], 'e_noir', 2.2, 2, den=4, t=.6); M.filet(o+'_brume', o, [(4*l, 0, 1), (5*l, h_*.4, 2), (2*l, h_*.8, 2)], [6, 5, .5], (0, 0, 1), 'z_filet', 5., 2, noyau=0)
    for i in range(10): a = 36*i; o = f'volute_{i+1}'; M.langue(o, None, [tuple(pol(a, 0, 58)), tuple(pol(a+10, 6, 60)), tuple(pol(a+6, 12, 57)), tuple(pol(a+20, 17+4*(i%2), 59))], [13, 14, 9, .4], pol(a, 0, 1), 'z_flamme', croix=.5, den=2, ep=.8)
    for i in range(12): o = f'pierre_{i+1}'; B(o, None, (0, 0, 0)); t = r.uniform(2, 4.6); M.rond(o, o, (0, 0, 0), V(1, .8, .9)*t, fromE(r.uniform(-50, 50, 3)), 'z_pierre', .2, 1, t=.6*(i%3)-2.6)
    return M
def cometes():
    """neuf boules noires et leur queue tournent autour du corps (rayon 21), entre deux anneaux"""
    M = E(); B = M.bone
    for i in range(9): a = 40*i; y = 8+9.4*(i%3); o = f'comete_{i+1}'; B(o, None, (0, 0, 0)); c = pol(a, y, 21); M.rond(o, o, c, 5.4, ry(-a+20), 'e_noir', .28, 1, t=.4); M.rond(o+'_g', o, c, 7.6, ry(-a+50), 'z_brume', .27, 1); M.filet(o+'_queue', o, [tuple(pol(a+d_, y-.03*d_, 21)) for d_ in range(6, 60, 9)], [5.4, 5, 4, 2.8, 1.6, .4], (0, 1, 0), 'z_filet', 4., 3)
    for j in range(2): o = f'cercle_{j+1}'; B(o, None, (0, 3+30*j, 0)); M.box(o, o, (52, 52, 0), (0, 3+30*j, 0), rx(90), 'z_anneau', 'n', 2)
    return M
def eruption():
    M = E(); B = M.bone; r = RS(5); B('noyau', None, (0, 0, 0)); M.rond('noyau', 'noyau', (0, 0, 0), 15, fromE((20, 30, 0)), 'e_noir', .28, 2); M.rond('noyau_b', 'noyau', (0, 0, 0), 20, I3, 'z_brume', .27, 1); [M.box(f'eclair_{j}', 'noyau', (74, 74, 0), (0, 0, 0), (I3, ry(90), rx(90))[j], 'z_lueur', 'n', 1, rayons=9, dur=1.2) for j in range(3)]
    B('jets', None, (0, 0, 0)); M.etoile('jet', 'jets', 18, 7, 52, 15, 'z_flamme', 4); B('onde', None, (0, -12, 0)); M.box('onde', 'onde', (120, 120, 0), (0, -12, 0), rx(90), 'e_spirale', 'n', 1, bras=6, coeur=.12, tour=5.)
    for v in range(4): o = f'gravat_{v+1}'; B(o, None, (0, 0, 0)); t = (6.4, 5, 7.4, 4.4)[v]; M.rond(o, o, (0, 0, 0), V(1, .8, .9)*t, fromE((20*v, 40*v, 10)), 'z_pierre' if v%2 else 'e_noir', .2, 1, t=-1.4 if v%2 else 0); M.box(o+'_f', o, (.7, t*.7, t*.95), (t*.16, 0, 0), fromE((20*v, 40*v, 34)), 'z_vif', 'ns', 3)
    return M
def poing_noir():
    M = E(); B = M.bone; B('poing', None, (0, 0, 0)); M.poing('poing', 'poing', 'e_noir'); B('spirale', None, (0, 0, 4)); M.box('spirale', 'spirale', (46, 46, 0), (0, 0, 5), I3, 'e_spirale', 'n', 3, coeur=.12); B('choc', None, (0, 0, -9)); M.box('choc', 'choc', (40, 40, 0), (0, 0, -12), I3, 'z_lueur', 'n', 1, rayons=8)
    for i in range(8): a = 45*i; d = V(math.sin(math.radians(a)), math.cos(math.radians(a)), 0); M.langue(f'flamme_{i+1}', 'poing', [tuple(d*6+V(0, 0, 2)), tuple(d*9.4+V(0, 0, 9)), tuple(d*8+V(0, 0, 18)), tuple(d*(11-4*(i%2))+V(0, 0, 30+5*(i%2)))], [7, 8, 5, .4], tuple(np.cross(d, (0, 0, 1))), 'z_flamme', croix=.6, den=2, ep=.6)
    return M
def aspire(t):
    g = G(t); L_ = .6; g.tourne('disque', 0, 0, 360*t/L_); g.tourne('disque_b', 0, 0, 720*t/L_); k = 1+.06*S_(t, L_, 2); g.taille('noyau', k)
    for i in range(3): v = (t/L_+i/3)%1; n = f'anneau_{i+1}'; g.bouge(n, 0, 0, 5+6.5*i-24*(1-v)); g.taille(n, max(.02, (.25+1.1*(1-v))*min(1, 5*v, 6*(1-v))))
    for i in range(12): v = (t/L_+.618*i)%1; n = f'eclat_{i+1}'; a = math.radians(30*i); q = 13+4*(i%3); a2 = a+3.2*v; g.bouge(n, q*(1.5*(1-v)*math.sin(a2)-math.sin(a)), q*(1.5*(1-v)*math.cos(a2)-math.cos(a)), 3*(i%4)-20*(1-v)); g.taille(n, max(.02, min(1, 5*v)*(1-.6*v))); g.tourne(n, 400*v, 300*v, 0)
    g.tourne('flux', 0, 0, -360*t/L_); g.tourne('bouffee', 360*t/L_, 360*t/L_, 0); return g.fin()
def engloutit(t):
    g = G(t); L_ = 2.; g.tourne('sol', 0, 360*t/L_, 0); g.tourne('sol_b', 0, 720*t/L_, 0); k = 1+.10*S_(t, L_, 3); g.taille('oeil', k, 1, k); flamboie(g, [f'volute_{i+1}' for i in range(10)], t, L_, 5, 12, .16, 3)
    for i in range(7): o = f'bras_{i+1}'; g.tourne(o, 12*S_(t, L_, 1, 1.7*i), 0, 14*S_(t, L_, 1, 2.3*i+1)); k = .72+.28*S_(t, L_, 1, 2.1*i); g.taille(o, 1, k, 1); g.tourne(o+'_main', 26*S_(t, L_, 2, i)-10, 0, 16*S_(t, L_, 1, i+.6))
    for i in range(12): v = (t/L_+.618*i)%1; n = f'pierre_{i+1}'; a = math.radians(77*i)+4.4*v; q = 58*(1-v)**.8+2; g.bouge(n, q*math.sin(a), 5+9*math.sin(math.pi*v)*(1-v)+2*(i%3), -q*math.cos(a)); g.tourne(n, 360*v, 360*v, 0); g.taille(n, max(.02, min(1, 6*v)*(1-v**3)))
    return g.fin()
def gravite(t):
    g = G(t); L_ = 1.; [(g.tourne(f'comete_{i+1}', 0, -360*t/L_, 0), g.bouge(f'comete_{i+1}', 0, 2*S_(t, L_, 1, 2.1*i), 0)) for i in range(9)]; [g.tourne(f'cercle_{j+1}', 6*S_(t, L_, 1, 2*j), (360 if j else -360)*t/L_, 6*S_(t, L_, 1, 2*j+1.5)) for j in range(2)]; return g.fin()
def recrache(t):
    g = G(t); u = t/.8; g.taille('noyau', max(.02, (1.25*snap(t/.10))*(1-sm(.18, .55, t)))); g.taille('jets', max(.02, (.3+.75*snap(t/.26))*(1-sm(.45, .8, t)))); g.tourne('jets', 0, 60*u, 0); k = max(.02, .2+.9*snap(u*1.1)); g.taille('onde', k*(1-sm(.6, .8, t)), 1, max(.02, k*(1-sm(.6, .8, t)))); g.tourne('onde', 0, 240*u, 0); [g.tourne(f'jet_{i+1}_b', 16*sin(8*u+i), 0, 16*cos(8*u+i)) for i in range(18)]; return g.fin()
def frappe_n(t):
    g = G(t); L_ = .5; g.tourne('spirale', 0, 0, 720*t/L_); flamboie(g, [f'flamme_{i+1}' for i in range(8)], t, L_, 5, 12, .12, 1); g.taille('choc', max(.02, 1.3*snap((t-.20)/.06)*(1-sm(.30, .46, t))) if t > .2 else .02); return g.fin()
# un anneau de tenebres : la matiere "cercle" des seismes, en violet
import seismes
Y.update(z_anneau=(TEN, .85, 'cercle')); pg.ALPHA |= {'z_anneau'}; pg.NOSOLID |= {'z_anneau'}
AVANT_T = pm.paint
def paint(b, f, X):
    if b.mat != 'z_anneau': return AVANT_T(b, f, X)
    R = TEN; U, W, w, h = X['U'], X['V'], X['w'], X['h']; x, y = (2*U-w)/w, (2*W-h)/h; r_ = np.hypot(x, y); an = np.arctan2(x, y); br = np.sin(3*an+1)*.5+np.sin(7*an)*.3; d = np.abs(r_-.86-.03*br); al = np.where(d < .025, .95, np.where(d < .075, .62, np.where((d < .13) & (np.sin(9*an+40*r_) > 0), .34, 0))); s = np.where(d < .025, 6.4, np.where(d < .075, 1., 3.4)); return rampe(R, s), al, np.ones(U.shape)
pm.paint = paint
MODELES = dict(dark_vortex=(tourbillon, 512, anim(aspire=(.6, True, aspire, 20)), CLAIR), dark_hole=(trou, 1024, anim(engloutit=(2., True, engloutit, 12)), CLAIR), dark_comets=(cometes, 512, anim(gravite=(1., True, gravite, 12)), CLAIR), dark_burst=(eruption, 1024, anim(recrache=(.8, False, recrache, 20)), CLAIR), dark_fist=(poing_noir, 512, anim(frappe=(.5, True, frappe_n, 20)), CLAIR))
