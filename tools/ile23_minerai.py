"""Le minerai : plus un seul cube. Les pepites, les roches, l'argent et le charbon sont des cailloux a facettes (client/Vegetation.java, « cailloux »), et l'or court dans la roche en filons. Charge a la fin de ile23_vie.py.
Ici on trie les paves des tas, des caisses et des wagonnets : le bois et le fer restent des paves, le reste devient des cailloux."""
def brut_(c, sombre, clair, pique=.10, eclat=.06):
    def f(r):
        k = .84+.16*dou(r, 8)+.12*dou(r, 4)+.06*r.random((32, 32)); o = im2(c, k); q = r.random((32, 32))*.6+dou(r, 4)*.4; m = q < np.quantile(q, pique); o[m, :3] = np.array(sombre)*(.8+.4*r.random((32, 32)))[m][:, None]; m = q > np.quantile(q, 1-eclat); o[m, :3] = clair; return np.clip(o, 0, 255)
    return f
for n, a in (("or_brut", ((238, 178, 54), (168, 108, 34), (255, 232, 140))), ("or_ambre", ((212, 142, 38), (136, 84, 28), (250, 204, 96))), ("argent_brut", ((178, 184, 196), (104, 110, 126), (238, 242, 248))), ("charbon_brut", ((46, 45, 52), (24, 24, 29), (104, 106, 120), .16, .04)), ("caillou_gris", ((118, 116, 124), (78, 76, 86), (150, 148, 152), .14)), ("gangue_or", ((126, 110, 86), (106, 84, 58), (168, 148, 112), .14, .10))): add(n, "texture", brut_(*a), "", "")
MAT.update(Ob="@or_brut", Oa="@or_ambre", Ab="@argent_brut", Cb="@charbon_brut", Rb="@caillou_gris")
def cailloux_(nom, mats, y0=-9, haut=99., gros=1.3, pile=False):
    """mats : ce que devient chaque matiere. Les paves plus hauts que « haut », ou plus bas que y0, restent des paves. pile : une colonne devient deux cailloux l'un sur l'autre."""
    r = rng("cx"+nom); reste, L = [], []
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
# ce qu'on voit du bloc dans la main, et ses eclats quand on le casse : des taches rondes, plus de carres
def roche_pepites(v):
    def f(r):
        o = ROCHE_[64:96, 32:64].copy(); t = r.uniform(0, 3.14)
        for _ in range((7, 10, 8, 14)[v-1]):
            d = r.normal(0, 7); x, y, a = 16+np.cos(t)*d+r.normal(0, 2.4), 16+np.sin(t)*d+r.normal(0, 2.4), r.uniform(1.1, 2.9); m = np.hypot((X2-x)/a, (Y2-y)/(a*r.uniform(.7, 1)))+.25*r.random((32, 32)) < 1; c = np.array((238, 178, 54) if r.random() < .6 else (212, 142, 38)); o[m, :3] = c*(1.12-.07*(Y2-y+a))[m][:, None].clip(.6, 1.2)
        return np.clip(o, 0, 255)
    return f
for v in range(1, 5): C[f"roc_or_{v}"]["tex"] = roche_pepites(v)
