"""La scene du theatre d'Elyshimasi : la toile de fond peinte, les bannieres, la frise en relief, les bossages, les masques, les muses, les instruments.
Charge par ile0_blocs.py ; tools/ile11/monuments.py pose les morceaux. Repere de la facade : u = a (0 a 28), y = 0 au sol de l'orchestre, b < 0 vers le public."""
def uni_(c, g=.06): return lambda r: img(c, 1-g+2*g*r.random((16, 16)))
def drape_(nom, els, tex, sound="wool", lum=0, bx=None, kind="draperie"): C[nom] = dict(name=nom, kind=kind, tex=None, png={}, fr="Décor de scène", en="Stage Set", sound=sound, hard=.4, light=lum, tool="axe", bx=[bx or [0, 0, 0, 16, 16, 16]], els=els, tx={**tex, "particle": next(iter(tex.values()))}, cache=True, solid=True)
# ------------------------------------------------------------------ la toile de fond : la baie au soleil couchant
def toile_peinte(w=17, h=8):
    W_, H_ = w*16, h*16; X_, Y_ = np.meshgrid(np.arange(W_, dtype=float), np.arange(H_, dtype=float)); im = np.zeros((H_, W_, 3)); r = np.random.default_rng(31); hz = 82.
    ciel = np.array([(54, 96, 124), (96, 128, 150), (168, 140, 166), (230, 150, 150), (248, 186, 128), (254, 222, 156)], float); k = np.clip(np.floor(Y_/hz*6+.5*np.sin(X_/19)*.4), 0, 5).astype(int); im[:] = ciel[k]
    sx, sy = 150, 66; d = np.hypot(X_-sx, Y_-sy); [im.__setitem__((d < r_) & (Y_ < hz), c) for r_, c in ((34, (255, 206, 138)), (27, (255, 226, 160)), (21, (252, 246, 208)))]
    for cx, cy, l in ((40, 22, 30), (92, 34, 22), (208, 18, 34), (246, 40, 24), (128, 14, 18), (178, 38, 16)):   # des nuages en rouleaux
        for i in range(5): x = cx+(i-2)*l/3.2; q = (np.abs(X_-x) < l/3) & (np.abs(Y_-cy-(i % 2)*4) < 3.2); im[q] = (252, 226, 214) if i % 2 else (240, 196, 196)
    for (cx, larg, ht, c, neige) in ((60, 74, 44, (92, 104, 140), 1), (18, 50, 26, (112, 118, 150), 0), (228, 60, 34, (100, 108, 146), 1), (262, 40, 22, (120, 124, 156), 0)):   # les montagnes
        t = ht*(1-np.abs(X_-cx)/larg)+2.4*np.sin(X_*.9)+1.6*np.sin(X_*.37); q = (Y_ > hz-t) & (Y_ < hz); im[q] = c; im[q & (X_ > cx)] = np.array(c)*.86; neige and im.__setitem__(q & (Y_ < hz-ht*.62+2.2*np.sin(X_*1.3)), (244, 240, 244))
    mer = Y_ >= hz; v = (np.sin((X_+7*np.sin(Y_*.6))*.24+Y_*1.1) > .72); im[mer] = (np.array((44, 128, 134))*(1-(Y_[mer, None]-hz)/90)+np.array((14, 62, 82))*((Y_[mer, None]-hz)/90)); im[mer & v] = (110, 188, 184); q = mer & (np.abs(X_-sx) < 5+(Y_-hz)*.42) & (np.sin(Y_*1.9+X_*.12) > -.1); im[q] = (254, 212, 140); im[mer & (Y_ < hz+1)] = (250, 226, 180)
    # la falaise et son temple, a gauche ; le portique dans l'eau et la jonque, a droite
    t = np.interp(X_, (0, 30, 62, 78, 90), (52, 50, 56, 70, 92))+2*np.sin(X_*.8); q = Y_ > t; q &= X_ < 90; im[q] = (120, 104, 112); im[q & ((X_.astype(int)//5+Y_.astype(int)//7) % 3 == 0)] = (98, 86, 98); im[q & (Y_ < t+4)] = (92, 140, 74)
    im[(X_ > 14) & (X_ < 58) & (Y_ > 46) & (Y_ < 50)] = (236, 224, 204); [im.__setitem__((np.abs(X_-x) < 1.6) & (Y_ > 28) & (Y_ < 46), (248, 238, 220)) for x in range(18, 57, 6)]; im[(X_ > 13) & (X_ < 59) & (Y_ > 24) & (Y_ < 28)] = (224, 208, 186); q = (Y_ <= 24) & (Y_ > 24-(22-np.abs(X_-36))*.42) & (np.abs(X_-36) < 24); im[q] = (30, 132, 124); im[q & (Y_ < 24-(22-np.abs(X_-36))*.42+2)] = (76, 184, 170)
    for x in (206, 232): im[(np.abs(X_-x) < 2.4) & (Y_ > 54) & (Y_ < 96)] = (188, 60, 56)
    im[(X_ > 196) & (X_ < 242) & (np.abs(Y_-52-np.abs(X_-219)*-.10) < 2.6)] = (150, 40, 46); im[(X_ > 202) & (X_ < 236) & (Y_ > 60) & (Y_ < 63)] = (188, 60, 56)
    q = (Y_ > 88-np.abs(X_-118)*.10) & (Y_ < 97-np.abs(X_-118)*.18) & (np.abs(X_-118) < 25); im[q] = (92, 54, 40); im[(np.abs(X_-116) < 1) & (Y_ > 52) & (Y_ < 88)] = (70, 42, 34)
    for i in range(6): q = (Y_ >= 54+i*5) & (Y_ < 58+i*5) & (X_ > 117) & (X_ < 117+11+3*np.sin(i*.7)+i*1.2); im[q] = (246, 226, 206) if i % 2 else (232, 118, 126)
    # les vagues du premier plan, en ecailles, et deux branches de cerisier dans les coins
    for j, yc in enumerate(np.arange(118, 150, 7.)):
        for xc in np.arange(-12+(j % 2)*12, W_+24, 24): e = np.hypot(X_-xc, Y_-yc); [im.__setitem__((e < 12*f) & (Y_ < yc+1), c) for f, c in ((1, (18, 84, 98)), (.78, (238, 236, 220)), (.66, (34, 126, 132)), (.4, (150, 214, 206)))]
    for s, x0 in ((1, 0), (-1, W_-1)):
        for i in range(120): x, y = x0+s*i*.72, 5+7*np.sin(i/30)+i*.10; im[np.hypot(X_-x, Y_-y) < 2.6-i*.013] = (74, 48, 44)
        for i in range(34): x, y = x0+s*(8+r.uniform(0, 78)), 8+r.uniform(-7, 16); q = np.hypot(X_-x, Y_-y); c = ((250, 176, 202), (244, 140, 180), (254, 214, 228))[i % 3]; im[q < r.uniform(3, 5.4)] = c; im[q < 1.2] = (214, 74, 120)
    im *= .97+.05*r.random((H_, W_))[..., None]; m = np.minimum(np.minimum(X_, W_-1-X_), np.minimum(Y_, H_-1-Y_)); im[m < 4] = (150, 104, 44); im[m < 3] = (224, 176, 78); im[m < 1] = (120, 82, 36); return np.dstack([im, np.full((H_, W_), 255.)])
def _toile():
    im = toile_peinte()
    for c in range(im.shape[1]//16):
        for l in range(im.shape[0]//16):
            n = f"toile_scene_{c}_{l}"; drape_(n, [pave_v(0, 0, 13, 16, 16, 16, "#p")], {"p": ID+"block/ville/"+n}, bx=[0, 0, 13, 16, 16, 16]); C[n]["png"] = {n: im[l*16:l*16+16, c*16:c*16+16][:, ::1]}
_toile()
# ------------------------------------------------------------------ masques, muses, instruments, feux de rampe
MASQ = "U 0 -5 11 16 18 16;U 2 -8 11.4 14 -5 16;U 1 -3 9.6 15 6.6 11;U 1 12 9.2 15 15 11;U 6.4 5 7.6 9.6 12.4 11;ac 2 8 10.4 6 11.4 11.2;ac 10 8 10.4 14 11.4 11.2;U 3.4 9 9.8 4.8 10.4 10.6;U 11.4 9 9.8 12.8 10.4 10.6;la -1.6 16 9.8 17.6 21 16;la 1 20.6 10.6 15 23.4 16;la -2.4 2 11 .4 17 16;la 15.6 2 11 18.4 17 16;V 0 15 8.8 16 16.6 10.6;V -2.6 -9 12 -.6 3 14;V 16.6 -9 12 18.6 3 14;la 6.4 17 8.6 9.6 20 10"
meuble("masque_rire", MASQ+";ac 3.4 -2.4 9.2 12.6 .6 10;ac 2 -.8 9.2 4.4 2.6 10;ac 11.6 -.8 9.2 14 2.6 10;la 4.4 -.4 9 11.6 .6 9.6", "Masque de comédie", "Comedy Mask", "stone", True, tool="pickaxe")
meuble("masque_pleurs", MASQ+";ac 3.4 -.6 9.2 12.6 2 10;ac 2 -3 9.2 4.4 .4 10;ac 11.6 -3 9.2 14 .4 10;eau 3 3.6 9.2 4 8 10;eau 12 3.6 9.2 13 8 10", "Masque de tragédie", "Tragedy Mask", "stone", True, tool="pickaxe")
CORPS = "U 3 0 4 13 13 12;U 2.2 0 3.2 13.8 3 12.8;U 4 3 3 5.4 13 4;U 7.2 3 2.8 8.8 14 4;U 10.6 3 3 12 13 4;U 4 13 5 12 22 11;U 2.8 19 5.4 13.2 22.6 10.6;U 6.4 22 6.4 9.6 25 9.6;U 5.2 24.6 5 10.8 31 10.6;U 4.8 25.4 7 11.2 31.8 11.4;la 4.8 28.4 4.6 11.2 29.8 11.6;U 1.2 13 4.4 3.4 21.6 8.4;U 12.6 13 4.4 14.8 21.6 8.4;U 3.6 22 4.8 12.4 14.4 6.2;la 7 19.6 4.2 9 21.6 5"
CORPS = CORPS.replace("U 3.6 22 4.8 12.4 14.4 6.2;", "U 3.6 13 4.4 12.4 15 6;")
meuble("muse_lyre", CORPS+";la 4.4 14 1.6 6 22 3.2;la 10 14 1.6 11.6 22 3.2;la 4.4 12.4 1.4 11.6 14.4 3.4;la 3.6 21.6 1.8 12.4 22.8 3;m 6.9 14 2.2 7.2 21.8 2.5;m 7.9 14 2.2 8.2 21.8 2.5;m 8.9 14 2.2 9.2 21.8 2.5;U 2.4 13.4 2 4.6 15.4 5;U 11.4 13.4 2 13.6 15.4 5", "Muse à la lyre", "Muse with a Lyre", "stone", bx=[[2, 0, 3, 14, 16, 13]], tool="pickaxe", hard=1.5)
meuble("muse_masque", CORPS+";U 4.6 12.6 1.4 11.4 21 3.6;la 4 20 1.2 12 22 4;ac 5.6 16.8 1.1 7.4 18.4 1.6;ac 8.6 16.8 1.1 10.4 18.4 1.6;ac 6 13.8 1.1 10 15 1.6;U 2.4 13.4 2 4.6 15.4 5;U 11.4 13.4 2 13.6 15.4 5", "Muse au masque", "Muse with a Mask", "stone", bx=[[2, 0, 3, 14, 16, 13]], tool="pickaxe", hard=1.5)
meuble("feu_de_rampe", "la 3 0 4 13 1.6 12;la 3 1.6 3 13 7.4 4.6;la 1.6 1.6 4 3.4 6 7;la 12.6 1.6 4 14.4 6 7;lu 5.4 1.6 6 10.6 5.4 9.6;la 4.4 7.2 3.4 11.6 8.8 5", "Feu de rampe", "Footlight", "stone", lum=13, bx=[[2, 0, 3, 14, 8, 12]], hard=.5)
meuble("taiko", "f 0 0 2 3 3 14;f 13 0 2 16 3 14;f 1 3 6 3 12 10;f 13 3 6 15 12 10;r 1.6 6 2.6 14.4 18 13.4;r 3.6 4 2.6 12.4 20 13.4;w 2.4 7 1.8 13.6 17 2.6;w 4.4 5 1.8 11.6 19 2.6;w 2.4 7 13.4 13.6 17 14.2;w 4.4 5 13.4 11.6 19 14.2;ac 6.4 10.4 1.6 9.6 13.6 1.9;la 1.2 11 6.4 1.7 13 9.6;la 14.3 11 6.4 14.8 13 9.6;b 3 20 5 13 20.8 5.8;b 3 20 9 13 20.8 9.8", "Grand tambour taiko", "Taiko Drum", "wood", bx=[[1, 0, 2, 15, 16, 14]])
meuble("harpe", "la 1 0 4 15 2 12;b 2 2 6 5 20 10;b 3 18 6.4 6 23 9.6;la 5 21.6 7 11 24 9;la 10 23 7 14.4 26 9;la 12.6 2 7 14.6 24 9;la 12.2 25.6 6.6 15 28 9.4;"+";".join(f"m {x} {y0} 7.8 {x+.3} {22+(x-5)*.3:.1f} 8.1" for x, y0 in ((5.6, 14), (6.8, 11), (8, 8), (9.2, 5.6), (10.4, 3.6), (11.6, 2))), "Harpe", "Harp", "wood", bx=[[1, 0, 4, 15, 16, 12]])

# ------------------------------------------------------------------ la pierre en relief : ce qui casse les murs droits
meuble("triglyphe", "a 0 0 13 16 16 16;mo 1 1 10.6 4.6 13 13;mo 6.2 1 10.6 9.8 13 13;mo 11.4 1 10.6 15 13 13;mo 0 13 9.6 16 16 16;a 1.4 -1.6 11 4.2 1 14;a 6.6 -1.6 11 9.4 1 14;a 11.8 -1.6 11 14.6 1 14", "Triglyphe", "Triglyph", "stone", True, tool="pickaxe", hard=1.5)
meuble("metope_fleur", "T 0 0 14 16 16 16;mo 0 13 9.6 16 16 16;mo 0 0 12 16 1.6 16;a 6 5.4 10.6 10 9 14;a 6.4 9 11 9.6 12.6 14;a 6.4 1.9 11 9.6 5.4 14;a 2.4 5.6 11 6 8.8 14;a 10 5.6 11 13.6 8.8 14;G 7 6.2 9.8 9 8.2 11", "Métope à la fleur", "Blossom Metope", "stone", True, tool="pickaxe", hard=1.5)
meuble("denticules", "mo 0 12 6 16 16 16;a 0 10 9 16 12 16;a 1 5 9 5 10 16;a 7 5 9 11 10 16;a 13 5 9 16 10 16", "Denticules", "Dentils", "stone", True, tool="pickaxe", hard=1.5)
for n_, e_ in (("a", "a .6 .6 12 15.4 15.4 16;a 2 2 10.6 14 14 12"), ("b", "a .6 .6 12.4 9.4 7.4 16;a 10.2 .6 11 15.4 7.4 16;a .6 8.4 10.8 6 15.4 16;a 6.8 8.4 12.6 15.4 15.4 16"), ("c", "mo .4 .4 13 15.6 15.6 16;a 3 3 11 13 13 13;mo 5.6 5.6 10 10.4 10.4 11"), ("d", "a .6 .6 11.4 15.4 7.4 16;a .6 8.4 13 7.6 15.4 16;a 8.4 8.4 11.8 15.4 15.4 16")): meuble("bossage_"+n_, e_, "Pierre en relief", "Raised Stone", "stone", True, tool="pickaxe", hard=1.5); C["bossage_"+n_]["uvpos"] = 1
meuble("volute", "a 0 0 12 16 3 16;a 13 3 11 16 16 16;a 3 13 11 13 16 16;a 3 6 11 5.6 13 16;a 5.6 6 11 10.4 8.4 16;a 8 8.4 11 10.4 10.6 16;G 6.4 9.4 11.6 7.6 10.6 13", "Volute", "Stone Scroll", "stone", True, tool="pickaxe", hard=1.5)
def etendard_(nom, fond, sombre, clair):
    """Une grande banniere de deux blocs sur cinq : tringle, galon, fleur blanche, bas en queue d'aronde ; le tissu ondule un peu."""
    W_, H_ = 32, 80; X_, Y_ = np.meshgrid(np.arange(W_), np.arange(H_)); r = np.random.default_rng(len(nom)); im = np.zeros((H_, W_, 4)); im[..., 3] = 255; pli = .94+.09*np.cos((X_+1.4*np.sin(Y_/11))*2*np.pi/10.6); im[..., :3] = np.array(fond)*pli[..., None]*(.98+.04*r.random((H_, W_)))[..., None]
    g = (X_ < 4) | (X_ > 27) | (Y_ < 8); m = (X_ >= 2) & (X_ <= 29) & (Y_ >= 2) & (Y_ <= 77-9*np.clip(1-np.abs(X_-15.5)/9, 0, 1)); im[g, :3] = np.array(sombre)*pli[g][..., None]; q = ((X_ == 4) | (X_ == 27)) & (Y_ >= 8) | (Y_ == 8) & (X_ > 3) & (X_ < 28); im[q, :3] = (232, 190, 96)
    cx, cy = 15.5, 34.5; d = np.hypot(X_-cx, Y_-cy); a = np.arctan2(Y_-cy, X_-cx)+np.pi/2; pet = d < 5.4+4.6*np.abs(np.cos(a*2.5))**.6; ech = np.abs(np.cos(a*2.5)) > .985; im[pet, :3] = (250, 244, 236); im[pet & ech & (d > 8), :3] = fond; im[pet & (np.abs(np.cos(a*2.5)) < .22), :3] = clair; im[d < 2.6, :3] = (240, 196, 92)
    for k, yy in enumerate((54, 60)): q = (np.abs(Y_-yy-2*np.sin(X_*.78)) < 1) & (X_ > 5) & (X_ < 26); im[q, :3] = (250, 244, 236) if k else clair
    im[(Y_ < 2) | (Y_ < 4) & (X_ % 8 < 3), :3] = (226, 176, 74)
    for c in range(2):
        for l in range(5):
            s_ = (slice(l*16, l*16+16), slice(c*16, c*16+16)); n = f"{nom}_{c}_{l}"; t = ID+"block/ville/"+n; E = []
            for x0, x1, z in ((0, 4, 13), (4, 8, 12.4), (8, 12, 13), (12, 16, 12.4)): k = np.zeros((16, 16), bool); k[:, x0:x1] = m[s_][:, x0:x1]; E += [pave_v(x, 16-y-h, z, x+w, 16-y, z+1.2, "#p") for x, y, w, h in rects(k)]
            l == 0 and E.append(pave_v(0 if c else -1, 13.4, 11.4, 17 if c else 16, 15.6, 13.8, "#o")); drape_(n, E, {"p": t, "o": "minecraft:block/gold_block"}, bx=[0, 0, 11, 16, 16, 16]); C[n]["png"] = {n: im[s_]}
etendard_("etendard_rose", (226, 96, 136), (176, 52, 96), (250, 196, 212)); etendard_("etendard_turquoise", (26, 134, 124), (14, 88, 86), (150, 220, 206))
