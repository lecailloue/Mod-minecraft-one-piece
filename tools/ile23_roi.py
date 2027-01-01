"""La couronne du roi dechu sur son coussin, dans la crypte (world/CoussinCouronne.java, TroneRoi.java), et les matieres de ses objets. Charge a la fin de ile23_vie.py ; la couronne qu'on porte et l'epee sont faites dans aventure.py."""
ROI_OBJ = json.load(open("tools/ile23/roi_objets.json"))
def _rubis(r): y, x = np.mgrid[0:16, 0:16]; d = np.maximum(np.abs(x-7.5), np.abs(y-7.5))/7.5; haut = (y+x) < 15; k = np.where(d < .35, 1.0, np.where(haut, .92-.25*d, .55-.18*d))+.05*(r.random((16, 16))-.5); c = np.clip(np.array((236, 48, 62.))*k[..., None]+np.where(d < .35, 34, 0)[..., None], 0, 255); return np.concatenate([c, np.full((16, 16, 1), 255.)], -1).astype(np.uint8)
def _acier(c):
    def f(r):
        k = 1+.07*dou(r, 8)+.07*dou(r, 4)+.05*(r.random((32, 32))-.5)
        for _ in range(12): x, y, l, h = int(r.integers(32)), int(r.integers(32)), int(r.integers(3, 9)), int(r.integers(2, 7)); k[y:y+h, x:x+l] *= r.uniform(.90, 1.08)
        return im2(c, np.clip(k, .5, 1.3))
    return f
add("rubis_taille", "texture", _rubis, "", ""); add("acier_roi", "texture", _acier((190, 174, 177)), "", ""); add("acier_roi_sombre", "texture", _acier((96, 82, 90)), "", ""); add("noir_roi", "texture", lambda r: im2((58, 36, 34), .9+.2*dou(r, 4)), "", ""); MAT.update(rT="@rubis_taille")
TEX_ROI = {"or": ID+"block/ville/or_vif", "or2": ID+"block/ville/or_sombre", "rubis": ID+"block/ville/rubis_taille", "noir": ID+"block/ville/noir_roi", "acier": ID+"block/ville/acier_roi", "acier2": ID+"block/ville/acier_roi_sombre"}
def paves_roi(quoi, k, ox, oy, oz):
    """Les paves de la couronne ou de l'epee, mis a l'echelle k et poses la."""
    E = []
    for m, x0, y0, z0, x1, y1, z1 in ROI_OBJ[quoi]:
        a = [round(ox+x0*k, 2), round(oy+y0*k, 2), round(oz+z0*k, 2)]; b = [round(ox+x1*k, 2), round(oy+y1*k, 2), round(oz+z1*k, 2)]; w, h, p = [b[i]-a[i] for i in range(3)]; u = (x0*3.1+y0*1.7) % 5; v = (y0*2.3+z0) % 5; f_ = lambda l, t: [0, 0, 16, 16] if m == "rubis" else [round(u, 2), round(v, 2), round(min(16, u+max(1, min(10, l))), 2), round(min(16, v+max(1, min(10, t))), 2)]
        E.append({"from": a, "to": b, "faces": {**{f: {"texture": "#"+m, "uv": f_(w, h)} for f in ("north", "south")}, **{f: {"texture": "#"+m, "uv": f_(p, h)} for f in ("east", "west")}, **{f: {"texture": "#"+m, "uv": f_(w, p)} for f in ("up", "down")}}, **({"neoforge_data": {"block_light": 12, "sky_light": 15}} if m == "rubis" else {})})
    return E
add("coussin_couronne", "coussin", None, "Couronne du roi sur son coussin", "King's Crown on its Cushion", "stone", -1, tool="pickaxe", light=6, bx=[[1, 0, 1, 15, 14, 15]],
    el="pf 1 0 1 15 2.4 15;fm 2.4 2.4 2.4 13.6 4 13.6;pf 4 4 4 12 8.4 12;fm 2.6 8.4 2.6 13.4 10 13.4;OV 2 9.8 2 14 10.6 14;ru 2.6 10.6 2.6 13.4 13.2 13.4;ru 3.4 13.2 3.4 12.6 13.9 12.6;OV 1.8 10.2 1.8 3.4 12 3.4;OV 12.6 10.2 1.8 14.2 12 3.4;OV 1.8 10.2 12.6 3.4 12 14.2;OV 12.6 10.2 12.6 14.2 12 14.2")
# ------------------------------------------------------------------ la garde d'honneur : des chevaliers de pierre, un genou a terre, les mains sur leur epee plantee ; et la banniere du roi
def chevalier_():
    L = ["pf 3.2 0 7 8 2.6 14.8", "fm 3.8 0 12.4 7.6 2 16", "pf 3.4 2 8.2 7.8 7 13.2",   # le genou par terre, la jambe couchee
         "pf 9 0 2.6 13.2 2.2 8.6", "pf 9.4 2 3.8 12.8 8.4 7.6", "pf 8.8 7.4 3.4 13.4 10.4 12.6", "pf 9.2 6.6 2.8 13 9 4.2",   # l'autre pied, son genou leve
         "pf 3.6 7 7.2 12.8 10.4 13.4", "pf 3.2 10 6.2 13 18.6 12.8", "fm 3.8 12 5.4 12.4 17.6 6.4", "pf 2.6 9.6 6 13.6 10.8 13.2",   # le bassin, le torse, la ceinture
         "pf .4 15 6.4 4.2 20 12.6", "pf 12 15 6.4 15.8 20 12.6", "fm 0 18.4 6 4.4 19.6 13", "pf 11.8 18.4 6 16.2 19.6 13",   # les epaulieres
         "pf 1 11.4 3.4 4 16 9", "pf 12.2 11.4 3.4 15.2 16 9", "pf 3 11.6 .4 7.4 14.6 4", "pf 8.8 11.6 .4 13.2 14.6 4", "pf 5.6 11.4 -.8 10.6 15 2.6",   # les bras, les deux mains jointes
         "pf 4.8 18.4 4.6 11.4 25.4 11.2", "pf 4.2 21 4 12 22.4 11.8", "pf 5.4 25.2 5.2 10.8 26.8 10.6", "pf 7.3 18.6 3.8 8.9 27.6 11.4", "PN 5.2 22.5 4.3 7.2 23.5 4.8", "PN 9 22.5 4.3 11 23.5 4.8",   # le heaume, penche
         "fm 3 3 12.6 13.2 19.4 14.2", "pf 2.4 0 13.4 13.8 11 15.4",   # la cape de pierre
         "pf 7.2 -1 .1 9 9.8 1.5", "pf 6.6 -1 .3 9.6 9 1.3", "pf 4 9.6 0 12.2 11.2 1.7", "pf 7.4 11 .2 8.8 17 1.4", "pf 7 16.6 -.2 9.2 18.4 1.8"]   # l'epee
    return ";".join(L)
meuble("chevalier_agenouille", chevalier_(), "Chevalier agenouillé", "Kneeling Knight", "stone", bx=[[2, 0, 1, 14, 20, 15]], tool="pickaxe", hard=2)
def _sceau():
    """La couronne au-dessus de l'epee, pointe en bas."""
    m = np.zeros((46, 30), bool); m[9:15, 5:25] = True; m[11:13, 8:10] = m[11:13, 20:22] = False
    for x, h in ((5, 5), (9, 3), (14, 9), (19, 3), (23, 5)): m[9-h:9, x:x+2] = True
    m[6:9, 13:17] = True; m[11:13, 14:16] = False; m[18:22, 14:16] = True; m[22:25, 8:22] = True; m[25:42, 12:18] = True; m[27:42, 14:16] = False; m[42:44, 13:17] = True; m[44:46, 14:16] = True; m[32:34, 12:15] = False; return m
loque("loque_roi", 3, 7, RUBIS, _sceau(), 2, .10, sy=.36, fr="Bannière du roi déchu", en="Fallen King's Banner", trous=1, lamb=.30)
