"""L'apercu en relief : pose les plantes et les branches par-dessus l'image du lanceur de rayons (tools/ile0/moteur.py, vue)."""
import ctypes, os, re, sys; import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from plantes import P; from textures import TEX
import moteur as M
QUAD = np.dtype([("p", "f4", (4, 3)), ("uv", "f4", (4, 2)), ("c", "f4", (4, 3)), ("tex", "i4"), ("fl", "i4")]); SO = None
ESS = ["", "cerisier", "olivier", "pin", "cypres", "erable", "figuier", "bambou"]; NT = list(TEX)
ECO = {i: NT.index("canne" if n == "bambou" else "ecorce_"+n) for i, n in enumerate(ESS) if n}
def quads(f): a = np.zeros(len(f.q), QUAD); [a.__setitem__(i, (p, uv, c, NT.index(t), fl)) for i, (p, uv, t, c, n, fl) in enumerate(f.q)]; return a
CACHE = {}; TX = np.ascontiguousarray(np.stack([np.kron(TEX[n], np.ones((32//len(TEX[n]),)*2+(1,), np.uint8)) for n in NT]))
def bruit(x, z, g):
    """Le meme bruit que Vegetation.java : un reseau de hasards, lisse."""
    xi, zi = np.floor(x).astype(np.int64), np.floor(z).astype(np.int64); a, b = x-xi, z-zi; a = a*a*(3-2*a); b = b*b*(3-2*b)
    def h(i, k): v = (i*374761393+k*668265263+g*1274126177) & 0xffffffff; v = ((v ^ (v >> 13))*1103515245) & 0xffffffff; return ((v ^ (v >> 16)) & 1023)/1023.
    return (h(xi, zi)*(1-a)+h(xi+1, zi)*a)*(1-b)+(h(xi, zi+1)*(1-a)+h(xi+1, zi+1)*a)*b
def teinte(p, x, y, z, couv):
    t = np.array(p["teintes"], float)/255; g = p["grain"]; n = bruit(x/g+y/(g*2.), z/g-y/(g*2.), 1)*.62+bruit(x/2.3+y*.7, z/2.3-y*.4, 2)*.38; n = np.clip((n-.5)*1.5+.5, 0, .999)*(len(t)-1); i = n.astype(int); f = (n-i)[:, None]; return (t[i]*(1-f)+t[i+1]*f)*(1-.085*couv)[:, None]
def tables():
    n = len(M.PAL); T = np.zeros((3, n+8), np.uint8); omb = np.zeros(n+4100, np.uint8); L = {}
    for i, s in enumerate(M.PAL):
        if s[:7] == "@coffre": g_, c_ = s.split("|")[1:3]; s = f"o:coffre_{'roi' if g_ == 'roi' else 'antique'}[facing={c_}]"
        if s[:2] != "o:":
            if i > 2 and not re.search("glass|door|fence|torch|carpet|petals|grass$|fern|lantern|chain|button|pad", s): T[2, i] = 255
            continue
        b = s[2:].split("[")[0]
        if b.startswith("arbre_"): omb[i] = 200; continue
        if b == "ecume": continue
        if b.startswith("branche_"): m = re.search(r"parent=(\d+),rayon=(\d+)", s); T[0, i] = ESS.index(b[8:]); T[1, i] = int(m[1]); T[2, i] = int(m[2]); omb[i] = min(230, 20*int(m[2]))
        elif b in P: p_ = P[b]; p_ = {**p_, "formes": p_["formes"][1:] if re.search("(lit|open)=true", s) else p_["formes"][:1]} if p_["genre"] in ("feu", "coffre") else p_; f_ = re.search(r"facing=(\w+)", s); L[i] = (p_, ["north", "east", "south", "west"].index(f_[1]) if f_ else -1, "bas=true" in s); omb[i] = 175 if P[b]["genre"] == "feuillage" else 0
        elif b != "tronc_corps": T[2, i] = 255
    return T, omb, L
EXTRA = []   # (facettes, origine) : des arbres montres sans etre dans le volume
COTES = np.array([.6, .6, .5, 1., .8, .8], np.float32); FEU_ = np.array([.70, .70, .56, 1., .85, .85], np.float32)
def facettes(F, tex, teinte, niv=13):
    """Les faces d'un arbre sculpte (sculpte.Arbre.blocs) en facettes a tracer ; tex : une image par matiere ; teinte : rvb du feuillage."""
    Q = np.zeros(len(F), QUAD); d = F["d"]; ax = d >> 1; A = np.array([0, 1, 1, 0]); B = np.array([0, 0, 1, 1]); inv = np.isin(d, (1, 3, 4)); k = np.where(inv[:, None], 3-np.arange(4)[None], np.arange(4)[None]); u = np.where(A[k] == 1, F["u1"][:, None], F["u0"][:, None])/4.; v = np.where(B[k] == 1, F["v1"][:, None], F["v0"][:, None])/4.; p = np.repeat(F["plan"][:, None]/4., 4, 1)
    x = np.where(ax[:, None] == 0, p, u)+F["x"][:, None]; y = np.where(ax[:, None] == 1, p, v)+F["y"][:, None]; z = np.where(ax[:, None] == 0, u, np.where(ax[:, None] == 1, v, p))+F["z"][:, None]; Q["p"] = np.stack([x, y, z], -1); h = ((F["x"]*7+F["y"]*13+F["z"]*5+d) & 1)[:, None]; Q["uv"][..., 0] = np.where(h == 1, 1-u, u); Q["uv"][..., 1] = 1-v
    Q["tex"] = np.array([NT.index(t) for t in tex])[F["tex"]]; from sculpte import NUANCE; k = np.array(NUANCE.get(tex[1], (1, 1, 1))); feu = (F["tex"] == 1)[:, None]; t_ = F["ton"][:, None]/niv; c = np.where(feu, (t_*FEU_[d][:, None])**k*np.array(teinte)[None]/255, t_*COTES[d][:, None]); Q["c"] = c[:, None, :]; return Q
MQ = {}
def morceaux(c, f, w, h, fov, far, tex, prof, out, VV, dec, X0, Z0):
    """Les arbres sculptes poses dans le volume, morceau par morceau."""
    lut = np.full(65536, -1, np.int32); L = []
    for i, s in enumerate(M.PAL):
        if s[:8] == "o:arbre_": lut[i] = len(L); L.append(s)
    if not L: return 0
    from arbres_poses import MODELES, TEINTES, TRONC2; q = lambda a: a.ctypes.data_as(ctypes.c_void_p)
    par = []
    for s in L: b, e = s[8:-1].split("["); e = dict(x.split("=") for x in e.split(",")); k = 0; n = b; m = re.match(r"(.+)_(\d+)$", b); (n, k) = (m[1], int(m[2])) if m and m[1] in MODELES else (n, 0); par.append((n, int(e.get("tour", 0)), 256*k+int(e["b"])*16+int(e["a"])))
    A = np.argwhere(lut[VV] >= 0); ids = lut[VV[A[:, 0], A[:, 1], A[:, 2]]]; xyz = (A+dec)[:, [0, 2, 1]]; m = (xyz-c[:3])@f > -3; xyz, ids = xyz[m], ids[m]; pn = np.array([p[2] for p in par]); g = {}; tot = 0
    for i, p in enumerate(par): g.setdefault(p[:2], []).append(i)
    for (n, t), l in g.items():
        e = np.isin(ids, l)
        if not e.any(): continue
        m = MODELES[n]
        if (n, t) not in MQ:
            F = m.faces.copy(); o = np.repeat(m.cases, np.diff(m.debut), 0); F["x"] -= o[:, 0]; F["y"] -= o[:, 1]; F["z"] -= o[:, 2]
            Q = facettes(F, [m.tb, m.tf, "mousse", TRONC2(n)], (255, 255, 255)); d = F["d"].astype(int); d2 = d.copy()
            for _ in range(t): x = Q["p"][..., 0].copy(); Q["p"][..., 0] = 1-Q["p"][..., 2]; Q["p"][..., 2] = x; d2 = np.array([4, 5, 2, 3, 1, 0])[d2]
            Q["c"] *= np.where(F["tex"] == 1, FEU_[d2]/FEU_[d], COTES[d2]/COTES[d])[:, None, None]; MQ[n, t] = Q, F["tex"] == 1
        Q, feu = MQ[n, t]; P_ = pn[ids[e]]; O = xyz[e]; a, b = m.debut[P_], m.debut[P_+1]; k = b-a; j = np.repeat(a-np.r_[0, np.cumsum(k)[:-1]], k)+np.arange(k.sum()); R = Q[j]; o = np.repeat(O, k, 0); T, gr = TEINTES[m.tf]; T = np.array(T, float)/255; x, y, z = (O[:, 0]+X0).astype(float), O[:, 1].astype(float), (O[:, 2]+Z0).astype(float); v = np.clip((bruit(x/gr+y/(gr*2), z/gr-y/(gr*2), 1)-.5)*1.5+.5, 0, .999)*(len(T)-1); ii = v.astype(int); v = (v-ii)[:, None]; col = np.repeat(T[ii]*(1-v)+T[ii+1]*v, k, 0)
        R["c"] = np.where(feu[j][:, None, None], R["c"]*col[:, None, :], R["c"]); tot += len(R); un = np.array([[0, 0, 0, 0, 1, 1, 1]], np.float32); cc = np.array([*c], float); s_ = np.argsort((o[:, 0]//12)*4096+(o[:, 2]//12), kind="stable"); R, o = R[s_], o[s_]
        for w_, oo in zip(np.array_split(R, max(1, len(R)//3000)), np.array_split(o, max(1, len(R)//3000))): w_ = np.ascontiguousarray(w_).copy(); d_ = np.floor(oo.mean(0)); w_["p"] += (oo-d_).astype(np.float32)[:, None, :]; un[0, :3] = d_; SO.trace2(q(w_), ctypes.c_long(len(w_)), q(un), q(cc), w, h, ctypes.c_double(fov), ctypes.c_double(far), tex, q(prof), q(out))
    return tot
def f_cam(c): v = c[3:]-c[:3]; return v/np.linalg.norm(v)
def vagues(cc, f, w, h, fov, far, tex, prof, out, VV, dec):
    """L'ecume : une facette par case, comme dans client/Vegetation.java."""
    lut = np.full((65536, 5), -1, np.int16)
    for i, s in enumerate(M.PAL):
        if s[:8] == "o:ecume[": e = dict(x.split("=") for x in s[8:-1].split(",")); lut[i] = [int(e[k]) for k in "abcd"]+[e["sable"] == "true"]
    A = np.argwhere(lut[VV, 0] >= 0)
    if not len(A): return 0
    v = lut[VV[A[:, 0], A[:, 1], A[:, 2]]].astype(int); xyz = (A+dec)[:, [0, 2, 1]].astype(float); g = (xyz-cc[:3])@f > 1; v, xyz = v[g], xyz[g]; Q = np.zeros(len(v), QUAD); enz = np.abs(v[:, 2]+v[:, 3]-v[:, 0]-v[:, 1]) > np.abs(v[:, 1]+v[:, 2]-v[:, 0]-v[:, 3]); y = np.where(v[:, 4], .015, -.06)
    for i in range(4): x, z = int(i > 1), int(i in (1, 2)); Q["p"][:, i] = xyz+np.stack([np.full(len(v), x), y, np.full(len(v), z)], 1); Q["uv"][:, i, 0] = (np.where(enz, xyz[:, 2]+M.Z0, xyz[:, 0]+M.X0) % 4+np.where(enz, z, x))/4; Q["uv"][:, i, 1] = v[:, i]/8
    Q["c"] = 1; Q["tex"] = NT.index("ecume"); q = lambda a: a.ctypes.data_as(ctypes.c_void_p); o = np.argsort((xyz[:, 0]//32)*4096+(xyz[:, 2]//32), kind="stable"); Q, xyz = Q[o], xyz[o]; un = np.array([[0, 0, 0, 0, 1, 1, 1]], np.float32)
    for w_, oo in zip(np.array_split(Q, max(1, len(Q)//600)), np.array_split(xyz, max(1, len(Q)//600))): w_ = np.ascontiguousarray(w_).copy(); d_ = np.floor(oo.mean(0)); w_["p"] -= d_.astype(np.float32); un[0, :3] = d_; SO.trace2(q(w_), ctypes.c_long(len(w_)), q(un), q(cc), w, h, ctypes.c_double(fov), ctypes.c_double(far), tex, q(prof), q(out))
    return len(Q)
def relief(cam, to, w, h, fov, far, prof, out):
    global SO
    SO = SO or ctypes.CDLL("/tmp/ile/vege.so"); q = lambda a: a.ctypes.data_as(ctypes.c_void_p); T, _, L = tables(); X0, Z0, Y0, N = M.X0, M.Z0, M.Y0, M.N; c = np.array([cam[0]-X0, cam[1], cam[2]-Z0, to[0]-X0, to[1], to[2]-Z0], float); R = 230; i0, k0 = int(c[0]), int(c[2]); s0 = (slice(max(0, i0-R), max(0, i0+R)), slice(max(0, k0-R), max(0, k0+R))); VV = M.V[s0]
    dec = np.array([max(0, i0-R), max(0, k0-R), Y0]); lut = np.zeros(65536, bool); lut[list(L)+[i for i in range(len(M.PAL)) if T[0, i]]] = True; A = np.argwhere(lut[VV]); ids = VV[A[:, 0], A[:, 1], A[:, 2]]; A = A+dec; xyz = A[:, [0, 2, 1]]
    d = xyz-c[:3]; f = c[3:]-c[:3]; f /= np.linalg.norm(f); m = (d@f > -3); xyz, ids = xyz[m], ids[m]; feu = np.zeros(65536, bool); feu[[i for i in L if L[i][0]["genre"] == "feuillage"]] = True; tex = q(TX); cc = np.array([*c], float)
    br = xyz[T[0][ids] > 0].astype(np.int32).copy(); nb = 0
    if len(br):
        n = SO.bois; n.restype = ctypes.c_long; k = n(q(M.V), q(M.H), N, M.NY, Y0, q(T[0]), q(T[1]), q(T[2]), q(br), ctypes.c_long(len(br))); Q = np.zeros(k, QUAD); SO.copie(q(Q)); Q["tex"] = np.array([ECO.get(i, 0) for i in range(8)])[Q["tex"]]; un = np.array([[0, 0, 0, 0, 1, 1, 1]], np.float32); nb = k; Qs = np.array_split(Q, max(1, k//3000))
        for e in Qs: e = np.ascontiguousarray(e); o = e["p"].mean((0, 1)); e["p"] -= np.floor(o).astype(np.float32); un[0, :3] = np.floor(o); SO.trace2(q(e), ctypes.c_long(len(e)), q(un), q(cc), w, h, ctypes.c_double(fov), ctypes.c_double(far), tex, q(prof), q(out))
    for e, o in EXTRA:   # les arbres sculptes : des facettes toutes pretes
        if np.linalg.norm(np.array(o, float)[[0, 2]]-c[[0, 2]]) > far+30: continue
        un = np.array([[*o, 0, 1, 1, 1]], np.float32); nb += len(e)
        for w_ in np.array_split(e, max(1, len(e)//3000)): w_ = np.ascontiguousarray(w_).copy(); d_ = np.floor(w_["p"].mean((0, 1))); w_["p"] -= d_.astype(np.float32); un[0, :3] = np.array(o)+d_; SO.trace2(q(w_), ctypes.c_long(len(w_)), q(un), q(cc), w, h, ctypes.c_double(fov), ctypes.c_double(far), tex, q(prof), q(out))
    nb += morceaux(c, f, w, h, fov, far, tex, prof, out, VV, dec, X0, Z0)
    tot = 0; r0 = (xyz[:, 0]*73856093 ^ xyz[:, 1]*19349663 ^ xyz[:, 2]*83492791) & 0x7fffffff; r0 = (r0 ^ (r0 >> 7))*1103515245 >> 5 & 0xffff
    for i, (p, face, bas) in L.items():
        m = np.flatnonzero(ids == i)
        if not len(m): continue
        a = xyz[m].astype(np.float32); a[:, 1] -= .5*bas; couv = np.zeros(len(m))
        if p["genre"] == "feuillage":
            for dy in (1, 2, 3): y = np.minimum(xyz[m][:, 1]-Y0+dy, M.NY-1); couv += feu[M.V[xyz[m][:, 0], xyz[m][:, 2], y]]
        col = teinte(p, a[:, 0]+X0, a[:, 1], a[:, 2]+Z0, couv) if "teintes" in p else np.ones((len(m), 3)); rot = (r0[m] >> 4) % 4 if face < 0 else np.full(len(m), face)
        for v, f in enumerate(p["formes"]):
            e = r0[m] % len(p["formes"]) == v
            if not e.any(): continue
            if (id(f)) not in CACHE: CACHE[id(f)] = quads(f)
            Q = CACHE[id(f)]; I_ = np.ascontiguousarray(np.concatenate([a[e], rot[e][:, None], col[e]], 1).astype(np.float32)); tot += len(Q)*len(I_); SO.trace(q(Q), ctypes.c_long(len(Q)), q(I_), ctypes.c_long(len(I_)), q(cc), w, h, ctypes.c_double(fov), ctypes.c_double(far), tex, q(prof), q(out))
    nb += vagues(cc, f_cam(c), w, h, fov, far, tex, prof, out, VV, dec)
    print("relief :", nb, "facettes de bois,", tot, "de plantes")
