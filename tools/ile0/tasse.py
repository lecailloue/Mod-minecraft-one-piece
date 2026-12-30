"""Range les nombres d'une ile pour qu'ils se compressent bien mieux (world/Town.java les relit).
Le sol : l'ecart a ce que laissent prevoir les trois voisins (le predicteur median du JPEG-LS), signe replie. Les hauteurs : l'ecart au sol. La palette : les blocs courants d'abord, un octet chacun ; les rares a part.
`python3 tools/ile0/tasse.py fichier` convertit un fichier de l'ancien rangement."""
import gzip, json, struct, sys
import numpy as np
plan = lambda a: (lambda a: (a >> 8).astype(np.uint8).tobytes()+(a & 255).astype(np.uint8).tobytes())(np.asarray(a).astype(np.int64) & 65535)
def echappe(a): a = np.asarray(a).astype(np.int64) & 65535; r = a[a >= 255]; return np.minimum(a, 255).astype(np.uint8).tobytes()+struct.pack(">I", len(r))+plan(r)
def tasse(d):
    o = 4+struct.unpack(">I", d[:4])[0]; h = json.loads(d[4:o]); N = h["n"]; assert "v" not in h, "deja tasse"
    def lis(k):
        nonlocal o
        a = np.frombuffer(d, np.uint8, 2*k, o).reshape(2, k); o += 2*k; return (a[0].astype(np.int64) << 8) | a[1]
    def entier(): nonlocal o; o += 4; return struct.unpack(">I", d[o-4:o])[0]
    G = np.cumsum(lis(N*N).reshape(N, N), 1) & 65535; c = entier(); at, hi, top, un, cnt = lis(2*c), lis(256*c), lis(256*c), lis(256*c), lis(c); n = entier(); pp, nn, vv = lis(n), lis(n), lis(n); bio = d[o:]
    A = np.zeros_like(G); B, C = A.copy(), A.copy(); A[1:] = G[:-1]; B[:, 1:] = G[:, :-1]; C[1:, 1:] = G[:-1, :-1]; P = np.where(C >= np.maximum(A, B), np.minimum(A, B), np.where(C <= np.minimum(A, B), np.maximum(A, B), A+B-C)); P[0, 1:] = G[0, :-1]; P[1:, 0] = G[:-1, 0]; q = (G-P+32768 & 65535)-32768; sol = np.where(q >= 0, q*2, -q*2-1)
    cx, cz = at.reshape(-1, 2).T; I = (cx[:, None]*16+np.repeat(np.arange(16), 16)[None]).ravel(); K = (cz[:, None]*16+np.tile(np.arange(16), 16)[None]).ravel(); r = hi-(G[I, K] >> 4)
    k = len(h["palette"]); f = np.bincount(vv, minlength=k); f[:4] = f.max()+4-np.arange(4); rang = np.argsort(-f, kind="stable"); u, i = np.unique(vv, return_index=True); pos = np.full(k, len(vv)); pos[u] = i; ordre = np.r_[rang[:254], rang[254:][np.argsort(pos[rang[254:]], kind="stable")]]; m = np.empty(k, np.int64); m[ordre] = np.arange(k)
    h["palette"] = [h["palette"][j] for j in ordre]; h["v"] = 2; t = json.dumps(h, ensure_ascii=False).encode()
    return struct.pack(">I", len(t))+t+plan(sol)+struct.pack(">I", c)+plan(at)+plan(r)+plan(m[top])+plan(m[un])+plan(cnt)+struct.pack(">I", n)+echappe(pp)+echappe(nn)+echappe(m[vv])+bio
if __name__ == "__main__":
    for f in sys.argv[1:]: a = open(f, "rb").read(); b = gzip.compress(tasse(gzip.decompress(a)), 9, mtime=0); open(f, "wb").write(b); print(f, len(a), "->", len(b))
