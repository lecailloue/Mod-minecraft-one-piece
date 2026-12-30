"""Les mosaiques murales du sanctuaire des abysses : la vie des anciens d'Elyshimasi. Neuf scenes de cinq blocs sur quatre (seize tesselles par bloc), dans un cadre de feuillage :
les quatre saisons, les labours, le village, la course, la tragedie, le disque. Tout est dessine ici ; `python3 tools/ile11_mosaiques.py planche.png` en fait une planche."""
import numpy as np, sys
from PIL import Image, ImageDraw
W, H, S = 80, 64, 6
CREME, NUIT, TERRE, SOMBRE = (236, 224, 194), (46, 52, 66), (150, 92, 58), (66, 44, 36)
PEAU, PEAU2, PEAU_O = (222, 164, 118), (188, 122, 80), (128, 74, 50)
VERTS = ((58, 98, 56), (88, 134, 66), (132, 170, 84)); OLIVE = ((84, 100, 66), (122, 138, 92), (164, 176, 128)); ORG = ((150, 62, 38), (204, 104, 44), (232, 160, 66)); ROSES = ((196, 112, 132), (230, 160, 174), (248, 212, 214))
BLANC, OR, ROUGE, BLEU, SARC, VIOLET = (246, 242, 230), (222, 170, 72), (178, 62, 48), (62, 98, 150), (48, 116, 118), (112, 70, 122)
class Toile:
    def __init__(s, graine, ciel=((190, 218, 220), (214, 230, 222), (236, 234, 210))):
        s.im = Image.new("RGB", (W*S, H*S), CREME); s.d = ImageDraw.Draw(s.im); s.r = np.random.default_rng(graine); n = len(ciel)
        for i, c in enumerate(ciel): s.rect(0, 6+i*36/n, W, 6+(i+1)*36/n+1, c)
    def rect(s, a, b, c, d, k): s.d.rectangle((a*S, b*S, c*S-1, d*S-1), fill=k)
    def poly(s, P, k): s.d.polygon([(a*S, b*S) for a, b in P], fill=k)
    def rond(s, x, y, r, k, ry=None): ry = ry or r; s.d.ellipse(((x-r)*S, (y-ry)*S, (x+r)*S, (y+ry)*S), fill=k)
    def trait(s, P, w, k):
        P = [(a*S, b*S) for a, b in P]; s.d.line(P, fill=k, width=max(1, int(w*S)), joint="curve"); q = w*S/2
        for a, b in (P[0], P[-1]): s.d.ellipse((a-q, b-q, a+q, b+q), fill=k)
    def colline(s, y, h, k, ph=0., n=1.6, bas=58): x = np.linspace(0, W, 60); s.poly([(0, bas)]+[(a, y-h*(.5+.5*np.sin(a/W*np.pi*2*n+ph))) for a in x]+[(W, bas)], k)
    def feuilles(s, x, y, rx, ry, c=VERTS, n=None, t=1.5):
        n = n or int(rx*ry*1.5); s.rond(x, y, rx*.86, c[0], ry*.86)
        for i in range(n): a, q = s.r.uniform(0, 6.28), s.r.random()**.5; u, v = q*np.cos(a), q*np.sin(a); k = c[int(np.clip(1.1-v*1.1+s.r.normal(0, .55), 0, 2))]; s.rond(x+u*rx, y+v*ry, t*s.r.uniform(.6, 1.1), k)
    def arbre(s, x, y, h, c=VERTS, r=8, ry=None, tr=TERRE): s.trait([(x, y), (x+.6, y-h*.4), (x-.4, y-h*.75)], 2.4, SOMBRE); s.trait([(x-.3, y), (x+.3, y-h*.4), (x-.7, y-h*.75)], 1.2, tr); s.trait([(x+.4, y-h*.42), (x+r*.5, y-h*.8)], 1.2, SOMBRE); s.trait([(x, y-h*.36), (x-r*.5, y-h*.74)], 1.2, SOMBRE); c and s.feuilles(x, y-h, r, ry or r*.72, c)
    def cypres(s, x, y, h, r=2.6): s.trait([(x, y), (x, y-3)], 1, SOMBRE); s.poly([(x-r, y-3), (x-r*.9, y-h*.4), (x, y-h), (x+r*.9, y-h*.4), (x+r, y-3)], VERTS[0]); [s.rond(x+s.r.uniform(-r, r)*(1-q)*.8, y-3-q*(h-4), .8, VERTS[1]) for q in s.r.random(int(h*.9))]
    def herbe(s, y0, y1, k, c, n=130):
        s.rect(0, y0, W, y1, k)
        for _ in range(n): x, y = s.r.uniform(0, W), s.r.uniform(y0+1, y1); s.trait([(x, y), (x+s.r.uniform(-.8, .8), y-s.r.uniform(1, 2.4))], .8, c[int(s.r.integers(len(c)))])
    def fleurs(s, x0, x1, y0, y1, C, n): [(s.trait([(x, y+2), (x, y)], .7, VERTS[1]), s.rond(x, y, 1.05, C[int(s.r.integers(len(C)))]), s.rond(x, y, .4, OR)) for x, y in zip(s.r.uniform(x0, x1, n), np.sort(s.r.uniform(y0, y1, n)))]
    def perso(s, x, y, h, f=1, tronc=0, bras=((30, 60), (-20, 10)), jambes=((18, -4), (-18, -30)), tun=ROUGE, long=.5, peau=PEAU, chev=SOMBRE, barbe=False, lauriers=False, femme=False, torse=False, ombre=None, tete=0, air=0., masque=None, voile=None, manteau=None):
        """Un personnage de profil, tourne vers f (1 : la droite). Angles en degres depuis le bas, positifs vers l'avant ; rend les deux mains (avant, arriere) et la tete."""
        u = lambda a, L: np.array((f*np.sin(np.radians(a))*L, np.cos(np.radians(a))*L)); cu, ti, av, ab = h*.25, h*.25, h*.19, h*.18; ombre = ombre or tuple(int(v*.68) for v in tun); fo = SOMBRE; peau2 = tuple(int(v*.80) for v in peau)
        bas = max(np.cos(np.radians(a))*cu+np.cos(np.radians(b))*ti for a, b in jambes); ha = np.array((x, y-bas-h*.02-air)); ep = ha-u(-tronc, h*.31)*(1, 1); ep = ha+np.array((f*np.sin(np.radians(tronc)), -np.cos(np.radians(tronc))))*h*.31; w = h*.085
        def membre(o, a, b, L1, L2, k, l0, main=False, pied=False):
            m = o+u(a, L1); e = m+u(b, L2); s.trait([tuple(o), tuple(m), tuple(e)], l0+1.1, fo); s.trait([tuple(o), tuple(m), tuple(e)], l0, k)
            if pied: q = e+np.array((f*h*.055, 0)); s.trait([tuple(e), tuple(q)], l0*.8+.7, fo); s.trait([tuple(e), tuple(q)], l0*.8, k)
            return e
        m2 = membre(ep, *bras[1], av, ab, peau2, w*.86); long < .95 and membre(ha, *jambes[1], cu, ti, peau2, w*1.12, pied=True)
        if manteau: s.poly([tuple(ep+(f*h*.05, -h*.02)), tuple(ep-(f*h*.12, 0)), tuple(ha-(f*h*.22, -h*.16)), tuple(ha-(f*h*.10, -h*.20))], manteau)
        long < .95 and membre(ha, *jambes[0], cu, ti, peau, w*1.22, pied=True)
        t = np.array((f, 0.)); lar = h*.088; larg = h*(.10+.10*long+(.03 if femme else 0)); by = ha+np.array((f*h*.02*tronc/20, h*.50*long+h*.03))
        by[1] = min(by[1], y-.2); H_ = [ep-t*lar, ep+t*lar, ha+t*lar*.95, by+t*larg, by-t*larg, ha-t*lar*.95]; cen = np.mean(H_, 0)
        s.poly([tuple(c+(c-cen)/max(1, np.linalg.norm(c-cen))*.75) for c in H_], fo); s.poly([tuple(c) for c in H_], tun if not torse else peau)
        if torse: s.poly([tuple(ha+t*lar*1.0-(0, h*.02)), tuple(by+t*larg), tuple(by-t*larg), tuple(ha-t*lar*1.0-(0, h*.02))], tun); s.trait([tuple(ep+t*lar*.3+(0, h*.10)), tuple(ep-t*lar*.5+(0, h*.12))], .8, peau2)
        for q in np.linspace(-.6, .7, 3 if long < .6 else 4): s.trait([tuple(ha+t*lar*q+(0, h*.03)), tuple(by+t*larg*q-(0, .8))], .8, ombre)
        torse or s.trait([tuple(ha-t*lar+(0, -.3)), tuple(ha+t*lar+(0, -.3))], 1.1, OR if femme or long > .7 else ombre)
        r = h*.082; c = ep+np.array((f*np.sin(np.radians(tronc+tete)), -np.cos(np.radians(tronc+tete))))*h*.135; s.trait([tuple(ep), tuple(c)], w*.9, peau); s.rond(*(c), r+.7, fo); s.rond(*c, r, peau); s.poly([tuple(c+(f*r*.8, -r*.25)), tuple(c+(f*r*1.55, r*.30)), tuple(c+(f*r*.8, r*.45))], peau)
        s.d.pieslice(((c[0]-r-.5)*S, (c[1]-r-.7)*S, (c[0]+r+.5)*S, (c[1]+r+.3)*S), *((95, 318) if f > 0 else (222, 445)), fill=chev); s.rond(c[0], c[1]+r*.12, r*.80, peau) if 0 else None; s.poly([tuple(c+(f*r*.15, -r*.45)), tuple(c+(f*r*1.0, -r*.35)), tuple(c+(f*r*.95, r*.75)), tuple(c+(f*r*.1, r*.8))], peau); s.rond(c[0]+f*r*.62, c[1]-r*.02, .42, SOMBRE)
        if femme: s.rond(c[0]-f*r*1.05, c[1]-r*.1, r*.62, chev)
        if barbe: s.poly([tuple(c+(f*r*.05, r*.35)), tuple(c+(f*r*1.1, r*.5)), tuple(c+(f*r*.9, r*1.9)), tuple(c+(f*r*.2, r*1.2))], chev)
        if voile: s.poly([tuple(c+(f*r*.5, -r*1.25)), tuple(c+(-f*r*1.2, -r*.8)), tuple(ep-t*lar*1.7+(0, h*.16)), tuple(ep+(0, h*.02)), tuple(c+(-f*r*.1, 0))], voile)
        if lauriers: s.trait([tuple(c+(-f*r*1.05, r*.05)), tuple(c+(-f*r*.1, -r*.72)), tuple(c+(f*r*.95, -r*.55))], 1.15, VERTS[1])
        if masque: s.rond(*(c+(f*r*.35, 0)), r*1.25, fo, r*1.5); s.rond(*(c+(f*r*.35, 0)), r*1.02, masque, r*1.26); s.rond(c[0]+f*r*.75, c[1]-r*.25, .55, NUIT); s.rond(c[0]+f*r*.0, c[1]-r*.25, .55, NUIT); s.rond(c[0]+f*r*.45, c[1]+r*.62, .8, NUIT, .6)
        m1 = membre(ep, *bras[0], av, ab, peau, w*.95); return m1, m2, c
    def cadre(s, feuilles=VERTS, fruits=(ROUGE, OR)):
        """Le cadre : un filet dore, une guirlande de feuilles sur fond creme, un filet sombre."""
        for a, b, c, e in ((0, 0, W, 7), (0, H-7, W, H), (0, 0, 7, H), (W-7, 0, W, H)): s.rect(a, b, c, e, CREME)
        for q, k in ((0, SARC), (6, OR)):
            for a, b, c, e in ((q, q, W-q, q+1), (q, H-q-1, W-q, H-q), (q, q, q+1, H-q), (W-q-1, q, W-q, H-q)): s.rect(a, b, c, e, k)
        P = [(x, 3.5) for x in np.arange(3.5, W-3, 1)]+[(W-3.5, y) for y in np.arange(3.5, H-3, 1)]+[(x, H-3.5) for x in np.arange(W-3.5, 3, -1)]+[(3.5, y) for y in np.arange(H-3.5, 3, -1)]; n = len(P)
        P = [(x+(.9*np.sin(i*.8) if 3.6 < y < H-3.6 else 0), y+(.9*np.sin(i*.8) if 3.6 < x < W-3.6 else 0)) for i, (x, y) in enumerate(P)]; s.trait(P+P[:1], .8, feuilles[0])
        for i in range(0, n-1, 3):
            x, y = P[i]; dx, dy = np.subtract(P[(i+1) % n], P[i]); k = feuilles[1+(i//3) % 2]; sg = 1 if (i//3) % 2 else -1; nx, ny = -dy*sg, dx*sg; s.poly([(x, y), (x+dx*1.2+nx*1.9, y+dy*1.2+ny*1.9), (x+dx*3.0+nx*1.9, y+dy*3.0+ny*1.9), (x+dx*2.2+nx*.3, y+dy*2.2+ny*.3)], k)
            if i % 15 == 6: s.rond(x-nx*1.5, y-ny*1.5, .95, fruits[(i//15) % len(fruits)])
        for x in (3.5, W-3.5):
            for y in (3.5, H-3.5): s.rect(x-3.5, y-3.5, x+3.5, y+3.5, SARC); s.poly([(x, y-2.8), (x+2.8, y), (x, y+2.8), (x-2.8, y)], OR); s.rond(x, y, 1.1, ROUGE)
    def tesselles(s):
        """Une couleur par tesselle : celle qui domine dans sa case."""
        a = np.asarray(s.im).astype(np.int64); c = (a[..., 0] << 16 | a[..., 1] << 8 | a[..., 2]).reshape(H, S, W, S).transpose(0, 2, 1, 3).reshape(H, W, S*S); o = np.zeros((H, W), np.int64)
        for i in range(H):
            for j in range(W): v, n = np.unique(c[i, j], return_counts=True); o[i, j] = v[n.argmax()]
        return np.stack([o >> 16, o >> 8 & 255, o & 255], -1).astype(float)
def panier(t, x, y, w, k=(176, 128, 72), plein=None):
    if plein: [t.rond(x+u, y-w*.72+v, 1.2, plein[int(t.r.integers(len(plein)))]) for u, v in zip(t.r.uniform(-w*.75, w*.75, 9), t.r.uniform(-1.4, .4, 9))]
    t.poly([(x-w, y-w*.75), (x+w, y-w*.75), (x+w*.7, y), (x-w*.7, y)], SOMBRE); t.poly([(x-w+.7, y-w*.75+.6), (x+w-.7, y-w*.75+.6), (x+w*.7-.7, y-.6), (x-w*.7+.7, y-.6)], k); t.trait([(x-w*.8, y-w*.4), (x+w*.8, y-w*.4)], .7, TERRE)
def amphore(t, x, y, h, k=(196, 102, 62)): t.poly([(x-h*.10, y), (x-h*.28, y-h*.55), (x-h*.12, y-h*.8), (x-h*.16, y-h), (x+h*.16, y-h), (x+h*.12, y-h*.8), (x+h*.28, y-h*.55), (x+h*.10, y)], k); t.trait([(x-h*.27, y-h*.52), (x+h*.27, y-h*.52)], 1.1, NUIT); t.trait([(x-h*.13, y-h*.95), (x-h*.30, y-h*.82), (x-h*.24, y-h*.62)], .7, SOMBRE); t.trait([(x+h*.13, y-h*.95), (x+h*.30, y-h*.82), (x+h*.24, y-h*.62)], .7, SOMBRE)
def temple_(t, x, y, w, h, k=BLANC, o=(196, 186, 162)):
    t.rect(x, y-1.4, x+w, y, o); n = max(3, int(w/4)); t.rect(x+1, y-h*.66, x+w-1, y-1.4, (158, 150, 140)); [t.rect(x+1+i*(w-4)/(n-1), y-h*.66, x+3+i*(w-4)/(n-1), y-1.4, k) for i in range(n)]; t.rect(x, y-h*.74, x+w, y-h*.64, k); t.poly([(x-.8, y-h*.74), (x+w/2, y-h), (x+w+.8, y-h*.74)], k); t.poly([(x+2, y-h*.78), (x+w/2, y-h*.94), (x+w-2, y-h*.78)], ROUGE)
def printemps():
    t = Toile(1, ((168, 208, 222), (200, 226, 226), (236, 238, 216))); t.colline(38, 9, (150, 186, 150), .5); t.colline(43, 6, (112, 160, 98), 2.4); temple_(t, 9, 35, 15, 11); t.herbe(44, 58, (104, 156, 78), VERTS, 170); t.arbre(63, 50, 27, ROSES, 12, 9); [t.rond(t.r.uniform(48, 74), t.r.uniform(30, 54), .8, ROSES[int(t.r.integers(1, 3))]) for _ in range(22)]
    t.fleurs(8, 72, 46, 57, (ROUGE, BLANC, OR, VIOLET, (236, 130, 150)), 26); t.arbre(15, 49, 15, VERTS, 6)
    m = t.perso(33, 55, 34, 1, 8, ((62, 96), (28, 80)), ((8, 0), (-8, -6)), (232, 150, 160), 1., femme=True, chev=(120, 66, 40), lauriers=True); [t.rond(m[0][0]+a, m[0][1]+b, 1.2, k) for a, b, k in ((1, -1.6, ROUGE), (2.4, -.2, OR), (.2, -3, BLANC), (2.4, -2.6, VIOLET))]; panier(t, m[1][0]+1.5, m[1][1]+5, 4, plein=(ROUGE, OR, BLANC, VIOLET))
    e = t.perso(50, 56, 21, -1, 16, ((74, 120), (40, 86)), ((14, -6), (-16, -30)), (246, 226, 150), .5, chev=(150, 90, 46)); t.fleurs(42, 46, 49, 54, (ROUGE, OR), 4)
    for x, y in ((28, 14), (36, 11), (44, 15)): t.trait([(x-2.4, y-1.2), (x, y), (x+2.4, y-1.4)], .9, NUIT)
    t.cadre(VERTS, ((236, 130, 150), BLANC, OR)); return t
def ete():
    B = ((196, 142, 50), (228, 178, 74), (244, 208, 112)); t = Toile(2, ((150, 200, 218), (210, 224, 204), (246, 226, 170))); t.rond(62, 16, 5.6, (250, 226, 140)); t.rond(62, 16, 4, (246, 190, 74)); t.colline(39, 7, (164, 176, 120), 1.2); t.colline(42, 4, (190, 170, 96), 3); [t.cypres(x, 41, h) for x, h in ((11, 21), (16, 17), (71, 19))]
    t.rect(0, 40, W, 58, B[1]); [t.trait([(x, 58-q*17), (x+t.r.uniform(-.7, .7), 58-q*17-t.r.uniform(3, 6))], .9, B[int(t.r.integers(3))]) for x, q in zip(t.r.uniform(7, 73, 330), np.sort(t.r.random(330))[::-1])]; t.poly([(7, 58), (7, 53), (34, 50), (56, 58)], (206, 166, 96))
    for x, y in ((66, 56), (71, 50), (42, 56)): t.poly([(x-3.4, y), (x-1.2, y-5), (x-4, y-11), (x+4, y-11), (x+1.2, y-5), (x+3.4, y)], SOMBRE); t.poly([(x-2.7, y-.5), (x-.7, y-5), (x-3.4, y-10.6), (x+3.4, y-10.6), (x+.7, y-5), (x+2.7, y-.5)], B[2]); t.trait([(x-1.2, y-5), (x+1.2, y-5)], 1.4, ROUGE); [t.trait([(x+q*.4, y-6), (x+q, y-12)], .7, B[0]) for q in (-3, -1, 1, 3)]
    m = t.perso(23, 56, 34, 1, 32, ((58, 100), (30, 84)), ((30, -6), (-16, -30)), (236, 226, 200), .45, peau=PEAU2); t.trait([(m[0][0]-.6, m[0][1]+1), (m[0][0]+.8, m[0][1]-3)], 1.2, TERRE); t.trait([(m[0][0]+.8, m[0][1]-3), (m[0][0]+2, m[0][1]-7), (m[0][0]+5.4, m[0][1]-9.4), (m[0][0]+8.6, m[0][1]-8.6), (m[0][0]+10, m[0][1]-6)], 1.3, NUIT); [t.trait([(m[1][0]-1+q, m[1][1]+4), (m[1][0]+q*1.7+1, m[1][1]-6)], 1, B[2]) for q in (-1.5, 0, 1.5)]
    t.perso(54, 53, 25, -1, 6, ((150, 170), (140, 160)), ((8, 0), (-8, -6)), (90, 134, 150), .95, femme=True); t.poly([(48.5, 27), (58.5, 27), (61, 20), (46, 20)], B[2]); [t.trait([(x, 26), (x-1, 19)], .7, B[0]) for x in range(48, 60, 2)]; t.trait([(49, 25.5), (58, 25.5)], 1.2, ROUGE); panier(t, 14, 57, 4, plein=(ROUGE, (236, 160, 80)))
    t.cadre(((122, 116, 46), (196, 160, 62), (150, 158, 70)), (ROUGE, (236, 196, 92))); return t
def automne():
    t = Toile(3, ((206, 206, 194), (232, 216, 180), (244, 220, 164))); t.colline(38, 8, (186, 152, 104), 2.); t.colline(43, 5, (168, 118, 68), .4); t.arbre(12, 47, 19, ORG, 7); t.herbe(46, 58, (166, 132, 74), ORG+((120, 122, 60),), 130)
    # la treille
    for x in (24, 47, 70): t.rect(x-1, 14, x+1, 50, SOMBRE); t.rect(x-.5, 14, x+.4, 50, TERRE)
    t.rect(20, 14, 74, 16, TERRE); [t.feuilles(x, 14.5, 4.6, 3, (VERTS[0], VERTS[1], ORG[1]), 16) for x in range(23, 74, 6)]
    for x, y in ((29, 18), (36, 19), (42, 17.5), (53, 18), (59, 19.5), (65, 18)): [t.rond(x+a, y+b, 1.05, k) for a, b, k in ((-1.2, 0, VIOLET), (1.2, 0, VIOLET), (0, .6, (150, 98, 158)), (-.7, 2, (82, 48, 96)), (.9, 2, VIOLET), (0, 3.6, (82, 48, 96)))]
    # le pressoir : deux hommes foulent le raisin
    m = t.perso(41, 47, 27, 1, -4, ((112, 150), (88, 30)), ((52, -10), (-4, -4)), (236, 226, 204), .32, torse=True, lauriers=True); n = t.perso(55, 47, 27, -1, -4, ((112, 150), (88, 40)), ((-2, -4), (44, -14)), (204, 112, 72), .32, torse=True, peau=PEAU2, barbe=True)
    t.rect(32, 44, 64, 56, SOMBRE); t.rect(33, 45, 63, 55, (176, 128, 76)); [t.rect(x, 45, x+.8, 55, TERRE) for x in range(37, 63, 5)]; [t.rond(x, 44+t.r.uniform(-.7, .5), 1.3, (VIOLET, (82, 48, 96), (150, 98, 158))[int(t.r.integers(3))]) for x in np.arange(33.5, 63, 1.5)]; t.rect(32, 50, 64, 51, OR); t.trait([(64, 53), (67, 53.5), (67.4, 57)], 1.3, (132, 40, 66)); amphore(t, 69, 58, 9)
    e = t.perso(20, 57, 28, 1, 18, ((66, 100), (54, 96)), ((22, -4), (-16, -30)), (112, 134, 84), .5, femme=True, chev=(120, 66, 40)); panier(t, 28.5, 46.5, 4.6, plein=(VIOLET, (82, 48, 96), (150, 98, 158)))
    [t.rond(x, y, .9, ORG[int(t.r.integers(3))]) for x, y in zip(t.r.uniform(8, 32, 16), t.r.uniform(26, 57, 16))]; t.cadre(((96, 84, 44), (190, 106, 48), (142, 130, 62)), (VIOLET, (82, 48, 96))); return t
def hiver():
    N = ((176, 192, 206), (214, 224, 232), (244, 246, 246)); t = Toile(4, ((132, 152, 176), (170, 186, 200), (210, 216, 218))); t.poly([(4, 44), (20, 15), (31, 31), (42, 12), (62, 38), (76, 26), (80, 44)], (116, 128, 150)); [t.poly(P, N[2]) for P in ([(20, 15), (13.8, 26), (18, 24), (21, 27), (24, 23), (27, 25.5)], [(42, 12), (35, 23.5), (40, 21), (43, 25), (46, 21), (50, 22.6)], [(76, 26), (69, 32), (74, 31), (80, 33), (80, 29)])]
    t.colline(43, 4, N[0], 1.); t.rect(0, 45, W, 58, N[1]); [t.trait([(x, y), (x+3, y)], .9, N[2 if q < .7 else 0]) for x, y, q in zip(t.r.uniform(5, 72, 60), t.r.uniform(46, 57, 60), t.r.random(60))]
    # la maison et sa fumee, l'arbre nu
    t.rect(8, 33, 25, 48, (206, 186, 152)); t.rect(8, 33, 25, 34, SOMBRE); t.poly([(5.5, 34), (16.5, 25.5), (27.5, 34)], N[2]); t.poly([(8.5, 34), (16.5, 28), (24.5, 34)], (176, 84, 56)); t.rect(14, 39, 19, 48, SOMBRE); t.rect(15, 40, 18, 48, (240, 178, 80)); [t.rond(21+q*1.4, 24-q*3.2, 1.4+q*.35, N[1]) for q in range(4)]
    def nu(o, a, L, k):
        e = (o[0]+np.sin(np.radians(a))*L, o[1]-np.cos(np.radians(a))*L); t.trait([o, e], .5+k*.55, SOMBRE); k < 4 and t.trait([(o[0], o[1]-.7), (e[0], e[1]-.7)], .6, N[2])
        if k: [nu(e, a+s_*t.r.uniform(20, 38), L*.72, k-1) for s_ in (-1, 1)]
    nu((66, 53), -3, 11, 4)
    # le porteur de bois, le vieil homme au feu
    m = t.perso(36, 56, 32, -1, 20, ((60, 110), (48, 120)), ((22, 0), (-18, -30)), (124, 84, 74), .6, barbe=True, chev=(200, 200, 200), manteau=(90, 62, 60), voile=(124, 84, 74)); [t.trait([(37+q*.4, 28+q*1.5), (50+q*.5, 24+q*1.6)], 1.5, (SOMBRE, TERRE)[q % 2]) for q in range(4)]; t.trait([(43, 25.5), (44.6, 32.5)], 1, OR)
    p = t.perso(63, 57, 25, -1, 14, ((66, 84), (54, 78)), ((78, 6), (70, 0)), (70, 92, 128), .55, femme=True, voile=(70, 92, 128)); [t.trait([(47.5+q, 57), (52+q*.2, 54.5)], 1.1, SOMBRE) for q in (0, 6)]
    for w_, h_, k in ((3.4, 9, (206, 84, 44)), (2.3, 6.6, (240, 158, 62)), (1.1, 4, (252, 226, 140))): t.poly([(51-w_, 55.6), (51-w_*.8, 55.6-h_*.45), (51-w_*.2, 55.6-h_*.65), (51+w_*.2, 55.6-h_), (51+w_*.5, 55.6-h_*.55), (51+w_, 55.6-h_*.3), (51+w_*.8, 55.6)], k)
    [t.rond(x, y, .62, N[2]) for x, y in zip(t.r.uniform(8, 72, 46), t.r.uniform(8, 44, 46))]; t.cadre(((58, 92, 70), (92, 130, 104), (142, 168, 146)), (ROUGE, BLANC)); return t
def boeuf(t, x, y, f=1, k=(206, 176, 134), o=(150, 112, 78)):
    s = SOMBRE
    for a, b in ((-6.5, -1), (-4.4, 1.2), (4, -1.2), (6.2, 1.2)): t.trait([(x+f*a, y-8), (x+f*(a+b*.4), y-4), (x+f*(a+b*.2), y-.6)], 2.6, s); t.trait([(x+f*a, y-8), (x+f*(a+b*.4), y-4), (x+f*(a+b*.2), y-.6)], 1.6, k if b > 0 else o)
    t.rond(x, y-11, 9.6, s, 5.3); t.rond(x+f*6, y-12.2, 5, s, 5.2); t.rond(x, y-11, 8.9, k, 4.6); t.rond(x+f*6, y-12.2, 4.3, k, 4.5); t.trait([(x-f*8.6, y-12), (x-f*10.4, y-9), (x-f*10, y-4.6)], .8, s); t.poly([(x+f*8, y-17), (x+f*14, y-15.5), (x+f*17.2, y-10.4), (x+f*14.4, y-9), (x+f*10, y-10)], s); t.poly([(x+f*8.4, y-16.2), (x+f*13.6, y-14.8), (x+f*16.4, y-10.6), (x+f*14.3, y-9.8), (x+f*10, y-10.8)], k); t.rond(x+f*12.9, y-13.4, .6, s); t.trait([(x+f*11, y-16.2), (x+f*13, y-19.4), (x+f*15.6, y-20)], 1.1, BLANC); t.poly([(x-3, y-14.8), (x+3, y-15), (x+1, y-9), (x-3, y-9.6)], o)
def labours():
    T = ((112, 68, 46), (142, 90, 58), (172, 116, 74)); t = Toile(5); t.colline(37, 8, (150, 180, 132), 0.); t.colline(41, 5, (118, 154, 90), 2.); [t.arbre(x, 42, 12, OLIVE, 5.4, 4) for x in (12, 27, 67)]; t.cypres(38, 41, 18); t.cypres(57, 41, 15)
    t.rect(0, 42, W, 58, T[1]); [t.trait([(x-20+q*20, 58), (x+q*6, 42)], 1.0, T[0]) for q, x in ((i/9., 4+i*7.6) for i in range(10))]; [t.trait([(x-19+q*20, 58), (x+1+q*6, 42)], .7, T[2]) for q, x in ((i/9., 4+i*7.6) for i in range(10))]
    boeuf(t, 55.5, 52.6, 1, (150, 104, 74), (112, 74, 54)); t.trait([(60, 37), (58.4, 46)], 1.8, TERRE); boeuf(t, 51, 56.4, 1, (232, 212, 178), (176, 128, 88)); t.trait([(57, 40.5), (57.4, 46)], 1.8, SOMBRE); t.trait([(42, 47), (36, 52), (30, 53)], 1.5, SOMBRE); t.trait([(27, 44), (31, 52), (36, 57)], 1.8, SOMBRE); t.poly([(33, 54), (39.5, 57.8), (33, 57.6)], (120, 126, 134))
    m = t.perso(20, 57, 33, 1, 18, ((52, 78), (110, 100)), ((26, -2), (-20, -34)), ROUGE, .45, barbe=True); t.trait([tuple(m[0]), (28, 45.6)], 1.2, SOMBRE); t.trait([tuple(m[1]), (m[1][0]+14, m[1][1]-6)], .8, TERRE)
    [(t.trait([(x-2.4, y-1.4), (x, y), (x+2.4, y-1.4)], .9, NUIT)) for x, y in ((24, 13), (31, 16), (47, 12), (66, 15))]; t.cadre(); return t
def village():
    t = Toile(6, ((176, 210, 218), (212, 226, 214), (240, 230, 200))); t.colline(36, 7, (156, 184, 140), 1.); 
    for x, y, w, h, k, r in ((8, 46, 15, 17, (238, 226, 200), (190, 88, 58)), (22, 46, 12, 22, (226, 204, 166), (176, 78, 52)), (60, 46, 14, 19, (240, 228, 204), (190, 88, 58))): t.rect(x, y-h, x+w, y, k); t.poly([(x-1.4, y-h+.5), (x+w/2, y-h-5), (x+w+1.4, y-h+.5)], SOMBRE); t.poly([(x-.2, y-h), (x+w/2, y-h-4), (x+w+.2, y-h)], r); t.rect(x+w/2-1.5, y-h+4, x+w/2+1.5, y-h+8, SARC)
    t.feuilles(34, 36, 3.4, 9, VERTS); t.feuilles(60, 34, 3, 8, VERTS); t.rect(0, 45, W, 58, (214, 190, 146)); [t.trait([(x, y), (x+3.4, y)], .7, (184, 156, 112)) for x, y in zip(t.r.uniform(6, 72, 44), t.r.uniform(46, 57, 44))]
    # la fontaine au lion
    t.rect(63, 33, 73, 55, SOMBRE); t.rect(64, 34, 73, 55, BLANC); t.rond(65.5, 38, 2.6, OR); t.rond(65, 37.6, .6, SOMBRE); t.trait([(63, 39.4), (60, 41), (59, 50)], 1.2, (110, 176, 196)); t.rect(54, 49, 65, 56, SOMBRE); t.rect(55, 51, 64, 55, (206, 198, 178)); t.rect(55, 50, 64, 51.2, (110, 176, 196))
    m = t.perso(48, 57, 33, 1, 4, ((16, 24), (150, 176)), ((8, 0), (-10, -8)), (86, 128, 158), 1., femme=True); amphore(t, m[2][0]-1, m[2][1]-2.2, 11); amphore(t, m[0][0]+1, m[0][1]+8.5, 9, (170, 84, 54))
    # le potier a son tour
    n = t.perso(17, 57, 29, 1, 16, ((52, 92), (42, 96)), ((80, 8), (68, 2)), (206, 132, 66), .4, barbe=True, peau=PEAU2); t.rect(10, 49, 16.5, 57.5, TERRE); t.rect(28, 46.4, 37, 48, SOMBRE); t.rect(31.6, 48, 33.4, 55, SOMBRE); t.rect(27.6, 55, 37.4, 57.4, TERRE); t.poly([(30, 46.4), (28.6, 42), (31, 38.5), (30.4, 36.6), (34.8, 36.6), (34.2, 38.5), (36.6, 42), (35, 46.4)], (196, 102, 62)); t.trait([(29.4, 42.4), (35.8, 42.4)], .9, NUIT); amphore(t, 40.4, 57.6, 7)
    t.cadre(VERTS, (OR, ROUGE)); return t
def stade(t, x0=6, x1=74):
    t.rect(0, 26, W, 40, (216, 204, 178)); [t.rect(0, y, W, y+.9, (176, 160, 132)) for y in (29.4, 33, 36.6)]
    for y in (28.6, 32.2, 35.8): [(t.rond(x, y-1.9, 1.05, (PEAU, PEAU2)[int(t.r.integers(2))]), t.rect(x-1.2, y-1, x+1.2, y+.8, (ROUGE, BLEU, OR, SARC, BLANC, VIOLET)[int(t.r.integers(6))])) for x in np.arange(x0+t.r.uniform(0, 2), x1, 3.6) if t.r.random() < .84]
    t.feuilles(8, 24, 6, 4, VERTS); [t.cypres(x, 26, 14, 2.2) for x in (15, 65, 72)]
def course():
    t = Toile(7); t.colline(27, 6, (160, 186, 140), .8); temple_(t, 32, 26, 17, 12); stade(t); t.rect(0, 40, W, 58, (222, 180, 124)); [t.rect(0, y, W, y+.8, (190, 142, 92)) for y in (45, 51)]; t.rect(0, 40, W, 41.2, VERTS[0]); [t.rond(x, 40, 1.1, VERTS[1]) for x in range(1, 80, 2)]
    for x, y, k, p, ta, b_ in ((61, 55, ROUGE, PEAU, True, True), (43, 56, BLEU, PEAU2, True, False), (24, 57, (236, 226, 200), PEAU, True, True)): t.perso(x, y, 32, 1, 16, ((58, 142), (-62, 24)), ((62, 6), (-30, -66)), k, .28, torse=ta, peau=p, barbe=not b_, lauriers=b_ and x > 50, air=2.2); t.rond(x-3, y+.7, 6, (190, 142, 92), .8)
    t.cadre(VERTS, (OR, OR)); return t
def tragedie():
    t = Toile(8, ((70, 78, 104), (92, 96, 118), (120, 114, 124))); t.rect(0, 12, W, 44, (196, 150, 104)); t.rect(0, 10, W, 14, BLANC); t.rect(0, 14, W, 15, ROUGE); [t.rect(x, 11, x+1.4, 13, SARC) for x in range(1, 80, 3)]
    for x in (13, 29, 51, 67): t.rect(x-2.6, 15, x+2.6, 44, SOMBRE); t.rect(x-2, 15, x+2, 44, BLANC); t.rect(x-.4, 17, x+.4, 42, (196, 186, 162)); t.rect(x-3, 15, x+3, 17, OR); t.rect(x-3, 42, x+3, 44, OR)
    t.rect(32, 21, 48, 44, NUIT); t.poly([(32, 21), (40, 21), (36, 32), (33.6, 44), (32, 44)], (140, 40, 44)); t.poly([(48, 21), (40, 21), (44, 32), (46.4, 44), (48, 44)], (140, 40, 44)); [t.trait([(x, 22), (y, 40)], .7, (104, 26, 34)) for x, y in ((35, 33), (45, 47))]
    for x, k, r_ in ((21, (240, 214, 160), 0), (59, (214, 226, 228), 1)): t.rond(x, 24, 4.4, SOMBRE, 5.6); t.rond(x, 24, 3.7, k, 4.9); t.trait([(x-2.7, 22+r_*.8), (x-1, 22.6-r_*.8)], 1.3, SOMBRE); t.trait([(x+2.7, 22+r_*.8), (x+1, 22.6-r_*.8)], 1.3, SOMBRE); t.d.chord(((x-2.2)*S, (24.6+r_*1.2)*S, (x+2.2)*S, (28.4+r_*1.2)*S), *((0, 180) if not r_ else (180, 360)), fill=SOMBRE); t.trait([(x-3.6, 20), (x, 18.6), (x+3.6, 20)], 1.4, VERTS[1])
    t.rect(0, 44, W, 58, (168, 116, 78)); [t.rect(0, y, W, y+.7, (126, 80, 54)) for y in (47, 51, 55)]
    k = t.perso(27, 56, 35, 1, 2, ((112, 128), (150, 172)), ((14, 0), (-16, -14)), (136, 44, 66), 1., barbe=True, masque=(232, 200, 150), manteau=(222, 170, 72)); c = k[2]; t.poly([(c[0]-2.6, c[1]-3), (c[0]-3, c[1]-6.6), (c[0]-1, c[1]-4.8), (c[0]+.6, c[1]-7.2), (c[0]+2, c[1]-4.8), (c[0]+4, c[1]-6.4), (c[0]+3.6, c[1]-2.8)], OR)
    f = t.perso(57, 57, 26, -1, 12, ((118, 140), (96, 128)), ((84, -70), (74, -76)), (86, 122, 150), .62, femme=True, masque=(240, 230, 214), voile=(58, 84, 116)); t.poly([(50, 57.6), (52, 51), (62, 50), (66, 57.6)], (86, 122, 150)); [t.trait([(56+q, 52), (54+q*1.7, 57)], .7, (58, 84, 116)) for q in (0, 3, 6)]
    t.trait([(41, 55.4), (46.4, 54.4)], 1.2, (206, 212, 216)); t.trait([(46.4, 53.2), (46.8, 55.8)], .9, OR); t.trait([(46.8, 54.4), (49, 54)], 1.1, TERRE); g = t.perso(12, 56, 27, 1, 4, ((60, 130), (30, 60)), ((8, 0), (-8, -6)), (74, 104, 84), 1., masque=(222, 190, 150)); t.perso(70, 53, 25, -1, 4, ((70, 150), (30, 60)), ((8, 0), (-8, -6)), (74, 104, 84), 1., masque=(222, 190, 150))
    t.cadre(VERTS, (VIOLET, ROUGE)); return t
def disque():
    t = Toile(9); t.colline(27, 7, (160, 186, 140), 2.2); stade(t); t.herbe(40, 58, (142, 164, 88), VERTS, 60); t.poly([(0, 58), (0, 50), (80, 46), (80, 58)], (222, 180, 124)); [t.rond(t.r.uniform(6, 74), t.r.uniform(51, 57), .6, (190, 142, 92)) for _ in range(26)]
    m = t.perso(26, 57, 35, 1, 44, ((20, 40), (-112, -96)), ((40, -22), (-8, -56)), (236, 226, 200), .26, torse=True, tete=-14); t.rond(*m[1], 3.9, SOMBRE); t.rond(*m[1], 3.2, OR); t.rond(*m[1], 1.1, TERRE)
    a = t.perso(53, 56, 34, 1, -10, ((92, 80), (-118, -150)), ((26, 6), (-22, -36)), ROUGE, .26, torse=True, peau=PEAU2, barbe=True); t.trait([(a[1][0]-10, a[1][1]+1.6), (a[1][0]+20, a[1][1]-3)], 1.1, SOMBRE); t.poly([(a[1][0]+19, a[1][1]-4.2), (a[1][0]+24, a[1][1]-3.8), (a[1][0]+19.4, a[1][1]-1.8)], (206, 212, 216))
    j = t.perso(69, 54, 25, -1, 0, ((96, 110), (20, 50)), ((6, 0), (-8, -4)), (112, 70, 122), 1., barbe=True, chev=(206, 200, 190)); t.d.ellipse(((j[0][0]-3.2)*S, (j[0][1]-3.4)*S, (j[0][0]+2)*S, (j[0][1]+1.8)*S), outline=VERTS[0], width=int(1.4*S)); amphore(t, 40, 57.6, 9); t.cadre(VERTS, (OR, OR)); return t
SCENES = [("printemps", printemps, "Mosaïque du printemps", "Spring Mosaic"), ("ete", ete, "Mosaïque de l'été", "Summer Mosaic"), ("automne", automne, "Mosaïque de l'automne", "Autumn Mosaic"), ("hiver", hiver, "Mosaïque de l'hiver", "Winter Mosaic"), ("labours", labours, "Mosaïque des labours", "Ploughing Mosaic"), ("village", village, "Mosaïque du village", "Village Mosaic"), ("course", course, "Mosaïque de la course", "Footrace Mosaic"), ("tragedie", tragedie, "Mosaïque de la tragédie", "Tragedy Mosaic"), ("disque", disque, "Mosaïque du disque", "Discus Mosaic")]
def cuite(nom, f):
    """La scene en texture : deux points par tesselle, un joint discret, des tons qui varient, quelques manques."""
    a = f().tesselles(); r = np.random.default_rng(sum(map(ord, nom))); a *= (.92+.15*r.random((H, W)))[..., None]; m = r.random((H, W)) < .006; a[m] = (170, 158, 138); o = np.kron(a, np.ones((2, 2, 1))); o[1::2] *= .93; o[:, 1::2] *= .95; return np.clip(o, 0, 255).astype(np.uint8)
if __name__ == "__main__":
    L = [Image.fromarray(cuite(n, f)) for n, f, *_ in SCENES if len(sys.argv) < 3 or n in sys.argv[2:]]; c = min(3, len(L)); k = 1 if len(L) > 3 else 1; q = 3.2 if len(L) > 3 else 5
    o = Image.new("RGB", (int(c*(W*2*q+8)), int(-(-len(L)//c)*(H*2*q+8))), (40, 40, 40)); [o.paste(im.resize((int(W*2*q), int(H*2*q)), 0), (int(i % c*(W*2*q+8)), int(i//c*(H*2*q+8)))) for i, im in enumerate(L)]; o.save(sys.argv[1])
