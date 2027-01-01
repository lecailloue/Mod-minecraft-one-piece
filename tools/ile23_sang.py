"""Le vieux sang de la prison et du vieux chateau : des flaques sechees, des gouttes, des trainees, des empreintes sur les murs. Charge a la fin de ile23_vie.py ; tools/ile23/sang.py les pose.
Par terre, chaque tache est une seule image de trois blocs sur trois ; aux murs, elle est coupee en morceaux. Du sang seche : brun rouge, plus sombre sur ses bords, plus maigre la ou il a ete essuye."""
SANG_ = {}   # nom : les cases ou il y a vraiment quelque chose
def bruit_s(r, h, w, e):
    g = r.random((h//e+2, w//e+2)); y, x = np.mgrid[0:h, 0:w]/e; i, j = y.astype(int), x.astype(int); a, b = y-i, x-j; a, b = a*a*(3-2*a), b*b*(3-2*b)
    return (g[i, j]*(1-b)+g[i, j+1]*b)*(1-a)+(g[i+1, j]*(1-b)+g[i+1, j+1]*b)*a
class Sang:
    """On ajoute des gouttes et des coulees dans un champ d'epaisseur ; peindre() en fait du sang seche."""
    def __init__(s, r, w, h): s.r, s.w, s.h = r, w, h; s.y, s.x = np.mgrid[0:h, 0:w].astype(float); s.e = np.zeros((h, w)); s.n = .55*bruit_s(r, h, w, 8)+.45*bruit_s(r, h, w, 4); s.x += (bruit_s(r, h, w, 10)-.5)*7; s.y += (bruit_s(r, h, w, 10)-.5)*7
    def goutte(s, x, y, a, b=None, t=0., k=1.): b = b or a; c, d = np.cos(t), np.sin(t); u, v = (s.x-x)*c+(s.y-y)*d, -(s.x-x)*d+(s.y-y)*c; s.e = np.maximum(s.e, k*np.clip(1.5-np.hypot(u/a, v/b), 0, 1))
    def coulee(s, x, y, L, l, k=1.):   # le long d'un mur : elle descend, s'amincit, et finit par une goutte
        for j in range(int(L)): x += s.r.choice([-.4, 0, 0, 0, .4]); q = j/L; s.goutte(x, y+j, l*(1-.55*q), None, 0, k*(1-.25*q))
        s.goutte(x, y+L, l*.95, l*1.3, 0, k)
    def eclats(s, x, y, n, r0, r1, t0=0., t1=6.283, grand=2.2):
        for _ in range(n): t, d = s.r.uniform(t0, t1), r0+(r1-r0)*s.r.random()**1.5; a = max(.65, grand*(1-.7*(d-r0)/(r1-r0))*s.r.uniform(.4, 1)); s.goutte(x+np.cos(t)*d, y+np.sin(t)*d, a*s.r.uniform(1.1, 2.1), a*.75, t)
    def peindre(s, maigre=None):
        """Il est la depuis des annees : bruni, passe, craquele ; il s'ecaille, la pierre revient par plaques, et il ne reste vraiment que le tour des flaques, ou il a seche en dernier."""
        m = s.e-.42*s.n*(s.e < .98)-(0 if maigre is None else maigre); plein = m > .18; o = np.zeros((s.h, s.w, 4)); dd = nd_.distance_transform_edt(plein); g = s.r.random((s.h, s.w)); b = lambda e: bruit_s(s.r, s.h, s.w, e)
        gros, moyen, fin = b(14), b(6), b(3); bord = plein & (dd < 1.5); anneau = plein & (dd >= 1.5) & (dd < 3.2); use = .46*gros+.34*moyen+.20*fin
        pays = b(7); fente = plein & (dd > 2.5) & (np.abs(pays-.5) < .035) | plein & (dd > 2.5) & (np.abs(b(5)-.46) < .022)   # les craquelures
        c = np.array((92, 46, 36.))*(1-use[..., None])+np.array((70, 27, 23.))*use[..., None]; c = c*(.90+.16*fin+.10*(g-.5))[..., None]; tour = (np.clip((nd_.maximum_filter(dd, 13)-3.2)/4, 0, 1)*(.45+.75*moyen))[..., None]; c = np.where(bord[..., None], c*(1-.26*tour), np.where(anneau[..., None], c*(1-.12*tour), c)); c[fente] = c[fente]*.5+np.array((120, 104, 98.))*.5
        tour = tour[..., 0]; a = 92+104*use+22*fin; a = np.where(bord, a-26+84*tour, np.where(anneau, a+30*tour, a)); a[fente] *= .35; k = plein & ~bord & (.5*moyen+.3*gros+.2*g < .325); a[k] *= .25; a[plein & (dd < 2.5) & (g < .10)] *= .3   # les ecailles parties
        o[..., :3] = c; o[..., 3] = np.where(plein, np.clip(a, 0, 206), 0); return o
import scipy.ndimage as nd_
def au_sol(n, fr, en, f):
    o = f(rng(n)); SANG_[n] = [[c-1, l-1] for l in range(3) for c in range(3) if (o[l*32:l*32+32, c*32:c*32+32, 3] > 0).mean() > .03]
    add(n, "draperie", None, fr, en, "wool", .1, tool="hoe", png={n: o}, tx={"t": ID+"block/ville/"+n, "particle": ID+"block/ville/"+n}, els=[{"from": [-16, .22, -16], "to": [32, .22, 32], "faces": {"up": {"texture": "#t", "uv": [0, 0, 16, 16]}}}], bx=[[2, 0, 2, 14, .5, 14]], ao=False, rendu="minecraft:translucent")
def flaque(taille, cx=48, cy=48):
    def f(r):
        s = Sang(r, 96, 96); s.goutte(cx, cy, 15*taille, 12*taille, r.uniform(0, 3))
        for _ in range(7): t, d = r.uniform(0, 6.3), r.uniform(8, 17)*taille; s.goutte(cx+np.cos(t)*d, cy+np.sin(t)*d, r.uniform(5, 9)*taille, r.uniform(4, 7)*taille, t)
        s.eclats(cx, cy, 16, 20*taille, 40*min(1, taille), grand=2.4); return s.peindre()
    return f
def eclabousse(r):
    s = Sang(r, 96, 96); t0 = r.uniform(0, 6.3); s.goutte(48-np.cos(t0)*14, 48-np.sin(t0)*14, 10, 7, t0); s.eclats(48-np.cos(t0)*14, 48-np.sin(t0)*14, 46, 6, 54, t0-.75, t0+.75, 3.4); s.eclats(48, 48, 14, 8, 40, grand=1.6); return s.peindre()
def gouttes(r):   # quelqu'un est passe la en perdant son sang
    s = Sang(r, 96, 96)
    for y in np.arange(5, 92, 8.5): x = 48+r.normal(0, 5); a = r.uniform(1.6, 3.6); s.goutte(x, y+r.uniform(-2, 2), a); r.random() < .6 and s.eclats(x, y, 3, a+1, a+6, grand=1.1)
    return s.peindre()
def trainee(bout):
    """Un corps qu'on a tire : une bande rayee dans le sens de la longueur, qui continue d'un morceau a l'autre ; bout : elle commence dans une flaque et s'use."""
    def f(r):
        s = Sang(r, 96, 96); s.y, s.x = np.mgrid[0:96, 0:96].astype(float); u = s.x-48-1.6*np.sin(s.y/96*6.283)-1.2*np.sin(s.y/96*12.566+1); s.e = np.clip(1.5-np.abs(u)/11.5, 0, 1)
        raies = np.interp(np.clip(u+20, 0, 39.9), np.arange(41), r.random(41)); long_ = bruit_s(r, 96, 96, 16); long_ = long_*.5+.5*np.roll(long_, 48, 0); m = np.clip(.98*raies**.7+.55*(long_-.5)+.10*r.random((96, 96))-.04, 0, 1)
        if bout: m += np.clip((s.y-34)/62, 0, 1)*.95; k = Sang(r, 96, 96); k.goutte(48, 22, 17, 12); k.eclats(48, 22, 12, 14, 30, grand=2.); s.e = np.maximum(s.e, k.e); m = np.where(k.e > .5, 0, m)
        else: q = np.minimum(s.y, 95-s.y); m = np.where(q < 4, np.clip(.98*raies**.7, 0, 1), m)
        return s.peindre(m)
    return f
def pas(r):
    """Des pieds nus, qui ont marche dans la flaque : de moins en moins marques."""
    s = Sang(r, 96, 96); s.y, s.x = np.mgrid[0:96, 0:96].astype(float); m = np.zeros((96, 96))
    for i, (y, c) in enumerate(((84, 1), (62, -1), (40, 1), (18, -1))):
        x = 48+c*6.5
        s.goutte(x, y+5, 2.5, 2.7); s.goutte(x+c*1., y+1, 1.6, 3.6); s.goutte(x+c*.2, y-4.2, 3.2, 2.5); [s.goutte(x-c*(3.1-1.65*j), y-8.3+(.0, -.3, .1, .7, 1.5)[j], (1.15, .8, .75, .7, .65)[j]) for j in range(5)]; m += np.where(np.abs(s.y-y) < 11, i*.07, 0)
    return s.peindre(m)
au_sol("sang_flaque_a", "Flaque de sang séché", "Dried Blood Pool", flaque(1.18)); au_sol("sang_flaque_b", "Petite flaque de sang séché", "Small Dried Blood Pool", flaque(.72)); au_sol("sang_flaque_c", "Flaque de sang étalée", "Spread Dried Blood", flaque(.95, 44, 52))
au_sol("sang_eclats", "Éclaboussures de sang", "Blood Splatter", eclabousse); au_sol("sang_gouttes", "Gouttes de sang", "Blood Drops", gouttes); au_sol("sang_trainee", "Traînée de sang", "Blood Trail", trainee(False)); au_sol("sang_trainee_bout", "Début de traînée de sang", "Blood Trail Start", trainee(True)); au_sol("sang_pas", "Pas ensanglantés", "Bloody Footprints", pas)
# ------------------------------------------------------------------ aux murs
def main_(s, x, y, t=0., c=1, k=1.):
    """Une main posee a plat : la paume, quatre doigts, le pouce du cote c."""
    u = lambda a, b: (x+a*np.cos(t)-b*np.sin(t), y+a*np.sin(t)+b*np.cos(t)); s.goutte(*u(0, 0), 3.3, 3.6, t, k)
    for a, L in ((-4.2, 5), (-1.5, 7), (1.3, 7), (4., 5)): [s.goutte(*u(a*(.86+.05*j), -4.4-j), .62, .8, t, k) for j in range(L)]
    [s.goutte(*u(c*(3.9+.75*j), .4-.8*j), .8, .9, t, k) for j in range(5)]
def mur_gicle(r):
    s = Sang(r, 64, 64); s.goutte(30, 20, 11, 8, .4); s.eclats(30, 20, 40, 8, 30, grand=3.); [s.coulee(x, 20+r.uniform(0, 5), L, l) for x, L, l in ((23, 30, 1.7), (28, 20, 1.3), (33, 37, 2.), (38, 15, 1.2), (19, 12, 1.1), (43, 22, 1.2))]; return s.peindre()
def mur_mains(r):
    s = Sang(r, 32, 64); s.y, s.x = np.mgrid[0:64, 0:32].astype(float); main_(s, 9, 15, -.16, 1); main_(s, 23, 27, .13, -1)
    for x, y, L in ((7.2, 18, 22), (9.4, 18, 33), (11.4, 17, 17), (21.2, 30, 15), (23.4, 30, 27)): [s.goutte(x+.5*np.sin(j/6.), y+j, 1.0*(1-.4*j/L), None, 0, 1-.5*j/L) for j in range(L)]   # elles ont glisse
    return s.peindre()
def mur_coule(r): s = Sang(r, 32, 64); s.goutte(16, 9, 8, 4.5); [s.coulee(x, 9, L, l) for x, L, l in ((10, 30, 1.5), (14, 46, 2.1), (19, 24, 1.4), (23, 36, 1.6))]; s.eclats(16, 10, 12, 7, 15, grand=1.5); return s.peindre()
for n, W_, H_, f, fr, en in (("sang_mur_a", 2, 2, mur_gicle, "Mur éclaboussé de sang", "Blood-Splattered Wall"), ("sang_mur_mains", 1, 2, mur_mains, "Mains ensanglantées sur un mur", "Bloody Handprints"), ("sang_mur_b", 1, 2, mur_coule, "Coulures de sang", "Blood Streaks")):
    avant_ = set(C); peint(n, W_, H_, f(rng(n)), fr, en)
    for q in set(C)-avant_: C[q]["translucide"] = True
json.dump(SANG_, open("tools/ile23/sang.json", "w"))
