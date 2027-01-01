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
