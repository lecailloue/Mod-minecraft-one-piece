"""Le gardien du dernier roi : un colosse de marbre en armure de bronze, un cristal dans la poitrine, son trident, son bouclier au laurier.
Chaque os est taille a part (atelier.py) autour de son articulation ; l'unite vaut un seizieme de bloc, le devant est vers z +. client/GardienRenderer les assemble et les anime.
Usage : python3 tools/vege/gardien.py [vue]"""
import json, os, struct, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sculptures as SC
from sculptures import *
M, MB, CR, BR, PA, DO, OR, EB = "sc_marbre_l", "sc_marbre_b", "sc_creux", "sc_bronze", "sc_patine", "sc_dore", "sc_or", "sc_ebene"
OS = {}   # nom -> (parent, articulation dans le repere du parent, fonction)
def os_(nom, parent, x, y, z):
    def f(g): OS[nom] = (parent, (x, y, z), g); S["gardien_"+nom] = dict(f=g, fr="", en="", fin=5.); return g
    return f
ov = lambda y, rx, rz, z=0., x=0., n=12, e=2.5: anneau(y, x, z, rx, rz, n, e, t0=np.pi/n)
def lanieres(b, y0, L, n, rx, rz, mat, bout, l=2.6, a0=0.):
    """Les lanieres d'un ceinturon, qui pendent tout autour."""
    r = rg(f"lanieres{n}{L}")
    for i in range(n):
        t = 2*np.pi*i/n+a0; o = A_(np.cos(t)*rx, 0, np.sin(t)*rz); d = unit(A_(np.cos(t)/rx, 0, np.sin(t)/rz)); k = L*r.uniform(.88, 1.05); a, c = o+A_(0, y0, 0), o*1.13+A_(0, y0-k, 0)
        b.latte(a, c, l, .9, d, mat, .2, c=r.uniform(.9, 1.08)); b.latte(c+A_(0, 2.6, 0)-(c-a)*0, c-A_(0, .5, 0), l+.5, 1.4, d, bout, .25)
@os_("bassin", None, 0, 48, 0)
def bassin(b):
    b.nappe([ov(-5, 7.6, 5.6), ov(-2, 9.6, 6.8), ov(3, 9.4, 6.6)], M, bas=M, haut=M)
    lanieres(b, .5, 14.5, 18, 11.6, 8.6, "sc_etoffe", DO, 3.2); lanieres(b, 1.5, 9.5, 16, 12.0, 9.0, "sc_bois", BR, 3.4, .2)
    b.nappe([ov(.2, 10.9, 8.0), ov(.8, 11.6, 8.7), ov(3.4, 11.6, 8.7), ov(4.0, 10.9, 8.0)], DO, bas=DO, haut=DO)
    for i in range(10): t = 2*np.pi*(i+.5)/10; b.pose(rot(ay=-np.degrees(t)+90), (np.cos(t)*11.3, 2.1, np.sin(t)*8.5)); b.boite((-1.1, -1.1, -.4), (1.1, 1.1, .9), OR, rot(az=45), None, .3)
    b.pose(); b.boite((-3.4, -1.2, 8.1), (3.4, 5.2, 10.2), OR, bis=.6); b.motif(["..#..", ".##..", ".##.#", "####.", "##.##", ".###."], (-1.6, 4.0, 10.2), (1, 0, 0), (0, 1, 0), .64, .3, EB, cote=DO)
    b.latte((0, .4, 9.3), (0, -15.5, 10.2), 5.4, .8, (0, .1, 1), "sc_etoffe", .15); [b.latte((sg*2.5, .4, 9.6), (sg*2.5, -15.7, 10.5), .7, .9, (0, .1, 1), DO) for sg in (-1, 1)]; b.latte((0, -13.8, 10.2), (0, -16.4, 10.4), 6.0, 1.3, (0, .1, 1), DO, .2)
    b.motif(CLE, (-1.75, -8.4, 10.55), (1, 0, 0), (0, 1, 0), .5, .2, OR)
@os_("torse", "bassin", 0, 3, 0)
def torse(b):
    b.nappe([ov(-1, 9.0, 6.4), ov(5, 9.2, 6.6, .3), ov(11, 11.6, 7.8, .4), ov(17, 13.4, 8.6, .4), ov(23, 13.6, 8.0, 0), ov(27, 10.4, 6.6, -.4), ov(29.5, 6.2, 5.0, -.6)], BR, bas=BR, haut=M)
    for sg in (1, -1):   # la cuirasse : les pectoraux, les cotes, le dos
        dome(b, (sg*5.6, 18.2, 7.6), (sg*.28, .14, 1), (1, .10*sg, 0), 5.4, 4.6, 2.0, BR, 10, 3.0, 3, ((1., .3), (.84, .8), (.5, 1.)))
        [dome(b, (sg*2.9, 11.2-4.3*k, 7.5-.45*k), (sg*.16, 0, 1), (1, 0, 0), 2.6, 1.9, .95, BR, 8, 4.5, 2, ((1., .3), (.8, 1.))) for k in range(3)]
        [b.latte((sg*7.0, 13.6-3.0*k, 7.2-.3*k), (sg*10.6, 12.2-3.0*k, 3.6), 1.7, 1.5, (sg*.7, 0, 1), BR, .4) for k in range(3)]
        dome(b, (sg*5.6, 18, -7.4), (sg*.25, .1, -1), (1, 0, 0), 5.4, 5.6, 1.5, BR, 8, 3., 3); b.latte((sg*7.2, 26.6, 5.6), (sg*7.8, 27.2, -5.4), 4.2, 1.6, (0, 1, 0), DO, .4, OR); b.boite((sg*7.4-1.7, 23.2, 6.6), (sg*7.4+1.7, 26.6, 8.6), OR, rot(ax=-18), None, .5)
    b.nappe([ov(24.6, 9.6, 7.6, .2), ov(26.4, 9.4, 7.4, 0), ov(29.0, 6.6, 5.5, -.5), ov(28.4, 5.6, 4.6, -.5)], DO)
    b.nappe([ov(-2.2, 9.9, 7.2), ov(.6, 10.2, 7.4), ov(1.4, 9.6, 6.9)], DO, bas=DO); lanieres(b, 25.6, 9, 9, 13.4, 5.2, "sc_etoffe", BR, 2.6, .35) if 0 else None
    # le logis du cristal, au milieu de la poitrine, et les fentes qui en partent
    t0 = np.pi/8; oc = lambda R_, z: [A_(R_*np.cos(t0+i*np.pi/4), 18.4+R_*np.sin(t0+i*np.pi/4), z) for i in range(8)]
    b.nappe([oc(5.4, 7.6), oc(5.2, 10.2), oc(4.6, 11.0), oc(3.5, 11.0), oc(3.3, 9.6)], OR); b.nappe([oc(3.5, 9.4), oc(3.2, 10.6), oc(2.0, 11.9), oc(.5, 12.4)], "sc_cristal_mort", haut="sc_cristal_mort")
    for i in range(8): a = i*np.pi/4; b.boite((np.cos(a)*5.0-.7, 18.4+np.sin(a)*5.0-.7, 9.6), (np.cos(a)*5.0+.7, 18.4+np.sin(a)*5.0+.7, 11.4), DO, bis=.25)
    # une cape de bronze use, en lambeaux d'etoffe
    r = rg("cape gardien")
    for i in range(7): x = -9+3*i; L = r.uniform(26, 38); P = [(x*.8, 25.4, -7.6), (x, 14, -11.4), (x*1.08, 2, -12.6-r.uniform(0, 1.6)), (x*1.14, 25-L-6, -12.0-r.uniform(0, 3))]; Q = courbe(P, np.linspace(0, 1, 6)); [b.latte(u, v, 3.5, .9, (x*.03, .15, -1), "sc_etoffe", .15, c=r.uniform(.86, 1.08)) for u, v in zip(Q[:-1], Q[1:])]
    for x, y, z, k in ((9.5, 24.4, 5.2, 2.2), (-10.4, 14.6, 4.6, 1.7), (-7.4, 27.4, -2, 2.0), (8, 5.5, 5.4, 1.4)): b.boite((x-k, y-k*.5, z-k*.8), (x+k, y+k*.55, z+k*.9), "sc_mousse", rot(ay=r.uniform(0, 60)), None, .3)
def eclats(b, L, m="sc_cristal"):
    """Des fentes ou passe la lueur du cristal."""
    for P in L:
        for u, v in zip(P[:-1], P[1:]): b.latte(u, v, .9, .5, (0, 0, 1), m)
    for q in b.q: q[5] |= LUEUR
@os_("coeur", "torse", 0, 0, 0)
def coeur(b):
    t0 = np.pi/8; oc = lambda R_, z: [A_(R_*np.cos(t0+i*np.pi/4), 18.4+R_*np.sin(t0+i*np.pi/4), z) for i in range(8)]; b.nappe([oc(3.7, 9.7), oc(3.4, 10.9), oc(2.1, 12.3), oc(.5, 12.9)], "sc_cristal", haut="sc_cristal")
    eclats(b, [[(5.6, 19.6, 10.0), (8.0, 21.6, 9.4), (9.0, 21.2, 8.8)], [(-5.4, 20.6, 10.0), (-7.4, 22.4, 9.2)], [(-5.6, 16.4, 9.8), (-7.6, 14.8, 9.2), (-7.2, 12.4, 8.6)], [(4.8, 14.4, 9.8), (6.0, 12.6, 9.0), (5.4, 9.6, 8.6), (6.6, 7.6, 7.8)], [(-1.0, 13.0, 9.6), (-.4, 9.8, 9.2), (-1.4, 7.2, 8.6)]])
@os_("tete", "torse", 0, 29, 0)
def tete_(b):
    b.nappe([ov(-2.5, 4.6, 4.4, -.4), ov(2.5, 4.4, 4.2, 0)], M); t = np.linspace(0, 1, 7)
    b.nappe([ov(.6, 5.6, 6.0, -.4), ov(3, 6.5, 7.2, .1), ov(7.5, 7.0, 7.7, .2), ov(12, 7.0, 7.7, .1), ov(15.6, 6.2, 6.9, -.1), ov(18.2, 4.2, 4.8, -.4), ov(19.0, 2.0, 2.6, -.5)], BR, bas=EB, haut=BR)
    b.nappe([ov(12.2, 7.6, 8.4, .1), ov(13.6, 7.9, 8.7, .1), ov(14.4, 7.2, 8.0, 0)], DO, bas=DO, haut=None)   # le bandeau
    # l'ouverture en T du casque : l'ombre dedans, le nasal, les garde-joues
    for sg in (1, -1):
        b.nappe([[(sg*x, y, z) for x, y, z in L][::sg] for L in ([(1.2, 8.3, 7.5), (5.2, 8.0, 6.9), (5.2, 8.0, 5), (1.2, 8.3, 5)], [(1.2, 9.6, 8.2), (5.6, 9.2, 7.3), (5.6, 9.2, 5), (1.2, 9.6, 5)], [(1.2, 11.4, 8.2), (5.4, 11.7, 7.2), (5.4, 11.7, 5), (1.2, 11.4, 5)])], EB, bas=EB, haut=EB)
        b.latte((sg*1.0, 12.0, 8.7), (sg*6.2, 12.9, 6.9), 1.7, 1.7, (sg*.3, .2, 1), OR, .35); b.latte((sg*1.5, 7.9, 8.5), (sg*5.8, 7.3, 7.2), 1.2, 1.4, (sg*.3, 0, 1), DO, .3); b.latte((sg*6.0, 12.6, 7.0), (sg*6.2, 7.2, 7.1), 1.2, 1.4, (sg*.6, 0, 1), DO, .3)
        b.nappe([[(sg*x, y, z) for x, y, z in L][::sg] for L in ([(.8, -2.6, 8.9), (3.2, -1.6, 8.6), (5.6, 1.6, 6.0), (4.6, 1.4, 4.6), (.8, -2.2, 7.2)], [(.7, 3.0, 8.9), (4.0, 3.6, 8.2), (6.9, 4.4, 5.0), (5.6, 4.2, 4.0), (.7, 3.0, 7.0)], [(.7, 7.6, 8.6), (4.4, 7.4, 8.0), (7.1, 7.4, 5.0), (5.6, 7.4, 4.0), (.7, 7.6, 7.0)])], BR, bas=DO, haut=BR)
        b.latte((sg*3.4, -1.6, 8.7), (sg*6.2, 1.8, 6.2), 1.0, 1.2, (sg*.5, 0, 1), OR, .25); dome(b, (sg*7.0, 9.2, -.6), (sg, 0, 0), (0, 1, 0), 2.6, 2.6, 1.3, DO, 8, 2., 1)
    b.nappe([[(-.9, 3.4, 7.4), (.9, 3.4, 7.4), (.75, 3.2, 10.2), (-.75, 3.2, 10.2)], [(-1.0, 8.4, 7.4), (1.0, 8.4, 7.4), (.8, 8.4, 10.0), (-.8, 8.4, 10.0)], [(-1.5, 12.4, 7.4), (1.5, 12.4, 7.4), (1.1, 12.8, 9.7), (-1.1, 12.8, 9.7)]], DO, bas=DO, haut=DO); b.face([(-.7, -2, 7.4), (.7, -2, 7.4), (.7, 8, 7.4), (-.7, 8, 7.4)], EB)
    # le cimier : un arc de bronze, une crete d'etoffe taillee en blocs
    a = np.radians(np.linspace(38, 214, 13)); P = [A_(0, 9.6+np.sin(q)*10.4, -.3+np.cos(q)*9.4) for q in a]; r = rg("cimier")
    for u, v in zip(P[:-1], P[1:]): b.latte(u-unit(v-u)*.3, v+unit(v-u)*.3, 2.6, 1.8, (u+v)/2-A_(0, 9.6, -.3), DO, .3, OR)
    for i in range(12): m = (P[i]+P[i+1])/2; d = unit(m-A_(0, 9.6, -.3)); L = (4.4+2.2*np.sin(np.pi*min(1, i/8)))*r.uniform(.94, 1.06); b.latte(m+d*.5, m+d*(L+.6), 1.9, 2.35, unit(P[i+1]-P[i]), "sc_etoffe" if i % 3 else "sc_patine", .25, c=r.uniform(.9, 1.12))
    b.boite((-3.4, 14.9, 1.4), (3.0, 16.0, 4.6), "sc_mousse", rot(ax=22), None, .3)
@os_("yeux", "tete", 0, 0, 0)
def yeux(b):
    for sg in (1, -1): b.nappe([[(sg*x, y, z) for x, y, z in L][::sg] for L in ([(1.7, 9.4, 8.0), (4.7, 9.5, 7.3), (4.7, 9.5, 6), (1.7, 9.4, 6)], [(1.7, 10.2, 8.5), (5.0, 10.7, 7.7), (5.0, 10.7, 6), (1.7, 10.2, 6)], [(1.9, 10.7, 8.4), (4.8, 11.4, 7.5), (4.8, 11.4, 6), (1.9, 10.7, 6)])], "sc_cristal", bas="sc_cristal", haut="sc_cristal")
    for q in b.q: q[5] |= LUEUR
def bras_(b, sg):
    b.nappe([ov(-1, 5.0, 5.0), ov(-7, 5.2, 5.2, .3), ov(-13, 4.4, 4.5, .2), ov(-19, 4.0, 4.1), ov(-21, 3.4, 3.6)], M, bas=M, haut=M); dome(b, (0, -7.5, 4.4), (0, 0, 1), (0, 1, 0), 5.0, 3.2, 1.7, M, 8, 2.6, 2)
    for k, (y, R_) in enumerate(((3.6, 7.2), (-.4, 7.6), (-4.2, 6.9))): b.nappe([ov(y-3.2, R_, R_*.98, 0, sg*.6), ov(y-2.4, R_+.4, R_+.3, 0, sg*.6), ov(y+.6, R_-.5, R_-.6, 0, sg*.4), ov(y+2.4, R_-2.8, R_-2.9, 0, sg*.1)], BR if k else PA, bas=DO, haut=BR); b.nappe([ov(y-3.6, R_+.35, R_+.3, 0, sg*.6), ov(y-2.5, R_+.75, R_+.65, 0, sg*.6), ov(y-2.0, R_+.1, R_+.05, 0, sg*.6)], DO, bas=DO)
    b.nappe([[A_(sg*(6.4+h), 1.4+R_*np.sin(a), R_*np.cos(a)) for a in np.arange(6)*np.pi/3] for R_, h in ((2.8, 0), (2.6, 1.2), (1.4, 2.4), (.4, 2.8))], OR, haut=OR); b.nappe([ov(-14.4, 4.9, 5.0), ov(-13.8, 5.4, 5.5), ov(-11.8, 5.4, 5.6), ov(-11.2, 4.9, 5.1)], DO, bas=DO, haut=DO)
@os_("bras_d", "torse", -15.5, 22.5, 0)
def bras_d(b): bras_(b, -1)
@os_("bras_g", "torse", 15.5, 22.5, 0)
def bras_g(b): bras_(b, 1)
def avant_(b, sg):
    dome(b, (0, 0, -3.0), (0, .1, -1), (0, 1, 0), 3.4, 3.2, 2.2, DO, 8, 2., 3); b.nappe([ov(1.6, 3.7, 3.8), ov(-3, 4.6, 4.6), ov(-9, 4.2, 4.2), ov(-15, 3.3, 3.4), ov(-17, 3.1, 3.2)], M, bas=M, haut=M)
    b.nappe([ov(-15.4, 4.1, 4.2), ov(-14.2, 4.5, 4.6), ov(-5.0, 5.4, 5.4), ov(-3.6, 5.8, 5.8), ov(-2.8, 5.2, 5.2)], BR, bas=DO, haut=DO); [b.nappe([ov(y-.7, R_, R_), ov(y, R_+.45, R_+.45), ov(y+.9, R_, R_)], DO) for y, R_ in ((-14.6, 4.6), (-9.8, 5.1), (-4.2, 5.7))]
    # la main : une paume, quatre doigts et le pouce serres autour d'une hampe qui file en z
    b.boite((-3.0, -21.4, -3.2), (3.0, -16.6, 3.2), M, bis=1.0)
    for i in range(4): z = -2.7+1.8*i; b.boite((sg*-3.0-1.0, -23.6, z-.85), (sg*-3.0+1.6, -19.2, z+.85), M, bis=.45); b.boite((-3.0, -25.4, z-.85), (3.2, -23.2, z+.85), M, bis=.5); b.boite((sg*3.0-1.4, -24.8, z-.85), (sg*3.0+.7, -21.0, z+.85), M, bis=.5)
    b.boite((sg*-2.0-1.1, -22.4, 2.8), (sg*-2.0+2.2, -20.0, 5.0), M, bis=.6)
@os_("avant_d", "bras_d", 0, -20, 0)
def avant_d(b): avant_(b, -1)
@os_("avant_g", "bras_g", 0, -20, 0)
def avant_g(b): avant_(b, 1)
@os_("trident", "avant_d", 0, -22.2, 9)
def trident(b):
    """La hampe file en z ; les trois dents devant."""
    z = np.linspace(-40, 46, 12); b.nappe([[A_(1.15*np.cos(a), 1.15*np.sin(a), q) for a in np.arange(6)*np.pi/3] for q in z], "sc_bois", bas=OR, haut=OR); bague = lambda q, R_, l, m: b.nappe([[A_(k*np.cos(a), k*np.sin(a), q+d) for a in np.arange(6)*np.pi/3+.5] for k, d in ((R_*.8, -l), (R_, -l*.6), (R_, l*.6), (R_*.8, l))], m, bas=m, haut=m)
    for q, R_, l, m in ((-40, 2.0, 1.4, OR), (-34, 1.7, .8, DO), (-8, 1.7, .8, DO), (8, 1.7, .8, DO), (30, 1.8, 1., DO), (42, 2.4, 1.6, OR), (47, 2.0, 1.2, DO)): bague(q, R_, l, m)
    b.nappe([[A_(k*np.cos(a), k*np.sin(a), q) for a in np.arange(5)*np.pi/2.5] for k, q in ((.9, -41), (1.5, -44), (.1, -51))], DO, haut=DO)
    lame = lambda x, z0, z1, l: b.nappe([[A_(x-l*k, 0, q), A_(x, -.95*k, q), A_(x+l*k, 0, q), A_(x, .95*k, q)] for k, q in ((.7, z0), (1., z0+3), (1.25, z1-7), (1.0, z1-3.4), (.05, z1))], OR, bas=DO, haut=OR)
    lame(0, 47, 70, 1.7)
    for sg in (1, -1):
        P = courbe([(sg*1.0, 0, 45.5), (sg*5.4, 0, 46.6), (sg*7.6, 0, 50.0), (sg*7.2, 0, 54.0)], np.linspace(0, 1, 6)); [b.latte(u-unit(v-u)*.35, v+unit(v-u)*.35, 2.0, 2.2, (0, 1, 0), OR, .4) for u, v in zip(P[:-1], P[1:])]; lame(sg*7.2, 53, 66, 1.4); b.nappe([[A_(sg*(7.8+h), k*np.cos(a), 53+k*np.sin(a)) for a in np.arange(5)*np.pi/2.5] for k, h in ((1.0, 0), (.9, 1.2), (.1, 3.8))], DO, haut=DO)
    b.boite((-1.7, -1.7, 43.6), (1.7, 1.7, 46.8), "sc_cristal", rot(az=45), None, .5)
    for q in b.q[-26:]: q[5] |= LUEUR
@os_("bouclier", "avant_g", 6.6, -9, 0)
def bouclier(b):
    """Rond, bombe, le laurier du roi au milieu ; sa face regarde x +."""
    b.pose(rot(ay=90)); N = 20; t = np.arange(N)*2*np.pi/N; an = lambda R_, z: [A_(R_*np.cos(a), R_*np.sin(a), z) for a in t]
    b.nappe([an(17.5, -1.2), an(17.9, 0), an(17.2, 1.3), an(15.0, 1.9)], DO, bas=EB); b.nappe([an(15.2, 1.4), an(13.2, 2.1), an(10.4, 2.9)], PA); b.nappe([an(10.6, 2.7), an(10.4, 3.7), an(9.4, 3.9), an(9.2, 3.3)], OR); b.nappe([an(9.4, 3.1), an(6.0, 4.0), an(2.0, 4.6), an(.4, 4.7)], BR, haut=BR)
    b.motif(LAURIERS, (-5.6, 4.6, 4.3), (1, 0, 0), (0, 1, 0), (.86, .92), .7, OR, cote=DO); b.motif(FEU_, (-1.75, 2.4, 4.55), (1, 0, 0), (0, 1, 0), .39, .6, OR, cote=DO)
    for i in range(20): a = (i+.5)*2*np.pi/20; T = b.T; R = rot(az=np.degrees(a)-90); b.T = (T[0]@R, T[1]); b.motif(["###.", "#.#.", "#.##"], (-1.9, 14.4, 1.65), (1, 0, 0), (0, 1, 0), .92, .55, OR if i % 2 else DO); i % 5 == 0 and b.boite((-1.1, 15.2, 1.0), (1.1, 17.4, 2.4), OR, bis=.4); b.T = T
    b.boite((-2.6, -7.5, -3.4), (2.6, 7.5, -1.0), "sc_bois", bis=.4)
def cuisse_(b, sg):
    b.nappe([ov(3, 5.6, 5.8), ov(-3, 6.2, 6.4, .2), ov(-10, 5.8, 6.0, .3), ov(-17, 4.7, 4.9, .3), ov(-22, 4.2, 4.4, .2)], M, bas=M, haut=M); dome(b, (0, -8, 5.0), (0, 0, 1), (0, 1, 0), 7.0, 3.6, 1.7, M, 8, 2.6, 2.4); b.nappe([ov(-15.8, 5.4, 5.6, .3), ov(-15.2, 5.8, 6.0, .3), ov(-13.4, 6.0, 6.2, .3), ov(-12.8, 5.5, 5.7, .3)], DO, bas=DO, haut=DO)
@os_("cuisse_d", "bassin", -6.2, -3, 0)
def cuisse_d(b): cuisse_(b, -1)
@os_("cuisse_g", "bassin", 6.2, -3, 0)
def cuisse_g(b): cuisse_(b, 1)
def tibia_(b, sg):
    b.nappe([ov(2, 4.0, 4.2), ov(-4, 4.8, 5.0, -.6), ov(-10, 4.4, 4.7, -.6), ov(-17, 3.2, 3.6, -.2), ov(-20, 3.2, 3.6, 0)], M, bas=M, haut=M); dome(b, (0, .6, 3.6), (0, .1, 1), (0, 1, 0), 4.2, 3.7, 2.2, OR, 8, 2.4, 2, ((1., .3), (.8, .8), (.45, 1.)))
    b.nappe([[A_(-4.4, y, 0+z), A_(-3.0, y, 4.2+z), A_(0, y, 5.8+z), A_(3.0, y, 4.2+z), A_(4.4, y, 0+z), A_(3.6, y, -.6+z), A_(-3.6, y, -.6+z)][::-1] for y, z in ((-19.5, .1), (-17, .2), (-9, .4), (-4, .5), (-1.4, .2))], BR, bas=DO, haut=DO); b.latte((0, -2.6, 6.1), (0, -18.6, 5.6), 1.4, 1.1, (0, 0, 1), DO, .3, OR); [b.nappe([ov(y-.6, R_, R_*1.1, .2), ov(y, R_+.4, R_*1.1+.4, .2), ov(y+.9, R_, R_*1.1, .2)], DO) for y, R_ in ((-18.6, 4.3), (-3.6, 5.1))]
    # le pied, sa sandale
    b.boite((-3.9, -25.2, -4.6), (3.9, -24.0, 9.6), "sc_bois", bis=.3); b.nappe([[(-3.4, -24, -4.2), (3.4, -24, -4.2), (3.6, -24, 7.4), (-3.6, -24, 7.4)][::-1], [(-3.2, -21, -4.0), (3.2, -21, -4.0), (3.2, -21.6, 6.2), (-3.2, -21.6, 6.2)][::-1], [(-2.9, -18.6, -3.4), (2.9, -18.6, -3.4), (2.9, -18.8, 2.8), (-2.9, -18.8, 2.8)][::-1]], M, haut=M)
    [b.boite((-3.5+1.45*i, -24.1, 6.6), (-2.2+1.45*i, -22.4+.1*i, 9.4-.35*abs(i-1.4)), M, bis=.4) for i in range(5)]; [b.boite((-3.9, y, z), (3.9, y+1.1, z+1.7), "sc_bois", rot(ax=8), None, .2) for y, z in ((-22.4, 4.4), (-20.8, 1.6))]
@os_("tibia_d", "cuisse_d", 0, -20, 0)
def tibia_d(b): tibia_(b, -1)
@os_("tibia_g", "cuisse_g", 0, -20, 0)
def tibia_g(b): tibia_(b, 1)
# ------------------------------------------------------------------ les poses (degres : x, y, z), pour les apercus et pour le jeu (GardienPoses)
DEBOUT = dict(torse=(2, 0, 0), tete=(4, 0, 0), bras_d=(-30, 0, -14), avant_d=(-62, 0, 0), bras_g=(-30, -34, 16), avant_g=(-62, -30, 0), cuisse_d=(-6, 6, -4), cuisse_g=(-12, -8, 5), tibia_d=(10, 0, 0), tibia_g=(14, 0, 0), _y=-.4)
GARDE = {**DEBOUT, "torse": (8, -14, 0), "tete": (0, 14, 0), "bras_g": (-52, -30, 14), "avant_g": (-52, -34, 0), "cuisse_d": (8, 6, -5), "cuisse_g": (-26, -8, 5), "tibia_d": (16, 0, 0), "tibia_g": (26, 0, 0), "_y": -2.0}
g_ = lambda **k: {**GARDE, **k}
POSES = {
    "debout": DEBOUT, "garde": GARDE,
    "endormi": dict(torse=(16, 0, 0), tete=(26, 0, 0), bras_d=(-84, 10, -12), avant_d=(-22, 0, 0), bras_g=(-14, -36, 14), avant_g=(-74, -30, 0), cuisse_d=(4, 8, -5), cuisse_g=(-92, -8, 3), tibia_d=(101, 0, 0), tibia_g=(92, 0, 0), _y=-20.0),
    "leve_tete": dict(torse=(8, 0, 0), tete=(-8, 0, 0), bras_d=(-84, 10, -12), avant_d=(-22, 0, 0), bras_g=(-20, -36, 14), avant_g=(-74, -30, 0), cuisse_d=(4, 8, -5), cuisse_g=(-92, -8, 3), tibia_d=(101, 0, 0), tibia_g=(92, 0, 0), _y=-20.0),
    "pousse": dict(torse=(24, 0, 0), tete=(-12, 0, 0), bras_d=(-86, 8, -14), avant_d=(-40, 0, 0), bras_g=(-10, -20, 24), avant_g=(-50, -20, 0), cuisse_d=(-16, 8, -5), cuisse_g=(-70, -8, 5), tibia_d=(62, 0, 0), tibia_g=(66, 0, 0), _y=-10.5),
    "rugit": dict(torse=(-14, 0, 0), tete=(-22, 0, 0), bras_d=(-52, 0, -38), avant_d=(-40, 0, 0), bras_g=(-18, 10, 52), avant_g=(-38, -10, 0), cuisse_d=(-10, 12, -10), cuisse_g=(-10, -12, 10), tibia_d=(14, 0, 0), tibia_g=(14, 0, 0), _y=-1.0),
    "arme": g_(torse=(4, -44, 0), tete=(2, 40, 0), bras_d=(44, 0, -16), avant_d=(-96, 0, 0), trident=(50, 0, 0), bras_g=(-66, -10, 8), avant_g=(-46, -40, 0), cuisse_d=(16, 10, -6), tibia_d=(22, 0, 0)),
    "pique": g_(torse=(18, 38, 0), tete=(-10, -34, 0), bras_d=(-88, 20, -4), avant_d=(-8, 0, 0), trident=(84, 0, 0), bras_g=(-10, -30, 26), cuisse_d=(-10, 6, -4), cuisse_g=(-46, -8, 5), tibia_d=(18, 0, 0), tibia_g=(40, 0, 0), _y=-4.6),
    "arme2": g_(torse=(6, -30, 0), tete=(0, 26, 0), bras_d=(30, 0, -20), avant_d=(-92, 0, 0), trident=(60, 0, 0), cuisse_d=(-30, 6, -4), cuisse_g=(6, -8, 5), tibia_d=(28, 0, 0), tibia_g=(16, 0, 0)),
    "pique2": g_(torse=(20, 34, 0), tete=(-12, -30, 0), bras_d=(-84, 16, -4), avant_d=(-6, 0, 0), trident=(76, 0, 0), bras_g=(-4, -30, 30), cuisse_d=(-48, 6, -4), cuisse_g=(20, -8, 5), tibia_d=(42, 0, 0), tibia_g=(20, 0, 0), _y=-4.8),
    "large": g_(torse=(6, -78, 0), tete=(0, 54, 0), bras_d=(-46, -66, -10), avant_d=(-20, 0, 0), trident=(64, 0, 0), bras_g=(-30, 10, 30), cuisse_d=(6, -12, -6), cuisse_g=(-26, -30, 6)),
    "balaye": g_(torse=(12, 82, 0), tete=(0, -50, 0), bras_d=(-72, 34, -4), avant_d=(-10, 0, 0), trident=(78, 0, 0), bras_g=(20, -20, 40), cuisse_d=(-30, 20, -6), cuisse_g=(10, 10, 8), tibia_d=(30, 0, 0), tibia_g=(20, 0, 0), _y=-3.0),
    "brandit": g_(torse=(-22, -8, 0), tete=(6, 8, 0), bras_d=(-172, 0, -8), avant_d=(-26, 0, 0), trident=(20, 0, 0), bras_g=(-120, 10, 20), avant_g=(-30, -10, 0), cuisse_d=(-20, 6, -6), cuisse_g=(-34, -8, 6), tibia_d=(44, 0, 0), tibia_g=(50, 0, 0), _y=4.0),
    "fracasse": g_(torse=(48, 0, 0), tete=(-22, 0, 0), bras_d=(-92, 8, -4), avant_d=(-12, 0, 0), trident=(94, 0, 0), bras_g=(10, -10, 44), avant_g=(-40, -10, 0), cuisse_d=(-62, 8, -8), cuisse_g=(-84, -8, 8), tibia_d=(80, 0, 0), tibia_g=(84, 0, 0), _y=-15.0),
    "fonce": g_(torse=(32, 0, 0), tete=(-20, 0, 0), bras_d=(34, 0, -22), avant_d=(-70, 0, 0), trident=(30, 0, 0), bras_g=(-78, -52, 4), avant_g=(-34, -34, 0), _y=-3.0),
    "ploie": dict(torse=(34, 6, 8), tete=(34, 0, 10), bras_d=(-30, 10, -20), avant_d=(-20, 0, 0), bras_g=(4, -20, 14), avant_g=(-20, -10, 0), cuisse_d=(-14, 8, -5), cuisse_g=(-88, -8, 3), tibia_d=(100, 0, 0), tibia_g=(96, 0, 0), _y=-19.0)}
# les gestes : (tick, pose) ; le jeu passe de l'une a l'autre
ANIMS = {"reveil": [(0, "endormi"), (14, "leve_tete"), (22, "leve_tete"), (40, "pousse"), (54, "debout"), (62, "rugit"), (80, "rugit"), (90, "garde")],
    "estoc": [(0, "garde"), (8, "arme"), (11, "pique"), (16, "pique"), (22, "arme2"), (25, "pique2"), (30, "pique2"), (38, "large"), (43, "balaye"), (50, "balaye"), (60, "garde")],
    "fracas": [(0, "garde"), (14, "brandit"), (18, "brandit"), (22, "fracasse"), (36, "fracasse"), (48, "garde")],
    "charge": [(0, "garde"), (10, "fonce")], "mort": [(0, "garde"), (16, "ploie"), (30, "ploie")]}
def matrices(p, y0=48.):
    """Les reperes de chaque os dans le monde, pour une pose."""
    R = {}
    for n, (par, o, _) in OS.items():
        A = rot(*p.get(n, (0, 0, 0))); o = np.array(o, float)
        if par is None: R[n] = (A, o+(0, p.get("_y", 0), 0))
        else: P, t = R[par]; R[n] = (P@A, P@o+t)
    return R
FICHIER_G = os.path.dirname(os.path.abspath(__file__))+"/gardien.npz"
def cuire_tout():
    SC.FICHIER, D = FICHIER_G, {"_icones": {}}
    for n in OS: D["gardien_"+n] = cuire("gardien_"+n, 40, 7.); print(n, len(D["gardien_"+n]), "facettes")
    ranger(D); return D
def charger():
    f = SC.FICHIER; SC.FICHIER = FICHIER_G; D = lire(); SC.FICHIER = f; return D
def ecrire(dossier):
    """maillages/gardien_*.bin (le format des sculptures, centre sur l'articulation, le devant vers z +) et gardien.json : les os, leurs parents, leurs images."""
    from formes import Forme; D = charger(); L = []; sol = {}
    for n, q in POSES.items(): h = bas(D, n); sol[n] = {**q, "_y": round(q.get("_y", 0)-(min(h["tibia_d"], h["tibia_g"]) if n != "brandit" else 0), 2)}   # les pieds au sol
    for n, (par, o, _) in OS.items():
        f = Forme(); f.q = [((p-(.5, 0, .5))*(-1, 1, -1), uv, t, np.clip(c/(.24+.76*ombre(nn)), 0, 1), np.broadcast_to(nn, (4, 3))*(-1, 1, -1), fl) for p, uv, t, c, nn, fl in D["gardien_"+n]]; open(f"{dossier}/gardien_{n}.bin", "wb").write(f.octets()); L.append(dict(nom=n, parent=par or "", o=[v/16 for v in o], images=list(f.textures())))
    # l'objet : le meme trident, la hampe debout, 2,6 blocs de haut
    f = Forme(); T = np.array(((1, 0, 0), (0, 0, 1), (0, -1, 0)), float); f.q = [(((p-(.5, 0, .5))*(-1, 1, -1))@T.T*.38+(.5, .28, .5), uv, t, np.clip(c/(.24+.76*ombre(nn)), 0, 1), np.broadcast_to(T@(nn*(-1, 1, -1)), (4, 3)), fl) for p, uv, t, c, nn, fl in D["gardien_trident"]]; open(f"{dossier}/trident_gardien.bin", "wb").write(f.octets())
    if os.path.exists('/tmp/ile/vege.so'):   # son icone : la tete du trident, en travers de la case
        import sys as _s; _s.path[:0] = ['tools/ile0']; from voir import vue; from PIL import Image
        c_, s_ = np.cos(np.pi/4), np.sin(np.pi/4); R_ = np.array(((c_, s_, 0), (-s_, c_, 0), (0, 0, 1))); Q = [(((p-(.5, .5, .5)))@R_.T+(.5, 0, .5), uv, t, np.clip(c*1.25, 0, 1), n[0]@R_.T, fl) for p, uv, t, c, n, fl in f.q if p[:, 1].mean() > -.1]; a = vue('t', 180, 0, W=32, z=.74, alpha=True, D={'t': Q}); Image.fromarray(a).save('src/main/resources/assets/onepiecemod/textures/item/trident_gardien.png')
    json.dump(dict(os=L, poses=sol, gestes=ANIMS), open(f"{dossier}/gardien.json", "w"), separators=(",", ":")); return sum(len(D["gardien_"+n]) for n in OS)
def assemble(D, pose, eveille=True):
    """Le gardien entier dans une pose, en facettes pour voir.vue."""
    R = matrices(POSES[pose] if isinstance(pose, str) else pose); F = []
    for n in OS:
        if n in ("coeur", "yeux") and not eveille: continue
        A, t = R[n]; K = np.diag((-1, 1, -1)); A_m = K@A@K; tm = K@t/16
        for p, uv, tx, c, nn, fl in D["gardien_"+n]: F.append(((p-(.5, 0, .5))@A_m.T+tm+(.5, 0, .5), uv, tx, c, A_m@nn, fl))
    return F
def bas(D, pose):
    """Le point le plus bas de chaque os, pour poser les pieds et la hampe sur le sol."""
    R = matrices(POSES[pose] if isinstance(pose, str) else pose); K = np.array((-1, 1, -1)); return {n: round(float(min(((np.concatenate([q[0] for q in D["gardien_"+n]])-(.5, 0, .5))*K*16@R[n][0].T+R[n][1])[:, 1])), 1) for n in OS if n in ("trident", "tibia_d", "tibia_g", "bouclier")}
if __name__ == "__main__":
    D = cuire_tout()
