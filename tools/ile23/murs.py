"""Les vieux murs du chateau et de la prison : plus rien de lisse ni de droit. Un pied qui deborde, des contreforts a moitie ecroules, des corniches brisees, des arcades aveugles, des pierres qui sortent et d'autres qui manquent.
On ne touche qu'aux pans de pierre a decouvert, loin de tout ce qui y est accroche ou pose devant ; on laisse toujours deux cases pour passer."""
import re; from flore import *
from scipy import ndimage as nd
PF, PFM = "o:pierre_fort", "o:pierre_fort_moussue"; RM_ = np.random.default_rng(2461); ha = lambda q: RM_.random() < q
FACES = (((1, 0), "west", "east"), ((-1, 0), "east", "west"), ((0, 1), "north", "south"), ((0, -1), "south", "north"))   # dehors ; le cote du mur ; le dehors
ARENE = (-316, -219, 25)   # le rond du geolier : on n'encombre pas son sol
def classes_():
    c = np.zeros(len(PAL), np.uint8)   # 1 libre, 2 pierre de fort, 3 autre chose de plein, 4 ce qu'on n'approche pas
    for v, n in enumerate(PAL):
        if v == 1 or "feuilles_tombees" in n or re.match("o:(lierre|grappe|liane)", n): c[v] = 1
        elif v > 1: c[v] = 2 if n in (PF, PFM) else 3 if re.match("o:(dallage_fort|roc_gris|roc_moussu|roc_sombre|mosaique_\\w+|pave_\\w+)$", n) else 5 if re.match("o:(pierre_fort|pierre_fort_moussue|dallage_fort)_(dalle|escalier)|o:(herbe|touffe|fleurs|marguerites|gravats|rai_)|o:feuilles_", n) else 4
    return c
def zone(x0, x1, z0, z1, y0, y1):
    q = (slice(x0-X0, x1-X0+1), slice(z0-Z0, z1-Z0+1), slice(y0, y1)); B = V[q]; C = classes_()[B]; Yy = np.arange(y0, y1)[None, None]; C[(B == 0) & (Yy > H[q[:2]][..., None])] = 1; C[(B == 0) & (C == 0)] = 6   # 6 : la terre et le roc d'origine
    marche = np.zeros(B.shape, bool)   # les volees de marches : on les laisse larges
    for f, (fx, fz) in {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}.items():
        e_ = np.array([f"_escalier[facing={f},half=bottom" in n or f"_stairs[facing={f},half=bottom" in n for n in PAL])[B]; s_ = e_ & np.roll(e_, (-fx, -fz, -1), (0, 1, 2)); marche |= s_ | np.roll(s_, (fx, fz, 1), (0, 1, 2))
    for j in range(3): marche[..., 1:] |= marche[..., :-1]
    loin = nd.binary_dilation((C == 4) | marche, np.ones((3, 3, 3))); gx, gz = np.meshgrid(np.arange(x0, x1+1), np.arange(z0, z1+1), indexing="ij"); loin[np.hypot(gx-378, gz+296) < 5.5] = True   # et l'interieur de la tour de guet
    air, pierre = C == 1, C == 2; plein = pierre | (C == 3) | (C == 6); pris = np.zeros(B.shape, bool); n = dict(pied=0, contrefort=0, corniche=0, arcade=0, sortie=0, manque=0, bosse=0, creux=0)
    gx, gz = np.meshgrid(np.arange(x0, x1+1), np.arange(z0, z1+1), indexing="ij"); rond = np.hypot(gx-ARENE[0], gz-ARENE[1]) < ARENE[2]
    va_ = lambda a, dx, dz: np.roll(a, (-dx, -dz), (0, 1)); bord = np.zeros(B.shape, bool); bord[7:-7, 7:-7, 2:-2] = True
    avant_, pierre_0, air_0 = B.copy(), pierre.copy(), air.copy()
    def met(i, k, y, st):
        if pris[i, k, y]: return False
        B[i, k, y] = pid(st) if isinstance(st, str) else st; pris[i, k, y] = True; return True
    for (dx, dz), mur, dehors in FACES:
        tx, tz = abs(dz), abs(dx); L_ = [va_(air, dx*s, dz*s) for s in range(1, 7)]; face = pierre & L_[0] & L_[1] & ~va_(loin, dx, dz) & bord; trois = face & L_[2]; large = trois & L_[3]; tres = large & L_[4] & L_[5] & ~va_(loin, 2*dx, 2*dz)
        st_ = np.zeros((3, 3, 3), int); st_[1, 1, :] = 1; st_[1-tx:2+tx, 1-tz:2+tz, 1] = 1; lab, nb = nd.label(face, st_); obj = nd.find_objects(lab)
        for m_ in range(1, nb+1):
            o_ = obj[m_-1]; T0 = (o_[0] if tx else o_[1]); larg, haut = T0.stop-T0.start, o_[2].stop-o_[2].start; i0, k0 = o_[0].start, o_[1].start
            at = lambda t, s=0: (i0+tx*t+dx*s, k0+tz*t+dz*s)   # s : combien devant le mur
            est = lambda t, y: 0 <= t < larg and lab[at(t)+(y,)] == m_
            mat = lambda t, y: PFM if B[at(t)+(y,)] == pid(PFM) or ha(.06) else PF
            cols = {}   # le bas de chaque colonne de mur, et jusqu'ou elle monte
            for t in range(larg):
                ys = np.flatnonzero(lab[at(t)] == m_)
                if len(ys): a = int(ys[0]); h = 1; cols[t] = (a, next((j for j in range(1, 60) if not est(t, a+j)), 60), bool(plein[at(t, 1)+(a-1,)]))
            dansrond = bool(rond[at(larg//2)]); base = min((c[0] for c in cols.values() if c[2]), default=min(c[0] for c in cols.values())); pil = []
            # --- les contreforts, tous les six a neuf pas ; les uns montent encore, les autres sont tombes
            if larg >= 6 and haut >= 5 and not dansrond:
                t = int(RM_.integers(1, 4))
                while t < larg-1:
                    c = cols.get(t); ok = c and c[2] and c[1] >= 5 and all(est(t+u, c[0]+j) for u in (-1, 1) for j in range(4)) and all(large[at(t)+(c[0]+j,)] for j in range(4))
                    if not ok: t += 1; continue
                    a, h, _ = c; h = next((j for j in range(h) if not large[at(t)+(a+j,)]), h); plafond = bool(plein[at(t, 1)+(a+h,)]) and h <= 14; z_ = h if plafond and ha(.55) else int(min(h-1, max(4, h*RM_.uniform(.45, .95)))); z_ = min(z_, 15)
                    for j in range(z_): met(*at(t, 1), a+j, mat(t, a+j))
                    if z_ < h: met(*at(t, 1), a+z_, esc(mat(t, a+z_), mur))
                    b_ = int(round(z_*RM_.uniform(.3, .5))) if all(tres[at(t)+(a+j,)] for j in range(min(z_, 6))) and plein[at(t, 2)+(a-1,)] else 0
                    if b_ >= 2:   # le gros pied du contrefort
                        for j in range(b_): met(*at(t, 2), a+j, mat(t, a+j))
                        met(*at(t, 2), a+b_, esc(mat(t, a+b_), mur))
                    pil.append((t, a, z_)); n["contrefort"] += 1; t += int(RM_.integers(6, 10))
            # --- entre deux contreforts, une arcade aveugle, si le mur est assez epais
            for (t0, a, _), (t1, a1, _) in zip(pil, pil[1:]):
                w = 3; c_ = (t0+t1)//2
                if a != a1 or t1-t0 < 6 or not ha(.9): continue
                cases = [(c_+u, a+j) for u in (-1, 0, 1) for j in range(4)]
                if not all(est(t, y) and plein[at(t, -1)+(y,)] for t, y in cases) or not all(est(c_+u, a+4) for u in (-1, 0, 1)) or not all(est(c_+u, a+j) for u in (-2, 2) for j in range(4)) or not all(plein[at(c_+u)+(a-1,)] for u in (-1, 0, 1)): continue
                for t, y in cases:
                    f = at(t, -1)+(y,); pierre[f] or (B.__setitem__(f, pid(PFM if ha(.4) else PF)), pierre.__setitem__(f, True))
                    if y == a+3 and t != c_: met(*at(t), y, esc(PF, {(1, 0): ("west", "east"), (0, 1): ("north", "south")}[(tx, tz)][int(t > c_)], True))
                    else: met(*at(t), y, 1)
                    pris[f] = True
                ha(.45) and met(*at(c_+int(RM_.integers(-1, 2))), a, f"o:gravats_{int(RM_.integers(1, 4))}[facing={dehors}]"); n["arcade"] += 1
                for u in (-1, 0, 1): pris[at(c_+u, 1)+(a,)] = True   # pas de pied devant
            # --- le mur ondule : des pans avancent d'un bloc, d'autres s'enfoncent, leurs bords en biseau
            if larg >= 5 and haut >= 4:
                ys = np.arange(o_[2].start, o_[2].stop); tt, yy = np.meshgrid(np.arange(larg), ys, indexing="ij"); ab = i0*tx+k0*tz+m_*37
                g_ = .62*noise((tt+ab)/3.4, yy/2.6, 2464+dx+2*dz)+.38*noise((tt+ab)/1.9, yy/1.5, 2470+dx+2*dz); bas_ = np.array([cols[t][0] if t in cols else 999 for t in range(larg)])[:, None]; h_ = yy-bas_
                F_ = lab[o_][:, 0, :] == m_ if tx else lab[o_][0] == m_; sol_ = np.array([t in cols and cols[t][2] for t in range(larg)])[:, None]
                libre2 = np.array([[bool(large[at(t)+(int(y),)]) and not pris[at(t, 1)+(int(y),)] for y in ys] for t in range(larg)]); epais = np.array([[bool(plein[at(t, -1)+(int(y),)]) and not pris[at(t, -1)+(int(y),)] and not pris[at(t)+(int(y),)] and not pris[at(t, 1)+(int(y),)] for y in ys] for t in range(larg)])
                if not F_.any(): continue
                q1, q2, q3 = np.quantile(g_[F_], (.34, .54, .84))
                bo = F_ & libre2 & (g_+np.where(sol_, .34*np.exp(-np.maximum(h_, 0)/1.8), 0) > q2) & ((h_ > 3) if dansrond else True); bo = nd.binary_opening(bo, np.ones((2, 2))) if bo.any() else bo   # rien de moins de deux sur deux
                cr = F_ & epais & (g_ < q1) & (h_ >= 1) & ~bo; cr &= nd.binary_erosion(F_, [[0, 1, 0], [1, 1, 1], [0, 1, 0]]); cr = nd.binary_opening(cr, np.ones((2, 2))) if cr.any() else cr
                for t in range(larg):
                    for j, y in enumerate(map(int, ys)):
                        haut_ = lambda M: j+1 < len(ys) and M[t, j+1]; des_ = lambda M: j > 0 and M[t, j-1]
                        if bo[t, j]:
                            m = mat(t, y); pose_sol = plein[at(t, 1)+(y-1,)]
                            st = esc(m, mur) if not haut_(bo) and ha(.8) else esc(m, mur, True) if not des_(bo) and not pose_sol and ha(.8) else m; met(*at(t, 1), y, st) and n.__setitem__("bosse", n["bosse"]+1)
                        elif cr[t, j]:
                            f = at(t, -1)+(y,); m = mat(t, y); pierre[f] or C[f] == 3 or (B.__setitem__(f, pid(PF)), pierre.__setitem__(f, True)); pris[f] = True
                            st = esc(m, mur) if not des_(cr) and ha(.75) else esc(m, mur, True) if not haut_(cr) and ha(.75) else 1; met(*at(t), y, st) and n.__setitem__("creux", n["creux"]+1)
                b2 = bo & (g_+np.where(sol_, .30*np.exp(-np.maximum(h_, 0)/1.5), 0) > q3) & np.array([[bool(tres[at(t)+(int(y),)]) and not pris[at(t, 2)+(int(y),)] for y in ys] for t in range(larg)]) & (not dansrond)   # et par endroits, de deux blocs
                b2 = nd.binary_opening(b2, np.ones((2, 2))) if b2.any() else b2
                for t, j in np.argwhere(b2):
                    y = int(ys[j]); m = mat(t, y); dedans = pid(m); des_ = j > 0 and b2[t, j-1]; haut_ = j+1 < len(ys) and b2[t, j+1]; B[at(t, 1)+(y,)] = dedans
                    met(*at(t, 2), y, esc(m, mur) if not haut_ and ha(.8) else esc(m, mur, True) if not des_ and not plein[at(t, 2)+(y-1,)] and ha(.8) else m) and n.__setitem__("bosse", n["bosse"]+1)
            # --- les corniches : une a six pas du sol, une autre sept plus haut ; il en manque des bouts
            if larg >= 3:
                trou = np.array([hsh(np.array(i0+t//3+7*k0), np.array(m_), 2462+(dx+2*dz)) for t in range(larg)], float)
                for y in [base+6, base+13, base+20]:
                    for t in range(larg):
                        if y+1 >= B.shape[2] or not est(t, y) or not trois[at(t)+(y,)] or not est(t, y-1) or trou[t]+.0*y > .66 or (y-base) > 6 and trou[t] > .5: continue
                        p_ = at(t, 1)+(y,)
                        if B[at(t)+(y,)] == 1: continue
                        if pris[p_]:   # elle fait le tour du contrefort
                            if air[at(t, 2)+(y,)] and not pris[at(t, 2)+(y,)] and tres[at(t)+(y,)]: met(*at(t, 2), y, esc(mat(t, y), mur, True))
                        else: met(*p_, esc(mat(t, y), mur, True)) and n.__setitem__("corniche", n["corniche"]+1)
            # --- le pied du mur, qui deborde, ronge par endroits
            if larg >= 3 and not dansrond:
                for t, (a, h, sol_) in cols.items():
                    if not sol_ or h < 3 or not large[at(t)+(a,)] or pris[at(t)+(a,)]: continue
                    r_ = float(hsh(np.array(i0+t//2), np.array(k0+m_), 2463))
                    if r_ < .62: met(*at(t, 1), a, esc(mat(t, a), mur)) and n.__setitem__("pied", n["pied"]+1)
                    elif r_ < .78: met(*at(t, 1), a, dal(mat(t, a)))
            # --- des pierres qui sortent, d'autres qui manquent
            for t, (a, h, _) in cols.items():
                for y in range(a+(5 if dansrond else 2), a+h):
                    r_ = RM_.random(); p_ = at(t, 1)+(y,); w_ = at(t)+(y,)
                    if r_ < .045 and trois[w_] and not pris[p_]: m = mat(t, y); met(*p_, [dal(m), dal(m, True), esc(m, mur, True), esc(m, mur)][int(RM_.integers(4))]) and n.__setitem__("sortie", n["sortie"]+1)
                    elif .045 <= r_ < .10 and not pris[w_] and not pris[p_] and plein[at(t, -1)+(y,)] and B[p_] <= 1:
                        f = at(t, -1)+(y,); m = mat(t, y); pierre[f] or C[f] == 3 or (B.__setitem__(f, pid(PF)), pierre.__setitem__(f, True)); pris[f] = True; met(*w_, esc(m, mur, ha(.5))) and n.__setitem__("manque", n["manque"]+1)
        m_ = pierre_0 & np.roll(air_0, (-dx, -dz), (0, 1)) & bord; t_ = (B != avant_) | (np.roll(B, (-dx, -dz), (0, 1)) != np.roll(avant_, (-dx, -dz), (0, 1))); print("  vers", dehors, "a nu", int(m_.sum()), "pres d'un objet", int((m_ & va_(loin, dx, dz)).sum()), "assez degagees", int((m_ & face).sum()), int((m_ & large).sum()), "travaillees", int((m_ & t_).sum()))
    return n
def tout(): print("murs : prison", zone(-346, -286, -246, -92, 60, 110)); print("murs : chateau", zone(250, 396, -398, -280, 90, 140))
