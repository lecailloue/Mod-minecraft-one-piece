"""L'apercu en relief : pose les plantes et les branches par-dessus l'image du lanceur de rayons (tools/ile0/moteur.py, vue)."""
import ctypes, os, re, sys; import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from plantes import P; from textures import TEX
import moteur as M
QUAD = np.dtype([("p", "f4", (4, 3)), ("uv", "f4", (4, 2)), ("c", "f4", (4, 3)), ("tex", "i4"), ("fl", "i4")]); SO = None
ESS = ["", "cerisier", "olivier", "pin", "cypres", "erable", "figuier", "bambou"]; NT = list(TEX)
ECO = {i: NT.index("canne" if n == "bambou" else "ecorce_"+n) for i, n in enumerate(ESS) if n}
def quads(f): a = np.zeros(len(f.q), QUAD); [a.__setitem__(i, (p, uv, c, NT.index(t), fl)) for i, (p, uv, t, c, n, fl) in enumerate(f.q)]; return a
CACHE = {}; TX = np.ascontiguousarray(np.stack([np.kron(TEX[n], np.ones((2, 2, 1), np.uint8)) for n in NT])); CUBES = [n for n, p in P.items() if "cubes" in p]; FP = np.zeros((len(CUBES)+1, 16), np.float32)
for i, n in enumerate(CUBES, 1): p = P[n]; ECO[7+i] = NT.index(p["cubes"][2]); t = p["teintes"]; FP[i, :4] = (*p["cubes"][:2], p["grain"], len(t)); FP[i, 4:4+3*len(t)] = np.array(t).ravel()/255.
def bruit(x, z, g):
    """Le meme bruit que Vegetation.java : un reseau de hasards, lisse."""
    xi, zi = np.floor(x).astype(np.int64), np.floor(z).astype(np.int64); a, b = x-xi, z-zi; a = a*a*(3-2*a); b = b*b*(3-2*b)
    def h(i, k): v = (i*374761393+k*668265263+g*1274126177) & 0xffffffff; v = ((v ^ (v >> 13))*1103515245) & 0xffffffff; return ((v ^ (v >> 16)) & 1023)/1023.
    return (h(xi, zi)*(1-a)+h(xi+1, zi)*a)*(1-b)+(h(xi, zi+1)*(1-a)+h(xi+1, zi+1)*a)*b
def teinte(p, x, y, z, couv):
    t = np.array(p["teintes"], float)/255; g = p["grain"]; n = bruit(x/g+y/(g*2.), z/g-y/(g*2.), 1)*.62+bruit(x/2.3+y*.7, z/2.3-y*.4, 2)*.38; n = np.clip((n-.5)*1.5+.5, 0, .999)*(len(t)-1); i = n.astype(int); f = (n-i)[:, None]; return (t[i]*(1-f)+t[i+1]*f)*(1-.085*couv)[:, None]
def tables():
    n = len(M.PAL); T = np.zeros((4, n+8), np.uint8); omb = np.zeros(n+4100, np.uint8); L = {}
    for i, s in enumerate(M.PAL):
        if s[:2] != "o:":
            if i > 2 and not re.search("glass|door|fence|torch|carpet|petals|grass$|fern|lantern|chain|button|pad", s): T[2, i] = 255
            continue
        b = s[2:].split("[")[0]
        if b.startswith("branche_"): m = re.search(r"parent=(\d+),rayon=(\d+)", s); T[0, i] = ESS.index(b[8:]); T[1, i] = int(m[1]); T[2, i] = int(m[2]); omb[i] = min(230, 20*int(m[2]))
        elif b in CUBES: T[3, i] = CUBES.index(b)+1; omb[i] = 190
        elif b in P: L[i] = (P[b], ["north", "east", "south", "west"].index(s.split("facing=")[1][:-1]) if "facing=" in s else -1); omb[i] = 175 if P[b]["genre"] == "feuillage" else 0
        elif b != "tronc_corps": T[2, i] = 255
    return T, omb, L
def relief(cam, to, w, h, fov, far, prof, out):
    global SO
    SO = SO or ctypes.CDLL("/tmp/ile/vege.so"); q = lambda a: a.ctypes.data_as(ctypes.c_void_p); T, _, L = tables(); X0, Z0, Y0, N = M.X0, M.Z0, M.Y0, M.N; c = np.array([cam[0]-X0, cam[1], cam[2]-Z0, to[0]-X0, to[1], to[2]-Z0], float); R = 230; i0, k0 = int(c[0]), int(c[2]); s0 = (slice(max(0, i0-R), max(0, i0+R)), slice(max(0, k0-R), max(0, k0+R))); VV = M.V[s0]
    dec = np.array([max(0, i0-R), max(0, k0-R), Y0]); lut = np.zeros(65536, bool); lut[list(L)+[i for i in range(len(M.PAL)) if T[0, i] or T[3, i]]] = True; A = np.argwhere(lut[VV]); ids = VV[A[:, 0], A[:, 1], A[:, 2]]; A = A+dec; xyz = A[:, [0, 2, 1]]
    d = xyz-c[:3]; f = c[3:]-c[:3]; f /= np.linalg.norm(f); m = (d@f > -3); xyz, ids = xyz[m], ids[m]; feu = np.zeros(65536, bool); feu[[i for i in L if L[i][0]["genre"] == "feuillage"]] = True; tex = q(TX); cc = np.array([*c], float)
    br = xyz[(T[0][ids] > 0) | (T[3][ids] > 0)].astype(np.int32).copy(); nb = 0
    if len(br):
        n = SO.bois; n.restype = ctypes.c_long; k = n(q(M.V), q(M.H), N, M.NY, Y0, q(T[0]), q(T[1]), q(T[2]), q(T[3]), q(FP), X0, Z0, q(br), ctypes.c_long(len(br))); Q = np.zeros(k, QUAD); SO.copie(q(Q)); Q["tex"] = np.array([ECO.get(i, 0) for i in range(8+len(CUBES))])[Q["tex"]]; un = np.array([[0, 0, 0, 0, 1, 1, 1]], np.float32); nb = k; Qs = np.array_split(Q, max(1, k//3000))
        for e in Qs: e = np.ascontiguousarray(e); o = e["p"].mean((0, 1)); e["p"] -= np.floor(o).astype(np.float32); un[0, :3] = np.floor(o); SO.trace2(q(e), ctypes.c_long(len(e)), q(un), q(cc), w, h, ctypes.c_double(fov), ctypes.c_double(far), tex, q(prof), q(out))
    tot = 0; r0 = (xyz[:, 0]*73856093 ^ xyz[:, 1]*19349663 ^ xyz[:, 2]*83492791) & 0x7fffffff; r0 = (r0 ^ (r0 >> 7))*1103515245 >> 5 & 0xffff
    for i, (p, face) in L.items():
        m = np.flatnonzero(ids == i)
        if not len(m): continue
        a = xyz[m].astype(np.float32); couv = np.zeros(len(m))
        if p["genre"] == "feuillage":
            for dy in (1, 2, 3): y = np.minimum(xyz[m][:, 1]-Y0+dy, M.NY-1); couv += feu[M.V[xyz[m][:, 0], xyz[m][:, 2], y]]
        col = teinte(p, a[:, 0]+X0, a[:, 1], a[:, 2]+Z0, couv) if "teintes" in p else np.ones((len(m), 3)); rot = (r0[m] >> 4) % 4 if face < 0 else np.full(len(m), face)
        for v, f in enumerate(p["formes"]):
            e = r0[m] % len(p["formes"]) == v
            if not e.any(): continue
            if (id(f)) not in CACHE: CACHE[id(f)] = quads(f)
            Q = CACHE[id(f)]; I_ = np.ascontiguousarray(np.concatenate([a[e], rot[e][:, None], col[e]], 1).astype(np.float32)); tot += len(Q)*len(I_); SO.trace(q(Q), ctypes.c_long(len(Q)), q(I_), ctypes.c_long(len(I_)), q(cc), w, h, ctypes.c_double(fov), ctypes.c_double(far), tex, q(prof), q(out))
    print("relief :", nb, "facettes de bois,", tot, "de plantes")
