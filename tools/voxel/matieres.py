"""Matieres ajoutees a celles du kit : sable, gres, poussiere, vent de sable (decoupe), or, foudre bleue et jaune, nuage d'orage, eau."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit"))
import numpy as np, math, pg, pm
from pg import hx, rampf, mix, vn, sm, jag, pdist, h2, seed
SND = hx('4e2f12 734a22 99693a bb8a4c d3a864 e5c282 f1d7a0 f9e8c4 fffbec'); GRS = hx('341c0c 55311a 7a4a28 9e683a bb8650 d1a26c e4be90 f3d9b6 fff3de'); POU = hx('33271a 4d3b28 685138 846a4c a08464 b99f80 d0b99c e4d3ba f6ecdc')
GLD = hx('3c1a04 683408 985810 c88420 e8ac34 f8cc50 ffe47c fff4b0 fffde4'); ELC = hx('030a30 08206c 1040b4 1c70ec 3ca4ff 70ccff ace6ff e0f8ff ffffff'); YEL = hx('5a2c00 a05c00 dc9400 ffc01c ffda48 ffec7c fff6b0 fffce0 ffffff'); CLD = hx('0e1222 1a2138 2b3552 425070 607094 8292b6 a8b6d4 d0daee f6f9ff')
WAT = hx('04183c 0a3470 1258a8 1c80d8 38a8f4 68c8ff a0e2ff d4f4ff ffffff'); CAC = hx('0c2410 16401c 22602a 34803a 50a04c 74bc62 9cd486 c6e8b2 ecfae0'); BOI = hx('1e1008 38200e 543218 724826 906038 ac7a4c c69664 dcb486 f2d8b4'); OS = hx('4a3c2c 6e5c46 948064 b4a084 cebc9e e0d2b6 eee4cc f8f2e2 fffdf6'); TOI = hx('5c4a34 82704e a8966e c6b68e dccfac ebe2c6 f5efdc fcf9ee ffffff')
# matiere : (matiere du kit, palette, ce qu'elle remplace, brille ?)
TEINTE = dict(or_=('plate', GLD, 'plate', 0), or_s=('mid', GLD, 'mid', 0), or_b=('bronze', GLD, 'bronze', 0), bois=('leather', BOI, 'leather', 0), toile=('shirt', TOI, 'shirt', 0), peau=('shirt', OS, 'shirt', 0), cactus=('leather', CAC, 'leather', 0), os=('mid', OS, 'mid', 0), fer=('mid', pm.RP['mid'], 'mid', 0),
              e_plate=('plate', ELC, 'plate', 1), e_dark=('mid', ELC, 'mid', 1), j_plate=('plate', YEL, 'plate', 1), dore=('ring', pm.WRM, 'VIO', 0))
for k in ('vio', 'ring', 'bolt', 'beam', 'strip', 'eye', 'core'): TEINTE['e_'+k] = (k, ELC, 'VIO', 0); TEINTE['j_'+k] = (k, YEL, 'VIO', 0); TEINTE['a_'+k] = (k, pm.WRM, 'VIO', 0)
TEINTE['e_spk'] = ('spk', ELC, 'STL', 1); TEINTE['j_spk'] = ('spk', YEL, 'STL', 1); TEINTE['g_spk'] = ('spk', GRS, 'STL', 0); TEINTE['o_spk'] = ('spk', GLD, 'STL', 0); TEINTE['s_spk'] = ('spk', SND, 'STL', 0); TEINTE['j_spark'] = ('spark', YEL, 'WRM', 0); TEINTE['eau'] = ('beam', WAT, 'VIO', 0)
pg.ALPHA |= {'vent_s', 'e_spk', 'j_spk', 'g_spk', 'o_spk', 's_spk', 'voile_e'}
pg.NOSOLID |= {'vent_s', 'voile_e', 'eau', 'dore'}|{a+k for a in ('e_', 'j_', 'a_') for k in ('ring', 'bolt', 'beam', 'spk')}|{'g_spk', 'o_spk', 's_spk'}
KIT = pm.paint
def paint(b, f, X):
    m = b.mat
    if m in TEINTE:
        base, pal, ou, brille = TEINTE[m]; b.mat = base; garde = pm.RP[ou] if ou in pm.RP else getattr(pm, ou)
        if ou in pm.RP: pm.RP[ou] = pal
        else: setattr(pm, ou, pal)
        try: col, al, gl = KIT(b, f, X)
        finally:
            b.mat = m
            if ou in pm.RP: pm.RP[ou] = garde
            else: setattr(pm, ou, garde)
        return col, al, (np.ones_like(gl) if brille else gl)
    if m not in ('sable', 'gres', 'pous', 'vent_s', 'nuage', 'voile_e'): return KIT(b, f, X)
    p = b.p; sd = seed(b.name)+ord(f); U, V, w, h, A = X['U'], X['V'], X['w'], X['h'], X['ao']; sh = U.shape; al = np.ones(sh); gl = np.zeros(sh); iu, iv = X['iu'], X['iv']; aot = np.clip((A-.20)/.62, 0, 1); one = np.full(sh, sd); nz = h2(iu, iv, one)-.5; n2 = vn(U, V, 1., sd)-.5; n4 = vn(U, V, 2.8, sd+5)-.5; dk, lt = p.get('dk', 0.), p.get('lt', 0.); ny = float(X['n'][1]); fc = 1.3*max(ny, 0)-1.5*max(-ny, 0); px = 1/b.den+.02; eT, eB, eS = V, h-V, np.minimum(U, w-U)
    if m in ('sable', 'gres', 'pous'):
        # couches de sable qui se suivent d'un cube a l'autre
        Q = X['P']; e = p.get('couche', 1.9); q = Q[..., 1]/e+.75*(vn(Q[..., 0]+400, Q[..., 2]+400, 5., 3)-.5)+.35*(vn(Q[..., 0]+90, Q[..., 1]+90, 2.2, 4)-.5); k = np.floor(q); fr = q-k; ton = h2(k, k*0, np.full(sh, 7))-.5; s = {'sable': 5.0, 'gres': 4.5, 'pous': 4.4}[m]-dk+lt+fc+1.5*ton+1.0*n4+.7*n2+.55*nz+(.5-V/h)*.7
        if abs(ny) < .75: s = np.where(fr < .16, s-.95, np.where(fr > .86, s+.45, s))
        g = h2(iu, iv, np.full(sh, sd+21)); s = np.where(g > .965, s-1.1, np.where(g < .03, s+.9, s))
        if min(w, h) > .9: s = np.where(eT < px, s+1.5, s); s = np.where((eS < px) & (eT >= px), s+.8, s); s = np.where((eB < px) & (eT >= px), s-.7, s)
        if m == 'gres' and max(w, h) > 5 and min(w, h) > 2.5:
            r = np.random.RandomState(sd)
            for _ in range(1+int(w*h > 60)):
                L = jag([(r.uniform(.1, .9)*w, 0), (r.uniform(.2, .8)*w, h*.5), (r.uniform(.1, .9)*w, h)], r, 1.1); d = pdist(U, V, L); s = np.where(d < .2, s-2.1, np.where(d < .45, s+.5, s))
        for c in p.get('fente', {}).get(f, []): d = pdist(U, V, jag([(a*w, c_*h) for a, c_ in c], np.random.RandomState(sd+1), 1.)); I = d < .34; s = np.where((d >= .34) & (d < .7), s-1.3, s); gl = np.where(I, 1., gl)
        col = rampf(dict(sable=SND, gres=GRS, pous=POU)[m], s*(.50+.50*aot))
        if gl.any(): col = np.where(gl[..., None] > 0, rampf(pm.WRM, 5.4+1.2*n2), col)
    elif m == 'vent_s':                                                 # filets de sable emportes : dechiquetes, plus denses au milieu
        d = p.get('d', .5); t = .62*vn(U*.20+7, V*1.25, 1., sd)+.38*vn(U*.5+3, V*2.1, 1., sd+9); bout = np.clip(1.7*np.minimum(U, w-U)/max(w, .1), 0, 1); bord = np.clip(2.2*np.minimum(V, h-V)/max(h, .1), 0, 1); al = (t > .84-d*bout*(.35+.65*bord)).astype(float); s = 5.2+2.6*(t-.5)+.6*nz+.6*fc+lt-dk; col = rampf(SND, s)
    elif m == 'nuage':                                                  # nuage d'orage : bosses douces, clair dessus, sombre dessous, veines de foudre
        v = vn(U, V, 3.4, sd+2); s = 4.3-dk+lt+2.0*max(ny, 0)-1.8*max(-ny, 0)+(.55-V/h)*1.5*(abs(ny) < .8)+1.3*(sm(.30, .72, v)-.5)+.7*n2+.22*nz; s = np.where((v > .46) & (v < .54), s-.5, s); s = np.where(eT < px, s+.5, s); s = np.where((eS < px*.9) & (eT >= px), s+.25, s); col = rampf(CLD, s*(.55+.45*aot))
        r = np.random.RandomState(sd)
        for _ in range(int(p.get('veine', 0)+r.rand()*.99) if min(w, h) > 1.6 else 0):
            a, c = (0, r.uniform(.15, .85)*h), (w, r.uniform(.15, .85)*h)
            if h > w*1.3: a, c = (r.uniform(.15, .85)*w, 0), (r.uniform(.15, .85)*w, h)
            d = pdist(U, V, jag([a, ((a[0]+c[0])/2+r.uniform(-.2, .2)*w, (a[1]+c[1])/2+r.uniform(-.2, .2)*h), c], r, 1.05)); col = mix(col, np.broadcast_to(ELC[3], col.shape), .75*np.clip(1-(d-.25)/.75, 0, 1)); c1 = d < .30; col = np.where(c1[..., None], rampf(ELC, 6.6+1.2*(d < .14)), col); gl = np.where(d < .55, 1., gl)
    else:                                                               # voile electrique dechiquete
        d = p.get('d', .5); t = .6*vn(U*.3+7, V*.9, 1., sd)+.4*vn(U*.9, V*1.7, 1., sd+9); al = (t > .80-d*np.clip(2*np.minimum(U, w-U)/w, 0, 1)*np.clip(2*np.minimum(V, h-V)/h, 0, 1)).astype(float); col = rampf(ELC, 4.4+4.*(t-.45)+lt); gl = np.ones(sh)
    return col, al, gl
pm.paint = paint
