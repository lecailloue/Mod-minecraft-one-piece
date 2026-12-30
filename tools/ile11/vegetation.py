"""La vegetation d'Elyshimasi : les arbres sculptes et les plantes, poses par milieux qui se fondent les uns dans les autres.
L'ordre : la pepiniere, les grands arbres, les moyens, les petits, les pins du bord des falaises, les rochers, puis le ras du sol par taches et ce qui pend des parois."""
import sys, os
import flore as F_
from flore import *
from sentiers import sentiers, SENTIER, ABORDS
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "vege"))
from arbres_poses import MODELES, poser
R = np.random.default_rng(1103); pick = lambda *a: a[int(R.integers(len(a)))]; U_ = R.uniform; J_ = lambda v: np.clip(v, 0, N-1)
ZONES = ["cerisiers", "oliveraie", "bambouseraie", "montagne", "prairie", "littoral"]
OMBRE = np.zeros((N, N), np.uint8)      # 1 : sous un arbre ; 2 : cerisier ; 3 : erable rouge ; 4 : pin ; 5 : olivier
PIED = np.zeros((N, N), bool); PLANTES = []; GEANTS = []
eau_ = nd.maximum_filter(lit_, 3)
def zone(i, k):
    """Le milieu d'une case, tire au sort selon la part de chacun : aux lisieres les especes se melangent."""
    if BIO[i, k] == 6: return "littoral"
    q = PZ[:, min(i//4, PZ.shape[1]-1), min(k//4, PZ.shape[2]-1)]; return ZONES[int(np.searchsorted(np.cumsum(q), R.random()*q.sum()*.999))]
def famille(n): return {"cer": 2, "era": 3, "pin": 4, "par": 4, "oli": 5}.get(n[:3], 1)
def plante(n, x, z, y=None, t=None, gene=.02, pente_=3):
    """Pose un arbre au sol, le pied au plus bas du tronc. Refuse l'eau, les chemins, les pentes trop raides et les voisins."""
    i, k = I(x, z) if not isinstance(x, (int, np.integer)) else (x-X0, z-Z0); m = MODELES[n]; e = max(1, int(np.ceil(m.rp)))
    if not (24 < i < N-24 and 24 < k < N-24): return False
    s = (slice(i-e, i+e+1), slice(k-e, k+e+1)); h = H[s]
    if PIED[i-1:i+2, k-1:k+2].any(): return False
    if y is None:
        if ABORDS[s].any() or NUL[i, k]: return False
        if USED[i-e-1:i+e+2, k-e-1:k+e+2].any() or eau_[s].any() or h.max()-h.min() > pente_: return False
        r = int(m.rc*.62)
        if r > 1 and USED[i-r:i+r+1, k-r:k+r+1].any(): return False
        y = int(np.sort(h.ravel())[len(h.ravel())//3])+1
    if y+m.h+1 >= Y0+NY: return False
    t = int(R.integers(4)) if t is None else t
    if not poser(n, i+X0, y, k+Z0, t, gene, chemin=SENTIER if gene < 1 else None): return False
    r = m.rc; q = int(r)+1; d = np.hypot(*np.meshgrid(np.arange(-q, q+1), np.arange(-q, q+1), indexing="ij")); OMBRE[i-q:i+q+1, k-q:k+q+1][d < r] = famille(n); PIED[s] |= d[q-e:q+e+1, q-e:q+e+1] <= m.rp+.6 if q >= e else True; PLANTES.append((i, k, n)); return True
# ------------------------------------------------------------------ les especes de chaque milieu : (arbre, combien pour mille cases)
GRANDS = {"cerisiers": (("cer_ancien", .10), ("cer_tordu", .10), ("cer_grand", .55), ("cer_couche", .45), ("cer_double", .5), ("cer_pleureur", .45), ("era_ancien", .14), ("chene_large", .10)), "oliveraie": (("oli_ancien", .42), ("oli_creux", .36), ("oli_noueux", .36), ("figuier_vieux", .12), ("chene_large", .10)), "bambouseraie": (("erv_ancien", .16), ("glycine", .10), ("chene_large", .06)),
    "montagne": (("pin_ancien", .30), ("pin_plat", .22), ("pin_droit", .5), ("chene_large", .10)), "prairie": (("chene_large", .10), ("parasol_grand", .05), ("cer_grand", .02), ("oli_ancien", .05), ("glycine", .015)), "littoral": (("parasol_grand", .07), ("pin_plat", .10))}
MOYENS = {"cerisiers": (("cer_adulte", 1.5), ("cer_large", 1.3), ("cer_vent", .8), ("cer_haut", 1.4), ("era_adulte", .16), ("erv_adulte", .35), ("erv_double", .22), ("chene", .30)), "oliveraie": (("oli_adulte", 1.5), ("oli_rond", 1.4), ("oli_vent", .8), ("oli_double", 1.), ("figuier", .32), ("cyp_adulte", .16), ("cyp_mince", .16), ("cyp_haut", .10), ("parasol", .06)), "bambouseraie": (("erv_adulte", .22), ("era_adulte", .14), ("erv_double", .15), ("cer_haut", .05)),
    "montagne": (("pin_adulte", 1.2), ("pin_sinueux", 1.1), ("pin_ouvert", .8), ("pin_drapeau", .5), ("chene", .5), ("chene_vent", .35), ("cyp_haut", .28), ("cyp_geant", .10), ("cyp_adulte", .22), ("era_double", .18)), "prairie": (("chene", .22), ("chene_vent", .10), ("oli_adulte", .10), ("oli_double", .07), ("parasol", .12), ("parasol_penche", .07), ("cyp_adulte", .10), ("cyp_haut", .08), ("cyp_double", .05), ("cyp_ventru", .04), ("erv_adulte", .06), ("figuier", .06), ("cer_large", .05)), "littoral": (("parasol", .18), ("parasol_penche", .22), ("pin_ouvert", .22), ("pin_drapeau", .16), ("oli_vent", .22), ("chene_vent", .14))}
PETITS = {"cerisiers": (("cer_jeune", .8), ("cer_vase", .8), ("cer_penche", .6), ("cer_boule", .5), ("erv_jeune", .3), ("era_jeune", .12), ("buis", 1.0), ("buis_large", .6), ("laurier", .3)), "oliveraie": (("oli_jeune", .9), ("oli_jeune2", .9), ("laurier", .7), ("laurier_haut", .3), ("cyp_jeune", .25), ("buis", 1.0), ("buis_large", .5)), "bambouseraie": (("erv_jeune", .4), ("era_jeune", .2), ("buis", .8), ("buis_haut", .4)),
    "montagne": (("pin_jeune", 1.1), ("pin_compact", 1.), ("chene_jeune", .5), ("cyp_jeune", .2), ("buis", 1.2), ("buis_large", .6)), "prairie": (("chene_jeune", .22), ("oli_jeune2", .12), ("laurier", .3), ("parasol_jeune", .12), ("cyp_jeune", .10), ("cer_vase", .04), ("buis", .8), ("buis_large", .5), ("buis_haut", .3)), "littoral": (("pin_compact", .4), ("parasol_jeune", .2), ("oli_jeune", .2), ("laurier", .3), ("buis", .7), ("buis_large", .4))}
def semis(table, fond=1., pente_=4, gene=.04):
    """Des graines au hasard sur toute l'ile ; chaque espece a ses taches : ici un bosquet, la une clairiere."""
    dmax = max(sum(d for _, d in l) for l in table.values())*2.2; n = int(dmax*N*N/1000*fond); ii, kk, u = R.integers(24, N-24, n), R.integers(24, N-24, n), R.random(n)*dmax
    ok = (S[ii, kk] > 4) & (pente[ii, kk] <= 8) & ~USED[ii, kk] & ~eau_[ii, kk] & (H[ii, kk] < 172) & (T[ii, kk] != pid("snow_block")) & (~np.isin(T[ii, kk], [pid("o:sable_ely"), pid("o:sable_humide")]) | (rnd[ii, kk] < .6) & (S[ii, kk] > 9)); ii, kk, u = ii[ok], kk[ok], u[ok]; x, z = ii+X0*1., kk+Z0*1.; clair = noise(x/46, z/46, 1230)+.45*noise(x/19, z/19, 1231); tache = {}; pose = 0
    for q in range(len(ii)):
        i, k = int(ii[q]), int(kk[q]); b = zone(i, k); w = u[q]
        dens = np.clip(1.2+1.1*clair[q], .22, 1.9) if b != "prairie" else np.clip(.75+2.0*clair[q], .16, 2.2)
        for a, d in table[b]:
            j = tache.get(a)
            if j is None: j = tache[a] = 1300+len(tache)
            d *= dens*np.clip(1+1.7*float(noise(np.array(x[q]/33), np.array(z[q]/33), j)), .12, 2.4)
            if w < d: pose += plante(a, i+X0, k+Z0, gene=gene, pente_=pente_); break
            w -= d
    print("  arbres", pose, "sur", len(ii), "graines")
def bambouseraie():
    """Les bambous : des touffes serrees au coeur, plus rares aux bords, quelques sentiers entre elles."""
    from arbres import bibliotheque; from poser import planter; B = bibliotheque(("bam", "bam_p")); n = int(N*N*.021); ii, kk = R.integers(24, N-24, n), R.integers(24, N-24, n); part = PZ[2, np.minimum(ii//4, PZ.shape[1]-1), np.minimum(kk//4, PZ.shape[2]-1)]; sentier = np.abs(noise((ii+X0)/38, (kk+Z0)/38, 1240)) < .07
    ok = (BIO[ii, kk] != 6) & (R.random(n) < part**1.3*1.1) & (S[ii, kk] > 5) & (pente[ii, kk] <= 3) & ~eau_[ii, kk] & ~sentier; vu = np.zeros((N, N), bool); p = 0
    for i, k, q in zip(ii[ok], kk[ok], part[ok]):
        if vu[i-2:i+3, k-2:k+3].any()  or ABORDS[i-1:i+2, k-1:k+2].any() or USED[i-2:i+3, k-2:k+3].any() or PIED[i-1:i+2, k-1:k+2].any() or OMBRE[i, k]: continue
        l = B["bam" if R.random() < .35+.75*q else "bam_p"]; planter(l[int(R.integers(len(l)))], i+X0, int(H[i, k])+1, k+Z0, int(R.integers(4)), False, None, False); vu[i-1:i+2, k-1:k+2] = True; OMBRE[J_(i-2):i+3, k-2:k+3] = 1; p += 1
    print("  touffes de bambou", p)
def bord_de_falaise():
    """Des pins couches par le vent au bord des a-pics, tournes vers le vide."""
    bas = {f: np.roll(H, (-3*dx, -3*dz), (0, 1)) for f, (dx, dz) in D4.items()}; p = 0; pour = {"east": 0, "south": 1, "west": 2, "north": 3}
    for f, h in bas.items():
        c = np.argwhere((H-h >= 7) & (S > 2) & (H < 165) & ~USED & (WL == 0) & (BIO != 3)); c = c[((c > 26) & (c < N-26)).all(1)]
        for i, k in c[R.permutation(len(c))[:len(c)//22]]:
            if OMBRE[i, k] or OMBRE[i-4:i+5, k-4:k+5].any(): continue
            p += plante(pick("pin_vent", "pin_falaise", "pin_falaise", "pin_drapeau") if BIO[i, k] != 1 or R.random() < .6 else "cer_penche", int(i)+X0, int(k)+Z0, int(H[i, k])+1, pour[f], .06)
    print("  pins de falaise", p)
# ------------------------------------------------------------------ rochers, bassins, bois
def rochers(n):
    """Des amas de vraie roche, a demi enterres : jamais un cube seul."""
    m_, g_, c_ = F_.M_, F_.G_, F_.C_
    for _ in range(n):
        x, z = R.uniform(-800, 800, 2); i, k = I(x, z)
        if not (8 < i < N-8 and 8 < k < N-8) or NUL[i, k] and R.random() < .85 or S[i, k] < 3 or USED[i-4:i+5, k-4:k+5].any() or WL[i-3:i+4, k-3:k+4].any() or PIED[i-3:i+4, k-3:k+4].any(): continue
        mats = (m_, m_, g_) if BIO[i, k] in (1, 3) else (c_, g_, c_, m_); s = R.uniform(.7, 1.5)*(1.5 if R.random() < .12 else 1)
        for _ in range(int(R.integers(1, 4))):
            a0, b0 = R.normal(0, 1.6*s, 2); r = R.uniform(.9, 2.1)*s; e = int(r+1); f = R.random()*6.28
            for a in range(-e, e+1):
                for b in range(-e, e+1):
                    i2, k2 = int(round(i+a0+a)), int(round(k+b0+b)); d = np.hypot(a, b*1.25)/r*(1+.16*np.sin(3*np.arctan2(b, a)+f))
                    if d < 1 and 0 <= i2 < N and 0 <= k2 < N: h = max(1, int(round((1-d*d)*r*1.05))); y = H[i2, k2]+1-Y0; c = V[i2, k2, y:y+h]; c[c <= 1] = pid(pick(*mats))
def bassins(n):
    """Des bassins naturels dans les rochers du rivage, a maree basse."""
    m_, g_, c_ = F_.M_, F_.G_, F_.C_; c = np.argwhere((S > 1) & (S < 7) & (H >= 63) & (H < 67) & (WL == 0) & ~ZONE & ~nd.binary_dilation(USED, iterations=9)); f = []
    for i, k in c[R.permutation(len(c))]:
        if len(f) >= n: break
        if not (6 < i < N-6 and 6 < k < N-6) or any(np.hypot(i-a, k-b) < 40 for a, b in f): continue
        f.append((i, k)); r = U_(1.7, 3.4); y = int(H[i, k])
        for a in range(-5, 6):
            for b in range(-5, 6):
                d = np.hypot(a, b*1.2)*(1+.3*np.sin(np.arctan2(b, a)*3+i)); q = V[i+a, k+b]
                if d < r: H[i+a, k+b] = y-2; q[y-1-Y0:y+1-Y0] = 2; q[y+1-Y0:y+5-Y0] = 0; DEMI[i+a, k+b] = False; T[i+a, k+b] = pid(pick("o:gravier_ely", m_, "o:sable_humide"))
                elif d < r+1.3: DEMI[i+a, k+b] = False; H[i+a, k+b] = y; T[i+a, k+b] = pid(pick(g_, m_, c_)); U[i+a, k+b] = pid(g_); q[:] = 0; R.random() < .4 and q.__setitem__(y+1-Y0, pid(pick(g_, m_+"_dalle[type=bottom]", g_+"_dalle[type=bottom]")))
def tronc_couche(i, k, L, ess="figuier"):
    """Un vieux tronc tombe : des cases de branche mises bout a bout, qui suivent le sol."""
    dx, dz = pick((1, 0), (0, 1), (1, 1), (1, -1)); av = None
    for j in range(L):
        a, b = i+dx*j, k+dz*j
        if not (1 < a < N-1 and 1 < b < N-1): break
        y = int(H[a, b])+1
        if V[a, b, y-Y0] > 1 or av is not None and abs(y-av) > 1 or USED[a, b]: break
        p = 13 if av is None else (av-y+1)*9+(-dz+1)*3-dx+1; V[a, b, y-Y0] = pid(f"o:branche_{ess}[parent={p},rayon={max(3, 6-j//2)}]"); av = y
def bois(n):
    c = np.argwhere((plage > .5) & (S > 3) & (S < 11) & ~ZONE & ~nd.binary_dilation(USED, iterations=7)); [tronc_couche(int(i), int(k), int(R.integers(3, 7))) for i, k in c[R.permutation(len(c))[:n]]]
    c = np.argwhere((OMBRE > 0) & (S > 10) & (pente <= 2) & ~USED & ~PIED); [tronc_couche(int(i), int(k), int(R.integers(3, 6)), "cerisier" if OMBRE[i, k] == 2 else "pin") for i, k in c[R.permutation(len(c))[:n*3]]]
# ------------------------------------------------------------------ le ras du sol
# (plante, poids, taille des taches) : a chaque case la plus forte l'emporte, ce qui fait des taches d'une seule espece aux bords meles. "" : rien
SOLEIL = {"cerisiers": (("herbe_ely", 1.1, 17), ("", 1.25, 21), ("azalee_ely", .62, 13), ("azalee_pale", .55, 11), ("fougere_ely", .80, 14), ("petite_fougere", .75, 9), ("campanules", .60, 8), ("camelia", .35, 10), ("herbe_haute_ely", .70, 12), ("marguerites_ely", .45, 9)), "oliveraie": (("", 1.45, 24), ("herbe_doree", 1.0, 19), ("graminee", .92, 15), ("lavande_ely", .86, 13), ("lavande_jeune", .60, 9), ("romarin", .72, 10), ("thym", .76, 8), ("genet_ely", .50, 11), ("coquelicots", .52, 10), ("arbuste_sec", .55, 12), ("cailloux_ely", .62, 9), ("joubarbe", .30, 7)),
    "bambouseraie": (("", 1.15, 18), ("fougere_ely", 1.1, 14), ("petite_fougere", 1.0, 10), ("tapis_mousse", .92, 9), ("fougere_sombre", .85, 13), ("feuilles_mortes", .70, 8)), "montagne": (("", 1.4, 22), ("herbe_ely", .95, 16), ("fougere_sombre", .78, 13), ("arbuste", .72, 11), ("cailloux_ely", .80, 8), ("thym", .60, 8), ("genet_ely", .52, 12), ("campanules", .50, 9), ("joubarbe", .42, 7), ("tapis_mousse", .60, 9), ("azalee_pale", .35, 10)),
    "prairie": (("herbe_ely", 1.2, 23), ("", 1.25, 27), ("herbe_haute_ely", 1.0, 17), ("herbe_doree", .72, 19), ("marguerites_ely", .82, 14), ("boutons_or", .74, 12), ("coquelicots", .74, 15), ("lavande_ely", .55, 15), ("lys_ely", .45, 9), ("campanules", .60, 11), ("genet_ely", .50, 12), ("arbuste", .60, 13), ("graminee", .62, 13), ("oeillets", .45, 9)), "littoral": (("", 1.6, 18), ("herbe_dune_ely", .95, 13), ("thym", .62, 8), ("arbuste_sec", .72, 11), ("cailloux_ely", .80, 7), ("oeillets", .60, 8), ("joubarbe", .52, 7), ("herbe_doree", .60, 12), ("romarin", .55, 9))}
SOUSBOIS = {1: (("", 1.15, 13), ("petite_fougere", 1.0, 9), ("fougere_ely", .95, 11), ("tapis_mousse", .80, 7), ("herbe_ely", .85, 11), ("arbuste", .45, 9), ("camelia", .42, 9), ("cailloux_ely", .42, 6)), 2: (("", 1.25, 13), ("petales_ely", .60, 8), ("petite_fougere", .92, 9), ("fougere_ely", .82, 11), ("azalee_ely", .62, 10), ("azalee_pale", .52, 9), ("tapis_mousse", .70, 7), ("herbe_ely", .66, 10), ("campanules", .55, 7), ("camelia", .42, 9)), 3: (("", 1.2, 12), ("feuilles_mortes", .75, 8), ("petite_fougere", .86, 9), ("tapis_mousse", .84, 7), ("fougere_ely", .74, 10)),
    4: (("", 1.3, 11), ("tapis_mousse", .85, 7), ("fougere_sombre", .84, 11), ("cailloux_ely", .72, 7), ("herbe_ely", .62, 10), ("arbuste", .52, 9), ("rameau_mort", .34, 5)), 5: (("", 1.35, 11), ("herbe_doree", .82, 11), ("thym", .72, 7), ("lavande_jeune", .55, 8), ("graminee", .60, 9), ("cailloux_ely", .62, 7), ("arbuste_sec", .45, 9), ("coquelicots", .40, 8))}
# ce qui garnit la terre entre les plantes, selon le sol : presque toujours une simple image a plat
FOND = {"o:gazon_frais": (("gazon_touffe", 1.0, 7), ("sol_brins", 1.05, 6), ("sol_trefles", .98, 8), ("sol_fleurs_blanc", .62, 7), ("sol_fleurs_jaune", .52, 6), ("sol_fleurs_mauve", .46, 6), ("sol_fleurs_rose", .36, 6), ("", .62, 9)), "o:gazon_sec": (("gazon_touffe_sec", 1.05, 7), ("sol_seche", 1.0, 6), ("sol_brins", .66, 7), ("sol_cailloux", .60, 5), ("sol_fleurs_jaune", .48, 6), ("", .62, 8)), "o:herbe_rase": (("gazon_touffe", .82, 7), ("gazon_touffe_sec", .72, 7), ("sol_brins", .95, 6), ("sol_seche", .74, 7), ("sol_trefles", .66, 7), ("sol_cailloux", .46, 5), ("sol_fleurs_jaune", .50, 6), ("sol_fleurs_blanc", .42, 6), ("", .60, 8)),
    "o:gazon_alpin": (("gazon_touffe", .98, 7), ("sol_brins", .92, 6), ("sol_cailloux", .76, 5), ("sol_fleurs_mauve", .58, 6), ("sol_fleurs_blanc", .52, 6), ("sol_mousse", .62, 6), ("", .62, 8)), "o:gazon_ombre": (("sol_mousse", .92, 6), ("sol_feuilles", .78, 7), ("sol_brindilles", .72, 5), ("sol_brins", .92, 6), ("gazon_touffe", .84, 7), ("sol_trefles", .72, 6), ("", .60, 8)), "o:mousse_sol": (("sol_mousse", 1.0, 5), ("sol_trefles", .78, 6), ("sol_brindilles", .66, 5), ("sol_brins", .62, 6), ("sol_fleurs_blanc", .46, 5), ("", .62, 7)), "o:terre_brune": (("sol_brindilles", .90, 5), ("sol_cailloux", .92, 5), ("sol_feuilles", .80, 6), ("sol_brins", .80, 6), ("gazon_touffe", .62, 6), ("", .72, 7)),
    "o:terre_seche": (("sol_cailloux", .95, 5), ("sol_seche", .92, 6), ("gazon_touffe_sec", .84, 6), ("sol_brindilles", .52, 5), ("", .84, 7)), "o:herbe_petales": (("sol_petales", 1.4, 6), ("sol_brins", .82, 6), ("sol_trefles", .72, 6), ("gazon_touffe", .60, 7), ("sol_fleurs_rose", .52, 5)), "o:litiere_bambou": (("sol_feuilles_bambou", 1.35, 5), ("sol_brindilles", .74, 5), ("sol_mousse", .72, 6), ("", .52, 6)), "o:sol_aiguilles": (("sol_aiguilles_pin", 1.35, 5), ("sol_brindilles", .74, 5), ("sol_cailloux", .62, 5), ("sol_mousse", .52, 6)), "o:gravier_ely": (("sol_cailloux", 1.0, 5), ("", .92, 6), ("sol_seche", .52, 5), ("sol_brins", .42, 5)),
    "roche": (("sol_mousse", .92, 6), ("sol_cailloux", .96, 5), ("", 1.02, 6), ("sol_seche", .62, 5), ("gazon_touffe", .56, 5), ("sol_brins", .52, 5)), "o:sable_ely": (("", 1.35, 7), ("sol_coquilles", .46, 4), ("sol_cailloux", .56, 5), ("sol_seche", .46, 6), ("sol_brindilles", .40, 4)), "o:sable_humide": (("", 1.1, 5), ("sol_coquilles", .72, 4), ("sol_laisse", .74, 4), ("sol_cailloux", .72, 4)), "o:galets_blancs": (("", 1.2, 5), ("sol_coquilles", .60, 4), ("sol_cailloux", .52, 4), ("sol_laisse", .40, 4)), "o:galets_ely": (("", 1.0, 5), ("sol_laisse", .62, 4), ("sol_coquilles", .56, 4), ("sol_cailloux", .62, 5))}
FOND_OMBRE = {1: (("sol_feuilles", 1.0, 5), ("sol_mousse", .84, 5), ("sol_brindilles", .84, 4), ("sol_brins", .74, 6), ("", .52, 6)), 2: (("sol_petales", 1.45, 6), ("sol_mousse", .72, 5), ("sol_brindilles", .62, 4), ("sol_trefles", .62, 5)), 3: (("sol_feuilles_rouges", 1.45, 6), ("sol_mousse", .72, 5), ("sol_brindilles", .62, 4)), 4: (("sol_aiguilles_pin", 1.35, 6), ("sol_brindilles", .74, 4), ("sol_cailloux", .62, 5), ("sol_mousse", .72, 5)), 5: (("sol_feuilles_olivier", 1.25, 6), ("sol_seche", .84, 5), ("sol_cailloux", .72, 5), ("gazon_touffe_sec", .66, 6), ("", .42, 6))}
# la part des cases garnies dans une tache
SERRE = {"herbe_ely": .52, "herbe_haute_ely": .42, "herbe_doree": .50, "graminee": .46, "lavande_ely": .66, "lavande_jeune": .5, "marguerites_ely": .46, "boutons_or": .42, "coquelicots": .40, "petales_ely": .62, "feuilles_mortes": .55, "fougere_ely": .36, "petite_fougere": .42, "fougere_sombre": .34, "tapis_mousse": .42, "azalee_ely": .30, "azalee_pale": .28, "camelia": .22, "arbuste": .20, "arbuste_sec": .24, "genet_ely": .24, "romarin": .34, "thym": .42, "campanules": .38, "oeillets": .36, "lys_ely": .26, "cailloux_ely": .16, "joubarbe": .20, "herbe_dune_ely": .42, "rameau_mort": .10, "gazon_touffe": .72, "gazon_touffe_sec": .70}
def taches(l, m, base):
    """Pour les cases m : la plante la plus forte de la liste."""
    x, z = X[m], Z[m]; best = np.full(len(x), -9.); q = np.zeros(len(x), np.int64)
    for j, (n, w, e) in enumerate(l): v = w-(0 if n else .30)+.85*noise(x/e, z/e, base+j)+.30*noise(x/(e*.31), z/(e*.31), base+50+j); u = v > best; best[u] = v[u]; q[u] = j
    s = np.array([min(.92, 1.28*SERRE.get(n, .72 if n[:4] == "sol_" else 0)) for n, *_ in l])[q]; g = np.array([pid("o:"+n) if n else 0 for n, *_ in l], np.uint16)[q]; bord = np.clip(1.15+.5*noise(x/3.1, z/3.1, base+99), .3, 1.6); g[R.random(len(x)) > s*bord] = 0; return g
SABLES = ("o:sable_ely", "o:sable_humide", "sand", "o:galets_blancs"); ROCHES = (F_.C_, F_.G_, F_.M_, "o:falaise_ocre")
def sols_d_ombre():
    """Le sol change sous les arbres : petales, aiguilles, mousse, terre nue autour des troncs."""
    n = noise(X/4, Z/4, 1261)+.4*noise(X/1.9, Z/1.9, 1262); herbe = np.isin(T, [pid(q) for q in FOND if q[:2] == "o:" and q not in SABLES and "galets" not in q]) & ~USED
    for f, a, b in ((1, "o:gazon_ombre", "o:mousse_sol"), (2, "o:herbe_petales", "o:gazon_ombre"), (3, "o:gazon_ombre", "o:terre_brune"), (4, "o:sol_aiguilles", "o:gazon_ombre"), (5, "o:terre_seche", "o:herbe_rase")): m = herbe & (OMBRE == f) & (n > -.12); T[m] = pid(a); m = herbe & (OMBRE == f) & (n < -.42); T[m] = pid(b)
    m = herbe & nd.binary_dilation(PIED, iterations=1) & (n > -.1); T[m] = np.where(OMBRE[m] == 5, pid("o:terre_seche"), pid("o:terre_brune"))
def dalles():
    """Les demi-marches : une dalle du meme sol partout ou la hauteur tombe entre deux blocs."""
    j = np.clip(H+1-Y0, 0, NY-1)[..., None].astype(np.int64); libre = np.take_along_axis(V, j, 2)[..., 0] == 0; DEMI[~libre | (WL > 0) | PIED] = False; t = np.zeros(65536, np.uint16)
    for v in np.unique(T[DEMI]): n = PAL[int(v)]; t[v] = pid("snow[layers=4]") if n == "snow_block" else pid(n+"_dalle[type=bottom]") if n[:2] == "o:" and os.path.exists(f"src/main/resources/assets/onepiecemod/blockstates/{n[2:]}_dalle.json") else 0
    DEMI[t[T] == 0] = False; i, k = np.nonzero(DEMI); V[i, k, H[i, k]+1-Y0] = t[T[i, k]]; print("  demi-marches", len(i))
def tapis():
    from plantes import P as PL
    y1 = H+1+DEMI; sol_ = np.take_along_axis(V, np.clip(y1-Y0, 0, NY-1)[..., None].astype(np.int64), 2)[..., 0]; vide = (sol_ == 0) & ~lit_ & (H >= MER-1); libre = vide & ~USED; r2, r3 = R.random((N, N)), R.random((N, N)); q = np.zeros((N, N), np.uint16)
    herbe = np.isin(T, [pid(n) for n in FOND if n[:2] == "o:" and n not in SABLES and "galets" not in n]); roche = np.isin(T, [pid(n) for n in ROCHES])
    for j, b in enumerate(ZONES): m = libre & herbe & (MIL == j) & (OMBRE == 0); q[m] = taches(SOLEIL[b], m, 1400+j*110)
    for j, l in SOUSBOIS.items(): m = libre & herbe & (OMBRE == j); q[m] = taches(l, m, 2100+j*110)
    sec = np.isin(T, [pid("o:terre_seche"), pid("o:terre_brune"), pid("o:gravier_ely")]); hm = np.isin(q, [pid("o:"+n) for n in ("fougere_ely", "petite_fougere", "herbe_ely", "herbe_haute_ely", "marguerites_ely", "boutons_or")]); q[sec & hm & (r2 < .7)] = 0; q[SENTIER | ABORDS & (r2 < .35)] = 0
    # pres de l'eau douce : fougeres, mousses, roseaux ; au pied des parois : pierres eboulees, fougeres
    d_eau = nd.distance_transform_edt(~lit_); m = libre & (d_eau < 5) & (S > 6) & herbe & (r2 < .5-.07*d_eau); q[m] = np.array([pid("o:"+n) for n in ("fougere_ely", "fougere_ely", "petite_fougere", "tapis_mousse", "herbe_haute_ely", "azalee_pale")])[(r3[m]*6).astype(int)]
    jonc = libre & (d_eau < 2.1) & (noise(X/9, Z/9, 1246) > .12) & (r2 < .42); q[jonc] = pid("o:roseau_ely"); haut4 = np.maximum.reduce([np.roll(H, d, a) for d in (-2, 2, -1, 1) for a in (0, 1)]); pied_ = libre & (haut4-H >= 4) & (r2 < .20); q[pied_] = np.array([pid("o:"+n) for n in ("cailloux_ely", "rocher_ely", "rocher_moussu", "fougere_sombre", "fougere_ely", "arbuste")])[(r3[pied_]*6).astype(int)]
    # la plage et la dune : du sable nu, puis des touffes de plus en plus serrees, des plumets par groupes
    sable = libre & np.isin(T, [pid(n) for n in SABLES]); g = noise(X/13, Z/13, 1247); dune = sable & (S > 6) & (r2 < np.where(ZONE, .46*smooth((g-.18)/.25)*smooth((S-LP*.38)/5)*np.where(np.isin(GP, (2, 6)), .55, 1), np.clip(.02+.028*(S-6), 0, .30)*np.clip(1+1.6*g, .1, 2))); q[dune] = np.where(g[dune]+.4*r3[dune] > .42, pid("o:plumet_dune"), pid("o:herbe_dune_ely")); m = libre & (S > 1) & (S < 12) & (H < 67) & (r3 < .005) & ~DEMI; q[m & (sable | (T == pid("o:galets_ely")))] = pid("o:coquillages[facing=north]")
    # la roche nue : des plantes dans les fissures, des pierres sur les replats
    pierre = libre & roche & (S > 2); fissure = noise(X/6, Z/6, 1263)+.5*noise(X/2.2, Z/2.2, 1264); m = pierre & (q == 0) & (fissure > -.05) & (r2 < .52); l = [pid("o:"+n) for n in ("herbe_ely", "petite_fougere", "arbuste", "herbe_ely", "tapis_mousse", "fougere_ely", "herbe_haute_ely", "thym", "campanules", "gazon_touffe", "arbuste", "fougere_sombre", "genet_ely", "herbe_ely")]; q[m] = np.array(l)[(r3[m]*len(l)).astype(int)]; m = pierre & (q == 0) & (chute < 3) & (r2 > .93); q[m] = np.array([pid("o:"+n) for n in ("rocher_ely", "cailloux_ely", "rocher_ely", "cailloux_ely", "rocher_moussu")])[(r3[m]*5).astype(int)]
    greve = libre & (S > 1) & (S < 16) & np.isin(T, [pid(n) for n in ("o:galets_ely", "o:gravier_ely", "o:sable_humide")]) & (noise(X/7, Z/7, 1265) > .10); m = greve & (r2 < np.where(ZONE, .012, .10)); q[m] = np.array([pid("o:"+n) for n in ("rocher_ely", "cailloux_ely", "cailloux_ely", "gros_rocher")])[(r3[m]*4).astype(int)]
    m = libre & (S > 7) & (q == 0) & np.isin(T, [pid(n) for n in ("o:galets_ely", "o:gravier_ely")]) & (noise(X/6, Z/6, 1269) > -.15) & (r2 < .42); l = [pid("o:"+n) for n in ("herbe_dune_ely", "thym", "arbuste_sec", "herbe_ely", "romarin", "oeillets", "arbuste", "herbe_haute_ely", "lavande_jeune")]; q[m] = np.array(l)[(r3[m]*9).astype(int)]
    # les gros rochers sculptes, par deux ou trois, avec leurs petites pierres
    c = np.argwhere(libre & herbe & ~PIED & ~ABORDS & (pente <= 2) & (noise(X/29, Z/29, 1248) > .18))
    for i, k in c[R.permutation(len(c))[:len(c)//260]]:
        for j in range(int(R.integers(1, 4))):
            a, b = int(i+R.integers(-2, 3)), int(k+R.integers(-2, 3))
            if a < N and b < N and libre[a, b] and not PIED[a, b]: ho = BIO[a, b] in (1, 3) or OMBRE[a, b] > 0; q[a, b] = pid("o:"+(pick("gros_rocher_moussu", "rocher_moussu") if ho else pick("gros_rocher", "rocher_ely", "rocher_ely")))
    # et partout ailleurs, la terre se couvre de brins, de trefles, de feuilles, de gravillons ; les pelouses de la cite aussi
    reste = vide & (q == 0) & ~SENTIER & (T != pid("snow_block"))
    for j, (n, l) in enumerate(FOND.items()): m = reste & (roche if n == "roche" else T == pid(n)) & ((OMBRE == 0) | USED); q[m] = taches(l, m, 2800+j*90)
    for j, l in FOND_OMBRE.items(): m = reste & herbe & (OMBRE == j) & ~USED; q[m] = taches(l, m, 4300+j*90)
    m = vide & SENTIER & (r2 < .30); q[m] = np.array([pid("o:sol_cailloux"), pid("o:sol_cailloux"), pid("o:sol_brindilles"), pid("o:sol_brins")])[(r3[m]*4).astype(int)]
    laisse = vide & np.isin(T, [pid(n) for n in SABLES+("o:galets_ely", "o:gravier_ely")]) & (np.abs(S-3.4-1.3*noise(X/9, Z/9, 1266)) < .75) & (r2 < .62); q[laisse] = np.where(r3[laisse] < .7, pid("o:sol_laisse"), pid("o:sol_coquilles"))
    neige_ = libre & (T == pid("snow_block")) & (chute < 3) & ~DEMI; q[(T == pid("snow_block"))] = 0; q[neige_ & (r2 < .8)] = pid("snow[layers=1]"); q[neige_ & (r2 < .3)] = pid("snow[layers=2]")
    # sur une demi-marche la plante descend d'un demi-bloc
    bas = np.arange(65536, dtype=np.uint16); [bas.__setitem__(v, pid(PAL[v]+"[bas=true]") if PAL[v][:2] == "o:" and PAL[v][2:] in PL and PL[PAL[v][2:]]["genre"] in ("herbe", "plat", "pierre") else 0) for v in map(int, np.unique(q[DEMI])) if v]; q[DEMI] = bas[q[DEMI]]
    i, k = np.nonzero(q); V[i, k, y1[i, k]-Y0] = q[i, k]
    calme = lit_ & (WL == nd.minimum_filter(np.where(lit_, WL, 999), 9)) & (nd.maximum_filter(WL, 9) == WL) & (WL-H >= 2); i, k = np.nonzero(calme & ~USED & (r2 < np.clip(.06+.34*noise(X/9, Z/9, 1244), 0, .30))); l = [pid("o:"+n) for n in ("nenuphars_ely", "nenuphars_ely", "nenuphars_ely", "lotus_ely", "lotus_bouton")]; V[i, k, WL[i, k]+1-Y0] = np.array(l)[(r3[i, k]*5).astype(int)]
    fond_marin(r2, r3)
def fond_marin(r2, r3):
    """Sous la mer : des prairies d'herbes, des bancs de rochers, du corail et des algues hautes par taches."""
    d = np.clip(H+1-Y0, 0, NY-1); vide = np.take_along_axis(V, d[..., None].astype(np.int64), 2)[..., 0] == 0; m0 = a_terre & (H < 61) & (H > Y0+2) & vide & ~lit_ & ~USED; pre = noise(X/21, Z/21, 1243)+.35*noise(X/6, Z/6, 1249); ban = noise(X/15, Z/15, 1267)+.45*noise(X/4.5, Z/4.5, 1268); q = np.zeros((N, N), np.uint16)
    q[m0 & np.where(ZONE & (S > -70), (pre > .42) & (r2 < .40), (pre > .12) & (r2 < .55))] = pid("seagrass"); roc_ = m0 & (ban > np.where(ZONE & (S > -60), .70, .52)) & ~(ZONE & (S > -13)); i, k = np.nonzero(roc_)
    for a, b in zip(i, k):   # des bancs de roche bosseles
        h = 1+int((ban[a, b]-.52)*6); y = int(H[a, b])+1-Y0; h = min(h, 60-int(H[a, b])); h > 0 and V[a, b, y:y+h].__setitem__(slice(None), pid((F_.G_, F_.M_, F_.M_, F_.C_)[int(r3[a, b]*4)]))
        if h > 0 and r2[a, b] < .34 and y+h+Y0 < 61: V[a, b, y+h] = pid(("seagrass", "tube_coral[waterlogged=true]", "brain_coral_fan[waterlogged=true]", "fire_coral_fan[waterlogged=true]", "horn_coral[waterlogged=true]", "seagrass")[int(r3[a, b]*997) % 6])
    q[roc_] = 0; fin_ = m0 & ~roc_ & (q == 0) & (r3 < .012); q[fin_] = pid("sea_pickle[pickles=2,waterlogged=true]"); i, k = np.nonzero(q); V[i, k, H[i, k]+1-Y0] = q[i, k]; i, k = np.nonzero(m0 & ~roc_ & (H < 54) & (pre < -.30) & (r2 < .16))
    for a, b in zip(i, k): L = int(3+r3[a, b]*(57-H[a, b])); y = int(H[a, b])+1-Y0; V[a, b, y:y+L] = pid("kelp_plant"); V[a, b, y+L] = pid("kelp[age=20]")
# ------------------------------------------------------------------ ce qui pend des parois
OPP_ = {"north": "south", "south": "north", "east": "west", "west": "east"}
def lianes():
    """Des rideaux par endroits : glycine chez les cerisiers, lierre, mousse pres des chutes, racines sous les arbres du bord."""
    n = 0; pres = nd.maximum_filter(lit_, 9)
    for f, (dx, dz) in D4.items():
        hv = np.roll(H, (-dx, -dz), (0, 1)); arbre = np.roll(OMBRE, (-dx, -dz), (0, 1)) > 0; voile = noise(X/21, Z/21, 1250)+.4*noise(X/6, Z/6, 1251); q = (hv-H >= 3) & (S > 1) & ~USED & (H < 160) & (voile > -.20+.12*(BIO == 4)-.35*pres) & (R.random((N, N)) < .66); q[[0, -1]] = False; q[:, [0, -1]] = False; nom = OPP_[f]
        for i, k in zip(*np.nonzero(q)):
            top, bas = int(hv[i, k]), int(H[i, k])+1; L = int(R.integers(2, 4)+4*max(0, voile[i, k])*R.random()*2); u = R.random(); zone_ = BIO[i, k]
            if pres[i, k]: l = ("mousse_mur", "mousse_mur", "lierre_ely")
            elif zone_ == 1 and noise(np.array(i/17), np.array(k/17), 1252) > .05: l = ("glycine_mur", "glycine_mur", "lierre_ely")
            elif arbre[i, k] and u < .35: l = ("racines_mur",); L = 1
            else: l = ("lierre_ely", "lierre_long", "lierre_ely", "mousse_mur" if zone_ in (1, 3) else "lierre_long")
            for y in range(max(bas, top-L), top+1):
                m_ = pick(*l)
                if m_ == "mousse_mur" and y < top and R.random() < .72: continue   # la mousse coiffe le haut des rochers, elle ne tapisse pas
                if V[i, k, y-Y0] == 0 and (V[i+dx, k+dz, y-Y0] == 0 or V[i+dx, k+dz, y-Y0] > 3 and y <= hv[i, k]) and not (l[0] == "glycine_mur" and (top-y) % 2): V[i, k, y-Y0] = pid(f"o:{m_}[facing={nom}]"); n += 1
    print("  lianes", n)
# ------------------------------------------------------------------ la cite : ses vieilles plantes deviennent les nouvelles
VIEUX = {"verdure_a": ("lierre_ely", "lierre_long"), "verdure_b": ("lierre_long",), "verdure_fleurie": ("glycine_mur", "lierre_ely"), "glycine_cascade": ("glycine_mur",), "glycine_rose": ("glycine_mur",), "glycine_lilas": ("glycine_mur",), "lierre": ("lierre_ely",), "lierre_fleuri": ("glycine_mur", "lierre_ely"), "buisson_rose": ("azalee_ely", "azalee_pale"), "buisson_blanc": ("azalee_pale", "laurier_rose"), "buisson_ely": ("arbuste", "camelia"), "lavande": ("lavande_ely",), "marguerites": ("marguerites_ely",), "genet": ("genet_ely",), "herbe_seche": ("herbe_doree",), "bruyere": ("campanules", "oeillets"), "lys_blanc": ("lys_ely",), "roseau": ("roseau_ely",), "herbe_dune": ("herbe_dune_ely",), "lotus": ("lotus_ely",), "nenuphar_fleuri": ("lotus_bouton",), "lily_pad": ("nenuphars_ely",), "fern": ("fougere_ely", "petite_fougere"), "short_grass": ("herbe_ely",), "pink_petals": ("petales_ely",)}
def rajeunit():
    from plantes import P as PL; m = np.zeros(65536, bool); t = {}
    for i, s in enumerate(list(PAL)):
        b = s.replace("o:", "").split("[")[0]
        if b in VIEUX and (s[:2] == "o:" or b in ("lily_pad", "fern", "short_grass", "pink_petals")): m[i] = True; f = s.split("facing=")[1].split("]")[0].split(",")[0] if "facing=" in s else "north"; t[i] = [pid("o:"+n+(f"[facing={f}]" if PL[n]["genre"] == "mur" else "")) for n in VIEUX[b]]
    for i, k in zip(*np.nonzero(m[V].any(2))): c = V[i, k]; [c.__setitem__(j, t[int(c[j])][int(R.integers(len(t[int(c[j])])))]) for j in np.flatnonzero(m[c])]
def arbre_ici(nom, x, z, y=None, t=None): return plante(nom, int(x), int(z), y if y is not None else int(H[I(x, z)])+1, t, 1.)
# ------------------------------------------------------------------ la pepiniere : chaque variante, avec son nom
PEP = (108, 433, 172, 196)     # x, z, largeur, profondeur (trouve par choix_pepiniere)
def pepiniere():
    """Un jardin botanique : des rangees d'arbres le long d'allees de terre, un panneau devant chacun."""
    x0, z0, w, d = PEP; i0, k0 = I(x0, z0)
    if not (0 <= i0 and 0 <= k0 and i0+w < N and k0+d < N): return
    s = (slice(i0, i0+w), slice(k0, k0+d)); h = nd.gaussian_filter(H[s].astype(float), 9); e = np.minimum(np.minimum(np.arange(w), np.arange(w)[::-1])[:, None], np.minimum(np.arange(d), np.arange(d)[::-1])[None, :]); q = np.clip(e/10, 0, 1); f = (H[s]+.5*DEMI[s])*(1-q)+h*q; l = np.rint(f*2)/2; H[s] = np.floor(l).astype(np.int16); DEMI[s] = l % 1 > 0; V[s] = 0; T[s] = np.array([pid(n) for n in ("o:gazon_frais", "o:herbe_rase", "o:gazon_ombre")], np.uint16)[plaques((("a", 1.2, 15), ("b", .8, 11), ("c", .62, 9)), np.ones((N, N), bool), 1900).reshape(N, N)[s]]; WL[s] = 0; lit_[s] = False; eau_[s] = False; USED[s] = True
    x, z, prof = 4., 5., 0
    for n, m in MODELES.items():
        if n[:4] == "dieu": continue
        l = 2*m.r+3
        if x+l > w-3: x = 4.; z += prof+5; prof = 0
        if z+l > d-3: print("  pepiniere pleine a", n); break
        a, b = int(x0+x+m.r+1), int(z0+z+m.r+2); i, k = I(a, b); arbre_ici(n, a, b, int(H[i, k])+1, 0); prof = max(prof, l); p = P(a, int(H[I(a, z0+z)]), int(z0+z)); p.signe(0, 1, 0, 8, "sign.onepiecemod.arbre_"+n); x += l
        for u in range(int(x0+x-l), int(x0+x)): [T.__setitem__(I(u, z0+z-v), pid("o:terre_brune" if (u*7+v*3) % 5 else "o:gravier_ely")) for v in (1, 2, 3)]; [SENTIER.__setitem__(I(u, z0+z-v), True) for v in (1, 2, 3)]
    print("  pepiniere", x0, z0, "->", x0+w, z0+int(z+prof))
def choix_pepiniere():
    """Le carre de prairie le plus plat, loin de la cite."""
    w, d = PEP[2:]; f = lambda a: nd.uniform_filter(a.astype(np.float32), (w, d), mode="constant", cval=9); h = H.astype(np.float32); m = nd.uniform_filter(h, (w, d)); v = nd.uniform_filter(h*h, (w, d))-m*m+400*f((S < 12) | (WL > 0) | USED)+60*f(BIO != 5); v[:w//2+20] = v[-w//2-20:] = 9e9; v[:, :d//2+20] = v[:, -d//2-20:] = 9e9; i, k = np.unravel_index(np.argmin(v), v.shape); return int(i+X0-w//2), int(k+Z0-d//2), w, d
def planter():
    import time; t = time.time(); dit = lambda s: print(f"  {s} ({time.time()-t:.0f} s)")
    sentiers(); dit("sentiers")
    if os.environ.get("ILE_PEP", "1") == "1" and N > 1000: pepiniere()
    bassins(26); semis(GRANDS, 3.4, gene=.03); dit("grands"); bord_de_falaise(); semis(MOYENS, 6.5, 6); dit("moyens"); semis(PETITS, 5.5, 6, .06); dit("petits"); bambouseraie(); rochers(1100); bois(26); lianes(); sols_d_ombre(); dalles(); tapis(); rajeunit(); dit("fini"); print("arbres", len(PLANTES), "cases d'arbre", int(np.isin(V, [i for i, s in enumerate(PAL) if s[:8] == "o:arbre_"]).sum()) if N < 1000 else "")
