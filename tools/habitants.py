"""Les habitants d'Elyshimasi vers le jeu : pour chacun, ses os et ses facettes (assets/habitants/nom.bin), son image (textures/entity/habitants/nom.png), ses paroles (lang).
Usage : python3 tools/habitants.py [noms...]   (tools/vege/habitants*.py : la sculpture ; client/HabitantRenderer.java : le dessin)"""
import struct, sys, os, json; sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "vege")]
from habitants_gens import *
from habitants_mots import MOTS, AUTRES
import habitants_automne, habitants_bourg, habitants_port, habitants_pirates; from habitants_mots_automne import MOTS_A; MOTS.update(MOTS_A)   # les gens de l'ile d'automne
A = "src/main/resources/assets/onepiecemod/"; OSS = list(OS)
def bouge(t): return dict(bras_d=(26*t, 0, -5*t), bras_g=(-14*t, 0, 5*t), avant_d=(-14, 0, 0), jambe_d=(-26*t, 0, 0), jambe_g=(26*t, 0, 0), tete=(10*t, 45*t, 0))
def ecris(nom):
    C = ebauche(nom); C.ombre_(); n = len(C.Q); ote = C.epure(bouge(1), bouge(-1)); C.range_(); H, W = C.atlas.shape[:2]; o = bytearray(); total = 0
    for i, b in enumerate(OSS):
        par, piv = OS[b]; pv = np.array(piv, float); d = pv-(np.array(OS[par][1], float) if par else 0)+(0, COU*(b == "tete"), 0); L = []
        for os_, P, uv in C.quads:
            if os_ != b or not np.isfinite(P).all(): continue
            uv = np.nan_to_num(uv)
            e1, e2 = np.cross(P[1]-P[0], P[2]-P[0]), np.cross(P[2]-P[0], P[3]-P[0]); N = e1+e2; s_ = np.linalg.norm(N)/2
            if s_ > 1e-4: L.append((s_, P-pv, uv, un(N)))
        L.sort(key=lambda q: -q[0]); aire = np.array([q[0] for q in L]+[0]); loin = [int((aire[:-1] > t).sum()) for t in (1.6, 4.5)]; o += struct.pack(">b6f3H", OSS.index(par) if par else -1, *d, *C.pose.get(b, (0, 0, 0)), len(L), *loin); total += len(L)
        for _, P, uv, N in L:
            for v, t in zip(P, uv): o += struct.pack(">3h2H", *np.clip(np.rint(v*256), -32767, 32767).astype(int), *np.clip(np.rint(t/(W, H)*65535), 0, 65535).astype(int))
            o += struct.pack(">3b", *np.rint(N*127).astype(int))
    os.makedirs(A+"habitants", exist_ok=True); os.makedirs(A+"textures/entity/habitants", exist_ok=True); open(A+f"habitants/{nom}.bin", "wb").write(o); im = Image.fromarray(C.atlas); t = (C.atlas[..., 3] < 255).any(); im = im.quantize(255, method=2) if t else im.convert("RGB").quantize(255, method=0, dither=0); im.save(A+f"textures/entity/habitants/{nom}.png", optimize=True); print(f"{nom:14} {total} facettes ({ote} enfouies sur {n}), image {W}x{H}, {len(o)//1024}+{os.path.getsize(A+f'textures/entity/habitants/{nom}.png')//1024} Ko", flush=True); return total
def mots():
    for i, l in enumerate(("fr_fr", "en_us")):
        p = A+f"lang/{l}.json"; d = json.load(open(p, encoding="utf-8")); d.update({k: v[i] for k, v in AUTRES.items()})
        for n, (g, fr, en, _) in GENS.items():
            d[f"onepiecemod.habitant.{n}"] = (fr, en)[i]; assert len(MOTS[n]) == 3, n
            for j, m in enumerate(MOTS[n]): d[f"onepiecemod.habitant.{n}.{j}"] = m[i]
        open(p, "w", encoding="utf-8").write("{\n"+",\n".join(f"  {json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}" for k, v in d.items())+"\n}\n")
    json.dump({"parent": "minecraft:item/template_spawn_egg"}, open(A+"models/item/habitant_spawn_egg.json", "w"))
if __name__ == "__main__":
    L = [a for a in sys.argv[1:] if a in GENS]
    if "--mots" not in sys.argv: print(sum(ecris(n) for n in L or GENS), "facettes")
    mots(); print(",".join(f'"{n}"' for n in GENS))
