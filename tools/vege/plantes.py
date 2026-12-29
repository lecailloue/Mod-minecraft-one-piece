"""Toutes les plantes d'Elyshimasi, sculptees une par une. P[nom] = dict(genre, formes, fr, en, ...).
genres : feuillage (les bouquets des arbres, teintes par l'endroit), herbe (au sol, sans collision), mur (accroche, tourne), pierre (au sol, solide), eau (pose sur l'eau), pend (pend dans le vide)."""
import numpy as np
from formes import *
P = {}
def plante(nom, genre, f, fr, en, n=3, **k): P[nom] = dict(genre=genre, formes=[f(Forme(sum(map(ord, nom))*7+i)) for i in range(n)], fr=fr, en=en, **k)
def dirs(n, R, haut=0.): """n directions bien reparties sur une boule."""; i = np.arange(n)+.5; f = np.arccos(1-2*i/n); t = np.pi*(1+5**.5)*i+R.random()*6.28; d = np.stack([np.sin(f)*np.cos(t), np.cos(f)+haut, np.sin(f)*np.sin(t)], 1); return unit(d+R.normal(0, .18, d.shape))
C_ = np.array((.5, .5, .5))
# ------------------------------------------------------------------ les bouquets des arbres
def bouquet(tex, n=9, r=.42, t=.46, aplat=1., haut=.1, creux=.20, tint=TINT, dresse=0., vrac=.5):
    """Une touffe sans contour net : des cartons de tailles variees, decales au hasard, tournes en tous sens ; l'ombrage suit le volume."""
    def f(s):
        R = s.R; b = R.uniform(-.10, .10, 3)*(1, aplat, 1); etir = R.uniform(.82, 1.2, 3)
        for i, d in enumerate(dirs(n, R, haut)):
            o = C_+b+d*(r, r*aplat, r)*etir*R.uniform(.45, 1.25); nn = unit(d*(1, 1/aplat, 1)+R.normal(0, vrac, 3)); a = R.random()*6.28 if not dresse else R.uniform(-dresse, dresse); ref = np.array((0, 1., 0)) if abs(nn[1]) < .92 else np.array((1., 0, 0)); u = unit(np.cross(ref, nn)); v = np.cross(nn, u); u, v = u*np.cos(a)+v*np.sin(a), v*np.cos(a)-u*np.sin(a); k = t*R.uniform(.72, 1.22); p = [o-u*k-v*k, o+u*k-v*k, o+u*k+v*k, o-u*k+v*k]
            N_ = [unit((q-C_)*(1, 1.2/aplat**.5, 1)+(0, .32, 0)) for q in p]; g = R.uniform(.93, 1.05); c = [np.full(3, g*(1-creux*np.clip(.62-(q[1]-.5)*.9/aplat, 0, 1))) for q in p]; q = [(0, 1), (1, 1), (1, 0), (0, 0)]; s.quad(p, q, tex[int(R.integers(len(tex)))], c, N_, DOUBLE | tint, .38)
        return s
    return f
FR = "Feuillage de "
plante("fe_cerisier", "feuillage", bouquet(["cerisier_1", "cerisier_2", "cerisier_3"], 9, .44, .44), "Fleurs de cerisier", "Cherry Blossom", 4, teintes=[(255, 236, 244), (255, 206, 228), (255, 176, 212), (246, 142, 190)], grain=11)
plante("fe_olivier", "feuillage", bouquet(["olivier_1", "olivier_1", "olivier_2"], 8, .44, .46), "Feuillage d'olivier", "Olive Foliage", 4, teintes=[(214, 224, 196), (184, 200, 160), (156, 176, 134)], grain=9)
plante("fe_pin", "feuillage", bouquet(["pin_1", "pin_2"], 9, .42, .46, .52, .35, .30), "Aiguilles de pin", "Pine Needles", 4, teintes=[(255, 255, 160), (222, 238, 140), (176, 208, 122)], grain=10)
plante("fe_parasol", "feuillage", bouquet(["pin_1", "pin_2"], 9, .44, .48, .62, .3, .30), "Aiguilles de pin parasol", "Stone Pine Needles", 3, teintes=[(255, 255, 150), (236, 246, 130), (200, 222, 116)], grain=10)
plante("fe_cypres", "feuillage", bouquet(["cypres_1", "cypres_2"], 8, .36, .50, 1.15, 0, .2, dresse=.22, vrac=.3), "Feuillage de cyprès", "Cypress Foliage", 4, teintes=[(255, 255, 190), (236, 246, 170), (204, 222, 150)], grain=8)
plante("fe_erable", "feuillage", bouquet(["erable_1", "erable_2"], 8, .44, .48, .62, .2), "Feuillage d'érable rouge", "Red Maple Foliage", 4, teintes=[(244, 128, 66), (222, 74, 48), (186, 40, 42), (150, 28, 40)], grain=9)
plante("fe_erable_vert", "feuillage", bouquet(["erable_1", "erable_2"], 8, .44, .48, .62, .2), "Feuillage d'érable vert", "Green Maple Foliage", 4, teintes=[(196, 216, 92), (158, 192, 78), (126, 168, 70)], grain=9)
plante("fe_figuier", "feuillage", bouquet(["figuier_1"], 8, .42, .50), "Feuillage de figuier", "Fig Foliage", 4, teintes=[(255, 255, 225), (225, 240, 200), (200, 222, 176)], grain=9)
plante("fe_laurier", "feuillage", bouquet(["laurier_1"], 8, .42, .48), "Feuillage de laurier", "Laurel Foliage", 4, teintes=[(255, 255, 230), (222, 238, 196), (190, 214, 170)], grain=8)
plante("fe_bosquet", "feuillage", bouquet(["bosquet_1", "bosquet_2"], 8, .42, .48), "Feuillage de bosquet", "Grove Foliage", 4, teintes=[(250, 250, 200), (214, 230, 170), (176, 206, 146), (150, 184, 120)], grain=10)
def feuilles_bambou(s):
    """Des etoiles de longues feuilles qui retombent."""
    R = s.R
    for e in range(3):
        o = C_+R.uniform(-.34, .34, 3)*(1, .8, 1); a0 = R.random()*6.28; k = R.uniform(.8, 1.1)
        for i in range(6): a = a0+i*1.047+R.uniform(-.25, .25); L = R.uniform(.68, 1.05)*k; d = np.array((np.cos(a), 0, np.sin(a))); up = R.uniform(.02, .22); s.ruban([o, o+d*L*.5+(0, up, 0), o+d*L-(0, R.uniform(.05, .28), 0)], [.02, .10, .012], "feuille_longue", cote=np.cross(d, (0, 1, 0)), n=unit(d*.4+(0, 1, 0)), c0=(.86,)*3, c1=(1.05, 1.05, .95), uv=(.15, .05, .85, .95), fl=DOUBLE | TINT)
    return s
plante("fe_bambou", "feuillage", feuilles_bambou, "Feuilles de bambou", "Bamboo Leaves", 4, teintes=[(228, 250, 150), (196, 232, 120), (170, 212, 108)], grain=7)
# ------------------------------------------------------------------ les arbustes
def boule_basse(tex, n=11, r=.42, h=.42, t=.42, tint=TINT, plus=None, c=(1, 1, 1)):
    """Un arbuste rond pose au sol."""
    def f(s):
        R = s.R; o0 = np.array((.5, h*.62, .5))
        for d in dirs(n*2, R, .25):
            if d[1] < -.25: continue
            o = o0+d*(r, h*.8, r)*R.uniform(.85, 1.12); nn = unit(d+R.normal(0, .3, 3)); a = R.random()*6.28; ref = np.array((0, 1., 0)) if abs(nn[1]) < .92 else np.array((1., 0, 0)); u = unit(np.cross(ref, nn)); v = np.cross(nn, u); u, v = u*np.cos(a)+v*np.sin(a), v*np.cos(a)-u*np.sin(a); k = t*R.uniform(.85, 1.15); p = [o-u*k-v*k, o+u*k-v*k, o+u*k+v*k, o-u*k+v*k]
            s.quad(p, [(0, 1), (1, 1), (1, 0), (0, 0)], tex[int(R.integers(len(tex)))], [np.array(c)*(.70+.34*np.clip(q[1]/(h*1.7), 0, 1)) for q in p], [unit((q-o0)*(1, 1.3, 1)+(0, .3, 0)) for q in p], DOUBLE | tint)
        plus and plus(s, o0, r, h); return s
    return f
def couvre(tex, n, taille):
    def f(s, o0, r, h):
        for d in dirs(int(n*1.5), s.R, .5):
            if d[1] > -.1: s.fleur(o0+d*(r+.19, h*.8+.19, r+.19), d+(0, .3, 0), taille*s.R.uniform(.82, 1.15), tex, s.R.random()*6)
    return f
plante("azalee_ely", "herbe", boule_basse(["azalee_1"], 9, .44, .44, .40, 0, couvre("petale_rose", 16, .20)), "Azalée en fleurs", "Blooming Azalea", 4)
plante("azalee_pale", "herbe", boule_basse(["azalee_1"], 9, .42, .40, .40, 0, couvre("petale_pale", 15, .18)), "Azalée pâle", "Pale Azalea", 3)
plante("camelia", "herbe", boule_basse(["laurier_1"], 10, .42, .60, .40, 0, couvre("petale_rouge", 9, .16)), "Camélia", "Camellia", 3)
plante("laurier_rose", "herbe", boule_basse(["laurier_1"], 10, .40, .66, .42, 0, couvre("petale_pale", 9, .15)), "Laurier-rose", "Oleander", 3)
plante("arbuste", "herbe", boule_basse(["bosquet_1", "bosquet_2"], 9, .42, .44, .42), "Arbuste", "Shrub", 4, teintes=[(250, 250, 200), (214, 230, 170), (176, 206, 146)], grain=8)
plante("arbuste_sec", "herbe", boule_basse(["olivier_1"], 9, .42, .40, .42), "Arbuste argenté", "Silver Shrub", 4, teintes=[(206, 214, 170), (176, 190, 140), (190, 180, 124)], grain=8)
# ------------------------------------------------------------------ les touffes de brins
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
plante("herbe_ely", "herbe", lames(11, .52, "brin_vert", .042), "Herbe tendre", "Soft Grass", 4)
plante("herbe_haute_ely", "herbe", lames(14, .95, "brin_vert", .046, .34, .34), "Herbe haute", "Tall Grass Tuft", 4)
plante("herbe_doree", "herbe", lames(12, .62, "brin_dore", .030, .30, .22), "Herbe dorée", "Golden Grass", 4)
def epis(tex, l, w):
    def f(s, B):
        for o, d, e, H in B[::2]: u = unit(np.cross(d, (0, 1, .01))); v = d*.6+np.array((0, .5, 0)); [s.quad([o-q*w-v*.02, o+q*w-v*.02, o+q*w+v*l, o-q*w+v*l], [(.2, 1), (.8, 1), (.8, 0), (.2, 0)], tex, (1, 1, 1), (0, 1, .2)) for q in (u, unit(np.cross(v, u)))]
    return f
plante("graminee", "herbe", lames(13, .82, "brin_dore", .024, .28, .24, plus=epis("epi_dore", .34, .055)), "Graminée dorée", "Golden Oats", 4)
plante("herbe_dune_ely", "herbe", lames(14, .70, "brin_dune", .030, .42, .42), "Herbe de dune", "Dune Grass", 4)
def plumets(s, B):
    for i, (o, d, e, H) in enumerate(B[:5]):
        b = np.array((.5, 0, .5))+e*.08; t = o+e*.10+np.array((0, .55, 0)); m = (b+t)/2+e*.02; s.tube([b, m, t], [.018, .014, .010], "tige", 4); v = unit(e*.55+(0, 1, 0)); w = unit(np.cross(v, e)); [s.quad([t-q*.15-v*.05, t+q*.15-v*.05, t+q*.15+v*.62+e*.10, t-q*.15+v*.62+e*.10], [(0, 1), (1, 1), (1, 0), (0, 0)], "plumet", (1, 1, 1), (0, 1, .2)) for q in (w, unit(np.cross(v, w)))]
plante("plumet_dune", "herbe", lames(16, 1.15, "brin_dune", .034, .30, .36, 4, plus=plumets), "Roseau à plumets", "Plume Reed", 3)
plante("roseau_ely", "herbe", lames(12, 1.35, "brin_vert", .040, .16, .12, 4), "Roseaux", "Reeds", 3)
# ------------------------------------------------------------------ la garrigue : lavande, romarin, thym
def lavandes(s, B):
    for o, d, e, H in B:
        v = unit(d+(0, .4, 0)); u = unit(np.cross(v, (0, 1, .02))); w = np.cross(u, v); L = .20+.07*s.R.random(); [s.quad([o-q*.10-v*.06, o+q*.10-v*.06, o+q*.10+v*L*1.5, o-q*.10+v*L*1.5], [(0, 1), (1, 1), (1, 0), (0, 0)], "epi_lavande", (.84+.3*s.R.random(),)*3, (0, 1, .1)) for q in (u, w)]
plante("lavande_ely", "herbe", lames(19, .60, "brin_gris", .022, .36, .10, 2, .20, plus=lavandes), "Lavande en touffe", "Lavender Bush", 4)
plante("lavande_jeune", "herbe", lames(10, .42, "brin_gris", .018, .30, .10, 2, .15, plus=lavandes), "Jeune lavande", "Young Lavender", 3)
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
plante("romarin", "herbe", brindilles(10, .62, "cypres_1", l=.24, fleur="petale_mauve", c=(1.5, 1.45, 1.55)), "Romarin", "Rosemary", 3)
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
def tiges_fleuries(n, h, tex, r, feuille="brin_vert", herbe=5, etal=.36):
    def f(s):
        R = s.R; lames(herbe, h*.62, feuille, .034)(s)
        for i in range(n): a = i*2.4+R.random(); d = np.array((np.cos(a), 0, np.sin(a))); H = h*R.uniform(.7, 1.08); o = np.array((.5, 0, .5))+d*.14*R.random(); t = o+d*etal*R.uniform(.35, 1.05)+(0, H, 0); s.ruban([o, (o+t)/2-d*.04, t], .014, "tige", cote=(-d[2], 0, d[0]), n=(0, 1, .2)); s.fleur(t, d*R.uniform(.1, .9)+(0, 1, 0), r*R.uniform(.85, 1.15), tex, R.random()*6)
        return s
    return f
plante("marguerites_ely", "herbe", tiges_fleuries(8, .50, "petale_blanc", .125), "Marguerites", "Daisies", 4)
plante("boutons_or", "herbe", tiges_fleuries(9, .40, "petale_jaune", .10), "Boutons-d'or", "Buttercups", 4)
plante("coquelicots", "herbe", tiges_fleuries(6, .56, "coquelicot", .13), "Coquelicots", "Poppies", 3)
plante("lys_ely", "herbe", tiges_fleuries(5, .72, "lys", .19, herbe=8), "Lys blancs", "White Lilies", 3)
plante("genet_ely", "herbe", lambda s: couvre("petale_jaune", 26, .085)(boule_basse(["bosquet_2"], 6, .36, .50, .38, 0, None, (.95, 1, .8))(s), np.array((.5, .32, .5)), .38, .56) or s, "Genêt en fleurs", "Flowering Broom", 3)
# ------------------------------------------------------------------ les sous-bois : fougeres, feuilles mortes, petales, racines
def fougere(n, L, tex="fronde", w=.24, leve=.62):
    def f(s):
        R = s.R
        for i in range(n):
            a = i*2.4+R.uniform(-.25, .25); d = np.array((np.cos(a), 0, np.sin(a))); l = L*R.uniform(.72, 1.1); h = leve*R.uniform(.65, 1.15)*(1 if i < n*.7 else 1.35); t = np.linspace(0, 1, 5); pts = [np.array((.5, .02, .5))+d*l*q**1.15+(0, h*np.sin(q*2.25)*.9, 0) for q in t]; s.ruban(pts, [w*.55, w*.95, w, w*.8, w*.45], tex, cote=np.cross(d, (0, 1, 0)), c0=(.78,)*3, c1=(1.1, 1.1, 1), n=unit(d*.35+(0, 1, 0)))
        return s
    return f
plante("fougere_ely", "herbe", fougere(9, .86), "Grande fougère", "Great Fern", 4)
plante("petite_fougere", "herbe", fougere(6, .50, w=.16, leve=.40), "Petite fougère", "Small Fern", 4)
plante("fougere_sombre", "herbe", fougere(8, .78, "fronde_sombre", leve=.52), "Fougère des ombres", "Shade Fern", 3)
def au_sol(n, f):
    def g(s):
        for i in range(n): f(s, np.array((s.R.uniform(-.05, 1.05), .012+.006*(i % 4), s.R.uniform(-.05, 1.05))))
        return s
    return g
def petale_seul(s, o): a = s.R.random()*6.28; r = s.R.uniform(.05, .085); s.carte(o, np.array((np.cos(a), s.R.uniform(-.25, .25), np.sin(a)))*r, np.array((-np.sin(a), .1, np.cos(a)))*r*.7, ("petale_pale", "petale_rose", "petale_pale")[int(s.R.integers(3))], n=(0, 1, 0))
plante("petales_ely", "herbe", lambda s: [au_sol(13, petale_seul)(s), [s.fleur((s.R.uniform(.05, .95), .03+.01*i, s.R.uniform(.05, .95)), (s.R.normal(0, .18), 1, s.R.normal(0, .18)), .12*s.R.uniform(.8, 1.2), ("petale_pale", "petale_rose")[i % 2], s.R.random()*6) for i in range(4)]] and s, "Pétales tombés", "Fallen Petals", 4)
plante("feuilles_mortes", "herbe", au_sol(12, lambda s, o: s.carte(o, *(lambda a, r: (np.array((np.cos(a), s.R.uniform(-.2, .2), np.sin(a)))*r, np.array((-np.sin(a), .15, np.cos(a)))*r))(s.R.random()*6.28, s.R.uniform(.09, .15)), "erable_1", (.1, .1, .5, .5), ((.82, .46, .22), (.70, .34, .16), (.80, .62, .30), (.52, .34, .20))[int(s.R.integers(4))], (0, 1, 0))), "Feuilles mortes", "Dead Leaves", 4)
def branche_morte(s):
    R = s.R; a = R.random()*6.28; d = np.array((np.cos(a), 0, np.sin(a))); o = C_*(1, 0, 1)+(0, .05, 0); s.tube([o-d*.62, o-d*.1+(0, .05, 0), o+d*.35+(0, .02, .06), o+d*.72+(0, .12, 0)], [.055, .05, .035, .015], "ecorce_figuier", 5)
    for q, k in ((-.1, 1), (.25, -1), (.4, 1)): e = unit(d+np.array((-d[2], 0, d[0]))*k*.9+(0, .55, 0)); s.tube([o+d*q+(0, .04, 0), o+d*q+e*.2, o+d*q+e*.36+(0, .05, 0)], [.028, .02, .008], "ecorce_figuier", 4)
    return s
plante("rameau_mort", "herbe", branche_morte, "Branche morte", "Fallen Branch", 3)
# ------------------------------------------------------------------ les pierres et les mousses
plante("cailloux_ely", "herbe", lambda s: [s.caillou((s.R.uniform(.12, .88), .03, s.R.uniform(.12, .88)), np.array((1, .62, .85))*s.R.uniform(.05, .13), "pierre", int(s.R.integers(9999)), 5, 3, (.9+.2*s.R.random(),)*3) for i in range(6)] and s, "Petites pierres", "Pebbles", 4)
def rocher(gros, mou=None, plus=None):
    def f(s):
        R = s.R; s.caillou((.5, gros*.30, .5), np.array((1, .78, .92))*gros, "pierre", int(R.integers(9999)), 8, 5, mousse=mou, aplat=.5); [s.caillou((.5+np.cos(a)*gros*.95, gros*.14, .5+np.sin(a)*gros*.95), np.array((1, .8, .9))*gros*R.uniform(.28, .5), "pierre", int(R.integers(9999)), 7, 4, mousse=mou, aplat=.5) for a in R.uniform(0, 6.28, 2)]; plus and plus(s, gros); return s
    return f
plante("rocher_ely", "pierre", rocher(.56), "Rocher", "Boulder", 4, boite=[2, 0, 2, 14, 12, 14])
plante("rocher_moussu", "pierre", rocher(.56, "mousse"), "Rocher moussu", "Mossy Boulder", 4, boite=[2, 0, 2, 14, 12, 14])
plante("gros_rocher", "pierre", rocher(.92, None), "Gros rocher", "Large Boulder", 3, boite=[0, 0, 0, 16, 16, 16])
plante("gros_rocher_moussu", "pierre", rocher(.92, "mousse"), "Gros rocher moussu", "Large Mossy Boulder", 3, boite=[0, 0, 0, 16, 16, 16])
def coussin_mousse(s):
    """Un tapis de mousse bombe qui deborde sur les cotes du bloc."""
    R = s.R; n = 7; g = np.linspace(-.06, 1.06, n); H_ = np.array([[max(.004, .13*np.sin(np.pi*np.clip(x, 0, 1))**.6*np.sin(np.pi*np.clip(z, 0, 1))**.6*R.uniform(.7, 1.25)+.012) for z in g] for x in g])
    for i in range(n-1):
        for j in range(n-1): p = [(g[i], H_[i, j+1], g[j+1]), (g[i+1], H_[i+1, j+1], g[j+1]), (g[i+1], H_[i+1, j], g[j]), (g[i], H_[i, j], g[j])]; s.quad(p, [(i/(n-1), (j+1)/(n-1)), ((i+1)/(n-1), (j+1)/(n-1)), ((i+1)/(n-1), j/(n-1)), (i/(n-1), j/(n-1))], "mousse", (R.uniform(.9, 1.08),)*3, None, 0)
    for k in range(4): a = k*np.pi/2; d = np.array((np.cos(a), 0, np.sin(a))); u = np.array((d[2], 0, -d[0])); o = C_*(1, 0, 1)+d*.525; s.quad([o-u*.56-(0, .42, 0), o+u*.56-(0, .42, 0), o+u*.56+(0, .02, 0), o-u*.56+(0, .02, 0)], [(0, .62), (1, .62), (1, 0), (0, 0)], "mousse_bord", (1, 1, 1), unit(d+(0, .4, 0)))
    return s
plante("tapis_mousse", "herbe", coussin_mousse, "Coussin de mousse", "Moss Cushion", 3)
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
    """Une grappe de glycine : des petites fleurs en spirale, serrees en haut, rares au bout."""
    R = s.R; o = np.asarray(o, float); n = int(L*17)
    for i in range(n): q = (i/n)**.9; a = i*2.4; k = r*(1.15-.95*q)*(1 if q > .06 else .6); d = np.array((np.cos(a), 0, np.sin(a))); p = o+d*k-(0, L*q, 0); e = .088*(1.15-.6*q); u = np.array((-d[2], 0, d[0]))*e; v = np.array((d[0]*.4, 1, d[2]*.4))*e*1.15; s.quad([p-u-v, p+u-v, p+u+v, p-u+v], [(0, 1), (1, 1), (1, 0), (0, 0)], "fl_glycine", (.80+.32*R.random(),)*3, unit(d+(0, .35, 0)))
def feuilles_haut(s, n=4, z=.72, t=.34): [s.carte((s.R.uniform(.1, .9), s.R.uniform(.72, .98), z+s.R.uniform(-.2, .14)), np.array((1, s.R.uniform(-.3, .3), s.R.uniform(-.3, .3)))*t, np.array((0, .45, -.8))*t, "azalee_1", n=(0, 1, -.4), c=(1.1, 1.12, .9)) for _ in range(n)]
plante("glycine_mur", "mur", lambda s: [feuilles_haut(s), [grappe(s, (x, s.R.uniform(.78, .95), s.R.uniform(.55, .84)), s.R.uniform(.7, 1.5)) for x in (.12, .38, .62, .88)]] and s, "Glycine tombante", "Trailing Wisteria", 4)
plante("glycine_libre", "pend", lambda s: [feuilles_haut(s, 4, .5, .36), [grappe(s, (.5+.36*np.cos(a), s.R.uniform(.82, 1), .5+.36*np.sin(a)), s.R.uniform(.8, 1.7), .11) for a in np.arange(4)*1.6+s.R.random()]] and s, "Grappes de glycine", "Hanging Wisteria", 4)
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
    for i in range(4): x = .12+.25*i+R.uniform(-.06, .06); L = R.uniform(.7, 1.35); s.tube([(x, 1.02, 1.), (x+R.uniform(-.1, .1), .86, .82), (x+R.uniform(-.2, .2), 1-L*.6, .88), (x+R.uniform(-.25, .25), 1-L, .95)], [.07, .06, .04, .014], "ecorce_figuier", 5)
    return s
plante("racines_mur", "mur", racines_mur, "Racines de falaise", "Cliff Roots", 4)
if __name__ == "__main__": print(len(P), "plantes", {n: [len(f.q) for f in p["formes"]] for n, p in P.items()})
