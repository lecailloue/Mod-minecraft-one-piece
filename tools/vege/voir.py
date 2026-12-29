import sys, pickle, ctypes, numpy as np; sys.path[:0] = ["tools/vege", "tools/ile0"]
from PIL import Image; import atelier; from atelier import TEX
NT = list(TEX); TX = np.ascontiguousarray(np.stack([np.kron(TEX[n], np.ones((32//len(TEX[n]),)*2+(1,), np.uint8)) for n in NT]))
Q_ = np.dtype([("p", "f4", (4, 3)), ("uv", "f4", (4, 2)), ("c", "f4", (4, 3)), ("tex", "i4"), ("fl", "i4")]); SO = ctypes.CDLL("/tmp/ile/vege.so"); g = lambda a: a.ctypes.data_as(ctypes.c_void_p)
def vue(nom, az, el, fov=30, W=760, dist=None, cible=None, z=1., dy=0., alpha=False, D=None):
    from sculptures import lire; D = D or lire()
    F = D[nom]; Q = np.zeros(len(F), Q_)
    for i, (p, uv, t, c, n, fl) in enumerate(F): Q[i] = (p, uv, c, NT.index(t), fl)
    P = Q["p"].reshape(-1, 3); lo, hi = P.min(0), P.max(0); c = (lo+hi)/2 if cible is None else np.array(cible); c[1] += dy; R = np.linalg.norm(hi-lo)/2; d = dist or R/np.tan(np.radians(fov/2))*1.02*z; a, e = np.radians((az, el)); o = c+d*np.array([-np.sin(a)*np.cos(e), np.sin(e), -np.cos(a)*np.cos(e)])
    S = 2*W if W > 100 else 8*W; out = np.zeros((S, S, 3), np.uint8); y = np.linspace(0, 1, S)[:, None, None]; out[:] = (np.array([150, 172, 220])*(1-y)+np.array([196, 204, 224])*y); prof = np.full((S, S), 1e9, np.float32); un = np.array([[0, 0, 0, 0, 1, 1, 1]], np.float32); cam = np.array([*o, *c], float)
    SO.trace2(g(Q), ctypes.c_long(len(Q)), g(un), g(cam), S, S, ctypes.c_double(fov), ctypes.c_double(900), g(TX), g(prof), g(out))
    if alpha: a = np.dstack([out, (prof < 1e8)*255]).astype(float).reshape(W, 8, W, 8, 4).transpose(0, 2, 1, 3, 4).reshape(W, W, 64, 4); m = a[..., 3:]/255; q = m.mean(2); return np.dstack([(a[..., :3]*m).sum(2)/np.maximum(m.sum(2), 1), (q > .4)*255]).astype(np.uint8)
    return Image.fromarray(out).resize((W, W), Image.LANCZOS)
if __name__ == "__main__":
    L = [vue(sys.argv[1], *map(float, a.split(",")[:2]), z=float((a.split(",")+[1])[2]), dy=float((a.split(",")+[0,0])[3]) if a.count(',')>2 else 0) for a in sys.argv[2:]]; o = Image.new("RGB", (sum(i.width for i in L), L[0].height)); x = 0
    for i in L: o.paste(i, (x, 0)); x += i.width
    o.save("/tmp/ile/sc.png")
