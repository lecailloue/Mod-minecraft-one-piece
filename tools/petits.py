"""Les petits bateaux, plus courts que le voilier d'aventure : le Radeau du Naufrage, la Loutre, la Cocotte et l'Espadon. Tout est construit ici, planche par planche (tools/chantier.py).

Usage : python3 tools/petits.py <dossier> [nom...]   puis, pour chacun, dragonconvert.py, bateaux.py, clignote.py et palette.py comme pour les autres bateaux
"""
import math, sys
import numpy as np
from chantier import *
sin, cos, pi = math.sin, math.cos, math.pi
IRON, STEEL, GOLD, DARK = metal((60, 60, 66)), metal((146, 152, 160)), metal((212, 152, 54)), plain((40, 38, 42), .06)
ROPE, LIGHT, WHITE = rope(), glass(), wood((236, 212, 184), .45, .06)
OAK, MAST, DECK = wood((150, 86, 42)), wood((122, 62, 28), 1.1), [wood((168, 98, 52), nails=True), wood((158, 90, 46), nails=True), wood((176, 106, 58), nails=True)]
def lift(k): return lambda t, k=k: k
def rock(b, roll=1.5, pitch=.7, up=1.):
    """Au mouillage il roule un peu ; en route il leve le nez, sans que l'arriere du pont touche l'eau."""
    b.waves("float", "coque", "rotation", 8, 1, lambda t: [pitch*sin(2*pi*t+.8), 0, roll*sin(2*pi*t)]); b.waves("float", "coque", "position", 8, 2, lambda t: [0, .03*sin(2*pi*t), 0])
    b.waves("sail", "coque", "rotation", 6, 2, lambda t: [up+.4*sin(2*pi*t), 0, .6*sin(pi*t)]); b.waves("sail", "coque", "position", 6, 2, lambda t: [0, .04*sin(2*pi*t+1.2), 0])
def skull(n=26, back=(36, 32, 40), ink=(238, 226, 208), px=2):
    pic = np.zeros((n*2, n*3, 3)); pic[:] = tint(back, weave(n*3, n*2, np.random.default_rng(3)))
    rows = ["..#.......#..", ".###.###.###.", "..#.#####.#..", "...#######...", "...#..#..#...", "...#######...", "....##.##....", "..#.#####.#..", ".###.#.#.###.", "..#.......#.."]
    stamp(pic, rows, {"#": ink}, (n*3-13*px*2)//2+px, (n*2-10*px*2)//2, px*2); return pic
def fish(pic, x0, y0, px, ink, hole):
    """Un poisson, le nez vers la gauche : 26 pixels de long, 13 de haut."""
    rows = [["#" if ((x-9.5)/9.5)**2+((y-6)/4.6)**2 < 1 or 17 < x and abs(y-6) < (x-16.4)*.78 and abs(y-6) > (x-22)*.9 or abs(x-10-abs(y-6)*.35) < 2.6 and abs(y-6) < 6.2 else "." for x in range(26)] for y in range(13)]
    for x, y in ((4, 4), (4, 5), (5, 4), (5, 5)): rows[y][x] = "o"
    for y in range(3, 10): rows[y][8+(abs(y-6) < 2)] = "o"
    stamp(pic, ["".join(r) for r in rows], {"#": ink, "o": hole}, x0, y0, px)
def gutter(b, inn, y, z0, z1, mat, wide=.36):
    """La gouttiere : une planche qui suit la coque au ras du pont, et bouche le jour."""
    b.rail(lambda z, t: V(inn(z, y-.06)+.03-wide/2, y-.02, z), np.linspace(z0, z1, 9), 0, wide, .07, mat, "gouttiere", bone="pont")
def lines(zbow, zstern, zmax, wide, tail, low, bow, stern, forefoot=1.1, full=.3, stem=2.3, rise=.35):
    """Les formes d'une coque : rend "side(z, t)", "at(z, y)" (la demi-largeur a cette hauteur), et "top(z)" (le plat-bord)."""
    def beam(z):
        if z < zmax: u = min(1, (zmax-z)/(zmax-zbow)); return max(.05, wide*(1-u**stem)**.85)
        return wide*(1-tail*((z-zmax)/(zstern-zmax))**2.2)
    f = lambda z: min(1, max(0, (zmax-z)/(zmax-zbow))); g = lambda z: min(1, max(0, (z-zmax)/(zstern-zmax)))
    top = lambda z: low+(bow-low)*f(z)**2.2+(stern-low)*g(z)**2; keel = lambda z: forefoot*max(0, (f(z)-.68)/.32)**2+rise*g(z)**3
    shape = lambda z, t: (full+(1.02-full)*(1-(1-t)**2.6))**(1+1.3*f(z)**2)
    side = lambda z, t: V(beam(z)*shape(z, t), keel(z)+(top(z)-keel(z))*t, z)
    at = lambda z, y: beam(z)*shape(z, min(1, max(0, (y-keel(z))/(top(z)-keel(z)))))
    return side, at, top, keel, beam

# ------------------------------------------------------------------ la Loutre : une barque de peche a voile, une loutre a la proue
def loutre():
    b = Boat("loutre", .55, .9); TEAL, CREAM, TAR = (44, 118, 116), (238, 212, 178), (62, 38, 28)
    side, at, top, keel, beam = lines(-5.3, 5.2, .5, 2.12, .36, 1.78, 2.55, 2.1); zs = np.concatenate([np.linspace(-5.3, -2, 6), np.linspace(-1.1, 5.2, 7)]); ts = [0, .17, .34, .52, .7, .86, 1]
    tar, hull, teal, cream = wood(TAR, .7, .1), wood((164, 96, 46), 1, .2, True), wood(TEAL, .5, .05, True, .05), wood(CREAM, .5, .05)
    b.hull(side, zs, ts, [tar, tar, hull, hull, hull, teal], clink=.05)
    for t0, t1 in zip(ts[:-1], ts[1:]):  # le tableau arriere
        p, q = side(5.2, t0), side(5.2, t1); w = (p[0]+q[0])/2; b.box("bordes", "tableau", -w, p[1], 5.1, w, q[1]+.02, 5.24, tar if t1 < .4 else teal if t1 > .9 else hull)
    b.rail(side, zs, 1, .26, .12, cream, lift=.05); b.rail(side, zs, .86, .1, .09, cream, "listel", out=.03); b.box("bordes", "couronnement", -beam(5.2)-.08, top(5.2), 5.04, beam(5.2)+.08, top(5.2)+.12, 5.32, cream)
    b.beam("bordes", "quille", (0, .04, -3.4), (0, .3, 5.3), .18, .3, tar); ks = np.linspace(-3.4, -5.3, 6)
    for u, v in zip(ks[:-1], ks[1:]): b.beam("bordes", "brion", (0, keel(u), u-.03), (0, keel(v), v-.03), .18, .3, tar, more=.05)
    b.beam("bordes", "etrave", (0, 1.0, -5.32), (0, 2.75, -5.42), .2, .3, tar, up=(0, 0, 1))
    # le plancher, le pont avant et sa marche
    inn = lambda z, y: at(z, y)-.12; b.deckplanks(lambda z: inn(z, .92), .9, -2.75, 5.12, .37, DECK, cuts=[[1.1], [-.6, 3], [2.2], [.2, 3.9]]); gutter(b, inn, .9, -2.7, 5.1, OAK); b.deckplanks(lambda z: inn(z, 1.72)-.02, 1.72, -5.1, -2.6, .33, DECK, thick=.09)
    for i in range(-5, 6):
        x = i*.33; h = inn(-2.6, 1.3)
        if abs(x) < h: b.box("pont", "cloison", x-.165, .9, -2.72, x+.165, 1.64, -2.6, OAK)
    b.box("pont", "marche", -.55, .9, -2.6, .55, 1.3, -2.15, OAK, solid=True); b.box("pont", "marche_dessus", -.6, 1.26, -2.62, .6, 1.33, -2.1, DECK[0])
    for z in (-1.9, -.4, 1.1, 2.6, 4.1):  # les membrures
        for y0, y1 in ((.9, 1.35), (1.3, top(z))):
            for k in (1, -1): b.beam("pont", "membrure", (k*(inn(z, y0)-.03), y0, z), (k*(inn(z, y1)-.03), y1, z), .12, .1, OAK, up=(0, 0, 1))
    # le mat, la corne et la bome, la voile a corne et le foc
    M = -1.55; b.bone("mat", "coque", (0, .9, M)); b.pole("mat", "mat", (0, .8, M), (0, 8.3, M), .3, MAST, .2, 4); b.box("mat", "emplanture", -.28, .9, M-.28, .28, 1.05, M+.28, OAK); b.box("mat", "pomme", -.13, 8.3, M-.13, .13, 8.45, M+.13, GOLD)
    for y in (2.9, 5.9): b.hoop("mat", "cercle", (0, y, M), (0, 1, 0), .3, .12, GOLD)
    b.bone("bome", "mat", (0, 3.05, M)); b.pole("bome", "bome", (0, 3.05, M+.1), (0, 3.15, 3.35), .17, MAST, .12, 2); b.pole("bome", "corne", (0, 6.15, M+.1), (0, 7.75, 1.55), .15, MAST, .1, 2)
    pic = np.zeros((330, 300, 3)); pic[:] = tint((240, 214, 180), weave(300, 330, b.rng, 50))
    for k in range(0, 300, 100): pic[:, k:k+50] = tint((62, 138, 134), weave(300, 330, b.rng, 50))[:, k:k+50]*1.0
    fish(pic, 58, 128, 7, (104, 52, 28), (244, 222, 190))
    c00, c10, c11, c01 = V(0, 6.08, M+.18), V(0, 7.62, 1.5), V(0, 3.28, 3.2), V(0, 3.2, M+.18)  # en haut au mat, en haut a la corne, en bas a la bome, en bas au mat
    b.bone("voile_corne", "bome", (0, 3.15, M+.1)); b.sail("voile_corne", "grand_voile", lambda u, v: (c00*(1-u)+c10*u)*(1-v)+(c01*(1-u)+c11*u)*v+V(.42*sin(pi*u*.92)*sin(pi*(v*.8+.1)), 0, 0), 7, 12, pic)
    j0, j1, j2 = V(0, 7.5, M-.16), V(0, 2.75, -5.15), V(.25, 3.0, M-.55); foc = np.zeros((300, 200, 3)); foc[:] = tint((240, 214, 180), weave(200, 300, b.rng, 40)); foc[210:236] = tint((62, 138, 134), weave(200, 300, b.rng, 40))[210:236]
    b.bone("voile_foc", "coque", (0, 2.8, -5)); b.sail("voile_foc", "foc", lambda u, v: j0*(1-v)+(j1*(1-u)+j2*u)*v+V(.3*sin(pi*u)*sin(pi*v), 0, 0), 4, 12, foc)
    for p, q in (((0, 8.15, M), (0, 2.65, -5.3)), ((0, 8.1, M), (1.95, 1.9, -.6)), ((0, 8.1, M), (-1.95, 1.9, -.6)), ((0, 8.2, M), (0, 7.75, 1.5)), ((0, 3.08, 2.5), (-1.72, 2.0, 2.9))): b.beam("mat", "cordage", p, q, .045, .045, ROPE)
    b.flag("mat", "pavillon", (0, 9.05, M+.04), skull(20, TEAL), 1.35, .8); b.pole("mat", "hampe", (0, 8.4, M), (0, 9.15, M), .07, MAST)
    # la barre, la couchette, les coffres
    b.wheel(0, 2.0, 3.35, .56, MAST, GOLD, .9); b.helm = dict(centre=[0, 2.0, 3.35], pilote=[0, .9, 4.05]); red = cloth((176, 58, 48)); b.bed(-1.32, .9, .85, OAK, cloth((236, 220, 196)), cloth(TEAL), wake=[-.5, .9, .9])
    b.chest(1.02, .9, 3.75, 90, wood((150, 84, 36)), IRON, GOLD); b.chest(-1.05, .9, 3.35, -90, wood((150, 84, 36)), IRON, GOLD)
    # les caisses de poissons, la canne, les nasses et le filet
    silver, blue = plain((168, 186, 196), .08), plain((78, 116, 150), .1)
    for i, z in enumerate((-.55, .5)):
        x = 1.28; b.box("pont", "caisse", x-.4, .9, z-.46, x+.4, .98, z+.46, OAK); b.wall(x-.42, .9, z-.48, x+.42, 1.36, z+.48)
        for e in (-1, 1): b.box("pont", "caisse", x+e*.4-.04, .94, z-.48, x+e*.4+.04, 1.36, z+.48, DECK[i]); b.box("pont", "caisse", x-.4, .94, z+e*.46-.04, x+.4, 1.34, z+e*.46+.04, DECK[1-i])
        for k in range(9): a = b.rng.random()*180; q = V(x+(k % 3-1)*.2, 1.2+.05*(k % 2), z+(k//3-1)*.27); R = Ry(a)@Rz(12*(k % 2)); b.put("pont", "poisson", (.42, .13, .15), q, R, silver if k % 3 else blue); b.put("pont", "queue", (.1, .16, .05), q+R@V(.25, 0, 0), R, blue)
    b.gears.append(dict(nom="canne a peche", zone_clic=[1.45, 1.3, 1.45, 2.35, 2.5, 2.25])); b.beam("pont", "canne", (1.72, 1.55, 1.85), (4.1, 4.3, 1.5), .06, .06, MAST); b.beam("pont", "canne_poignee", (1.62, 1.43, 1.86), (1.98, 1.85, 1.81), .1, .1, plain((90, 50, 30))); b.box("pont", "moulinet", 1.78, 1.5, 1.72, 1.96, 1.68, 1.98, GOLD); b.box("pont", "fourche", 1.72, 1.6, 1.78, 1.9, 1.84, 1.92, IRON); b.beam("pont", "ligne", (4.08, 4.28, 1.5), (4.3, 1.1, 1.45), .02, .02, plain((230, 230, 230)))
    for x, z in ((-.62, -3.35), (.55, -3.6)):
        b.box("pont", "nasse_fond", x-.3, 1.72, z-.3, x+.3, 1.78, z+.3, OAK)
        for k in range(4): a = k*pi/4+pi/8; b.box("pont", "nasse_cercle", x-.3, 1.98+.24*sin(a*1)-.03, z-.3+.18*k, x+.3, 1.98+.24*sin(a)+.03, z-.26+.18*k, ROPE)
        for k in range(4): b.box("pont", "nasse_barreau", x-.31+.2*k, 1.76, z-.31, x-.27+.2*k, 2.2, z+.31, OAK)
        b.wall(x-.31, 1.72, z-.31, x+.31, 2.2, z+.31)
    net = np.zeros((72, 200, 4)); yy, xx = np.mgrid[0:72, 0:200]; k = (((xx+yy) % 14 < 2) | ((xx-yy) % 14 < 2)); net[k] = (206, 178, 120, 255)
    for z0, z1 in ((-1.2, .2), (.2, 1.3)):
        a, c = side(z0, .97), side(z1, .97); d, e = side(z1, .42), side(z0, .42); n = V(.14, 0, 0); p = b.panel("pont", "filet", e+n, d+n, c+n, a+n, .02, ROPE, over=.02, skip=("up", "down", "north", "south")); p["paint"] = {f: (lambda f, w, h, rng, dim: np.tile(net, (3, 2, 1))[:h, :w]) for f in ("east", "west")}; p["skip"].add("west")
        for k in range(3): q = a+(c-a)*(k+.5)/3; b.box("pont", "flotteur", q[0]+.08, q[1]-.06, q[2]-.11, q[0]+.26, q[1]+.1, q[2]+.11, plain((206, 116, 58), .09))
    b.lantern("pont", "lanterne", 0, 2.24, 5.18, IRON, LIGHT); b.lantern("mat", "fanal", .3, 3.45, M, IRON, LIGHT, .9); b.box("mat", "potence", 0, 3.9, M-.03, .33, 3.96, M+.03, IRON); b.lantern("pont", "lanterne", -1.1, 1.72, -4.05, IRON, LIGHT, .9)
    # la loutre : le buste sort de l'etrave, un coquillage entre les pattes ; la queue pend a l'arriere
    fur, soft, pale, nose = plain((122, 78, 50), .12, (.12, .2, .12), 3), plain((146, 98, 66), .12, (.1, .16, .1), 3), plain((236, 206, 166), .08, (.08, .14, .08), 4), plain((38, 28, 28), .05)
    b.bone("tete", "coque", (0, 3.1, -5.45)); T = "tete"; b.beam("bordes", "loutre_buste", (0, 1.95, -4.75), (0, 3.2, -5.62), 1.02, .84, fur, up=(0, 0, 1), more=.1); b.beam("bordes", "loutre_ventre", (0, 2.05, -5.12), (0, 3.15, -5.92), .72, .3, pale, up=(0, 0, 1)); b.beam("bordes", "loutre_dos", (0, 1.85, -4.35), (0, 2.6, -4.95), .8, .6, fur, up=(0, 0, 1))
    b.box(T, "crane", -.56, 3.3, -6.3, .56, 4.12, -5.35, fur); b.box(T, "crane_haut", -.44, 4.06, -6.2, .44, 4.24, -5.45, fur); b.box(T, "joues", -.66, 3.26, -6.36, .66, 3.72, -5.65, soft); b.box(T, "nuque", -.46, 3.2, -5.45, .46, 3.95, -5.22, fur); b.box(T, "museau", -.38, 3.28, -6.66, .38, 3.66, -6.3, pale); b.box(T, "menton", -.28, 3.18, -6.56, .28, 3.32, -6.2, pale); b.box(T, "truffe", -.15, 3.62, -6.74, .15, 3.78, -6.5, nose)
    start = len(b.cubes); b.box(T, "oreille", .42, 3.98, -5.78, .68, 4.26, -5.6, fur); b.box(T, "oreille_dedans", .47, 4.02, -5.8, .63, 4.18, -5.76, pale); b.box(T, "oeil", .26, 3.72, -6.36, .46, 3.96, -6.28, nose); b.box(T, "reflet", .36, 3.86, -6.38, .43, 3.93, -6.35, plain((255, 255, 255), 0)); b.box(T, "sourcil", .24, 3.98, -6.34, .48, 4.04, -6.27, soft)
    for y, e in ((3.5, .16), (3.42, 0), (3.34, -.14)): b.beam(T, "moustache", (.34, y, -6.5), (.98, y+e, -6.38), .025, .025, plain((250, 236, 214), 0))
    b.beam("bordes", "bras", (.52, 2.95, -5.5), (.3, 2.62, -6.2), .28, .26, fur, more=.06); b.box("bordes", "patte", .1, 2.5, -6.46, .42, 2.76, -6.14, soft); b.both(start)
    for k in range(-2, 3): b.put("bordes", "coquillage", (.15, .5-.05*abs(k), .09), V(k*.115, 2.93-.035*abs(k), -6.42), Rz(-k*15), plain((238, 150, 130) if k % 2 else (250, 196, 170), .06))
    b.box("bordes", "coquillage_pied", -.13, 2.6, -6.48, .13, 2.74, -6.36, plain((222, 130, 112), .06)); ps = [V(0, 1.72, 5.2), V(0, 1.5, 5.75), V(0, 1.42, 6.3), V(0, 1.62, 6.8), V(0, 1.98, 7.12)]
    for i in range(4): w = .62-.12*i; b.beam("bordes", "queue", ps[i], ps[i+1], w, .26-.03*i, fur, more=.05)
    b.waves("float", T, "rotation", 8, 1, lambda t: [3*sin(2*pi*t), 4*sin(2*pi*t+1), 0]); b.waves("sail", T, "rotation", 6, 2, lambda t: [2+2.5*sin(2*pi*t), 0, 0]); b.box("bordes", "safran", -.05, .1, 5.24, .05, 1.35, 5.75, tar)
    # ce qui arrete : le bord, le plancher, le pont avant
    b.wall(-1.9, 0, -4.4, 1.9, .55, 5.1); b.sides(lambda z: inn(z, .95), lambda z: at(z, 1.5)+.06, .3, 1.9, -2.7, 5.2, .45); b.wall(-1.5, .3, 5.08, 1.5, 2.2, 5.3)
    z = -2.7
    while z < 5.1: w = inn(z+.2, .92); b.wall(-w-.05, .5, z, w+.05, .9, min(5.12, z+.45)); z += .45
    z = -5.2
    while z < -2.6: e = min(-2.6, z+.35); w = max(inn(z, 1.72), inn(e, 1.72)); b.wall(-w-.1, .5, z, w+.1, 1.72, e); b.sides(lambda q: inn(q, 1.75), lambda q: at(q, 2)+.08, 1.2, top(z)+.12, z, e); z = e
    b.wall(-.66, 1.7, -6.4, .66, 4.2, -4.75); b.wall(-.16, .9, M-.16, .16, 8.3, M+.16)
    b.ladder(at(1.95, 1.2)+.1, 1.95, 1, 1.9, .05, OAK) if False else None; b.ladder(-(at(-1.35, 1.2)+.08), -1.35, -1, 1.9, .1, OAK); b.gang = [dict(entree=[-1.2, .9, -1.35])]
    b.anim("sails_furl", 2.2, False, {k: {"scale": [(0, (1, 1, 1)), (1.6, (1, .16, 1)), (2.2, (1, .07, 1))]} for k in ("voile_corne", "voile_foc")}); b.anim("sails_unfurl", 2.0, False, {k: {"scale": [(0, (1, .07, 1)), (1.2, (1, .8, 1)), (1.6, (1, 1.04, 1)), (2.0, (1, 1, 1))]} for k in ("voile_corne", "voile_foc")})
    for kind, length, a in (("float", 8, 2.5), ("sail", 6, 2)): b.waves(kind, "bome", "rotation", length, 1 if kind == "float" else 2, lambda t, a=a: [0, (0 if kind == "float" else 9)+a*sin(2*pi*t), 0])
    rock(b); return b, dict(dimensions=dict(longueur=13.9, largeur=4.6, hauteur=9.1))

# ------------------------------------------------------------------ l'Espadon : un voilier de course, long et bas ; la coque est le poisson, l'epee sert de beaupre, la grand-voile de nageoire
def espadon():
    b = Boat("espadon", .6, .95); b.bone("nageoires", "coque", (0, 1, -2)); b.fixed.add("nageoires"); NAVY, BLUE, SILVER, CREAM = (28, 58, 104), (52, 102, 156), (206, 214, 220), (240, 222, 192)
    side, at, top, keel, beam = lines(-6.1, 5.9, .7, 1.8, .46, 1.74, 2.2, 1.98, forefoot=1.0, full=.24, stem=2.0, rise=.5); zs = np.concatenate([np.linspace(-6.1, -2.4, 7), np.linspace(-1.5, 5.9, 8)]); ts = [0, .2, .4, .55, .7, .85, 1]
    navy, blue, silver, cream = wood(NAVY, .5, .04, True), wood(BLUE, .5, .04, True), wood(SILVER, .35, .04), wood(CREAM, .45, .04); wave = [navy, navy, blue, silver, silver, blue, navy, navy, blue, silver, silver, blue, navy, navy]
    b.hull(side, zs, ts, [silver, silver, [silver, blue, blue, silver, silver, blue, blue, silver, silver, blue, blue, silver, silver, blue], [blue], navy, navy])
    for t0, t1 in zip(ts[:-1], ts[1:]): p, q = side(5.9, t0), side(5.9, t1); w = (p[0]+q[0])/2; b.box("bordes", "tableau", -w, p[1], 5.8, w, q[1]+.02, 5.94, silver if t1 < .5 else navy)
    b.rail(side, zs, 1, .22, .11, cream, lift=.04); b.rail(side, zs, .7, .07, .07, metal((214, 164, 70)), "filet_or", out=.03); b.box("bordes", "couronnement", -beam(5.9)-.06, top(5.9), 5.76, beam(5.9)+.06, top(5.9)+.1, 6.0, cream)
    b.beam("bordes", "quille", (0, .02, -3.8), (0, .42, 5.9), .16, .28, silver); ks = np.linspace(-3.8, -6.1, 6)
    for u, v in zip(ks[:-1], ks[1:]): b.beam("bordes", "brion", (0, keel(u), u-.02), (0, keel(v), v-.02), .16, .28, silver, more=.05)
    inn = lambda z, y: at(z, y)-.12; b.deckplanks(lambda z: inn(z, .97), .95, -1.05, 5.82, .32, DECK, cuts=[[1.6], [.4, 3.6], [2.6], [1, 4.4]]); gutter(b, inn, .95, -1.0, 5.8, OAK); teck = [wood((186, 132, 82), .8, .1), wood((178, 124, 74), .8, .1), wood((194, 140, 90), .8, .1)]; b.deckplanks(lambda z: inn(z, 1.74)-.02, 1.74, -5.9, -1.0, .26, teck, thick=.09, cuts=[[-3], [-4.2, -2], [-3.6], [-2.6]])
    for i in range(-5, 6):
        x = i*.3
        if abs(x) < inn(-1, 1.3): b.box("pont", "cloison", x-.15, .95, -1.12, x+.15, 1.66, -1.0, cream if i % 2 else navy)
    b.box("pont", "marche", -.5, .95, -1.0, .5, 1.36, -.56, OAK, solid=True); b.box("pont", "marche_dessus", -.55, 1.32, -1.02, .55, 1.39, -.5, DECK[0])
    for z in (.4, 1.9, 3.4, 4.9):
        for k in (1, -1): b.beam("pont", "membrure", (k*(inn(z, 1)-.03), .95, z), (k*(inn(z, top(z))-.03), top(z), z), .11, .09, cream, up=(0, 0, 1))
    # la tete : l'epee, la machoire, les yeux et les ouies
    steel, back, white, black = plain((150, 164, 178), .07, (.16, .2, .1), 9), plain((36, 70, 118), .07), plain((250, 250, 246), .03), plain((16, 18, 26), .02)
    b.pole("bordes", "epee", (0, 2.12, -5.7), (0, 2.62, -9.35), .34, steel, .07, 6); b.beam("bordes", "epee_dos", (0, 2.3, -5.6), (0, 2.6, -7.9), .16, .12, back); b.beam("bordes", "front", (0, 1.92, -5.55), (0, 2.12, -6.35), .5, .46, back); b.beam("bordes", "machoire", (0, 1.38, -5.7), (0, 1.72, -6.75), .22, .16, plain((196, 206, 214), .05))
    start = len(b.cubes); z = -4.75; q0, q1, q2 = side(z-.4, .66), side(z+.4, .66), side(z, .9); ez = unit(q1-q0); n = unit(np.cross(V(0, 1, 0), ez)); n = n if n[0] > 0 else -n; ey = np.cross(ez, n); E = np.stack([n, ey, ez], 1); c = side(z, .72)
    for r0, d, m in ((.36, .05, white), (.3, .08, plain((232, 176, 62), .06)), (.19, .11, black)): b.disc("bordes", "oeil", c, r0, d, m, 10, 0); [q.update(R=E@Rz(0)@q["R"], at=c+n*d*.3) for q in b.cubes[-5:]]
    b.put("bordes", "reflet", (.03, .1, .1), c+n*.1+ey*.08-ez*.07, E, white)
    for k in range(3):
        for t in (.42, .56, .7): z = -3.75+.24*k+(t-.42)*.5; p = side(z, t); b.beam("bordes", "ouie", p+V(.02, 0, 0), side(z+.09, t+.14)+V(.02, 0, 0), .05, .07, plain((18, 38, 72), .04), up=(0, 0, 1), more=.02)
    for k in range(4): b.beam("nageoires", "nageoire", V(1.5, 1.05-.05*k, -2.75+.26*k), V(2.35-.16*k, .62-.02*k, -1.75+.3*k), .3, .07, back if k < 3 else plain((52, 102, 156), .06), more=.05)
    b.both(start)
    # la queue en croissant, a l'arriere ; le safran dessous
    for k, (p, q, w) in enumerate((((0, 1.75, 5.85), (0, 2.6, 6.45), 1.0), ((0, 2.5, 6.4), (0, 3.4, 7.05), .74), ((0, 3.3, 7.0), (0, 4.15, 7.75), .46), ((0, 4.05, 7.68), (0, 4.6, 8.3), .22), ((0, 1.5, 5.85), (0, .75, 6.45), .9), ((0, .85, 6.4), (0, .15, 7.0), .62), ((0, .22, 6.95), (0, -.3, 7.5), .3))):
        b.beam("bordes", "queue", p, q, .13-.012*(k % 4), w, back if k not in (3, 6) else plain((52, 102, 156), .06), more=.06)
        b.beam("bordes", "queue_bord", V(*p)+V(0, .1, w*.42), V(*q)+V(0, .1, w*.28), .15-.012*(k % 4), .07, plain((150, 190, 222), .05), more=.04)
    # le mat penche un peu vers l'arriere, la nageoire-voile, le foc
    M0, M1 = V(0, .9, -1.55), V(0, 10.9, -.75); on = lambda y: M0+(M1-M0)*(y-.9)/10; b.bone("mat", "coque", tuple(M0)); b.pole("mat", "mat", M0, M1, .28, MAST, .15, 5); b.box("mat", "pomme", -.1, 10.9, -.85, .1, 11.04, -.65, GOLD); b.box("mat", "emplanture", -.26, 1.74, -1.75, .26, 1.86, -1.22, OAK)
    for y in (3.1, 6.4, 9): b.hoop("mat", "cercle", on(y), (0, 1, .08), .27, .11, GOLD)
    b.bone("bome", "mat", tuple(on(3.12))); b.pole("bome", "bome", on(3.12)+V(0, 0, .1), (0, 3.22, 4.5), .16, MAST, .11, 2)
    yy, xx = np.mgrid[0:420, 0:300]; mix = np.clip(xx/300*1.0+(yy/420-.5)*.3, 0, 1)[..., None]; pic = (np.array((26, 60, 128))*(1-mix)+np.array((88, 170, 204))*mix)*weave(300, 420, b.rng)[..., None]
    for k in range(9): y = 20+k*46-(xx*.42).astype(int); pic[(np.abs(yy-y) < 3)] *= .72; pic[(yy-y == 3)] *= 1.15  # les rayons de la nageoire
    for k in range(70):
        x, y, q = b.rng.integers(12, 250), b.rng.integers(10, 400), b.rng.integers(4, 10); q -= q % 2; pic[y//4*4:y//4*4+q, x//4*4:x//4*4+q] *= .55
    pic = np.clip(pic, 0, 255); pic[-12:] = (240, 222, 192); pic[:, :10] = (240, 222, 192); H, C = on(10.6)+V(0, 0, .14), V(0, 3.42, 4.35); T = on(3.3)+V(0, 0, .14)
    b.bone("voile_grande", "bome", tuple(on(3.2)))
    def fin(u, v): v = .03+.97*v; e = H+(C-H)*v+V(0, 0, .95*sin(pi*v**.8)+.16*abs(sin(5.5*pi*v))); return (H+(T-H)*v)*(1-u)+e*u+V(.45*sin(pi*u*.9)*sin(pi*v), 0, 0)
    b.sail("voile_grande", "grand_voile", fin, 6, 18, pic); foc = np.zeros((320, 200, 3)); foc[:] = tint((240, 222, 192), weave(200, 320, b.rng, 40)); foc[232:262] = tint((40, 84, 140), weave(200, 320, b.rng, 40))[232:262]; 
    j0, j1, j2 = on(9.2)-V(0, 0, .16), V(0, 2.62, -7.3), V(.25, 3.0, -1.95); b.bone("voile_foc", "coque", (0, 2.7, -7)); b.sail("voile_foc", "foc", lambda u, v: j0*(1-v)+(j1*(1-u)+j2*u)*v+V(.36*sin(pi*u)*sin(pi*v), 0, 0), 5, 14, foc)
    for p, q in ((on(10.7), (0, 2.6, -9.0)), (on(10.6), (1.72, 1.85, .1)), (on(10.6), (-1.72, 1.85, .1)), (on(10.8), (0, 2.1, 5.75)), ((0, 3.18, 4.4), (0, 2.05, 5.2))): b.beam("mat", "cordage", p, q, .04, .04, ROPE)
    b.flag("mat", "pavillon", (0, 11.75, -.68), skull(20, NAVY, (240, 226, 200)), 1.5, .85); b.pole("mat", "hampe", (0, 10.95, -.72), (0, 11.85, -.7), .06, MAST)
    # la barre, la couchette, les coffres, les harpons
    b.wheel(0, 2.02, 3.3, .54, MAST, GOLD, .95); b.helm = dict(centre=[0, 2.02, 3.3], pilote=[0, .95, 4.0]); b.bed(-1.02, .95, 1.35, wood(NAVY, .5, .05), cloth((240, 228, 206)), cloth((60, 116, 170)), wide=.8, wake=[-.2, .95, 1.4]); wide = wood((52, 84, 128), .6, .05)
    b.chest(0, .95, 5.15, 0, wide, STEEL, GOLD); b.chest(1.02, .95, .35, 90, wide, STEEL, GOLD)
    lean = lambda z, y: inn(z, y)-.09
    for y in (1.3, 1.52): b.beam("pont", "harpon", (lean(1.1, y), y, 1.1), (lean(3.9, y), y+.02, 3.9), .05, .05, MAST); b.beam("pont", "harpon_fer", (lean(3.88, y), y+.02, 3.85), (lean(4.35, y), y+.02, 4.35), .035, .09, STEEL)
    for z in (1.6, 3.2): x = (lean(1.1, 1.3)*(3.9-z)+lean(3.9, 1.3)*(z-1.1))/2.8; b.box("pont", "ratelier", x-.09, 1.2, z-.04, x+.06, 1.62, z+.04, OAK)
    b.ring("bordes", "bouee", side(1.6, .78)+V(.06, 0, 0), .3, .13, [plain((196, 52, 44), .05)]*2+[plain((244, 236, 220), .04)], "x", 12); b.box("pont", "panneau", -.42, 1.74, -3.35, .42, 1.84, -2.5, OAK); b.box("pont", "panneau_dessus", -.36, 1.84, -3.29, .36, 1.88, -2.56, DECK[1])
    for r0, y in ((.26, 1.79), (.21, 1.86)): b.ring("pont", "glene", (.5, y, -4.2), r0, .08, [ROPE], "y", 10)
    b.lantern("pont", "lanterne", 0, 2.1, 5.88, GOLD, LIGHT, .9); b.lantern("pont", "lanterne", -.5, 1.74, -4.35, GOLD, LIGHT, .85); b.box("mat", "potence", 0, 4.0, on(4)[2]-.03, .32, 4.06, on(4)[2]+.03, IRON); b.lantern("mat", "fanal", .3, 3.52, on(4)[2], GOLD, LIGHT, .9)
    b.wall(-1.6, 0, -4.9, 1.6, .6, 5.8); b.sides(lambda z: inn(z, 1), lambda z: at(z, 1.5)+.06, .3, 1.92, -1.05, 5.9, .4); b.wall(-1.3, .3, 5.78, 1.3, 2.1, 6.0); z = -1.05
    while z < 5.8: w = min(inn(z, .97), inn(min(5.8, z+.4), .97)); b.wall(-w-.08, .5, z, w+.08, .95, min(5.82, z+.4)); z += .4
    z = -5.95
    while z < -1.0: e = min(-1.0, z+.35); w = max(inn(z, 1.74), inn(e, 1.74)); b.wall(-w-.1, .5, z, w+.1, 1.74, e); b.sides(lambda q: inn(q, 1.8), lambda q: at(q, 2)+.06, 1.2, top(z)+.1, z, e); z = e
    b.wall(-.17, 1.7, -6.6, .17, 2.4, -5.9); b.wall(-.15, .9, -1.65, .15, 10.9, -.75) if False else [b.wall(-.15, y, on(y)[2]-.15, .15, y+1, on(y+1)[2]+.15) for y in np.arange(.9, 10.8, 1)]
    b.ladder(-(at(.55, 1.2)+.08), .55, -1, 1.92, .1, OAK); b.gang = [dict(entree=[-1.0, .95, -.2])]
    b.anim("sails_furl", 2.2, False, {k: {"scale": [(0, (1, 1, 1)), (1.6, (1, .14, 1)), (2.2, (1, .06, 1))]} for k in ("voile_grande", "voile_foc")}); b.anim("sails_unfurl", 2.0, False, {k: {"scale": [(0, (1, .06, 1)), (1.2, (1, .8, 1)), (1.6, (1, 1.04, 1)), (2.0, (1, 1, 1))]} for k in ("voile_grande", "voile_foc")})
    for kind, length, a in (("float", 8, 2.5), ("sail", 6, 2)): b.waves(kind, "bome", "rotation", length, 1 if kind == "float" else 2, lambda t, a=a: [0, (0 if kind == "float" else 8)+a*sin(2*pi*t), 0])
    b.anim("charge", 1.8, False, {"coque": {"rotation": [(0, (0, 0, 0)), (.2, (3.2, 0, 0)), (.55, (4.2, 0, 0)), (1.3, (1.5, 0, 0)), (1.8, (0, 0, 0))], "position": [(0, (0, 0, 0)), (.3, (0, .3, 0)), (1.3, (0, .16, 0)), (1.8, (0, 0, 0))]}, "voile_grande": {"scale": [(0, (1, 1, 1)), (.3, (1.8, 1, 1)), (1.3, (1.5, 1, 1)), (1.8, (1, 1, 1))]}})
    rock(b, 1.4, .6, 1.2); return b, dict(dimensions=dict(longueur=17.4, largeur=4.9, hauteur=11.9))

# ------------------------------------------------------------------ le Radeau du Naufrage : des troncs, des tonneaux, une voile rapiecee, une noix de coco pour capitaine
def frond(b, bone, at, way, long, wide, droop=1.1, n=4, tone=(98, 150, 58), name="palme", up=32.):
    """Une palme : elle monte un peu, puis retombe ; ses folioles sont decoupees dans l'image."""
    H, W = int(long*64), int(wide*64); pic = np.zeros((H, W, 4)); y, x = np.mgrid[0:H, 0:W]; u = np.abs(x-W/2+.5); t = y/H; half = W/2*np.clip(np.minimum(t*5+.3, (1-t)*2.6+.06), 0, 1)
    leaf = (u < half) & (((y+u*.8) % 8 < 5.6) | (u < 1.5)); k = (.74+.34*(((y+u*.8) % 8)/8))*(1-.2*u/(W/2))*(1+.1*np.sin(t*9)); pic[..., :3] = np.clip(np.array(tone, float)*k[..., None], 0, 255); pic[u < 1.5, :3] = np.array(tone)*1.28; pic[..., 3] = np.where(leaf, 255, 0); pic = np.clip(pic, 0, 255)
    p = V(*at); d = unit(V(way[0], 0, way[1])); a = up
    for i in range(n):
        q = p+(d*cos(math.radians(a))+V(0, 1, 0)*sin(math.radians(a)))*long/n; c = b.beam(bone, name, p, q, wide, .03, plain(tone, .1), more=.01, skip=("east", "west", "north", "south")); v0, v1 = i/n, (i+1)/n; c["paint"] = {f: image(pic, 0, v0, 1, v1) if f == "up" else image(pic, 0, v0, 1, v1) for f in ("up", "down")}; p = q; a -= droop*(38+14*i)
def radeau():
    b = Boat("radeau", .45, .76); rng = np.random.default_rng(12); bark = [wood(c, 1.7, .35, line=.3) for c in ((122, 86, 56), (108, 74, 48), (134, 96, 64))]; old = [wood(c, 1.3, .3, True, .12) for c in ((160, 124, 86), (142, 106, 72), (176, 138, 96), (128, 98, 72))]; blue, red = wood((92, 132, 142), 1.1, .2, True, .3), wood((164, 76, 58), 1.1, .2, True, .3)
    for k in range(7): x = (k-3)*.64; z0, z1 = -3.45-rng.random()*.4, 3.4+rng.random()*.4; b.pole("bordes", "tronc", (x, .37, z0), (x, .37+.03*(k % 2), z1), .63, bark[k % 3]); [b.hoop("bordes", "amarre", (x, .37, z), (0, 0, 1), .655, .13, ROPE) for z in (-3.12, 3.12)]
    for z in (-3.12, 3.12): b.pole("bordes", "traverse", (-2.3, .74, z), (2.3, .74+.03, z+.05), .15, bark[1])
    z = -2.92; k = 0
    while z < 2.8:
        w = .36+.12*rng.random(); m = blue if k == 3 else red if k == 10 else old[int(rng.integers(4))]; x0, x1 = -2.06-rng.random()*.2, 2.06+rng.random()*.2; b.box("pont", "planche", x0, .64+.002*(k % 3), z, x1, .76-.003*(k % 3), min(2.96, z+w), m, rot=(0, (rng.random()-.5)*1.2, 0)); z += w+.035; k += 1
    brown, iron = wood((140, 88, 50), 1, .1), metal((86, 74, 70))
    for x in (-2.52, 2.52):
        for z in (-2.2, 2.05): b.barrel("bordes", "tonneau", (x, .45, z), .84, 1.3, brown, iron, (0, 0, 1)); [b.beam("bordes", "lien", (x*.8, .8, z+e*.3), (x*1.03, .9, z+e*.3), .09, .05, ROPE, more=.05) for e in (-1, 1)]; b.wall(x-.4, .08, z-.62, x+.4, .85, z+.62)
    # le mat et sa voile carree, rapiecee : elle appelle a l'aide
    b.bone("mat", "coque", (0, .76, -.5)); b.pole("mat", "mat", (0, .3, -.5), (.05, 3.3, -.54), .25, bark[2], .21, 2); b.pole("mat", "mat_haut", (.05, 3.1, -.5), (-.02, 6.1, -.44), .19, bark[0], .13, 2); [b.hoop("mat", "ligature", (.04, y, -.52), (0, 1, 0), .27, .12, ROPE) for y in (3.05, 3.4)]; b.box("mat", "emplanture", -.3, .76, -.8, .3, .92, -.2, old[1])
    b.pole("mat", "vergue", (-2.05, 5.16, -.66), (2.05, 5.32, -.62), .15, bark[1]); b.hoop("mat", "ligature", (0, 5.25, -.56), (0, .2, 1), .24, .14, ROPE)
    W, H = 320, 240; pic = np.zeros((H, W, 4)); pic[..., :3] = tint((228, 206, 164), weave(W, H, b.rng, 64)); pic[..., 3] = 255; yy, xx = np.mgrid[0:H, 0:W]
    for x, y, w, h, c, k in ((18, 24, 62, 50, (150, 72, 60), 0), (232, 18, 66, 58, (92, 130, 140), 1), (212, 170, 52, 46, (196, 152, 74), 2), (40, 168, 74, 40, (108, 132, 82), 1), (142, 6, 34, 30, (120, 96, 120), 0)):
        q = tint(c, weave(w, h, b.rng)); q = q*(np.where((xx[:h, :w]//8+yy[:h, :w]//8) % 2, 1, .82) if k == 1 else np.where(xx[:h, :w] % 14 < 5, .78, 1) if k == 2 else np.ones((h, w)))[..., None]; pic[y:y+h, x:x+w, :3] = np.clip(q, 0, 255)
        for i in range(0, w, 9): pic[y-3:y+4, x+i:x+i+2, :3] = (92, 66, 44); pic[y+h-4:y+h+3, x+i:x+i+2, :3] = (92, 66, 44)
        for i in range(0, h, 9): pic[y+i:y+i+2, max(0, x-3):x+4, :3] = (92, 66, 44); pic[y+i:y+i+2, x+w-4:x+w+3, :3] = (92, 66, 44)
    S, O = [".####", "##..#", "##...", ".###.", "...##", "#..##", "####."], [".###.", "##.##", "##.##", "##.##", "##.##", "##.##", ".###."]; paint = {"#": (176, 44, 36)}
    for rows, x in ((S, 78), (O, 138), (S, 198)): stamp(pic, rows, paint, x, 92, 9)
    for x in range(0, W, 8): h = int(rng.integers(0, 4))*6; pic[H-h:, x:x+8, 3] = 0 if h else 255
    for x, y, q in ((120, 190, 10), (262, 128, 8), (30, 112, 8)): pic[y:y+q, x:x+q+4, 3] = 0
    b.bone("voile", "mat", (0, 5.24, -.72)); b.sail("voile", "voile", lambda u, v: V(-1.85+3.7*u, 5.17+.16*u-(2.42-.12*sin(pi*u))*v, -.76-.5*sin(pi*u)*sin(pi*(v*.86+.06))), 7, 5, pic, read=True)
    for e in (-1, 1): b.beam("mat", "cordage", (e*1.98, 5.2, -.62), (e*2.12, .9, 1.35), .045, .045, ROPE); b.beam("mat", "cordage", (0, 5.95, -.45), (e*2.1, .85, -2.75 if e > 0 else 2.7), .045, .045, ROPE)
    b.beam("mat", "cordage", (0, 6.0, -.45), (0, 1.5, -3.35), .045, .045, ROPE); b.flag("mat", "pavillon", (-.02, 6.55, -.42), skull(20, (70, 62, 58)), 1.1, .66, 3); b.pole("mat", "hampe", (-.02, 6.0, -.44), (-.02, 6.65, -.44), .06, bark[1])
    # la noix de coco, a la proue : le capitaine
    hair, scarf = straw((116, 78, 46), (3, 9)), cloth((188, 48, 42)); b.pole("bordes", "poteau", (0, .5, -3.4), (0, 1.75, -3.46), .2, bark[0]); b.hoop("bordes", "amarre", (0, .82, -3.41), (0, 1, 0), .24, .2, ROPE); T = b.bone("tete", "coque", (0, 1.7, -3.46)); c = V(0, 2.12, -3.5)
    face = ["..............", ".www......www.", ".wkww....wkww.", ".wkkw....wkkw.", ".wwww....wwww.", "..............", "......nn......", "..............", ".m..........m.", ".mw........wm.", "..mwwwwwwwwm..", "...mmwwwwmm...", ".....mmmm.....", ".............."]; pic = np.zeros((42, 42, 3)); pic[:] = hair("north", 42, 42, b.rng, (1, 1, 1)); [pic.__setitem__((slice(j*3, j*3+3), slice(i*3, i*3+3)), {"w": (246, 238, 220), "k": (30, 24, 24), "n": (70, 42, 26), "m": (58, 32, 24)}[q]) for j, row in enumerate(face) for i, q in enumerate(row) if q != "."]
    b.ball(T, "coco", c, .47, hair, (1, 1.04, 1))["paint"] = {"north": image(pic, 0, 0, 1, 1)}; b.disc(T, "bandeau", (0, 2.33, -3.5), .425, .13, scarf, 8); b.beam(T, "bandeau_noeud", (.18, 2.4, -3.08), (.42, 2.12, -2.78), .16, .05, scarf); b.beam(T, "bandeau_noeud", (.16, 2.4, -3.08), (.1, 2.02, -2.74), .16, .05, scarf)
    for k in range(6): a = k*pi/3+.4; frond(b, T, (.06*cos(a), 2.5, -3.5+.06*sin(a)), (cos(a), sin(a)), .62, .22, 1.15, 3, (112, 156, 62), "cheveux")
    b.beam("bordes", "bras", (-.62, 1.32, -3.42), (.72, 1.66, -3.44), .08, .08, bark[1]); b.hoop("bordes", "amarre", (0, 1.48, -3.43), (0, 1, 0), .24, .16, ROPE); [b.beam("bordes", "doigt", (.7, 1.65, -3.44), (.7+x, 1.65+y, -3.46), .045, .045, bark[1]) for x, y in ((.2, .18), (.24, .02), (.08, .24))]; b.lantern("bordes", "lanterne", -.56, .86, -3.42, IRON, LIGHT, .9)
    shell = plain((244, 224, 196), .06); [b.box("bordes", "collier", x-.05, 1.62-.1*(1-abs(x)*3.4)-.05, -3.61+abs(x)*.2, x+.05, 1.72-.1*(1-abs(x)*3.4)-.05, -3.55+abs(x)*.2, shell) for x in (-.18, -.06, .06, .18)]
    # le feu de camp : des pierres, des braises, une broche ; il fume quand il cuit quelque chose
    X, Z = 1.12, -1.75; stone = [plain(c, .12, (.14, .2, .14), 5) for c in ((128, 126, 124), (108, 106, 108), (146, 142, 136))]; b.disc("pont", "sable", (X, .755, Z), .5, .045, plain((206, 182, 132), .1), 10)
    for k in range(9): a = k*2*pi/9; b.put("pont", "pierre", (.24, .17+.04*(k % 3), .19), (X+.47*cos(a), .86, Z+.47*sin(a)), Ry(-math.degrees(a)+90), stone[k % 3])
    for k in range(3): a = k*pi/3+.3; b.beam("pont", "buche", (X-.3*cos(a), .85+.03*k, Z-.3*sin(a)), (X+.3*cos(a), .9+.03*k, Z+.3*sin(a)), .1, .1, wood((70, 48, 36), 1.4))
    ember = plain((255, 120, 40), .2, (0, 0, 0), 3); ember.glow = True; b.disc("pont", "braises", (X, .8, Z), .25, .05, ember, 8); fire = flames(b.rng)
    for k, (h, w, x, z, a) in enumerate(((.62, .4, 0, 0, 20), (.46, .32, .12, .08, 80), (.42, .3, -.1, .06, 140))):
        F = b.bone(f"flamme_{k+1}", "pont", (X+x, .86, Z+z))
        for q in (0, 90): c = b.put(F, "flamme", (w, h, .012), (X+x, .86+h/2, Z+z), Ry(a+q), ember, ("up", "down", "east", "west")); c["paint"] = {f: fire for f in ("north", "south")}
        for kind, length, turns in (("float", 8, 9), ("sail", 6, 8)): b.waves(kind, F, "scale", length, turns, lambda t, k=k: [1+.1*sin(2*pi*t+k*2), 1+.24*sin(2*pi*t*1+k*1.7), 1+.1*sin(2*pi*t+k)])
    for e in (-1, 1): b.beam("pont", "fourche", (X+e*.62, .76, Z), (X+e*.58, 1.42, Z), .07, .07, bark[1]); b.beam("pont", "fourche", (X+e*.58, 1.38, Z), (X+e*.58, 1.52, Z+.1), .05, .05, bark[1]); b.beam("pont", "fourche", (X+e*.58, 1.38, Z), (X+e*.58, 1.52, Z-.1), .05, .05, bark[1])
    b.beam("pont", "broche", (X-.75, 1.45, Z), (X+.75, 1.45, Z), .04, .04, IRON); roast = plain((186, 116, 62), .14)
    for x in (-.22, .16): b.put("pont", "poisson_grille", (.3, .17, .1), (X+x, 1.45, Z), None, roast); b.put("pont", "poisson_queue", (.09, .2, .05), (X+x+.18, 1.45, Z), None, roast)
    puffs(b, "fumee", "smoke", (X, 1.6, Z), 4, 4., 2.3, (.5, .1), plain((150, 146, 144), .06, (.05, .1, .05)), .34); b.gears.append(dict(nom="four", zone_clic=[X-.62, .76, Z-.55, X+.62, 1.6, Z+.55])); b.wall(X-.5, .76, Z-.5, X+.5, 1.0, Z+.5)
    # l'abri de palmes et la couchette
    b.bed(-1.42, .76, 1.2, wood((150, 116, 78), 1.2), cloth((226, 210, 176)), cloth((92, 130, 140)), wake=[-.4, .76, .7]); quilt = [cloth((164, 76, 58)), cloth((196, 152, 74)), cloth((108, 132, 82))]; [b.box("pont", "piece", x-.14, 1.195, z-.15, x+.14, 1.212, z+.15, quilt[i]) for i, (x, z) in enumerate(((-1.6, .5), (-1.2, .85), (-1.55, 1.25)))]
    for x, z, h in ((-2.05, .1, 2.2), (-2.05, 2.35, 2.2), (-.72, .1, 2.95), (-.72, 2.35, 2.95)): b.pole("pont", "poteau_abri", (x, .7, z), (x, h, z), .12, bark[1]); b.wall(x-.06, .76, z-.06, x+.06, h, z+.06)
    for x, y in ((-2.05, 2.16), (-.72, 2.9), (-1.4, 2.54)): b.pole("pont", "faitage", (x, y, -.12), (x, y+.02, 2.6), .1, bark[0])
    for k in range(11): z = -.1+.265*k; frond(b, "pont", (-.42-.08*(k % 2), 3.06+.05*(k % 2), z), (-1, .03*(k-5)), 2.15, .62, .12, 4, ((132, 150, 70), (112, 142, 62), (152, 150, 84), (120, 132, 60))[k % 4], "toit", -22.)
    b.chest(1.5, .76, 1.05, 90, wood((132, 82, 46), 1.3), IRON, GOLD)
    # le palmier dans son tonneau, la ligne ou sechent les poissons, le crabe
    P = (-1.45, .76, -2.35); b.drum("pont", "bac", P, .36, .42, brown, 10, .08); b.disc("pont", "terre", (P[0], 1.08, P[2]), .32, .05, plain((92, 66, 46), .16), 10); [b.ring("pont", "cercle", (P[0], y, P[2]), .385, .05, [iron], "y", 10) for y in (.86, 1.1)]; b.wall(P[0]-.34, .76, P[2]-.34, P[0]+.34, 1.18, P[2]+.34); ps = [V(P[0], 1.05, P[2]), V(P[0]-.06, 1.7, P[2]+.02), V(P[0]-.2, 2.3, P[2]+.1), V(P[0]-.42, 2.85, P[2]+.22)]
    for u, v, w in zip(ps[:-1], ps[1:], (.21, .18, .15)): b.pole("pont", "stipe", u, v, w, wood((164, 126, 82), 1.2, 0)); b.hoop("pont", "anneau", u+(v-u)*.55, tuple(unit(v-u)), w*1.08, .06, wood((128, 94, 60)))
    for k in range(8): a = k*pi/4+.2; frond(b, "pont", ps[-1]+V(.05*cos(a), 0, .05*sin(a)), (cos(a), sin(a)), 1.35, .42, .95, 4, ((96, 152, 60), (84, 138, 52))[k % 2])
    for k in range(3): a = k*2.1; b.put("pont", "noix", (.2, .22, .2), ps[-1]+V(.15*cos(a), -.13, .15*sin(a)), Ry(k*30), hair)
    b.pole("pont", "piquet", (-2.12, .7, -.9), (-2.12, 2.55, -.9), .1, bark[1]); b.beam("pont", "fil", (-2.12, 2.5, -.9), (.03, 2.62, -.52), .035, .035, ROPE); dry = plain((170, 150, 124), .12)
    for k, t in enumerate((.24, .42)): x, y, z = -2.12+2.15*t, 2.44+.1*t, -.9+.38*t; b.put("pont", "poisson_sec", (.15, .34, .07), (x, y-.2, z), Ry(-10), dry); b.put("pont", "poisson_sec", (.19, .09, .04), (x, y-.4, z), Ry(-10), dry)
    stripes = lambda f, w, h, rng, dim: np.where((np.arange(h)//5 % 2 == 0)[:, None, None], (236, 226, 206), (62, 92, 120))*weave(w, h, rng)[..., None]; b.put("pont", "chemise", (.52, .6, .06), (-.62, 2.28, -.64), Ry(-10), stripes); [b.put("pont", "chemise", (.2, .26, .06), (-.62+e*.34, 2.44, -.64+e*.06), Ry(-10)@Rz(e*24), stripes) for e in (-1, 1)]
    crab(b, 1.75, .76, -2.72)
    # l'aviron de gouverne
    b.pole("pont", "chandelier", (.36, .6, 3.2), (.36, 1.3, 3.22), .16, bark[1]); [b.beam("pont", "fourche", (.36, 1.22, 3.22), (.36+e*.13, 1.55, 3.22), .07, .07, bark[1]) for e in (-1, 1)]; O = b.bone("timon", "pont", (.36, 1.38, 3.22)); b.pole(O, "aviron", (.36, 1.86, 2.0), (.36, .42, 5.6), .1, wood((176, 132, 84), 1)); b.beam(O, "pelle", (.36, .62, 5.1), (.36, .02, 6.6), .07, .42, wood((160, 114, 70), 1.2)); b.hoop(O, "poignee", (.36, 1.8, 2.15), (0, -.37, .93), .13, .34, ROPE)
    b.helm = dict(centre=[.36, 1.72, 2.0], pilote=[-.28, .76, 2.5]); b.gang = [dict(entree=[1.5, .76, -.3])]; b.ladder(2.24, -.15, 1, .8, -.25, bark[1], over=.12)
    # les cordes du bord, et ce qui arrete
    for e in (-1, 1):
        ps = [V(e*2.13, .76, z) for z in ((-2.8, -.85, .55, 2.75) if e > 0 else (-2.8, -.9, .1, 2.35, 2.75))]
        for q in ps: b.pole("pont", "piquet", q-V(0, .1, 0), q+V(0, .62, 0), .1, bark[1])
        for i, (u, v) in enumerate(zip(ps[:-1], ps[1:])):
            if e > 0 and i == 1: continue
            m = (u+v)/2+V(0, .4, 0); b.beam("pont", "filiere", u+V(0, .54, 0), m, .05, .05, ROPE, more=.01); b.beam("pont", "filiere", m, v+V(0, .54, 0), .05, .05, ROPE, more=.01); b.wall(u[0]-.05, .76, u[2], u[0]+.05, 1.3, v[2])
    b.wall(-2.22, .05, -3.5, 2.22, .76, 3.5); b.wall(-.14, .76, -.64, .14, 6, -.36); b.wall(-.4, .76, -3.95, .4, 2.6, -3.3); b.wall(.24, .76, 3.1, .48, 1.5, 3.34)
    for kind, length in (("float", 8), ("sail", 6)): b.waves(kind, T, "rotation", length, 2 if kind == "sail" else 1, lambda t: [4*sin(2*pi*t), 6*sin(2*pi*t+1), 3*sin(2*pi*t+2)]); b.waves(kind, O, "rotation", length, 2, lambda t: [0, 2*sin(2*pi*t), 0])
    b.anim("sails_furl", 1.8, False, {"voile": {"scale": [(0, (1, 1, 1)), (1.4, (1, .16, .6)), (1.8, (1, .08, .5))]}}); b.anim("sails_unfurl", 1.6, False, {"voile": {"scale": [(0, (1, .08, .5)), (1.0, (1, .85, .9)), (1.3, (1, 1.05, 1.1)), (1.6, (1, 1, 1))]}}); b.waves("sail", "voile", "scale", 6, 2, lambda t: [1, 1, 1+.18*sin(2*pi*t)])
    rock(b, 2, .9, .6); return b, dict(dimensions=dict(longueur=10.2, largeur=5.9, hauteur=6.6))
def flames(rng):
    """Une flamme en gros pixels : jaune au coeur, rouge au bord, decoupee."""
    def paint(f, w, h, rng, dim):
        px = 2; H, W = h//px+1, w//px+1; y, x = np.mgrid[0:H, 0:W]; t = 1-(y+.5)/H; u = np.abs((x+.5)/W-.5)*2; edge = (1-t**1.5)*(.72+.34*np.sin(t*9+x*2.1)); k = u/np.maximum(edge, .02); out = np.zeros((H, W, 4)); out[k < 1] = (226, 74, 26, 255); out[k < .72] = (250, 140, 38, 255); out[(k < .42) & (t < .72)] = (255, 220, 110, 255); return np.repeat(np.repeat(out, px, 0), px, 1)[:h, :w]
    paint.glow = True; return paint
def puffs(b, name, kind, at, n, length, rise, drift, mat, size, bone="pont", grow=1.6):
    """Des bouffees qui montent l'une apres l'autre, grossissent et disparaissent ("kind" : l'animation en boucle ou elles vivent)."""
    for k in range(n):
        B = b.bone(f"{name}_{k+1}", bone, at)
        for x, y, z in ((1, .7, .7), (.7, 1, .7), (.7, .7, 1)): b.put(B, name, (x*size, y*size, z*size), at, Ry(k*23), mat)
        ph = lambda t, k=k: (t+k/n) % 1.
        b.waves(kind, B, "position", length, 1, lambda t, k=k: [drift[1]*sin(ph(t)*5+k), rise*ph(t), drift[0]*rise*ph(t)**1.5], 33); b.waves(kind, B, "scale", length, 1, lambda t: [max(.01, min(1, ph(t)*6)*min(1, (1-ph(t))*3.2)*(.5+(grow-.5)*ph(t)))]*3, 33)
def crab(b, x, y, z):
    red, pale, black = plain((206, 70, 48), .1), plain((240, 170, 130), .06), plain((24, 20, 24), 0); B = b.bone("petit_crabe", "pont", (x, y, z)); b.box(B, "crabe", x-.17, y+.07, z-.12, x+.17, y+.22, z+.12, red); b.box(B, "crabe_ventre", x-.14, y+.05, z-.125, x+.14, y+.11, z+.1, pale)
    for e in (-1, 1):
        b.box(B, "oeil", x+e*.07-.02, y+.2, z-.1, x+e*.07+.02, y+.31, z-.06, red); b.box(B, "oeil_noir", x+e*.07-.025, y+.29, z-.112, x+e*.07+.025, y+.34, z-.05, black); b.beam(B, "pince", (x+e*.17, y+.14, z-.08), (x+e*.27, y+.16, z-.2), .06, .06, red); b.put(B, "pince", (.11, .1, .13), (x+e*.27, y+.2, z-.24), Ry(e*20), red)
        for k in range(3): b.beam(B, "patte", (x+e*.15, y+.12, z-.03+.06*k), (x+e*.28, y, z-.05+.1*k), .035, .035, red)
    for kind, length in (("float", 8), ("sail", 6)): b.waves(kind, B, "position", length, 2, lambda t: [.1*sin(pi*t), .02*abs(sin(6*pi*t)), 0]); b.waves(kind, B, "rotation", length, 2, lambda t: [0, 12*sin(pi*t+1), 0])

# ------------------------------------------------------------------ la Cocotte : une marmite a vapeur qui se prend pour une poule ; son couvercle sert de toit a la barre
def cocotte():
    b = Boat("cocotte", .6, .95); b.bone("ailes", "coque", (0, 1, 0)); b.fixed.add("ailes"); FIRE_, CREAM, COPPER = (206, 62, 34), (244, 226, 196), metal((204, 116, 68)); L = 4.35
    def enamel(c, dots=None, cell=20): 
        """De l'email : lisse, brillant en haut ; des pois si on veut."""
        def paint(f, w, h, rng, dim):
            y, x = np.mgrid[0:h, 0:w]; k = 1.02+.05*(smooth(rng, w, h, 22, 12)-.5)+.03*(rng.random((h, w))-.5)+.08*np.exp(-((y-h*.22)/max(2, h*.1))**2); out = tint(c, edges(k, .08, .12, .03))
            if dots is not None: X, Y = (x-w/2+cell*50) % cell-cell/2+.5, (y-h/2+cell*50) % cell-cell/2+.5; out[(np.abs(X)+np.abs(Y) < 6.5) & (np.maximum(np.abs(X), np.abs(Y)) < 4.6)] = dots
            return out
        return paint
    red, dark, deep, orange, cream, iron = enamel(FIRE_, CREAM), enamel((150, 40, 28)), enamel((92, 28, 26)), enamel((224, 88, 40)), enamel(CREAM), metal((60, 56, 64))
    beam = lambda z: 2.12*max(.001, 1-abs(z/L)**2.8)**.55; top = lambda z: 1.72; keel = lambda z: .95*abs(z/L)**5; shape = lambda t: .34+.66*(1-(1-t)**2.5); side = lambda z, t: V(max(.03, beam(z)*shape(t)), keel(z)+(1.72-keel(z))*t, z); at = lambda z, y: max(.03, beam(z)*shape(min(1, max(0, (y-keel(z))/(1.72-keel(z)))))); inn = lambda z, y: at(z, y)-.12
    zs = [-L, -4.22, -3.9, -3.4, -2.75, -2.0, -1.2, -.4, .4, 1.2, 2.0, 2.75, 3.4, 3.9, 4.22, L]; b.hull(side, zs, [0, .17, .36, .56, .8, .93, 1], [deep, deep, dark, orange, red, cream]); b.rail(side, zs, 1, .3, .15, cream, lift=.05); b.rail(side, zs, .93, .09, .07, metal((214, 164, 70)), "filet", out=.03); b.box("bordes", "fond", -.6, .02, -3.2, .6, .1, 3.2, deep)
    b.deckplanks(lambda z: inn(z, .97), .95, -3.8, 3.8, .34, DECK, cuts=[[-.8, 1.9], [-1.8, .8], [0, 2.6], [-2.4, 1.3]]); gutter(b, inn, .95, -3.7, 3.7, OAK, .4)
    # la poule : le jabot, le cou, la tete ; un fichu a carreaux
    white, warm = plumage((250, 240, 222), (214, 190, 160)), plumage((240, 220, 190), (200, 164, 124)); crimson, beak, black = plain((206, 38, 44), .08), plain((242, 172, 48), .07), plain((22, 18, 24), 0)
    b.beam("bordes", "jabot", (0, 1.15, -3.6), (0, 2.25, -4.25), 1.72, 1.1, white, up=(0, 0, 1), more=.12); b.beam("bordes", "jabot", (0, 1.05, -3.75), (0, 1.95, -4.5), 1.4, .8, warm, up=(0, 0, 1), more=.1); b.beam("bordes", "jabot", (0, 1.3, -3.4), (0, 2.1, -3.95), 1.4, 1.1, white, up=(0, 0, 1), more=.1); b.beam("bordes", "cou", (0, 2.0, -4.12), (0, 3.15, -4.42), 1.2, 1.0, white, up=(0, 0, 1), more=.1); b.beam("bordes", "cou", (0, 1.9, -4.08), (0, 2.9, -4.36), 1.0, 1.2, white, up=(0, 0, 1), more=.1)
    T = b.bone("tete", "coque", (0, 3.0, -4.4)); b.box(T, "crane", -.46, 2.98, -4.92, .46, 3.84, -4.02, white); b.box(T, "crane", -.4, 3.8, -4.84, .4, 3.95, -4.1, white); b.box(T, "nuque", -.4, 2.95, -4.1, .4, 3.7, -3.88, white); b.box(T, "joue", -.52, 3.02, -4.8, .52, 3.4, -4.3, warm)
    for z0, z1, h in ((-4.86, -4.66, .24), (-4.7, -4.42, .42), (-4.46, -4.2, .34), (-4.24, -4.0, .2)): b.box(T, "crete", -.08, 3.86, z0, .08, 3.93+h, z1, crimson); b.box(T, "crete", -.065, 3.9, z0+.04, .065, 4.0+h, z1-.04, crimson)
    b.box(T, "bec", -.17, 3.3, -5.24, .17, 3.5, -4.88, beak); b.box(T, "bec", -.12, 3.34, -5.36, .12, 3.46, -5.2, beak); b.box(T, "bec_bas", -.12, 3.18, -5.12, .12, 3.3, -4.88, plain((220, 140, 40), .07)); start = len(b.cubes)
    b.box(T, "barbillon", .03, 2.86, -5.02, .2, 3.2, -4.88, crimson); b.box(T, "oeil", .44, 3.42, -4.72, .5, 3.7, -4.46, black); b.box(T, "reflet", .495, 3.58, -4.7, .51, 3.67, -4.61, plain((255, 255, 255), 0)); b.box(T, "sourcil", .44, 3.72, -4.76, .5, 3.78, -4.42, warm); b.box(T, "rose", .51, 3.2, -4.72, .53, 3.32, -4.52, plain((240, 150, 130), .05)); b.both(start)
    check = lambda f, w, h, rng, dim: np.where((((np.arange(w)//8)[None] % 2)+((np.arange(h)//8)[:, None] % 2))[..., None] == 1, (204, 74, 66), np.where((((np.arange(w)//8)[None] % 2) & ((np.arange(h)//8)[:, None] % 2))[..., None], (160, 36, 40), (246, 236, 222)))*weave(w, h, rng)[..., None]
    b.put("bordes", "fichu", (1.34, .3, 1.32), (0, 2.62, -4.25), Rx(14), check); b.put("bordes", "fichu", (1.1, .3, 1.44), (0, 2.62, -4.25), Rx(14), check); b.beam("bordes", "fichu_pointe", (0, 2.6, -3.56), (0, 1.85, -3.12), .8, .06, check, up=(0, 0, 1)); b.beam("bordes", "fichu_pointe", (0, 2.1, -3.27), (0, 1.55, -2.96), .4, .055, check, up=(0, 0, 1)); b.box("bordes", "fichu_noeud", -.14, 2.42, -5.08, .14, 2.66, -4.88, check); [b.beam("bordes", "fichu_noeud", (e*.08, 2.52, -4.98), (e*.4, 2.32, -5.02), .2, .06, check, up=(0, 0, 1)) for e in (-1, 1)]
    # la queue en eventail
    tip = plumage((206, 112, 52), (150, 70, 36)); mid = plumage((234, 176, 108), (196, 124, 66))
    for i in range(-3, 4):
        d = unit(V(.24*i, 1.05-.1*abs(i), .72+.05*abs(i))); p = V(.16*i, 1.6, 4.0+.02*abs(i)); long = 2.05-.2*abs(i); up = np.cross(d, V(1, 0, 0)); o = d*long
        b.beam("bordes", "queue", p, p+o*.45, .46, .11+.01*(i % 2), white, up=up, more=.04); b.beam("bordes", "queue", p+o*.42, p+o*.78, .56, .1+.01*(i % 2), mid, up=up, more=.03); b.beam("bordes", "queue", p+o*.74, p+o*.95, .48, .09+.01*(i % 2), tip, up=up, more=.02); b.beam("bordes", "queue", p+o*.93, p+o*1.04, .28, .08, tip, up=up)
    b.beam("bordes", "croupion", (0, 1.2, 3.75), (0, 2.0, 4.35), 1.3, .7, white, up=(0, 0, 1), more=.1)
    # les roues a aubes, et leurs tambours en forme d'ailes
    C, wood_ = V(2.42, .98, -.1), wood((158, 98, 54)); start = len(b.cubes); W = b.bone("roue_aube_t", "coque", tuple(C)); b.bone("roue_aube_b", "coque", (-C[0], C[1], C[2]))
    for x in (2.2, 2.64): b.ring(W, "cercle", (x, C[1], C[2]), .84, .08, [iron], "x", 12)
    for k in range(10): a = 2*pi*k/10; d = V(0, sin(a), cos(a)); b.beam(W, "pale", C+d*.66-V(.27, 0, 0), C+d*.66+V(.27, 0, 0), .36, .06, wood_, up=np.cross(V(1, 0, 0), d)); k % 2 or [b.beam(W, "rayon", (x, *C[1:]), V(x, *C[1:])+d*.84, .06, .06, iron, up=(1, 0, 0)) for x in (2.2, 2.64)]
    b.beam(W, "axe", (2.0, *C[1:]), (2.8, *C[1:]), .2, .2, COPPER); b.beam(W, "moyeu", (2.13, *C[1:]), (2.71, *C[1:]), .34, .34, iron); b.both(start, {W: "roue_aube_b"}); start = len(b.cubes); arc = lambda q, a: V(0, C[1]+q*sin(math.radians(a)), C[2]-q*cos(math.radians(a)))
    for i in range(9): b.beam("ailes", "tambour", arc(1.08, i*20)+V(2.42, 0, 0), arc(1.08, i*20+20)+V(2.42, 0, 0), .1, .74, white if i % 2 else warm, up=(1, 0, 0), more=.03)
    S = V(2.86, 1.62, -.98)
    for k, (a, long, m) in enumerate(((12, 2.35, tip), (-1, 2.3, mid), (-15, 2.1, tip), (-30, 1.8, mid), (-47, 1.45, tip))):
        d = V(0, sin(math.radians(a)), cos(math.radians(a))); p = S+V(.0-.02*k, 0, 0); b.beam("ailes", "remige", p+d*.3, p+d*long*.9, .06, .38, m, up=(0, 1, 0) , more=.02); b.beam("ailes", "remige", p+d*long*.88, p+d*long, .055, .24, m, up=(0, 1, 0), more=.02)
    for k, (a, long) in enumerate(((16, 1.55), (0, 1.5), (-19, 1.4), (-40, 1.2))): d = V(0, sin(math.radians(a)), cos(math.radians(a))); p = S+V(.07-.015*k, 0, 0); b.beam("ailes", "couverture", p, p+d*long, .06, .42, white if k % 2 else warm, up=(0, 1, 0), more=.03)
    b.disc("ailes", "epaule", S+V(.1, 0, 0), .42, .1, white, 10, 0); b.disc("ailes", "epaule", S+V(.15, 0, 0), .2, .08, COPPER, 8, 0); b.both(start)
    # le fourneau, la marmite, la cheminee
    X, Z = 0, -1.85; brick = wood((58, 54, 62), .3, 0); [b.box("pont", "pied", X+e*.42-.07, .95, Z+f*.36-.07, X+e*.42+.07, 1.08, Z+f*.36+.07, iron) for e in (-1, 1) for f in (-1, 1)]; b.box("pont", "fourneau", X-.55, 1.06, Z-.48, X+.55, 1.72, Z+.48, iron); b.box("pont", "plaque", X-.62, 1.72, Z-.54, X+.62, 1.8, Z+.54, metal((84, 80, 90))); b.box("pont", "porte", X-.3, 1.16, Z+.48, X+.3, 1.58, Z+.52, metal((84, 80, 90)))
    ember = plain((255, 132, 44), .25, (0, 0, 0), 4); ember.glow = True; [b.box("pont", "braise", X-.22, 1.24+.1*k, Z+.505, X+.22, 1.29+.1*k, Z+.53, ember) for k in range(3)]; b.box("pont", "loquet", X+.18, 1.36, Z+.52, X+.28, 1.42, Z+.58, COPPER)
    b.drum("pont", "marmite", (X, 1.8, Z+.08), .4, .46, COPPER, 12, .07, .44); b.ring("pont", "marmite_bord", (X, 2.27, Z+.08), .43, .07, [COPPER], "y", 12); b.disc("pont", "soupe", (X, 2.12, Z+.08), .39, .05, plain((226, 146, 62), .14, (0, 0, 0), 5), 12); [b.put("pont", "legume", (.13, .06, .13), (X+x, 2.19, Z+.08+z), Ry(a), m) for x, z, a, m in ((-.15, .1, 20, plain((232, 104, 40), .08)), (.13, .14, 50, plain((120, 168, 70), .08)), (.05, -.16, 10, plain((232, 104, 40), .08)), (-.17, -.12, 70, plain((250, 226, 170), .06)))]
    [b.ring("pont", "anse", (X+e*.47, 2.1, Z+.08), .11, .05, [COPPER], "z", 8, -90 if e > 0 else 90, 90 if e > 0 else 270) for e in (-1, 1)]; b.beam("pont", "louche", (X+.1, 2.14, Z), (X+.36, 2.82, Z-.2), .05, .05, wood_)
    F = (X, Z-.36); b.pole("pont", "cheminee", (F[0], 1.76, F[1]), (F[0], 4.75, F[1]), .34, iron); [b.hoop("pont", "bague", (F[0], y, F[1]), (0, 1, 0), .36, .12, COPPER) for y in (2.3, 3.4, 4.5)]; b.drum("pont", "chapeau", (F[0], 4.72, F[1]), .24, .3, enamel(FIRE_), 8, .06, .34); b.ring("pont", "chapeau_bord", (F[0], 5.02, F[1]), .33, .07, [cream], "y", 8)
    b.wall(X-.56, .95, Z-.5, X+.56, 1.8, Z+.52); b.wall(X-.4, 1.8, Z-.32, X+.4, 2.26, Z+.48); b.wall(F[0]-.17, 1.8, F[1]-.17, F[0]+.17, 4.6, F[1]+.17); b.gears.append(dict(nom="four", zone_clic=[X-.6, 1.0, Z-.52, X+.6, 2.35, Z+.56]))
    cloud = plain((250, 248, 244), .05, (.04, .1, .04)); puffs(b, "vapeur", "sail", (F[0], 5.1, F[1]), 6, 6, 3, (.9, .2), cloud, .5, grow=2.2); puffs(b, "fumee", "smoke", (X, 2.5, Z+.1), 3, 3., 1.2, (.25, .08), cloud, .3)
    for k in range(6): b.waves("float", f"vapeur_{k+1}", "scale", 8, 1, lambda t: [.01, .01, .01])
    # la barre, sous son couvercle
    b.wheel(0, 2.05, 1.75, .56, wood_, GOLD, .95); b.helm = dict(centre=[0, 2.05, 1.75], pilote=[0, .95, 2.45]); Q = b.bone("cloche", "coque", (0, 3.5, 2.2)); R0 = (0, 3.5, 2.2)
    for x in (-1.22, 1.22):
        for z in (1.12, 3.28): b.pole("pont", "poteau", (x, .95, z), (x, 3.52, z), .13, wood_); b.box("pont", "poteau_pied", x-.11, .95, z-.11, x+.11, 1.07, z+.11, GOLD); b.wall(x-.07, .95, z-.07, x+.07, 3.5, z+.07)
        b.beam("pont", "traverse", (x, 3.4, 1.05), (x, 3.4, 3.35), .09, .09, wood_)
    for r0, y, h, m in ((1.86, 0, .1, cream), (1.78, .08, .14, enamel(FIRE_)), (1.58, .2, .14, red), (1.26, .32, .12, red), (.86, .42, .1, orange), (.46, .5, .08, orange)): b.disc(Q, "couvercle", (0, R0[1]+y, R0[2]), r0, h, m, 16)
    b.pole(Q, "bouton_pied", (0, 4.06, 2.2), (0, 4.24, 2.2), .16, GOLD); b.ball(Q, "bouton", (0, 4.36, 2.2), .19, GOLD); [b.ring(Q, "oreille", (0, 3.58, 2.2+e*1.86), .2, .08, [cream], "y", 6, 0 if e > 0 else 180, 180 if e > 0 else 360) for e in (-1, 1)]
    b.waves("float", Q, "rotation", 8, 4, lambda t: [.25*sin(2*pi*t), 0, .25*sin(2*pi*t+1)]); b.waves("sail", Q, "rotation", 6, 18, lambda t: [.9*sin(2*pi*t), 0, .9*sin(2*pi*t+1.6)]); b.waves("sail", Q, "position", 6, 18, lambda t: [0, .035*abs(sin(pi*t)), 0]); b.lantern("pont", "lanterne", -1.22, 2.85, 1.12-.24, GOLD, LIGHT, .85, True); b.box("pont", "crochet", -1.25, 3.26, .84, -1.19, 3.32, 1.15, GOLD); b.lantern("pont", "lanterne", 1.22, 2.85, 1.12-.24, GOLD, LIGHT, .85, True); b.box("pont", "crochet", 1.19, 3.26, .84, 1.25, 3.32, 1.15, GOLD)
    for x, z, r0 in ((1.22, 1.75, .17), (1.22, 2.25, .21), (1.22, 2.78, .15)): b.beam("pont", "casserole_manche", (x, 3.36, z), (x, 2.86, z), .05, .035, iron); b.disc("pont", "casserole", (x-.05, 2.86-r0, z), r0, .1, COPPER, 10, 0)
    # le nid, la couchette, les coffres, les legumes
    N = (1.3, .55); hay = straw(); [b.box("pont", "caisse_nid", N[0]+a, .95, N[1]+c, N[0]+d, 1.28, N[1]+f, wood_) for a, c, d, f in ((-.46, -.5, .46, -.42), (-.46, .42, .46, .5), (-.46, -.42, -.38, .42), (.38, -.42, .46, .42))]; b.box("pont", "paille", N[0]-.4, .95, N[1]-.44, N[0]+.4, 1.16, N[1]+.44, hay); b.ring("pont", "paille", (N[0], 1.24, N[1]), .33, .17, [hay], "y", 10)
    [b.put("pont", "brin", (.36, .03, .03), (N[0]+.4*cos(a), 1.3+.02*(k % 2), N[1]+.42*sin(a)), Ry(k*47)@Rz(12*(k % 3-1)), hay) for k in range(9) for a in (k*.7,)]
    shell = plain((236, 206, 172), .05, (.08, .14, .06), 4); G = b.bone("oeufs", "pont", (N[0], 1.2, N[1]))
    for x, z, a in ((-.14, -.1, 20), (.13, -.03, -30), (-.02, .17, 70)): [b.put(G, "oeuf", d, (N[0]+x, 1.29, N[1]+z), Ry(a)@Rx(18), shell) for d in ((.17, .22, .17), (.12, .28, .12), (.21, .12, .21))]
    b.wall(N[0]-.46, .95, N[1]-.5, N[0]+.46, 1.3, N[1]+.5); b.gears.append(dict(nom="nid", zone_clic=[N[0]-.48, .95, N[1]-.52, N[0]+.48, 1.55, N[1]+.52])); chick(b, N[0]+.28, 1.28, N[1]-.3)
    b.bed(-1.2, .95, .55, wood((150, 88, 46)), cloth((244, 232, 208)), check, wake=[-.4, .95, .5]); chest = wood((168, 96, 44)); b.chest(0, .95, 3.35, 0, chest, IRON, GOLD); b.chest(-1.2, .95, -1.55, -90, chest, IRON, GOLD)
    b.box("pont", "cageot", .92, .95, -2.05, 1.66, 1.02, -1.35, wood_); b.wall(.92, .95, -2.05, 1.66, 1.4, -1.35); [b.box("pont", "cageot", *q, wood_) for q in ((.92, .98, -2.05, .98, 1.4, -1.35), (1.6, .98, -2.05, 1.66, 1.4, -1.35), (.98, .98, -2.05, 1.6, 1.36, -1.99), (.98, .98, -1.41, 1.6, 1.36, -1.35))]
    green, carrot = plain((112, 160, 70), .16, (.12, .2, .12), 4), plain((236, 116, 40), .1); [(b.ball("pont", "chou", (1.14, 1.38, z), .19, green)) for z in (-1.86, -1.55)]; [(b.beam("pont", "carotte", (1.3, 1.3+.05*k, -1.9+.13*k), (1.58, 1.42+.03*k, -1.84+.13*k), .1, .1, carrot), b.beam("pont", "fane", (1.56, 1.41+.03*k, -1.84+.13*k), (1.66, 1.62, -1.8+.13*k), .1, .03, green)) for k in range(4)]
    b.lantern("pont", "fanal", -.62, 1.79, 3.72, GOLD, LIGHT, .9)
    # ce qui arrete
    b.wall(-1.7, .02, -3.0, 1.7, .5, 3.0); b.sides(lambda z: inn(z, 1), lambda z: at(z, 1.5)+.08, .3, 1.86, -3.8, 3.8, .4); z = -3.8
    while z < 3.79: w = min(inn(z, .97), inn(z+.4, .97)); b.wall(-w-.1, .45, z, w+.1, .95, z+.4); z += .4
    for e in (-1, 1): b.wall(e*2.05, .1, -1.2, e*2.95, 2.05, 1.0)
    b.wall(-1.1, .3, -4.6, 1.1, 2.3, -3.62); b.wall(-.6, 2.3, -4.95, .6, 3.95, -3.8); b.wall(-1.1, .3, 3.68, 1.1, 2.0, 4.5); b.wall(-1.4, 3.5, .95, 1.4, 3.72, 3.45)
    b.ladder(at(2.0, 1.5)+.1, 2.0, 1, 1.86, .1, wood_); b.gang = [dict(entree=[1.2, .95, 1.6])]
    b.anim("engine", 1.2, True, {f"roue_aube_{e}": {"rotation": [(0, (0, 0, 0)), (1.2, (-360, 0, 0))]} for e in "tb"}); b.anim("sails_furl", 1.6, False, {f"vapeur_{k}": {"scale": [(0, (1, 1, 1)), (1.6, (.01, .01, .01))]} for k in range(1, 7)}); b.anim("sails_unfurl", 1.6, False, {f"vapeur_{k}": {"scale": [(0, (.01, .01, .01)), (1.6, (1, 1, 1))]} for k in range(1, 7)})
    for kind, length in (("float", 8), ("sail", 6)): b.waves(kind, T, "rotation", length, 2 if kind == "float" else 6, lambda t, kind=kind: [(3 if kind == "float" else 5)*sin(2*pi*t), 5*sin(pi*t), 0]); b.waves(kind, T, "position", length, 2 if kind == "float" else 6, lambda t, kind=kind: [0, 0, (-.02 if kind == "float" else -.09)*sin(2*pi*t)])
    rock(b, 1.7, .7, .6); return b, dict(dimensions=dict(longueur=11, largeur=5.9, hauteur=7.5))
def plumage(base, edge, cw=14, ch=10):
    """Des plumes en ecailles : chaque rang couvre le suivant."""
    def paint(f, w, h, rng, dim):
        y, x = np.mgrid[0:h, 0:w]; row = y//ch; u = (x+(row % 2)*cw/2) % cw-cw/2+.5; v = y % ch; r = np.hypot(u/(cw/2), v/ch); k = 1.02+.05*(smooth(rng, w, h, 9, 9)-.5)+.03*(rng.random((h, w))-.5); a = np.clip((r-.78)*3.2, 0, 1)[..., None]; return np.clip((np.array(base, float)*(1-a)+np.array(edge, float)*a)*edges(k, .06, .1, .06)[..., None], 0, 255)
    return paint
def chick(b, x, y, z):
    yellow, dark, beak = plain((252, 212, 84), .08), plain((30, 22, 22), 0), plain((240, 140, 40), .05); B = b.bone("poussin", "pont", (x, y, z)); H = b.bone("poussin_tete", B, (x, y+.17, z)); b.ball(B, "poussin", (x, y+.1, z), .11, yellow); b.ball(H, "poussin_tete", (x, y+.25, z), .09, yellow); b.box(H, "bec", x-.03, y+.22, z-.15, x+.03, y+.26, z-.08, beak)
    for e in (-1, 1): b.box(H, "oeil", x+e*.05-.012, y+.26, z-.095, x+e*.05+.018, y+.3, z-.08, dark); b.box(B, "aile", x+e*.11-.02, y+.06, z-.05, x+e*.11+.02, y+.14, z+.08, plain((240, 190, 60), .08)); b.box(B, "patte", x+e*.05-.015, y-.06, z-.02, x+e*.05+.015, y+.02, z+.01, beak)
    for kind, length in (("float", 8), ("sail", 6)): b.waves(kind, H, "rotation", length, 3, lambda t: [14*max(0, sin(2*pi*t*2)), 34*sin(2*pi*t), 0]); b.waves(kind, B, "position", length, 3, lambda t: [0, .05*max(0, sin(6*pi*t)), 0])

if __name__ == "__main__":
    ALL = {"loutre": loutre, "espadon": espadon, "radeau": radeau, "cocotte": cocotte}
    for n in sys.argv[2:] or ALL: b, info = ALL[n](); b.write(f"{sys.argv[1]}/{n}", info)
