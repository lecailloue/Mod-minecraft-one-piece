"""La lame de glace d'Aokiji : le sabre de cristal qui pousse dans sa main nue, et l'arc de givre de chaque coup."""
from ressorts import *
import ressorts, glaces
from glaces import Gl
Y.update(v_corps=(GLA, .50, 'vapeur'), v_vif=(GLA, 1, 'vif'), v_filet=(GLA, .60, 'filet'), v_coque=(GLA, .16, 'coque'), v_lueur=(GLA, .55, 'lueur')); formes.range_('v_')
class Lg(Gl, R_): pass
def sabre():
    """la lame monte vers +Y, le poing en (0, 0, 0), le fil vers -Z : huit facettes, une ame blanche, un dos dentele, une garde de cristaux, une couche transparente"""
    M = Lg(); B = M.bone; r = RS(12); B('lame', None, (0, 0, 0)); N = 7; courbe_ = lambda y: -.0052*y*y
    for i in range(N):
        u = i/N; y = 4.5+3.6*i; w = 6.4-2.5*u; z = courbe_(y); F = rx(-.62*y*1.0*.9); M.box(f'corps_{i+1}', 'lame', (2.0-.5*u, 4.1, w*.66), (0, y, z+w*.10), F, 'e_cristal', 'nsewud', 4, t=.4*(i%2)-.9); M.box(f'ame_{i+1}', 'lame', (2.6-.7*u, 3.9, w*.24), (0, y, z+w*.18), F, 'e_glace', 'nsewud', 4, t=-.5); M.box(f'fil_{i+1}', 'lame', (1.0-.3*u, 4.2, w*.34), (0, y, z-w*.36), F, 'v_vif', 'nsewud', 4, t=.1)
        if i < N-1: M.cristal(f'dent_{i+1}', 'lame', (0, y+.6, z+w*.36), (0, .95, .8), 4.6-.3*i, 1.6-.08*i, coeur=False, den=4, t=.3)
    y = 4.5+3.6*N-1.4; M.cristal('pointe', 'lame', (0, y-1.4, courbe_(y)-.1), (0, 1, -.42), 8.6, 3.0, den=4, t=-.2); M.box('fil_p', 'lame', (.8, 5.4, 1.2), (0, y+1, courbe_(y)-1.9), rx(-26), 'v_vif', 'nsewud', 4, t=.4)
    M.rond('coque', 'lame', (0, 16.5, -1.6), (5.2, 31, 10.4), rx(-9), 'v_coque', .28, 1, den=2, arete=0); M.box('lueur', 'lame', (26, 44, 0), (0, 17, -1.6), ry(90), 'v_lueur', 'n', 1, dur=2.1, t=-1.)
    B('garde', None, (0, 0, 0)); M.rond('poing', 'garde', (0, -.6, 0), (6.4, 6.2, 6.4), ry(22), 'e_bloc', .22, 1, den=3)
    for i in range(9): a = 40*i+10; q = V(math.sin(math.radians(a)), 0, math.cos(math.radians(a))); M.cristal(f'garde_{i+1}', 'garde', q*2.4+V(0, 1.4, 0), q*(1.0 if i%2 else .75)+V(0, -.55 if i%3 else .7, 0), 7.4 if i%2 else 5.4, 2.2, coeur=i%3 == 0, tours=20*i, den=4)
    for h in range(2): o = f'givre_{h+1}'; B(o, None, (0, 0, 0)); M.filet(o, o, [((4.6-1.6*u)*math.sin(math.radians(180*h+430*u)), 4+27*u, (4.6-1.6*u)*math.cos(math.radians(180*h+430*u))+courbe_(4+27*u)) for u in np.linspace(0, 1, 11)], [.3, 1.8, 2.6, 2.4, 1.4, .3], lambda m: V(m[0], .001, m[2]), 'v_filet', 5., 3, croix=False)
    for i in range(10): o = f'flocon_{i+1}'; B(o, None, (0, 0, 0)); q = .7+.35*(i%3); M.box(o, o, (q, q, q), (0, 0, 0), fromE((31*i, 47*i, 20*i)), 'v_vif', 'nsewud', 4, t=.3)
    return M
def arc():
    """l'arc de givre d'un coup, autour du joueur (rayon 27, vers -Z) : un croissant transparent au fil blanc, des eclats de cristal et des flocons"""
    M = Lg(); B = M.bone; r = RS(5); B('arc', None, (0, 0, 0)); M.croissant('arc', 'arc', 27, 1.4, 9, 'v_corps', 'v_vif', 'v_filet', 124, (0, 0, 0), I3, 4.4, 3)
    for i in range(11): a = math.radians(-54+10.8*i); d = V(math.sin(a), 0, -math.cos(a)); o = f'eclat_{i+1}'; c = d*25; B(o, None, c); M.cristal(o, o, c, d+V(0, r.uniform(-.5, .5), 0)+V(-d[2], 0, d[0])*.6, r.uniform(4.5, 8.5), r.uniform(1.4, 2.2), coeur=False, tours=30*i, den=4)
    for i in range(14): a = math.radians(-62+124*(i+.5)/14); o = f'flocon_{i+1}'; c = V(24*math.sin(a), r.uniform(-3, 3), -24*math.cos(a)); B(o, None, c); q = r.uniform(.8, 1.9); M.box(o, o, (q, q, q), c, fromE(r.uniform(-50, 50, 3)), 'v_vif', 'nsewud', 4, t=.6)
    return M
un = lambda q: min(1., max(0., q)); vu = lambda k: max(.02, k)
def pousse(t):
    """elle pousse du poing en un quart de seconde"""
    g = G(t); u = un(t/.18); k = 1-(1-u)**3; g.taille('lame', vu(.4+.6*k), vu(k*(1.12-.12*un((t-.16)/.1))), vu(.4+.6*k)); g.taille('garde', vu(snap(un(t/.1))*(1.25-.25*un((t-.08)/.12))))
    for h in range(2): g.taille(f'givre_{h+1}', vu(k)); g.tourne(f'givre_{h+1}', 0, 900*t, 0)
    for i in range(10): v = un(t/.28); a = 2.4*i; g.bouge(f'flocon_{i+1}', 9*v*sin(a), 3+30*v*((i*3)%10)/10, 9*v*cos(a)); g.taille(f'flocon_{i+1}', vu(1.5*sin(math.pi*v)))
    return g.fin()
def luit(t):
    g = G(t); L_ = 1.2; [g.tourne(f'givre_{h+1}', 0, 360*t/L_, 0) for h in range(2)]; g.taille('garde', 1+.02*S_(t, L_, 2))
    for i in range(10): v = (t/L_+.618*i)%1; a = 2.4*i+3*v; q = 3+3.4*v; g.bouge(f'flocon_{i+1}', q*sin(a), 8+20*((i*7)%10)/10-8*v, q*cos(a)); g.tourne(f'flocon_{i+1}', 300*v, 200*v, 0); g.taille(f'flocon_{i+1}', vu(sin(math.pi*v)))
    return g.fin()
def fend(t):
    """le croissant balaie de droite a gauche, puis s'effile et se brise"""
    g = G(t); u = un(t/.12); s_ = 1-sm(.14, .30, t); g.tourne('arc', 0, -46+62*snap(u), 0); g.taille('arc', vu(.86+.14*snap(u)), vu(s_), vu((.55+.5*snap(u))*(.72+.28*s_)))
    if t > .30: g.taille('arc', .02)
    for i in range(11): a = math.radians(-54+10.8*i); b = un((t-.04-.012*(10-i))/.30); g.bouge(f'eclat_{i+1}', 9*b*math.sin(a), -9*b*b, -9*b*math.cos(a)); g.tourne(f'eclat_{i+1}', 160*b, 90*b, 0); g.taille(f'eclat_{i+1}', vu(snap(un(b*5))*(1-sm(.5, 1., b))))
    for i in range(14): a = math.radians(-62+124*(i+.5)/14); b = un((t-.03-.010*(13-i))/.34); g.bouge(f'flocon_{i+1}', 13*b*math.sin(a), 3*b-12*b*b, -13*b*math.cos(a)); g.tourne(f'flocon_{i+1}', 400*b, 300*b, 0); g.taille(f'flocon_{i+1}', vu(snap(un(b*5))*(1-sm(.6, 1., b))))
    return g.fin()
MODELES = dict(ice_saber=(sabre, 512, anim(pousse=(.3, False, pousse, 30), luit=(1.2, True, luit, 12)), CLAIR), ice_slash=(arc, 512, anim(fend=(.4, False, fend, 40)), CLAIR))
