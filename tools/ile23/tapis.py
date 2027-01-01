"""Le vieux tapis rouge des deux ruines : l'allee et l'estrade du trone au vieux chateau, l'estrade de l'arene a la prison. Repaires.py dit ou il y avait du tapis ; ici on le repose, use par plaques (et plus case par case),
puis chaque morceau prend la dechirure qui va avec ses voisins. Passe apres les squelettes (morts.py)."""
import re; import numpy as np
from flore import *
RETOUCHES = []   # (x, y, z, etat) : pour les mondes commences avant (world/Morts.java)
nom_ = lambda i, k, y: PAL[int(V[i, k, y])]
def tout():
    for zone, (x0, x1, z0, z1, y0, y1) in dict(chateau=(330, 384, -378, -318, 100, 112), prison=(-330, -302, -238, -224, 70, 78)).items():
        s = (slice(x0-X0, x1-X0+1), slice(z0-Z0, z1-Z0+1), slice(y0, y1+1)); ids = [i for i, n in enumerate(PAL) if n.startswith("o:tapis_fort_")]; mar = [i for i, n in enumerate(PAL) if n.startswith("o:marche_tapis_")]
        C_ = np.argwhere(np.isin(V[s], ids))+(s[0].start, s[1].start, y0); M_ = np.argwhere(np.isin(V[s], mar))+(s[0].start, s[1].start, y0); tous = np.concatenate([C_, M_]); a0, a1 = tous[:, 0].min(), tous[:, 0].max(); avant = {tuple(map(int, c)) for c in C_}; la = set()
        for y in sorted({c[2] for c in avant}):
            L = [c for c in avant if c[2] == y]; k0, k1 = min(c[1] for c in L), max(c[1] for c in L)
            for i in range(a0, a1+1):
                for k in range(k0, k1+1):
                    n = nom_(i, k, y); libre = n in ("air",) or n.startswith("o:tapis_fort_") or "feuilles_sol" in n or n.startswith("o:feuilles_tombees")
                    if not libre and not re.match("o:(squelette_|serrure_)", n): continue
                    use = 0. if k1-k0 < 9 else np.clip((k-k0)/(k1-k0), 0, 1); b = .62*float(vbruit(i, k, 2.6))+.38*float(vbruit(i+40, k, 1.5))   # l'allee est plus mangee vers la porte
                    if b < .86-.50*use**1.5 or re.match("o:(squelette_|serrure_)", n) and (i, k, y) in avant: la.add((i, k, y))
        for _ in range(3): la = {c for c in la if sum((c[0]+p, c[1]+q, c[2]) in la for p, q in ((1, 0), (-1, 0), (0, 1), (0, -1))) >= 2 or not libre_(c)}   # pas de miettes isolees
        m = {tuple(map(int, c)) for c in M_}; v = lambda i, k, y: (i, k, y) in la or (i, k, y) in m or (i, k, y-1) in m; compte = 0
        for i, k, y in avant-la:
            if nom_(i, k, y).startswith("o:tapis_fort_"): V[i, k, y] = 1; RETOUCHES.append((i+X0, y, k+Z0, "air"))
        for i, k, y in sorted(la):
            n = nom_(i, k, y)
            if n.startswith("o:squelette_"): V[i, k, y] = pid(n.replace("tapis=false", "tapis=true")); continue
            if n.startswith("o:serrure_"): continue
            N, E, S, W = v(i, k-1, y), v(i+1, k, y), v(i, k+1, y), v(i-1, k, y); g = float(hsh(np.array(i), np.array(k), 171)); R4 = ("north", "east", "south", "west")
            if i in (a0, a1): e = i == a1; d, f, g_ = (S, W, N) if e else (N, E, S); q = f"b{(not d)*1+(not f)*2+(not g_)*4}"; t = f"o:tapis_use_{q}[facing={'east' if e else 'west'}]"   # vu du bord : a sa droite, derriere, a sa gauche
            else:
                B = [not N, not E, not S, not W]; c = sum(B)
                if c == 0: q, r = ("ct" if g < .10 else "ctt" if g < .16 else "c"), int(g*1e3) % 4
                elif c == 1: q, r = "c1", B.index(True)
                elif c == 2 and (B[0] and B[2] or B[1] and B[3]): q, r = "c2o", 0 if B[0] else 1
                elif c == 2: q, r = "c2", next(j for j in range(4) if B[j] and B[(j+1) % 4])
                elif c == 3: q, r = "c3", next(j for j in range(4) if not B[(j+2) % 4])
                else: q, r = "c4", 0
                t = f"o:tapis_use_{q}[facing={R4[r]}]"
            V[i, k, y] = pid(t); RETOUCHES.append((i+X0, y, k+Z0, t)); compte += 1
        for i, k, y in sorted(m):   # les marches : elles montent vers le nord, la bande ecrue dehors
            g = float(hsh(np.array(i+9), np.array(k+9), 172)); q = ("gauche" if i == a1 else "droite" if i == a0 else "milieu"); q = q+("_t" if g < .16 else "") if q != "milieu" else "trouee" if g < .14 else "trouee_b" if g < .30 else q; t = f"o:marche_tapis_{q}[facing=south]"; assert "facing=south" in nom_(i, k, y), nom_(i, k, y); V[i, k, y] = pid(t); RETOUCHES.append((i+X0, y, k+Z0, t))
        print("tapis", zone, ":", len(avant), "cases avant,", compte, "apres,", len(m), "marches")
def libre_(c): return not nom_(*c).startswith(("o:squelette_", "o:serrure_"))
def vbruit(i, k, e):
    a, b = i/e, k/e; i0, k0 = int(np.floor(a)), int(np.floor(b)); f, g = a-i0, b-k0; f, g = f*f*(3-2*f), g*g*(3-2*g); h = lambda p, q: float(hsh(np.array(p), np.array(q), 173)); return (h(i0, k0)*(1-f)+h(i0+1, k0)*f)*(1-g)+(h(i0, k0+1)*(1-f)+h(i0+1, k0+1)*f)*g
