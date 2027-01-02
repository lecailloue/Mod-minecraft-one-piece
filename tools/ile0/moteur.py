"""Le moteur de l'ile 0 : le volume de blocs, le sol, un « crayon » que l'on tourne d'un quart de tour, les finitions
(coins d'escaliers, clotures reliees), l'ecriture du fichier que lit world/Town.java, et un apercu en image."""
import sys, ctypes, gzip, json, os, re, struct
import numpy as np
from functools import lru_cache
X0 = Z0 = -960; N = 1920; Y0 = int(os.environ.get("ILE_Y0", 40))
FEN = os.environ.get("ILE_FEN")    # « x z cote » : ne calcule qu'un carre de l'ile, pour regarder vite un endroit
if FEN: X0, Z0, N = (int(q) for q in FEN.split())
NY = int(os.environ.get("ILE_NY", 160))   # NY : la hauteur du volume (l'ile 1.1 monte plus haut)
V = np.zeros((N, N, NY), np.uint16); H = np.zeros((N, N), np.int16); T = np.zeros((N, N), np.uint16); U = np.zeros((N, N), np.uint16)
USED = np.zeros((N, N), bool)      # la place prise : maisons, rues
PAL = ["", "air", "water", "stone"]; IDS = {n: i for i, n in enumerate(PAL)}
DEDANS = np.zeros((N, N), bool)    # l'interieur des maisons : la rue n'y met rien
SIGNS, MOBS, SAILS = [], [], []
NSEW = ["north", "east", "south", "west"]
def pid(s):
    if s not in IDS: IDS[s] = len(PAL); PAL.append(s)
    return IDS[s]
@lru_cache(None)
def turned(s, r, m=False):
    if m and "[" in s:  # le miroir gauche-droite
        s = re.sub(r"facing=(east|west)", lambda q: "facing="+("west" if q[1] == "east" else "east"), s); s = re.sub(r"hinge=(left|right)", lambda q: "hinge="+("left" if q[1] == "right" else "right"), s)
    if r and "[" in s:
        s = re.sub(r"facing=(north|east|south|west)", lambda m: "facing="+NSEW[(NSEW.index(m[1])+r) % 4], s)
        if r % 2: s = re.sub(r"axis=([xz])", lambda m: "axis="+("z" if m[1] == "x" else "x"), s)
        s = re.sub(r"rotation=(\d+)", lambda m: f"rotation={(int(m[1])+4*r) % 16}", s)
    return pid(s)
SPECIAL = {"stone_bricks": "stone_brick", "mossy_stone_bricks": "mossy_stone_brick", "bricks": "brick", "quartz_block": "quartz", "deepslate_bricks": "deepslate_brick", "deepslate_tiles": "deepslate_tile"}
def stem(m): return SPECIAL.get(m, m[:-7] if m.endswith("_planks") else m)
def esc(m, f, top=False): return (m+"_escalier" if m[:2] == "o:" else stem(m)+"_stairs")+f"[facing={f},half={'top' if top else 'bottom'},shape=straight]"
def dal(m, top=False): return (m+"_dalle" if m[:2] == "o:" else stem(m)+"_slab")+f"[type={'top' if top else 'bottom'}]"
class P:
    """Un crayon : x vers la droite, y vers le haut, z vers le fond ; la facade regarde le nord avant la rotation."""
    def __init__(s, x, y, z, r=0, m=False): s.x, s.y, s.z, s.r, s.m = x, y, z, r % 4, m
    def at(s, a, b): r = s.r; a = -a if s.m else a; return (s.x+a, s.z+b) if r == 0 else (s.x-b, s.z+a) if r == 1 else (s.x-a, s.z-b) if r == 2 else (s.x+b, s.z-a)
    def sub(s, a, y, b, r=0): x, z = s.at(a, b); return P(x, s.y+y, z, s.r+r, s.m)
    def rect(s, a0, b0, a1, b1):
        x, z = s.at(a0, b0); u, w = s.at(a1, b1); x, u = min(x, u)-X0, max(x, u)-X0; z, w = min(z, w)-Z0, max(z, w)-Z0; return slice(max(x, 0), u+1), slice(max(z, 0), w+1)
    def box(s, a0, y0, b0, a1, y1, b1, st):
        if a1 < a0 or y1 < y0 or b1 < b0: return
        i, k = s.rect(a0, b0, a1, b1); V[i, k, max(0, s.y+y0-Y0):max(0, s.y+y1-Y0+1)] = turned(st, s.r, s.m)
    def set(s, a, y, b, st):
        x, z = s.at(a, b); q = s.y+y-Y0
        if 0 <= q < NY and 0 <= x-X0 < N and 0 <= z-Z0 < N: V[x-X0, z-Z0, q] = turned(st, s.r, s.m)
    def get(s, a, y, b): x, z = s.at(a, b); return int(V[x-X0, z-Z0, s.y+y-Y0])
    def libre(s, a, y, b, st):
        if s.get(a, y, b) <= 1: s.set(a, y, b, st)
    def murs(s, a0, y0, b0, a1, y1, b1, st): s.box(a0, y0, b0, a1, y1, b0, st); s.box(a0, y0, b1, a1, y1, b1, st); s.box(a0, y0, b0, a0, y1, b1, st); s.box(a1, y0, b0, a1, y1, b1, st)
    def coins(s, a0, y0, b0, a1, y1, b1, st):
        for a in {a0, a1}:
            for b in {b0, b1}: s.box(a, y0, b, a, y1, b, st)
    def sol(s, a0, b0, a1, b1, top=None, under="stone_bricks", y=0, use=True):
        q = s.rect(a0, b0, a1, b1); H[q] = s.y+y; U[q] = pid(under)
        if top: T[q] = pid(top)
        if use: USED[q] = True
    def libre_sol(s, a0, b0, a1, b1): return not USED[s.rect(a0, b0, a1, b1)].any()
    def h(s, a, b): x, z = s.at(a, b); return int(H[x-X0, z-Z0])-s.y
    def signe(s, a, y, b, rot, *lines, bois="spruce"): s.set(a, y, b, f"{bois}_sign[rotation={rot}]"); x, z = s.at(a, b); SIGNS.append([x, s.y+y, z, *lines])
    def bete(s, a, b, kind, y=1): x, z = s.at(a, b); MOBS.append([x, s.y+y, z, kind])
    # ---- toits
    def pignon(s, a0, b0, a1, b1, y, m, ax="x", ov=1, mur=None, ov2=None, faite=None):
        """Toit a deux pans, faitage le long de ax."""
        e = ov if ov2 is None else ov2; i = 0
        if ax == "x":
            lo, hi = b0-ov, b1+ov
            while lo < hi:
                if mur and hi-lo > 1:
                    for a in (a0, a1): s.box(a, y+i, max(lo+1, b0), a, y+i, min(hi-1, b1), mur)
                s.box(a0-e, y+i, lo, a1+e, y+i, lo, esc(m, "south")); s.box(a0-e, y+i, hi, a1+e, y+i, hi, esc(m, "north")); lo += 1; hi -= 1; i += 1
            if lo == hi: s.box(a0-e, y+i, lo, a1+e, y+i, lo, faite or dal(m)); mur and [s.set(a, y+i-1, lo, mur) for a in (a0, a1)]
        else:
            lo, hi = a0-ov, a1+ov
            while lo < hi:
                if mur and hi-lo > 1:
                    for b in (b0, b1): s.box(max(lo+1, a0), y+i, b, min(hi-1, a1), y+i, b, mur)
                s.box(lo, y+i, b0-e, lo, y+i, b1+e, esc(m, "east")); s.box(hi, y+i, b0-e, hi, y+i, b1+e, esc(m, "west")); lo += 1; hi -= 1; i += 1
            if lo == hi: s.box(lo, y+i, b0-e, lo, y+i, b1+e, faite or dal(m)); mur and [s.set(lo, y+i-1, b, mur) for b in (b0, b1)]
        return y+i
    def pyramide(s, a0, b0, a1, b1, y, m, raide=0):
        """Toit a quatre pans ; raide = blocs pleins sous chaque rang."""
        while a0 < a1 and b0 < b1:
            if raide: s.murs(a0, y, b0, a1, y+raide-1, b1, m); y += raide
            s.box(a0, y, b0, a1, y, b0, esc(m, "south")); s.box(a0, y, b1, a1, y, b1, esc(m, "north")); s.box(a0, y, b0+1, a0, y, b1-1, esc(m, "east")); s.box(a1, y, b0+1, a1, y, b1-1, esc(m, "west")); y += 1; a0 += 1; b0 += 1; a1 -= 1; b1 -= 1
        if a0 == a1 or b0 == b1: s.box(a0, y, b0, a1, y, b1, m if raide else dal(m)); y += 1
        return y
    def arche(s, a0, a1, y0, y1, b0, b1, m, vide="air"):
        """Ouverture en arc dans un mur plein, le cintre fait d'escaliers renverses."""
        s.box(a0, y0, b0, a1, y1, b1, vide); s.box(a0, y1, b0, a0, y1, b1, esc(m, "west", True)); s.box(a1, y1, b0, a1, y1, b1, esc(m, "east", True))
        if a1-a0 >= 5: s.box(a0, y1, b0, a0, y1, b1, m); s.box(a1, y1, b0, a1, y1, b1, m); s.box(a0, y1-1, b0, a0, y1-1, b1, esc(m, "west", True)); s.box(a1, y1-1, b0, a1, y1-1, b1, esc(m, "east", True)); s.box(a0+1, y1, b0, a0+1, y1, b1, esc(m, "west", True)); s.box(a1-1, y1, b0, a1-1, y1, b1, esc(m, "east", True))
    def lampe(s, a, b, y=1, h=3, m="spruce_fence"): s.box(a, y, b, a, y+h-1, b, m); s.set(a, y+h, b, "lantern[hanging=false]")
    def pend(s, a, y, b, n=1):
        for i in range(n): s.set(a, y-i, b, "chain[axis=y]")
        s.set(a, y-n, b, "lantern[hanging=true]")
# ---------------------------------------------------------------- finitions
D4 = {"north": (0, -1), "east": (1, 0), "south": (0, 1), "west": (-1, 0)}
OPAQUE_NO = re.compile(r"stairs|escalier|slab|dalle|fence|wall\b|wall\[|pane|torch|lantern|chain|sign|banner|carpet|door|bed|flower|grass|poppy|dandelion|tulip|daisy|cornflower|allium|orchid|bluet|lilac|peony|rose_bush|sunflower|fern|leaves|feuilles|vine|lierre|etendard|filet|volet|fenetre|jardiniere|table_bois|tabouret|campfire|wheat|carrots|potatoes|beetroots|rail|bell|lectern|cauldron|button|ladder|air|water|glass|candle|pot|azalea|bars|chest|anvil|grindstone|stonecutter|hopper|brewing|moyeu|enseigne|affiche|ampoules|poteries|ardoise|seau|petals|linge|fanions|tonneau|lavande|tomates|vigne|ble_murs|stem|o:sac|cobweb|lily|trapdoor|scaffold|rod|cake|enchant|canape|fauteuil|pouf|chaise|banc_|tabouret|tapis_|rideau|applique|vase|arbuste|lustre|sphere|penderie|coiffeuse|ilot|grande_|casseroles|coupe_|carte_|tableau|rosace|commode|chevet|bureau|colonne_lit|voilage")
def finir():
    plein = np.array([i > 1 and not OPAQUE_NO.search(n) for i, n in enumerate(PAL)]); names = list(PAL)
    def cell(x, z, y): 
        v = int(V[x, z, y])
        if v == 0 and y+Y0 <= H[x, z] : return 3
        return v
    st = {i: re.search(r"facing=(\w+),half=(\w+)", n).groups() for i, n in enumerate(names) if ("stairs[" in n or "escalier[" in n)}
    def where(ids):
        m = np.zeros(len(PAL), bool); m[list(ids)] = True; out = []
        for x in range(1, N-1):
            if V[x].any(): c = np.argwhere(m[V[x]]); out += [(x, int(a), int(b)) for a, b in c]
        return out
    todo = []
    if st:
        for x, z, y in where(st):
            i = int(V[x, z, y]); f, half = st[i]; dx, dz = D4[f]; ccw = NSEW[(NSEW.index(f)+3) % 4]; shape = None
            def take(g): a, b = D4[g]; q = st.get(int(V[x+a, z+b, y])); return q is None or q != (f, half)
            opp = lambda g: NSEW[(NSEW.index(g)+2) % 4]
            q = st.get(int(V[x+dx, z+dz, y]))
            if q and q[1] == half and NSEW.index(q[0]) % 2 != NSEW.index(f) % 2 and take(opp(q[0])): shape = "outer_left" if q[0] == ccw else "outer_right"
            else:
                q = st.get(int(V[x-dx, z-dz, y]))
                if q and q[1] == half and NSEW.index(q[0]) % 2 != NSEW.index(f) % 2 and take(q[0]): shape = "inner_left" if q[0] == ccw else "inner_right"
            if shape: todo.append((x, z, y, pid(names[i].replace("shape=straight", "shape="+shape))))
    fam = {i: ("wall" if re.search(r"_wall$", n) else "pane" if re.search(r"pane$|iron_bars$", n) else "fence") for i, n in enumerate(names) if re.search(r"(_fence|_wall|_pane|iron_bars)$", n)}; gate = {i for i, n in enumerate(names) if "fence_gate" in n}
    for x, z, y in where(fam) if fam else []:
        i = int(V[x, z, y]); k = fam[i]; on = {}
        for g, (a, b) in D4.items(): c = cell(x+a, z+b, y); on[g] = c < len(plein) and (bool(plein[c]) or c in fam and (fam[c] == k or {fam[c], k} == {"wall", "pane"}) or c in gate)
        if k == "wall": up = cell(x, z, y+1) > 1 or not ((on["north"] and on["south"] and not on["east"] and not on["west"]) or (on["east"] and on["west"] and not on["north"] and not on["south"])); s = ",".join(f"{g}={'low' if o else 'none'}" for g, o in on.items())+f",up={str(up).lower()}"
        else: s = ",".join(f"{g}={str(o).lower()}" for g, o in on.items())
        todo.append((x, z, y, pid(names[i]+"["+s+"]")))
    for x, z, y, v in todo: V[x, z, y] = v
    print("finitions", len(todo), "palette", len(PAL))
# ---------------------------------------------------------------- fichier du jeu
def ecrire(path, dens, biomes=None):
    """dens : hauteur du terrain (1/16 bloc), au pas de 1. biomes : une case pour 4 x 4 blocs, 0 en mer. Les nombres sont ranges par sorte
    (toutes les hauteurs, puis tous les sols...) et octet par octet : le fichier se compresse bien mieux. Voir Town.java."""
    full = [("onepiecemod:"+n[2:] if n[:2] == "o:" else "minecraft:"+n if n and n[0] != "@" else n) for n in PAL]; head = json.dumps({"x0": X0, "z0": Z0, "n": N, "y0": Y0, "ny": NY, "biomes": 0 if biomes is None else len(biomes), "palette": full, "signs": SIGNS, "mobs": MOBS, "sails": SAILS}, ensure_ascii=False).encode()
    def plan(a): a = np.asarray(a).astype(np.int64) & 65535; return (a >> 8).astype(np.uint8).tobytes()+(a & 255).astype(np.uint8).tobytes()
    q = np.clip(np.rint(dens*16), 0, 65535).astype(np.int32); out = bytearray(struct.pack(">I", len(head))+head+plan(np.diff(q, axis=1, prepend=0).reshape(-1))); lieu, high, top, under, cnt, pp, nn, vv = ([] for _ in range(8))
    for cx in range(N//16):
        for cz in range(N//16):
            s = (slice(cx*16, cx*16+16), slice(cz*16, cz*16+16)); t = T[s]; v = V[s]
            if not t.any() and not v.any(): continue
            f = v.reshape(-1); e = np.flatnonzero(np.diff(f, prepend=f[0]+1)); ln = np.diff(np.append(e, f.size)); vals = f[e]; k = vals != 0
            lieu += [cx, cz]; high.append(H[s].reshape(-1)); top.append(t.reshape(-1)); under.append(U[s].reshape(-1)); cnt.append(int(k.sum())); pp.append(np.diff(e[k], prepend=0)); nn.append(ln[k]); vv.append(vals[k])
    out += struct.pack(">I", len(cnt))+plan(lieu)+plan(np.concatenate(high))+plan(np.concatenate(top))+plan(np.concatenate(under))+plan(cnt)+struct.pack(">I", int(sum(cnt)))+plan(np.concatenate(pp))+plan(np.concatenate(nn))+plan(np.concatenate(vv))
    if biomes is not None: out += biomes.astype(np.uint8).tobytes()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    from tasse import tasse; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")); from serre import serre
    with open(path, "wb") as f: f.write(serre(tasse(bytes(out))))
    print("fichier", round(os.path.getsize(path)/1e6, 2), "Mo,", len(cnt), "chunks,", int((V > 1).sum()), "blocs")
# ---------------------------------------------------------------- apercu
COL = [(r"mer_\w+_rose|brain_coral", (236, 120, 170)), (r"mer_\w+_orange", (236, 140, 70)), (r"mer_\w+_violet|bubble_coral", (160, 90, 200)), (r"mer_\w+_cyan|tube_coral", (70, 170, 210)), (r"mer_\w+_jaune|horn_coral", (226, 204, 80)), (r"mer_\w+_rouge|fire_coral", (200, 60, 60)), (r"mer_kelp_dore", (170, 140, 50)), (r"mer_|sea_pickle|seagrass|kelp", (70, 120, 80)), (r"soul_sand", (90, 72, 60)), (r"soul_lantern", (110, 220, 230)), (r"mangrove", (130, 50, 44)), (r"cobweb", (214, 214, 220)), (r"ladder", (150, 116, 70)), (r"dead_bush", (146, 110, 60)), (r"smooth_basalt", (72, 72, 80)), (r"glow_lichen", (120, 150, 130)), (r"^water", (150, 200, 236)), (r"^snow", (244, 248, 252)), (r"cherry_wood|cherry_log", (66, 42, 48)), (r"cherry_leaves", (240, 172, 204)), (r"grass_block", (112, 160, 66)), (r"^moss", (96, 124, 48)), (r"podzol", (104, 78, 44)), (r"^seagrass", (60, 130, 60)), (r"lily_pad", (70, 130, 50)), (r"dark_oak_log|dark_oak_wood", (62, 44, 24)), (r"dark_oak", (68, 44, 22)), (r"spruce_leaves", (52, 84, 52)), (r"spruce_log|spruce_wood", (62, 42, 22)), (r"stripped_spruce", (118, 92, 54)), (r"spruce|barrel|composter", (114, 84, 48)), (r"stripped_oak", (178, 144, 88)), (r"oak_leaves|azalea", (72, 122, 40)), (r"oak_log|oak_wood", (108, 86, 52)), (r"oak|bookshelf|ladder|scaffold|lectern|crafting|cartography|loom|fletching", (162, 130, 78)), (r"birch_leaves", (106, 140, 72)), (r"petals", (240, 170, 200)), (r"furnace|loom|grindstone|lever|trapdoor", (120, 116, 110)), (r"potted", (190, 90, 80)), (r"green", (90, 120, 40)), (r"chest", (164, 116, 44)), (r"cake", (240, 230, 220)), (r"black_", (30, 30, 34)), (r"light_gray|loom|cartography|smithing|smoker|brewing|stonecutter|cutter", (150, 140, 130)), (r"mud", (138, 104, 80)), (r"tuff", (108, 109, 102)), (r"^pumpkin$|carved", (200, 118, 28)), (r"^melon$", (112, 146, 34)), (r"stem|sunflower", (150, 170, 50)), (r"bee", (180, 144, 80)), (r"lilac|orange", (190, 140, 190)), (r"lily", (40, 110, 40)), (r"birch", (194, 178, 122)), (r"jungle", (160, 114, 80)), (r"mossy", (112, 122, 98)), (r"chiseled_quartz|quartz|calcite", (236, 230, 222)), (r"deepslate", (80, 80, 84)), (r"polished_andesite|andesite", (134, 136, 136)), (r"smooth_stone", (160, 160, 160)), (r"stone_brick", (122, 122, 122)), (r"cobble", (124, 124, 124)), (r"sandstone", (218, 206, 158)), (r"^sand", (220, 208, 162)), (r"brick", (150, 92, 78)), (r"terracotta", (156, 92, 66)), (r"spruce_log|stripped_spruce", (118, 92, 54)), (r"white_|snow", (234, 236, 238)), (r"orange_", (232, 130, 40)), (r"green_wool|green_bed|green_carpet", (90, 130, 40)), (r"brown_wool", (118, 78, 48)), (r"red_|poppy|crimson", (164, 40, 36)), (r"purple", (122, 42, 172)), (r"blue_ice|packed_ice", (120, 164, 246)), (r"light_blue", (60, 170, 214)), (r"blue", (54, 58, 158)), (r"yellow|dandelion|sunflower|hay|gold|honey", (232, 190, 50)), (r"pink|peony|allium|lilac", (220, 140, 180)), (r"lantern|torch|campfire|glowstone|shroomlight|candle|sea_lantern|froglight", (255, 206, 116)), (r"iron|chain|anvil|cauldron|bars", (150, 152, 156)), (r"coarse_dirt|rooted", (120, 86, 58)), (r"dirt_path", (150, 122, 66)), (r"dirt|farmland", (112, 78, 52)), (r"wheat", (206, 182, 80)), (r"carrots|potatoes|beetroots|short_grass|tall_grass|fern|vine|moss|bush|grass", (96, 148, 60)), (r"aube_soil", (100, 156, 58)), (r"gravel", (132, 126, 124)), (r"water", (52, 110, 190)), (r"glass", (200, 224, 236)), (r"bell", (240, 200, 70)), (r"stone", (128, 128, 128)), (r"tulip", (226, 110, 60)), (r"oxeye|bluet", (230, 230, 220)), (r"cornflower", (80, 110, 220))]
def texture(base, own):
    r = np.random.default_rng(hash_(base)); c = next((c for k, c in COL if re.search(k, base[2:] if own else base)), (255, 0, 255)); k = .92+.16*r.random((16, 16)); Y, X = np.mgrid[0:16, 0:16]
    if "brick" in base: k = np.where((Y % 8 == 7) | ((X+8*(Y//8)) % 16 == 15), .74, k)
    elif re.search("planks|stairs|slab|barrel|trapdoor|door", base) and "stone" not in base: k = np.where(Y % 4 == 3, .74, k)
    elif "log" in base: k = np.where(X % 3 == 0, .8, k)
    tx = np.zeros((16, 16, 4), np.uint8); tx[..., :3] = np.clip(np.array(c)*k[..., None], 0, 255); tx[..., 3] = 255
    if re.search("leaves", base): tx[r.random((16, 16)) < .2, 3] = 0
    if re.search(r"glass", base): tx[2:14, 2:14, 3] = np.where((X+Y)[2:14, 2:14] % 9 == 0, 255, 0)
    return tx
_JS = {}
def peinture(ref):
    """La texture d'une reference de modele, vraie si c'est la notre, inventee sinon."""
    if ref.endswith("|m"): return peinture(ref[:-2])[:, ::-1].copy()   # la piece est retournee : son dessin aussi
    if ref.startswith("onepiecemod:"): from PIL import Image; q = np.array(Image.open("src/main/resources/assets/onepiecemod/textures/"+ref[12:]+".png").convert("RGBA")); q = q[:32, :32] if ref.endswith("_grand") else q; e = q.shape[1]//16 or 1; return (q[:16*e, :16*e].reshape(16, e, 16, e, 4).mean((1, 3)).astype(np.uint8) if e > 1 and len(q) >= 16*e else q[:16, :16])
    return texture(ref.split("/")[-1], False)
def modele3d(n, tout=False):
    """Les paves (bornes a leur case, sauf tout=True) et les textures d'un de nos modeles a elements, ou None ; lit l'etat du bloc comme le jeu."""
    base = n.split("[")[0]
    if base[:2] != "o:": return None
    D = "src/main/resources/assets/onepiecemod/"
    if base.endswith("_roc") and os.path.exists(D+f"textures/block/ville/{base[2:]}_flanc.png"): return [[0, 0, 0, 16, 11, 16], [0, 11, 0, 16, 16, 16]], ["onepiecemod:block/ville/"+base[2:]+"_flanc", "onepiecemod:block/ville/"+base[2:]]
    if base not in _JS: f = D+f"blockstates/{base[2:]}.json"; _JS[base] = json.load(open(f)).get("variants", {}) if os.path.exists(f) else {}
    pr = dict(p.split("=") for p in n.split("[")[1][:-1].split(",")) if "[" in n else {}
    for k, e in _JS[base].items():
        if all(pr.get(q.split("=")[0], {"open": "false", "hinge": "left", "half": "bottom", "lit": "false"}.get(q.split("=")[0])) == q.split("=")[1] for q in k.split(",") if q): break
    else: return None
    e = e[0] if isinstance(e, list) else e; m = e["model"].split("/")[-1]
    if m not in _JS: f = D+f"models/block/ville/{m}.json"; _JS[m] = json.load(open(f)) if os.path.exists(f) else {}
    j = _JS[m]; mi = "|m" if (m[:5] in ("vitre", "vitra") or m[:11] == "toile_scene") and e.get("y", 0) >= 180 else ""
    if "elements" not in j or "bosses" in n: return None
    bs, ts = [], []
    for g in j["elements"][:64]:
        v = g["from"]+g["to"]
        for _ in range(e.get("y", 0)//90): v = [16-v[5], v[1], v[0], 16-v[2], v[4], v[3]]
        v = [int(round(q)) for q in v]
        for i in range(3):
            if v[i] == v[i+3]: v[i+3] += 1
        if not tout: v = [max(0, min(16, q)) for q in v]
        if any(v[i] >= v[i+3] for i in range(3)): continue
        fc = g["faces"]; k = (fc.get("north") or fc.get("up") or next(iter(fc.values())))["texture"][1:]; bs.append(v); ts.append(j["textures"][k]+mi)
    return bs, ts
def deborde(n):
    """Les morceaux d'un modele qui sortent de sa case : {(dx, dy, dz): (paves, textures)}."""
    m = modele3d(n, True); o = {}
    if not m or not m[0] or min(min(b[:3]) for b in m[0]) >= -2 and max(max(b[3:]) for b in m[0]) <= 18: return o
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                d = (dx, dy, dz)*2; q = [([max(0, min(16, v-16*w)) for v, w in zip(b, d)], t) for b, t in zip(*m)]; q = [(b, t) for b, t in q if all(b[i] < b[i+3] for i in range(3))]
                if q and d[:3] != (0, 0, 0): o[d[:3]] = ([b for b, _ in q], [t for _, t in q])
    return o
def modele(n):
    """boites et texture d'un etat"""
    base = n.split("[")[0]; pr = dict(p.split("=") for p in n.split("[")[1][:-1].split(",")) if "[" in n else {}; r = np.random.default_rng(abs(hash_(base)) % 2**32); own = n[:2] == "o:"
    fam = re.sub(r"_(escalier|dalle)$", "", base[2:]) if own else base; f = f"src/main/resources/assets/onepiecemod/textures/block/ville/{fam}.png"
    if own and os.path.exists(f): from PIL import Image; tx = np.array(Image.open(f).convert("RGBA")); e = tx.shape[1]//16 or 1; tx = tx[:16*e, :16*e].reshape(16, e, 16, e, 4).mean((1, 3)).astype(np.uint8) if e > 1 and len(tx) >= 16*e else tx[:16, :16]
    else: tx = texture(base, own)
    if 0:
        c = next((c for k, c in COL if re.search(k, base[2:] if own else base)), (255, 0, 255)); k = .92+.16*r.random((16, 16)); Y, X = np.mgrid[0:16, 0:16]
        if "brick" in base: k = np.where((Y % 8 == 7) | ((X+8*(Y//8)) % 16 == 15), .74, k)
        elif re.search("planks|stairs|slab|barrel|trapdoor|door", base) and "stone" not in base: k = np.where(Y % 4 == 3, .74, k)
        elif "log" in base: k = np.where(X % 3 == 0, .8, k)
        tx = np.zeros((16, 16, 4), np.uint8); tx[..., :3] = np.clip(np.array(c)*k[..., None], 0, 255); tx[..., 3] = 255
        if re.search("leaves", base): tx[r.random((16, 16)) < .2, 3] = 0
        if re.search(r"glass", base): tx[2:14, 2:14, 3] = np.where((X+Y)[2:14, 2:14] % 9 == 0, 255, 0)
    full = [0, 0, 0, 16, 16, 16]; b = [full]
    if "stairs" in base or "escalier" in base:
        lo = pr["half"] == "bottom"; b = [[0, 0, 0, 16, 8, 16] if lo else [0, 8, 0, 16, 16, 16]]; f = NSEW.index(pr["facing"]); sh = pr.get("shape", "straight"); y0, y1 = (8, 16) if lo else (0, 8); q = set()
        half_ = lambda g: {"north": {(0, 0), (1, 0)}, "south": {(0, 1), (1, 1)}, "east": {(1, 0), (1, 1)}, "west": {(0, 0), (0, 1)}}[NSEW[g % 4]]
        a = half_(f); side = half_(f+(3 if sh.endswith("left") else 1)); q = a if sh == "straight" else a & side if sh[0] == "o" else a | side
        b += [[i*8, y0, j*8, i*8+8, y1, j*8+8] for i, j in q]
    elif "type" in pr: b = [[0, 0, 0, 16, 8, 16] if pr["type"] == "bottom" else [0, 8, 0, 16, 16, 16] if pr["type"] == "top" else full]
    elif re.search(r"_fence$|_wall$|_pane$|iron_bars$", base):
        w, h = (6, 16) if "fence" in base else (4, 16) if "wall" in base else (7, 16); b = [[w, 0, w, 16-w, 16, 16-w]]; t = (7, 6, 15) if "fence" in base else (5, 0, 14) if "wall" in base else (7, 0, 16); on = lambda g: pr.get(g, "false") not in ("false", "none")
        if on("north") or on("south"): b.append([t[0], t[1], 0 if on("north") else 8, 16-t[0], t[2], 16 if on("south") else 8])
        if on("east") or on("west"): b.append([0 if on("west") else 8, t[1], t[0], 16 if on("east") else 8, t[2], 16-t[0]])
    elif re.search("volet|lierre|etendard|filet|linge|fanions|affiche|ampoules|wall_banner|ladder|wall_sign", base): b = [{"north": [0, 0, 15, 16, 16, 16], "south": [0, 0, 0, 16, 16, 1], "east": [0, 0, 0, 1, 16, 16], "west": [15, 0, 0, 16, 16, 16]}[pr["facing"]]]
    elif "fenetre" in base: b = [[0, 0, 7, 16, 16, 9] if pr["facing"] in ("north", "south") else [7, 0, 0, 9, 16, 16]]
    elif "jardiniere" in base: b = [{"north": [0, 0, 8, 16, 13, 16], "south": [0, 0, 0, 16, 13, 8], "east": [0, 0, 0, 8, 13, 16], "west": [8, 0, 0, 16, 13, 16]}[pr["facing"]]]
    elif "trapdoor" in base: b = [[0, 13, 0, 16, 16, 16] if pr.get("half") == "top" else [0, 0, 0, 16, 3, 16]] if pr.get("open") != "true" else [{"south": [0, 0, 0, 16, 16, 3], "north": [0, 0, 13, 16, 16, 16], "west": [13, 0, 0, 16, 16, 16], "east": [0, 0, 0, 3, 16, 16]}[pr["facing"]]]
    elif "_door" in base: b = [{"south": [0, 0, 0, 16, 16, 3], "north": [0, 0, 13, 16, 16, 16], "west": [13, 0, 0, 16, 16, 16], "east": [0, 0, 0, 3, 16, 16]}[pr["facing"]]]
    elif re.search("carpet|pressure", base): b = [[0, 0, 0, 16, 1, 16]]
    elif "lantern" in base and "sea" not in base or "torch" in base or "candle" in base: b = [[5, 0, 5, 11, 9, 11]]
    elif re.search("chain|rod", base): a = pr.get("axis", "y"); b = [[0 if a == "x" else 7, 0 if a == "y" else 7, 0 if a == "z" else 7, 16 if a == "x" else 9, 16 if a == "y" else 9, 16 if a == "z" else 9]]
    elif re.search("poppy|dandelion|tulip|daisy|bluet|cornflower|allium|orchid|fern|short_grass|tall_grass|rose_bush|peony|lilac|pot|sign|button|bell", base) and "potatoes" not in base: b = [[4, 0, 4, 12, 12, 12]]
    elif re.search("wheat|carrots|potatoes|beetroots", base): b = [[1, 0, 1, 15, 12 if "wheat" in base else 7, 15]]
    elif "_bed" in base: b = [[0, 0, 0, 16, 9, 16]]
    elif "campfire" in base: b = [[0, 0, 0, 16, 7, 16]]
    elif "enseigne" in base: b = [[7, 1, 2, 9, 13, 14] if pr["facing"] in ("north", "south") else [2, 1, 7, 14, 13, 9]]
    elif re.search("poteries|seau", base): b = [[2, 0, 2, 14, 9, 14]]
    elif "ardoise" in base: b = [[2, 0, 6, 14, 15, 10] if pr["facing"] in ("north", "south") else [6, 0, 2, 10, 15, 14]]
    elif "petals" in base: b = [[0, 0, 0, 14, 1, 14]]
    elif "tonneau" in base: b = [[1, 0, 1, 15, 15, 15]]
    elif re.search("lavande|tomates|vigne|ble_murs|sunflower|stem", base): b = [[2, 0, 2, 14, 15, 14]]
    elif "o:sac" == base: b = [[2, 0, 3, 14, 11, 13]]
    elif "tapis_use" in base: b = [[0, 0, 0, 16, 1, 16]]
    elif "squelette_" in base: b = [[1, 0, 1, 15, 5, 15]]
    elif "serrure_geolier" in base: b = [[1, 0, 2, 15, 16, 14]]
    elif "table_bois" in base: b = [[0, 13, 0, 16, 16, 16], [6, 0, 6, 10, 13, 10]]
    elif "tabouret" in base: b = [[2, 0, 2, 14, 10, 14]]
    return b[:5], tx
def hash_(s): h = 7
def hash_(s):
    h = 7
    for c in s: h = (h*31+ord(c)) & 0x7fffffff
    return h
_so = None
def creux():
    global _creux
    if _creux is None: sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../vege")); from plantes import P; _creux = set(P) | {"tronc_corps", "ecume"}
    return _creux
_creux = None
def vue(path, cam, to, w=1100, h=620, fov=62, far=1500):
    global _so
    _so = _so or ctypes.CDLL("/tmp/ile/rendu.so"); n = len(PAL); box = np.zeros((n+4000, 64, 6), np.uint8); nb = np.zeros(n+4000, np.uint8); tb = np.zeros((n+4000, 64), np.uint16); tl = []; ti = {}
    def tid(k, t):
        if k not in ti: ti[k] = len(tl); tl.append(t() if callable(t) else t)
        return ti[k]
    for i in range(2, n):
        if PAL[i] == "cobweb" or PAL[i] == "barrier" or PAL[i][:7] == "@coffre" or PAL[i][:5] == "light" or PAL[i] in ("o:feu_ancien", "bubble_column[drag=false]") or PAL[i][:10] == "o:branche_" or PAL[i][:8] == "o:arbre_" or PAL[i][:2] == "o:" and PAL[i][2:].split("[")[0] in creux(): continue
        m = modele3d("o:caisse_fort[facing=north]" if PAL[i][:5] in ("@mine", "@chat", "@arbr") else PAL[i])
        if m and len(m[0]): b = m[0]; tb[i, :len(b)] = [tid(q, lambda: peinture(q)) for q in m[1]]
        else: b, t = modele(PAL[i]); tb[i] = tid(i, t)
        nb[i] = len(b); box[i, :len(b)] = b
    ci, ck = int(cam[0])-X0, int(cam[2])-Z0; R_ = 130; s0 = (slice(max(0, ci-R_), ci+R_), slice(max(0, ck-R_), ck+R_)); VV = V[s0]; ici = np.unique(VV); remis = []; nn_ = n   # les modeles plus grands que leur case
    for i in ici[ici > 1]:
        o = PAL[i][:8] != "o:arbre_" and deborde(PAL[i])
        if not o: continue
        c = np.argwhere(VV == i)
        for d, (b, ts) in o.items():
            if nn_ >= n+3999: break
            tb[nn_, :len(b)] = [tid(q, lambda: peinture(q)) for q in ts]; nb[nn_] = len(b); box[nn_, :len(b)] = b; e = c+(d[0], d[2], d[1]); e = e[(e >= 0).all(1) & (e < VV.shape).all(1)]; e = e[VV[e[:, 0], e[:, 1], e[:, 2]] == 0]; e = e[e[:, 2]+Y0 > H[s0][e[:, 0], e[:, 1]]]; VV[e[:, 0], e[:, 1], e[:, 2]] = nn_; remis.append(e); nn_ += 1
    for i in ici[ici > 1]:   # les feuillages continus : des morceaux differents de la grande image, des touffes ailleurs a chaque fois
        b0 = PAL[i].split("[")[0]; f = f"src/main/resources/assets/onepiecemod/textures/block/ville/{b0[2:]}_grand.png"
        MU_ = {"o:pierre_fort": ("mur_fort", 8, 1), "o:pierre_fort_moussue": ("mur_fort_moussu", 8, 1), "o:pierre_fort_sombre": ("mur_fort", 8, .88), "o:pierre_taillee": ("pierre_taillee", 4, 1), "o:dallage_fort": ("dallage_fort", 6, 1), "o:planches_vieux": ("planches_vieux", 4, 1)}
        if b0 in MU_ and nn_+64 < n+3990:   # le mur de vraies pierres, huit blocs sur huit
            from PIL import Image; m_ = np.array(Image.open("src/main/resources/assets/onepiecemod/textures/block/ville/"+MU_[b0][0]+"_grand.png").convert("RGBA")).astype(float); nc_ = MU_[b0][1]; m_ = (m_.reshape(nc_*16, 2, nc_*16, 2, 4).mean((1, 3))*np.array([MU_[b0][2]]*3+[1])).astype(np.uint8); c = np.argwhere(VV == i)
            for u in range(nc_):
                for v in range(nc_): q_ = c[((c[:, 0]+c[:, 1]) % nc_ == u) & (c[:, 2] % nc_ == nc_-1-v)]; tb[nn_, :1] = [tid(("mu", i, u, v), m_[v*16:v*16+16, u*16:u*16+16].copy())]; nb[nn_] = 1; box[nn_, :1] = [[0, 0, 0, 16, 16, 16]]; VV[q_[:, 0], q_[:, 1], q_[:, 2]] = nn_; remis.append(("f", q_, i)); nn_ += 1
            continue
        if (b0[:6] == "o:roc_" and b0[-6:] != "_dalle" and b0[-9:] != "_escalier" or b0 == "o:terre_mine") and nn_+12 < n+3990:   # la paroi continue : chaque bloc prend le morceau de sa place
            from PIL import Image; m_ = np.array(Image.open("src/main/resources/assets/onepiecemod/textures/block/ville/"+("terre_mine_grand" if b0 == "o:terre_mine" else "roche_grand")+".png").convert("RGBA")).astype(float); m_ = m_.reshape(192, 2, 192, 2, 4).mean((1, 3)).astype(np.uint8); c = np.argwhere(VV == i); pe = tl[int(tb[i, 0].ravel()[0])].copy() if 0 else None; r_ = np.random.default_rng(i)
            for u in range(4):
                for v in range(3):
                    q_ = c[((c[:, 0]+c[:, 1]) % 4 == u) & (c[:, 2] % 3 == 2-v)]; t_ = m_[v*16:v*16+16, u*16:u*16+16].copy()
                    if b0[6:9] == "or_": [t_.__setitem__((slice(y_, y_+w_), slice(x_, x_+w_)), (255, 206, 62, 255) if r_.random() < .6 else (214, 146, 30, 255)) for x_, y_, w_ in ((int(r_.integers(1, 13)), int(r_.integers(1, 13)), int(r_.integers(1, 4))) for _ in range(9))]
                    tb[nn_, :1] = [tid(("ro", i, u, v), t_)]; nb[nn_] = 1; box[nn_, :1] = [[0, 0, 0, 16, 16, 16]]; VV[q_[:, 0], q_[:, 1], q_[:, 2]] = nn_; remis.append(("f", q_, i)); nn_ += 1
            continue
        if b0[:11] != "o:feuilles_" or not os.path.exists(f) or nn_+12 >= n+3990: continue
        from PIL import Image; g = np.array(Image.open(f).convert("RGBA")).reshape(64, 2, 64, 2, 4).mean((1, 3)).astype(np.uint8); g = np.concatenate([g, g], 1); g = np.concatenate([g, g], 0); r_ = np.random.default_rng(i); c = np.argwhere(VV == i); lot = r_.integers(0, 12, len(c))
        for k in range(12):
            bx = [[0, 0, 0, 16, 16, 16]]+[(lambda f_, a, b_, u, v_: [a, 16, b_, a+u, 16, b_+v_] if 0 else [a, 13, b_, a+u, 16, b_+v_])(0, *map(int, r_.integers(0, 8, 2)), 7, 7)]; q_ = c[lot == k]; x_, y_ = map(int, r_.integers(0, 64, 2)); tb[nn_, :1] = [tid(("f", i, k), g[y_:y_+16, x_:x_+16])]; nb[nn_] = 1; box[nn_, :1] = bx[:1]; VV[q_[:, 0], q_[:, 1], q_[:, 2]] = nn_; remis.append(("f", q_, i)); nn_ += 1
    tex = np.ascontiguousarray(np.array(tl, np.uint8))
    top = T.copy(); g = pid_ro("o:aube_soil"); s = pid_ro("sand"); top[(top == 0) & (H >= 65)] = g; top[top == 0] = s; out = np.zeros((h, w, 3), np.uint8); c = np.array([cam[0]-X0, cam[1], cam[2]-Z0, to[0]-X0, to[1], to[2]-Z0], float); q = lambda a: a.ctypes.data_as(ctypes.c_void_p)
    RELIEF = any(p[:10] == "o:branche_" or p[:8] == "o:arbre_" or p[:2] == "o:" and p[2:].split("[")[0] in creux() for p in PAL)
    if RELIEF: sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../vege")); import apercu; omb = apercu.tables()[1]; prof = np.full((h, w), 1e9, np.float32); _so.reglages(q(omb), q(prof))
    _so.rendu(q(V), q(H), q(top), q(U), N, NY, Y0, q(box), q(nb), q(tex), q(tb), q(c), w, h, ctypes.c_double(fov), ctypes.c_double(far), q(out)); from PIL import Image
    if RELIEF: _so.reglages(None, None); avant = prof.copy(); apercu.relief(cam, to, w, h, fov, far, prof, out); _so.reglages(q(omb), None); _so.ombrer(q(V), q(H), q(top), q(U), N, NY, Y0, q(box), q(nb), q(tex), q(tb), q(c), w, h, ctypes.c_double(fov), q(avant), q(prof), q(out)); _so.reglages(None, None)
    Image.fromarray(out).save(path); [VV.__setitem__((e[1][:, 0], e[1][:, 1], e[1][:, 2]), e[2]) if isinstance(e, tuple) else VV.__setitem__((e[:, 0], e[:, 1], e[:, 2]), 0) for e in remis]
def pid_ro(s): return IDS[s] if s in IDS else 3
pid("o:aube_soil"); pid("sand"); pid("dirt")
