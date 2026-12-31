"""Toutes les plantes d'Elyshimasi, sculptees une par une. P[nom] = dict(genre, formes, fr, en, ...).
genres : feuillage (les bouquets des arbres, teintes par l'endroit), herbe (au sol, sans collision), mur (accroche, tourne), pierre (au sol, solide), eau (pose sur l'eau), pend (pend dans le vide)."""
import numpy as np
from formes import *
import sibylle   # ses matieres servent aussi aux blocs de la crypte
P = {}
def allege(s, mur=False):
    """Ce qui est presque a plat ne se regarde que d'en haut : une seule face, tournee vers le ciel."""
    o = []
    for p, uv, tex, c, n, fl in s.q:
        g = np.cross(p[1]-p[0], p[2]-p[0]); g = g/max(1e-9, np.linalg.norm(g))
        if fl & DOUBLE and abs(g[1]) > .42: fl &= ~DOUBLE; p, uv, c, n = (p, uv, c, n) if g[1] > 0 else (p[::-1].copy(), uv[::-1].copy(), c[::-1].copy(), n[::-1].copy())
        elif mur and fl & DOUBLE and abs(g[2]) > .30: fl &= ~DOUBLE; p, uv, c, n = (p, uv, c, n) if g[2] < 0 else (p[::-1].copy(), uv[::-1].copy(), c[::-1].copy(), n[::-1].copy())   # contre un mur : la face du dehors suffit
        o.append((p, uv, tex, c, n, fl))
    s.q = o; return s
def plante(nom, genre, f, fr, en, n=3, **k): P[nom] = dict(genre=genre, formes=[(allege if genre in ("herbe", "plat") and not k.get("brut") else (lambda s: allege(s, True)) if genre == "mur" and not k.get("brut") else lambda s: s)(f(Forme(sum(map(ord, nom))*7+i))) for i in range(n)], fr=fr, en=en, **k)
def dirs(n, R, haut=0.): """n directions bien reparties sur une boule."""; i = np.arange(n)+.5; f = np.arccos(1-2*i/n); t = np.pi*(1+5**.5)*i+R.random()*6.28; d = np.stack([np.sin(f)*np.cos(t), np.cos(f)+haut, np.sin(f)*np.sin(t)], 1); return unit(d+R.normal(0, .18, d.shape))
C_ = np.array((.5, .5, .5))
# ------------------------------------------------------------------ le bambou
def feuilles_bambou(s):
    """Deux etoiles de longues feuilles et deux gerbes qui retombent."""
    R = s.R
    for e in range(2): a = R.random()*6.28; o = C_+(R.uniform(-.2, .2), .28-.45*e+R.uniform(-.08, .08), R.uniform(-.2, .2)); k = R.uniform(.72, .92); u = np.array((np.cos(a), R.uniform(-.22, .22), np.sin(a))); v = np.array((-np.sin(a), R.uniform(-.22, .22), np.cos(a))); s.carte(o, u*k, v*k, "etoile_bambou", c=(R.uniform(.92, 1.08),)*3, n=(0, 1, 0), fl=DOUBLE | TINT)
    a = R.random()*3.14
    for e in range(2): b = a+e*1.57+R.uniform(-.3, .3); k = R.uniform(.62, .80); s.carte(C_+(R.uniform(-.1, .1), -.12, R.uniform(-.1, .1)), np.array((np.cos(b), 0, np.sin(b)))*k, (0, k, 0), "chute_bambou", c=(R.uniform(.86, 1.02),)*3, n=(0, 1, 0), fl=DOUBLE | TINT)
    return s
plante("fe_bambou", "feuillage", feuilles_bambou, "Feuilles de bambou", "Bamboo Leaves", 4, teintes=[(228, 250, 150), (196, 232, 120), (170, 212, 108)], grain=7)
# ------------------------------------------------------------------ les arbustes
def boule_basse(tex, h=2, k=.375, plein=.86, c=(1, 1, 1), plus=None, large=3):
    """Un arbuste de cubes : large x large x h, les coins manquent, quelques cubes depassent."""
    def f(s):
        R = s.R; o = set(); m = (large-1)/2
        for a in range(large):
            for b in range(h):
                for e in range(large):
                    d = np.hypot(a-m, e-m)/(m+.5); 
                    if d*(1+.28*b) < R.uniform(.92, 1.28)*(1 if plein > .5 else .8): o.add((a, b, e))
        for a, b, e in list(o): R.random() < .10 and o.add((a+int(R.integers(-1, 2)), b, e+int(R.integers(-1, 2))))
        o = {q for q in o if q[1] == 0 or (q[0], q[1]-1, q[2]) in o}; q0 = np.array((.5-large*k/2, -.01, .5-large*k/2))+(R.integers(-1, 2)/16, 0, R.integers(-1, 2)/16); bord = []
        for q in o:
            t = np.array(c)*R.uniform(.88, 1.08)*(.90+.10*q[1]/max(1, h-1))
            for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, 0, 1), (0, 0, -1)):
                if tuple(np.add(q, d)) in o: continue
                p = q0+(np.array(q)+.5)*k; s.face(p, k, d, tex, t, int(R.integers(4))); d != (0, -1, 0) and bord.append((p+np.array(d)*k/2, d))
        plus and plus(s, bord); return s
    return f
def couvre(tex, n, taille):
    """Des fleurs en relief sur les faces d'un arbuste, un pixel devant la feuille."""
    def f(s, bord):
        l = [bord[i] for i in s.R.permutation(len(bord))]; l.sort(key=lambda q: -(q[1][1] > 0)*s.R.random()*1.2)
        for i in range(n): p, d = l[i % len(l)]; d = np.array(d, float); u = np.array((0, 1., 0)) if abs(d[1]) < .5 else np.array((1., 0, 0)); v = np.cross(d, u); s.fleur(p+d*(.05+.02*s.R.random())+(u*s.R.uniform(-.11, .11)+v*s.R.uniform(-.11, .11)), d+s.R.normal(0, .12, 3), taille*s.R.uniform(.9, 1.15), tex, int(s.R.integers(4))*1.5708)
    return f
plante("azalee_ely", "herbe", boule_basse("cube_azalee", 2, .375, .9, plus=couvre("petale_rose", 15, .17)), "Azalée en fleurs", "Blooming Azalea", 4)
plante("azalee_pale", "herbe", boule_basse("cube_azalee", 2, .375, .9, plus=couvre("petale_pale", 14, .16)), "Azalée pâle", "Pale Azalea", 3)
plante("camelia", "herbe", boule_basse("cube_laurier", 3, .375, .9, plus=couvre("petale_rouge", 10, .15)), "Camélia", "Camellia", 3)
plante("laurier_rose", "herbe", boule_basse("cube_laurier", 3, .375, .9, plus=couvre("petale_pale", 11, .14)), "Laurier-rose", "Oleander", 3)
plante("arbuste", "herbe", boule_basse("cube_bosquet", 2), "Arbuste", "Shrub", 5)
plante("arbuste_sec", "herbe", boule_basse("cube_olivier", 2, .375, .4, (.96, .98, .86)), "Arbuste argenté", "Silver Shrub", 5)
# ------------------------------------------------------------------ les touffes de brins
def touffe(texs, n=4, h=.6, l=.42, penche=.30, haut=None, c=(1, 1, 1)):
    """Une touffe d'herbe : des gerbes peintes, plantees en etoile et penchees vers l'exterieur."""
    def f(s):
        R = s.R; a0 = R.random()*6.28
        for i in range(n):
            a = a0+i*3.1416/n*(2 if n > 3 else 1)+R.uniform(-.2, .2); d = np.array((np.cos(a), 0, np.sin(a))); u = np.array((-d[2], 0, d[0])); H = h*R.uniform(.82, 1.12); o = np.array((.5, -.02, .5))+d*R.uniform(.02, .12)+u*R.uniform(-.08, .08); t = o+d*penche*H*R.uniform(.5, 1.2)+(0, H, 0); g = R.uniform(.92, 1.06); s.quad([o-u*l, o+u*l, t+u*l*1.12, t-u*l*1.12], [(0, 1), (1, 1), (1, 0), (0, 0)], texs[i % len(texs)], [np.array(c)*g*.86]*2+[np.array(c)*g*1.06]*2, (0, 1, 0))
        haut and haut(s, h); return s
    return f
# ------------------------------------------------------------------ ce qui couvre le sol : une image a plat, a peine au-dessus de la terre
def aplat(texs, plus=None):
    def f(s): t = texs[int(s.R.integers(len(texs)))] if len(texs) > 4 else texs[f.k % len(texs)]; f.k += 1; h = .012+.010*(f.k % 5); a = int(s.R.integers(4)); u, v = [((1, 0, 0), (0, 0, 1)), ((0, 0, 1), (-1, 0, 0)), ((-1, 0, 0), (0, 0, -1)), ((0, 0, -1), (1, 0, 0))][a]; s.carte((.5, h, .5), np.array(u)*.5, -np.array(v)*.5, t, n=(0, 1, 0), c=(s.R.uniform(.94, 1.06),)*3, fl=0); plus and plus(s); return s
    f.k = 0; return f
def rase(texs, n, h, l=.5): g = touffe(texs, n, h, l, .12); return lambda s: g(s)
for n_, t_, v_, fr_, en_ in (("sol_brins", ["sol_brins_1", "sol_brins_2", "sol_brins_3"], 4, "Brins d'herbe", "Grass Blades"), ("sol_trefles", ["sol_trefles_1", "sol_trefles_2", "sol_trefles_3"], 4, "Trèfles", "Clover"), ("sol_seche", ["sol_seche_1", "sol_seche_2", "sol_seche_3"], 4, "Herbe sèche au sol", "Dry Grass Litter"), ("sol_fleurs_blanc", ["sol_fleurs_blanc"], 3, "Pâquerettes", "Lawn Daisies"), ("sol_fleurs_jaune", ["sol_fleurs_jaune"], 3, "Fleurettes jaunes", "Tiny Yellow Flowers"), ("sol_fleurs_mauve", ["sol_fleurs_mauve"], 3, "Violettes", "Violets"), ("sol_fleurs_rose", ["sol_fleurs_rose"], 3, "Fleurettes roses", "Tiny Pink Flowers"), ("sol_mousse", ["sol_mousse_1", "sol_mousse_2", "sol_mousse_3"], 4, "Mousse rase", "Creeping Moss"), ("sol_petales", ["sol_petales_1", "sol_petales_2", "sol_petales_3"], 4, "Pétales au sol", "Fallen Petals"),
    ("sol_feuilles", ["sol_feuilles_1"], 3, "Feuilles tombées", "Fallen Leaves"), ("sol_feuilles_rouges", ["sol_feuilles_2"], 3, "Feuilles d'érable au sol", "Fallen Maple Leaves"), ("sol_feuilles_olivier", ["sol_feuilles_3"], 3, "Feuilles et olives au sol", "Fallen Olives"), ("sol_feuilles_bambou", ["sol_feuilles_4"], 3, "Feuilles de bambou au sol", "Fallen Bamboo Leaves"), ("sol_brindilles", ["sol_brindilles_1", "sol_brindilles_2"], 4, "Brindilles", "Twigs"), ("sol_aiguilles_pin", ["sol_aiguilles_1"], 3, "Aiguilles de pin au sol", "Fallen Pine Needles"), ("sol_cailloux", ["sol_cailloux_1", "sol_cailloux_2", "sol_cailloux_3"], 6, "Gravillons", "Loose Stones"), ("sol_laisse", ["sol_laisse_1", "sol_laisse_2"], 4, "Laisse de mer", "Tide Wrack"), ("sol_coquilles", ["sol_coquilles_1", "sol_coquilles_2"], 4, "Coquillages au sol", "Scattered Shells")): plante(n_, "plat", aplat(t_), fr_, en_, v_)
plante("gazon_touffe", "herbe", rase(["touffe_rase_1", "touffe_rase_2"], 3, .9), "Herbe courte", "Short Turf Tuft", 4); plante("gazon_touffe_sec", "herbe", rase(["touffe_rase_seche_1", "touffe_rase_seche_2"], 3, .9), "Herbe courte sèche", "Short Dry Tuft", 4)
def tetes(tex, n, r, r1=.30):
    """Les fleurs au-dessus d'une touffe."""
    def f(s, h):
        R = s.R
        for i in range(n): a = i*2.4+R.random(); q = r1*np.sqrt((i+.5)/n); d = np.array((np.cos(a), 0, np.sin(a))); s.fleur(np.array((.5, h*R.uniform(.72, 1.05), .5))+d*q*1.2, d*R.uniform(.1, .9)+(0, 1, 0), r*R.uniform(.85, 1.15), tex, R.random()*6)
    return f
def lames(n, h, tex, larg=.035, etal=.30, courbe=.28, seg=3, pied=.16, c0=(.8,)*3, c1=(1.08,)*3, plus=None, fl=DOUBLE):
    """n brins courbes qui partent du pied et s'ouvrent en gerbe."""
    def f(s):
        R = s.R; bouts = []
        for i in range(n):
            a = i*2.4+R.uniform(-.4, .4); d = np.array((np.cos(a), 0, np.sin(a))); o = np.array((.5, 0, .5))+d*pied*np.sqrt(R.random()); H = h*R.uniform(.62, 1.08); e = etal*R.uniform(.3, 1.2); t = np.linspace(0, 1, seg+1); pts = [o+d*(e*q+courbe*q**2.6)*H/max(.5, h)+np.array((0, H*(q-.22*courbe*q**3), 0)) for q in t]
            if larg: s.ruban(pts, [larg*(1.05-q**2.2) for q in t], tex, cote=unit(np.cross(d, (0, 1, 0))+R.normal(0, .35, 3)*(1, 0, 1)), c0=c0, c1=c1, n=unit(d*.25+(0, 1, 0)), uv=(.2, .02, .8, 1), fl=fl)
            bouts.append((pts[-1], unit(pts[-1]-pts[-2]), d, H))
        plus and plus(s, bouts); return s
    return f
plante("herbe_ely", "herbe", touffe(["touffe_verte_1", "touffe_verte_2", "touffe_verte_3"], 3, .62, .5, .2), "Herbe tendre", "Soft Grass", 4)
plante("herbe_haute_ely", "herbe", touffe(["touffe_verte_1", "touffe_verte_2", "touffe_verte_3"], 4, 1.1, .52, .2), "Herbe haute", "Tall Grass Tuft", 4)
plante("herbe_doree", "herbe", touffe(["touffe_doree_1", "touffe_doree_2", "touffe_doree_3"], 3, .80, .5, .2), "Herbe dorée", "Golden Grass", 4)
def epis(tex, l, w):
    def f(s, B):
        for o, d, e, H in B[::2]: u = unit(np.cross(d, (0, 1, .01))); v = d*.6+np.array((0, .5, 0)); [s.quad([o-q*w-v*.02, o+q*w-v*.02, o+q*w+v*l, o-q*w+v*l], [(.2, 1), (.8, 1), (.8, 0), (.2, 0)], tex, (1, 1, 1), (0, 1, .2)) for q in (u, unit(np.cross(v, u)))]
    return f
plante("graminee", "herbe", touffe(["touffe_epis_1", "touffe_epis_2", "touffe_epis_3"], 4, 1.05, .5, .16), "Graminée dorée", "Golden Oats", 4)
plante("herbe_dune_ely", "herbe", touffe(["touffe_dune"], 5, .78, .46, .42), "Herbe de dune", "Dune Grass", 4)
def plumets(s, B):
    for i, (o, d, e, H) in enumerate(B[:5]):
        b = np.array((.5, 0, .5))+e*.08; t = o+e*.10+np.array((0, .55, 0)); m = (b+t)/2+e*.02; s.tube([b, m, t], [.018, .014, .010], "tige", 4); v = unit(e*.55+(0, 1, 0)); w = unit(np.cross(v, e)); [s.quad([t-q*.15-v*.05, t+q*.15-v*.05, t+q*.15+v*.62+e*.10, t-q*.15+v*.62+e*.10], [(0, 1), (1, 1), (1, 0), (0, 0)], "plumet", (1, 1, 1), (0, 1, .2)) for q in (w, unit(np.cross(v, w)))]
plante("plumet_dune", "herbe", lambda s: touffe(["touffe_dune"], 5, 1.3, .5, .25)(lames(5, 1.15, "brin_dune", 0, .30, .36, 2, plus=plumets)(s)), "Roseau à plumets", "Plume Reed", 3)
plante("roseau_ely", "herbe", touffe(["touffe_verte_1", "tiges_fines"], 4, 1.5, .46, .14), "Roseaux", "Reeds", 3)
# ------------------------------------------------------------------ la garrigue : lavande, romarin, thym
def lavandes(s, B):
    for o, d, e, H in B:
        v = unit(d+(0, .4, 0)); u = unit(np.cross(v, (0, 1, .02))); w = np.cross(u, v); L = .20+.07*s.R.random(); [s.quad([o-q*.10-v*.06, o+q*.10-v*.06, o+q*.10+v*L*1.5, o-q*.10+v*L*1.5], [(0, 1), (1, 1), (1, 0), (0, 0)], "epi_lavande", (.84+.3*s.R.random(),)*3, (0, 1, .1)) for q in (u, w)]
plante("lavande_ely", "herbe", lambda s: touffe(["touffe_lavande_1", "touffe_lavande_2"], 4, .82, .5, .26)(lames(6, .56, "brin_gris", 0, .40, .10, 2, .22, plus=lavandes)(s)), "Lavande en touffe", "Lavender Bush", 4)
plante("lavande_jeune", "herbe", lambda s: touffe(["touffe_lavande_1", "touffe_lavande_2"], 3, .56, .38, .24)(lames(4, .38, "brin_gris", 0, .36, .10, 2, .15, plus=lavandes)(s)), "Jeune lavande", "Young Lavender", 3)
def brindilles(n, h, tf, pas=.05, l=.07, fleur=None, etal=.5, c=(1, 1, 1)):
    """Des tiges droites bordees de petites feuilles : romarin, thym."""
    def f(s):
        R = s.R
        for i in range(n):
            a = i*2.4; d = np.array((np.cos(a), 0, np.sin(a))); H = h*R.uniform(.65, 1.1); o = np.array((.5, 0, .5))+d*.12*R.random(); t = o+d*etal*H*R.uniform(.4, 1.1)+(0, H, 0); u = unit(np.cross(t-o, (.01, 1, 0))); w = unit(np.cross(u, t-o))
            [s.quad([o-q*l*.5, o+q*l*.5, t+q*l*.8, t-q*l*.8], [(.0, 1), (1, 1), (1, 0), (0, 0)], tf, np.array(c)*(.92+.2*R.random()), (0, 1, .1)) for q in (u, w)]
            if fleur and R.random() < .8: [s.fleur(o+(t-o)*q+R.normal(0, .03, 3), (R.normal(0, .6), 1, R.normal(0, .6)), .045, fleur, 0.) for q in (.7, .9, 1.02)]
        return s
    return f
plante("romarin", "herbe", brindilles(10, .62, "rameau_romarin", l=.30, fleur="petale_mauve"), "Romarin", "Rosemary", 3)
def coussin_fleuri(tex, n, h=.16, r=.42, t=.075, vert=("azalee_1",), c=(1, 1, 1)):
    """Un coussin ras couvert de petites fleurs : thym, campanules, aubrietes."""
    def f(s):
        R = s.R
        for i in range(7): a = i*.9+R.random(); d = np.array((np.cos(a), 0, np.sin(a)))*r*np.sqrt(R.random()); o = np.array((.5, h*.45, .5))+d*.8; nn = unit(d*1.2+(0, 1, 0)+R.normal(0, .25, 3)); u = unit(np.cross((0, 0, 1), nn)); v = np.cross(nn, u); s.carte(o, u*.30, v*.30, vert[i % len(vert)], c=np.array(c)*R.uniform(.8, 1.05), n=(d[0], 1, d[2]))
        for i in range(n): a, q = R.random()*6.28, np.sqrt(R.random()); d = np.array((np.cos(a), 0, np.sin(a)))*r*q; s.fleur(np.array((.5, h*(1.25-.7*q*q)+R.uniform(0, .05), .5))+d, d*1.4+(0, 1, 0), t*R.uniform(.8, 1.2), tex, R.random()*6)
        return s
    return f
plante("thym", "herbe", coussin_fleuri("petale_mauve", 34, .13, .42, .058), "Thym en fleurs", "Flowering Thyme", 3)
plante("campanules", "herbe", coussin_fleuri("glycine", 30, .20, .43, .085), "Campanules", "Bellflowers", 3)
plante("oeillets", "herbe", coussin_fleuri("oeillet", 24, .20, .42, .085), "Œillets roses", "Pink Carnations", 3)
# ------------------------------------------------------------------ les fleurs des pres
plante("marguerites_ely", "herbe", touffe(["tiges_fines"], 3, .52, .36, .22, tetes("petale_blanc", 9, .115)), "Marguerites", "Daisies", 4)
plante("boutons_or", "herbe", touffe(["tiges_fines"], 3, .42, .36, .22, tetes("petale_jaune", 10, .095)), "Boutons-d'or", "Buttercups", 4)
plante("coquelicots", "herbe", touffe(["tiges_fines"], 3, .56, .36, .22, tetes("coquelicot", 7, .125)), "Coquelicots", "Poppies", 3)
plante("lys_ely", "herbe", touffe(["tiges_fines", "touffe_verte_1"], 4, .72, .36, .18, tetes("lys", 5, .18, .24)), "Lys blancs", "White Lilies", 3)
plante("genet_ely", "herbe", boule_basse("cube_bosquet", 2, .3125, .9, plus=couvre("petale_jaune", 22, .10)), "Genêt en fleurs", "Flowering Broom", 3)
# ------------------------------------------------------------------ les sous-bois : fougeres, feuilles mortes, petales, racines
def fougere(n, L, tex="fronde", w=.24, leve=.62):
    def f(s):
        R = s.R
        for i in range(n):
            a = i*2.4+R.uniform(-.25, .25); d = np.array((np.cos(a), 0, np.sin(a))); l = L*R.uniform(.72, 1.1); h = leve*R.uniform(.65, 1.15)*(1 if i < n*.7 else 1.35); t = np.linspace(0, 1, 4); pts = [np.array((.5, .02, .5))+d*l*q**1.15+(0, h*np.sin(q*2.25)*.9, 0) for q in t]; s.ruban(pts, [w*.6, w, w*.95, w*.5], tex, cote=np.cross(d, (0, 1, 0)), c0=(.78,)*3, c1=(1.1, 1.1, 1), n=unit(d*.35+(0, 1, 0)))
        return s
    return f
plante("fougere_ely", "herbe", fougere(8, .86), "Grande fougère", "Great Fern", 4)
plante("petite_fougere", "herbe", fougere(6, .50, w=.16, leve=.40), "Petite fougère", "Small Fern", 4)
plante("fougere_sombre", "herbe", fougere(8, .78, "fronde_sombre", leve=.52), "Fougère des ombres", "Shade Fern", 3)
def au_sol(n, f):
    def g(s):
        for i in range(n): f(s, np.array((s.R.uniform(-.05, 1.05), .012+.006*(i % 4), s.R.uniform(-.05, 1.05))))
        return s
    return g
def petale_seul(s, o): a = s.R.random()*6.28; r = s.R.uniform(.05, .085); s.carte(o, np.array((np.cos(a), s.R.uniform(-.25, .25), np.sin(a)))*r, np.array((-np.sin(a), .1, np.cos(a)))*r*.7, ("petale_pale", "petale_rose", "petale_pale")[int(s.R.integers(3))], n=(0, 1, 0))
plante("petales_ely", "herbe", lambda s: [au_sol(13, petale_seul)(s), [s.fleur((s.R.uniform(.05, .95), .03+.01*i, s.R.uniform(.05, .95)), (s.R.normal(0, .18), 1, s.R.normal(0, .18)), .12*s.R.uniform(.8, 1.2), ("petale_pale", "petale_rose")[i % 2], s.R.random()*6) for i in range(4)]] and s, "Pétales tombés", "Fallen Petals", 4)
plante("feuilles_mortes", "herbe", au_sol(12, lambda s, o: s.carte(o, *(lambda a, r: (np.array((np.cos(a), s.R.uniform(-.2, .2), np.sin(a)))*r, np.array((-np.sin(a), .15, np.cos(a)))*r))(s.R.random()*6.28, s.R.uniform(.12, .18)), "feuille_morte", (0, 0, 1, 1), ((.82, .46, .22), (.70, .34, .16), (.80, .62, .30), (.52, .34, .20))[int(s.R.integers(4))], (0, 1, 0))), "Feuilles mortes", "Dead Leaves", 4)
def branche_morte(s):
    R = s.R; a = R.random()*6.28; d = np.array((np.cos(a), 0, np.sin(a))); o = C_*(1, 0, 1)+(0, .05, 0); s.tube([o-d*.62, o-d*.1+(0, .05, 0), o+d*.35+(0, .02, .06), o+d*.72+(0, .12, 0)], [.055, .05, .035, .015], "ecorce_figuier", 5)
    for q, k in ((-.1, 1), (.25, -1), (.4, 1)): e = unit(d+np.array((-d[2], 0, d[0]))*k*.9+(0, .55, 0)); s.tube([o+d*q+(0, .04, 0), o+d*q+e*.2, o+d*q+e*.36+(0, .05, 0)], [.028, .02, .008], "ecorce_figuier", 4)
    return s
plante("rameau_mort", "herbe", branche_morte, "Branche morte", "Fallen Branch", 3)
# ------------------------------------------------------------------ les pierres et les mousses
PX = 1/16
def pierres(boites, mousse=False):
    """Un rocher fait de blocs decales, tailles au pixel ; la mousse coiffe le dessus et coule sur les bords."""
    def f(s):
        R = s.R
        for x, y, z, l, h, w in boites(R):
            a, b = np.round(np.array((x-l/2, y, z-w/2))*16)/16, np.round(np.array((x+l/2, y+h, z+w/2))*16)/16; t = R.uniform(.90, 1.06); s.boite(a, b, "pierre", (t,)*3)
            if mousse and l > .3 and R.random() < .85:
                e = PX; m = R.uniform(.92, 1.05); s.boite((a[0]-e, b[1], a[2]-e), (b[0]+e, b[1]+2*PX, b[2]+e), "mousse", (m,)*3)
                for d, u, o in (((0, 0, -1), (1, 0, 0), a[2]-e), ((0, 0, 1), (1, 0, 0), b[2]+e), ((-1, 0, 0), (0, 0, 1), a[0]-e), ((1, 0, 0), (0, 0, 1), b[0]+e)):
                    c = np.array(((a[0]+b[0])/2, b[1]-.15, (a[2]+b[2])/2)); c[0 if d[0] else 2] = o; L = (b[2]-a[2] if d[0] else b[0]-a[0])/2+e; s.carte(c, np.array(u)*L, (0, .16, 0), "mousse_bord", (0, 0, min(1, 2*L), .62), (m,)*3, d)
        return s
    return f
plante("cailloux_ely", "herbe", pierres(lambda R: [(R.uniform(.1, .9), -.01, R.uniform(.1, .9), R.uniform(.12, .30), R.uniform(.07, .19), R.uniform(.12, .28)) for _ in range(5)]), "Petites pierres", "Pebbles", 4)
UN = lambda R: [(.5, -.02, .5, R.uniform(.62, .82), R.uniform(.44, .62), R.uniform(.62, .82)), (.5+R.choice((-.42, .42)), -.02, .5+R.uniform(-.2, .2), R.uniform(.30, .44), R.uniform(.20, .32), R.uniform(.34, .5)), (.5+R.uniform(-.2, .2), -.02, .5+R.choice((-.44, .44)), R.uniform(.28, .4), R.uniform(.16, .26), R.uniform(.26, .4))]
DEUX = lambda R: [(.5, -.02, .5, R.uniform(1.1, 1.35), R.uniform(.62, .80), R.uniform(1.0, 1.25)), (.5+R.uniform(-.12, .12), .5, .5+R.uniform(-.12, .12), R.uniform(.7, .9), R.uniform(.44, .62), R.uniform(.66, .86)), (.5+R.choice((-.7, .7)), -.02, .5+R.uniform(-.3, .3), R.uniform(.44, .62), R.uniform(.30, .46), R.uniform(.5, .7)), (.5+R.uniform(-.3, .3), -.02, .5+R.choice((-.68, .68)), R.uniform(.4, .6), R.uniform(.24, .4), R.uniform(.4, .56))]
plante("rocher_ely", "pierre", pierres(UN), "Rocher", "Boulder", 5, boite=[2, 0, 2, 14, 9, 14]); plante("rocher_moussu", "pierre", pierres(UN, True), "Rocher moussu", "Mossy Boulder", 5, boite=[2, 0, 2, 14, 9, 14])
plante("gros_rocher", "pierre", pierres(DEUX), "Gros rocher", "Large Boulder", 4, boite=[0, 0, 0, 16, 16, 16]); plante("gros_rocher_moussu", "pierre", pierres(DEUX, True), "Gros rocher moussu", "Large Mossy Boulder", 4, boite=[0, 0, 0, 16, 16, 16])
plante("tapis_mousse", "herbe", lambda s: [s.boite((a/16, 0, b/16), ((a+l)/16, h/16, (b+w)/16), "mousse", (s.R.uniform(.9, 1.06),)*3) for a, b, l, w, h in [(int(s.R.integers(-1, 9)), int(s.R.integers(-1, 9)), int(s.R.integers(5, 10)), int(s.R.integers(5, 10)), int(s.R.integers(1, 4))) for _ in range(5)]] and s, "Coussin de mousse", "Moss Cushion", 5)
def chaine(s, pts, e, tex, t=(1, 1, 1)):
    """Du bois mort ou une racine : de petits cubes en escalier le long d'un trait."""
    vu = set(); P_ = np.asarray(pts, float)
    for i in range(len(P_)-1):
        for q in np.linspace(0, 1, int(np.linalg.norm(P_[i+1]-P_[i])/e*2)+2): vu.add(tuple(np.floor((P_[i]+(P_[i+1]-P_[i])*q)/e).astype(int)))
    for v in vu:
        k = s.R.uniform(.86, 1.06)
        for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)): tuple(np.add(v, d)) not in vu and s.face((np.array(v)+.5)*e, e, d, tex, np.array(t)*k, None)
def rameau(s):
    R = s.R; a = R.random()*6.28; d = np.array((np.cos(a), 0, np.sin(a))); o = np.array((.5, .07, .5)); chaine(s, [o-d*.6, o, o+d*.6], .125, "ecorce_figuier")
    for q, k in ((-.1, 1), (.3, -1)): e = d+np.array((-d[2], 0, d[0]))*k*.9+(0, .5, 0); chaine(s, [o+d*q+(0, .08, 0), o+d*q+e*.36], .0625, "ecorce_figuier")
    return s
plante("rameau_mort", "herbe", rameau, "Branche morte", "Fallen Branch", 4)
def rosette(s, o=(.5, .02, .5), r=.40, n=26):
    for i in range(n): q = i/n; a = i*2.4; l = r*(1-.72*q); d = np.array((np.cos(a), 0, np.sin(a))); h = .10+.62*q; b = np.asarray(o)+(0, .10*q, 0); t = b+d*l*np.cos(h*1.3)+(0, l*np.sin(h*1.3)*1.1, 0); e = unit(np.cross(d, (0, 1, 0)))*l*.25; m = b+(t-b)*.66+(0, .035, 0); s.quad([b-e*.4, b+e*.4, m+e, m-e], [(.3, 1), (.7, 1), (1, .4), (0, .4)], "sedum", (.86+.2*q,)*3, unit(d*.5+(0, 1, 0))); s.quad([m-e, m+e, t+e*.12, t-e*.12], [(0, .8), (1, .8), (.6, 0), (.4, 0)], "sedum_bout", (1, 1, 1), unit(d*.5+(0, 1, 0)))
    return s
plante("joubarbe", "herbe", lambda s: rosette(rosette(s, (.40, .02, .44), .40), (.80, .02, .78), .2, 16), "Joubarbe", "Houseleek", 3)
# ------------------------------------------------------------------ l'eau : lotus et nenuphars (poses sur l'eau, le pied descend dessous)
def fleur_lotus(s, o, r, ouvre=1.):
    o = np.asarray(o, float)
    for rang, (n, k, h) in enumerate(((8, 1., .30), (8, .84, .62), (6, .62, .98), (4, .42, 1.25))):
        for i in range(n): a = (i+.5*(rang % 2))*6.283/n; h2 = h+(1-ouvre)*.7; d = np.array((np.cos(a), 0, np.sin(a))); t = o+d*r*k*np.cos(h2)+(0, r*k*np.sin(h2), 0); m = o+d*r*k*.62*np.cos(h2*.55)+(0, r*k*.62*np.sin(h2*.55), 0); s.ruban([o, m, t], [r*.08, r*.24*k**.3, r*.05], "petale_lotus", cote=np.cross(d, (0, 1, 0)), c0=(1.02, 1.02, .98), c1=(1, .86, .92), uv=(.1, .02, .9, 1), n=unit(d*.5+(0, .9, 0)))
    if ouvre > .6: s.tube([o+(0, .02, 0), o+(0, r*.26, 0)], [r*.16, r*.20], "coeur_jaune", 6)
def feuille_eau(s, x, z, r, h, a=0): u = np.array((np.cos(a), .03, np.sin(a)))*r; v = np.array((-np.sin(a), .02, np.cos(a)))*r; o = np.array((x, h, z)); s.carte(o, u, -v, "nenuphar", n=(0, 1, 0)); h > .1 and s.tube([(x, -.9, z), (x+.02, h-.02, z)], .022, "lotus_tige", 4, ferme=False)
plante("lotus_ely", "eau", lambda s: [feuille_eau(s, .16, .24, .36, .02, 1), feuille_eau(s, .86, .72, .32, .20, 3), feuille_eau(s, .30, .90, .28, .04, 5), s.tube([(.56, -.9, .46), (.53, .1, .47), (.55, .40, .46)], .026, "lotus_tige", 5), fleur_lotus(s, (.55, .40, .46), .36*s.R.uniform(.92, 1.1))] and s, "Lotus en fleur", "Blooming Lotus", 3)
plante("lotus_bouton", "eau", lambda s: [feuille_eau(s, .34, .36, .40, .14, 2), feuille_eau(s, .80, .84, .26, .02, 4), s.tube([(.70, -.9, .34), (.66, .2, .36), (.68, .56, .35)], .024, "lotus_tige", 5), fleur_lotus(s, (.68, .56, .35), .24, .1)] and s, "Lotus en bouton", "Budding Lotus", 3)
plante("nenuphars_ely", "eau", lambda s: [feuille_eau(s, .30, .32, .36, .015, s.R.random()*6), feuille_eau(s, .78, .62, .30, .02, s.R.random()*6), feuille_eau(s, .30, .90, .24, .025, s.R.random()*6)] and s, "Nénuphars", "Water Lily Pads", 4)
# ------------------------------------------------------------------ ce qui pend : glycines, lierres, mousses, racines (le mur est en z = 1)
def grappe(s, o, L, r=.10):
    """Une grappe de glycine : une pile de petits cubes fleuris, larges en haut, un pixel au bout."""
    R = s.R; o = np.round(np.asarray(o, float)*16)/16; y = 0; k = 4
    while y < L:
        q = y/L; k = (5, 4, 3, 2)[min(3, int(q*3.6+R.random()*.7))] if y else 3; h = (4, 3, 3, 3)[min(3, int(q*4))]; e = R.integers(-1, 2, 2)*(1 if k > 2 else 0); a = o+np.array((e[0]-k/2, 0, e[1]-k/2))/16-(0, y+h/16, 0); s.boite(a, a+np.array((k, h, k))/16, "cube_glycine", (R.uniform(.84, 1.12),)*3); y += h/16
def feuilles_haut(s, n=4, z=.72, t=.34): [s.carte((s.R.uniform(.1, .9), s.R.uniform(.72, .98), z+s.R.uniform(-.2, .14)), np.array((1, s.R.uniform(-.3, .3), s.R.uniform(-.3, .3)))*t, np.array((0, .45, -.8))*t, "azalee_1", n=(0, 1, -.4), c=(1.1, 1.12, .9)) for _ in range(n)]
plante("glycine_mur", "mur", lambda s: [feuilles_haut(s), [grappe(s, (x, s.R.uniform(.78, .95), s.R.uniform(.55, .84)), s.R.uniform(.7, 1.5)) for x in (.12, .38, .62, .88)]] and s, "Glycine tombante", "Trailing Wisteria", 4)
plante("glycine_libre", "pend", lambda s: [feuilles_haut(s, 4, .5, .36), [grappe(s, (.5+.36*np.cos(a), s.R.uniform(.82, 1), .5+.36*np.sin(a)), s.R.uniform(.8, 1.7), .11) for a in np.arange(4)*1.6+s.R.random()]] and s, "Grappes de glycine", "Hanging Wisteria", 4)
def grappe_pleine(s, o, L):
    """Une longue grappe serree, comme sur l'image : large et touffue en haut, un pixel au bout, des petales qui depassent."""
    R = s.R; o = np.round(np.asarray(o, float)*16)/16; y = 0; i = 0; t = R.uniform(.86, 1.1)
    while y < L:
        q = y/L; k = 3 if i == 0 else (5, 5, 4, 3, 2, 1)[min(5, int(q*5.6+R.random()*.6))]; h = (3, 4, 4, 3, 3, 2)[min(5, int(q*6))]; e = R.integers(-1, 2, 2)*(1 if 1 < k else 0); a = o+np.array((e[0]*.6-k/2, 0, e[1]*.6-k/2))/16-(0, y+h/16, 0); c = t*R.uniform(.84, 1.14)*(1.06-.2*q); s.boite(a, a+np.array((k, h, k))/16, "cube_glycine_pleine", (c,)*3)
        if k > 2:
            g = R.random()*6.28; b = o+np.array((np.cos(g)*k*.62-1, -R.uniform(0, h-1), np.sin(g)*k*.62-1))/16-(0, y+2/16, 0); s.boite(b, b+2/16, "cube_glycine_pleine", (c*1.16,)*3)
        y += (h-.4)/16; i += 1
feuillage_gly = lambda s, n, z, e, ha=.92: [s.carte((s.R.uniform(.02, .98), s.R.uniform(ha-.22, ha+.06), z+s.R.uniform(-e, e)), np.array((1, s.R.uniform(-.4, .4), s.R.uniform(-.4, .4)))*.27, np.array((s.R.uniform(-.3, .3), .85, -.45))*.27, "lierre_1" if s.R.random() < .45 else "azalee_1", n=(0, 1, -.4), c=np.array((.84, .92, .62))*s.R.uniform(.8, 1.1)) for _ in range(n)]
plante("glycine_royale", "mur", lambda s: [feuillage_gly(s, 7, .74, .2), [grappe_pleine(s, (x+s.R.uniform(-.07, .07), s.R.uniform(.74, .98), z), s.R.uniform(*l)) for x, z, l in ((.12, .74, (.9, 2.3)), (.36, .58, (.7, 1.6)), (.60, .76, (1.0, 2.5)), (.86, .62, (.7, 1.9)))]] and s, "Glycine royale", "Royal Wisteria", 6, brut=True)
plante("glycine_royale_libre", "pend", lambda s: [feuillage_gly(s, 6, .5, .4), [grappe_pleine(s, (.5+.33*np.cos(a), s.R.uniform(.78, 1), .5+.33*np.sin(a)), s.R.uniform(.7, 1.9)) for a in np.arange(4)*1.57+s.R.random()]] and s, "Grappes de glycine royale", "Hanging Royal Wisteria", 6)
def lierre(L, n, larg=1., tex="lierre_1", c=(1, 1, 1)):
    def f(s):
        R = s.R
        for i in range(n): q = i/n; y = .95-L*q; k = .30*(1-.35*q); nn = unit((R.normal(0, .35), .35, -1)); u = unit(np.cross((0, 1, 0), nn)); v = np.cross(nn, u); a = R.uniform(-.6, .6); u, v = u*np.cos(a)+v*np.sin(a), v*np.cos(a)-u*np.sin(a); s.carte((.5+R.uniform(-.46, .46)*larg*(1-.4*q), y, .84-.10*R.random()-(.16 if q < .2 else 0)), u*k, v*k, tex, c=np.array(c)*R.uniform(.78, 1.08), n=(0, .5, -1))
        return s
    return f
plante("lierre_ely", "mur", lierre(.95, 9), "Lierre épais", "Thick Ivy", 4); plante("lierre_long", "mur", lierre(1.9, 11, .8), "Long lierre", "Long Ivy", 4); plante("lierre_libre", "pend", lambda s: [s.carte((.5+s.R.uniform(-.25, .25), .9-.2*i, .5+s.R.uniform(-.25, .25)), np.array((np.cos(i*1.9), 0, np.sin(i*1.9)))*.24, np.array((.1, 1, 0))*.24, "lierre_1", c=(.8+.25*s.R.random(),)*3, n=(0, .6, .4)) for i in range(9)] and s, "Lianes", "Hanging Vines", 4)
plante("mousse_mur", "mur", lambda s: [s.quad([(x+w, .98-h, z), (x, .98-h, z), (x, 1.02, z-.03), (x+w, 1.02, z-.03)], [(1, .75), (0, .75), (0, 0), (1, 0)], "mousse_bord", (.86+.2*s.R.random(),)*3, (0, .5, -1)) for x, w, h, z in ((-.03, .62, s.R.uniform(.5, .95), .965), (.40, .64, s.R.uniform(.4, .85), .94), (.15, .6, s.R.uniform(.25, .5), .90))] and s, "Mousse de paroi", "Wall Moss", 4)
def racines_mur(s):
    R = s.R
    for i in range(3): x = .18+.32*i+R.uniform(-.08, .08); L = R.uniform(.6, 1.3); chaine(s, [(x, 1.02, .98), (x+R.uniform(-.1, .1), .90, .82), (x+R.uniform(-.2, .2), 1-L*.6, .86), (x+R.uniform(-.25, .25), 1-L, .92)], .1875, "ecorce_figuier")
    return s
plante("racines_mur", "mur", racines_mur, "Racines de falaise", "Cliff Roots", 4)
# ------------------------------------------------------------------ les sculptures (atelier.py, sculptures.py), partagees en cases
from cases import enregistre, SCULPTURES
from sculptures import coquillages
def voile_eau(s):
    """Deux rideaux de filets blancs contre une chute ; le mur d'eau est derriere (z = 1)."""
    for z, k, d in ((.965, .94, 0), (.83, 1., .5)): u = [(1, 1), (0, 1), (0, 0), (1, 0)]; s.quad([(0, 0, z), (1, 0, z), (1, 1, z), (0, 1, z)][::-1], [((a+d) if d else a, b) for a, b in ((0, 1), (1, 1), (1, 0), (0, 0))][::-1] if not d else [(0, 0), (1, 0), (1, 1), (0, 1)], "chute_blanche", (k,)*3, n=(0, .8, -.6), fl=DOUBLE)
    return s
plante("voile_eau", "mur", voile_eau, "Voile de cascade", "Waterfall Veil", 1, brut=True)
def bouillon(s):
    for i in range(12): a = s.R.random()*6.28; r = .5*s.R.random()**.5; k = s.R.uniform(.14, .36); h = s.R.uniform(.12, .62)*(1.3-r*1.7); x, z = .5+r*np.cos(a), .5+r*np.sin(a); s.boite((x-k/2, -.06, z-k/2), (x+k/2, h, z+k/2), "bouillon", (s.R.uniform(.94, 1.),)*3)
    return s
plante("bouillon_eau", "eau", bouillon, "Bouillons de cascade", "Waterfall Froth", 5, brut=True)
k_ = iter(range(99)); plante("coquillage_ely", "plat", lambda s: coquillages(s, next(k_)), "Coquillages", "Seashells", 12, brut=True)
for n_ in ("deesse", "porteuse", "buste_ely", "fontaine_ely", "brasero_ely", "voile_plage", "transat", "porte_banniere", "bois_flotte", "branche_flottee", "barque_retournee", "marmite_goudron", "pile_planches", "etabli_naval", "sechoir_filets", "feu_de_plage", "chateau_de_sable", "panier_poissons", "feu_pilier", "feu_pendu", "feu_mural"): enregistre(P, n_, "sc_"+n_)
for n_ in ("coque_carcasse", "coque_bordee", "barque_neuve", "bigue"): enregistre(P, n_, "sc_"+n_, 1., 2)
enregistre(P, "deesse", "sc_colosse", 2.5, 2, "Colosse d'Elyshimasi", "Colossus of Elyshimasi")
enregistre(P, "roi", "sc_roi", 2., 1, dec=(.5, .5))
enregistre(P, "porte_roi", "sc_porte_roi")
enregistre(P, "sirene", "sc_sirene", 2.); enregistre(P, "lustre_mer", "sc_lustre_mer", 1.7); [enregistre(P, n_, "sc_"+n_) for n_ in ("colonne_mer", "porteuse_mer", "autel_sibylle", "tas_or_petit", "tas_or_grand", "panneau_dauphin", "panneau_poulpe", "applique_mer")]
for n_, genre_, etats_, boite_, lum_ in (("feu_sacre", "feu", ("feu_sacre", "feu_sacre_allume"), [[2, 0, 2, 14, 24, 14]], 15), ("coffre_antique", "coffre", ("coffre_antique", "coffre_antique_ouvert"), [[0, 0, 2, 16, 12, 14]], 0), ("coffre_roi", "coffre", ("coffre_roi", "coffre_roi_ouvert"), [[-2, 0, 1, 18, 15, 15]], 7),
        ("perle_sibylle", "rite", ("perle_sibylle", "perle_sibylle_vive"), [[4, 6, 0, 16, 16, 16]], 14), ("trepied_sibylle", "rite", ("trepied_sibylle", "trepied_sibylle_allume"), [[-2, 0, -2, 18, 24, 18]], 15), ("brasero_vent", "vent", ("brasero_vent", "brasero_vent_allume"), [[0, 0, 0, 16, 21, 16]], 13)):
    q_ = {}; [enregistre(q_, e_, "x_"+e_) for e_ in etats_]; f_ = [next(iter(q["formes"])) for n, q in q_.items()]; a_ = q_["x_"+n_]; P[n_] = dict(genre=genre_, formes=f_, fr=a_["fr"], en=a_["en"], boite=boite_, lum=lum_, icone=a_["icone"]); [SCULPTURES.pop("x_"+e_) for e_ in etats_]
if __name__ == "__main__": print(len(P), "plantes", {n: [len(f.q) for f in p["formes"]] for n, p in P.items()})
