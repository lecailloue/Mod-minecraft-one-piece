"""Le minerai : plus un seul cube. Les pepites, les roches, l'argent et le charbon sont des cailloux a facettes (client/Vegetation.java, « cailloux »), et l'or court dans la roche en filons. Charge a la fin de ile23_vie.py.
Ici on trie les paves des tas, des caisses et des wagonnets : le bois et le fer restent des paves, le reste devient des cailloux."""
def brut_(c, sombre, clair, pique=.10, eclat=.06):
    def f(r):
        k = .84+.16*dou(r, 8)+.12*dou(r, 4)+.06*r.random((32, 32)); o = im2(c, k); q = r.random((32, 32))*.6+dou(r, 4)*.4; m = q < np.quantile(q, pique); o[m, :3] = np.array(sombre)*(.8+.4*r.random((32, 32)))[m][:, None]; m = q > np.quantile(q, 1-eclat); o[m, :3] = clair; return np.clip(o, 0, 255)
    return f
def poli(P):
    """Un metal poli, seize facettes de seize points : quatre qui prennent le jour, quatre de plein or, quatre d'ambre, quatre dans l'ombre ou ne passe qu'un reflet. Toutes ont une arete claire en haut. P : du plus sombre au plus clair."""
    P = np.array(P, float); q = lambda t: np.stack([np.interp(t, np.linspace(0, 1, len(P)), P[:, k]) for k in range(3)], -1)
    def f(r):
        o = np.zeros((64, 64, 4)); o[..., 3] = 255; y, x = np.mgrid[0:16, 0:16]/15.
        for l in range(4):
            for c in range(4):
                b = .6*dou(r, 8)[:16, :16]+.4*dou(r, 4)[:16, :16]-.5; pente = r.uniform(-.5, .5); v = np.clip(y+pente*(x-.5), 0, 1); raie = np.exp(-((x*.8+y*.6-r.uniform(.4, .9))/.11)**2)   # un reflet en travers
                t = (.93-.16*v+.10*b, .70-.17*v+.26*b+.20*raie, .50-.20*v+.34*b+.16*raie, .07+.34*v**2+.30*np.clip(b, 0, 1)+.22*raie*(v > .4))[l]
                h = (1., .96, .86, .60)[l]; t = np.where(y < .07, np.maximum(t, h), np.where(y < .14, np.maximum(t, h-.10), t)); t = np.where((x < .07) | (x > .93), t+.10, t); t = np.where(y > .93, t*.72, t)
                o[l*16:l*16+16, c*16:c*16+16, :3] = q(np.clip(t+.035*(r.random((16, 16))-.5), 0, 1))
        return np.clip(o, 0, 255)
    return f
# les couleurs de l'or, prises sur la photo du joueur : du presque noir au champagne
OR_POLI = ((16, 10, 2), (46, 32, 6), (89, 56, 8), (126, 85, 15), (156, 111, 23), (207, 142, 14), (243, 177, 53), (232, 186, 92), (246, 216, 155), (255, 244, 212)); AR_POLI = ((14, 15, 19), (38, 41, 49), (66, 70, 82), (96, 102, 116), (126, 132, 146), (152, 158, 172), (178, 184, 196), (204, 209, 218), (226, 230, 236), (248, 250, 255))
add("or_poli", "texture", poli(OR_POLI), "", ""); add("argent_poli", "texture", poli(AR_POLI), "", "")
def dessus_(P):
    """Le dessus d'un lingot : martele, une arete claire tout autour, un poincon ovale et deux lignes gravees."""
    def f(r):
        y, x = np.mgrid[0:32, 0:32]; u, v = (x-15.5)/15.5, (y-15.5)/15.5; t = .74+.18*(-u*.5-v*.6)*.6+.30*(.6*dou(r, 8)+.4*dou(r, 4)-.5); e = np.minimum(np.minimum(x, 31-x), np.minimum(y, 31-y)); t = np.where(e < 2, .97, np.where(e < 3, .84, t))
        g = np.abs(np.hypot(u/.42, v/.30)-1) < .17; g |= (np.abs(u) < .05) & (np.abs(v) < .2); g |= ((np.abs(v-.62) < .06) | (np.abs(v+.62) < .06)) & (np.abs(u) < .55) & (x % 4 != 3)
        t = np.where(g, .40, t); t = np.where(np.roll(g, 1, 0) & ~g, .97, t); P_ = np.array(P, float); o = np.zeros((32, 32, 4)); o[..., 3] = 255; o[..., :3] = np.stack([np.interp(np.clip(t, 0, 1), np.linspace(0, 1, len(P_)), P_[:, k]) for k in range(3)], -1); return np.clip(o, 0, 255)
    return f
add("lingot_or", "texture", dessus_(OR_POLI), "", ""); add("lingot_acier", "texture", dessus_(AR_POLI), "", "")
for n, a in (("charbon_brut", ((46, 45, 52), (24, 24, 29), (104, 106, 120), .16, .04)), ("caillou_gris", ((118, 116, 124), (78, 76, 86), (150, 148, 152), .14)), ("gangue_or", ((126, 110, 86), (106, 84, 58), (168, 148, 112), .14, .10))): add(n, "texture", brut_(*a), "", "")
# les petits ornements d'or de l'ile prennent les memes teintes
C["or_vif"]["tex"] = brut_((226, 170, 62), (176, 120, 20), (248, 206, 124), .05, .07); C["or_sombre"]["tex"] = brut_((172, 120, 28), (104, 68, 12), (206, 152, 56), .06, .05)
MAT.update(Ob="@or_poli", Oa="@or_poli", Ab="@argent_poli", Cb="@charbon_brut", Rb="@caillou_gris", Lo="@or_poli", La="@argent_poli", Do="@lingot_or", Da="@lingot_acier")
BOITES = {}
def cailloux_(nom, mats, y0=-9, haut=99., gros=1.3, pile=False):
    """mats : ce que devient chaque matiere. Les paves plus hauts que « haut », ou plus bas que y0, restent des paves. pile : une colonne devient deux cailloux l'un sur l'autre."""
    r = rng("cx"+nom); reste, L = [], []; BOITES[nom] = [[float(x) for x in p.split()[1:7]] for p in C[nom]["el"].split(";")]
    for p in C[nom]["el"].split(";"):
        m, *v = p.split(); v = [float(x) for x in v[:6]]
        if m not in mats or v[1] < y0 or v[4]-v[1] > haut: reste.append(p); continue
        cx, cz, rx, rz, h = (v[0]+v[3])/2, (v[2]+v[5])/2, (v[3]-v[0])/2*gros, (v[5]-v[2])/2*gros, v[4]-v[1]; rx *= r.uniform(.85, 1.18); rz *= r.uniform(.85, 1.18)
        if pile and h > 2.1*rx: k = min(h, rx*1.9); L.append([mats[m], cx, v[4]-k, cz, rx, k, rz]); L.append([mats[m], cx+r.uniform(-.5, .5), v[1], cz+r.uniform(-.5, .5), rx*1.1, h-k*.45, rz*1.1])
        else: L.append([mats[m], cx, v[1]-.2, cz, rx, h*1.06+.2, rz])
    C[nom]["el"] = ";".join(reste); C[nom]["cailloux"] = [[q[0]]+[round(float(x), 2) for x in q[1:]] for q in L]
# le wagonnet etait ferme par un couvercle : il ne lui reste qu'un rebord, et l'or deborde
C["wagonnet_or"]["el"] = ";".join("ps -.4 11.6 -1.4 16.4 13.4 .8;ps -.4 11.6 15.2 16.4 13.4 17.4;ps -.4 11.6 .8 1.6 13.4 15.2;ps 14.4 11.6 .8 16.4 13.4 15.2" if p.startswith("ps -.4 11.6 -1.4 16.4 13.4 17.4") else " ".join([p.split()[0], *(str(round(float(v)+(1.5 if i in (1, 4) else 0), 2)) for i, v in enumerate(p.split()[1:7]))]) if p.split()[0] in ("OR", "rr") else p for p in C["wagonnet_or"]["el"].split(";"))
OR_BRUT = {"OV": "Ob", "OS": "Oa", "OR": "Ob", "rr": "Rb"}; NOIR_BRUT = {"ch": "Cb", "NO": "Cb"}
for n in ("tas_or", "tas_or_petit"): cailloux_(n, OR_BRUT, pile=True)
cailloux_("caisse_or", OR_BRUT, 11, pile=True); cailloux_("etagere_minerai", OR_BRUT, gros=1.12); cailloux_("wagonnet_or", OR_BRUT, 9, gros=1.36); cailloux_("seau_minerai", OR_BRUT, 3.5, gros=1.2); cailloux_("wagonnet_renverse", OR_BRUT, gros=1.2); cailloux_("marteau_mineur", OR_BRUT, gros=1.25)
cailloux_("tonneau_argent", {"AG": "Ab", "AC": "Rb"}, 11, pile=True); cailloux_("wagonnet_pierre", {"rr": "Rb", "fm": "Rb"}, gros=1.16)
for n, y in (("tas_charbon", -1), ("caisse_charbon", 10), ("bac_charbon", 5)): cailloux_(n, NOIR_BRUT, y, pile=n == "tas_charbon", gros=1.34)
# les lingots : un tronc de pyramide aux aretes vives
for n, mm in (("lingots", {"AC": "La", "OR": "Lo"}), ("caisse_lingots", {"OV": "Lo"}), ("table_moules", {"OV": "Lo"})): cailloux_(n, mm, 0 if n == "lingots" else 10.9, 3.7, 1.); C[n]["cailloux"] = [[q[0], q[1], q[2]+.2, q[3], *taille] for q, taille in ((q, next(((v[3]-v[0])/2, v[4]-v[1], (v[5]-v[2])/2) for v in BOITES[n] if abs((v[0]+v[3])/2-q[1]) < .01 and abs((v[2]+v[5])/2-q[3]) < .01 and abs(v[1]-.2-q[2]) < .01)) for q in C[n]["cailloux"])]
# ce qu'on voit du bloc dans la main, et ses eclats quand on le casse : des taches rondes, plus de carres
def roche_pepites(v):
    def f(r):
        o = ROCHE_[64:96, 32:64].copy(); t = r.uniform(0, 3.14)
        for _ in range((7, 10, 8, 14)[v-1]):
            d = r.normal(0, 7); x, y, a = 16+np.cos(t)*d+r.normal(0, 2.4), 16+np.sin(t)*d+r.normal(0, 2.4), r.uniform(1.1, 2.9); m = np.hypot((X2-x)/a, (Y2-y)/(a*r.uniform(.7, 1)))+.25*r.random((32, 32)) < 1; c = np.array((243, 186, 72) if r.random() < .6 else (207, 142, 24)); o[m, :3] = c*(1.25-.17*(Y2-y+a))[m][:, None].clip(.35, 1.3)
        return np.clip(o, 0, 255)
    return f
for v in range(1, 5): C[f"roc_or_{v}"]["tex"] = roche_pepites(v)
