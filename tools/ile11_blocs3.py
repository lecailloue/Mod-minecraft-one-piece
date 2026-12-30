"""Elyshimasi : les grottes. Cristaux (blocs pleins, escaliers, dalles, grappes posees au sol ou pendues), stalagmites, sable qui luit sous l'eau.
Charge par ile0_blocs.py apres ile11_blocs2.py."""
CRISTAUX = {"azur": ((104, 206, 240), "azur", "Azure"), "rose": ((250, 158, 206), "rose", "Rose"), "lilas": ((176, 136, 246), "lilas", "Lilac")}
def cristal_t(c, k=1.):
    """Des facettes : de grands pans irreguliers, clairs ou fonces, une arete claire en haut a gauche de chacun, quelques eclats."""
    def f(r):
        g = np.array([(x*5.4+r.uniform(0, 4), y*5.4+r.uniform(0, 4)) for x in range(3) for y in range(3)]); t = r.permutation(np.linspace(.76, 1.16, 9)); u = lambda a, b: np.argmin(np.stack([np.minimum(abs(a-p), 16-abs(a-p))*1.25+np.minimum(abs(b-q), 16-abs(b-q))*.75+.35*np.minimum(abs(a-p+(b-q)*.5), 16) for p, q in g]), 0); q = u(X, Y); o = np.ones((16, 16, 4))*255
        o[..., :3] = np.array(c)*k*(t[q]*(.975+.05*r.random((16, 16))))[..., None]; e = (np.roll(q, 1, 0) != q) | (np.roll(q, 1, 1) != q); o[e, :3] = o[e, :3]*.62+255*.38*np.array(c)/max(c)*.6+255*.38*.4; n = (np.roll(q, -1, 0) != q) & ~e; o[n, :3] *= .90
        o[..., 3] = 166+20*(t[q]-.96)/.2; o[e, 3] = 226   # legerement transparent : les pans laissent voir au travers, les aretes moins
        for _ in range(2): x, y = r.integers(1, 15, 2); o[y, x] = 255
        return np.clip(o, 0, 255)
    return f
def aiguille(m, x, z, r, h, y0=0, rot=""):
    """Un cristal : un fut carre, un epaulement, une pointe ; en morceaux droits, comme un modele du jeu."""
    s = -1 if h < 0 else 1; h = abs(h); L = []
    for a, b, k in ((0, .62, 1.), (.62, .84, .68), (.84, 1., .36)):
        u, v = sorted((y0+s*a*h, y0+s*b*h)); e = r*k; L.append(f"{m if k > .5 else m.upper()} {x-e:.2f} {u:.2f} {z-e:.2f} {x+e:.2f} {v:.2f} {z+e:.2f}"+(f" {rot}" if rot else ""))
    return L
MAT.update({"az": "@cristal_azur", "AZ": "@cristal_azur_clair", "rs": "@cristal_rose", "RS": "@cristal_rose_clair", "li": "@cristal_lilas", "LI": "@cristal_lilas_clair", "sg": "@falaise_grise", "SG": "@falaise_claire"}); BRILLE |= {"az", "AZ", "rs", "RS", "li", "LI"}
for (n, (c, f_, e_)), m in zip(CRISTAUX.items(), ("az", "rs", "li")):
    add(f"cristal_{n}", "plein", None, f"Cristal {f_}", f"{e_} Crystal", "glass", 1., light=12, clair=True); teintes(f"cristal_{n}", cristal_t(c), cristal_t(c, .93), cristal_t(c, 1.05)); add(f"cristal_{n}_clair", "texture", cristal_t(tuple(min(255, v*.55+120) for v in c)), "", "")
    G_ = {"a": aiguille(m, 8, 8, 2.6, 22)+aiguille(m, 4, 5, 1.6, 12)+aiguille(m, 12, 11, 1.8, 14)+aiguille(m, 12, 4, 1.2, 8)+aiguille(m, 4, 12, 1.3, 9),
          "b": aiguille(m, 6, 8, 2.1, 15, 0, "z 22.5")+aiguille(m, 10, 7, 2.2, 18, 0, "z -22.5")+aiguille(m, 8, 11, 1.7, 11)+aiguille(m, 8, 4, 1.3, 8),
          "c": aiguille(m, 5, 6, 1.7, 8)+aiguille(m, 10, 9, 2., 10)+aiguille(m, 6, 12, 1.2, 6)+aiguille(m, 12, 4, 1.1, 5)+aiguille(m, 3, 10, .9, 4),
          "pend": aiguille(m, 8, 8, 2.4, -20, 16)+aiguille(m, 4, 5, 1.5, -11, 16)+aiguille(m, 12, 10, 1.7, -13, 16)+aiguille(m, 5, 12, 1.2, -8, 16)}
    for g, fr_, en_, bx in (("a", "Grand bouquet de cristal ", " Crystal Spire", [[4, 0, 4, 12, 16, 12]]), ("b", "Bouquet de cristal ", " Crystal Cluster", [[3, 0, 3, 13, 14, 13]]), ("c", "Pousses de cristal ", " Crystal Buds", [[2, 0, 2, 14, 6, 14]]), ("pend", "Cristal pendant ", " Hanging Crystal", [[4, 0, 4, 12, 16, 12]])): meuble(f"grappe_{n}_{g}", ";".join(G_[g]), fr_+f_, e_+en_, "glass", bx=bx, hard=.4, lum=10, tool="pickaxe"); C[f"grappe_{n}_{g}"]["rendu"] = "minecraft:translucent"
for g, s_, y_, fr_, en_ in (("stalagmite", 1, 0, "Stalagmite", "Stalagmite"), ("stalactite", -1, 16, "Stalactite", "Stalactite")):
    for i, l_ in enumerate((((8, 8, 3.6, 24), (3, 11, 1.8, 9), (13, 5, 1.6, 7)), ((6, 7, 2.6, 15), (11, 10, 2.4, 12), (12, 3, 1.3, 5)), ((8, 8, 5., 15), (3, 4, 1.8, 6)))):
        meuble(f"{g}_{'abc'[i]}", ";".join(q for a, b, r_, h_ in l_ for q in aiguille("sg", a, b, r_, s_*h_, y_)), fr_, en_, "stone", bx=[[4, 0, 4, 12, 16, 12]], hard=1., tool="pickaxe")
def luit_t(k):
    def f(r):
        o = sable_t(1.02)(r); o[..., :3] = o[..., :3]*np.array((.80, .98, 1.0))*k; q = r.random((16, 16)); o[q < .10, :3] = (150, 246, 250); o[q > .95, :3] = (214, 255, 255); return np.clip(o, 0, 255)
    return f
add("sable_luisant", "cube", None, "Sable luisant", "Glowing Sand", "sand", .5, light=13, tool="shovel"); teintes("sable_luisant", *[luit_t(k) for k in (1., .95, 1.04)])
