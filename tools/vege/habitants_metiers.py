"""Les trente-six metiers, planche par planche."""
from habitants_gens import *
# ------------------------------------------------------------------ les objets qui servent plusieurs fois
def panier(C, c, r, h, m=None, fond=.72, n=14, bord=None, contenu=(70, 48, 36)):
    """Une corbeille ronde tressee."""
    m = m or osier(OSIER, 2.3, 1.8, .60); C.tour(c, [(0, r*fond*.92), (h*.35, r*.88), (h*.75, r), (h*.86, r)], m, n, haut=False); C.tour(c, [(h*.80, r*1.05), (h, r*1.05)], bord or osier(OSIER*1.08, 2.3, 2.0, .66), n, bas=False, matb=uni(contenu)); return V3(*c)+(0, h, 0)
def poche(C, m, f0, f1, y0, y1, d=1.2, e=1.2, rab=None): pan(C, m, y0, y1, f0, f1, d=d, e=e, haut=True, n=3, r=2); rab and pan(C, rab, y1-(y1-y0)*.34, y1+.2, f0-.004, f1+.004, d=d+.35, e=.6, haut=True, n=3, r=2)
def tenue(C, sg=1): o = "avant_g" if sg > 0 else "avant_d"; return C.os(o, True), C.monde(o, V3(sg*(11.4 if C.sexe == "h" else 10.9), 23.4, 0))
def manteau(C, m, y0, f=.12, large=2.4, xb=5.4, bord=None, plis=None, dedans=None, mj=None, d=1.1, gap=.0, res=3.6):
    """Une veste ouverte : le dos, les cotes, deux longs pans devant et leur bord."""
    n = 21; C.os("torse").drap(rangs(C.T, (33, 38, 42.6, 46.2, 48.3), n, f, 2-f, d*.8, False), m, .6, dedans=dedans); g = lambda y, ff: d-.7*(np.arange(len(ff)) % 2)*(plis or 0)*(35-y)/25; C.os("bassin").drap(rangs(C.J, (y0, (y0+35)/2, 34.6), n, f+gap, 2-f-gap, g, False), mj or m, .7, dedans=dedans, res=res)
    if bord:
        for q in (-1, 1): bande(C, [(q*4.2, 47.4), (q*4.9, 44), (q*xb, 38.5), (q*xb, 33.4)], large, bord, d=d+.35, e=.9, col=q)
def ourle(m, *q): return peint(m, *q)
VF = lambda c, f, R=3.5, rg=(1, 2, 3): vagues(rg, R, c, f)
# ================================================================== PLANCHE 1 : la terre, la table, la mer
@gens("paysan", "Paysan", "Farmer", **PORTE)
def _(C):
    corps(C, "h"); visage(C, "pleine"); cheveux_h(C, haut=False); chapeau(C)
    buste(C, etoffe(CREME, raye=.03)); revers(C, etoffe(CREME*1.02)); jupe(C, etoffe(CREME2), 10.2, plis=13)
    pan(C, peint(etoffe(CREME, ourlet=.8), pose(meandre(4, 2.7, CLE), .2, 1.3)), 14.6, 34, -.20, .22, d=.7, e=.6, res=4)
    v = OLIVE*1.05; tv = lambda S: np.clip((6.6-S.b)*.8, 0, 1)*np.clip((S.a-13)*.5, 0, 1)
    manteau(C, etoffe(v, raye=.05), 9.4, .13, 2.5, bord=etoffe(v*.92, bord=.10), dedans=uni(v*.55), mj=peint(etoffe(v, ourlet=.9, raye=.05), zone(tv, SARC*1.05), pose(VF(ECUME, SARC, 3.6, (1, 2, 3)), 24.5, .8), zone(tv if 0 else (lambda S: 0*S.a), v)))
    ceinture(C, etoffe(OLIVE*.72), 35.2, 2.0, .5); corde(C, etoffe(LIN), 33.4, .75, .9); noeud(C, etoffe(LIN), 1.2, 33.4, (6.6, 5.4), 1.7, 1.2)
    for q in (-1, 1): manche(C, q, etoffe(v, raye=.05), 38.4, revers_=etoffe(CREME), h=3.4); bras(C, q, bracelet=(28.2, 3.4, CUIR2))
    o, a = cote(C, -.36, 28.6, 2.4); sacoche(C, o-(0, 1, 0), (5.0, 5.2, 2.4), R=(0, a, 0)); outils(C, o+(0, 1, 0), (0, a, 0), 1, bois(CREME2), h=4.4)
    _, p = tenue(C); c = p+(-1.6, 1.6, 1.4); h = panier(C, c, 7.6, 7.6)
    for x, z, r in ((-4.0, 3.2, 2.5), (.6, 4.2, 2.6), (4.8, 2.6, 2.3), (-1.8, 0, 2.4)): C.tour(h+(x, -1.4, z), [(0, r*.7), (r*.5, r), (r*1.2, r*.96), (r*1.7, r*.5)], peau(V3(236, 142, 74)), 8, haut=True)
    for x, z, i, L in ((2.2, -1, -4, 12), (5.4, .4, -26, 10.6), (-.6, -2, 8, 11)): epi(C, h+(x, -1, z), (0, 0, i), L)
    for x, z, i, L in ((-4.6, -1, 12, 9), (-3.0, -2.6, 24, 8), (6.4, -1.4, -34, 8), (-5.6, .6, 34, 6.4)): botte(C, h+(x, -1, z), (0, 0, i), L)
def epi(C, o, R, L, c=V3(236, 182, 86)):
    """Un epi de ble : la tige, puis des grains par etages."""
    R = rot(*R); C.boite(o+R@V3(0, L*.28, 0), (.5, L*.56, .5), bois(c*.86), R)
    for i in range(5): y = L*(.48+.105*i); [C.boite(o+R@V3(q*.85, y, 0), (1.15, 2.0, 1.2), poil(c), R@rot(0, 0, -q*24), res=1.6) for q in (-1, 1)]
    C.boite(o+R@V3(0, L*1.02, 0), (1.1, 2.0, 1.1), poil(c*1.05), R, res=1.6)
def botte(C, o, R, L, c=V3(98, 110, 58)):
    """Une touffe de feuilles epaisses."""
    R = rot(*R); C.boite(o+R@V3(0, L*.3, 0), (.7, L*.6, .7), bois(c*.7), R); [C.boite(o+R@V3(q*(1.3-.12*i), L*(.34+.17*i), .2*(i % 2)), (1.8, 2.8, .9), poil(c*(1+.08*(i % 2))), R@rot(0, 0, -q*32), res=1.6) for i in range(4) for q in (-1, 1)]; C.boite(o+R@V3(0, L, 0), (1.7, 2.8, .9), poil(c*1.1), R, res=1.6)
@gens("fleuriste", "Fleuriste", "Florist", **PORTE)
def _(C):
    corps(C, "f"); visage(C); cheveux_f(C); epingles(C, (-3.6, 63.4, -10.2), [((-6.8, .4, -4.2), (5, .8, 3)), ((-6.6, -3.0, -4.0), (4, 1.0, 3))]); fleur3(C, (-8.4, 62.6, -4.6), (-1, .15, .45), 3.1, FLEUR, OR)
    for q, l in ((0, 9), (1, 8)): C.os("tete").drap(np.array([[(-6.6-q*1.6+w*.9, 60.2-l*t, -9.6-q*.6-t*1.2) for w in (-1, 1)] for t in (1, .5, 0)]), etoffe((CUIR, ROUGE)[q]*.95), .5)
    j = CHARBON*.92; buste(C, etoffe(CREME)); revers(C, etoffe(CREME*1.02), 2.3, dessous=etoffe(CREME*.97)); bande(C, [(-4.3, 48.9), (-2.6, 45.6), (-.4, 42.4), (1.2, 40.4)], .9, etoffe(CUIR), d=1.0, e=.4); bande(C, [(3.9, 49.2), (2.0, 45.6), (-1.0, 41.6), (-3.6, 38)], .7, etoffe(CUIR), d=1.45, e=.4)
    jupe(C, peint(etoffe(j, ourlet=.9), pose(VF(ECUME, j, 3.4, (1, 2, 3)), -13.5, .6)), 7.6, plis=13, creux=1.1)
    ceinture(C, etoffe(j*.82, bord=.12), 37.0, 3.4, .5); ceinture(C, etoffe(ROSE), 34.6, 2.2, .7); noeud(C, etoffe(ROSE), 2.2, 34.2, (9.5, 8), 2.8, 1.3, 2.8); pan(C, etoffe(ROSE), 13.6, 33.6, .16, .27, d=1.3, e=.7, plis=(2, .8)); pan(C, etoffe(ROSE*.93), 13, 33.6, -.62, -.47, d=1.0, e=.7, plis=(2, .8))
    pt = peint(etoffe(CREME, ourlet=.8), *[pose(fleur(1.9, ROSE*1.02, V3(240, 170, 130)), a, b, r=t) for a, b, t in ((-7, 6.6, 10), (-3.4, 9, 50), (-5.2, 2.6, 30), (-9.4, 3.4, 80), (3, 6, 0), (7, 3, 40))])
    for q in (-1, 1): manche(C, q, pt, 34.2, (3.6, 4.9, 5.9), (3.8, 5.0, 6.0), revers_=etoffe(CREME*1.02), h=1.6); bras(C, q)
    o, a = cote(C, -.27, 27, 1.6); pince(C, o, a, 13)
    _, p = tenue(C); h = panier(C, p+(-.4, 1.5, 1.2), 6.4, 4.6, osier(MIEL*.92, 2.2, 1.6, .62))
    for x, y, z, r in ((-4.2, 3.2, 3.8, 2.3), (.6, 4.4, 4.2, 2.9), (4.6, 2.2, 2.6, 2.0)): fleur3(C, h+(x, y, z), (x*.12-.3, .25, 1), r, FLEUR, OR, None)
    for x, y, z, i in ((-1.6, 7.6, 0, 10), (2.0, 8.0, -.4, -8), (4.8, 6.4, 0, -24), (-4.4, 5.6, -.6, 24)): bourgeon(C, h+(x*.5, 0, z), (0, 0, i), y+1)
def bourgeon(C, o, R, L): R = rot(*R); C.boite(o+R@V3(0, L*.45, 0), (.55, L*.9, .55), bois(CUIR2), R); [C.boite(o+R@V3(*q), (1.7, 2.0, 1.7), etoffe(c), R@rot(0, 20*i, 14*(i-1)), res=1.6) for i, (q, c) in enumerate((((0, L, 0), FLEUR), ((1.3, L*.80, .3), FLEUR2), ((-1.2, L*.66, .2), FLEUR), ((.4, L*.5, .7), FLEUR2)))]; C.boite(o+R@V3(1.0, L*.34, .3), (1.8, .9, .6), etoffe(MOUSSE), R@rot(0, 0, 30))
def pince(C, o, a, L, c=ACIER, os="bassin"):
    """Une pince ou un secateur, pendu, la tete en haut."""
    R = rot(0, a, 0)@rot(0, 0, 8); o = V3(*o); C.os(os)
    for q in (-1, 1): C.boite(o+R@V3(q*1.15, -L*.30, 0), (1.05, L*.60, .9), metal(c), R@rot(0, 0, q*9)); C.boite(o+R@V3(q*1.5, L*.20, 0), (.9, L*.22, .8), metal(c*.92), R@rot(0, 0, q*22)); C.boite(o+R@V3(q*1.4, L*.37, 0), (.9, L*.17, .8), metal(c*.96), R@rot(0, 0, -q*20))
    C.boite(o+R@V3(0, L*.03, .2), (1.9, 1.9, 1.2), metal(OR2), R)
@gens("apiculteur", "Apiculteur", "Beekeeper", **PORTE)
def _(C):
    corps(C, "h"); visage(C, "longue", BLANC); cheveux_h(C, GRIS*.78, front=66, serre=(59.8, 63.2, 1.9)); bandeau(C, etoffe(CREME*1.02), 61.4, 3.4, 1.9, L=(7.5, 6), ruban=2.8)
    buste(C, etoffe(CREME, raye=.03)); revers(C, etoffe(CREME*1.02)); jupe(C, etoffe(CREME2), 8.4, plis=13); pan(C, etoffe(CREME2*.96), 11.5, 33, -.66, -.38, d=1.0, e=.7, plis=(3, .9)); pan(C, etoffe(OLIVE*.8), 13, 33, -.30, .30, d=.6)
    mi = V3(226, 172, 74); ta = peint(etoffe(MOUSSE*.98, ourlet=.6, use=.5), zone(lambda S: np.clip((5.6-S.b)*1.5, 0, 1)*.55, OCRE*.95), pose(meandre(6, 2.9, mi*1.03), 0, 1.2), *[pose(alveole(1.9, mi*1.05), x, y) for x, y in ((-1.75, 8.0), (1.75, 8.0), (-1.75, 11.4), (1.75, 11.4))], *[pose(meandre(1, 1.4, mi, False), q*6.3, 5.2, r=0 if q > 0 else 0) for q in (-1, 1)])
    pan(C, ta, 9.8, 33.4, -.21, .25, d=1.5, e=.7, res=5.2)
    ceinture(C, etoffe(OLIVE*.78), 35.4, 2.4, .5); corde(C, etoffe(LIN), 33.2, .75, 1.6); noeud(C, etoffe(LIN), -2.6, 33.2, (8, 6.4), 1.9, 1.9); noeud(C, etoffe(LIN), 5.0, 33.0, (5, 4), 1.4, 1.7, 1.8)
    for q in (-1, 1): bande(C, [(q*4.4, 34), (q*5.4, 38), (q*6.0, 43), (q*5.6, 46.6)], 2.6, etoffe(OLIVE*.9, bord=.14), d=1.2, e=.9, epaule=True)
    for q in (-1, 1): manche(C, q, etoffe(CREME, raye=.05), 37.6, revers_=etoffe(CREME*1.02), h=2.8); bras(C, q, bracelet=(28.0, 3.4, CUIR2))
    o, a = cote(C, -.38, 27.6, 2.4); sacoche(C, o, (6.0, 7.6, 3.0), R=(0, a, 0), attache=None)
    C.tour((-3.4, 30.5, -13), [(0, 4.2), (3, 6.4), (7.5, 7.4), (12, 6.6), (15.5, 4.4), (17, 2.4)], osier(OCRE*1.12, 2.4, 1.9, .62), 14); C.nappe(np.array([[V3(-3.4+7.9*np.sin(t), 38+1.0*q, -13+7.9*np.cos(t)) for t in np.linspace(-np.pi, np.pi, 14, endpoint=False)] for q in (-1, 1)]), etoffe(CUIR2)); C.boite((-3.4, 47.6, -13), (6.0, 1.6, 6.0), cuir(CUIR2))
    _, p = tenue(C); c = p+(-.4, 1.5, .8); t = V3(190, 112, 62); C.tour(c, [(0, 3.4), (2.2, 5.2), (5.4, 5.6), (7.6, 4.9), (8.8, 3.4)], peint(peau(t), coulure(V3(246, 176, 66))), 14, haut=False); C.tour(c+(0, 8.8, 0), [(0, 3.3), (1.0, 3.3)], bois(t*.8), 14, bas=False); C.tour(c+(0, 9.8, 0), [(0, 4.2), (1.3, 4.3)], bois(t*.95), 14); C.tour(c+(0, 11.1, 0), [(0, 2.4), (.7, 2.2)], bois(t*.85), 10)
def alveole(r, c):
    def f(d, P): a = np.radians(np.arange(6)*60+30); d.line(P([(r*.95*np.cos(t), r+r*.95*np.sin(t)) for t in [*a, a[0]]]), fill=hx(c*1.05), width=int(.45*K_), joint="curve"); d.polygon(P([(r*.60*np.cos(t), r+r*.60*np.sin(t)) for t in a]), fill=hx(c*V3(.86, .72, .5)))
    return libre(("al", r, hx(c)), 2.4*r, 2.2*r, f)
def coulure(c):
    """Le miel qui coule du bord."""
    def f(S, o): r = np.random.default_rng(5); k = np.floor(S.a/1.5).astype(int); L = np.array([r.uniform(2.0, 5.4) for _ in range(64)])[k % 64]; x = (S.a/1.5) % 1-.5; m = np.clip((L-(S.h-S.b)-3.2*x*x*4*.5)*2, 0, 1); return melange(o, c*(1+.10*(x < -.1)[..., None]), m)
    return f
@gens("boulangere", "Boulangère", "Baker", **{**PORTE, "avant_g": (-62, -20, 0)})
def _(C):
    corps(C, "f"); visage(C); cheveux_f(C, chignon=(0, 64.6, -9.4, 4.4)); H = Profil((49, 5.8, 5.8, 5), (68, 5.8, 5.8, 5))
    C.os("tete"); foulard(C, etoffe(CREME), 2.8, -9.4, -1.6, bas=-8.2); foulard(C, etoffe(ROSE), 3.2, -2.2, 1.6, bas=-4.4); noeud_tete(C, etoffe(ROSE), (-4.4, 55.4, -8.6), (7, 5.6), 2.2)
    buste(C, etoffe(CREME)); revers(C, etoffe(CREME*1.02), 2.2); s = SARC*.95; manteau(C, etoffe(s, raye=.05), 8.6, .20, 2.6, bord=etoffe(s*1.05), mj=etoffe(PETROLE, raye=.05), plis=1., gap=.20)
    jupe(C, etoffe(CREME2), 7.6, plis=13)
    ble = V3(208, 142, 56); pan(C, peint(etoffe(CREME, ourlet=.7), pose(epi_(V3(214, 146, 62)), -.4, 6.4), pose(VF(V3(164, 112, 80), CREME, 3.3, ((2, .2), 4)), 1.6, .8)), 10.2, 34, -.27, .29, d=1.0, e=.7, res=5.2)
    ceinture(C, cuir(CUIR2), 35.4, 2.6, .8); corde(C, etoffe(LIN), 33.6, .6, 1.3); noeud(C, etoffe(LIN), -3.0, 33.4, (4.6, 3.8), 1.3, 1.5, 1.8)
    for q in (-1, 1): manche(C, q, peint(etoffe(s, raye=.05)), 37.6, (3.6, 4.6, 5.0), revers_=peint(etoffe(CREME), pose(meandre(1, 2.8, V3(150, 104, 60)), 0, .5, rep=(3.0, 11))), h=3.8); bras(C, q)
    o, a = cote(C, -.40, 26.4, 2.2); sacoche(C, o, (6.6, 8.4, 2.8), R=(0, a, 0), attache=None)
    _, p = tenue(C); R = rot(0, 12, 0); c = p+(.4, 1.9, 1.0); C.boite(c, (18.5, 1.0, 9.0), bois(BOIS2, "a", 2.4), R); [C.boite(c+R@V3(*q), d, bois(BOIS2*1.1), R) for q, d in (((0, .7, 4.4), (19, 1.6, .8)), ((0, .7, -4.4), (19, 1.6, .8)), ((9.3, .7, 0), (.8, 1.6, 9.0)), ((-9.3, .7, 0), (.8, 1.6, 9.0)))]
    for x in (-5.6, 0, 5.6): pain(C, c+R@V3(x, .6, 0), R, 5.2, 9.0, 5.8)
def foulard(C, m, d, z0, z1, n=15, bas=-4.6, t1=2.05, dy=0.):
    """Un tissu tendu d'une oreille a l'autre par-dessus les cheveux : z0 et z1 ses deux bords au sommet ; il descend derriere les oreilles."""
    C.os("tete"); a = np.linspace(-t1, t1, n); k = (1-np.cos(a*1.15))/2; q = lambda z, e: np.stack([(7.7+e)*np.sign(np.sin(a))*np.abs(np.sin(a))**.92, 57.6+dy+(7.5+e)*np.sign(np.cos(a))*np.abs(np.cos(a))**.92, z+(bas+(z-z1)*.35-z)*k], 1); C.drap(np.stack([q(z0, d-1.9), q(z0*.6+z1*.4, d-1.2), q(z1, d-1.9)]), m, .8, haut=True)
def pain(C, o, R, w, L, h, c=V3(224, 150, 82)):
    """Une miche : doree, fendue de blanc."""
    m = peint(peau(c), zone(lambda S: .9*np.clip((np.abs(((S.a+S.b*.7)/3.6) % 1-.5) < .17)*1., 0, 1)*np.clip((S.b-S.h*.45)*1.5, 0, 1), V3(252, 226, 190))); a = np.linspace(-np.pi, np.pi, 10, endpoint=False); C.nappe(np.array([[V3(*o)+R@V3(w*.62*k*np.sin(t), y*h, L*.5*k*np.cos(t)) for t in a] for y, k in ((0, .82), (.3, 1.0), (.62, .90), (.9, .55))]), m, haut=m)
@gens("cuisinier", "Cuisinier", "Cook", **LEVE)
def _(C):
    corps(C, "h"); visage(C, "pleine"); cheveux_h(C, chignon=(-3.0, 64.6, -9.4, 5.0), front=66, serre=(60, 63, 1.8)); bandeau(C, etoffe(CREME*1.02), 61.4, 3.0, 1.8, L=(6, 4.6), ruban=2.4)
    buste(C, etoffe(CREME, raye=.03)); revers(C, etoffe(CREME*1.02), 3.0); jupe(C, etoffe(CREME2), 7.8, plis=13); pan(C, etoffe(CREME2*.97), 11, 33, -.66, -.36, d=1.0, e=.7, plis=(3, .9))
    s = SARC*.92; pan(C, peint(etoffe(s, ourlet=.8, use=.3), pose(VF(ECUME, s, 3.4, (1, 2, 3)), .5, 1.0)), 9.0, 34, -.26, .33, d=1.2, e=.7, res=5.2)
    ceinture(C, etoffe(PETROLE, bord=.10), 36.4, 3.0, .6); ceinture(C, etoffe(ROUGE), 33.8, 2.2, 2.2, C.J); noeud(C, etoffe(ROUGE), 4.6, 33.6, (11, 15.5), 2.8, 1.8, 3.0, ecart=1.6)
    for q in (-1, 1): manche(C, q, peint(etoffe(CREME, raye=.04)), 37.4, revers_=peint(etoffe(CREME*1.01), pose(meandre(1, 3.0, CLE), 0, .8, rep=(3.1, 11))), h=4.6); bras(C, q, bracelet=(28.2, 3.4, CUIR2))
    o, a = cote(C, -.31, 26.4, 2.2); C.os("bassin"); outils(C, o+(0, 1.6, 0), (0, a, 0), 2, bois(OR*.95, "b"), pas=2.2, h=6.4, r=.75); outils(C, o+(.0, 1.0, -.6), (0, a, 0), 3, bois(CUIR2), pas=1.9, h=4.8, r=.5); sacoche(C, o-(0, 1.2, 0), (7.0, 6.0, 2.2), etoffe(LIN, bord=.14), etoffe(LIN*1.05, bord=.14), R=(0, a, 0), attache=None)
    _, p = tenue(C); R = rot(-6, 0, -3); C.boite(p+R@V3(0, .5, 0), (1.5, 15, 1.4), bois(CUIR2*1.08, "b"), R); cuillere(C, p+R@V3(0, 13.0, 0), R)
def cuillere(C, o, R, w=3.7, h=5.2):
    a = np.linspace(-np.pi, np.pi, 12, endpoint=False); q = lambda k, z: np.array([V3(*o)+R@V3(w*k*np.sin(t), h*k*np.cos(t), z) for t in a[::-1]]); m = bois(BOIS2, "b"); C.nappe(np.array([q(.72, -1.1), q(1., 0), q(1., .9), q(.80, .9)]), m, bas=m); C.nappe(np.array([q(.80, .9), q(.62, -.3)]), bois(CUIR*.8, "b"), haut=bois(CUIR*1.02, "b"))
@gens("theiere", "Marchande de thé", "Tea Merchant", bras_g=(-22, 0, 2), avant_g=(-60, -34, 0), bras_d=(-22, 0, -4), avant_d=(-46, 40, 0))
def _(C):
    corps(C, "f"); visage(C); cheveux_f(C); fleur3(C, (-8.6, 62.4, -4.8), (-1, .1, .4), 3.0, FLEUR, OR); fleur3(C, (-8.0, 65.6, -2.4), (-.9, .5, .4), 2.2, FLEUR, OR); pendants(C, (-8.2, 59.6, -6.4), 2, 10); C.os("tete").tube([(-6.5, 62.6, -1), (-4.6, 65.6, 1.0), (0, 66.4, 1.8)], .5, metal(OR), 5)
    r = PALE*V3(.93, .82, .80); fl = lambda L, m, t=1.9: [pose(fleur(t*k, FLEUR2, V3(240, 170, 130)), a, b, r=q) for a, b, q, k in L]
    buste(C, etoffe(r)); revers(C, etoffe(r*1.03), 2.6, dessous=etoffe(CREME)); bande(C, [(3.6, 47.4), (1.6, 44.6), (-1.4, 41.2), (-3.8, 37.6)], .7, etoffe(CUIR2), d=1.5, e=.4, col=1); bande(C, [(-3.4, 47.4), (-1.6, 44.8), (.2, 43)], .7, etoffe(CREME), d=1.1, e=.4, col=-1)
    jupe(C, etoffe(CHARBON*.72), 5.6, plis=13); pan(C, etoffe(ROSE*.92, ourlet=.8), 8.6, 34, -.74, -.27, d=1.0, e=.7, plis=(5, .9)); pan(C, etoffe(ROSE*.92, ourlet=.8), 8.6, 34, .30, .74, d=1.0, e=.7, plis=(5, .9))
    pan(C, peint(etoffe(r*.98, ourlet=.6), *fl([(-3.6, 11.0, 10, 1.25), (2.6, 9.4, 60, 1.0), (.6, 15.2, 30, .9), (-1.6, 19.6, 80, .8), (4.0, 13.8, 0, .8), (-5.4, 16.2, 45, .8), (4.6, 18.6, 20, .7)], 0), galon(0, 5.6, CREME), galon(1.2, 5.0, SARC), pose(meandre(5, 2.9, ECUME, False), 0, 1.7)), 7.6, 33, -.24, .27, d=1.5, e=.7, res=5.2)
    ceinture(C, etoffe(CHARBON*.78, bord=.12), 36.2, 4.4, .6); ceinture(C, etoffe(CUIR2, bord=.12), 36.0, 1.1, 1.0)
    for q in (-1, 1): manche(C, q, peint(etoffe(r), *fl([(-7, 7.6, 10, 1.3), (-3.0, 4.0, 60, 1.1), (3, 8, 30, 1.1), (7.6, 4.4, 80, 1.2), (-1.6, 10.8, 0, .9), (11, 9, 20, .9), (-11, 3.0, 40, 1.0)], 0)), 33.6, (4.4, 5.4, 6.0), (4.6, 5.6, 6.4), revers_=etoffe(CREME), h=1.7); bras(C, q)
    o, a = cote(C, -.37, 24.6, 2.4); outils(C, o+(0, 1.6, 0), (0, a, 0), 2, bois(LIN, "b"), pas=2.4, h=5.2, r=.7); sacoche(C, o-(0, .8, 0), (6.8, 6.6, 2.4), etoffe(V3(176, 150, 112), bord=.14), etoffe(V3(186, 158, 118), bord=.14), R=(0, a, 0))
    C.os("torse"); H = osier(OSIER, 2.4, 2.0, .6); C.boite((-4.2, 29.6, -11.4), (10.6, 11.4, 8.0), H); C.boite((-4.2, 35.6, -11.4), (11.6, 2.0, 9.0), osier(OSIER*1.1, 2.4, 2.2, .7)); v = V3(84, 88, 56); C.tour((-4.4, 36, -11.4), [(0, 4.2), (5.6, 4.2)], peint(cuir(v), galon(1.0, 1.7, OR*.8), galon(3.9, 4.6, OR*.8)), 12); C.tour((-4.4, 41.6, -11.4), [(0, 4.7), (1.6, 4.7)], cuir(v*.85), 12); C.tour((-4.4, 43.2, -11.4), [(0, 3.5), (.9, 3.4)], cuir(v*.75), 12)
    _, p = tenue(C); c = V3(p[0]-4.4, p[1]+1.0, p[2]+1.4); t = V3(150, 104, 66); C.tour(c, [(0, 3.4), (1.1, 3.6), (2.0, 5.4), (4.6, 6.4), (7.0, 5.8), (8.8, 3.6)], peint(peau(t), pose(vagues((3, 4), 2.1, ECUME, t*.9), 0, 3.0), pose(vagues((3, 4), 2.1, ECUME, t*.9), 17, 3.0), pose(vagues((3, 4), 2.1, ECUME, t*.9), -17, 3.0)), 16, res=4); C.tour(c+(0, 8.8, 0), [(0, 3.8), (.8, 3.6), (1.7, 1.8)], peau(t*.8), 12); C.tour(c+(0, 10.4, 0), [(0, .8), (1.0, 1.2), (1.9, .7)], peau(t*.7), 8)
    a = np.linspace(-1.05, 1.05, 9)*np.pi/2*1.08; C.tube([c+(5.6*np.sin(q), 8.0+8.2*np.cos(q)*1.0, 0) for q in a], .62, cuir(t*.62), 6); C.tube([c+(5.4, 3.6, 0), c+(8.0, 5.0, 0), c+(8.8, 7.4, 0), c+(10.0, 8.6, 0)], (1.5, 1.1, .8, .8), peau(t*.95), 7)
@gens("pecheur", "Pêcheur", "Fisherman", bras_g=(-30, 0, 2), avant_g=(-126, -10, 0), bras_d=(4, 0, -8), avant_d=(-8, 0, 0))
def _(C):
    corps(C, "h", BRUNE, bas=(6.6, etoffe(CHARBON*.62))); visage(C); cheveux_h(C, haut=False, bas=54); chapeau(C, incl=(-5, 0, 2), corde_=LIN*.92)
    s = SARC*.98; w = lambda *q: VF(ECUME, s, *q); buste(C, etoffe(CREME), ouvert=3.2); revers(C, etoffe(CREME*1.02), 2.4, dessous=etoffe(CREME)); manteau(C, etoffe(s, raye=.04), 12, .10, 3.2, xb=6.4, bord=etoffe(s*1.04), gap=.9); bande(C, [(4.4, 47.2), (3.0, 43.6), (-1.0, 39.4), (-4.2, 35.4)], 3.8, etoffe(PETROLE*1.05), d=1.5, e=.8, col=1)
    jupe(C, etoffe(CHARBON*.82), 9.6, plis=14, creux=1.2); pan(C, peint(etoffe(s, ourlet=.8, raye=.04), pose(w(3.7, (2, 3, 4)), 2.0, .9)), 8.8, 34, -.62, -.05, d=1.1, e=.7, res=5.2)
    corde(C, etoffe(LIN), 34.2, .95, 1.2); noeud(C, etoffe(LIN), -.6, 34.2, (10.6, 8), 2.1, 1.7, 3.0, ecart=1.7)
    for q in (-1, 1): manche(C, q, peint(etoffe(s), *[pose(w(3.4, (2, 3, 3)), x, 1.6) for x in (-9.5, 9.5, 26, -26)]), 38.0, (5.0, 6.0, 6.0), revers_=None if 0 else etoffe(s*1.02), h=1.3); bras(C, q, bracelet=(28.4, 3.6, CUIR2*.9))
    filet(C)
def filet(C):
    """Le filet jete sur l'epaule : deux nappes a jour, un ourlet de corde, des flotteurs de bois."""
    C.os("bras_g", True); L = V3(240, 204, 160); m = etoffe(L)
    def maille(S): u, v = S.a/3.3+.12*np.sin(S.b*.7), S.b/3.9; e = .17; c = np.minimum(np.abs((u+v) % 1-.5), np.abs((u-v) % 1-.5)); trait = c > .5-e; noeud_ = (np.abs((u+v) % 1-.5) > .30) & (np.abs((u-v) % 1-.5) > .30); trait = np.maximum(np.abs((u+v) % 1-.5), np.abs((u-v) % 1-.5)) > .5-e*.5; o = L*(1+.16*(S.bd % 2-.5)[..., None]*0+.10*np.sin((S.a+S.b)*7)[..., None]); return np.dstack([o*(1+.10*noeud_[..., None]), trait*255.])
    k = lambda u, v, d=0.: V3(4.4+u*(8.6+5.4*v)+1.6*v, 51.6-2.2*(2*u-1)**2*(1-v)-v*34.5-3.0*u*v-1.2*np.sin(u*np.pi)*v, 9.0+1.8*np.sin(u*np.pi)*(.5+.5*v)-2.4*u+1.8*np.sin(v*np.pi)+d); g = lambda d: np.array([[k(u, v, d) for u in np.linspace(0, 1, 6)] for v in np.linspace(1, 0, 7)])
    C.nappe(g(0.), maille, False, 4.4); C.nappe(g(-1.6), lambda S: maille(S)*V3(.80, .74, .70).tolist().__add__([1.]) if 0 else np.dstack([maille(S)[..., :3]*.72, maille(S)[..., 3]]), False, 4.4); C.nappe(g(-2.8), uni(V3(86, 60, 46)), False, 1.2)
    for u in (0, 1): C.tube([k(u, t, -.6) for t in np.linspace(0, 1, 8)], .75, m, 5, res=2)
    C.tube([k(u, 1.0, -.6) for u in np.linspace(0, 1, 6)], .75, m, 5, res=2); C.tube([k(u, 0, -.6) for u in np.linspace(0, 1, 6)], 1.0, m, 5, res=2); C.tube([k(.5+.3*np.sin(t), t, .5) for t in np.linspace(0, 1, 8)], .5, m, 5, res=2)
    for u, v, d in ((-.05, .60, .6), (.62, 1.04, .4), (1.0, .95, .2)): C.tour(k(u, v)+V3(d, -1.2, 1.0), [(-2.1, 1.3), (-1.3, 2.2), (1.3, 2.2), (2.1, 1.3)], bois(V3(230, 182, 122)), 8)
@gens("poissonniere", "Poissonnière", "Fishmonger", **PORTE)
def _(C):
    corps(C, "f"); visage(C); cheveux_f(C); t = V3(84, 146, 156); foulard(C, etoffe(t, raye=.10), 2.9, -6.6, 1.6, bas=-6.4); noeud_tete(C, etoffe(CHARBON*.6), (-5.0, 60.6, -8.6), (8, 6.4), 2.6, False); epingles(C, (-4.2, 61.8, -10.4), [((-6.6, .6, -3.6), (4, 1.4, 3)), ((-6.2, -3.4, -3.4), (4, -.2, 3))])
    b = INDIGO*V3(.92, .98, 1.0); buste(C, etoffe(CREME, raye=.03)); revers(C, etoffe(CREME*1.02), 2.4); jupe(C, etoffe(V3(78, 90, 84)), 7.4, plis=13); pan(C, etoffe(CREME2*.95), 9.6, 33, -.70, -.50, d=.9, e=.7, plis=(2, .8)); pan(C, etoffe(PALE*V3(.94, .84, .82)), 13.4, 33.6, -.48, -.29, d=1.5, e=.7, plis=(3, 1.0), ev=.02)
    bavette(C, etoffe(b, bord=.12), 5.2, 34.6, 43.6); [bande(C, [(q*4.0, 42.6), (q*4.3, 46.2)], 1.9, etoffe(b, bord=.12), d=1.4, e=.7, epaule=True) for q in (-1, 1)]; [C.os("torse").boite(devant(C.T, q*3.9, 42.4, 2.0), (1.0, 1.0, .5), metal(OR)) for q in (-1, 1)]
    pan(C, peint(etoffe(b, ourlet=.7, use=.4), pose(poisson(ECUME, b), -.2, 8.6), pose(VF(ECUME, b, 3.1, (1, 2, 3)), .2, .9)), 7.6, 34.4, -.25, .29, d=1.5, e=.7, res=5.2)
    ceinture(C, cuir(CUIR2*1.05), 35.8, 2.0, 1.3); corde(C, etoffe(LIN), 33.9, .62, 1.8)
    for q in (-1, 1): manche(C, q, etoffe(CREME, raye=.04), 38.2, (4.6, 5.3, 5.3), revers_=etoffe(CREME*1.02), h=2.6); bras(C, q, bracelet=(28.4, 2.6, CUIR2*.9))
    o, a = cote(C, -.50, 21.0, 2.2); sacoche(C, o, (5.6, 7.0, 2.8), cuir(CUIR2*.95), R=(0, a, 0), attache=None)
    _, p = tenue(C); h = panier(C, p+(-.6, 1.5, 1.0), 7.8, 5.6); g = V3(224, 236, 242)
    for i in range(26): a = i*2.4; r = 6.2*np.sqrt((i+.5)/26); C.boite(h+(r*np.cos(a), .2+.5*C.r.random(), r*np.sin(a)), (2.0, 1.7, 2.0), cuir(g, .10), tuple(C.r.uniform(-30, 30, 3)), res=1.5)
    for x, z, i, j in ((-2.6, -.8, 54, -8), (2.8, 1.8, 46, 8)): poisson3(C, h+(x, 5.0, z), rot(0, j, i)@rot(-38, 0, 0), 13)
def bavette(C, m, w, y0, y1, d=.9): L = [devant(C.T, np.linspace(-w*k, w*k, 5), np.full(5, y), d) for y, k in ((y0, 1.08), ((y0+y1)/2, 1.02), (y1, .94))]; C.os("torse").drap(np.array(L), m, .7, haut=True)
def poisson(c, fond):
    """Un poisson qui saute hors de l'eau, la tete a gauche, la queue repliee."""
    def f(d, P):
        Q = lambda *q: P([((x-197)/23, (330-y)/23) for x, y in q]); l = lambda w, *q: d.line(Q(*q), fill=hx(fond), width=max(1, int(w*K_)), joint="curve"); p = lambda *q: d.polygon(Q(*q), fill=hx(c))
        p((86, 90), (105, 84), (135, 82), (175, 90), (215, 104), (250, 125), (278, 155), (298, 190), (307, 225), (304, 260), (290, 295), (265, 324), (235, 327), (212, 316), (240, 305), (260, 285), (267, 262), (261, 240), (245, 223), (215, 209), (185, 199), (155, 186), (130, 168), (112, 150), (98, 136), (88, 124), (106, 126), (118, 118), (104, 104)); p((240, 106), (268, 96), (302, 106), (300, 130), (291, 158), (272, 138)); p((238, 246), (252, 252), (256, 268), (243, 287), (230, 268)); p((152, 188), (176, 200), (190, 242), (168, 226))
        e = lambda x, y, r, k: d.ellipse([*Q((x-r, y-r), (x-r, y-r))[0], *Q((x+r, y+r), (x+r, y+r))[0]], fill=hx(k)); e(143, 108, 13, fond); e(139, 103, 4.5, c); l(.24, (172, 90), (187, 108), (190, 128), (180, 156), (152, 178)); l(.22, (186, 168), (206, 168), (216, 162), (210, 184), (192, 182)); d.polygon(Q((203, 108), (240, 128), (272, 164), (290, 205), (280, 208), (262, 180), (252, 184), (244, 160), (232, 164), (226, 146), (214, 150)), fill=hx(np.asarray(fond)*1.12)); l(.20, (258, 122), (284, 140)); l(.24, (292, 214), (288, 250), (272, 290))
    return libre(("poi", hx(c), hx(fond)), 11, 11.4, f)
def plant(c):
    """Le brin de l'herboriste : cinq feuilles sur une tige."""
    n = np.minimum(255, np.asarray(c)*1.28)
    def f(d, P): d.line(P((0, 0), (.35, 1.8), (.2, 4.0), (0, 6.6)), fill=hx(c*.9), width=int(.34*K_), joint="curve"); d.line(P((.3, 2.0), (1.4, 4.6)), fill=hx(c*.9), width=int(.28*K_)); [feuille_(d, P, *q, L, w, c, n) for q, L, w in (((0, 5.8, 94), 4.2, 2.0), ((1.3, 4.4, 55), 5.0, 2.1), ((0, 4.3, 131), 4.2, 1.9), ((.6, 1.2, 39), 5.3, 2.2), ((-.2, 1.2, 136), 4.7, 2.1))]
    return libre(("plt", hx(c)), 11, 10.6, f)
def epi_(c):
    """L'epi du tablier de la boulangere, tendu vers le haut a droite."""
    n = np.asarray(c)*.80
    def f(d, P):
        u = np.array((np.cos(np.radians(43)), np.sin(np.radians(43)))); o = np.array((-5.2, .4)); q = lambda t: tuple(o+u*t+np.array((0, .5))*np.sin(t/13*3.1)); d.line(P(q(0), q(4), q(8), q(12)), fill=hx(c), width=int(.62*K_), joint="curve"); [feuille_(d, P, *q(t), 43+s*a, L, w, c, n) for t, s, a, L, w in ((4.4, 1, 44, 3.5, 1.45), (4.0, -1, 44, 3.4, 1.4), (7.0, 1, 40, 3.5, 1.5), (6.6, -1, 42, 3.4, 1.45), (9.5, 1, 38, 3.2, 1.4), (9.2, -1, 40, 3.2, 1.4), (11.6, 1, 34, 2.7, 1.25), (11.4, -1, 34, 2.7, 1.25), (11.8, 1, 0, 3.4, 1.4))]
    return libre(("epi", hx(c)), 13.4, 13.4, f)
def poisson3(C, o, R, L, dos=V3(92, 136, 164), ventre=V3(238, 238, 234)):
    """Un vrai poisson : le dos bleu, le ventre d'argent, l'oeil rond ; la tete vers x+."""
    a = np.linspace(-np.pi, np.pi, 10, endpoint=False); q = lambda t, ry, rz: np.array([V3(*o)+R@V3(L*(t-.5), ry*np.cos(b), rz*np.sin(b)) for b in a]); m = lambda S: melange(melange(cuir(ventre, .02)(S), dos, np.clip((np.cos(S.a/S.w*2*np.pi)-.22)*3, 0, 1)), dos*.8, .5*(np.sin(S.b*4) > .3)*np.clip((np.cos(S.a/S.w*2*np.pi)-.0)*3, 0, 1)); C.nappe(np.array([q(.04, .7, .5), q(.22, 1.9, 1.1), q(.50, 3.0, 1.7), q(.74, 2.8, 1.7), q(.90, 1.8, 1.2), q(1.0, .8, .6)]), m, bas=cuir(dos), haut=cuir(dos))
    [C.boite(V3(*o)+R@V3(L*.30, .7, s*1.55), (1.7, 1.7, .5), peint(uni(V3(238, 214, 164)), zone(lambda S: (np.abs(S.a) < .52)*(np.abs(S.b-S.h/2) < .52), V3(34, 30, 34))), R, res=6) for s in (-1, 1)]; C.boite(V3(*o)+R@V3(-L*.56, .9, 0), (2.0, 2.6, .5), cuir(dos), R@rot(0, 0, 34)); C.boite(V3(*o)+R@V3(-L*.56, -.9, 0), (2.0, 2.6, .5), cuir(dos), R@rot(0, 0, -34)); C.boite(V3(*o)+R@V3(-.4, 2.6, 0), (3.0, 1.5, .4), cuir(dos), R@rot(0, 0, -12))
@gens("menuisier", "Menuisier", "Carpenter", **LEVE)
def _(C):
    corps(C, "h"); visage(C, "pleine"); cheveux_h(C, chignon=(-3.0, 65.0, -9.4, 4.8)); C.os("tete").tour((-2.3, 64.2, -6.6), [(0, 4.6), (1.7, 4.6)], etoffe(OCRE), 12, R=(-52, 0, 12))
    c = CUIR2*V3(1.02, .98, .95); buste(C, etoffe(CREME, raye=.03)); revers(C, etoffe(CREME*1.02), 2.6); jupe(C, etoffe(CREME2), 7.4, plis=12); pan(C, peint(etoffe(CREME, ourlet=.8), pose(meandre(5, 3.0, CLE), 2.8, 1.5)), 10.6, 33.6, -.02, .28, d=.8, e=.6, res=5.2)
    bavette(C, etoffe(c, bord=.16, raye=.10), 7.2, 34.6, 41.6); [bande(C, [(q*4.8, 40.8), (q*5.2, 44), (q*5.0, 46.8)], 2.7, etoffe(c*1.05, bord=.18), d=1.4, e=.9, epaule=True) for q in (-1, 1)]
    pan(C, etoffe(c, ourlet=.8, bord=.12, raye=.10), 11.0, 34, -.74, -.40, d=1.1, e=.7, plis=(3, .8)); pan(C, etoffe(c*.98, ourlet=.8, bord=.12, raye=.10), 9.8, 34, -.40, -.03, d=1.5, e=.8, res=3.4); pan(C, etoffe(c, ourlet=.8, bord=.12, raye=.10), 18.4, 34, -.03, .12, d=1.3, e=.7); pan(C, etoffe(c, ourlet=.8, bord=.12, raye=.10), 18.0, 34, .17, .36, d=1.5, e=.8)
    corde(C, etoffe(LIN*.92), 34.0, .75, 1.9); corde(C, etoffe(LIN*.92), 35.2, .6, 1.7); noeud(C, etoffe(LIN), 2.6, 33.8, (7.4, 6), 1.3, 2.4, 2.0, ecart=.7)
    for q in (-1, 1): manche(C, q, etoffe(CREME, raye=.04), 38.0, revers_=etoffe(CREME*1.02), h=3.2); bras(C, q, bracelet=(28.2, 3.8, CUIR2*.95))
    o, a = cote(C, -.25, 27.6, 2.6); equerre(C, o+(0, 0, 0), a, 9.4)
    o, a = cote(C, -.30, 15.4, 2.6); outils(C, o+(0, 1.8, 0), (0, a, 0), 3, bois(OR, "b"), tete=OR2, pas=2.4, h=4.6, r=.7); sacoche(C, o-(0, 1.0, 0), (9.0, 6.4, 2.6), R=(0, a, 0), attache=None); C.boite(o+rot(0, a, 0)@V3(0, .2, 1.6), (.8, 2.2, .5), metal(OR), (0, a, 0))
    maillet(C, bois(BOIS, "a", 2.6), 9.0, 6.0, 5.6)
def equerre(C, o, a, L, c=OR*V3(.98, .96, .92), t=None):
    """Une equerre de bois : trois regles."""
    C.os("bassin"); R = rot(0, a, 0)@rot(0, 0, 10); m = bois(c, "a"); o = V3(*o); w = 1.7; [C.boite(o+R@V3(*p), d, m, R@rot(0, 0, z)) for p, d, z in (((-L*.42, 0, 0), (w, L*1.05, .9), 0), ((.2, -L*.44, 0), (L*1.05, w, .9), 0), ((.1, .1, 0), (L*1.28, w*.9, .9), -45))]
def maillet(C, m, L, h, w, manche_=CUIR2, R=(-8, 0, -14), dy=11.6, cercle=None):
    _, p = tenue(C); R = rot(*R); C.boite(p+R@V3(0, 3.0, 0), (1.9, 16, 1.9), bois(manche_, "b"), R); o = p+R@V3(0, dy, 0); C.boite(o, (L, h, w), m, R, mats=dict(g=bois(BOIS*1.12, "b"), d=bois(BOIS*1.12, "b")) if cercle is None else {})
    if cercle is not None: [C.boite(o+R@V3(q*L*.46, 0, 0), (L*.10, h*1.07, w*1.07), metal(cercle), R) for q in (-1, 1)]; [C.boite(o+R@V3(0, y*h*.49, z*w*.49), (L*.98, h*.12, w*.12), metal(cercle), R) for y in (-1, 1) for z in (-1, 1)]
@gens("epiciere", "Marchande d'épices", "Spice Merchant", bras_g=(-20, 0, 4), avant_g=(-66, -20, 0), bras_d=(-4, 0, -8), avant_d=(-14, 10, 0))
def _(C):
    corps(C, "f", BRUNE); visage(C); cheveux_f(C); boucle_oreille(C, OR, True); tresse(C, OR*V3(.98, .96, .9)); pendants(C, (-8.4, 57.4, -6.0), 2, 9.0)
    f = V3(204, 142, 54); fl = lambda L: [pose(floral(ECUME*V3(.98, .92, .72)), a, b, ech=k, r=q) for a, b, q, k in L]
    buste(C, etoffe(CREME)); revers(C, etoffe(CREME*1.02), 2.6); jupe(C, etoffe(CREME), 7.0, plis=14); pan(C, peint(etoffe(CREME*1.01, ourlet=.8), pose(meandre(5, 3.2, CLE), 1.0, 1.7)), 9.0, 34, -.08, .27, d=1.0, e=.7, plis=None, res=5.2)
    manteau(C, etoffe(f), 13, .20, 2.6, xb=6.0, bord=etoffe(CUIR*1.02), gap=.26, mj=peint(etoffe(f, ourlet=.8), *semis(lambda k: floral(V3(240, 200, 122)), 8.2, (1.2, 8.4), 24, .84)))
    ceinture(C, etoffe(PETROLE), 36.2, 3.6, .8)
    for q in (-1, 1): manche(C, q, peint(etoffe(f), *semis(lambda k: floral(V3(240, 200, 122)), 7.6, (1.2, 8.0), 21, .86), galon(0, 1.2, f*1.12)), 29.6, (4.6, 5.8, 6.8), (4.8, 6.0, 7.2), dedans=(150, 96, 40), pointe=1.6); bras(C, q)
    o, a = cote(C, -.30, 24.6, 2.4); outils(C, o+(0, 2.4, 0), (0, a, 0), 3, bois(LIN, "b"), tete=LIN, pas=2.0, h=4.8, r=.6); sacoche(C, o-(0, .6, 0), (8.0, 8.0, 3.0), R=(0, a, 0)); noeud(C, etoffe(LIN), -4.4, 33.4, (5, 4), 1.4, 1.8, 2.4)
    _, p = tenue(C); R = rot(0, -8, 0); c = p+(-1.4, 1.7, 1.0); C.boite(c, (17, 1.9, 7.4), bois(CUIR*.95, "a", 1.9), R)
    for x, t in ((-5.2, V3(206, 98, 48)), (.2, V3(86, 106, 62)), (5.4, V3(246, 224, 196))): o = c+R@V3(x, .9, 0); C.tour(o, [(0, 2.3), (.6, 2.5), (4.4, 2.5), (5.4, 1.5), (6.0, 1.5)], peint(peau(t), zone(lambda S: np.clip(1.6-abs(S.b-2.9)*1.1, 0, 1)*(np.sin(S.a*2.6+2*np.sin(S.b*3))*np.sin(S.b*3.4) > .1)*.6, t*.62)), 10); C.tour(o+(0, 6.0, 0), [(0, 2.0), (.9, 2.0)], peau(t*.92), 10); C.tour(o+(0, 6.9, 0), [(0, .9), (1.3, .9)], peau(t*.85), 8)
def semis(m, pas, bs, large, ech=1., r=9):
    """Un motif seme en quinconce, un peu au hasard ; m(k) rend le motif numero k."""
    g = np.random.default_rng(r); L = []; k = 0
    for i, b in enumerate(bs):
        for a in np.arange(-large+(i % 2)*pas/2, large, pas): L.append(pose(m(k), a+g.uniform(-.6, .6), b+g.uniform(-.5, .5), ech*g.uniform(.82, 1.1), g.uniform(-70, 70))); k += 1
    return L
def laurier(C, f0, f1, y=61.4, c=OR, d=1.9, n=6, L=3.4, pente=0.):
    """Une couronne de laurier : des feuilles pointues par paires le long d'un rameau, de f0 a f1."""
    C.os("tete"); H = Profil((49, 5.8, 5.8, 5), (68, 5.8, 5.8, 5)); d = np.broadcast_to(d, (2,)); P = lambda t: H.pt(y+pente*t, f0+(f1-f0)*t, d[0]+(d[1]-d[0])*t); C.tube([P(t) for t in np.linspace(0, 1.02, n+1)], .32, metal(c*.8), 4)
    for i, t in enumerate(np.linspace(0, 1, n)):
        o = P(t); T = un(P(t+.02)-P(t-.02)); N = un(o-V3(0, 57, 0)*1.); N = un(N-T*(N@T)); S = un(np.cross(N, T))
        for q in (-1, 1): feuille3(C, o+q*S*.2, un(T+q*S*.62+N*.22), N, L*(1+.06*(i % 2)), L*.235, metal(c*(1.0+.06*q), .22))
    feuille3(C, P(1), un(P(1)-P(.96)), N, L*1.05, L*.235, metal(c, .22))
def feuille3(C, o, T, N, L, w, m, h=.34):
    """Une feuille pointue, une arete au milieu."""
    S = un(np.cross(N, T)); N = np.cross(T, S); C.nappe(np.array([[c+S*w*k, c+N*h*k, c-S*w*k, c-N*h*k] for u, k in ((0, .22), (.34, 1), (.66, .82), (1, .05)) for c in (V3(*o)+T*L*u+N*.35*np.sin(np.pi*u),)]), m, res=3.4)
def tresse(C, c, a0=-1.45, a1=.35, n=9):
    """Un ruban tresse qui monte de l'oreille au sommet."""
    C.os("tete")
    for i in range(n): a = a0+(a1-a0)*i/(n-1); o = V3(np.sin(a)*8.0, 58.6+np.cos(a)*8.0, -4.4+1.6*i/n); C.boite(o, (1.5, 2.7, 2.5), etoffe(c, bord=.2), rot(0, 0, -np.degrees(a)+90)@rot(28*(-1)**i, 0, 0), res=2.4)
def floral(c):
    """Un brin fleuri, au trait clair : deux fleurs a petales etroits, des feuilles, des boutons."""
    def f(d, P):
        d.line(P((-1.8, .2), (-.9, 2.0), (.2, 3.6), (1.6, 5.0)), fill=hx(c), width=int(.20*K_), joint="curve"); d.line(P((-.9, 2.0), (1.6, 2.2)), fill=hx(c), width=int(.18*K_))
        for x, y, r, a0 in ((1.6, 5.2, 1.75, 95), (1.9, 2.2, 1.35, 60), (-1.6, 4.0, 1.2, 110)): [feuille_(d, P, x, y, a0+i*72, r, r*.38, c) for i in range(5)]
        [feuille_(d, P, *q, 1.3, .6, c) for q in ((-1.3, 1.2, 160), (-1.2, 1.4, 20), (-.4, 2.9, 170))]; [d.ellipse([*P((x-.24, y+.24))[0], *P((x+.24, y-.24))[0]], fill=hx(c)) for x, y in ((-2.6, 2.2), (.1, 5.6), (3.0, 3.8), (.4, .8))]
    return libre(("flo", hx(c)), 7.0, 7.2, f)
@gens("vigneron", "Vigneron", "Winemaker", **PORTE)
def _(C):
    corps(C, "h"); visage(C, "pleine"); cheveux_h(C, chignon=(-3.0, 64.6, -9.4, 5.2), front=66, serre=(60, 63, 1.8)); bandeau(C, etoffe(CREME*1.02), 61.4, 2.8, 1.8, noeud_=False); laurier(C, -.68, -.42, 59.6, OR, (2.9, 2.5), 4, 3.4, 4.0)
    v = PRUNE*V3(1.02, 1.0, 1.02); buste(C, etoffe(CREME, raye=.03)); revers(C, etoffe(CREME*1.02), 3.0); jupe(C, etoffe(CREME2), 7.4, plis=13); drape(C, "torse", C.T, [(47.6, .30), (45.6, .20), (40, .02), (35.4, -.24)], [(47.0, .56), (42, .46), (37, .34), (34.6, .20)], etoffe(v, bord=.10), 5, .55, d=.9)
    pan(C, etoffe(v*.92), 10.4, 34, -.76, -.40, d=1.0, e=.7, plis=(4, .9)); pan(C, etoffe(v*.92), 12, 34, .30, .66, d=1.0, e=.7, plis=(4, .9)); pan(C, peint(etoffe(CREME, ourlet=.8), pose(meandre(4, 3.2, CLE), 0, 1.6)), 8.2, 34, .02, .25, d=1.0, e=.7, res=5.2); pan(C, peint(etoffe(v, ourlet=.8), pose(raisin(), .6, 2.4)), 8.0, 34, -.36, .03, d=1.5, e=.7, res=5.2)
    ceinture(C, etoffe(CUIR2), 35.6, 2.0, 1.2); corde(C, etoffe(LIN), 34.0, .7, 1.8); noeud(C, etoffe(LIN), 2.6, 33.8, (12, 10), 2.0, 2.2, 2.8, ecart=1.0)
    for q in (-1, 1): manche(C, q, etoffe(CREME, raye=.04), 37.6, revers_=peint(etoffe(CREME*1.01), pose(meandre(1, 3.0, CLE), 0, .7, rep=(3.1, 11))), h=4.4); bras(C, q, bracelet=(28.0, 3.6, CUIR2*.95))
    o, a = cote(C, -.30, 27.0, 2.8); sacoche(C, o, (8.4, 7.2, 3.0), R=(0, a, 0))
    _, p = tenue(C); amphore(C, p+(-1.0, 1.6, 1.0), 20, peint(peau(V3(204, 108, 66)), galon(9.4, 9.9, ECUME), galon(13.6, 14.1, ECUME), galon(10.0, 13.5, ECUME), pose(meandre(1, 3.2, V3(116, 58, 40), False), 0, 10.2, rep=(3.3, 13))))
def raisin():
    g, f_ = V3(222, 128, 116), V3(150, 134, 78)
    def f(d, P):
        d.line(P((-4.4, .8), (-3.0, 3.0), (-1.6, 5.6), (.4, 7.6), (3.0, 8.2)), fill=hx(f_), width=int(.34*K_), joint="curve"); [feuille_(d, P, *q, 3.0, 2.0, f_) for q in ((-4.4, 5.0, 150), (.6, 7.8, 70), (3.0, 8.0, 10), (2.8, 8.0, -50), (-4.2, 1.8, 200))]
        for x, y in ((-.9, 5.2), (.7, 5.4), (2.3, 5.0), (-.2, 3.8), (1.4, 3.8), (.6, 2.5), (2.6, 3.7), (.7, 1.2), (-1.6, 3.9)): d.ellipse([*P((x-.86, y+.86))[0], *P((x+.86, y-.86))[0]], fill=hx(g*.8)); d.ellipse([*P((x-.74, y+.80))[0], *P((x+.68, y-.60))[0]], fill=hx(g))
    return libre("raisin", 11.6, 10, f)
def amphore(C, c, H, m, r=6.6, anses=V3(196, 100, 60), res=4.0):
    k = H/20; q = [(0, 2.6), (.9, 2.8), (3.4, r*.68), (6.4, r*.95), (9.4, r*1.06), (12.4, r*1.02), (14.6, r*.80), (16.0, r*.54), (17.0, r*.45), (18.0, r*.44)]; C.tour(c, [(y*k, x*k) for y, x in q], m, 16, res=res, haut=False); C.tour(V3(*c)+(0, 18*k, 0), [(0, 3.0*k), (.6*k, 4.0*k), (1.8*k, 4.0*k)], peau(anses*1.04), 14); C.tour(V3(*c)+(0, 19.85*k, 0), [(0, 2.6*k), (.05, 2.6*k)], uni(anses*.45), 10)
    for s in (-1, 1): C.tube([V3(*c)+V3(s*x, y, 0)*k for x, y in ((2.6, 17.0), (5.0, 17.4), (6.4, 15.8), (6.2, 13.6), (5.4, 12.6))], .85*k, peau(anses), 6)
def drape(C, os, p, A, B, m, plis=4, creux=.5, d=.8, r=9, e=.6, res=None, dedans=None, haut=True):
    """Un drape : la nappe tendue entre deux bords A et B (listes de (y, f)), froncee dans le sens de la longueur."""
    n = 2*plis+1; t = np.linspace(0, 1, r); g = lambda L: np.stack([np.interp(t, np.linspace(0, 1, len(L)), np.array(L, float)[:, i]) for i in (0, 1)], 1); a, b = g(A), g(B); k = np.linspace(0, 1, n); L = np.array([[p.pt(a[i, 0]*(1-u)+b[i, 0]*u, a[i, 1]*(1-u)+b[i, 1]*u, d+creux*(j % 2)) for j, u in enumerate(k)] for i in range(r)]); P = L if np.cross(L[r//2, -1]-L[r//2, 0], L[r//2+1, 0]-L[r//2, 0])@(L[r//2, n//2]*(1, 0, 1)) > 0 else L[:, ::-1]; C.os(os).drap(P, m, e, res=res, dedans=dedans, haut=haut)
@gens("herboriste", "Herboriste", "Herbalist", **LEVE)
def _(C):
    corps(C, "f"); visage(C, poil_=GRIS*.72); cheveux_f(C, GRIS*.74, chignon=(-1.2, 62.6, -10.8, 6.0)); foulard(C, etoffe(CREME2), 2.9, -4.8, -.2, bas=-5.0); C.os("tete").drap(np.array([[(-7.6+w*1.0, 59-9.5*t, -5.4-t*1.0) for w in (-1, 1)] for t in (1, .5, 0)]), etoffe(CREME2), .6)
    v = OLIVE*V3(1.02, 1.0, .92); buste(C, etoffe(CREME)); revers(C, etoffe(CREME*1.02), 2.4); manteau(C, etoffe(v, raye=.04), 8.6, .16, 2.6, bord=etoffe(v*1.04, bord=.1), gap=.12, mj=peint(etoffe(v, ourlet=.8, raye=.04), galon(1.2, 5.4, V3(150, 122, 60)), pose(meandre(1, 3.4, OR*.98), 0, 1.6, rep=(3.5, 19))))
    jupe(C, etoffe(v*.9), 7.0, plis=13); vg = V3(116, 124, 78); pan(C, peint(etoffe(CREME, ourlet=.6), pose(plant(V3(122, 114, 70)), .2, 6.2), pose(meandre(5, 3.0, CLE), 0, 1.4)), 8.4, 34, -.20, .28, d=1.4, e=.7, res=5.2)
    ceinture(C, etoffe(v*.72), 36.0, 2.6, 1.3); corde(C, etoffe(LIN), 34.0, .8, 1.8); noeud(C, etoffe(LIN), 2.4, 33.8, (9, 7.6), 1.9, 2.2, 2.8)
    for q in (-1, 1): manche(C, q, etoffe(v, raye=.04), 36.4, (4.6, 5.4, 5.6), revers_=peint(etoffe(v), galon(.5, 4.2, V3(150, 122, 60)), pose(meandre(1, 3.2, OR*.98), 0, .7, rep=(3.3, 11))), h=4.8); bras(C, q)
    bande(C, [(5.0, 47.2), (1.4, 42), (-3.4, 37), (-6.4, 34.6)], 1.9, cuir(CUIR), d=2.2, e=.7, col=1); o, a = cote(C, -.36, 24.6, 3.2); C.boite(cote(C, -.30, 29.4, 2.4)[0], (1.9, 10, .8), cuir(CUIR), (0, a, 8)); c = o-(0, 2.6, 0); R = rot(0, a, 0); m = bois(CUIR, "a", 2.6); C.boite(c, (12.4, 7.4, 6.4), m, R); C.boite(c+(0, 3.6, 0), (13.2, 1.4, 7.2), bois(CUIR*1.1), R)
    for x, z, h in ((-4.2, 0, 6), (-2.6, 1.4, 5.2), (-3.4, -1.6, 7)): botte(C, c+R@V3(x, 3.4, z), (0, 0, -x*3), h, V3(112, 106, 62))
    for x in (.2, 1.9, 3.0): C.boite(c+R@V3(x, 5.0, .4*x-1), (1.6, 4.4, 1.6), bois(V3(214, 172, 124), "b"), R@rot(0, 0, 14-6*x))
    C.tour(c+R@V3(4.8, 3.2, 1.0), [(0, 1.3), (3.2, 1.3), (3.8, .9), (4.8, .9)], cuir(V3(196, 208, 196), .3), 8)
    _, p = tenue(C)
    for i, (x, z, a, h) in enumerate(((-2.4, 0, 20, 11), (-.8, .6, 8, 12.4), (.8, -.6, -6, 11), (2.2, .4, -18, 10))): botte(C, p+(x*.3, 0, z), (0, 0, a), h, V3(104, 100, 60))
    for a, h in ((-10, 15.4), (-24, 13.6)): R = rot(0, 0, a); C.boite(p+R@V3(0, h*.4, .8), (.5, h*.8, .5), bois(OLIVE), R); [C.boite(p+R@V3(.45*(-1)**i, h-4.4+i*1.0, .8), (1.7-.12*i, 1.2, 1.6), etoffe(V3(130, 108, 150)*(1+.06*(i % 2))), R, res=2) for i in range(6)]
# ================================================================== PLANCHE 2 : les artisans
def tablier(C, m, y0, f0, f1, w=6.0, yb=(34.4, 43.0), b=None, boutons=OR, bret=5.2, large=2.0, d=1.5, res=5.2, haut_=None):
    """Un tablier a bavette, ses bretelles et ses boutons ; m la matiere du bas, b celle du haut."""
    b = b or m; bavette(C, haut_ or b, w, yb[0], yb[1], 1.0); [bande(C, [(q*(w*.86), yb[1]-1.2), (q*(bret+.2), yb[1]+1.8), (q*bret, 46.8)], large, b, d=1.5, e=.8, epaule=True) for q in (-1, 1)]; boutons is not None and [C.os("torse").boite(devant(C.T, q*w*.80, yb[1]-1.2, 2.4), (1.4, 1.4, .7), metal(boutons)) for q in (-1, 1)]; pan(C, m, y0, 34.6, f0, f1, d=d, e=.8, res=res)
@gens("forgeron", "Forgeron", "Blacksmith", bras_g=(-16, 0, 8), avant_g=(-60, -12, 0), bras_d=(4, 0, -8), avant_d=(-8, 0, 0))
def _(C):
    corps(C, "h", bas=(6.8, etoffe(CREME2*.9))); visage(C, "pleine"); bandeau(C, etoffe(CREME*1.02), 61.0, 2.7, 1.3, noeud_=False); cheveux_h(C, front=62.4, vol=1.0, temple=.50)
    s = SARC*.95; buste(C, etoffe(CREME, raye=.03)); revers(C, etoffe(CREME*1.02), 2.8); jupe(C, etoffe(CREME2), 9.4, plis=12); pan(C, etoffe(s*.9), 11, 34, .28, 1.3, d=.8, e=.7, plis=(8, .8)); pan(C, peint(etoffe(s, ourlet=.8, raye=.05), pose(VF(ECUME, s, 3.2, (2, 3, 4)), -2.0, .9)), 9.0, 34, -.72, -.06, d=1.0, e=.7, res=5.2)
    c = CUIR2*V3(1.0, .96, .92); lc = lambda **k: etoffe(c, u=.08, bord=.20, use=.6, **k); tablier(C, peint(lc(ourlet=.9), pose(meandre(5, 2.7, OR2*1.05), 2.2, 1.6), taches(OR2, 2.1, .8, .5)), 15.6, -.23, .27, 6.6, (34.4, 43.6), lc(), OR, 5.4, 2.1)
    C.os("torse").drap(np.array([devant(C.T, np.linspace(-3, 3, 3)+.6, np.full(3, y), 1.7) for y in (38, 41.4)]), lc(), .6, haut=True); pan(C, lc(), 25.6, 31, .03, .20, d=2.2, e=.6, haut=True)
    ceinture(C, cuir(CUIR), 35.2, 1.9, 1.7); noeud(C, etoffe(LIN), 4.2, 34.0, (6.4, 5.4), 1.3, 2.6, 2.0, ecart=.7); o = devant(C.J, -4.2, 33.2, 2.8); C.os("bassin").tube([o+V3(1.0*np.sin(a), 1.7*np.cos(a), .2) for a in np.linspace(0, 6.28, 9)[:-1]], .42, metal(OR2), 5, ferme=True); tenailles(C, o+V3(0, -5.6, .6), np.eye(3), 12, V3(170, 160, 160))
    for q in (-1, 1): manche(C, q, etoffe(CREME, raye=.04), 39.6, revers_=etoffe(CREME*1.02), h=3.0); bras(C, q, bracelet=(28.4, 5.2, CUIR2*.9))
    marteau(C)
def marteau(C):
    _, p = tenue(C); R = rot(14, 0, -30); C.boite(p+R@V3(0, 1.5, 0), (2.1, 15, 2.1), bois(CUIR2, "b"), R); o = p+R@V3(0, 9.6, 0); C.boite(o, (6.4, 7.0, 9.4), cuir(V3(150, 104, 64), .2), R)
    for x in (-1, 1):
        for a, d in (((x*3.1, 3.4, 0), (.9, .9, 9.8)), ((x*3.1, -3.4, 0), (.9, .9, 9.8))): C.boite(o+R@V3(*a), d, metal(OR2*1.05), R)
    for z in (-1, 1): [C.boite(o+R@V3(0, y*3.4, z*4.6), (6.6, .9, .9), metal(OR2*1.05), R) for y in (-1, 1)]; [C.boite(o+R@V3(x*3.1, 0, z*4.6), (.9, 7.2, .9), metal(OR2*1.05), R) for x in (-1, 1)]
def tenailles(C, o, R, L, c=V3(108, 92, 84), ouvert=1.):
    """Des tenailles : deux bras croises, une machoire ronde."""
    o = V3(*o); m = metal(c)
    for q in (-1, 1):
        t = [(q*1.0, -L*.52), (q*1.1, -L*.2), (0, L*.10), (-q*1.7*ouvert, L*.24), (-q*2.0*ouvert, L*.36), (-q*.9*ouvert, L*.50)]; C.tube([o+R@V3(x, y, q*.25) for x, y in t], (.75, .75, .75, .8, .75, .5), m, 5, plat=1.)
    C.boite(o+R@V3(0, L*.10, .5), (1.6, 1.6, 1.2), metal(OR2), R)
CERISE = lambda k=1, n=12, w=9., h=9., c=(V3(232, 142, 132), V3(246, 190, 178)): branche(w, h, V3(112, 78, 66), *c, k, n)
ROSES = (V3(255, 214, 202), V3(252, 190, 178))
@gens("armuriere", "Armurière", "Armorer", **LEVE)
def _(C):
    corps(C, "f", bas=(6.4, etoffe(CHARBON*.6))); visage(C); cheveux_f(C); epingles(C, (-4.2, 61.8, -10.4), [((-6.6, 1.6, -3.6), (4, 1.8, 3)), ((-6.2, -2.6, -3.4), (4, .4, 3))]); fleur3(C, (-8.6, 62.6, -4.6), (-1, .12, .45), 3.1, FLEUR2, OR); boucle_oreille(C); C.os("tete").tube([(-7.0, 64.0, -3), (-5.0, 66.4, -2.4), (0, 67.0, -2.0)], .7, etoffe(ROUGE*.95), 5); C.drap(np.array([[(-8.4+w*1.0, 59-9*t, -8.0-t*1.4) for w in (-1, 1)] for t in (1, .5, 0)]), etoffe(ROUGE*.92), .6)
    k = CREME*V3(1.0, .98, .98); j = CHARBON*.9; buste(C, etoffe(k)); revers(C, peint(etoffe(PALE*V3(1.0, 1.05, 1.06))), 2.5); bande(C, [(3.6, 47.4), (1.6, 44.4), (-1.4, 41.2), (-3.6, 38)], .7, etoffe(CUIR2), d=1.5, e=.4, col=1)
    jupe(C, etoffe(j, ourlet=.9, bord=.1), 7.0, plis=12, creux=1.5); ceinture(C, etoffe(j*.85, bord=.14), 36.6, 4.0, .6); ceinture(C, etoffe(ROUGE), 34.0, 2.0, .9); noeud(C, etoffe(ROUGE), 2.0, 33.8, (12, 11), 2.4, 1.6, 2.8, ecart=1.5)
    for q in (-1, 1): manche(C, q, peint(etoffe(k), pose(CERISE(3, 14), -9 if q < 0 else 9, 1.0), pose(CERISE(5, 9, 7, 7), 2 if q < 0 else -2, 1.5)), 35.4, (4.6, 5.5, 5.9), (4.8, 5.7, 6.2), revers_=etoffe(k*1.02), h=1.4); bras(C, q, gant=CUIR2*.92 if q < 0 else None, poing=q < 0, bracelet=(27.8, 2.8, CUIR2*.84) if q < 0 else None)
    o, a = cote(C, -.24, 28, 1.8); R = rot(0, a, 0)@rot(0, 0, -26); C.os("bassin").boite(o+R@V3(0, 7.0, 0), (1.3, 5.6, 1.3), metal(OR), R); C.boite(o+R@V3(0, 10.0, 0), (1.9, 1.3, 1.9), metal(OR2), R); C.boite(o+R@V3(0, 3.8, 0), (4.4, 1.4, 1.7), metal(OR), R); lame = peint(metal(V3(232, 186, 122)), zone(lambda S: (np.abs(S.a) < .45)*(np.sin(S.b*3.4)*np.sin(S.a*7) > -.1), V3(160, 96, 48))); C.boite(o+R@V3(0, -1.8, 0), (2.3, 10, .8), lame, R); C.boite(o+R@V3(-.4, -7.4, 0), (1.5, 2.4, .7), lame, R@rot(0, 0, 14))
    _, p = tenue(C); tenailles(C, p+V3(0, 6.8, 0), rot(-6, 14, -5), 21, V3(116, 98, 90), 1.25)
@gens("charpentier", "Charpentier", "Shipwright", **LEVE)
def _(C):
    corps(C, "h"); visage(C, ombre=.45); cheveux_h(C, front=66, serre=(59.8, 62.8, 1.8)); bandeau(C, etoffe(CREME*1.02), 61.2, 2.9, 1.8, L=(8, 6), ruban=2.6)
    s = SARC*.92; o_ = MOUSSE*V3(.86, .90, .92); buste(C, etoffe(CREME, raye=.03)); revers(C, etoffe(CREME*1.02), 2.8); jupe(C, peint(etoffe(CREME, ourlet=.9), pose(meandre(1, 2.8, CLE), 0, 1.7, rep=(2.95, 27))), 7.0, plis=12, creux=.7); pan(C, etoffe(s*.9), 10.4, 34, -.86, -.42, d=1.0, e=.7, plis=(4, .9)); pan(C, etoffe(s*.9), 10.4, 34, .36, .80, d=1.0, e=.7, plis=(4, .9)); pan(C, peint(etoffe(CREME2, ourlet=.7), pose(meandre(3, 2.4, CLE), 0, 1.0)), 13.4, 34, .17, .36, d=1.4, e=.7, plis=(2, .7))
    for q in (-1, 1): bande(C, [(q*5.6, 35.4), (q*6.2, 40), (q*6.2, 46.6)], 5.4, etoffe(s, raye=.08, bord=.10), d=1.3, e=1.0, epaule=True)
    pan(C, peint(etoffe(o_, ourlet=.7, raye=.05), pose(meandre(3, 3.0, OR*V3(1, .98, .9)), 0, 1.4)), 10.2, 34, -.05, .19, d=1.6, e=.7, res=5.2); pan(C, etoffe(CUIR2*.95, bord=.2), 16, 34, -.36, -.08, d=2.0, e=.9)
    ceinture(C, etoffe(PETROLE), 36.2, 1.6, 1.4); ceinture(C, etoffe(LIN*.95), 34.8, 1.5, 1.7); ceinture(C, cuir(CUIR2), 33.2, 1.5, 2.6, C.J); noeud(C, etoffe(LIN), 1.4, 34.4, (8.6, 7), 1.9, 2.6, 2.8)
    o, a = cote(C, -.25, 21.6, 3.2); outils(C, o+(0, 2.4, 0), (0, a, 0), 2, bois(OR*.96, "b"), tete=OR2, pas=3.6, h=5.8, r=.95); sacoche(C, o-(0, 1.0, 0), (9.4, 6.8, 2.2), cuir(CUIR), cuir(CUIR*1.06), R=(0, a, 0), attache=None); [C.boite(o+rot(0, a, 0)@V3(x, 1.4, 1.4), (.7, .7, .5), metal(OR), (0, a, 0)) for x in (-3.6, 0, 3.6)]
    for q in (-1, 1): manche(C, q, etoffe(CREME, raye=.04), 38.0, revers_=peint(etoffe(CREME*1.01), pose(meandre(1, 2.9, CLE), 0, .6, rep=(3.0, 13))), h=4.2); bras(C, q, bracelet=(28.4, 3.6, CUIR2*.95))
    maillet(C, bois(BOIS*1.04, "a", 2.7), 10.4, 6.2, 6.0)
@gens("sculptrice", "Sculptrice", "Sculptor", **LEVE)
def _(C):
    corps(C, "f"); visage(C); cheveux_f(C); foulard(C, etoffe(ROSE, raye=.10), 2.9, -6.8, 1.8, bas=-6.6); noeud_tete(C, etoffe(ROSE), (-6.4, 57.8, -8.0), (9, 7), 3.0); boucle_oreille(C); o_ = OLIVE*V3(1.10, 1.08, .90)
    buste(C, etoffe(CREME, raye=.03)); drape(C, "torse", C.T, [(47.8, .30), (43, .12), (38, -.10), (35.2, -.34)], [(47.0, .60), (42, .48), (38, .36), (35.2, .20)], etoffe(CREME*1.02), 4, .6, d=1.2); revers(C, etoffe(CREME*1.03), 2.4)
    jupe(C, etoffe(CREME), 13.6, plis=11, creux=.8); pan(C, peint(etoffe(CREME, ourlet=.8), pose(meandre(4, 2.9, CLE), 0, 1.4)), 13.0, 34, .02, .27, d=.9, e=.7, res=5.2); pan(C, peint(etoffe(o_, ourlet=.7, use=.4), pose(VF(ECUME, o_, 2.9, ((2, .1), 3, 4)), -.4, .8)), 11.0, 34, -.52, .05, d=1.3, e=.7, res=5.2); pan(C, etoffe(o_*.95), 17, 34, .27, .42, d=1.3, e=.7, plis=(2, .8)); pan(C, etoffe(o_*.92), 12, 34, .52, 1.48, d=1.0, e=.7, plis=(7, .8))
    ceinture(C, etoffe(o_*.92), 35.4, 1.9, 1.3); ceinture(C, etoffe(o_*1.05), 33.8, 1.6, 2.2, C.J); noeud(C, etoffe(o_*1.05), 3.2, 33.8, (3.4, 3), 1.2, 2.0, 2.2, ecart=.8)
    o, a = cote(C, -.24, 25.4, 2.4); outils(C, o+(0, 2.4, 0), (0, a, 0), 2, cuir(V3(236, 226, 214), .1), pas=3.4, h=6.0, r=.9); sacoche(C, o-(0, 1.0, 0), (8.0, 6.6, 2.4), cuir(CUIR), cuir(CUIR*1.05), R=(0, a, 0), attache=None)
    for q in (-1, 1): manche(C, q, etoffe(CREME, raye=.04), 41.6, (4.6, 4.9, 4.9), revers_=etoffe(CREME*1.02), h=1.6); bras(C, q, haut=False, nu=True, bracelet=(28.4, 4.8, CUIR2*.92))
    C.os("avant_d", True); p = C.monde("avant_d", V3(-10.9, 23.4, 1.0)); R = rot(-14, 0, -6); C.boite(p+R@V3(0, -.6, 0), (2.4, 2.6, 2.4), cuir(V3(120, 108, 112), .2), R); C.boite(p+R@V3(0, -6.6, 0), (1.7, 10, 1.7), metal(V3(150, 140, 146)), R); C.boite(p+R@V3(0, 4.0, 0), (1.9, 3, 1.9), bois(CUIR2, "b"), R)
    maillet(C, cuir(V3(236, 218, 192), .12), 7.6, 6.4, 6.4, dy=11.0, cercle=None if 0 else None)
@gens("potier", "Potier", "Potter", bras_g=(-26, 0, 0), avant_g=(-62, -34, 0), bras_d=(-24, 0, -2), avant_d=(-54, 44, 0))
def _(C):
    corps(C, "h"); visage(C, "pleine"); cheveux_h(C, chignon=(-3.0, 65.0, -9.4, 4.8)); C.os("tete").tour((-2.3, 64.2, -6.6), [(0, 4.6), (1.7, 4.6)], etoffe(OCRE), 12, R=(-52, 0, 12))
    a_ = V3(196, 108, 66); buste(C, etoffe(CREME, raye=.03), ouvert=4.4, col=8.4); revers(C, etoffe(CREME*1.02), 4.2, col=8.4); jupe(C, peint(etoffe(CREME2), taches(a_, 2.1, 1.8, .7)), 7.6, plis=12)
    pan(C, peint(etoffe(CREME, ourlet=.7), taches(a_*1.1, 1.0, 1.6, .75, lambda S: (9.5-S.b)*.4), pose(VF(ECUME, a_*1.08, 2.7, (1, 2, 3)), 2.6, .8), taches(a_, 1.9, .9, .6)), 9.6, 34, -.22, .32, d=1.1, e=.7, res=5.2); pan(C, etoffe(CREME2*.97), 11, 33, -.66, -.36, d=.9, e=.7, plis=(3, .8))
    ceinture(C, etoffe(ROUGE*.98), 34.2, 2.6, 1.9, C.J); noeud(C, etoffe(ROUGE*.98), -4.4, 33.8, (12.4, 9), 2.2, 2.0, 2.4)
    for f, y, k in ((-.60, 29.4, 1.0), (-.60, 21.6, 1.0), (.52, 28, .9)): o, a = cote(C, f, y, 2.4); sacoche(C, o, (6.4*k, 6.6*k, 3.2), cuir(CUIR*.98), cuir(CUIR*1.05), R=(0, a, 0), attache=None)
    for q in (-1, 1): manche(C, q, etoffe(CREME, raye=.04), 42.6, (4.8, 5.0, 4.9), revers_=etoffe(CREME*1.02), h=1.6)
    P0 = C.peau; [bras(C, q, haut=False, nu=True, bracelet=(28.6, 4.0, CUIR*.9)) for q in (-1, 1)]
    _, p = tenue(C); t = a_*1.03; amphore(C, V3(p[0]-4.4, p[1]-3.4, p[2]+1.8), 18.6, peint(peau(t), galon(13.9, 14.4, ECUME), galon(5.6, 6.0, ECUME), *[pose(vagues((1, 2), 3.3, ECUME, t), x, 6.6) for x in (0, 13.2, -13.2, 26.4)]), 7.0, a_)
@gens("tisserande", "Tisserande", "Weaver", bras_g=(-22, 0, 4), avant_g=(-84, -8, 0), bras_d=(-26, 0, -4), avant_d=(-60, 26, 0))
def _(C):
    corps(C, "f"); visage(C); cheveux_f(C); fleur3(C, (-8.6, 62.0, -4.6), (-1, .12, .45), 3.4, FLEUR2, OR); boucle_oreille(C); C.os("tete").tube([(-6.8, 63.4, -2), (-5.0, 66.0, -1.4), (0, 66.8, -1.0)], .6, etoffe(OCRE), 5); pendants(C, (-8.4, 58.6, -7.4), 3, 10.5, pas=1.6)
    k = CREME; pr_ = PRUNE*V3(1.30, 1.2, 1.15); buste(C, peint(etoffe(k), pose(CERISE(7, 8, 6, 6), 5, 7))); revers(C, etoffe(ROSE*V3(.86, .80, .82)), 1.9, dessous=etoffe(ROSE*V3(.86, .80, .82))); bande(C, [(3.0, 46.6), (.8, 43.2), (-2.6, 39.6)], 2.0, etoffe(k*1.02), d=.7, e=.5)
    jupe(C, etoffe(ROSE*.86, ourlet=.8), 5.6, plis=13); pan(C, peint(etoffe(k, ourlet=.8), pose(meandre(6, 3.0, CLE), 0, 1.6)), 6.8, 34, -.22, .30, d=.9, e=.7, plis=(6, .5), res=4.0); ceinture(C, etoffe(pr_, bord=.14), 36.4, 4.6, .6); ceinture(C, etoffe(pr_*1.12, bord=.12), 35.6, 1.4, 1.0); noeud(C, etoffe(pr_*1.12), -.6, 35.2, (2.4, 2), 1.0, 1.4, 1.8)
    for q in (-1, 1): manche(C, q, peint(etoffe(k), pose(CERISE(3, 14), -9 if q < 0 else 9, 2.0), pose(CERISE(5, 9, 7, 7), 2 if q < 0 else -2, 2.5)), 34.2, (4.6, 5.7, 6.4), (4.8, 6.0, 7.2), revers_=etoffe(k*1.02), h=1.3); bras(C, q)
    o, a = cote(C, -.42, 25, 2.6); C.os("bassin").boite(o-(0, 2, 0), (8.4, 8.4, 4.4), osier(CUIR*1.05, 2.4, 2.2, .6), (0, a, 0)); C.boite(o+rot(0, a, 0)@V3(0, 3.0, -1.8), (8.8, 5.6, 1.0), cuir(CUIR2), (0, a, 0)); [C.boite(o+rot(0, a, 0)@V3(x, 3.0, .6), (2.6, 3.4, 2.6), cuir(V3(246, 226, 206), .1), (0, a, 14*x/2)) for x in (-1.9, 1.7)]
    o, a = cote(C, -.23, 28, 1.6); ciseaux(C, o, a); pan(C, etoffe(PALE*.9), 15.4, 25, -.225, -.205, d=1.8, e=.6)
    e_ = PETROLE*V3(1.12, 1.22, 1.22); C.os("avant_d", True); q = lambda u, v: V3(-7.6+u*13.5+v*1.5, (34.0+1.0*np.sin(u*3.1)) if v == 0 else 35.0-v*27.0-1.2*u*v, 13.2+1.6*u+(0 if v else -3.4)+1.6*np.sin(v*2.6)); C.drap(np.array([[q(u, v)+V3(0, 0, .5*np.cos(u*9)) for u in np.linspace(0, 1, 7)] for v in (1, .75, .5, .25, .06, 0)]), peint(etoffe(e_, ourlet=.8, raye=.03), pose(VF(ECUME, e_, 2.9, (2, 3)), .4, .9), *[pose(fleur(1.8, FLEUR, OR), x, y, r=i) for x, y, i in ((-2.8, 11.2, 10), (2.4, 9.0, 50), (.4, 16.4, 30))], taches(OR, 2.3, .8, .5)), .8, res=5.2, haut=True)
    _, p = tenue(C); bobine(C, p+(-1.0, .6, .6))
def ciseaux(C, o, a, c=OR2):
    R = rot(0, a, 0); o = V3(*o); C.os("bassin")
    for q in (-1, 1): C.tube([o+R@V3(q*1.2+1.1*np.sin(t), 1.6+1.5*np.cos(t), 0) for t in np.linspace(0, 6.28, 8)[:-1]], .4, metal(c), 4, ferme=True); C.boite(o+R@V3(-q*.6, -4.0, .1*q), (1.0, 8.4, .6), metal(V3(214, 170, 128)), R@rot(0, 0, q*5))
def bobine(C, c):
    b = bois(V3(196, 130, 78), "a"); C.tour(c, [(0, 3.7), (1.0, 3.9), (1.7, 3.6)], b, 12); C.tour(V3(*c)+(0, 1.7, 0), [(0, 2.9), (8.4, 2.9)], lambda S: base(S, V3(250, 240, 226))*(1-.13*(np.abs((S.b/.62) % 1-.5) < .16))[..., None], 12, bas=False, haut=False); C.tour(V3(*c)+(0, 10.1, 0), [(0, 3.6), (.8, 3.9), (1.7, 3.7)], b, 12); C.tour(V3(*c)+(0, 11.8, 0), [(0, .9), (1.6, .8)], b, 6)
@gens("horloger", "Horloger", "Clockmaker", **LEVE)
def _(C):
    corps(C, "h", BRUNE); visage(C); cheveux_h(C, front=61.4, vol=1.2); laurier(C, -.70, -.15, 57.4, OR*V3(1.0, .98, .9), (3.5, 2.2), 7, 3.7, 7.4); boucle_oreille(C, OR, True)
    s = SARC*.9; buste(C, etoffe(CREME), ouvert=3.4); revers(C, etoffe(CREME*1.02), 3.0, dessous=etoffe(CUIR2*.9)); bande(C, [(-3.4, 47.6), (-2.0, 44.8), (0, 42.6)], 1.6, etoffe(CUIR2*.9), d=1.0, e=.6, col=-1)
    jupe(C, etoffe(CREME2), 6.6, plis=13); pan(C, etoffe(s*.85), 11, 34, -.86, -.44, d=1.0, e=.7, plis=(4, .9)); pan(C, peint(etoffe(s, ourlet=.8), pose(VF(ECUME, s, 2.6, (1, 2, 3)), .2, .9)), 6.8, 34, -.27, .06, d=1.1, e=.7, res=5.2); pan(C, peint(etoffe(CREME, ourlet=.8), pose(meandre(5, 3.2, CLE), 0, 1.7)), 9.6, 35, .03, .36, d=1.6, e=.8, plis=(4, .6), res=4.0)
    ceinture(C, etoffe(PETROLE), 37.0, 2.4, .8); ceinture(C, cuir(CUIR), 34.4, 2.2, 1.8, C.J); bande(C, [(4.8, 47.0), (5.0, 42), (4.4, 36.0)], 2.6, cuir(CUIR2*1.05), d=1.6, e=.8, epaule=False, col=1); disque(C, devant(C.J, 4.4, 34.6, 3.2), (0, 0, 1), 2.4)
    o, a = cote(C, -.20, 22.6, 2.8); outils(C, o+(0, 4.0, 0), (0, a, 0), 3, metal(OR), tete=OR, pas=2.4, h=6.0, r=.6); C.os("bassin").boite(o-(0, .4, 0), (9.0, 11.6, 1.8), cuir(CUIR2), (0, a, 0)); C.boite(o+rot(0, a, 0)@V3(0, 1.2, .6), (9.6, 5.4, 2.2), cuir(CUIR), (0, a, 0)); [C.boite(o+rot(0, a, 0)@V3(x, 2.4, 1.9), (.8, .8, .5), metal(OR), (0, a, 0)) for x in (-3.4, 0, 3.4)]
    for q in (-1, 1): manche(C, q, peint(etoffe(CREME, raye=.04), pose(meandre(1, 3.6, CLE), 0, 1.6, rep=(3.75, 13))), 34.4, (4.9, 6.0, 6.9), (5.0, 6.2, 7.2), revers_=etoffe(CREME*1.02), h=1.3); bras(C, q, bracelet=(28.0, 3.8, CUIR2*.95))
    _, p = tenue(C); astrolabe(C, p+V3(0, 7.2, 1.0))
def disque(C, o, N, r, c=OR, os=None, n=12):
    """Un disque d'or cisele, tourne vers N."""
    N = un(N); u = un(np.cross((0, 1, 0), N)); v = np.cross(N, u); o = V3(*o); a = np.linspace(0, 2*np.pi, n, endpoint=False); q = lambda k, z: np.array([o+u*r*k*np.sin(t+np.pi)+v*r*k*-np.cos(t+np.pi)*1+N*z for t in a][::-1]); q2 = lambda k, z: np.array([o+u*r*k*np.cos(t)+v*r*k*np.sin(t)+N*z for t in a])
    if os: C.os(os)
    m = metal(c); C.nappe(np.array([q2(1, -.4), q2(1, .3), q2(.84, .7)]), m, haut=peint(metal(c*.92), zone(lambda S: (np.abs(np.hypot(S.a, S.b-S.h/2)-r*.56) < .22) | (np.hypot(S.a, S.b-S.h/2) < r*.22) | ((np.abs(np.sin(4*np.arctan2(S.b-S.h/2, S.a))) < .3) & (np.hypot(S.a, S.b-S.h/2) < r*.5)), c*V3(.62, .52, .42))))
def astrolabe(C, o):
    R = rot(0, 24, 0); o = V3(*o); N = R@V3(0, 0, 1); a = np.linspace(0, 2*np.pi, 16, endpoint=False); q = lambda k, z: np.array([o+R@V3(5.0*k*np.cos(t), 5.0*k*np.sin(t), z) for t in a]); g = OR2*V3(1.04, .98, .9); C.nappe(np.array([q(1, -1.1), q(1, 1.0), q(.86, 1.4), q(.80, .9)]), metal(g), bas=metal(g*.8))
    def rose_(S): x, y = S.a, S.b-S.h/2; r, t = np.hypot(x, y), np.arctan2(y, x); p = (np.abs(np.cos(4*t))*3.4 > r) & (r > .8); return melange(metal(g*.52)(S), OR*1.02, np.clip(np.where(p | (r < .95), 1., 0)+(np.abs(r-3.6) < .22)*.8, 0, 1))
    C.bouchon(q(.80, .9), rose_, 5); C.tube([o+R@V3(1.7*np.sin(t), 6.6+1.5*np.cos(t), 0) for t in np.linspace(0, 6.28, 9)[:-1]], .5, metal(OR), 5, ferme=True); C.tour(o+R@V3(2.2, 7.4, 0), [(-.9, .7), (0, 1.1), (.9, .7)], metal(OR), 8); C.boite(o+R@V3(0, -5.6, 0), (2.6, 1.6, 2.2), metal(g*.9), R)
@gens("teinturiere", "Teinturière", "Dyer", bras_g=(-14, 0, 10), avant_g=(-70, 52, 0), bras_d=(4, 0, -8), avant_d=(-8, 0, 0))
def _(C):
    corps(C, "f"); visage(C); cheveux_f(C); foulard(C, etoffe(ROSE, raye=.10), 2.9, -6.8, 1.8, bas=-6.6); noeud_tete(C, etoffe(ROSE), (-6.4, 57.4, -8.4), (10, 8), 3.2); boucle_oreille(C)
    b = INDIGO*V3(1.0, 1.0, .98); buste(C, etoffe(CREME, raye=.03)); revers(C, etoffe(CREME*1.02), 2.2); jupe(C, etoffe(OLIVE*V3(1.15, 1.12, .9), ourlet=.8), 6.4, plis=13)
    m = lambda **k: etoffe(b, u=.07, bord=.12, use=.7, **k); tablier(C, peint(m(ourlet=.8), pose(VF(ECUME, b, 2.9, (2, 3, 4)), .4, 1.0)), 7.4, -.30, .30, 5.6, (34.4, 43.6), m(), OR, 4.4, 1.8); pan(C, m(), 23.4, 30, -.10, .16, d=2.2, e=.6, haut=True)
    ceinture(C, cuir(CUIR), 35.0, 2.2, 1.5); ceinture(C, etoffe(LIN*.85), 35.0, .8, 2.0); disque(C, devant(C.T, 2.4, 35, 2.6), (.2, 0, 1), 1.3, os="torse")
    for q in (-1, 1): manche(C, q, etoffe(CREME, raye=.04), 38.6, (4.6, 5.3, 5.4), revers_=etoffe(CREME*1.02), h=3.2); bras(C, q, bracelet=(28.4, 3.4, CUIR2*.9) if q < 0 else None)
    o, a = cote(C, -.18, 28.6, 2.8); ciseaux(C, o, a); o, a = cote(C, -.56, 22, 2.8); C.os("bassin").boite(o, (6.8, 10.4, 4.6), etoffe(V3(196, 160, 118), bord=.12, raye=.08), (0, a, 0)); C.boite(o-(0, 4.0, 0), (7.4, 3.4, 5.2), cuir(CUIR), (0, a, 0)); C.boite(o+(0, 4.6, 0), (7.0, 2.6, 4.8), cuir(CUIR*1.05), (0, a, 0))
    C.os("avant_g", True); r_ = V3(222, 132, 122); e_ = PETROLE*V3(1.05, 1.2, 1.35); c = C.monde("avant_g", V3(10.9, 28.6, 0)); u_ = un(V3(1.0, 0, .30)); n_ = un(V3(-.30, 0, 1))
    def linge(m, dx, L, dz, w): q = lambda u, v: c+u_*(dx+(u-.5)*w+.6*v)+(V3(0, 3.6, 0)+n_*(-3.6+0*v) if v == 0 else V3(0, 4.0-v*L-1.4*u*v, 0)+n_*(dz+1.2*np.sin(v*2.4)+.7*(int(round(u*8)) % 2)*min(1, v*3))); C.drap(np.array([[q(u, v) for u in np.linspace(0, 1, 9)] for v in (1, .75, .5, .25, .05, 0)]), m, .8, res=4.0, haut=True)
    linge(peint(etoffe(r_, raye=.05), pose(fleur(2.3, FLEUR2, V3(240, 170, 130)), -.8, 11), pose(fleur(1.0, FLEUR2, V3(240, 170, 130)), 2.0, 9.6)), -3.0, 24, 4.4, 8.6); tr = lambda S, o: melange(melange(o, CREME, np.clip((12.5-S.b+.7*np.sin(S.a*2.2))*1.2, 0, 1)), e_, np.clip((8.6-S.b+.7*np.sin(S.a*1.7+2))*1.0, 0, 1)); linge(peint(etoffe(r_*.96, raye=.05), tr), 4.2, 28, 3.0, 8.0)
@gens("papetier", "Papetier", "Papermaker", bras_g=(-20, 0, 2), avant_g=(-66, -16, 0), bras_d=(4, 0, -9), avant_d=(-6, 0, 0))
def _(C):
    corps(C, "h"); visage(C, "longue", BLANC); cheveux_h(C, BLANC*.92, chignon=(-3.0, 65.4, -8.8, 4.8), front=63.8, temple=.36, vol=.4); C.os("tete").tour((-2.3, 64.4, -6.0), [(0, 4.5), (1.6, 4.5)], cuir(CUIR2), 10, R=(-52, 0, 12))
    v = OLIVE*V3(1.0, 1.02, .92); g = CHARBON*V3(1.0, 1.0, 1.0); buste(C, etoffe(g), ouvert=3.2); revers(C, etoffe(CREME*1.0), 2.8, dessous=etoffe(CREME)); jupe(C, etoffe(g*.86), 6.8, plis=13, creux=1.2); pan(C, etoffe(LIN*V3(.86, .86, .88), ourlet=.7), 11, 34, -.40, -.03, d=1.0, e=.7, plis=(2, .5)); pan(C, etoffe(CREME2*1.02, ourlet=.7, u=.07), 10.4, 34, -.08, .26, d=1.5, e=.7); pan(C, etoffe(LIN*.92), 15, 34, .26, .44, d=1.2, e=.7, plis=(2, .8))
    manteau(C, etoffe(v, raye=.05), 23.4, .15, 2.8, xb=5.6, bord=etoffe(v*1.02, bord=.12)); ceinture(C, etoffe(LIN*.9), 34.6, 1.6, 2.1, C.J); noeud(C, etoffe(LIN*.95), 1.4, 34.2, (8.6, 6), 1.3, 2.4, 1.9, ecart=.7)
    for q in (-1, 1): manche(C, q, etoffe(CREME2, raye=.05), 33.4, (4.4, 4.7, 4.8), revers_=etoffe(CREME), h=3.0); manche(C, q, peint(etoffe(v), *[pose(VF(ECUME, v, 2.6, (2, 3)), x, 1.0) for x in (-8, 8, 23, -23)]), 38.2, (5.2, 6.2, 6.6), revers_=etoffe(v*1.02), h=1.2); bras(C, q, haut=False)
    C.os("avant_d", True); p = C.monde("avant_d", V3(-11.4, 23.2, .6)); R = rot(0, -18, 0)@rot(0, 0, -7); c = p+R@V3(-.6, -8.2, 1.6); cl = lambda S: melange(base(S, V3(246, 226, 196))*(1+.03*ondes(S, 3.))[..., None], V3(168, 120, 78), ((np.abs((S.a/1.45) % 1-.5) > .42) | (np.abs((S.b/1.45) % 1-.5) > .42))*.8); C.boite(c, (13.4, 16.0, .8), cl, R); m = bois(BOIS*1.08, "a")
    for x in (-1, 1): C.boite(c+R@V3(x*7.0, 0, 0), (1.7, 18.6, 1.8), bois(BOIS*1.08, "b"), R)
    for y in (-1, 1): C.boite(c+R@V3(0, y*8.4, 0), (17.0, 1.8, 2.0), m, R)
    _, p = tenue(C); R = rot(-6, -16, 0); pa = lambda k: peint(etoffe(V3(250, 226, 192)*k, u=.05, bord=.10), taches(V3(226, 194, 154), 1.5, 2.4, .35)); [C.boite(p+R@V3(-1.6-.5*i+.2*(i % 2), 5.4+.3*(i % 2), .8-1.05*i), (12.0, 13.6, .8), pa(1-.03*i), R@rot(0, 0, (0, 1.6, -1.2, 2.2)[i])) for i in range(4)]
@gens("architecte", "Architecte", "Architect", bras_g=(-22, 0, 6), avant_g=(-78, -6, 0), bras_d=(-14, 0, -4), avant_d=(-44, 34, 0))
def _(C):
    corps(C, "f"); visage(C); cheveux_f(C); boucle_oreille(C); o_ = etoffe(OCRE*V3(.98, .94, .86), bord=.14); tresse(C, OCRE*V3(1.02, .96, .84), -1.2, .30, 8); C.os("tete").boite((-8.2, 60.4, -5.4), (1.6, 2.6, 2.6), o_); [C.drap(np.array([[(-8.4+w*.9-q*.6, 59.4-l*t, -5.4+q*1.6-t*1.0) for w in (-1, 1)] for t in (1, .5, 0)]), o_, .6) for q, l in ((-1, 7.6), (1, 5.6))]; pendants(C, (-8.8, 53.4, -7.4), 1, 5)
    s = PETROLE*V3(1.12, 1.18, 1.2); buste(C, etoffe(CREME)); revers(C, etoffe(CREME*1.02), 3.2); jupe(C, etoffe(s, ourlet=.8, raye=.05), 4.4, plis=13); pan(C, peint(etoffe(s*1.04, ourlet=.8, raye=.04), pose(VF(ECUME, s, 2.7, ((1, .6), (2, .5), 3)), 1.2, .9)), 4.6, 34, -.18, .12, d=1.0, e=.7, res=5.2); pan(C, peint(etoffe(CREME, ourlet=.8), pose(meandre(3, 3.0, CLE), 1.8, 1.6)), 9.6, 35, .10, .42, d=1.5, e=.8, plis=(4, .8), res=4.0); pan(C, etoffe(CREME2), 6.0, 34, .42, .9, d=1.0, e=.7, plis=(5, .9)); pan(C, etoffe(CREME2), 5.0, 35, -.95, -.34, d=1.4, e=.8, plis=(6, 1.0))
    ceinture(C, etoffe(PETROLE), 36.6, 1.8, .8); ceinture(C, cuir(BOIS2), 34.8, 1.7, 1.4); disque(C, devant(C.T, 2.6, 34.8, 2.6), (.1, 0, 1), 1.9, os="torse"); bande(C, [(4.2, 47.2), (1.6, 42.4), (-2.4, 38), (-6.0, 34.8)], 2.3, cuir(CUIR2*1.1), d=1.8, e=.8, col=1)
    for q in (-1, 1): manche(C, q, etoffe(CREME if q < 0 else PETROLE), 33.4, (3.8, 4.0, 4.0)); bras(C, q)
    c = peint(etoffe(CREME*1.0, bord=.08), pose(meandre(1, 3.2, CLE), 0, 1.6, rep=(3.3, 15)), taches(V3(196, 150, 110), 1.9, 1.4, .3)); C.os("bras_d", True); L = [[V3(-r*np.cos(f)*(1.0 if np.cos(f) > 0 else .8)+dx, y-2.6*np.cos(f)*v, r*.62*np.sin(f)+1.0+(.9 if j % 2 else 0)*v) for j, f in enumerate(np.linspace(-1.9, 1.12, 15))] for v, r, y, dx in ((1, 18.6, 21.0, 0), (.7, 17.8, 30, 0), (.4, 16.6, 38.6, 0), (.16, 13.8, 45.4, 0), (.05, 9.4, 48.8, 0), (0, 4.6, 50.6, 0))]; C.drap(np.array(L), c, .8, res=3.6, haut=True); drape(C, "torse", C.T, [(48.6, -.42), (45, -.24), (40.6, -.02), (37.4, .16)], [(48.2, -.18), (47.2, -.05), (45, .08), (41, .24)], etoffe(CREME*1.02), 3, .6, d=1.9)
    o, a = cote(C, -.20, 22.4, 3.2); sacoche(C, o-(0, 1.4, 0), (9.6, 8.4, 3.6), R=(0, a, 0)); outils(C, o+(0, 2.6, -.4), (0, a, 0), 3, cuir(CUIR2), pas=2.2, h=2.6, r=.7); o, a = cote(C, -.10, 29.4, 5.4); equerre(C, o, a, 9.6)
    _, p = tenue(C); R = rot(-4, 0, -12); o = p+R@V3(0, -1.6, .8); pl = V3(248, 220, 186); C.tour(o, [(0, 4.0), (1.4, 4.3), (15.6, 4.3)], peint(etoffe(pl, u=.04), galon(1.2, 1.6, pl*.8), galon(13.8, 14.2, pl*.8), pose(temple_(V3(150, 112, 84)), 0, 3.4)), 14, R=R, res=5, haut=False); C.tour(o+R@V3(0, 15.6, 0), [(0, 4.8), (1.6, 4.9)], etoffe(pl*1.02), 14, R=R, matb=etoffe(pl*.85))
def temple_(c):
    def f(d, P): w = int(.16*K_); L = lambda *q: d.line(P(*q), fill=hx(c), width=w); L((-3, .4), (3, .4)); L((-2.8, 1.0), (2.8, 1.0)); [L((x, 1.0), (x, 4.0)) for x in (-2.4, -1.4, -.5, .5, 1.4, 2.4)]; L((-3, 4.0), (3, 4.0)); L((-3, 4.7), (3, 4.7)); L((-3.2, 4.7), (0, 6.4), (3.2, 4.7)); L((-1.6, 8.2), (1.6, 8.2), (1.6, 9.8), (-1.6, 9.8), (-1.6, 8.2))
    return libre(("tpl", hx(c)), 7, 10.6, f)
@gens("verrier", "Verrier", "Glassblower", **PORTE)
def _(C):
    corps(C, "h", MATE, bas=(6.4, etoffe(CREME2, ourlet=.8))); visage(C, "pleine"); cheveux_h(C, chignon=(-2.8, 65.0, -8.8, 4.8), front=66, serre=(59.0, 63.8, 1.9)); bandeau(C, etoffe(CREME*1.02), 61.4, 4.0, 1.9, L=(8.6, 6.4), ruban=3.0, pente=.8)
    s = PETROLE*V3(1.25, 1.24, 1.16); buste(C, etoffe(CREME, raye=.03)); revers(C, etoffe(CREME*1.02), 2.4); jupe(C, etoffe(CREME2*.95), 12, plis=11); pan(C, etoffe(s*.82), 11, 34, -.90, -.30, d=1.0, e=.7, plis=(5, .9))
    m = lambda **k: etoffe(s, u=.08, bord=.14, use=.8, **k); tablier(C, peint(m(ourlet=.8), taches(V3(206, 124, 70), .55, 1.7, .85, lambda S: (8.0-S.b)*.28), taches(V3(226, 160, 100), 1.2, .9, .7, lambda S: (7.0-S.b)*.3)), 7.6, -.29, .31, 7.0, (34.4, 43.8), m(), OR, 5.4, 2.0)
    ceinture(C, etoffe(CUIR2), 35.8, 1.5, 1.6); ceinture(C, etoffe(CUIR*1.1), 34.2, 1.7, 2.2, C.J); noeud(C, etoffe(LIN), 4.4, 33.8, (9, 7), 1.6, 2.6, 2.6)
    for q in (-1, 1): manche(C, q, etoffe(CREME, raye=.04), 38.6, revers_=etoffe(CREME*1.02), h=3.4); bras(C, q, bracelet=(28.4, 3.8, CUIR2*.9))
    o, a = cote(C, -.18, 24, 3.0); outils(C, o+(0, 1.8, 0), (0, a, 0), 2, metal(OR2), tete=OR, pas=2.8, h=4.8, r=.6); sacoche(C, o-(0, 2, 0), (7.4, 9.0, 2.4), cuir(CUIR), cuir(CUIR*1.05), R=(0, a, 0)); o, a = cote(C, .44, 26, 2.4); sacoche(C, o, (5.6, 8.4, 2.6), R=(0, a, 0), attache=None)
    C.os("bassin"); A, B = V3(-15.6, 3.4, 13.4), V3(-6.4, 36.8, 13.8); C.tube([A+(B-A)*t for t in (0, .36)], .95, bois(CUIR, "b"), 7); C.tube([A+(B-A)*t for t in (.36, .52)], .95, bois(CUIR*1.1, "b"), 7); C.tube([A+(B-A)*t for t in (.52, .97)], .85, metal(V3(168, 142, 130)), 7); C.tube([A+(B-A)*t for t in (.96, 1.0)], 1.05, metal(OR2), 7); C.tube([A, A-(B-A)*.02], 1.15, cuir(CUIR2), 7)
    _, p = tenue(C); t = V3(70, 140, 136); g = lambda k=1.: peint(lambda S: base(S, t*k)*(1+.10*ondes(S, 4.)+.16*np.clip(np.sin(S.a*.62+1), 0, 1))[..., None], zone(lambda S: .85*np.clip(1-((S.a+3.2)/.8)**2-((S.b-5.6)/1.5)**2, 0, 1), V3(226, 255, 246)), zone(lambda S: .7*np.clip(1-((S.a+3.6)/.5)**2-((S.b-3.4)/.7)**2, 0, 1), V3(226, 255, 246))); C.tour(p+(-.4, 1.6, .6), [(0, 2.6), (.7, 3.6), (2.0, 5.0), (3.8, 6.0), (5.8, 6.1), (7.6, 5.2), (8.9, 3.6), (9.7, 2.2), (12.6, 1.9)], g(), 16, res=4, haut=False); C.tour(p+(-.4, 14.2, .6), [(0, 2.9), (1.4, 3.0)], g(1.1), 14)
@gens("mosaiste", "Mosaïste", "Mosaicist", bras_g=(-22, 0, 4), avant_g=(-64, -22, 0), bras_d=(-14, 0, -10), avant_d=(-54, 40, 0))
def _(C):
    corps(C, "f"); visage(C); cheveux_f(C); foulard(C, etoffe(ROSE*.98, raye=.10), 2.9, -5.4, .8, bas=-6.0); fleur3(C, (-8.4, 63.4, -3.4), (-1, .3, .5), 3.0, FLEUR2, OR); boucle_oreille(C); [meche(C, (-6.4, y, -7.4), (2.0, 3.6, 2.0), NOIR, (0, 0, 8)) for y in (50.4, 47.4)]
    r = ROSE*V3(1.0, .98, .98); fl = [pose(fleur(k, FLEUR2, V3(240, 170, 130)), a, b, r=q) for a, b, q, k in ((-9, 9.4, 10, 2.1), (-5, 5.4, 50, 1.3), (-12.6, 5.0, 70, 1.4), (9, 9.4, 10, 2.1), (5, 5.4, 50, 1.3), (12.6, 5.0, 70, 1.4), (-1, 9, 0, 1.2), (1.4, 3, 0, 1.0))]
    buste(C, etoffe(CREME)); revers(C, etoffe(CREME*1.02), 2.6); jupe(C, etoffe(ROSE*.9, ourlet=.8), 5.6, plis=14); m = etoffe(CREME, ourlet=.6, bord=.10); tablier(C, peint(m, pose(meandre(7, 2.8, CLE), .4, 1.5), pose(meandre(6, 2.6, CLE), -6.6, 13.6, r=90)), 8.2, -.27, .30, 5.6, (36.6, 43.0), etoffe(CREME*1.02, bord=.14), OR2, 4.6, 1.7)
    ceinture(C, etoffe(PETROLE*1.15), 37.2, 2.4, 1.0); ceinture(C, cuir(CUIR), 34.8, 1.9, 1.7); noeud(C, etoffe(LIN), -.6, 34.2, (7.4, 6), 1.5, 2.4, 2.4); pan(C, cuir(CUIR), 24.4, 33.6, .03, .09, d=2.4, e=.8); pan(C, cuir(CUIR), 26.4, 33.6, -.22, -.15, d=2.2, e=.8)
    for q in (-1, 1): manche(C, q, peint(etoffe(r), zone(lambda S: np.clip((3.8-S.b)*2, 0, 1), CREME), *fl, pose(CERISE(4, 9, 8, 4.4), -10*-q if 0 else 9*q, .3)), 34.4, (4.6, 5.7, 6.4), (4.8, 6.0, 7.2), revers_=etoffe(CREME*1.02), h=1.3); bras(C, q)
    o, a = cote(C, -.44, 22.4, 3.4); C.os("bassin").boite(o-(0, 2, 0), (10.6, 6.8, 5.6), bois(CUIR, "a", 2.4), (0, a, 0)); C.boite(o+(0, 1.4, 0), (11.2, 1.4, 6.2), bois(CUIR*1.1), (0, a, 0)); C.boite(o+rot(0, a, 0)@V3(0, 4.4, -2.6), (10.8, 5.6, 1.0), cuir(CUIR2), (0, a, 0)); [C.boite(o+rot(0, a, 0)@V3(x, 2.8, .6), (2.8, 3.8, 2.6), cuir(k, .12), (0, a, z)) for x, z, k in ((-3.0, 8, V3(236, 190, 150)), (.4, -6, V3(250, 226, 196)), (3.2, 10, V3(214, 150, 110)))]
    _, p = tenue(C); R = rot(-10, -22, 0)@rot(0, 0, -8); C.boite(p+R@V3(-1.8, 5.8, 1.6), (13.4, 13.4, 1.7), bois(BOIS*1.05), R, mats=dict(a=carreau), res=5.2)
def carreau(S):
    """Le panneau de mosaique : une ecaille turquoise sous une arche brique."""
    x, y = S.a+2.4, S.b-.6; r, t = np.hypot(x, y), np.arctan2(y, x); an = r/1.95; k = np.floor(an).astype(int); c = np.array([V3(70, 104, 112), V3(250, 230, 200), V3(70, 104, 112), V3(250, 230, 200), V3(206, 104, 72), V3(236, 196, 156), V3(250, 230, 200), V3(250, 230, 200)])[np.minimum(k, 7)]; n = np.maximum(1, np.round(np.pi*(k+.5)*1.95/2.1)); q = t/np.pi*n; j = (np.abs(an-k-.5) > .42) | (np.abs(q-np.floor(q)-.5) > .5-.09*n/np.maximum(r, .5)*1.0); f = k >= 6; gx, gy = S.a/2.0, S.b/2.0; j = np.where(f, (np.abs(gx-np.floor(gx)-.5) > .42) | (np.abs(gy-np.floor(gy)-.5) > .42), j); h = np.sin(k*7.7+np.floor(q)*3.1+np.where(f, np.floor(gx)*2.3+np.floor(gy)*5.9, 0))*.07; o = c*(1+h)[..., None]; o[j] = V3(150, 112, 84); b = S.bd < 2.2; o[b] = V3(222, 164, 104); return o
# ================================================================== PLANCHE 3 : la cite
CORPS = lambda C: Profil(*[(y, *c) for y, c in zip(C.J.y, C.J.c) if y < 35], *[(y, *c) for y, c in zip(C.T.y, C.T.c) if y > 36])   # la surface d'une traite, des epaules a l'ourlet
def gland(C, o, L=5., c=OR, corde_=None, haut=2., os="bassin"):
    """Un gland de passementerie au bout de son cordon."""
    o = V3(*o); C.os(os).boite(o-(0, haut/2, 0), (.55, haut, .55), etoffe(corde_ if corde_ is not None else c)); C.boite(o-(0, haut+.5, 0), (1.3, 1.1, 1.2), metal(c)); C.boite(o-(0, haut+1+L*.38, 0), (1.7, L*.76, 1.4), peint(etoffe(np.asarray(c)*.98, raye=.25)))
def plaques(c, clou=OR, bord=OR2, pas=3.0, h=3.1, lisere=True):
    """Des ecailles de cuir cloutees : des rangs qui se chevauchent, un clou au milieu, un lisere de bronze."""
    c = np.asarray(c, float)
    def f(S):
        v = S.b/h; i = np.floor(v); y = v-i; u = S.a/pas; j = np.floor(u+.5); x = u-j; o = etoffe(c, u=.06, bord=0)(S)*(1.10-.34*(y > .86)-.22*(np.abs(x) > .44)+.10*(y < .16))[..., None]; k = np.hypot(x*pas, (y-.45)*h); o = melange(o, np.asarray(clou)*(1+.15*((y-.45) > 0)[..., None]), np.clip((.62-k)*4, 0, 1)); o = melange(o, c*.5, np.clip(1-np.abs(k-.8)*5, 0, 1)*.5)
        if lisere: b = np.minimum(np.minimum(S.w/2-np.abs(S.a), S.b), S.h-S.b); o = melange(o, metal(bord)(S), np.clip((.95-b)*3, 0, 1)); o = melange(o, c*.4, np.clip(1-np.abs(b-1.05)*4, 0, 1)*.6)
        return o
    return f
def spaliere(C, sg, m, n=3, r=6.6, y=47.6, h=3.2, ev=.7, haut_=None):
    """Une epauliere : des lames courbes qui s'ouvrent vers le bas, sur le dehors du bras."""
    C.os("bras_g" if sg > 0 else "bras_d")
    for i in range(n): a = np.linspace(-1.75, 1.75, 9); r0, r1 = r*.86+ev*i, r+ev*(i+.5); L = [[V3(sg*(8.6+rr*np.cos(t)*.92), yy, rr*np.sin(t)*1.04*(1 if sg < 0 else -1)*-1) for t in a] for rr, yy in ((r1, y-h*(i+1)*.86-.4), (r0, y-h*i*.86+.2))]; P = np.array(L); P = P if sg > 0 else P; C.drap(P if np.cross(P[0, 5]-P[0, 3], P[1, 4]-P[0, 4])[0]*sg > 0 else P[:, ::-1], m, .7, res=3.6, haut=True)
    C.drap((lambda P: P if np.cross(P[0, 5]-P[0, 3], P[1, 4]-P[0, 4])[1] > 0 else P[:, ::-1])(np.array([[V3(sg*(8.6+rr*np.cos(t)*.92), yy, -rr*np.sin(t)*1.04*sg) for t in np.linspace(-1.75, 1.75, 9)] for rr, yy in ((r*.90, y+.1), (r*.30, y+1.9))])), haut_ or m, .6, haut=True)
def casque(C, c, crin=None, bandeau_=None):
    """Un casque a cimier : la calotte, le frontal, les joues, le peigne de crin (ou de bronze)."""
    C.os("tete"); m = metal(c, .34); q = lambda k, y, z=0.: carre(6.9*k, 7.3*k, 1.5*k, y, 0, z-.2); C.nappe(np.array([q(1.0, 60.6), q(1.0, 62.4), q(.90, 65.0), q(.62, 66.8), q(.34, 67.4)]), m, haut=m); fr = peint(metal(c*1.05, .34), *( [pose(meandre(1, 1.9, c*.52, False), 0, .25, rep=(2.0, 25))] if bandeau_ else [])); C.nappe(np.array([carre(7.4, 7.8, 1.0, y, 0, -.2) for y in (59.8, 62.2)]), fr, res=5.2); C.nappe(np.array([carre(6.6, 7.0, .8, 59.8, 0, -.2), carre(7.4, 7.8, 1.0, 59.8, 0, -.2)]), m); C.nappe(np.array([carre(7.4, 7.8, 1.0, 62.2, 0, -.2), carre(6.8, 7.2, 1.0, 62.6, 0, -.2)]), m)
    C.boite((0, 57.4, -7.0), (13.2, 7.4, 1.4), m); C.boite((0, 53.0, -7.9), (13.0, 1.5, 3.0), m, (24, 0, 0))
    for s in (-1, 1): C.boite((s*6.6, 57.8, -4.6), (1.2, 7.0, 4.2), m); C.boite((s*6.6, 58.6, 2.8), (1.3, 3.6, 6.0), m); C.boite((s*6.6, 53.8, 3.9), (1.3, 7.4, 3.8), m); C.boite((s*6.5, 50.8, 5.0), (1.4, 2.2, 3.0), m); C.boite((s*5.9, 55.4, 6.3), (1.8, 6.4, .9), m); [C.boite((s*7.3, y, z), (.5, .8, .8), metal(OR*1.05)) for y, z in ((58.6, 5.0), (52.4, 3.8))]
    n = 11; k = crin if crin is not None else c*.95
    for i in range(n): a = np.radians(80+i*14.5); o = V3(0, 59.8+7.2*np.sin(a), -.2+7.6*np.cos(a)); C.boite(o+V3(0, np.sin(a), np.cos(a))*3.0, (2.2 if crin is not None else 2.8, 7.4, 1.9), etoffe(k*(1+.08*(i % 2)), raye=.12) if crin is not None else metal(k*(1+.10*(i % 2))), (90-np.degrees(a), 0, 0))
    C.boite((0, 69.0, 3.4), (3.1, 8.2, 2.5), metal(c*1.12, .34), (12, 0, 0)); C.boite((0, 63.8, 7.0), (2.6, 3.6, 1.0), metal(c*1.12, .34), (-24, 0, 0))
def cuirasse(C, c):
    """La cuirasse musclee : pectoraux, abdominaux, bordure."""
    m = metal(c, .22); n = 20; C.os("torse"); C.nappe(rangs(C.T, (34.6, 38, 42.6, 46.0, 47.8), n, d=lambda y, f: .9+0*f), m); q = lambda k: C.T.pt(np.full(n, 47.8), np.linspace(-1, 1, n, endpoint=False), k); C.nappe(np.stack([q(.9), q(-1.4)]), m)
    pl = lambda x0, x1, y0, y1, d, k=1.: C.drap(np.array([devant(C.T, np.linspace(x0, x1, 3), np.full(3, y), d) for y in (y0, y1)]), metal(c*k, .34), .8, haut=True)
    for s in (-1, 1): a, b = sorted((s*.35, s*6.6)); pl(a, b, 41.4, 45.8, 1.7, 1.06); [pl(*sorted((s*.35, s*3.1)), y, y+1.9, 1.5, 1.0) for y in (35.4, 37.5, 39.2)]; pl(*sorted((s*3.6, s*6.6)), 35.6, 40.6, 1.35, .94); bande(C, [(s*5.4, 45.0), (s*5.6, 47.0)], 2.6, metal(c*1.05, .3), d=1.5, e=.9, epaule=True)
    C.nappe(rangs(C.T, (33.8, 35.2), n, d=1.4), metal(c*1.1, .3)); C.nappe(np.stack([rangs(C.T, (33.8,), n, d=0.)[0], rangs(C.T, (33.8,), n, d=1.4)[0]]), m); C.nappe(np.stack([rangs(C.T, (35.2,), n, d=1.4)[0], rangs(C.T, (35.2,), n, d=.6)[0]]), m)
@gens("ancien", "Ancien de la cité", "City Elder", bras_g=(2, 0, 12), avant_g=(-14, 0, 0), bras_d=(4, 0, -9), avant_d=(-10, 0, 0))
def _(C):
    corps(C, "h"); visage(C, "longue", BLANC); cheveux_h(C, BLANC*.98, front=62.0, vol=1.0); laurier(C, -.76, -.10, 58.0, OR*V3(1.0, .98, .9), (3.5, 2.2), 8, 3.9, 7.0); s = SARC*.92; P = CORPS(C)
    buste(C, etoffe(s, raye=.05)); revers(C, etoffe(s*1.04), 2.8, dessous=etoffe(s*1.04)); bande(C, [(-2.4, 47.0), (-.4, 43.8)], 2.0, etoffe(CREME), d=.6, e=.4, col=-1); bande(C, [(2.4, 47.0), (.4, 43.8)], 2.0, etoffe(CREME), d=1.2, e=.4, col=1)
    jupe(C, peint(etoffe(s, raye=.06), galon(0, 5.4, CREME), pose(meandre(1, 3.4, CLE), 0, 1.0, rep=(3.55, 23))), 6.6, plis=13, creux=.8)
    o = devant(P, 5.6, 46.6, 3.0); t = etoffe(CREME, bord=.08); drape(C, "torse", P, [(48.2, .14), (43.6, -.02), (38.4, -.22), (35.6, -.48), (36.4, -.80), (40, -1.12), (46, -1.42)], [(48.6, .34), (41, .22), (33.6, .02), (29.8, -.34), (29.4, -.76), (31.6, -1.12), (38, -1.46)], t, 4, .75, d=2.0, r=16, res=3.2); drape(C, "torse", P, [(48.6, .22), (40, .06), (30, -.03), (20, -.09), (12.4, -.13)], [(48.2, .46), (41, .42), (34, .40), (27, .38), (22.0, .34)], t, 5, .7, d=2.8, r=10, res=3.2)
    C.os("torse"); k = CLE; e0, e1 = P.pt(12.6, .0, 4.4), P.pt(22.2, .34, 4.4); L = 10; pan_ = lambda y, h: np.array([[P.pt(12.4+(22-12.4)*u+dy, -.13+.47*u, 3.9) for u in np.linspace(0, 1, L)] for dy in (y, y+h)]); C.nappe(pan_(.6, 4.0), peint(t, pose(meandre(1, 3.0, k), 0, .5, rep=(3.1, 13))), False, 4.4); drape(C, "torse", P, [(48, .46), (40, .56), (30, .60), (12, .62)], [(48, .70), (40, .86), (30, .92), (10, .96)], etoffe(CREME2), 4, 1.0, d=1.6, r=6); disque(C, o, (.15, .1, 1), 2.7, OR, "torse")
    for x, y, c in ((-6.6, 30.6, ROUGE*.8), (-4.8, 28.6, OR), (-2.4, 32.6, OR*.95)): gland(C, devant(C.J, x, y+3, 1.4), 5, c, ROUGE*.8, 3)
    for q in (-1, 1): m = peint(etoffe(s, raye=.05), *[pose(VF(ECUME, s, 2.9, (2, 3)), a, 1.8) for a in (-9, 9, 25, -25)]); manche(C, q, m if q < 0 else etoffe(CREME), 36.6 if q < 0 else 35, (5.0, 6.0, 6.6), revers_=etoffe(s*1.02) if q < 0 else etoffe(CREME*1.02), h=1.2); bras(C, q)
def pendeloques(C, o, n=3, L=10.):
    C.os("tete"); o = V3(*o)
    for i in range(n): p = o+V3(-.4*i, -.3*i, -1.7*i); C.boite(p-(0, L*.3, 0), (.45, L*.6, .45), metal(OR)); C.boite(p-(0, L*.74, 0), (.9, L*.30, .9), metal(OR*.95))
@gens("dame", "Dame de la cour", "Noblewoman", bras_g=(2, 0, 14), avant_g=(-22, 0, 0), bras_d=(2, 0, -14), avant_d=(-22, 0, 0))
def _(C):
    corps(C, "f"); C.J = JL; visage(C, levre=V3(206, 116, 100)); cheveux_f(C, NOIR*.86, chignon=(-2.2, 65.2, -9.6, 6.0)); boucle_oreille(C); fleur3(C, (-8.6, 61.6, -3.8), (-1, .1, .5), 3.0, FLEUR, OR); epingles(C, (-7.0, 60.0, -6.0), [((-5.6, .8, -3), (2, .4, 1)), ((-5.6, -1.4, -3), (2, -1.4, 1))], tetes=True, r=.5); pendeloques(C, (-9.6, 59.4, -6.2), 4, 12); laurier(C, -.30, .02, 65.0, OR, (1.6, 1.2), 4, 2.4, .8)
    r = PALE*V3(.95, .88, .87); buste(C, etoffe(r), ouvert=3.6, col=6.4); revers(C, etoffe(r*1.04), 3.0, col=6.4); C.os("torse").tube([devant(C.T, x, y, .5) for x, y in ((-2.6, 47.8), (-1.4, 46.6), (0, 46.0), (1.4, 46.6), (2.6, 47.8))], .28, metal(OR), 4)
    jupe(C, peint(etoffe(r, raye=.04), galon(0, 5.6, CREME), pose(meandre(1, 3.6, CLE), 0, 1.3, rep=(3.75, 29))), .3, plis=17, creux=1.5, r=4); s = PETROLE*V3(1.15, 1.25, 1.25)
    drape(C, "bassin", C.J, [(34.6, .02), (31, .16), (25.6, .34), (22, .5)], [(34.6, .20), (33.6, .30), (33, .40), (32, .5)], etoffe(CREME), 3, .7, d=.8); drape(C, "bassin", C.J, [(34.6, -.02), (31, -.16), (25.6, -.34), (22, -.5)], [(34.6, -.20), (33.6, -.30), (33, -.40), (32, -.5)], etoffe(CREME), 3, .7, d=.8)
    ceinture(C, etoffe(s, bord=.12), 36.8, 5.6, .6); [ceinture(C, metal(OR2), y, .7, .9) for y in (39.3, 34.4)]; ceinture(C, etoffe(OCRE), 36.8, 1.0, 1.0); noeud(C, etoffe(OCRE*1.04), 1.4, 36.6, (10.5, 9), 1.5, 1.6, 2.6, prof=CORPS(C), ecart=.9); pan(C, etoffe(ROUGE*.7), 23.6, 34, .03, .10, d=1.0, e=.5)
    for q in (-1, 1):
        disque(C, devant(C.T, q*5.4, 46.6, 1.6), (q*.3, .4, 1), 1.7, OR, "torse"); m = peint(etoffe(r*1.01), galon(0, 1.5, CREME), pose(CERISE(3, 12, 11, 12, ROSES), 11*q, 1.8), pose(CERISE(5, 9, 9, 9, ROSES), 0, 2.0))
        manche(C, q, m, 27.6, (3.9, 5.6, 8.6), (4.2, 6.0, 7.6), dedans=(226, 190, 170), pointe=3.4, res=4.6); C.os("bras_g" if q > 0 else "bras_d"); x = q*9.6; w = np.linspace(-1, 1, 5); P = np.array([[V3(x+q*(2.0+3.4*(1-abs(t))*.4+a), y+1.4*t, -1.0+t*6.4) for t in (w if q < 0 else -w)] for y, a in ((11.0, 2.6), (20, 2.2), (30.0, 1.4))]); C.drap(P, peint(etoffe(r), galon(0, 1.3, CREME), pose(CERISE(9, 11, 9, 11, ROSES), 0, 2.2)), .9, dedans=etoffe(CREME2), res=4.6); bras(C, q, haut=False)
@gens("servante", "Prêtresse des cerisiers", "Shrine Maiden", bras_g=(2, 0, 11), avant_g=(-16, 0, 0), bras_d=(2, 0, -11), avant_d=(-16, 0, 0))
def _(C):
    corps(C, "f", chaussure="geta"); visage(C, levre=V3(214, 130, 110)); cheveux_f(C, NOIR*.84, chignon=(-2.4, 65.0, -9.6, 5.4)); fleur3(C, (-8.8, 61.8, -4.0), (-1, .1, .5), 3.0, FLEUR2, OR); C.os("tete").tube([(-5.6, 65.0, -4), (-3.0, 67.0, -3.4), (1.6, 67.0, -3)], .9, etoffe(ROUGE), 5); C.boite((1.0, 66.8, -3.0), (4.6, 1.9, 1.7), etoffe(ROUGE), (0, 0, -14)); [C.drap(np.array([[(-8.4+w*.8, 58.6-l*t, -4.8+z-t*.6) for w in (-1, 1)] for t in (1, .5, 0)]), etoffe(ROUGE*.95), .5) for l, z in ((9.6, 0), (8.0, -2))]
    k = CREME; r = V3(214, 128, 116); buste(C, etoffe(k)); revers(C, etoffe(k*1.02), 2.8, dessous=etoffe(k*1.0)); C.os("torse").drap(np.array([[devant(C.T, -3.4+w*.7, y, 1.7) for w in (-1, 1)] for y in (39.6, 44, 48)]), etoffe(ROUGE), .5); fleur3(C, devant(C.T, 4.4, 43.2, 1.7), (.2, .1, 1), 2.2, OR2, OR, "torse")
    jupe(C, etoffe(r, ourlet=.9, u=.06), 7.6, plis=14, creux=1.3); ceinture(C, etoffe(ROUGE*.98, bord=.14), 36.4, 4.6, .6); ceinture(C, etoffe(CREME), 35.4, .9, 1.0); noeud(C, etoffe(CREME), .4, 35.2, (3, 3), .9, 1.6, 3.0, prof=CORPS(C)); [gland(C, devant(CORPS(C), x, 32.4, 2.4), 5, CREME*1.0, CREME, 1.4) for x in (-.8, 1.8)]
    for q in (-1, 1): m = peint(etoffe(k), pose(CERISE(3, 14, 10, 10), 10*q, 2.0), pose(CERISE(6, 8, 6, 6), 2.5*q, 2.0)); manche(C, q, m, 25.6, (4.0, 5.4, 7.4), (4.4, 6.0, 8.0), revers_=etoffe(k*1.02), dedans=(230, 200, 176), pointe=2.6, h=1.2, res=4.6); bras(C, q)
@gens("garde", "Garde", "Guard", bras_g=(2, 0, 9), avant_g=(-8, 0, 0), bras_d=(2, 0, -9), avant_d=(-8, 0, 0))
def _(C):
    corps(C, "h", MATE, "lacets"); visage(C, "bouc"); casque(C, BRONZE, ROUGE*V3(.78, .62, .66)); s = PETROLE*V3(1.05, 1.16, 1.16)
    buste(C, etoffe(CREME, raye=.03)); cuirasse(C, BRONZE*1.02); jupe(C, etoffe(SARC*.9, ourlet=.9), 11.4, plis=14, creux=1.2); pan(C, etoffe(CREME2, ourlet=.7), 17.6, 33, -.97, .97, d=.9, e=.6, plis=(17, .7), r=2)
    for a, b in ((-.42, -.10), (.13, .42), (-.86, -.46), (.46, .86)): pan(C, plaques(s, lisere=False), 20.4, 34, a, b, d=2.0, e=.8, res=4)
    pan(C, plaques(s), 18.4, 34.4, -.10, .15, d=2.7, e=.8, res=5.2); ceinture(C, etoffe(PETROLE), 34.0, 1.8, 2.6, C.J); noeud(C, etoffe(CREME), .8, 34, (3, 3), 1.0, 3.2, 2.6); [gland(C, devant(C.J, x, 32, 3.8), 5.4, CREME, CREME, 1.0) for x in (-.4, 2.2)]
    for q in (-1, 1): manche(C, q, etoffe(CREME, raye=.05), 38.0, (4.6, 5.1, 5.6), revers_=etoffe(CREME*1.01), h=1.4); spaliere(C, q, plaques(BRONZE*.84, OR, OR2, 2.9, 3.0), 2, 7.4, 48.6, 4.2, 1.0, metal(BRONZE, .3)); bras(C, q, bracelet=(28.0, 5.6, CUIR2*.92))
@gens("guerriere", "Guerrière", "Warrior", bras_g=(2, 0, 9), avant_g=(-8, 0, 0), bras_d=(2, 0, -9), avant_d=(-8, 0, 0))
def _(C):
    corps(C, "f"); visage(C, levre=V3(206, 116, 100)); cheveux_f(C); fleur3(C, (-8.6, 63.0, -4.4), (-1, .15, .45), 2.9, FLEUR2, OR); laurier(C, -.34, -.08, 64.8, OR, (1.6, 1.2), 3, 2.4, .6); boucle_oreille(C); C.os("tete").drap(np.array([[(-9.0+w*.9, 57.0-9*t, -8.0-t*2.4) for w in (-1, 1)] for t in (1, .5, 0)]), etoffe(SARC), .5); pendants(C, (-8.4, 60.0, -5.6), 1, 6)
    s = PETROLE*V3(1.05, 1.18, 1.18); buste(C, etoffe(CREME), ouvert=2.6); revers(C, etoffe(CREME*1.02), 2.0); bavette(C, etoffe(s, u=.07), 6.8, 36, 42.6); [bande(C, [(q*4.6, 47.2), (q*3.0, 43.6), (-q*1.4, 39.8), (-q*4.0, 37)], 4.6, etoffe(s*1.02, u=.07, bord=.1), d=1.4+.5*(q > 0), e=.8, col=q) for q in (-1, 1)]; [bande(C, [(q*3.0, 46.4), (q*1.2, 43.2), (-q*2.8, 39.2), (-q*4.4, 37.6)], .8, etoffe(OR2), d=2.0+.5*(q > 0), e=.4) for q in (-1, 1)]; fleur3(C, devant(C.T, 4.6, 43.2, 2.6), (.2, 0, 1), 1.9, FLEUR2, OR, "torse")
    pan(C, etoffe(PRUNE*V3(1.05, .82, .9)), 8.6, 33, -.98, -.52, d=2.0, e=.7, plis=(4, 1.0)); pan(C, etoffe(PRUNE*V3(1.05, .82, .9)), 11, 33, .56, .98, d=2.0, e=.7, plis=(4, 1.0)); jupe(C, peint(etoffe(CREME, ourlet=.8), pose(meandre(1, 3.0, CLE), 0, 1.6, rep=(3.15, 25))), 6.6, plis=14, creux=.8)
    for a, b in ((-.58, -.17), (.24, .58)): pan(C, plaques(s), 24.4, 33.6, a+.03, b-.03, d=2.9, e=.8, res=5.2); pan(C, plaques(s), 16.6, 26, a, b, d=2.0, e=.8, res=5.2)
    ceinture(C, etoffe(PETROLE), 37.2, 2.4, 1.2); ceinture(C, metal(OR2), 38.8, .7, 1.5); ceinture(C, etoffe(ROUGE*V3(.9, .7, .8)), 34.6, 2.2, 1.4); noeud(C, etoffe(ROUGE*V3(.9, .7, .8)), .2, 34.0, (3, 3), 1.4, 2.2, 3.0); gland(C, devant(C.J, .2, 32.6, 3.0), 5.6, ROUGE*V3(.85, .65, .75), None, 2.0)
    for q in (-1, 1): manche(C, q, etoffe(CREME, raye=.05), 37.4, (4.2, 4.8, 5.2), revers_=etoffe(CREME*1.01), h=1.4); spaliere(C, q, plaques(s, pas=2.8, h=2.9), 2, 7.2, 48.2, 4.2, 1.0, metal(OR2, .3)); bras(C, q, bracelet=(28.0, 5.6, CUIR2*.92))
@gens("capitaine", "Capitaine", "Captain", bras_g=(2, 0, 9), avant_g=(-8, 0, 0), bras_d=(2, 0, -9), avant_d=(-8, 0, 0))
def _(C):
    corps(C, "h", MATE); visage(C, "bouc"); casque(C, BRONZE*.98, None, True); s = PETROLE*V3(1.05, 1.18, 1.18); P = CORPS(C)
    buste(C, etoffe(CUIR2)); cuirasse(C, BRONZE*.66); jupe(C, peint(etoffe(CREME2, ourlet=.8), pose(meandre(1, 2.8, CLE*1.15), 0, 1.4, rep=(3.9, 21))), 6.8, plis=13); pan(C, etoffe(SARC*.85), 11.6, 33, -.97, .97, d=.9, e=.6, plis=(15, .7), r=2)
    for a, b, y in ((-.46, -.17, 15.6), (.19, .46, 15.6), (-.78, -.50, 15.6), (.50, .78, 15.6)): pan(C, plaques(s), y, 33.8, a, b, d=2.0, e=.8, res=4.2)
    pan(C, plaques(s, pas=2.8), 12.4, 34.4, -.09, .15, d=2.9, e=.8, res=5.2); ceinture(C, etoffe(PETROLE), 34.4, 2.4, 2.2, C.J); ceinture(C, metal(OR2), 35.8, .8, 2.0); noeud(C, etoffe(CREME), .8, 34.2, (3, 3), 1.0, 3.2, 3.0); [gland(C, devant(C.J, x, 32, 4.0), 6.0, CREME, CREME, 1.6) for x in (-.4, 2.2)]
    for q in (-1, 1): bras(C, q, bracelet=(28.0, 5.0, CUIR2*.92))
    c = etoffe(CREME, bord=.08); me = peint(c, pose(meandre(1, 3.2, CLE), 0, 1.4, rep=(3.35, 17))); cape(C, me, -1, 24.4, 1.2, tour=(-2.75, 1.05), kz=.70, biais=(1.42, 1.36, 1.24, 1.02, .82, .52)); cape(C, peint(c, pose(VF(ECUME, SARC, 3.2, (2, 3, 4)), 9, .6), pose(VF(ECUME, SARC, 3.2, (2, 3, 4)), -13, .6), galon(0, .8, SARC)), -1, 7.0, -1.0, ev=1.16, tour=(-2.8, .72), kz=.72, biais=(1.2, 1.1, 1.0, .72, .46, .22)); cape(C, c, 1, 34.0, .2, tour=(-1.9, 1.15), biais=(1.42, 1.36, 1.22, .95, .62, .20))
    drape(C, "torse", C.T, [(48.8, -.5), (47.4, -.24), (45.8, 0), (47.0, .28), (48.6, .5)], [(46.6, -.62), (43.8, -.32), (41.8, -.02), (43.2, .34), (46, .62)], etoffe(CREME*1.02), 3, .35, d=3.6, r=13); disque(C, devant(C.T, -3.0, 45.4, 5.4), (-.1, .1, 1), 3.0, OR, "torse"); gland(C, devant(C.T, -3.0, 43, 5.0), 5.0, OR*.98, OR2, 2.4, "torse")
def palme(c):
    """Un rameau de laurier dore, qui monte en courbe."""
    def f(d, P):
        q = lambda t: (-3.6+7.0*t, .8+1.6*t+6.6*t*t); d.line(P([q(t) for t in np.linspace(0, 1, 12)]), fill=hx(c), width=int(.24*K_), joint="curve")
        for i, t in enumerate(np.linspace(.08, .92, 6)): a = np.degrees(np.arctan2(1.6+13.2*t, 7.0)); [feuille_(d, P, *q(t), a+s_*46, 2.7-.7*t, .84-.2*t, c) for s_ in (-1, 1)]
        feuille_(d, P, *q(.98), 66, 2.2, .9, c)
    return libre(("pal", hx(c)), 11.4, 12, f)
def cape(C, m, sg, y0, d, ev=1., tour=(-1.9, 1.25), res=3.6, dz=0., kz=.66, biais=None):
    """Une cape jetee sur un bras, de l'epaule a y0."""
    C.os("torse"); h = 50.4-y0; L = []
    for v, r, y in ((1, 18.8, y0), (.6, 18.6, 50.4-h*.6), (.32, 17.4, 50.4-h*.32), (.13, 14.6, 50.4-min(5.0, h*.16)), (.04, 9.6, 49.6), (0, 4.8, 50.9)): L.append([V3(sg*(r+d*min(1, v*4))*(1+(ev-1)*v)*np.cos(f)*(1 if np.cos(f) > 0 else .8), y-(1.6*np.cos(f)*v if y0 > 10 else 0), (r*kz+d*min(1, v*4))*(1+(ev-1)*v)*(np.sin(f) if np.cos(f) > 0 else -abs(np.sin(f))**.45)+dz*min(1, v*3)+(.8 if j % 2 else 0)*v) for j, f in enumerate(np.linspace(tour[0], tour[1] if biais is None else np.interp(v, (0, .04, .13, .32, .6, 1), biais), 15))])
    P = np.array(L); P = P if sg < 0 else P[:, ::-1]; C.drap(P, m, .8, res=res, haut=True)
@gens("philosophe", "Philosophe", "Philosopher", bras_g=(-20, 0, 4), avant_g=(-70, -20, 0), bras_d=(4, 0, -8), avant_d=(-8, 0, 0))
def _(C):
    corps(C, "h"); visage(C, "pleine"); cheveux_h(C, front=61.2, vol=1.5); P = CORPS(C); s = SARC*.95
    buste(C, etoffe(CREME, raye=.03), ouvert=3.4, col=7.0); revers(C, etoffe(CREME*1.02), 2.6, col=7.0); jupe(C, peint(etoffe(CREME, ourlet=.9), pose(meandre(1, 3.2, CLE), 0, 1.8, rep=(3.35, 25))), 5.4, plis=14, creux=.9); t = etoffe(s, raye=.03, bord=.1); bd = lambda S, o: melange(o, ECUME, np.clip((.7-np.minimum(S.b, 9))*3, 0, 1))
    drape(C, "torse", P, [(48.4, .16), (42, .02), (35, -.18), (28, -.44), (25, -.80), (30, -1.14), (40, -1.40)], [(48.6, .44), (39, .34), (29, .10), (18.5, -.24), (12.6, -.80), (14.6, -1.14), (22, -1.44)], t, 6, .8, d=1.9, r=18, res=3.4)
    C.os("torse"); L = 14; q = lambda u, h: P.pt(np.interp(u, (0, .25, .5, .75, 1), (39, 29, 18.5, 14.0, 12))+h, np.interp(u, (0, .25, .5, .75, 1), (.34, .10, -.24, -.55, -.90)), 3.5); C.nappe(np.array([[q(u, h) for u in np.linspace(1, 0, L)] for h in (-.3, 6.4)]), peint(t, bd, *[pose(VF(ECUME, s, 2.5, (1, 2, 3)), x, 1.3) for x in (-13, -1.4, 10)]), False, 4.4)
    cape(C, peint(t, pose(VF(ECUME, s, 2.7, (2, 3)), 8, .9), pose(VF(ECUME, s, 2.7, (2, 3)), -6, .9), galon(0, .7, ECUME)), 1, 14, -2.4, tour=(-1.5, 1.1)); o = devant(P, 5.4, 45.4, 3.6); disque(C, o, (.2, .1, 1), 2.4, OR, "torse"); C.os("torse").tube([o, o-(0, 7, -.6), o-(0, 14, -1)], .35, metal(OR), 4); gland(C, devant(P, 6.4, 27, 4.2), 6, OR, OR2, 2.4)
    for q in (-1, 1): manche(C, q, etoffe(CREME, raye=.05), 37.6, (4.8, 5.6, 6.2), revers_=etoffe(CREME*1.02), h=1.3); bras(C, q, bracelet=(28.6, 2.6, CUIR2*.95) if q < 0 else None)
    _, p = tenue(C); R = rot(16, 0, -30); C.tour(p+R@V3(0, -3.4, 0), [(0, 2.4), (14.6, 2.9)], peint(etoffe(V3(250, 226, 190), bord=.12), zone(lambda S: np.abs(S.a % 8.4-4) < .18, V3(196, 156, 116))), 12, R=R, haut=False); C.bouchon(np.array([p+R@V3(2.9*np.sin(a), 11.2, 2.9*np.cos(a)) for a in np.linspace(-np.pi, np.pi, 12, endpoint=False)]), lambda S: melange(base(S, V3(244, 214, 176)), V3(120, 84, 60), np.clip((np.abs((np.hypot(S.a, S.b-S.h/2)-np.arctan2(S.b-S.h/2, S.a)*.16) % 1.0-.5) < .17)*1., 0, 1)), 6); C.tour(p+R@V3(0, 1.2, 0), [(0, 3.0), (1.2, 3.0)], metal(OR2), 12, R=R)
@gens("astronome", "Astronome", "Astronomer", bras_g=(-12, 0, 8), avant_g=(-96, 4, 0), bras_d=(0, 0, -8), avant_d=(-18, 8, 0))
def _(C):
    corps(C, "f"); C.J = JL; P = CORPS(C); visage(C, levre=V3(206, 122, 104)); cheveux_f(C, NOIR*.92, chignon=(-2.6, 65.0, -9.8, 5.8)); boucle_oreille(C); C.os("tete"); lune = [V3(-8.6, 62.0, -4.6)+rot(0, -62, 0)@V3(2.9*np.cos(a), 2.9*np.sin(a), 0) for a in np.linspace(.5, 4.6, 8)]; C.tube(lune, (.3, .6, .85, .95, .95, .85, .6, .3), metal(OR), 5); C.boite((-9.0, 62.0, -4.4), (.8, 1.8, 1.8), metal(OR*1.05), (45, 0, 0)); laurier(C, -.36, -.12, 64.8, OR, -.4, 3, 2.8); pendeloques(C, (-8.8, 59.4, -6.0), 2, 13)
    s = PETROLE*V3(1.10, 1.22, 1.25); st = [pose(etoile(k, OR*1.02), a, b, r=0) for a, b, k in ((-6, 9.6, 2.6), (2.6, 15, 3.0), (-1.4, 6.6, 1.9), (7.6, 9.0, 1.6), (-11, 14.6, 1.6), (-3.6, 14.6, 1.1), (5.6, 20.6, 1.5), (11.4, 14.4, 2.2), (-14.6, 8, 2.2), (0, 20.6, 1.0), (14.6, 7.6, 1.4), (18, 13, 2.2), (-19, 13, 1.8), (22, 7.6, 1.4), (-24, 7, 2.0))]
    buste(C, etoffe(CREME)); revers(C, etoffe(CREME*1.02), 3.0); jupe(C, peint(etoffe(s, raye=.04), *st, galon(0, 4.6, CREME), pose(meandre(1, 3.0, CLE), 0, .9, rep=(3.15, 33)), pose(VF(ECUME, s, 3.3, (1, 2, 3, 3)), 10.5, .2)), .3, plis=16, creux=1.0, r=4)
    t = etoffe(CREME, bord=.08); drape(C, "bassin", C.J, [(34.8, .12), (30, .04), (22, -.12), (13.6, -.40), (7.4, -.90), (8, -1.42)], [(34.8, -.46), (32, -.52), (30, -.62), (29, -.76), (29, -1.0), (31, -1.42)], t, 6, .9, d=1.2, r=14, res=3.2); C.os("bassin"); q = lambda u, h: C.J.pt(np.interp(u, (0, .25, .5, .75, 1), (34.4, 30, 22, 13.6, 8))+h, np.interp(u, (0, .25, .5, .75, 1), (.12, .04, -.12, -.40, -.90)), 2.8); C.nappe(np.array([[q(u, h) for u in np.linspace(1, .04, 14)] for h in (-.2, 3.6)]), peint(t, pose(meandre(1, 2.7, CLE), 0, .5, rep=(2.85, 15))), False, 4.4); drape(C, "bassin", C.J, [(34.8, .30), (24, .34), (12, .38), (3, .40)], [(34.8, .56), (24, .66), (12, .74), (2, .80)], t, 4, 1.0, d=1.2, r=6)
    pr_ = PRUNE*V3(.92, .92, 1.1); ceinture(C, etoffe(pr_, bord=.14), 36.8, 5.0, .7); ceinture(C, metal(OR2), 38.4, .8, 1.0); ceinture(C, metal(OR2), 35.6, .8, 1.0); disque(C, devant(P, 5.0, 35.8, 2.4), (.4, .1, 1), 1.5, OR, "torse"); [gland(C, devant(P, x, y, 2.6), 5, c, pr_, h) for x, y, c, h in ((4.6, 34.6, pr_*1.3, 8), (6.4, 34.6, OR2, 6), (7.4, 34.0, OR2, 11))]
    m = peint(t, pose(CERISE(3, 14, 11, 11), -11, 9), pose(CERISE(5, 10, 8, 8), -10, .8)); cape(C, peint(t, pose(CERISE(3, 13, 12, 13), 10, 13.5), pose(CERISE(5, 11, 10, 10), 10.4, 2.4), pose(CERISE(7, 11, 10, 10), -4, 6), galon(0, .9, CREME*1.04)), -1, 11.0, -1.0, tour=(-1.75, .42), dz=-3.4, res=5.2); C.os("bras_d").tour((-10.6, 42.6, 0), [(0, 5.0), (1.2, 5.0)], etoffe(ROSE*.92), 10)
    manche(C, 1, t, 31.4, (4.2, 5.2, 6.4), (4.4, 5.6, 7.4), revers_=etoffe(CREME*1.02), dedans=(226, 196, 172), h=1.2, pointe=3.0); manche(C, -1, t, 38, (4.2, 4.6, 4.8)); bras(C, 1); bras(C, -1); C.os("avant_d"); [C.nappe(np.array([carre(3.5, 3.5, .8, y, -10.9) for y in (a, a+.9)]), metal(OR), bas=metal(OR), haut=metal(OR)) for a in (28.6, 30.2)]
    _, p = tenue(C); o = p+V3(0, 9.4, .4); C.tour(p+V3(0, .4, .2), [(0, 2.2), (1.0, 2.0), (1.9, .9), (3.4, .8)], metal(OR2), 8); g = metal(OR2*1.02); ce = lambda R, r, e: C.tube([o+rot(*R)@V3(r*np.cos(a), r*np.sin(a), 0) for a in np.linspace(0, 2*np.pi, 17)[:-1]], e, g, 5, ferme=True); ce((0, 20, 0), 6.0, .52); ce((0, -58, 0), 5.7, .45); ce((78, 0, 10), 6.6, .62); ce((0, 74, 0), 5.8, .42); C.tour(o, [(-1.5, .7), (0, 1.6), (1.5, .7)], metal(OR*1.05), 8); C.boite(o, (.5, 11.6, .5), g); C.boite(o+(0, 7.4, 0), (1.5, 1.5, 1.5), metal(OR), (0, 20, 45))
def etoile(r, c):
    def f(d, P): d.polygon(P([(k*np.cos(a), r*1.1+k*np.sin(a)) for i, a in enumerate(np.linspace(np.pi/2, np.pi*2.5, 17)[:-1]) for k in ((r, r*.20, r*.52, r*.20)[i % 4],)]), fill=hx(c))
    return libre(("eto", r, hx(c)), 2.3*r, 2.3*r, f)
@gens("voyageur", "Voyageur", "Wanderer", bras_g=(2, 0, 9), avant_g=(-10, 0, 0), bras_d=(4, 0, -9), avant_d=(-10, 0, 0))
def _(C):
    corps(C, "h", chaussure="geta"); visage(C, ombre=.25); cheveux_h(C, haut=False, bas=50.4); [meche(C, (q*6.0, 56.4, 4.6), (1.8, 11, 2.2), NOIR) for q in (-1, 1)]; chapeau(C, r=16.4, incl=(-3, 0, 2)); C.os("tete").tube([(-6.9, 61, 3.4), (-7.0, 56, 3.8), (-6.6, 50, 4.4), (-6.4, 45.6, 5.0)], .42, cuir(CUIR), 5); C.boite((-6.4, 42.6, 5.2), (1.6, 5.4, 1.2), cuir(CUIR*1.1)); C.tube([(6.9, 61, 3.4), (7.0, 56, 3.8), (6.2, 50.6, 4.4)], .42, cuir(CUIR), 5)
    s = SARC*V3(.95, .96, .98); buste(C, etoffe(CREME, raye=.03)); revers(C, etoffe(CREME*1.02), 3.0); bande(C, [(4.2, 47.2), (2.2, 43.8), (-1.6, 39.6), (-4.2, 36)], .8, etoffe(CUIR), d=1.7, e=.4, col=1); bande(C, [(5.0, 47.0), (5.4, 42), (5.2, 36)], .8, etoffe(CUIR), d=1.5, e=.4, col=1)
    jupe(C, etoffe(s, ourlet=.9), 8.6, plis=11, creux=1.7); pan(C, peint(etoffe(CREME, ourlet=.8), pose(meandre(2, 2.8, CLE), 0, 1.2)), 17, 34, .29, .42, d=1.8, e=.8, res=5.2); pan(C, etoffe(s*.7), 9.0, 30, -.012, .012, d=.6, e=.4)
    ceinture(C, etoffe(PETROLE), 36.6, 1.6, .9); ceinture(C, etoffe(CUIR2, bord=.14), 34.8, 1.8, 1.2); ceinture(C, etoffe(CREME2), 33.8, .8, 1.8, C.J); noeud(C, etoffe(CREME), 1.0, 34.0, (9, 8), 1.4, 2.0, 3.2, ecart=1.0)
    for q in (-1, 1): manche(C, q, peint(etoffe(CREME, raye=.03), *([pose(VF(ECUME, SARC, 2.6, ((1), (2), 3)), a, 5.0) for a in (-9, 25)] if q < 0 else []), pose(meandre(1, 2.8, CLE), 0, 1.2, rep=(2.9, 15))), 36.6, (5.0, 6.0, 6.8), revers_=etoffe(CREME*1.02), h=1.1); bras(C, q, bracelet=(28.0, 4.8, CUIR2*.92))
    o, a = cote(C, -.30, 24.6, 2.6); R = rot(0, a, 0); C.os("bassin"); c = V3(224, 168, 96); [C.tube([o+R@V3((2.0+i*.85)*np.cos(t)*(1.0), (5.8+i*.7)*np.sin(t)-.8*i, .5*(i % 2)) for t in np.linspace(0, 2*np.pi, 13)[:-1]], .62, peint(etoffe(c, bord=.1), zone(lambda S: .35*(np.sin(S.b*5+S.a*2) > .2), c*.6)), 5, ferme=True, res=3) for i in range(3)]; C.boite(o+R@V3(0, 5.0, 1.0), (4.2, 3.0, 2.0), etoffe(c), R); C.boite(cote(C, -.30, 32, 2.2)[0], (1.8, 5, .8), cuir(CUIR), (0, a, 0)); gland(C, o+R@V3(0, -6.8, 1.0), 4.4, c, c, 1.4)
@gens("marchand", "Marchand", "Merchant", bras_g=(2, 0, 11), avant_g=(-14, 0, 0), bras_d=(2, 0, -11), avant_d=(-14, 0, 0))
def _(C):
    corps(C, "h"); visage(C, "fine"); cheveux_h(C, chignon=(-3.4, 63.4, -9.2, 4.6), front=61.0); C.os("tete").tour((-2.7, 62.6, -6.4), [(0, 4.5), (1.7, 4.5)], etoffe(ROUGE), 10, R=(-56, 0, 14)); [C.drap(np.array([[(-7.4+w*.9-q*1.4-t*1.6, 60-l*t, -8.6-t*1.4+q) for w in (-1, 1)] for t in (1, .5, 0)]), etoffe(ROUGE), .5) for q, l in ((0, 10), (1, 8))]; boucle_oreille(C, OR, True)
    f = V3(188, 116, 52); buste(C, etoffe(CREME)); revers(C, etoffe(CREME*1.02), 2.6, dessous=etoffe(CREME)); bande(C, [(3.6, 47.4), (1.4, 44), (-2.4, 39.6)], 1.8, peint(etoffe(CUIR2), pose(meandre(1, 1.4, OR, False), 0, .2, rep=(1.6, 13))), d=1.6, e=.5, col=1, res=5); jupe(C, peint(etoffe(CREME, ourlet=.9), pose(meandre(1, 3.2, CLE), 0, 1.7, rep=(3.35, 25))), 5.4, plis=15, creux=1.1)
    RO = (V3(252, 190, 178), V3(255, 212, 200)); ce = lambda k: [pose(CERISE(k+i, 10, 10, 11, RO), a, b) for i, (a, b) in enumerate(((22, 2.4), (-22, 2.4), (10.6, 4), (-10.6, 4), (0, 3), (28, 12), (-28, 12)))]; m = peint(etoffe(f, u=.06), *ce(3), galon(0, .9, V3(226, 166, 96))); manteau(C, etoffe(f, u=.06), 11.4, .20, 3.0, xb=6.2, bord=etoffe(f*1.06, bord=.12), gap=.10, mj=m, dedans=etoffe(f*.7), d=1.6)
    ceinture(C, etoffe(CUIR2, bord=.14), 35.6, 3.2, 1.0); ceinture(C, etoffe(CUIR), 34.0, 1.2, 1.6); noeud(C, etoffe(OR2), 2.6, 33.8, (4, 3), 1.0, 2.4, 2.8); [gland(C, devant(C.J, x, 31.4, 3.4), 5.6, c, c, h) for x, c, h in ((1.4, CUIR*1.1, 2), (3.4, OR2, 4.2))]
    bande(C, [(5.4, 47.0), (2.0, 42), (-2.4, 37), (-5.0, 33.8)], 2.4, cuir(CUIR2*1.12), d=2.8, e=.8, col=1); o, a = cote(C, -.20, 22.4, 4.4); C.os("bassin"); R = rot(0, a, 0); C.boite(o, (11.4, 10.6, 6.0), cuir(CUIR2*1.02, .25), R); C.boite(o+(0, 5.6, 0), (12.2, 2.6, 6.8), cuir(CUIR2*1.12, .25), R); C.boite(o+R@V3(0, 7.0, 0), (9.4, 1.6, 5.0), peint(cuir(OR2), pose(meandre(4, 1.3, CUIR2, False), 0, .1)), R, res=5); fleur3(C, o+R@V3(0, .4, 3.4), R@V3(0, 0, 1), 2.6, OR, OR*1.1, None)
    for q in (-1, 1): manche(C, q, peint(etoffe(f, u=.06), pose(CERISE(3, 11, 11, 13, RO), 11*q, 1.6), pose(CERISE(6, 8, 8, 10, RO), 1*q, 2.0), galon(0, .9, V3(226, 166, 96))), 28.4, (5.2, 6.6, 8.0), (5.2, 6.6, 7.6), dedans=(130, 78, 36), pointe=2.4, res=5.2); bras(C, q)
@gens("pretresse", "Grande prêtresse", "High Priestess", bras_g=(-14, 0, -2), avant_g=(-66, -58, 0), bras_d=(-14, 0, 2), avant_d=(-66, 58, 0))
def _(C):
    corps(C, "f"); C.J = pr((36, 7.6, 5.4, 3.1), (30, 8.8, 6.6, 3.1), (12, 11.6, 9.4, 2.8), (0, 16.0, 13.6, 2.7)); P = CORPS(C); visage(C, levre=V3(210, 120, 104)); cheveux_f(C, NOIR*.8, chignon=None); C.os("tete"); N = NOIR*.8
    for x in np.linspace(-5.4, 5.4, 5): C.nappe(np.array([carre(1.6, 1.2, .3, y, x*(1.12 if y < 40 else 1.0), z) for y, z in ((17, -16.4), (32, -15.4), (43, -13.6), (50, -9.8), (60, -8.0))]), poil(N*(1+.06*C.r.normal())), bas=poil(N))
    for q in (-1, 1): [C.drap((lambda Q: Q if q < 0 else Q[:, ::-1])(np.array([[V3(q*(6.9+.5*i+(1-t)*1.2), 60.6-L*(1-t), z+w*1.7-(1-t)*2.6*i) for w in ((-1, 0, 1))] for t in (0, .5, 1)])), etoffe(CREME, bord=.1), .6, dedans=etoffe(CREME2)) for i, (z, L) in enumerate(((2.6, 15), (-5.6, 32)))]
    g = metal(OR, .3); C.nappe(np.array([carre(6.9, 7.2, 1.6, y, 0, -.6) for y in (63.6, 65.4)]), g, haut=metal(OR2)); [C.boite(V3(0, 62.6, -2.2)+rot(0, 0, a)@V3(0, 11.0+.8*(i % 2), 0), (1.5, 7.6+1.2*(i % 2), 1.0), metal(OR*(1+.04*(i % 2)), .3), (0, 0, a)) for i, a in enumerate(np.linspace(-96, 96, 13))]; disque(C, (0, 67.6, 4.6), (0, .3, 1), 2.6, OR); [fleur3(C, (q*x, y, z), (q*.8, .2, 1), 2.4, FLEUR2, OR) for q in (-1, 1) for x, y, z in ((7.2, 60.8, 3.0), (5.0, 65.6, 4.2))]; [pendants(C, (q*8.0, 58.4, 2.4), 1, 6) for q in (-1, 1)]
    s = PETROLE*V3(1.10, 1.22, 1.22); buste(C, etoffe(CREME)); revers(C, peint(etoffe(CREME*1.02), pose(meandre(1, 1.6, CLE, False), 0, .4, rep=(1.9, 15))), 2.6, dessous=etoffe(CUIR*1.1)); jupe(C, peint(etoffe(s, ourlet=.8), pose(etoile(2.4, OR), 24, 5), pose(etoile(1.8, OR), -24, 7)), .3, plis=15, creux=1.0, r=4); [pan(C, etoffe(CREME2, bord=.08), .5, 34, a, b, d=1.2, e=.7, plis=(3, 1.0), r=5) for a, b in ((-.30, -.14), (.14, .30), (-.62, -.44), (.44, .62), (.8, 1.2))]; pan(C, peint(etoffe(CREME, ourlet=.6), pose(meandre(2, 3.2, CLE), 0, 1.8)), .6, 34, -.12, -.01, d=2.0, e=.7, res=5.2, r=4); pan(C, peint(etoffe(CREME, ourlet=.6), pose(meandre(2, 3.2, CLE), 0, 1.8)), .6, 34, .02, .13, d=2.0, e=.7, res=5.2, r=4)
    ceinture(C, etoffe(CREME), 38.4, 3.6, .6); ceinture(C, etoffe(PRUNE*1.2), 40.4, 1.4, .8); [bande(C, [(q*5.8, 38), (q*6.4, 43), (q*5.4, 47.2)], 3.4, etoffe(s), d=1.4, e=.8, epaule=True) for q in (-1, 1)]
    for q in (-1, 1):
        a_ = np.linspace(-2.0, 1.36, 15); C.os("torse"); L = []
        for v, r, y, z in ((1, 19.4, 11.6, 0), (.66, 18.0, 23, .2), (.42, 16.8, 31.6, .6), (.24, 14.8, 39.0, .9), (.10, 11.0, 45.2, .4), (.03, 7.6, 48.4, 0)): L.append([V3(q*r*np.cos(f)*(1 if np.cos(f) > 0 else .7), y, r*.76*np.sin(f)+z+(.8 if j % 2 else 0)*v) for j, f in enumerate(np.linspace(-2.0, np.interp(v, (0, .10, .24), (.30, .72, 1.36)), 15))])
        Q = np.array(L); Q = Q if q < 0 else Q[:, ::-1]; ta = peint(etoffe(CREME, bord=.08), galon(0, 1.0, SARC), pose(VF(ECUME, SARC, 3.2, (1, 2, 3, 3)), q*-9.0, .6), pose(VF(ECUME, SARC, 3.2, (2, 3, 3)), q*10.0, .6), pose(palme(V3(180, 126, 64)), q*-6.4, 11.6, 1.05, miroir=q > 0)); C.drap(Q, ta, .9, res=3.8, dedans=etoffe(CREME2), haut=True)
        x0, x1 = sorted((q*1.9, q*6.3)); C.drap(np.array([[V3(x, y, z+(.5 if i == 1 else 0)) for i, x in enumerate(np.linspace(x0, x1, 3))] for y, z in ((9.0, 17.4), (20, 16.8), (30, 16.0), (36.4, 15.0), (39.0, 12.6))]), peint(etoffe(CREME*1.02, bord=.08), zone(lambda S: np.clip(1-np.abs(np.abs(S.a)-1.95)*4, 0, 1), SARC), *[pose(meandre(1, 3.0, CLE, True), 0, 1.4+3.3*i) for i in range(9)]), .9, res=4.6, haut=True)
        bras(C, q, haut=False); C.os("avant_g" if q > 0 else "avant_d"); C.nappe(np.array([carre(4.8, 4.8, 1.2, y, q*10.9) for y in (26.0, 37.4)]), etoffe(CREME, raye=.05), bas=uni(CREME2*.8), haut=etoffe(CREME))
@gens("aventurier", "Jeune aventurier", "Young Adventurer", bras_g=(2, 0, 10), avant_g=(-12, 0, 0), bras_d=(4, 0, -10), avant_d=(-10, 0, 0))
def _(C):
    corps(C, "h", chaussure="lacets", bas=(11.4, etoffe(CHARBON*V3(1.02, .98, .92), raye=.12, ourlet=.8))); visage(C); bandeau(C, etoffe(CREME*1.02), 61.4, 2.0, 1.9, noeud_=False, pente=.8); cheveux_h(C, front=62.4, chignon=(-2.6, 66.2, -8.0, 4.9), vol=1.0, serre=(60.4, 62.4, 2.0)); [C.os("tete").drap(np.array([[V3(-8.4-t*(6+q*3), 59.6-t*(8+q*2.6)+w*1.0+.8*np.sin(t*4), -7.0-t*3) for w in (-1, 1)] for t in (1, .66, .33, 0)]), etoffe(CREME), .5) for q in (0, 1)]; C.boite((-7.6, 60.2, -7.2), (2.6, 2.6, 2.4), etoffe(CREME))
    s = SARC*.92; buste(C, etoffe(CREME, raye=.05)); revers(C, etoffe(CREME*1.02), 3.2); jupe(C, etoffe(CREME2*.98), 17.4, plis=11, creux=.8); pan(C, peint(etoffe(CREME, ourlet=.7), pose(meandre(5, 2.4, CLE*1.1), -1, 1.0), pose(CERISE(4, 9, 6, 6), 2.6, 3.8)), 13.0, 34, -.42, .02, d=1.0, e=.7, res=5.2); pan(C, peint(etoffe(CREME, ourlet=.7), pose(meandre(3, 2.4, CLE*1.1), .6, 1.0)), 16.6, 34, .12, .42, d=1.0, e=.7, res=5.2)
    drape(C, "bassin", C.J, [(34.4, .10), (31, -.02), (24, -.18), (17, -.36), (13.4, -.62), (15, -.95), (22, -1.35)], [(34.6, -.10), (33, -.24), (29, -.40), (25, -.55), (23, -.75), (25, -1.0), (33, -1.38)], etoffe(s), 4, .9, d=1.8, r=14); drape(C, "bassin", C.J, [(34.4, .02), (31.6, .12), (29, .24), (29, .42)], [(34.6, .10), (34, .2), (33.4, .3), (33, .44)], etoffe(s), 3, .8, d=1.8, r=6)
    ceinture(C, etoffe(PETROLE), 36.0, 1.8, .9); ceinture(C, etoffe(CREME2), 34.4, 1.5, 1.4); noeud(C, etoffe(CREME), 1.4, 34.0, (18, 15.6), 1.9, 2.8, 2.4, ecart=.9)
    bande(C, [(5.0, 47.0), (1.8, 42), (-2.8, 37), (-6.0, 33.8)], 2.3, cuir(CUIR2*1.12), d=1.8, e=.8, col=1); o, a = cote(C, -.36, 22.6, 4.0); sacoche(C, o, (9.4, 8.4, 5.0), cuir(CUIR2*1.05), cuir(CUIR2*1.15), attache=None, R=(0, a, 6)); [C.tour(o+rot(0, a, 0)@V3(x, y, 3.4), [(-1.4, .7), (-.7, 1.5), (.5, 1.5), (1.3, .6), (1.8, .8)], etoffe(k), 8) for x, y, k in ((-.6, 7.6, V3(222, 186, 140)), (3.6, 3.2, V3(224, 172, 96)))]
    for q in (-1, 1): manche(C, q, etoffe(CREME, raye=.05), 43.6, (4.9, 5.0, 4.9), revers_=etoffe(CREME*1.02), h=1.4); bras(C, q, haut=False, nu=True, bracelet=(27.4, 5.6, CUIR2*.92), haut2=(38.4, 3.2, CUIR2*.95) if q < 0 else None)
