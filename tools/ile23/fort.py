"""La ville forte de l'ile d'automne : l'enceinte et ses six tours, la porte au pont-levis, le donjon sur sa terrasse, la place, les rues et le jardin au grand arbre."""
from lieux import *
def enceinte():
    """Les murs suivent le polygone FORT : pierre moussue, poteaux sombres, creneaux, chemin de ronde a garde-corps de bois, bannieres et lierre jaune."""
    m = (dp > -1.5) & (dp < 3); ext = m & (dp >= 1.6); it = m & (dp <= -.5); pf = pid(PF); ii, kk = np.nonzero(m); USED[(dp > -3) & (dp < 6)] = True; U[(dp > .5) & (dp < 3.2)] = pf; T[m] = pf; hm = YF+8; rail = pid(BAR)
    for i, k in zip(ii, kk):
        V[i, k, YF+1:hm+1] = pf
        if ext[i, k]: V[i, k, hm+1] = pf; ((i//2+k//2) % 2 == 0 if True else 0) and V[i, k].__setitem__(hm+2, pf)
        elif it[i, k]: V[i, k, hm+1] = rail
        else: V[i, k, hm] = pid(DF)
    # sur chaque pan : poteaux, bannieres, lierre, lanternes ; dedans un bardage de poteaux
    for (a, b), (c, d) in zip(FORT, FORT[1:]+FORT[:1]):
        L = np.hypot(c-a, d-b); ux, uz = (c-a)/L, (d-b)/L; nx, nz = -uz, ux
        if (a+nx*5) ** 2+(b+nz*5) ** 2 < a*a+b*b: nx, nz = -nx, -nz
        f = ("east" if nx > 0 else "west") if abs(nx) > abs(nz) else ("south" if nz > 0 else "north")
        for q in range(8, int(L)-6, 8):
            x, z = a+ux*q, b+uz*q
            if abs(x) < 20 and z > 100: continue
            for t in np.arange(5.5, 0, -.25):   # le parement exterieur
                i, k = I(x+nx*t, z+nz*t)
                if m[i, k]: break
            j0 = int(H[I(x+nx*(t+1.2), z+nz*(t+1.2))]); e, g = COTE[{"north": "n", "south": "s", "east": "e", "west": "w"}[f]][:2]; i, k = i+e, k+g; V[i, k, max(j0+1, 58):hm+1] = pid(po()); V[i, k, hm+1] = pid(PF); P_ = P(i+X0, 0, k+Z0)
            if (q//8) % 2 == 0: ax = (1, 0) if f in ("north", "south") else (0, 1); [V.__setitem__((i+ax[0]*s, k+ax[1]*s, hm-j), pid(f"o:ban_rayee_0{j-1}[facing={f}]")) for s in (3,) for j in (1, 2, 3) if V[i+ax[0]*s, k+ax[1]*s, hm-j] <= 1]
            else: V[i, k, hm-2] = V[i, k, hm-2]; V[i+e, k+g, hm-3] = pid(f"{LAM}[facing={f}]")
    r = np.argwhere(m & (rnd < .30))
    for i, k in r:   # le lierre
        for f, (dx, dz) in D4.items():
            a, b = i+dx, k+dz
            if not m[a, b] and V[a, b, hm-1] == 0 and dp[a, b] > 2.5: h = int(RK.integers(3, 13)); [V.__setitem__((a, b, hm-j), pid(f"o:{('liane_or' if j < h-1 else 'liane_or_bout') if (a+b)//6 % 3 == 0 else ('lierre_dore_long' if j < h-1 else 'lierre_dore')}[facing={f}]")) for j in range(h) if V[a, b, hm-j] == 0 and hm-j > H[a, b]]; break
    # les tours des angles, et des escaliers de pierre pour monter au chemin de ronde
    for n, ((x, z), c) in enumerate(zip(FORT, "nnweew" if 0 else ("n", "n", "w", "s", "s", "e"))):
        p = P(x, YF, z); r = 4 if n in (0, 1, 3, 4) else 3; y1 = 16 if r == 4 else 12; tour_pierre(p, 0, 0, 0, y1, r, c, "tour "+["sud-ouest", "sud-est", "est", "nord-est", "nord-ouest", "ouest"][n]); s = 1 if x > 0 else -1
        p.box(-r, -22, -r, r, 0, r, PF); p.box(-r+1, 0, -r+1, r-1, 0, r-1, DF); e = {"n": (0, -1), "s": (0, 1), "w": (-1, 0), "e": (1, 0)}[c]
        t = 0; a, b = x+e[0]*(r+1), z+e[1]*(r+1)   # le passage de la porte jusqu'a la ville, a travers l'epaisseur du mur
        while t < 30 and dp[I(a, b)] > -4: [V.__setitem__((I(a+u, b+v)[0], I(a+u, b+v)[1], slice(YF+1, YF+4)), 1) for u in (-1, 0, 1) for v in (-1, 0, 1) if max(abs(round(a+u)-x), abs(round(b+v)-z)) > r and dp[I(a+u, b+v)] < 1]; L = np.hypot(a, b-20); a -= a/L; b -= (b-20)/L; t += 1
        if n in (0, 1): [p.set(s*a, y1+2, 4+0, ob("canon", "south")) for a in (0,)]; drap(p, -4 if s < 0 else 4, 5, 5, "south", "ban_rayee", 1, 3); drap(p, 0, 7, 5, "south", "ban_roue", 2, 4)
        if n in (3, 4): q_ = next(((a, b) for a, b in ((s*2, -1), (s*2, 1), (s*2, 0), (0, -2), (0, 2), (-s*2, 0)) if all(p.get(a+u, y1+1, b+v) in (pid(PM),) for u in (-1, 0, 1) for v in (-1, 0, 1))), None); q_ and p.set(q_[0], y1+2, q_[1], ob("longue_vue_rempart", "east" if s > 0 else "west"))
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):   # des portes sur le chemin de ronde
            a, b = dx*r, dz*r; i, k = I(x+dx*(r+1), z+dz*(r+1))
            if m[i, k] and abs(dp[i, k]-.5) < 1.6: p.box(a, 9, b, a, 10, b, "air"); p.set(a, 11, b, PF)
    for x, z, d in ((-40, 118, "e"), (40, 118, "w"), (-60, -84, "e"), (60, -84, "w")):
        p = P(x, YF, z+1 if z > 0 else z-1); dx = COTE[d][0]
        for k in range(8): [(p.set(dx*k, 1+k, b, esc(PF, COTE[d][2])), p.box(dx*k, 1, b, dx*k, k, b, PF), p.box(dx*k, 2+k, b, dx*k, 6+k, b, "air")) for b in ((4, 5) if z > 0 else (-4, -5))]
        for k in (8, 9): [(p.set(dx*k, 8, b, DF), p.box(dx*k, 1, b, dx*k, 7, b, PF), p.box(dx*k, 9, b, dx*k, 12, b, "air")) for b in ((4, 5, 6) if z > 0 else (-4, -5, -6))]
        USED[p.rect(min(0, dx*9), -6, max(0, dx*9), 6)] = True
def porte_ville():
    """Le chatelet : la grande arche et sa herse, le pont-levis et ses chaines, la maison a pignon au-dessus, deux grandes bannieres."""
    p = P(0, YF, 129, 2); G = PF; p.box(-15, -18, 0, 15, 11, 12, G); p.box(-4, 1, -1, 4, 5, 12, "air"); p.box(-4, 0, -2, 4, 0, 12, "o:pave_feuilles")
    for a in range(-5, 6):
        h = int(round(5+4*np.sqrt(max(0, 1-(a/5.4)**2)))); p.box(a, 5, 0, a, h, 12, "air") if abs(a) < 5 else None
    [p.set(s*4, y, b, esc(G, "east" if s > 0 else "west", True)) for s in (-1, 1) for y in (7,) for b in range(0, 13)]
    for a in range(-6, 7): h = int(round(6+4*np.sqrt(max(0, 1-(a/6.6)**2)))); abs(a) < 7 and p.set(a, h, -1, G); abs(a) in (5, 6) and p.box(a, -4, -1, a, h, -1, G)
    [p.set(a, y, 2, ob("herse")) for a in range(-4, 5) for y in range(7, 10) if p.get(a, y, 2) <= 1]; [p.set(a, 6, 2, ob("herse_pointes")) for a in range(-4, 5) if p.get(a, 6, 2) <= 1]
    [p.box(a, -14, -1, a, 11, -1, po()) for a in (-15, -8, 8, 15)]; [drap(p, a, 4, -1, "north", "ban_roue", 2, 4) for a in (-12, 11)] if 0 else [drap(p, a, 4, -1, "north", "ban_roue", 2, 4) for a in (-12, 11)]; [p.set(s*a, y, -2 if a in (8,) else -1, LAM+"[facing=north]") for s in (-1, 1) for a, y in ((8, 5), (13, 9))]
    # les creneaux et la maison
    [p.set(a, 12, b, G) for a in range(-15, 16) for b in (0, 12) if a % 2]; [p.set(s*15, 12, b, G) for s in (-1, 1) for b in range(0, 13, 2)]; Q = p.sub(0, 11, 1); M = Maison(Q, -7, -2, 7, 10, 0, (5,), sol=PM, mur=TC); [Q.box(a, -1, -2, a, -1, -2, po("z")) for a in range(-7, 8, 2)]; Q.box(-7, 0, -2, 7, 0, -1, PM); t = M.toit("z"); M.fen("n", -2, 0, 5, 3); [M.lampe("n", s*5, 3) for s in (-1, 1)]; mat(Q, 0, t+1, -2, 5, False); M.porte("e", 4, lampes=False); M.porte("w", 4, lampes=False)
    q = Piece(Q, -6, -1, 6, 9, 0, 5, [("e", 4), ("w", 4)]); i_caserne(q, "s", "n"); q.p.set(0, 1, 2, ob("grande_roue", "north")) if 0 else None; piece("chatelet", Q, 0, 1, 4, 3); [Q.box(s*8, 1, 3, s*8, 3, 6, "air") for s in (-1, 1)]
    # le chemin de ronde passe devant les portes de la maison
    [p.box(s*8, 12, 3, s*15, 13, 8, "air") for s in (-1, 1)]; [(p.box(s*a, 9, 3, s*a, 13, 5, "air") if a > 15 else None) for s in (-1, 1) for a in (16, 17)]
    for s in (-1, 1):
        for k in range(3): [p.set(s*(16+k), 11-k, b, esc(G, "west" if s > 0 else "east") if 0 else esc(G, "east" if s < 0 else "west")) for b in (3, 4)]; [p.box(s*(16+k), 9, b, s*(16+k), 10-k, b, G) for b in (3, 4)]; [p.box(s*(16+k), 12-k, b, s*(16+k), 15, b, "air") for b in (3, 4)]
    # le pont-levis : des douves a la porte
    p.box(-4, 0, -20, 4, 0, -2, PM); [p.set(a, 0, b, po("x")) for b in range(-20, -1, 5) for a in range(-4, 5)]; [p.set(s*5, 0, b, PS) for s in (-1, 1) for b in range(-20, -1)]; [p.box(s*5, 1, b, s*5, 1, b, "dark_oak_fence") for s in (-1, 1) for b in range(-19, -9)]; p.box(-5, 1, -20, 5, 5, -2, "air") if 0 else None
    for s in (-1, 1):
        for k in range(8): p.set(s*4 if 0 else s*5, 1+k, -9+k, ob("chaine_pont", "north" if 0 else "south"))
        for b in (-21,): p.box(s*6, -10, b, s*6, 2, b, G); p.set(s*6, 3, b, LAN)
        p.box(s*6, -16, -2, s*6, 1, -2, G); p.set(s*6, 2, -2, LAN)
    USED[p.rect(-16, -22, 16, 13)] = True; q = p.rect(-5, -21, 5, -2); ENJAMBE[q] = True; solide(P(0, YF, 152), -6, -2, 6, 14)
ENJAMBE = np.zeros((N, N), bool)   # la ou un tablier passe au-dessus du sol
def donjon():
    """La terrasse aux arcades, le grand escalier, et le donjon : base de pierre, etages de bois, trois toits d'or qui s'empilent, la grue et le grand pavillon."""
    x0, z0, x1, z1 = DONJON; s_ = (slice(x0-X0, x1+1-X0), slice(z0-Z0, z1+1-Z0)); USED[slice(x0-3-X0, x1+4-X0), slice(z0-3-Z0, z1+4-Z0)] = True; U[s_] = pid(PF); T[s_] = np.where(rnd[s_] < .6, pid(DF), pid("o:pave_feuilles")); p = P(0, YD, z1, 2)   # b s'enfonce vers le nord, la facade regarde le sud
    for a in range(x0, x1+1):   # le parapet et les contreforts
        if abs(a) > 6: p.set(a, 1, 0, PF); (a % 2 == 0) and p.set(a, 2, 0, PF)
        p.set(a, 1, z1-z0, PF); a % 2 == 0 and p.set(a, 2, z1-z0, PF)
    for b in range(0, z1-z0+1):
        for a in (x0, x1): (b not in (18, 19, 20) or a != -52) and p.set(a, 1, b, PF); b % 2 == 0 and b not in (18, 19, 20) and p.set(a, 2, b, PF)
    for a in range(-48, 49, 8):
        if abs(a) > 8: p.box(a, -13, -1, a, 0, -1, po()); (a//8) % 2 and drap(p, a+4, -6, -1, "north", "ban_rayee", 1, 3); p.set(a, 1, -1, PF); p.set(a, 2, -1, LAN)
    # des celliers voutes sous la terrasse
    for s in (-1, 1):
        for c in (14, 24, 34):
            a = s*c; p.box(a-2, -13, 0, a+2, -10, 9, "air"); p.box(a-2, -14, 0, a+2, -14, 9, "o:pave_automne"); [p.set(a+i, -10, 0, esc(PF, f, True)) for i, f in ((-2, "west"), (2, "east"))]; p.murs(a-3, -14, -0, a+3, -9, 10, PF) if 0 else None; p.set(a, -10, 5, LAP); [p.set(a+i, -13+j, 9, ob(tire(["tonneau_couche", "tonneau_fort", "caisse_fort", "tonneau_couche"]))) for i in range(-2, 3) for j in (0, 1) if ha(.8)]; [p.set(a+i, -13, 4+k, ob(tire(["caisse_fort", "tonneau_fort", "cageot_pommes", "sacs_farine"]))) for i in (-2, 2) for k in (0, 1, 3) if ha(.7)]
    # l'escalier d'honneur : une volee droite, un palier, puis deux bras
    degres(p, -5, 5, 0, -1, 1, PF, 14) if 0 else None
    for k in range(14):
        for a in range(-5, 6): p.set(a, -k, -1-k, esc(PF, "south")); p.box(a, -13, -1-k, a, -k-1, -1-k, PF); p.box(a, 1-k, -1-k, a, 5, -1-k, "air")
        for a in (-6, 6): p.box(a, -13, -1-k, a, 1-k, -1-k, PF); k % 4 == 1 and (p.set(a, 2-k, -1-k, PF), p.set(a, 3-k, -1-k, LAN))
    USED[p.rect(-7, -16, 7, 0)] = True; p.box(-5, 1, 0, 5, 3, 0, "air")
    # le donjon
    D = p.sub(0, 0, 14); W = 14; D.box(-W, 0, 0, W, 0, 26, PF); M = Maison(D, -W, 0, W, 26, 1, (10, 5), pierre=1, sol="o:pave_feuilles"); yt = M.yt
    [D.box(a, 1, -1, a, 16, -1, po()) for a in (-W, -8, 8, W)]; [D.box(s*(W+1), 1, b, s*(W+1), 16, b, po()) for s in (-1, 1) for b in (4, 12, 20)]; drap(D, -5, 5, -1, "north", "ban_roue", 2, 4) if 0 else None; M.porte("n", 0, double=True); degres(D, -2, 3, 1, -1); [M.fen("n", a, 0, 2, 3, dy=5, volets=False, fleurs=False) for a in (-11, 10)]; [M.fen("n", a, 0, 2, 3, dy=1, volets=False, fleurs=False) for a in (-11, 10)]; [drap(D, a, 4, -1, "north", "ban_roue", 2, 4) for a in (-6, 5)]; [M.fen("n", a, 1, 2, 2) for a in (-11, -5, 0, 4, 9)]; [M.fen(c, b, e, 2, 3 if e == 0 else 2, dy=5 if e == 0 else 1, fleurs=e > 0, volets=e > 0) for c in "ew" for b in (7, 15) for e in (0, 1)]; [M.fen("s", a, 0, 2, 3, dy=5, volets=False, fleurs=False) for a in (-9, 8)]
    for s in (-1, 1):   # la salle est lambrissee : bois sombre en bas, platre creme entre les poteaux en haut
        D.box(s*13, 2, 1, s*13, 5, 25, LS); D.box(s*13, 6, 1, s*13, 6, 25, po("z")); D.box(s*13, 7, 1, s*13, 10, 25, TC); [D.box(s*13, 2, b, s*13, 10, b, po()) for b in (1, 5, 10, 14, 18, 22, 25)]; [D.box(s*13, 7, b, s*13, 9, b+1, "air") for b in (7, 15)]
    # la galerie de bois sous le premier toit
    D.box(-W-2, yt, -2, W+2, yt, 28, PM); D.murs(-W-2, yt, -2, W+2, yt, 28, po("x")); [D.box(s*(W+2), yt, -1, s*(W+2), yt, 27, po("z")) for s in (-1, 1)]; D.murs(-W-2, yt+1, -2, W+2, yt+1, 28, BAR); [(D.set(a, yt+1, b, po()), D.set(a, yt+2, b, LAN)) for a in (-W-2, -5, 5, W+2) for b in (-2, 28)]; [(D.set(s*(W+2), yt+1, b, po()), D.set(s*(W+2), yt+2, b, LAN)) for s in (-1, 1) for b in (6, 13, 20)]; [D.set(a, yt-1, -1, ob("console_bois")) for a in range(-W, W+1, 3)]
    M2 = Maison(D, -10, 3, 10, 23, yt, (6,), sol=PM); [M2.fen("n", a, 0, 2, 2) for a in (-8, 7)]; M2.porte("n", 0, double=True); [M2.fen(c, b, 0) for c in "ew" for b in (7, 17)]; t2 = croupe(D, -10, 3, 10, 23, yt+7, ov=1, coupe=6); drap(D, -5, yt+1, 2, "north", "ban_rayee", 1, 3) if 0 else [drap(D, a, yt+2, 2, "north", "ban_rayee", 1, 3) for a in (-4, 5)]
    M3 = Maison(D, -5, 8, 5, 18, t2, (6,), sol=PM); [M3.fen(c, u, 0, 2, 2) for c, L in (("n", (-3, 2)), ("s", (-3, 2)), ("e", (10, 15)), ("w", (10, 15))) for u in L]; D.murs(-7, t2, 6, 7, t2, 20, PS); D.murs(-6, t2, 7, 6, t2, 19, PM); D.murs(-7, t2+1, 6, 7, t2+1, 20, BAR); [D.set(a, t2+2, b, LAN) for a in (-7, 7) for b in (6, 20)]; [D.set(a, t2+1, b, po()) for a in (-7, 7) for b in (6, 20)]; M3.porte("n", 0, lampes=True); t3 = croupe(D, -5, 8, 5, 18, t2+7, ov=2); mat(D, 0, t3, 13, 9); [D.set(s*7, t2+7, 13, "o:poteau_fin[facing=north]") for s in ()]
    # la grande salle, sa mezzanine, la cheminee, la table des cartes
    q = Piece(D, -12, 1, 12, 25, 1, 10, [("n", 0), ("n", 1)], [(a, b) for a in range(-12, 13) for b in (24, 25)]); DD = D
    for b in range(1, 26): [DD.set(s*a, 6, b, PM) for s in (-1, 1) for a in (10, 11, 12)]; [DD.set(s*10, 7, b, "spruce_fence") for s in (-1, 1)] if b < 22 else None
    [DD.set(a, 6, b, PM) for a in range(-12, 13) for b in (22, 23, 24, 25)]; [DD.set(a, 7, 22, "spruce_fence") for a in range(-9, 10)]; [DD.box(s*10, 1, b, s*10, 10, b, po()) for s in (-1, 1) for b in (1, 8, 15, 22)]; [DD.set(s*10, 6, b, po("z")) for s in (-1, 1) for b in range(1, 26) if DD.get(s*10, 6, b) == pid(PM)]
    for k in range(5): [(DD.set(a, 2+k, 12+k if 0 else 16+k, esc(PM, "south")), k > 0 and DD.box(a, 2, 16+k, a, 1+k, 16+k, PS), DD.box(a, 3+k, 16+k, a, 8+k if k < 3 else 10, 16+k, "air")) for a in (11, 12)]
    [DD.box(a, 6, b, a, 6, b, "air") for a in (11, 12) for b in range(16, 20)]; [DD.box(10, 7, b, 10, 7, b, "spruce_fence") for b in range(16, 22)]; [DD.set(a, 7, 15, "spruce_fence") for a in (11, 12)]
    grande_table(D, -3, 10, 3, 2); q.tapis(-6, 7, 6, 13); q2 = Piece(D, -9, 1, 9, 21, 1, 10, [("n", 0), ("n", 1)]); DD.box(-9, 2, 22, 9, 5, 22, PS); [DD.box(a, 2, 22, a, 5, 22, po()) for a in (-9, -5, 5, 9)]; q2.foyer("s", -2, 4, None, 5); [DD.set(a, 4, 21, ob(n)) for a, n in ()]; DD.set(0, 8, 21, ob("grande_roue")); [drap(DD, a, 7, 21, "north", "ban_cerf", 2, 3) for a in (-7, 6)]; [q2.m("s", u, "etagere_livres_fort", j, 0, False) or DD.set(u, 1+j, 21, ob("etagere_livres_fort")) for u in (-8, -7, 7, 8) for j in (1, 2, 3)]; [DD.set(s*8, 2, 3, "o:table_fort[facing=north]") for s in (-1, 1)]; DD.set(-8, 3, 3, ob("sphere_armillaire")); DD.set(8, 3, 3, ob("globe_fort")); [DD.set(0, 9, b, ob("lustre_roue")) for b in (6, 14)]; [DD.set(0, 10, b, "chain[axis=y]") for b in (6, 14)]; [DD.box(-9, 10, b, 9, 10, b, po("x")) for b in (5, 11, 17)]; [DD.set(s*9, 4, b, LAM+f"[facing={'west' if s > 0 else 'east'}]") for s in (-1, 1) for b in (8, 15)]
    [DD.set(s*12, 2, b, ob(tire(["armure", "caisse_fort", "tonneau_fort", "etagere_livres_fort", "ratelier_lances"]), "west" if s > 0 else "east")) for s in (-1, 1) for b in (3, 5, 7, 10, 12)]; [DD.set(-12, 7, b, ob(tire(["etagere_livres_fort", "coffre_tresor", "etagere_haute", "caisse_fort"]), "east")) for b in range(3, 21, 2)]; [DD.set(12, 7, b, ob(tire(["etagere_livres_fort", "etagere_haute", "caisse_fort"]), "west")) for b in range(3, 14, 2)]; piece("donjon salle", D, 0, 2, 5, 3); piece("donjon mezzanine", D, 0, 7, 24, 3); D.box(10, 0, 3, 12, 0, 3, DF) if 0 else None
    # la mezzanine monte a l'etage, puis a la galerie et au belvedere
    for k in range(5): [(DD.set(-9+k, 7+k, b, esc(PM, "east")), k > 0 and DD.box(-9+k, 7, b, -9+k, 6+k, b, PS), DD.box(-9+k, 8+k, b, -9+k, 12+k if k < 3 else 13, b, "air")) for b in (25,)]
    [DD.box(a, 11, b, a, 11, b, "air") for a in range(-9, -5) for b in (25,)]; [DD.set(a, 12, 24, BAR) for a in range(-10, -5)]
    q = Piece(D, -12, 1, 12, 25, 11, 5, [], [(a, b) for a in range(-12, 13) for b in (24, 25)]+[(a, b) for a in range(-12, -3) for b in (23,)]); DD.box(-1, 12, 1, -1, 15, 22, TC) if 0 else None; DD.box(-12, 12, 12, 12, 15, 12, TC); [DD.box(a, 12, 12, a+1, 13, 12, "air") for a in (-7, 6)]; DD.box(0, 12, 1, 0, 15, 11, TC); i_carto(Piece(D, 1, 1, 12, 11, 11, 5, [("s", 6)]), "n"); i_chambre(Piece(D, -12, 1, -1, 11, 11, 5, [("s", -7)]), "n"); q3 = Piece(D, -12, 13, 12, 22, 11, 5, [("n", -7), ("n", 6)]); q3.suite("e", ["ratelier_lances", "armure", None, "armure", "ratelier_lances", "coffre_tresor"]); q3.suite("w", ["bureau_fort", "etagere_livres_fort", None, "commode"]); q3.poutres(5); [DD.set(a, 12, 17, ob("table_chemin")) for a in (0, 1, 2)]; [DD.set(a, 12, 17+k, ob("banc_fort")) for a in (0, 1, 2) for k in (-1, 1)]; [DD.set(a, 13, 17, ob(n)) for a, n in ((0, "repas"), (1, "bougies"), (2, "chopes_biere"))]; piece("donjon etage", D, -4, 12, 18, 3); piece("donjon cartographe", D, 6, 12, 8, 3); piece("donjon chambre", D, -6, 12, 8, 3)
    for k in range(5): [(DD.set(11-k, 12+k, b, esc(PM, "west")), k > 0 and DD.box(11-k, 12, b, 11-k, 11+k, b, PS), DD.box(11-k, 13+k, b, 11-k, 18, b, "air")) for b in (24, 25)]
    [DD.set(a, yt, b, "air") for a in range(8, 12) for b in (24, 25)]; [DD.set(7, yt, b, esc(PM, "west")) for b in (24, 25)]; [DD.set(a, yt+1, 26, BAR) for a in range(7, 13)]; [DD.set(12, yt+1, b, BAR) for b in (24, 25)]
    q = Piece(D, -9, 4, 9, 22, yt, 6, [("n", 0), ("n", 1)], [(a, b) for a in (8, 9) for b in range(12, 23)]); [M2.p.box(9, yt+1+k, 13+k, 9, yt+1+k, 13+k, esc(PM, "south")) for k in range(0)]; i_caserne(q, "ws", "n"); [DD.set(9, y, 13, "ladder[facing=west]") for y in range(yt+1, t2+0)]; M2.porte("e", 13, lampes=False) if 0 else None; piece("donjon galerie", D, 0, yt+1, 0, 3); piece("donjon salle haute", D, 0, yt+1, 6, 3)
    [DD.set(4, y, 16, "ladder[facing=west]") for y in range(yt+1, t2+1)]; [DD.set(5, y, 16, PS) for y in range(yt+1, t2)]; q = Piece(D, -4, 9, 4, 17, t2, 6, [("n", 0)], [(4, 16), (3, 16)]); i_carto(q, "s") if 0 else (q.suite("w", ["bureau_fort", "etagere_livres_fort", None, "globe_fort"]), q.suite("s", ["etagere_livres_fort", "longue_vue_or", "coffre_tresor"]), q.tapis(-2, 11, 1, 14), DD.set(0, t2+5, 13, LAP), DD.set(-3, t2+2, 9, "air")); piece("donjon belvedere", D, 0, t2+1, 11, 3)
    grue(D, -W-1, 22, yt+1, 7, "w", h=8)
    # les deux ailes : la caserne, l'armurerie
    for s, n, f in ((1, "caserne", i_caserne), (-1, "salle des cartes", i_carto)):
        a0, a1 = sorted((s*20, s*38)); A = Maison(p, a0, 10, a1, 22, 0, (6, 5), pierre=1, sol=DF); A.toit("x"); A.porte("n", s*29); [A.fen("n", u, e) for u in (a0+3, a1-4) for e in (0, 1)]; A.balcon("n", a0, a1, 1, 2, False, porte=s*29); [A.fen("e" if s > 0 else "w", 15, e) for e in (0, 1)]; drap(p, s*29-1 if 0 else s*26, 2, 9, "north", "ban_epees", 2, 3); g = [(a, b) for a in range(a0+1, a0+8) for b in (20, 21)]+[(a, b) for a in (a0+1, a0+2, a0+3) for b in (18, 19)]; A.escalier(a0+1, 21, "e", 0); q = Piece(p, a0+1, 11, a1-1, 21, 0, 6, [("n", s*29)], g); f(q, "we", "s") if s > 0 else f(q, "s"); piece(n, p, s*29, 1, 13, 3); q = Piece(p, a0+1, 11, a1-1, 21, 6, 5, [("n", s*29)], g); [p.set(a, 7, 19 if 0 else 20, BAR) for a in range(a0+3, a0+7)] if 0 else None; i_chambre(q, "e"); piece(n+" etage", p, s*29, 7, 13, 3); cheminee(p, a1-3, 19, 11, A.faite+2, 2)
    [p.set(a, 1, b, ob(n)) for a, b, n in ((-44, 3, "canon"), (44, 3, "canon"), (-41, 3, "boulets"), (41, 3, "boulets"))]; [poser_arbre(p, a, b, "moyen", c) for a, b, c in ((-16 if 0 else -46, 14, 0), (46, 30, 3), (-46, 40, 2), (16, 6, 0))]; [massif(p, a-2, 4, a+2, 7) for a in (-18, 18)]; [lampadaire(p, a, 9) for a in (-9, 9, -42, 42)]
def fort_jardin(x, z):
    """Le jardin : le grand arbre orange aux lanternes, un banc, le puits, des fleurs mauves derriere leur barriere."""
    p = P(x, YF, z); q = p.rect(-15, -13, 15, 13); T[q] = np.where(rnd[q] < .5, pid("o:herbe_feuilles"), pid("o:litiere_orange")); USED[q] = True; s = Arbre(4242); s.branche((-1, -1, -1), (-1, 9, -1), "tronc_sombre", 3)
    for i in range(7): t = i/7*6.28; L = 8.5+(i % 2)*2; q_ = (np.cos(t)*L, 11+(i % 3), np.sin(t)*L); s.branche((0, 6+i % 3, 0), q_, "tronc_sombre", 1); s.boule(q_[0], q_[1]+1, q_[2], 5.6, 3.0)
    s.boule(0, 14, 0, 7.5, 4.6); [s.b.__setitem__((int(round(np.cos(t)*3)), y, int(round(np.sin(t)*3))), "o:tronc_sombre[axis=y]") for t in np.arange(6) for y in (0, 1)]; f, b = s.fini(.3); X_, Y_, Z_ = f[:, 0]+x-4-X0, f[:, 1]+YF+1, f[:, 2]+z-X0*0-Z0; c = pid(FE[2]); m = V[X_, Z_, Y_] <= 1; V[X_[m], Z_[m], Y_[m]] = c
    for (a, y, e), n in b: V[a+x-4-X0, e+z-Z0, y+YF+1] = pid(n)
    for a, e, L in ((-10, 5, 3), (2, 6, 2), (-9, -6, 3), (3, -5, 3), (-4, 9, 2)):
        y = next((y for y in range(4, 16) if p.get(a, y, e) == c), None)
        if y: [p.set(a, y-1-k, e, "o:grosse_chaine[facing=north]") for k in range(L-1)]; p.set(a, y-L, e, LAP)
    [p.set(a, 1, 6, ob("banc_dos" if 0 else "banc_fort", "south")) for a in (-6, -5, -4)]; puits(p, 9, 2); [p.set(a, 1, 11, "spruce_fence") for a in range(-14, 15) if abs(a) > 2]; [p.set(s*14, 1, b, "spruce_fence") for s in (-1, 1) for b in range(-12, 12)]; [p.set(a, 1, -12, "spruce_fence") for a in range(-14, 15) if abs(a) > 1]; [(p.set(a, 1, 11, PF), p.set(a, 2, 11, LAN)) for a in (-3, 3)]
    for _ in range(90):
        a, e = int(RK.integers(-13, 14)), int(RK.integers(-11, 11)); p.get(a, 1, e) <= 1 and p.get(a, 0, e) <= 1 and p.set(a, 1, e, "o:"+tire(["lavande", "lavande", "fleurs_corail", "fleurs_braise", "touffe_olive", "touffe_or", "touffe_olive_basse"])) if abs(a) > 2 else None
def rue_cascade():
    """La rue en escalier : elle monte du jardin a la terrasse, un filet d'eau descend a cote, le linge seche au-dessus."""
    p = P(58, YF, -30, 0)   # b vers le sud ; on monte vers le nord
    for k in range(14):
        b = 14-k*2+(0); z = 20-k*2
        for a in (-4, -3, -2): p.box(a, 1, z-1, a, k, z, PF) if k else None; p.set(a, k+1, z, esc(PF, "north")); p.set(a, k+1, z-1, DF if 0 else PF); p.box(a, k+2, z-1, a, k+6, z, "air")
        p.box(-1, 0, z-1, -1, k+1, z, PF); p.set(-1, k+2, z, "spruce_fence"); p.set(-1, k+2, z-1, "spruce_fence"); k % 4 == 2 and (p.set(-1, k+2, z, po()), p.set(-1, k+3, z, LAN))
        # le ruisseau : chaque marche est un petit bassin, l'eau tombe au suivant
        for a in (0, 1): p.box(a, 0, z-1, a, k, z, PF); p.set(a, k+1, z, "water"); p.set(a, k+1, z-1, "water"); p.set(a, k+1, z+1, "water[level=8]") if k else p.set(a, 1, z+1, PF)
        p.box(2, 0, z-1, 2, k+1+(1 if k % 3 == 0 else 0), z, PF); ha(.5) and p.set(2, k+2+(1 if k % 3 == 0 else 0), z, "o:"+tire(["touffe_or", "touffe_olive", "fleurs_braise"]))
    [p.box(a, 0, -8, a, 15, -8, PF) for a in range(-1, 3)]; [p.set(a, 14, -7, "water") for a in (0, 1)]; p.box(-5, 14, -8, -2, 14, -6, DF); [p.box(-5, 0, b, -2, 13, b, PF) for b in (-7, -8)]; p.box(-7, 15, -8, -2, 18, -6, "air")
    for k, z in ((3, 14), (7, 6), (10, 0)): [p.libre(a, k+6, z, "o:linge_automne[facing=north]") for a in (-4, -3, -2, -1, 0, 1)]; p.box(2, k+2, z, 2, k+6, z, po())
    USED[p.rect(-6, -9, 3, 23)] = True
def ville():
    """La place et ses etals, la halle, l'hotel de ville, la taverne, l'auberge, les metiers et les maisons le long des rues."""
    libres = dp < -1.5; rue = np.zeros((N, N), bool)
    def voie(x0, z0, x1, z1): rue[slice(x0-X0, x1+1-X0), slice(z0-Z0, z1+1-Z0)] = True
    voie(-26, 40, 26, 86); voie(-4, 84, 4, 126); voie(-94, 85, 94, 91); voie(-98, 34, 98, 39); voie(-6, -13, 6, 34); voie(-60, -14, 72, -9); voie(-56, -10, -51, 90); voie(52, -10, 57, 90); voie(-4, 10, 4, 40)
    q = libres & ~rue & (Z > -90); T[q] = np.where(rnd[q] < .4, pid("o:herbe_automne"), pid("o:herbe_feuilles")); q = libres & rue; T[q] = np.where(rnd[q] < .72, pid("o:pave_feuilles"), pid("o:pave_automne")); USED[q] = True
    halle(P(0, YF, 27, 2)); mairie(P(-36, YF, 63, 1)); taverne(P(40, YF, 62, 3)) ; boulangerie(P(-6, YF, 105, 1)); auberge(P(-38, YF, 98, 0)); forge(P(42, YF, 98, 0)); herboriste(P(-40, YF, 32, 2)); puits(P(0, YF, 62), 0, 0)
    V_ = [("boutique du tailleur", 6, 96, 3, dict(w=4, d=9, hs=(5, 5), metier="boutique", ens="roue", auv=(-4, 4))), ("boutique aux fruits", 6, 107, 3, dict(w=4, d=8, metier="boutique", auv=(-4, -1), porte=1, chem="w")),
        ("maison 1", -66, 95, 0, dict(w=5, d=9, hs=(5, 5), ax="x", lucarne=True, balc=True)), ("maison 2", -81, 95, 0, dict(w=4, d=8, auv=(-4, -1), porte=1)), ("maison 3", 68, 95, 0, dict(w=4, d=9, hs=(5, 5))), ("maison 4", 82, 95, 0, dict(w=5, d=8, ax="x", chem="w", auv=(1, 5), porte=-1)),
        ("maison 5", -64, 82, 2, dict(w=4, d=9, hs=(5, 5), porte=1, ban=True)), ("maison 6", -78, 82, 2, dict(w=5, d=8, ax="x", lucarne=True)), ("maison 7", 64, 82, 2, dict(w=5, d=9, hs=(5, 5), ax="x", balc=True, lucarne=True)), ("maison 8", 80, 82, 2, dict(w=4, d=8, chem="w")), ("maison 9", -94, 82, 2, dict(w=4, d=8, hs=(5, 5))), ("maison 10", 94, 82, 2, dict(w=4, d=9, hs=(5, 5), auv=(-4, 4))),
        ("maison 11", -66, 42, 0, dict(w=4, d=8, hs=(5, 5), auv=(1, 4), porte=-1)), ("maison 12", -81, 42, 0, dict(w=5, d=9, hs=(5, 5), ax="x", lucarne=True)), ("maison 13", -96, 42, 0, dict(w=4, d=8)), ("maison 14", 64, 42, 0, dict(w=4, d=9, hs=(5, 5), ban=True, porte=1)), ("maison 15", 79, 42, 0, dict(w=5, d=8, ax="x", auv=(1, 5), porte=-1, chem="w")), ("maison 16", 94, 42, 0, dict(w=4, d=8, hs=(5, 5))),
        ("cartographe", 42, 31, 2, dict(w=6, d=9, hs=(5, 5), ax="x", metier="carto", ens="ancre", lucarne=True, balc=True)), ("maison 17", 64, 31, 2, dict(w=4, d=8, hs=(5, 5), auv=(-4, 4))), ("maison 18", 79, 31, 2, dict(w=5, d=9, ax="x", lucarne=True)), ("maison 19", 94, 31, 2, dict(w=4, d=8, hs=(5, 5), ban=True, porte=-1)), ("maison 20", -64, 31, 2, dict(w=5, d=8, hs=(5, 5), ax="x", balc=True)), ("maison 21", -80, 31, 2, dict(w=4, d=9, auv=(-4, -1), porte=1)), ("maison 22", -96, 31, 2, dict(w=4, d=8, hs=(5, 5))),
        ("maison 23", 26, 8, 1 if 0 else 2, dict(w=5, d=8, hs=(5, 5), ax="x", lucarne=True)), ("maison 24", -26, 8, 2, dict(w=5, d=8, hs=(5, 5), ax="x", balc=True)), ("maison 25", 84, 4, 3 if 0 else 1, dict(w=4, d=8, hs=(5, 5), auv=(-4, 4)))]
    for n, x, z, r, k in V_: logis(P(x, YF, z, r), n, **k)
    for a, b, r in ((-17, 50, 0), (13, 50, 0), (-17, 74, 2), (13, 74, 2), (-19, 62, 1), (19, 62, 3)): etal(P(a+(2 if r in (0, 2) else 0), YF, b, r), -2, 0, 5, 3, tire([("pommes", "courges", "legumes"), ("raisin", "pommes", "pains"), ("poissons", "legumes", "courges")]))
    p = P(0, YF, 0)
    for s in (-1, 1):   # les fanions traversent la place
        for x, z in ((s*24, 42), (s*24, 82), (s*12, 90)): p.box(x, 1, z, x, 8, z, po()) if p.get(x, 1, z) <= 1 else None; p.set(x, 9, z, LAN) if p.get(x, 9, z) <= 1 else None
    for z in (42, 82):
        for x in range(-23, 24): p.libre(x, 7+(1 if abs(x) > 15 else 0)-(1 if abs(x) < 7 else 0), z, "o:fanions_automne[facing=north]")
    for x in (-24, 24):
        for z in range(43, 82): p.libre(x, 7+(1 if abs(z-62) > 13 else 0)-(1 if abs(z-62) < 6 else 0), z, "o:fanions_automne[facing=east]")
    for x, z in [(x, z) for x in range(-90, 95, 15) for z in (85, 34)]+[(-5, 88 if 0 else 121), (5, 121), (-7, 8), (7, 8), (-7, -8), (7, -8), (-50, 20), (51, 20), (-50, 60), (57, 68), (-25, 64), (25, 78), (30, -10), (-30, -10)]: p.get(x, 1, z) <= 1 and p.get(x, 2, z) <= 1 and not any("_door" in PAL[p.get(x+a, 1, z+b)] for a in range(-2, 3) for b in range(-3, 4)) and lampadaire(p, x, z)
    fort_jardin(-74, -2); rue_cascade(); print("la ville", len(LOGIS))
    # des arbres dans les jardins, des haies, des caisses contre les murs
    lib = libres & ~USED; d = nd.distance_transform_edt(~USED & libres); n = 0; pr = np.zeros((N, N), bool)
    for i, k in RK.permutation(np.argwhere((d > 3.2) & lib)):
        if not pr[i-6:i+7, k-6:k+7].any() and V[i, k, YF+1] <= 1: planter(tire(["petit", "moyen", "petit", "moyen", "haut"]), i+X0, k+Z0, int(RK.integers(0, 4))); pr[i, k] = True; n += 1
    for i, k in RK.permutation(np.argwhere((d > 1.4) & lib))[:260]: V[i, k, YF+1] <= 1 and planter("buisson", i+X0, k+Z0, int(RK.integers(0, 3)))
    print("arbres de la ville", n)
