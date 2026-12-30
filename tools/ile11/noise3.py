"""Un bruit lisse a trois dimensions, repetable."""
import numpy as np
_T = {}
def bruit(x, y, z, g):
    if g not in _T: _T[g] = np.random.default_rng(g).uniform(-1, 1, (32, 32, 32)).astype(np.float32)
    t = _T[g]; x, y, z = (np.asarray(q, float) for q in (x, y, z)); i, j, k = (np.floor(q).astype(int) for q in (x, y, z)); u, v, w = (q*q*(3-2*q) for q in (x-i, y-j, z-k)); o = 0.
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o = o+t[(i+a) & 31, (j+b) & 31, (k+c) & 31]*(u if a else 1-u)*(v if b else 1-v)*(w if c else 1-w)
    return o*1.5
