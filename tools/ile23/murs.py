"""Les vieux murs du chateau et de la prison : plus rien de lisse ni de droit. Un pied qui deborde, des contreforts a moitie ecroules, des corniches brisees, des arcades aveugles, des pierres qui sortent et d'autres qui manquent.
On ne touche qu'aux pans de pierre a decouvert, loin de tout ce qui y est accroche ou pose devant ; on laisse toujours deux cases pour passer."""
import re; from flore import *
from scipy import ndimage as nd
PF, PFM, TAIL, SOMB = "o:pierre_fort", "o:pierre_fort_moussue", "o:pierre_taillee", "o:pierre_fort_sombre"; RM_ = np.random.default_rng(2461); ha = lambda q: RM_.random() < q
FACES = (((1, 0), "west", "east"), ((-1, 0), "east", "west"), ((0, 1), "north", "south"), ((0, -1), "south", "north"))   # dehors ; le cote du mur ; le dehors
ARENE = (-316, -219, 25)   # le rond du geolier : on n'encombre pas son sol
def classes_():
    c = np.zeros(len(PAL), np.uint8)   # 1 libre, 2 pierre de fort, 3 autre chose de plein, 4 ce qu'on n'approche pas
    for v, n in enumerate(PAL):
        if v == 1 or "feuilles_tombees" in n or re.match("o:(lierre|grappe|liane)", n): c[v] = 1
        elif v > 1: c[v] = 2 if n in (PF, PFM, TAIL, SOMB) else 3 if re.match("o:(planches_miel|planches_sombres|ecorce_colosse\\w*|dallage_fort|roc_gris|roc_moussu|roc_sombre|mosaique_\\w+|pave_\\w+)$|o:poutre_", n) else 5 if re.match("o:(pierre_fort|pierre_fort_moussue|dallage_fort)_(dalle|escalier)|o:(herbe|touffe|fleurs|marguerites|gravats|rai_)|o:feuilles_", n) else 4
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
            est = lambda t, y: 0 <= t < larg and 0 < y < B.shape[2]-1 and lab[at(t)+(y,)] == m_
            mat = lambda t, y: PFM if B[at(t)+(y,)] == pid(PFM) or ha(.06) else PF
            cols = {}   # le bas de chaque colonne de mur, et jusqu'ou elle monte
            for t in range(larg):
                ys = np.flatnonzero(lab[at(t)] == m_)
                if len(ys): a = int(ys[0]); h = 1; cols[t] = (a, next((j for j in range(1, 60) if not est(t, a+j)), 60), bool(plein[at(t, 1)+(a-1,)]))
            dansrond = bool(rond[at(larg//2)]); base = min((c[0] for c in cols.values() if c[2]), default=min(c[0] for c in cols.values())); pil = []
            # --- les arcades aveugles : trois pas d'ouverture au fond sombre, des montants et un cintre de pierre claire ; une rangee au sol, une autre plus haut
            taille = lambda q=.8: TAIL if ha(q) else PF
            def arcade(t, y0, hh, au_sol):
                o3 = [(t+u, y0+j) for u in (-1, 0, 1) for j in range(hh)]; tour = [(t+u, y0+j) for u in (-2, 2) for j in range(hh)]+[(t+u, y0+hh) for u in (-1, 0, 1)]
                if not all(est(*q_) and not pris[at(q_[0])+(q_[1],)] and not pris[at(q_[0], 1)+(q_[1],)] for q_ in o3+tour) or not all(plein[at(q_[0], -1)+(q_[1],)] and not pris[at(q_[0], -1)+(q_[1],)] for q_ in o3): return False
                if not all(plein[at(t+u, 0)+(y0-1,)] for u in (-1, 0, 1)) or au_sol and not all(plein[at(t+u, 1)+(y0-1,)] for u in (-1, 0, 1)): return False
                for u, y in o3:
                    f = at(u, -1)+(y,); B[f] = pid(SOMB); pierre[f] = True; pris[f] = True
                    if y == y0+hh-1 and u != t: met(*at(u), y, esc(TAIL, {(1, 0): ("west", "east"), (0, 1): ("north", "south")}[(tx, tz)][int(u > t)], True))
                    else: met(*at(u), y, 1)
                    pris[at(u, 1)+(y,)] = True
                for u, y in tour: met(*at(u), y, taille(.86)) if ha(.93) else None; pris[at(u, 1)+(y,)] = True
                if au_sol: ha(.4) and met(*at(t+int(RM_.integers(-1, 2))), y0, f"o:gravats_{int(RM_.integers(1, 4))}[facing={dehors}]")
                else: [met(*at(t+u, 1), y0-1, esc(taille(), mur, True)) for u in (-2, -1, 0, 1, 2) if est(t+u, y0-1) and trois[at(t+u)+(y0-1,)] and ha(.85)]   # l'appui, qui deborde
                n["arcade"] += 1; return True
            if larg >= 5 and haut >= 6 and not dansrond:
                for y0, hh, q_ in ((base, 4, .9), (base+8, 4, .8), (base+15, 3, .6)):
                    t = int(RM_.integers(2, 5))
                    while t < larg-2: t += int(RM_.choice([4, 4, 5, 8])) if ha(q_) and arcade(t, y0, hh, y0 == base) else 1
            # --- les contreforts : les uns montent encore, les autres sont tombes
            if larg >= 5 and haut >= 5 and not dansrond:
                t = int(RM_.integers(0, 3))
                while t < larg:
                    c = cols.get(t); ok = c and c[2] and c[1] >= 5 and all(large[at(t)+(c[0]+j,)] and not air[at(t)+(c[0]+j,)] and B[at(t)+(c[0]+j,)] != 1 for j in range(4)) and not any(B[at(t+u)+(c[0]+j,)] == 1 and est(t+u, c[0]+j) and False for u in (-1, 1) for j in range(4))
                    if not ok or any(pris[at(t, 1)+(c[0]+j,)] and B[at(t)+(c[0]+j,)] == 1 for j in range(4)): t += 1; continue
                    a, h, _ = c; h = next((j for j in range(h) if not large[at(t)+(a+j,)] or B[at(t)+(a+j,)] == 1), h); plafond = bool(plein[at(t, 1)+(a+h,)]) and h <= 14; z_ = h if plafond and ha(.55) else int(min(h-1, max(4, h*RM_.uniform(.5, .98)))); z_ = min(z_, 17)
                    for j in range(z_): pris[at(t, 1)+(a+j,)] = False; met(*at(t, 1), a+j, taille(.66))
                    if z_ < h: pris[at(t, 1)+(a+z_,)] = False; met(*at(t, 1), a+z_, esc(TAIL, mur))
                    b_ = max(2, int(round(z_*RM_.uniform(.3, .55)))) if all(tres[at(t)+(a+j,)] for j in range(min(z_, 6))) and plein[at(t, 2)+(a-1,)] else 0
                    if b_:   # le gros pied du contrefort
                        for j in range(b_): met(*at(t, 2), a+j, taille(.5))
                        met(*at(t, 2), a+b_, esc(TAIL, mur))
                    pil.append((t, a, z_)); n["contrefort"] += 1; t += int(RM_.integers(4, 8))
            # --- le mur ondule : des pans avancent d'un bloc, d'autres s'enfoncent, leurs bords en biseau
            if larg >= 5 and haut >= 4:
                ys = np.arange(o_[2].start, o_[2].stop); tt, yy = np.meshgrid(np.arange(larg), ys, indexing="ij"); ab = i0*tx+k0*tz+m_*37
                g_ = .62*noise((tt+ab)/3.4, yy/2.6, 2464+dx+2*dz)+.38*noise((tt+ab)/1.9, yy/1.5, 2470+dx+2*dz); bas_ = np.array([cols[t][0] if t in cols else 999 for t in range(larg)])[:, None]; h_ = yy-bas_
                F_ = lab[o_][:, 0, :] == m_ if tx else lab[o_][0] == m_; sol_ = np.array([t in cols and cols[t][2] for t in range(larg)])[:, None]
                libre2 = np.array([[bool(large[at(t)+(int(y),)] or trois[at(t)+(int(y),)] and t in cols and y >= cols[t][0]+3) and not pris[at(t, 1)+(int(y),)] for y in ys] for t in range(larg)]); epais = np.array([[bool(plein[at(t, -1)+(int(y),)]) and not pris[at(t, -1)+(int(y),)] and not pris[at(t)+(int(y),)] and not pris[at(t, 1)+(int(y),)] for y in ys] for t in range(larg)])
                if not F_.any(): continue
                q1, q2, q3 = np.quantile(g_[F_], (.34, .50, .82))
                bo = F_ & libre2 & (g_+np.where(sol_, .34*np.exp(-np.maximum(h_, 0)/1.8), 0) > q2) & ((h_ > 3) if dansrond else True); bo = nd.binary_opening(bo, np.ones((2, 2))) if bo.any() else bo   # rien de moins de deux sur deux
                cr = F_ & epais & (g_ < q1) & (h_ >= 1) & ~bo; cr &= nd.binary_erosion(F_, [[0, 1, 0], [1, 1, 1], [0, 1, 0]]); cr = nd.binary_opening(cr, np.ones((2, 2))) if cr.any() else cr
                for t in range(larg):
                    for j, y in enumerate(map(int, ys)):
                        haut_ = lambda M: j+1 < len(ys) and M[t, j+1]; des_ = lambda M: j > 0 and M[t, j-1]
                        if bo[t, j]:
                            m = mat(t, y); pose_sol = plein[at(t, 1)+(y-1,)]
                            st = esc(m, mur) if not haut_(bo) and ha(.8) else esc(m, mur, True) if not des_(bo) and not pose_sol and ha(.8) else m; met(*at(t, 1), y, st) and n.__setitem__("bosse", n["bosse"]+1)
                        elif cr[t, j]:
                            f = at(t, -1)+(y,); m = mat(t, y); B[f] = pid(SOMB); pierre[f] = True; pris[f] = True
                            st = esc(m, mur) if not des_(cr) and ha(.75) else esc(m, mur, True) if not haut_(cr) and ha(.75) else 1; met(*at(t), y, st) and n.__setitem__("creux", n["creux"]+1)
                b2 = bo & (g_+np.where(sol_, .30*np.exp(-np.maximum(h_, 0)/1.5), 0) > q3) & np.array([[bool(tres[at(t)+(int(y),)]) and not pris[at(t, 2)+(int(y),)] for y in ys] for t in range(larg)]) & (not dansrond)   # et par endroits, de deux blocs
                b2 = nd.binary_opening(b2, np.ones((2, 2))) if b2.any() else b2
                for t, j in np.argwhere(b2):
                    y = int(ys[j]); m = mat(t, y); dedans = pid(m); des_ = j > 0 and b2[t, j-1]; haut_ = j+1 < len(ys) and b2[t, j+1]; B[at(t, 1)+(y,)] = dedans
                    met(*at(t, 2), y, esc(m, mur) if not haut_ and ha(.8) else esc(m, mur, True) if not des_ and not plein[at(t, 2)+(y-1,)] and ha(.8) else m) and n.__setitem__("bosse", n["bosse"]+1)
            # --- les corniches : un cordon de pierre claire sur ses corbeaux, a six pas du sol ; deux autres plus haut ; il en manque des bouts
            if larg >= 3:
                trou = np.array([hsh(np.array(i0+t//3+7*k0), np.array(m_), 2462+(dx+2*dz)) for t in range(larg)], float)
                for rang, y in enumerate((base+6, base+13, base+20)):
                    for t in range(larg):
                        if y+1 >= B.shape[2] or not est(t, y) or not est(t, y-1) or not trois[at(t)+(y,)] or trou[t] > (.84, .74, .6)[rang] or B[at(t)+(y,)] == 1: continue
                        p_ = at(t, 1)+(y,); d_ = at(t, 2)+(y,)
                        if B[p_] > 1 and pris[p_]:   # elle fait le tour de ce qui avance deja
                            if air[d_] and not pris[d_] and tres[at(t)+(y,)]: met(*at(t, 2), y, esc(TAIL, mur, True))
                            continue
                        pris[p_] = False
                        if rang == 0 and larg >= 5:
                            met(*p_, taille(.9) if ha(.8) else esc(TAIL, mur)) and n.__setitem__("corniche", n["corniche"]+1); q_ = at(t, 1)+(y-1,); (t+i0+k0) % 2 == 0 and trois[at(t)+(y-1,)] and B[at(t)+(y-1,)] != 1 and met(*q_, esc(TAIL, mur, True))
                        else: met(*p_, esc(TAIL, mur, True)) and n.__setitem__("corniche", n["corniche"]+1)
            # --- le pied du mur, qui deborde, ronge par endroits
            if larg >= 3 and not dansrond:
                for t, (a, h, sol_) in cols.items():
                    if not sol_ or h < 3 or not large[at(t)+(a,)] or pris[at(t)+(a,)] and B[at(t)+(a,)] == 1: continue
                    r_ = float(hsh(np.array(i0+t//2), np.array(k0+m_), 2463)); m = taille(.45) if ha(.8) else mat(t, a)
                    if r_ < .70: met(*at(t, 1), a, esc(m, mur)) and n.__setitem__("pied", n["pied"]+1)
                    elif r_ < .82: met(*at(t, 1), a, dal(m))
            # --- des pierres qui sortent, d'autres qui manquent
            for t, (a, h, _) in cols.items():
                for y in range(a+(5 if dansrond else 2), a+h):
                    r_ = RM_.random(); p_ = at(t, 1)+(y,); w_ = at(t)+(y,)
                    if r_ < .045 and trois[w_] and not pris[p_]: m = mat(t, y); met(*p_, [dal(m), dal(m, True), esc(m, mur, True), esc(m, mur)][int(RM_.integers(4))]) and n.__setitem__("sortie", n["sortie"]+1)
                    elif .045 <= r_ < .10 and not pris[w_] and not pris[p_] and plein[at(t, -1)+(y,)] and B[p_] <= 1:
                        f = at(t, -1)+(y,); m = mat(t, y); pierre[f] or C[f] == 3 or (B.__setitem__(f, pid(PF)), pierre.__setitem__(f, True)); pris[f] = True; met(*w_, esc(m, mur, ha(.5))) and n.__setitem__("manque", n["manque"]+1)
        m_ = pierre_0 & np.roll(air_0, (-dx, -dz), (0, 1)) & bord; t_ = (B != avant_) | (np.roll(B, (-dx, -dz), (0, 1)) != np.roll(avant_, (-dx, -dz), (0, 1))); print("  vers", dehors, "a nu", int(m_.sum()), "pres d'un objet", int((m_ & va_(loin, dx, dz)).sum()), "assez degagees", int((m_ & face).sum()), int((m_ & large).sum()), "travaillees", int((m_ & t_).sum()))
    return n
def sur_l_eau():
    """Un rai de lumiere qui touche l'eau y fait des trous (ses voiles cachent la surface) : il s'eteint un bloc au-dessus."""
    b = np.array([n.startswith("o:rai_lumiere") for n in PAL])
    for i, k, y in np.argwhere(b[V[-346-X0:-286-X0+1, -246-Z0:-92-Z0+1, 60:110]]):
        q = (i-346-X0, k-246-Z0, y+60)
        if PAL[V[q[0], q[1], q[2]-1]] == "water" and b[V[q[0], q[1], q[2]+1]]: V[q[0], q[1], q[2]+1] = pid("o:rai_lumiere_bas"); V[q] = 1
def tout(): sur_l_eau(); print("murs : prison", zone(-346, -286, -246, -92, 60, 110)); print("murs : chateau", zone(250, 396, -398, -280, 90, 140))
