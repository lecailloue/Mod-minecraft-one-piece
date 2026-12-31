"""L'ecume autour de l'ile et des rochers, les voiles blancs des chutes et leurs bouillons, la liste des chutes pour le bruit de l'eau."""
from flore import *
CHUTES = []
def ecume():
    v62, v63 = V[..., 62], V[..., 63]; eau_ = (H < 62) & ((v62 == 0) | (v62 == 2)) & (WL <= 62); lab, n = nd.label(eau_); t = np.bincount(lab.ravel()); grand = np.zeros(n+1, bool); grand[1:] = t[1:] > 4000; mer = grand[lab]; del lab
    d = nd.distance_transform_edt(mer)-nd.distance_transform_edt(~mer); d = np.where(d > 0, d-.5, d+.5); d = np.clip(nd.gaussian_filter(d, 1.0), -4, 9); coin = (d+np.roll(d, 1, 0)+np.roll(d, 1, 1)+np.roll(np.roll(d, 1, 0), 1, 1))/4
    q = np.clip(np.rint((coin+1.2)/.6), 0, 8).astype(np.int32); a, b, c, e = q, np.roll(q, -1, 1), np.roll(np.roll(q, -1, 0), -1, 1), np.roll(q, -1, 0); lo = np.minimum(np.minimum(a, b), np.minimum(c, e)); hi = np.maximum(np.maximum(a, b), np.maximum(c, e)); ici = (lo < 8) & (hi > 0) & (v63 == 0) & ~((hi == lo) & (hi < 4))
    quai = nd.binary_dilation(USED & (plage < .5) & (H >= 63), iterations=2) & (np.abs(X-46) < 230) & (Z > 375); ici &= ~quai; ici[:3] = ici[-3:] = False; ici[:, :3] = ici[:, -3:] = False; plat_ = (H == 62) & (S < 40) & (plage > .4); k_ = ((a*9+b)*9+c)*9+e; n = 0
    for m, s in ((ici & mer, "false"), (ici & plat_ & ~mer, "true")):
        i, j = np.nonzero(m); u, inv = np.unique(k_[i, j], return_inverse=True)
        if len(u): ids = np.array([pid(f"o:ecume[a={w//729},b={w//81%9},c={w//9%9},d={w%9},sable={s}]") for w in map(int, u)], np.uint16); V[i, j, 63] = ids[inv.ravel()]
        n += len(i)
    print("ecume", n, "cases, palette", len(PAL))
def cascades():
    t = pid("water[level=8]"); mou = np.zeros(65536, bool); mou[0:2] = True; mou[[i for i, n in enumerate(PAL) if n[:8] in ("o:lierre", "o:liane_", "o:ecume[")]] = True; c = [(x, z) for x in range(4, N-4) if (V[x] == t).any() for z in np.flatnonzero((V[x] == t).any(1)) if 4 < z < N-4]; n = b = 0; h = np.zeros((N, N), int); y0 = np.zeros((N, N), int)
    for i, k in c:
        js = np.flatnonzero(V[i, k] == t); h[i, k] = len(js) if len(js) >= 4 else 0; y0[i, k] = js[0]
        if len(js) < 4: continue
        for f, (dx, dz) in D4.items(): w = V[i+dx, k+dz]; o_ = js[mou[w[js]]]; w[o_] = pid(f"o:voile_eau[facing={f}]"); n += len(o_)
        for a in range(-3, 4):
            for e in range(-3, 4):
                d = np.hypot(a, e); w = V[i+a, k+e]; j = int(js[0])
                if d < 3.4 and R_.random() < 1.-.28*d and mou[w[j]] and H[i+a, k+e] < j-1 and w[j-1] in (0, 2): w[j] = pid("o:bouillon_eau"); b += 1
    l, q = nd.label(nd.binary_dilation(h > 0, iterations=2))
    for a in range(1, q+1): m = (l == a) & (h > 0); m.sum() >= 2 and CHUTES.append([int(round(np.average(X[m], weights=h[m]))), int(y0[m].min()), int(round(np.average(Z[m], weights=h[m]))), int((y0[m]+h[m]).max()-y0[m].min())])
    print("cascades", n, "voiles,", b, "bouillons,", len(CHUTES), "chutes")
