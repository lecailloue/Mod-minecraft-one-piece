"""Le coeur d'or du colosse de la mine : un coeur de braise serti d'or, casse en trois morceaux, chacun sur son autel dans le labyrinthe (world/CoeurMine.java, AutelCoeur.java). Charge a la fin de ile23_vie.py ; les objets sont faits dans aventure.py."""
COEUR_ = ("..aaa....bbb..", ".aaaaa..bbbbb.", "aaaaaaaabbbbbb", "aaaaaaaabbbbbb", "aaaaaaabbbbbbb", "aaaaaabbbbbbbb", "aaaaaabbbbbbbb", ".aaaaccbbbbbb.", "..aaccccbbcc..", "...cccccccc...", "....cccccc....", ".....cccc.....", "......cc......")   # quatorze cases sur treize : a, b, c, les trois morceaux
COEUR_M = np.array([[c != "." for c in l] for l in COEUR_]); COEUR_P = np.array([["abc".find(c) for c in l] for l in COEUR_])
def _prof():
    d = np.zeros((13, 14), int); m = np.pad(COEUR_M, 1); k = COEUR_M.copy(); n = 0
    while k.any(): d[k] = n+1; q = np.pad(k, 1); k = q[1:-1, 1:-1] & q[:-2, 1:-1] & q[2:, 1:-1] & q[1:-1, :-2] & q[1:-1, 2:]; n += 1
    return d
COEUR_D = _prof()
def coeur_pieces(p, dx=1., dy=1.5, z=8., ech=1.):
    """Les paves du morceau p : un cerclage d'or, un ventre de braise bombe ; les cassures montrent la braise. Le coeur entier tient dans un bloc ; sa ligne du bas est a dy."""
    E = []; P = lambda m, x0, y0, x1, y1, e: E.append({"from": [round(dx+x0*ech, 2), round(dy+(13-y1)*ech, 2), round(z-e*ech, 2)], "to": [round(dx+x1*ech, 2), round(dy+(13-y0)*ech, 2), round(z+e*ech, 2)], "faces": {f: {"texture": "#"+m, "uv": [round(v*(.55 if m == "or" and i_ % 2 else 1), 2) for i_, v in enumerate(uv)]} for f, uv in
        dict(north=(x0*16/14, y0*16/13, x1*16/14, y1*16/13), south=(x0*16/14, y0*16/13, x1*16/14, y1*16/13), east=(x1*16/14-.8, y0*16/13, x1*16/14, y1*16/13), west=(x0*16/14, y0*16/13, x0*16/14+.8, y1*16/13), up=(x0*16/14, y0*16/13, x1*16/14, y0*16/13+.8), down=(x0*16/14, y1*16/13-.8, x1*16/14, y1*16/13)).items()}, **({"neoforge_data": {"block_light": 15, "sky_light": 15, "ambient_occlusion": False}} if m == "braise" else {})})
    for y in range(13):   # ligne par ligne, les cases de meme epaisseur ensemble
        x = 0
        while x < 14:
            if not COEUR_M[y, x] or COEUR_P[y, x] != p: x += 1; continue
            x0 = x; d = COEUR_D[y, x]
            while x < 14 and COEUR_M[y, x] and COEUR_P[y, x] == p and COEUR_D[y, x] == d: x += 1
            P("or" if d == 1 else "braise", x0, y, x, y+1, {1: 2.3, 2: 2.0, 3: 2.7}.get(d, 3.2))
    return E
def _braise(r):   # la braise : presque blanche au milieu, orange puis rouge au bord, des carreaux de lumiere
    y, x = np.mgrid[0:16, 0:16]; d = np.hypot((x-7.5)/7.6, (y-7.)/7.4); k = np.clip(1-d+.16*(r.random((16, 16))-.5), 0, 1)[..., None]; a, b, c, e = [np.array(q, float) for q in ((196, 62, 12), (246, 132, 20), (255, 196, 60), (255, 240, 170))]
    o = np.where(k < .33, a+(b-a)*k/.33, np.where(k < .66, b+(c-b)*(k-.33)/.33, c+(e-c)*(k-.66)/.34)); return np.concatenate([o.clip(0, 255), np.full((16, 16, 1), 255.)], -1).astype(np.uint8)
add("coeur_braise", "texture", _braise, "", "")
GRIF_ = lambda x, z, sx, sz: f"OV {x} 11 {z} {x+1.6} 15 {z+1.6};OV {x+sx*.9:.1f} 14.4 {z+sz*.9:.1f} {x+sx*.9+1.4:.1f} 17 {z+sz*.9+1.4:.1f}"
add("autel_coeur", "autel_coeur", None, "Autel du cœur d'or", "Golden Heart Altar", "stone", -1, tool="pickaxe", light=7, bx=[[1, 0, 1, 15, 12, 15]],
    el="pf 0 0 0 16 2.6 16;fm 1.4 2.6 1.4 14.6 4.4 14.6;pf 3 4.4 3 13 9.4 13;fm 1.8 9.4 1.8 14.2 11.6 14.2;OV 2.4 4.6 2.4 4 9.2 4;OV 12 4.6 2.4 13.6 9.2 4;OV 2.4 4.6 12 4 9.2 13.6;OV 12 4.6 12 13.6 9.2 13.6;OV 5.4 11.6 5.4 10.6 12.3 10.6;"+";".join(GRIF_(x, z, sx, sz) for x, z, sx, sz in ((3.2, 3.2, 1, 1), (11.2, 3.2, -1, 1), (3.2, 11.2, 1, -1), (11.2, 11.2, -1, -1))))
