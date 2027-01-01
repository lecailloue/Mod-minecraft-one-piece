"""Les blocs des quatre grands repaires de l'ile d'automne : la prison, le chateau en ruine, la mine d'or, l'arbre colossal. Charge a la fin de ile23_objets.py.
Rien que des paves, comme tout le reste : l'ecorce en relief, le minerai qui sort de la roche, les rails, les grilles, les bannieres dechirees..."""
ALLF = ("north", "south", "east", "west", "up", "down")
def brut(n, els, tx, fr, en, sound="stone", bx=None, tool="pickaxe", hard=1.5, lum=0, solide=True, ao=True, png=None, rendu="minecraft:cutout"): add(n, "verriere" if solide else "draperie", None, fr, en, sound, hard, light=lum, tool=tool, png=png or {}, tx={**tx, "particle": next(iter(tx.values()))}, els=els, rendu=rendu, ao=ao, **({"bx": bx} if bx else {}))
def tourner(spec, axe, a, o=(8, 8, 8)):
    """Des paves penches : la rotation est ajoutee apres coup dans main() (cle « penche » du bloc)."""
    return [(q, axe, a, o) for q in spec.split(";")]
# ------------------------------------------------------------------ les matieres
for n, c, k in (("pierre_noire", (78, 76, 88), .16), ("corde_claire", (226, 208, 172), .16), ("argent_mat", (196, 200, 210), .14), ("or_vif", (255, 206, 62), .16), ("or_sombre", (214, 146, 30), .18)): add(n, "texture", (lambda c, k: lambda r: im2(c, 1-k/2+k*(dou(r, 4)*.6+r.random((32, 32))*.4)))(c, k), "", "")
MAT.update(PN="@pierre_noire", CC="@corde_claire", AG="@argent_mat", OV="@or_vif", OS="@or_sombre", pf="@pierre_fort", fm="@pierre_fort_moussue")
# ------------------------------------------------------------------ l'ecorce du colosse : une grande image continue, des plis en relief dans le sens du bois (client/Vegetation.java, « feuillage » avec un axe)
def ecorce(L=256):
    def f(r):
        x = np.arange(L); p = np.zeros((L, L)); y = np.arange(L)[:, None]; w = np.zeros((L, L))
        for k, a in ((2, 5.), (3, 3.), (5, 1.6)): w += a*np.sin(2*np.pi*(k*y/L)+r.random()*6.28)*np.cos(2*np.pi*(int(r.integers(1, 3))*x/L)+r.random()*6.28)
        c = np.sort(r.choice(np.arange(0, L, 5), 26, replace=False)); u = (x[None, :]+w) % L; d = np.min(np.abs((u[..., None]-c+L/2) % L-L/2), -1); cote = np.argmin(np.abs((u[..., None]-c+L/2) % L-L/2), -1); s_ = np.take_along_axis(((u[..., None]-c+L/2) % L-L/2), cote[..., None], -1)[..., 0]
        k = .60+.44*np.clip(d/5., 0, 1)+.10*(s_ < 0); lon = np.repeat(r.random((L//8, L//2)), 8, 0).repeat(2, 1); k = k*(.90+.22*lon)+.05*(r.random((L, L))-.5); k = np.where(d < 1.1, .36, k)
        for _ in range(90):   # des fentes en travers, des ecailles
            a, b, q = int(r.integers(L)), int(r.integers(L)), int(r.integers(4, 11)); X_ = [(a+j) % L for j in range(q)]; k[b, X_] *= .62; k[(b+1) % L, X_] *= 1.16
        k = np.kron(k[::2, ::2], np.ones((2, 2))) if L >= 256 else k; o = im2((112, 74, 50), np.clip(k, .30, 1.35), L); m = (dou(r, 32, L)*.6+dou(r, 8, L)*.4) > .74; o[m, :3] = o[m, :3]*.62+np.array((104, 104, 44))*.42; return np.clip(o, 0, 255)
    return f
EC_ = ecorce()(rng("ecorce_colosse")); ECH_ = np.rot90(EC_).copy()
add("ecorce_colosse_grand", "texture", lambda r: EC_, "", ""); add("ecorce_colosse_couche_grand", "texture", lambda r: ECH_, "", "")
for suf, ax, im, fr, en in (("", "y", EC_, "Écorce colossale", "Colossal Bark"), ("_x", "x", ECH_, "Écorce colossale couchée (est-ouest)", "Lying Colossal Bark (East-West)"), ("_z", "z", EC_, "Écorce colossale couchée (nord-sud)", "Lying Colossal Bark (North-South)")): add("ecorce_colosse"+suf, "plein", (lambda im: lambda r: im[:32, :32])(im), fr, en, "wood", 2., tool="axe"); C["ecorce_colosse"+suf]["ecorce"] = ax
# ------------------------------------------------------------------ le minerai d'or : des pepites qui sortent de la roche
def eclats(r, n, f, serre=3.4):
    """Des cubes d'or colles sur une face, groupes autour d'un ou deux coeurs."""
    L = []; co = [(r.uniform(4.5, 11.5), r.uniform(4.5, 11.5)) for _ in range(1 if n < 7 else 2)]
    for i in range(n):
        a, b = co[i % len(co)]; u, v = np.clip(a+r.normal(0, serre), 1.5, 14.5), np.clip(b+r.normal(0, serre), 1.5, 14.5); t, e = r.uniform(1., 2.1), r.uniform(.5, 1.7); m = "OV" if r.random() < .6 else "OS"; u0, u1, v0, v1 = u-t, u+t, v-t*r.uniform(.7, 1), v+t; q = {"up": (u0, 15.6, v0, u1, 16+e, v1), "down": (u0, -e, v0, u1, .4, v1), "north": (u0, v0, -e, u1, v1, .4), "south": (u0, v0, 15.6, u1, v1, 16+e), "west": (-e, v0, u0, .4, v1, u1), "east": (15.6, v0, u0, 16+e, v1, u1)}[f]; L.append((m, [round(float(z), 1) for z in q], f))
    return L
OPPF = {"up": "down", "down": "up", "north": "south", "south": "north", "east": "west", "west": "east"}
def paves_or(L): return [{"from": q[:3], "to": q[3:], "neoforge_data": {"block_light": 11, "sky_light": 0}, "faces": {g: {"texture": "#"+m, "uv": [2, 2, 6, 6], "cullface": f} for g in ALLF if g != OPPF[f]}} for m, q, f in L]
for v in range(1, 5): add(f"roc_or_{v}", "plein", (lambda v: lambda r: (lambda o: [o.__setitem__((slice(y, y+w), slice(x, x+w)), (*((255, 206, 62) if r.random() < .6 else (214, 146, 30)), 255)) for x, y, w in ((int(np.clip(16+r.normal(0, 6), 1, 27)), int(np.clip(16+r.normal(0, 6), 1, 27)), int(r.integers(2, 5))) for _ in range((7, 12, 9, 16)[v-1]))] and o)(ROCHE_[64:96, 32:64].copy()))(v), f"Roche aux pépites d'or ({v})", f"Gold Nugget Rock ({v})", hard=3., light=4); C[f"roc_or_{v}"]["roche"] = (5, 9, 6, 13)[v-1]   # les pepites sont posees par le modele, au hasard de la place
def tas_or(r, n, r0, h, y=0): return ";".join(f"{'OV' if r.random() < .55 else 'OS' if r.random() < .6 else 'rr'} {round(x-t, 1)} {y} {round(z-t, 1)} {round(x+t, 1)} {round(y+max(1.4, h*(1-d/r0*.85)*r.uniform(.8, 1.1)), 1)} {round(z+t, 1)}" for d, a, t in ((r0*r.random()**.6, r.random()*6.28, r.uniform(1.2, 2.3)) for _ in range(n)) for x, z in ((8+np.cos(a)*d, 8+np.sin(a)*d),))
meuble("tas_or", tas_or(rng("tas_or"), 22, 6.4, 7), "Tas de minerai d'or", "Gold Ore Heap", "stone", bx=[[2, 0, 2, 14, 5, 14]], tool="pickaxe", lum=4); meuble("tas_or_petit", tas_or(rng("tas_or2"), 10, 5, 3.4), "Pépites éparses", "Scattered Nuggets", "stone", True, bx=[[3, 0, 3, 13, 3, 13]], tool="pickaxe", lum=3)
meuble("caisse_or", "ps 0 0 0 16 12 16;pm 1 1 -.4 15 11 .2;pm 1 1 15.8 15 11 16.4;pm -.4 1 1 .2 11 15;pm 15.8 1 1 16.4 11 15;"+tas_or(rng("caisse_or"), 18, 6, 6, 11.4), "Caisse d'or", "Crate of Gold", bx=[[0, 0, 0, 16, 13, 16]], lum=4); meuble("caisse_lingots", "ps 0 0 0 16 11 16;pm -.4 2 -.4 16.4 4 16.4;pm -.4 7 -.4 16.4 9 16.4;"+";".join(f"OV {x} {y} {z} {x+6.4} {y+2.6} {z+3.4}" for y, L in ((11, ((1, 1.4), (8.6, 1.4), (1, 6), (8.6, 6), (1, 10.8), (8.6, 10.8))), (13.6, ((4.6, 3.6), (4.6, 8.4)))) for x, z in L), "Lingots sur leur caisse", "Ingots on a Crate", bx=[[0, 0, 0, 16, 14, 16]], lum=3)
meuble("tonneau_argent", "ps 2 0 2 14 12 14;ps 1 2 3 15 10 13;ps 3 2 1 13 10 15;NO .8 2.4 2.8 15.2 4 13.2;NO 2.8 2.4 .8 13.2 4 15.2;NO .8 8 2.8 15.2 9.6 13.2;NO 2.8 8 .8 13.2 9.6 15.2;"+tas_or(rng("argent"), 16, 4.4, 4, 11.6).replace("OV", "AG").replace("OS", "AG").replace("rr", "AC"), "Tonneau d'argent", "Barrel of Silver", bx=[[1, 0, 1, 15, 14, 15]])
def etagere_or(r): return "ps 0 0 6 16 1.6 16;ps 0 8 6 16 9.6 16;ps 0 0 15 16 16 16;ps 0 0 6 1.4 16 16;ps 14.6 0 6 16 16 16;"+";".join(f"rr {x} {y} 8 {x+5.4} {y+5} 14;{'OV' if (i % 2) else 'OS'} {x+.8} {y+1} 7.4 {x+2.6} {y+2.8} 8.4;OV {x+3} {y+2.6} 7.4 {x+4.8} {y+4.4} 8.4;OV {x+1.4} {y+4.4} 9 {x+3.6} {y+5.8} 11.6" for i, (x, y) in enumerate(((2, 1.6), (8.6, 1.6), (2, 9.6), (8.6, 9.6))))
meuble("etagere_minerai", etagere_or(rng("em")), "Étagère à minerai", "Ore Shelf", bx=[[0, 0, 6, 16, 16, 16]], lum=2); meuble("marteau_mineur", "pm 2 0 7 13 1.8 9;AC 11 0 4.4 15 3 11.6;OV 3 0 11 5 1.4 13;rr 5.6 0 3 8 1.8 5", "Marteau de mineur", "Miner's Hammer", bx=[[2, 0, 4, 15, 3, 12]])
# ------------------------------------------------------------------ la charpente : poutres ferrees, contrefiches, planches penchees, garde-corps
for q, m, fr, en in (("sombre", "po", "sombre", "Dark"), ("miel", "pm", "miel", "Honey")):
    meuble("poutre_ferree_"+q, f"{m} 0 0 0 16 16 16;AC -.6 3.6 -.6 16.6 12.4 16.6;"+";".join(f"AG {x} {y} -1 {x+1.6} {y+1.6} -.4;AG {x} {y} 16.4 {x+1.6} {y+1.6} 17;AG -1 {y} {x} -.4 {y+1.6} {x+1.6};AG 16.4 {y} {x} 17 {y+1.6} {x+1.6}" for x in (1.6, 12.8) for y in (4.6, 9.8)), f"Poutre {fr} ferrée", f"Iron-bound {en} Beam", bx=[[0, 0, 0, 16, 16, 16]])
    meuble("contrefiche_"+q, f"{m} 4.6 4.4 -3.4 11.4 11.6 19.4", f"Contrefiche {fr}", f"{en} Brace", mur=True, bx=[[4, 0, 0, 12, 16, 16]]); C["contrefiche_"+q]["penche"] = [("x", 45, (8, 8, 8))]
    meuble("garde_corps_"+q, f"{m} 0 4 6.4 16 7.4 9.6;{m} 0 11.6 5.8 16 15.4 10.2;{m} 6.6 0 6.6 9.4 11.6 9.4", f"Garde-corps {fr}", f"{en} Railing", bx=[[0, 0, 6, 16, 22, 10]]); meuble("garde_poteau_"+q, f"{m} 4 0 4 12 17 12;{m} 3 17 3 13 20 13;AC 3.4 9 3.4 12.6 11 12.6", f"Poteau de garde-corps {fr}", f"{en} Railing Post", bx=[[4, 0, 4, 12, 22, 12]])
meuble("planche_penchee", "pl 0 6.4 -3.4 5.2 9.6 19.4;pl 5.4 6.8 -3 10.6 9.8 18.6;pl 10.8 6.4 -3.4 16 9.6 19.4;ps 0 4.8 2 16 6.6 4.6;ps 0 4.8 12 16 6.6 14.6", "Planches effondrées", "Collapsed Planks", mur=True, bx=[[0, 0, 0, 16, 16, 16]]); C["planche_penchee"]["penche"] = [("x", 45, (8, 8, 8))]*5
meuble("planche_cassee", "pl 0 0 0 5 2.6 13;pl 5.4 0 3 10.4 2.6 16;pl 11 0 -2 16 2.6 9;ps 0 -1 5 16 .4 7.4", "Planches cassées", "Broken Planks", mur=True, bx=[[0, 0, 0, 16, 3, 16]])
def drap_rail(cs, L): return ";".join(f"{c} {x} {16.2-h} 14.2 {x+w} 16.6 15.6;{c} {x} 15.4 14.2 {x+w} 17 27.6;{c} {x} {16.2-h*.7} 26.4 {x+w} 16.6 27.8" for c, x, w, h in ((c, x, w, h) for c, (x, w, h) in zip(cs, L)))
meuble("drap_rambarde", drap_rail(("ru", "ru", "ec", "ec", "ru"), ((0, 2.4, 11), (2.4, 2.8, 13.4), (5.2, 3, 15), (8.2, 2.8, 12.6), (11, 3.4, 14))), "Étoffe sur la rambarde", "Cloth over Railing", "wool", True, bx=[[0, 2, 13, 16, 16, 16]], tool="hoe", hard=.3)
# ------------------------------------------------------------------ la prison : grilles, anneaux, cordages
def fer_use(part):
    """Un vieux fer gris, use, que la rouille mange par plaques ; part : ce qu'elle a deja pris."""
    def f(r):
        g, m, fin = dou(r, 8), dou(r, 4), r.random((32, 32)); o = im2((118, 116, 119), .86+.16*g+.10*m+.08*fin); q = g*.45+m*.35+fin*.20
        for seuil, c in ((part, (126, 104, 90)), (part*.66, (132, 88, 62)), (part*.28, (100, 68, 52))): k = q > np.quantile(q, 1-seuil); o[k, :3] = (np.array(c)*(.86+.28*fin)[..., None])[k]
        return np.clip(o, 0, 255)
    return f
add("fer_use", "texture", fer_use(.20), "", ""); add("fer_rouille", "texture", fer_use(.40), "", ""); MAT.update(FR="@fer_use", FQ="@fer_rouille")
def barreaux(ext=""): return ";".join(f"FR {x} 0 7 {x+1.8} 16 9" for x in (1, 5.2, 9.4, 13.6))+";FQ 0 2.6 6.4 16 4.8 9.6;FQ 0 11.6 6.4 16 13.8 9.6;"+";".join(f"FR {x+.2} {y} {z} {x+1.6} {y+1.4} {z+.7}" for x in (1, 9.4) for y in (3, 12) for z in (5.8, 9.5))+ext
meuble("grille_prison", barreaux(), "Grille de cachot", "Dungeon Bars", "stone", bx=[[0, 0, 6.4, 16, 16, 9.6]], tool="pickaxe", hard=3); meuble("grille_serrure", barreaux(";FR 8.6 4 5.6 16 13 10.4;FQ 10.4 6 5 13.4 10.6 5.8;OS 11.2 7 4.6 12.6 9.4 5.2;FR 10.4 6 10.2 13.4 10.6 11"), "Grille à serrure", "Locked Dungeon Bars", "stone", bx=[[0, 0, 6.4, 16, 16, 9.6]], tool="pickaxe", hard=3)
meuble("chaine_anneau", "FR 6.6 12 5.4 9.4 16.4 10.6;FR 5.4 9 6.6 10.6 13 9.4;FR 3 8 7 13 10 9;FQ 3 1 7 13 3 9;FR 2 2 7 4.4 9 9;FR 11.6 2 7 14 9 9", "Anneau de chaîne", "Chain Ring", "stone", True, bx=[[3, 0, 6, 13, 16, 10]], tool="pickaxe"); meuble("fers_mur", "FR 3 12 14 13 15 16;FR 3.4 8 14.4 5.4 12.6 15.4;FR 10.6 8 14.4 12.6 12.6 15.4;FR 2.4 3.4 13.6 6.4 5 15.6;FR 2.4 6.6 13.6 6.4 8.2 15.6;FR 2.4 3.4 13.6 3.6 8.2 15.6;FR 5.2 3.4 13.6 6.4 8.2 15.6;FR 9.6 3.4 13.6 13.6 5 15.6;FR 9.6 6.6 13.6 13.6 8.2 15.6;FR 9.6 3.4 13.6 10.8 8.2 15.6;FR 12.4 3.4 13.6 13.6 8.2 15.6", "Fers au mur", "Wall Shackles", "stone", True, tool="pickaxe")
C["grille_prison"]["usure"] = C["grille_serrure"]["usure"] = True   # la rouille n'est jamais deux fois au meme endroit
def festons():
    M_ = np.zeros((16, 26), bool)
    for f_, (x0, x1) in ((13, (1, 24)), (9.5, (2, 23)), (6, (3, 22))):
        for x in np.arange(x0, x1+.01, .25): y = f_*(1-((x-(x0+x1)/2)/((x1-x0)/2))**2)+.5; M_[int(min(15, y)), int(x)] = True; M_[int(min(15, y+.8)), int(x)] = True
    return M_
meuble("guirlande_corde", grille(festons(), 13, 15.6, "CC", 1.6, -12.8, -9)+";ps -14 14 13 -10 18 16;ps 26 14 13 30 18 16", "Cordages en festons", "Draped Ropes", "wool", True, bx=[[0, 0, 12, 16, 16, 16]], tool="hoe", hard=.3)
meuble("banc_etoffe", "ps 0 0 1 16 9 15;pm -.4 1 .6 16.4 3 15.4;pm -.4 9 .6 16.4 11 15.4;ec 2 10.6 0 8 11.8 16;ec 2 1.4 0 8 11.4 .8;ru 8 10.6 -.2 14.6 12 16.2;ru 8 0 -.4 14.6 11.6 .8", "Coffre à l'étoffe", "Draped Chest", bx=[[0, 0, 0, 16, 11, 16]]); meuble("paillasse", "ps 0 0 0 16 5 16;ru 1 5 1 15 8 16;ec 5 5 1 10 8.4 16;OL 2 8 1 14 10 5", "Paillasse", "Prison Bunk", "wool", bx=[[0, 0, 0, 16, 8, 16]]); meuble("paillasse_pied", "ps 0 0 0 16 5 16;ru 1 5 0 15 8 14;ec 5 5 0 10 8.4 14", "Paillasse (pied)", "Prison Bunk (Foot)", "wool", bx=[[0, 0, 0, 16, 8, 16]])
# ------------------------------------------------------------------ les vasques de pierre, eteintes : on peut les allumer
def coupe(y, k=1.): c = lambda r, a, b, m="PN": f"{m} {8-r*k} {y+a} {8-r*k} {8+r*k} {y+b} {8+r*k}"; R = 14*k; return ";".join([c(5, 0, 2), c(9, 2, 5), c(12, 5, 7.4)]+[f"PN {8-R} {y+7.4} {8-R} {8+R} {y+11} {8-R+3}", f"PN {8-R} {y+7.4} {8+R-3} {8+R} {y+11} {8+R}", f"PN {8-R} {y+7.4} {8-R+3} {8-R+3} {y+11} {8+R-3}", f"PN {8+R-3} {y+7.4} {8-R+3} {8+R} {y+11} {8+R-3}", f"ch {8-R+3} {y+7} {8-R+3} {8+R-3} {y+8.6} {8+R-3}"])
feu("vasque_fort", coupe(0), "Grande vasque de pierre", "Great Stone Fire Bowl", 15, bx=[[0, 0, 0, 16, 10, 16]]); FLAMMES["vasque_fort"] = [(8, 8, 8, 2.2, 1.5)]
feu("vasque_fort_mur", coupe(5, .78)+";po 5.4 1 -2 10.6 5.4 16;po 6 -7 12.6 10 1 16;po 6.2 -4 8 9.8 1 13", "Vasque sur console", "Bracketed Fire Bowl", 14, bx=[[1, 4, 1, 15, 14, 16]], mur=True); FLAMMES["vasque_fort_mur"] = [(8, 13, 8, 1.6, 1.2)]
def socle(h0, h1): return f"pf 2 {h0} 2 14 {h1} 14;"+";".join(f"pf {x} {h0} {z} {x+w} {h1} {z+d}" for x, z, w, d in ((4, 1, 8, 1.2), (4, 13.8, 8, 1.2), (1, 4, 1.2, 8), (13.8, 4, 1.2, 8)))
meuble("socle_fort", "pf -1 0 -1 17 5 17;pf 0 5 0 16 7 16;"+socle(7, 16), "Socle de pierre (pied)", "Stone Pedestal (Base)", "stone", bx=[[0, 0, 0, 16, 16, 16]], tool="pickaxe"); meuble("socle_fort_haut", socle(0, 10)+";pf 0 10 0 16 12 16;pf -1.6 12 -1.6 17.6 16 17.6", "Socle de pierre (tête)", "Stone Pedestal (Top)", "stone", bx=[[0, 0, 0, 16, 16, 16]], tool="pickaxe")
# ------------------------------------------------------------------ les ruines : gravats, pierres tombees, fissures, toiles
def gravats(r, n, m=("pf", "fm", "rr")): return ";".join(f"{m[int(r.integers(len(m)))]} {round(x, 1)} 0 {round(z, 1)} {round(x+w, 1)} {round(h, 1)} {round(z+d, 1)}" for x, z, w, d, h in ((r.uniform(0, 11), r.uniform(0, 11), r.uniform(2.4, 5.4), r.uniform(2.4, 5.4), r.uniform(1.6, 5.4)) for _ in range(n)))
for v in (1, 2, 3): meuble(f"gravats_{v}", gravats(rng(f"grav{v}"), 5+2*v), f"Gravats ({v})", f"Rubble ({v})", "stone", bx=[[1, 0, 1, 15, 4, 15]], tool="pickaxe", hard=.6)
for v, (q, ax, an) in enumerate((("pf 1 -1 1 15 12 15", "z", 22.5), ("fm 0 -2 2 16 9 14", "x", -22.5), ("pf 2 -1 0 14 11 16", "y", 22.5)), 1): meuble(f"pierre_tombee_{v}", q, f"Pierre tombée ({v})", f"Fallen Stone ({v})", "stone", bx=[[1, 0, 1, 15, 11, 15]], tool="pickaxe"); C[f"pierre_tombee_{v}"]["penche"] = [(ax, an, (8, 4, 8))]
def peint(name, W, HH, o, fr, en, sound="wool", tool="hoe"):
    for i in range(W):
        for j in range(HH): add(f"{name}_{i}{j}", "panneau", (lambda q: lambda r_: q)(o[j*32:j*32+32, i*32:i*32+32].copy()), f"{fr} ({i+1}, {j+1})", f"{en} ({i+1}, {j+1})", sound, .3, tool=tool)
def trait_(o, x0, y0, x1, y1, c, e=1):
    n = int(max(abs(x1-x0), abs(y1-y0))*2)+1
    for t in np.linspace(0, 1, n):
        x, y = int(round(x0+(x1-x0)*t)), int(round(y0+(y1-y0)*t)); s = o[max(0, y):y+e, max(0, x):x+e]; s[..., :3] = c; s[..., 3] = 255
def fissure(r, W=1, HH=2):
    o = np.zeros((HH*32, W*32, 4)); x, y = W*16+r.uniform(-4, 4), 1.; c = np.array((34, 32, 40))
    while y < HH*32-3:
        nx, ny = x+r.uniform(-6, 6), y+r.uniform(3, 7); nx = np.clip(nx, 5, W*32-6); trait_(o, x, y, nx, ny, c, 3 if HH*8 < y < HH*24 else 2)
        if r.random() < .4: trait_(o, nx, ny, nx+r.choice((-1, 1))*r.uniform(5, 11), ny+r.uniform(1, 6), c, 1)
        x, y = nx, ny
    m = o[..., 3] > 0; e = np.roll(m, 1, 0) & ~m; o[e, :3] = (196, 192, 204); o[e, 3] = 255; return o
peint("fissure_a", 1, 2, fissure(rng("fis1")), "Fissure", "Crack", "stone", "pickaxe"); peint("fissure_b", 1, 2, fissure(rng("fis2")), "Longue fissure", "Long Crack", "stone", "pickaxe"); peint("fissure_c", 2, 2, fissure(rng("fis3"), 2, 2), "Grande fissure", "Great Crack", "stone", "pickaxe")
def toile_(r, n=2):
    L = n*32; o = np.zeros((L, L, 4)); c = np.array((232, 230, 226)); cx, cy = L*.5+r.uniform(-3, 3), L*.46; A = np.sort((np.arange(10)+r.uniform(-.22, .22, 10))/10*6.28); R_ = [min((L/2-2)/max(abs(np.cos(a)), .01), (L/2-2)/max(abs(np.sin(a)), .01), L*.62)*r.uniform(.86, 1) for a in A]; P_ = lambda i, t: (cx+np.cos(A[i])*R_[i]*t, cy+np.sin(A[i])*R_[i]*t)
    for i in range(10): trait_(o, cx, cy, *P_(i, 1.), c, 2 if i % 3 == 0 else 1)
    for t in (.18, .34, .50, .66, .82):
        for i in range(10):
            if r.random() < .10: continue
            (a, b), (d, e) = P_(i, t), P_((i+1) % 10, t); mx, my = (a+d)/2+(cx-(a+d)/2)*.12, (b+e)/2+(cy-(b+e)/2)*.12; trait_(o, a, b, mx, my, c*.95); trait_(o, mx, my, d, e, c*.95)
    o[..., 3] *= .92; o[o[..., 3] > 0, 3] = 255; return o
peint("toile_vieille", 2, 2, toile_(rng("toile1")), "Grande toile d'araignée", "Great Cobweb"); peint("toile_vieille_b", 2, 2, toile_(rng("toile2")), "Vieille toile d'araignée", "Old Cobweb")
# ------------------------------------------------------------------ les bannieres dechirees
def loque(name, W, HH, fond, sigle=None, taille=2, cotes=0., rayures=None, sy=.36, fr="", en="", trous=3, lamb=.34):
    """Une grande tenture rongee : le bas part en lambeaux, des trous ; « cotes » : deux bandes ecrues sur les bords."""
    r = rng(name); w, h = W*32, HH*32; y, x = np.mgrid[0:h, 0:w]; o = np.zeros((h, w, 4)); n = np.kron(r.random((h//4, w//4)), np.ones((4, 4))); k = .90+.12*n+.05*r.random((h, w))+.10*np.sin(x/w*2*np.pi*(1.2*W)+.6); o[..., :3] = np.array(fond)*k[..., None]
    if cotes: q = (x < w*cotes) | (x >= w*(1-cotes)); o[q, :3] = np.array(ECRU)*k[q][..., None]*.97
    if rayures: q = (x*rayures//w) % 2 == 1; o[q, :3] = np.array(ECRU)*k[q][..., None]*.97
    pas = 6; nb = w//pas+1; base = r.random(nb); base = np.convolve(np.pad(base, 2, mode="edge"), (.2, .2, .2, .2, .2), "valid")*.5+r.random(nb)*.5; dents = np.repeat(h*lamb*base+(r.random(nb) < .22)*h*lamb*.5, pas)[:w]; m = (y < (h-3-dents)[None, :]) & (x >= 2) & (x < w-2) & (y >= 1)
    for _ in range(trous):   # des trous en escalier
        a, b, t = r.uniform(w*.14, w*.86), r.uniform(h*.45, h*.80), r.uniform(5, 10+2*W); g = np.maximum(np.abs(np.floor((x-a)/4)*4+2), np.abs(np.floor((y-b)/4)*4+2)*.8)+np.kron(r.random((h//4, w//4)), np.ones((4, 4)))*t*.7; m &= g > t
    if sigle is not None: poser(o, np.roll(np.roll(np.pad(sigle, 1), 1, 0), 1, 1), w/2, h*sy, np.array(fond)*.45, taille); poser(o, np.pad(sigle, 1), w/2, h*sy, ECRU, taille)
    o[..., 3] = 0; o[m, 3] = 255; e = m & ~(np.roll(m, 2, 1) & np.roll(m, -2, 1) & np.roll(m, -2, 0) & np.roll(m, 2, 0)); o[e, :3] *= .58; q = y < 6; o[q, :3] = np.array((96, 64, 42)); o[q, 3] = 255; o[y == 5, :3] *= .7; peint(name, W, HH, o, fr, en)
ROUEG = roue_(35, 12, 2.6, 2.0, 8, 4.6, 1.0, 5.2); ROUEX = roue_(61, 21, 4., 3.4, 8, 7.5, 1.7, 9.4)
loque("loque_roue", 3, 6, RUBIS, ROUEG, 2, sy=.33, fr="Bannière en loques", en="Tattered Wheel Banner"); ROUEZ = roue_(91, 32, 6., 5., 8, 11., 2.4, 14); loque("loque_royale", 11, 15, RUBIS, ROUEZ, 2, .13, sy=.29, fr="Grande bannière royale en loques", en="Great Tattered Royal Banner", trous=7, lamb=.36); loque("loque_arene", 7, 10, RUBIS, ROUEX, 2, .15, sy=.31, fr="Bannière de l'arène", en="Arena Banner", trous=4, lamb=.26); loque("loque_rayee", 2, 6, RUBIS, None, rayures=2, fr="Tenture en loques", en="Tattered Hanging", trous=1, lamb=.4); loque("loque_petite", 1, 3, RUBIS, None, rayures=2, fr="Petite tenture en loques", en="Small Tattered Hanging", trous=0, lamb=.4)
# ------------------------------------------------------------------ la mosaique a la roue : une seule image de 24 blocs de cote, posee selon la place du bloc
def mosaique_roue(r, B=24):
    L = B*32; y, x = np.mgrid[0:L, 0:L]; c = L/2-.5; dx, dy = (x-c)/32, (y-c)/32; d = np.hypot(dx, dy); a = np.arctan2(dy, dx); o = np.zeros((L, L, 4)); o[..., 3] = 255; G = np.array((124, 120, 134.)); R_ = np.array((150, 34, 40.)); E_ = np.array((216, 200, 176.)); OR = np.array((214, 164, 92.))
    bruit = np.kron(r.random((L//2, L//2)), np.ones((2, 2))); gros = dou(r, 32, L)
    def pavage(m, coul, tr, ta, dec=0.):
        """Un anneau de paves : tr, l'epaisseur d'un rang ; ta, la largeur d'un pave."""
        i = np.floor(d/tr); n = np.maximum(6, np.round(2*np.pi*(i+.5)*tr/ta)); u = (a/(2*np.pi)+.5)*n+dec*(i % 2); j = np.floor(u); f = np.minimum((d/tr) % 1, 1-(d/tr) % 1)*tr*32; g = np.minimum(u % 1, 1-u % 1)*2*np.pi*d/n*32; h = np.modf(np.sin((i*127.1+j*311.7))*43758.5)[0] % 1; v = coul*(.84+.26*h)[..., None]; joint = np.minimum(f, g); v = v*np.where(joint < 1.2, .42, np.where(joint < 2.6, .80, 1.))[..., None]*np.where(((d/tr) % 1 > .5) & (joint < 4) & (joint >= 2.6), 1.12, 1.)[..., None]; o[m, :3] = v[m]
    # le fond : de grandes dalles grises
    i, j = x//32, y//32; h = np.modf(np.sin(i*12.99+j*78.23)*43758.5)[0] % 1; e = np.minimum(np.minimum(x % 32, 31-x % 32), np.minimum(y % 32, 31-y % 32)); o[..., :3] = G*(.86+.22*h)[..., None]*np.where(e < 1, .5, np.where(e < 3, .86, 1))[..., None]
    for r0, r1, col, tr, ta in ((10.6, 11.9, R_, .65, 1.05), (9.1, 10.6, E_, .75, 1.15), (7.7, 9.1, R_, .70, .95), (6.5, 7.7, E_, .6, .95), (0, 6.5, R_*.80, .65, .85)): pavage((d >= r0) & (d < r1), col, tr, ta, .5)
    # la roue d'or : jante, huit rayons, moyeu, poignees ; un trait sombre autour
    s = np.abs(((a+np.pi/8) % (np.pi/4))-np.pi/8); lat = np.sin(s)*d; ray = (lat < .30) & (d < 8.6) & (d > .5); man = (lat < .42) & (d > 7.5) & (d < 8.7); jante = np.abs(d-5.4) < .46; moy = d < 1.5; m = ray | man | jante | moy; bord = nd_dil(m, 3) & ~m; o[bord, :3] = np.array((66, 28, 26)); k = .90+.16*gros+.12*bruit; v = OR*k[..., None]; lum = np.clip(1.14-.10*(dx+dy)/np.maximum(d, .1)*0-.32*(lat/.30)*(ray & ~jante & ~moy)-.45*np.abs(d-5.4)*jante, .62, 1.2); o[m, :3] = (v*lum[..., None])[m]
    for q in (np.abs((a*8/(2*np.pi)*3) % 1-.5) > .47,): o[q & jante, :3] *= .62
    t = np.abs(d-1.0) < .10; o[t, :3] *= .52; t = d < .42; o[t, :3] = np.array((120, 82, 44))
    # l'usure : des eclats, un peu de mousse, des feuilles collees
    u = dou(r, 16, L)*.5+dou(r, 8, L)*.3+dou(r, 64, L)*.2; q = u > .76; o[q, :3] = o[q, :3]*.55+G*.38; q = (dou(r, 32, L)*.6+dou(r, 8, L)*.4 > .78); o[q, :3] = o[q, :3]*.45+np.array((104, 112, 44))*.5; o[..., :3] *= (.93+.14*bruit)[..., None]; return np.clip(o, 0, 255)
def nd_dil(m, n):
    for _ in range(n): m = m | np.roll(m, 1, 0) | np.roll(m, -1, 0) | np.roll(m, 1, 1) | np.roll(m, -1, 1)
    return m
MR_ = mosaique_roue(rng("mosaique_roue")); add("mosaique_roue", "plein", lambda r: MR_[:32, :32], "Mosaïque à la roue", "Wheel Mosaic"); C["mosaique_roue"]["continu"] = 24; add("mosaique_roue_grand", "texture", lambda r: MR_, "", "")
# ------------------------------------------------------------------ les marches au tapis, la roue de pierre du trone, la rosace brisee
def marche_tapis(g, d, troue=False):
    """Une marche de pierre sous le tapis rouge ; g, d : le bord ecru a gauche ou a droite."""
    s = "pf 0 0 0 16 8 16;pf 0 8 8 16 16 16;"; x0, x1 = (2 if g else 0), (14 if d else 16)
    if troue: return s+f"ru {x0} 8 0 {x1} 8.8 5;ru {x0} 15.4 7.2 {x0+5} 16.8 12;ru {x0} 11 7.2 {x0+5} 16 8;ru {x0+8} 15.4 9 {x1} 16.8 16;ru {x0+9} 0 -.8 {x1} 8.8 .2"+(";ec 0 8 0 2 9 8;ec 0 8 7 2 17 8" if g else "")
    return s+f"ru {x0} 8 -.8 {x1} 8.9 8;ru {x0} 8 7.1 {x1} 16.9 8;ru {x0} 16 7.1 {x1} 16.9 16;ru {x0} 0 -.9 {x1} 8.9 0"+(";ec 0 8 -.8 2 9 8;ec 0 8 7 2 17 8;ec 0 16 7 2 17 16;ec 0 0 -1 2 9 0" if g else "")+(";ec 14 8 -.8 16 9 8;ec 14 8 7 16 17 8;ec 14 16 7 16 17 16;ec 14 0 -1 16 9 0" if d else "")
for n, a, fr, en in (("milieu", (0, 0), "milieu", "Middle"), ("gauche", (1, 0), "bord gauche", "Left Edge"), ("droite", (0, 1), "bord droit", "Right Edge"), ("trouee", (0, 0, True), "trouée", "Torn")): meuble("marche_tapis_"+n, marche_tapis(*a), f"Marche au tapis ({fr})", f"Carpeted Step ({en})", "stone", bx=[[0, 0, 0, 16, 8, 16], [0, 8, 8, 16, 16, 16]], tool="pickaxe")
meuble("roue_pierre", grille(roue_(26, 9.6, 2, 1.6, 8, 2.4, .6), 13, 15.8, "pf", 1.3, -8.9, -8.9), "Roue sculptée dans la pierre", "Carved Stone Wheel", "stone", True, bx=[[0, 0, 12, 16, 16, 16]], tool="pickaxe"); meuble("tambour_treuil", grille(roue_(24, 9.4, 2.6, 2.6, 8, 0, .9), 2, 14, "pm")+";"+grille(roue_(24, 9.4, 1., 1., 1, 0, 0), 1, 15, "NO")+";NO 6 6 -4 10 10 20", "Tambour de treuil", "Hoist Drum", bx=[[0, 0, 2, 16, 16, 14]])
ROS = 9
def rosace():
    """La grande fenetre ronde du chateau, neuf blocs de cote : un cercle, huit rayons, des arceaux ; le haut a droite est tombe."""
    n = ROS*8; y, x = np.mgrid[0:n, 0:n]-(n-1)/2.; d = np.hypot(x, y); a = np.arctan2(y, x); m = (np.abs(d-n*.455) < 2.2) | (np.abs(d-n*.20) < 1.3) | (d < 3.4)
    for k in range(8): t = k*np.pi/4; u, v = x*np.cos(t)+y*np.sin(t), -x*np.sin(t)+y*np.cos(t); m |= (u > 0) & (u < n*.45) & (np.abs(v) < 1.3); t += np.pi/8; cx, cy = np.cos(t)*n*.335, np.sin(t)*n*.335; m |= np.abs(np.hypot(x-cx, y-cy)-n*.115) < 1.
    r = rng("rosace"); casse = (x > 2) & (y < -4) & (d > n*.22) & (np.kron(r.random((n//4, n//4)), np.ones((4, 4))) < .72-.02*(x-14)*0); return m & ~casse & ~((np.kron(r.random((n//4, n//4)), np.ones((4, 4))) < .10) & (d > n*.1))
RO_ = rosace(); ROSACE = []
for i in range(ROS):
    for j in range(ROS):
        q = RO_[j*8:j*8+8, i*8:i*8+8]
        if q.any(): ROSACE.append((i, j)); meuble(f"rosace_{i}{j}", grille(q, 5, 11, "po" if 0 else "ps", 2, 0, 0), f"Rosace brisée ({i+1}, {j+1})", f"Broken Rose Window ({i+1}, {j+1})", bx=[[0, 0, 5, 16, 16, 11]])
json.dump(ROSACE, open("tools/ile23/rosace.json", "w"))
meuble("meneau", "po 5.6 0 5.6 10.4 16 10.4", "Meneau", "Mullion", bx=[[5.6, 0, 5.6, 10.4, 16, 10.4]]); meuble("meneau_croix", "po 5.6 0 5.6 10.4 16 10.4;po 0 6 6 16 9.6 10", "Meneau en croix", "Crossed Mullion", bx=[[5.6, 0, 5.6, 10.4, 16, 10.4], [0, 6, 6, 16, 10, 10]]); meuble("meneau_casse", "po 5.6 0 5.6 10.4 9 10.4;po 6 9 6 9 12 9.4;po 0 4 6 5.6 7.6 10", "Meneau brisé", "Broken Mullion", bx=[[5.6, 0, 5.6, 10.4, 12, 10.4]])
# ------------------------------------------------------------------ les grappes de feuilles qui pendent
def grappe(r, m, bout=False):
    L = []
    for i in range(9 if not bout else 7): y = 16-(i+1)*(16/9 if not bout else 1.9); t = (3.6 if not bout else 3.6*(1-i/7.)+.7)*r.uniform(.75, 1.1); a, b = r.uniform(-2.2, 2.2), r.uniform(-2.2, 2.2); L.append(f"{m} {round(8+a-t, 1)} {round(y-1, 1)} {round(8+b-t, 1)} {round(8+a+t, 1)} {round(y+1.9, 1)} {round(8+b+t, 1)}")
    return ";".join(L)
for q, m, fr, en in (("rubis", "fr_", "rubis", "Ruby"), ("or", "fg_", "d'or", "Golden"), ("olive", "fv_", "olive", "Olive"), ("ambre", "fa_", "d'ambre", "Amber")): meuble("grappe_"+q, grappe(rng("gr"+q), m), f"Grappe de feuilles {fr}", f"{en} Hanging Leaves", "grass", True, bx=[[3, 0, 3, 13, 16, 13]], tool="hoe", hard=.1); meuble(f"grappe_{q}_bout", grappe(rng("gb"+q), m, True), f"Bout de grappe {fr}", f"{en} Hanging Leaves Tip", "grass", True, bx=[[4, 2, 4, 12, 16, 12]], tool="hoe", hard=.1)
# ------------------------------------------------------------------ les rails de la mine : de vrais rails, en relief (les wagonnets roulent dessus)
def paves_rail():
    T_ = {"b": ID+"block/ville/poutre_miel", "a": ID+"block/ville/acier_mat"}; P_ = lambda m, q, rot=None: {"from": q[:3], "to": q[3:], "faces": {f: {"texture": "#"+m, "uv": [2, 2, 2+min(12, max(1, abs(q[3]-q[0]) if f not in ("east", "west") else abs(q[5]-q[2]))), 2+min(12, max(1, abs(q[5]-q[2]) if f in ("up", "down") else abs(q[4]-q[1])))]} for f in ALLF}, **({"rotation": rot} if rot else {})}
    droit = lambda y=0, rot=None: [P_("b", [0, y, z, 16, y+2, z+2.8], rot) for z in (.6, 4.6, 8.6, 12.6)]+[P_("a", [x, y+2, 0, x+1.8, y+4.2, 16], rot) for x in (2, 12.2)]
    mont = lambda s: droit(7.4, {"origin": [8, 9, 8], "axis": "x", "angle": 45*s, "rescale": True}); cour = []
    for k, (t, w) in enumerate(((0, .5), (22.5, 1), (45, 1), (67.5, 1), (90, .5))):
        a = np.radians(t)
        for R in (2.9, 13.1):
            cx, cz = 16-R*np.cos(a), 16-R*np.sin(a); l = R*.2+.25
            if t <= 45: q = [cx-.9, 2, cz-l, cx+.9, 4.2, cz+l]; rot = {"origin": [round(cx, 2), 3, round(cz, 2)], "axis": "y", "angle": -t}
            else: q = [cx-l, 2, cz-.9, cx+l, 4.2, cz+.9]; rot = {"origin": [round(cx, 2), 3, round(cz, 2)], "axis": "y", "angle": 90-t}
            cour.append(P_("a", [round(float(v), 2) for v in q], rot if rot["angle"] else None))
        if 0 < t < 90 or 1:
            cx, cz = 16-8*np.cos(a), 16-8*np.sin(a)
            if t <= 45: q = [cx-7.4, 0, cz-1.3, cx+7.4, 2, cz+1.3]; rot = {"origin": [round(cx, 2), 1, round(cz, 2)], "axis": "y", "angle": -t}
            else: q = [cx-1.3, 0, cz-7.4, cx+1.3, 2, cz+7.4]; rot = {"origin": [round(cx, 2), 1, round(cz, 2)], "axis": "y", "angle": 90-t}
            cour.append(P_("b", [round(float(v), 2) for v in q], rot if rot["angle"] else None))
    return T_, {"": droit(), "_courbe": cour, "_monte": mont(1), "_descend": mont(-1)}
add("voie_mine", "rail", None, "Rails de la mine", "Mine Track", "stone", .7, tool="pickaxe"); add("fonderie_feu", "meuble", None, "Feu de fonderie", "Smelter Fire", "stone", 1., light=15, tool="pickaxe", el="fo 0 0 0 16 2 16;NO 1 2 1 15 3.4 15;BR 2 3 2 14 4.4 14;NO 3 4 3 7 6 8;NO 9 4 8 13 6.4 13;BR 9 4 3 13 6 7;BR 3 4 9 7 5.6 13", bx=[[0, 0, 0, 16, 6, 16]]); FLAMMES["fonderie_feu"] = [(8, 5, 8, 1.9, 1.5)]
# ------------------------------------------------------------------ le lierre en relief : des paquets de feuilles qui debordent du mur
def lierre_relief(r, m, quoi):
    L = []
    for i in range({"haut": 9, "corps": 11, "bout": 7}[quoi]):
        y = {"haut": r.uniform(0, 9), "corps": r.uniform(-1, 13), "bout": r.uniform(4, 13)}[quoi]; w = (r.uniform(3, 6.5) if quoi != "bout" else r.uniform(2, 3+(y-4)*.4)); x = np.clip(8+r.normal(0, 3.4 if quoi != "bout" else 1.2+(y-4)*.25), 1.4+w/2, 14.6-w/2) if hbr(r) else 8+r.normal(0, 3.4); e = r.uniform(1.6, 5.6); h = r.uniform(2.4, 5); L.append(f"{m} {round(x-w/2, 1)} {round(y, 1)} {round(16-e, 1)} {round(x+w/2, 1)} {round(y+h, 1)} 15.9")
    return ";".join(L)
def hbr(r): return r.random() < .8
for q, m, fr, en in (("rubis", "fr_", "rubis", "Ruby"), ("or", "fg_", "d'or", "Golden"), ("olive", "fv_", "olive", "Olive"), ("ambre", "fa_", "d'ambre", "Amber")):
    for k, s_, f2, e2 in (("haut", "_haut", " (haut)", " (Top)"), ("corps", "", "", ""), ("bout", "_bout", " (bout)", " (Tip)")): meuble(f"lierre_relief_{q}{s_}", lierre_relief(rng(f"lr{q}{k}"), m, k), f"Lierre touffu {fr}{f2}", f"{en} Bushy Ivy{e2}", "grass", True, bx=[[0, 0, 11, 16, 16, 16]], tool="hoe", hard=.1)
# ------------------------------------------------------------------ les rais de lumiere : quatre voiles croises, tres doux, larges de trois blocs
def rai(fin):
    def f(r): y, x = np.mgrid[0:16, 0:48]; a = 30*np.exp(-((x-23.5)/8.5)**2)*(1. if not fin else np.clip(1-y/15., 0, 1)); o = np.zeros((16, 48, 4)); o[..., :3] = (255, 226, 164); o[..., 3] = a; return o
    return f
for n, fin, fr, en in (("rai_lumiere", False, "Rai de lumière", "Light Beam"), ("rai_lumiere_bas", True, "Rai de lumière (pied)", "Light Beam (Base)")):
    F_ = lambda: {f: {"texture": "#t", "uv": [3, 0, 13, 16]} for f in ("north", "south")}; add(n, "draperie", None, fr, en, "glass", .1, light=9, tool="hoe", png={n: rai(fin)(rng(n))}, tx={"t": ID+"block/ville/"+n, "particle": ID+"block/ville/"+n}, bx=[[7, 0, 7, 9, 1, 9]], ao=False, rendu="minecraft:translucent",
        els=[{"from": [-7, 0, 8], "to": [23, 16, 8], "shade": False, "neoforge_data": {"block_light": 15, "sky_light": 15}, **({"rotation": {"origin": [8, 8, 8], "axis": "y", "angle": a}} if a else {}), "faces": F_()} for a in (0, 45, -45)]+[{"from": [8, 0, -7], "to": [8, 16, 23], "shade": False, "neoforge_data": {"block_light": 15, "sky_light": 15}, "faces": {f: {"texture": "#t", "uv": [3, 0, 13, 16]} for f in ("east", "west")}}])
# ------------------------------------------------------------------ les etendards casses : plante de travers dans ses gravats, brise au sol, la hampe de mur d'ou pend un reste d'etoffe
def etoffe_(x0, y1, z0, ep, L, bas=1): return ";".join(f"{c} {round(x0+i*2.2, 1)} {round(y1-h, 1)} {z0} {round(x0+i*2.2+2.2, 1)} {y1} {round(z0+ep, 1)}" for i, (c, h) in enumerate(zip(("ec", "ru", "ru", "ru", "ru", "ru", "ec"), L)))
def rouet(cx, cy, z, e=.5): return ";".join(f"ec {round(cx+a, 1)} {round(cy+b, 1)} {z} {round(cx+c, 1)} {round(cy+d, 1)} {round(z+e, 1)}" for a, b, c, d in ((-2, 2, 2, 3), (-2, -3, 2, -2), (-3, -2, -2, 2), (2, -2, 3, 2), (-.5, -4, .5, 4), (-4, -.5, 4, .5)))
PE_ = "po 7.1 0 7.1 8.9 31.4 8.9;po -.4 27.6 7.2 16.4 29.2 8.8;OS 7.3 31 7.3 8.7 32 8.7;"+etoffe_(.3, 27.8, 6.5, .7, (19, 22, 13, 17, 9.5, 20, 14))+";"+rouet(8, 22.4, 6.1)
for n, a, ax in (("", 22.5, "z"), ("_b", -22.5, "z")):
    meuble("etendard_plante"+n, PE_+";pf 1.4 0 3 7.4 4.4 9;fm 8 0 6.4 13.6 3.4 12.4;pf 5 0 9 10.4 5.4 14.4;rr 2.4 0 10.4 5.4 2.4 13.4;rr 10 0 3 12.6 2 5.6", "Étendard planté de travers"+(" (à droite)" if n else ""), "Leaning Broken Standard"+(" (Right)" if n else ""), "wool", bx=[[2, 0, 3, 14, 5, 14]], tool="axe", hard=.6); C["etendard_plante"+n]["penche"] = [(ax, a, (8, 0, 8))]*len(PE_.split(";"))
BR_ = "po -14 .7 3.4 15 2.5 5.2;po 9 2.4 .6 10.6 4 9;pm 15 .9 3.8 17 2.1 4.8;"+";".join(f"{c} {round(-12+i*3.1, 1)} {.2+.12*(i%3)} 4.6 {round(-12+i*3.1+3.1, 1)} {.9+.12*(i%3)} {z}" for i, (c, z) in enumerate((("ec", 17), ("ru", 21), ("ru", 15.4), ("ru", 19), ("ru", 13), ("ru", 18), ("ec", 14.6))))
meuble("etendard_brise", BR_+";po 12 0 11 13.8 9.4 12.8;pm 12.3 9.4 11.3 13 12.4 12;pm 13 9.4 12 13.6 11 12.6;pf 9.6 0 9.4 12.4 3 13.6;fm 13.4 0 10.6 16 2.4 14.4", "Étendard brisé au sol", "Snapped Fallen Standard", "wool", bx=[[0, 0, 2, 16, 2, 16]], tool="axe", hard=.6); C["etendard_brise"]["penche"] = [("y", 22.5, (8, 0, 8))]*len(BR_.split(";"))
HM_ = "po 7.2 7 -8 8.8 8.6 16.6;OS 7.4 7.2 -9.4 8.6 8.4 -8"
meuble("hampe_murale", HM_+";AC 5 1 14.4 11 8 16;"+";".join(f"{c} 7.7 {round(8-h, 1)} {round(-7+i*2.7, 1)} 8.3 8 {round(-7+i*2.7+2.7, 1)}" for i, (c, h) in enumerate((("ec", 18), ("ru", 22), ("ru", 15), ("ru", 19), ("ru", 11), ("ec", 16)))), "Hampe de mur en loques", "Tattered Wall Standard", "wool", True, bx=[[6, 2, 0, 10, 9, 16]], tool="axe", hard=.5)
exec(open("tools/ile23_mine.py", encoding="utf-8").read())   # les salles de la mine
exec(open("tools/ile23_vie.py", encoding="utf-8").read())   # la vie des rues
