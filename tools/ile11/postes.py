"""Les postes des habitants (src/main/resources/onepiece_habitants.json, lu par world/Habitants.java) : chacun pres de son atelier, de son etal ou de ce qu'il garde, sur une case ou l'on arrive a pied depuis la grande place."""
import json, numpy as np
AUB, BOU, THE, PEC, LOG, FOR, PAIN, POT, HER, TAI, EQU, CAP, ENT, RES, LIB = range(15)
# (qui, ou, rayon de promenade) ; ou : (x, z, y) ou (metier de la maison, rang) ; les gardes bougent peu, les flaneurs beaucoup
POSTES = [
    # le marche du nord : cinq etals en rond autour de la fontaine
    ("paysan", (640, -121, 68), 6), ("poissonniere", (634, -119, 68), 5), ("boulangere", (PAIN, 1), 6), ("epiciere", (627, -121, 68), 6), ("fleuriste", (634, -139, 68), 7), ("vigneron", (644, -133, 68), 7), ("apiculteur", (625, -133, 68), 7), ("marchand", (630, -127, 68), 16),
    ("forgeron", (FOR, 0), 5), ("armuriere", (EQU, 0), 6), ("cuisinier", (RES, 0), 6), ("herboriste", (HER, 1), 6), ("tisserande", (640, -170, 68), 8), ("dame", (636, -104, 68), 18), ("garde", (633, -100, 68), 4), ("voyageur", (636, -84, 68), 14), ("menuisier", (ENT, 0), 6), ("verrier", (LIB, 1), 7), ("theiere", (THE, 1), 6),
    # le temple du nord
    ("pretresse", (582, -133, 87), 7), ("servante", (577, -122, 87), 9), ("servante", (598, -133, 69), 8),
    # la grande place et la rue du parc
    ("ancien", (612, 27, 67), 6), ("mosaiste", (621, 20, 67), 7), ("aventurier", (628, 30, 67), 18), ("marchand", (606, 14, 67), 14), ("garde", (600, 6, 67), 4), ("garde", (632, 14, 66), 4), ("theiere", (THE, 0), 6), ("cuisinier", (AUB, 0), 6), ("philosophe", (560, 74, 84), 10), ("papetier", (566, 68, 84), 7), ("fleuriste", (604, -30, 71), 8),
    # le village en gradins
    ("boulangere", (PAIN, 0), 5), ("herboriste", (HER, 0), 5), ("teinturiere", (533, -6, 93), 6), ("tisserande", (TAI, 0), 5), ("potier", (POT, 0), 5), ("paysan", (546, 24, 84), 8), ("voyageur", (533, 28, 93), 12), ("poissonniere", (PEC, 0), 5),
    # la place haute, le pont aux deux tours, le palais, l'observatoire
    ("sculptrice", (490, 25, 119), 6), ("architecte", (484, 4, 119), 9), ("horloger", (479, 12, 119), 7), ("philosophe", (488, 14, 119), 12), ("garde", (482, -10, 119), 3), ("garde", (486, -28, 119), 3), ("garde", (484, 66, 133), 3), ("garde", (484, 74, 133), 3), ("capitaine", (486, 70, 133), 5), ("guerriere", (477, 56, 133), 7), ("dame", (477, 86, 133), 9), ("dame", (490, 60, 125), 10), ("servante", (437, 70, 133), 9),
    ("astronome", (456, -58, 141), 8), ("guerriere", (483, -60, 119), 7),
    # le port
    ("pecheur", (668, 102, 66), 7), ("pecheur", (648, 112, 66), 6), ("pecheur", (664, 78, 66), 6), ("poissonniere", (PEC, 1), 5), ("charpentier", (647, 90, 66), 7), ("menuisier", (ENT, 1), 7), ("capitaine", (CAP, 0), 6), ("aventurier", (646, 100, 66), 20), ("marchand", (644, 122, 66), 14), ("garde", (646, 66, 66), 4), ("garde", (650, 136, 66), 5), ("voyageur", (AUB, 1), 12), ("horloger", (700, 137, 66), 5),
    # le faubourg du sud et le theatre
    ("potier", (POT, 1), 6), ("vigneron", (AUB, 2), 7), ("theiere", (THE, 2), 6), ("apiculteur", (590, 100, 68), 8), ("paysan", (585, 122, 68), 9), ("philosophe", (624, 166, 71), 9), ("architecte", (620, 146, 71), 9), ("forgeron", (606, 82, 67), 6), ("epiciere", (607, 104, 67), 8), ("charpentier", (612, 136, 69), 8),
]
def place(bits, donnees=None):
    if donnees is None:
        from moteur import V, H, X0, Z0, N, NY, Y0; from maisons import MAISONS
    else: H, X0, Z0, N, NY, Y0, MAISONS = donnees
    i, j = np.mgrid[0:N, 0:N]; pris, L, compte = [], [], {}
    def niveau(y):   # le sol le plus haut ou l'on marche, a trois blocs pres de cette hauteur (un ponton passe au-dessus de l'eau)
        s = (slice(400-X0, 740-X0), slice(-240-Z0, 240-Z0)); G = np.full((N, N), -99); base = (i[s]*N+j[s])*NY
        for h in range(y-4, y+3): k = base+h-Y0; m = (bits[k >> 3] >> (k & 7)) & 1 > 0; G[s][m] = h
        return G
    niveaux = {}
    maisons = {}; [maisons.setdefault(m[0], []).append(m) for m in sorted(MAISONS, key=lambda m: 0) if m[1] > 400 and abs(m[2]) < 230]
    for qui, ou, rayon in POSTES:
        if len(ou) == 2: m = maisons[ou[0]][ou[1]]; x, z, y = m[1], m[2], m[3]
        else: x, z, y = ou
        bon = None; G = niveaux.setdefault(y, None); G = niveaux[y] = niveau(y) if G is None else G; H_ = H; H = G; R = G > -99
        for r in range(0, 11):
            for a in range(x-r, x+r+1):
                for b in range(z-r, z+r+1):
                    if max(abs(a-x), abs(b-z)) != r: continue
                    p, q = a-X0, b-Z0; h = int(H[p, q])
                    if not R[p, q] or abs(h+1-y) > 3 or any(np.hypot(a-c, b-d) < 3.4 for c, d in pris): continue
                    s = (slice(p-2, p+3), slice(q-2, q+3)); libre = int((R[s] & (np.abs(H[s]-h) <= 1)).sum()); t = (slice(p-1, p+2), slice(q-1, q+2))
                    if libre < 15 or (R[t] & (np.abs(H[t]-h) <= 1)).sum() < 7: continue
                    c = np.hypot(a-x, b-z)-.05*libre
                    if bon is None or c < bon[0]: bon = (c, a, h+1, b)
            if bon and r >= 2: break
        if bon is None: print("  PAS DE POSTE :", qui, ou, (x, y, z)); H = H_; continue
        H = H_; pris.append((bon[1], bon[3])); compte[qui] = compte.get(qui, 0)+1; L.append(dict(qui=qui, x=bon[1], y=bon[2], z=bon[3], r=rayon))
    print("postes des habitants :", len(L), "sur", len(POSTES), ";", len(compte), "metiers"); json.dump(L, open("src/main/resources/onepiece_habitants.json", "w"), separators=(",", ":")); return L
if __name__ == "__main__":   # essai, sur l'ile gardee de cote
    Z = np.load("/tmp/hab/ile.npz"); X0, Z0, N, NY, Y0 = map(int, Z["k"]); L = place(Z["bits"], (Z["H"].astype(int), X0, Z0, N, NY, Y0, json.load(open("/tmp/hab/maisons.json")))); print(*[(p["qui"], p["x"], p["y"], p["z"]) for p in L], sep=" ")
    from PIL import Image, ImageDraw; H = Z["H"].astype(int); a, b, c, d = 420, -210, 730, 200; h = H[a-X0:c-X0, b-Z0:d-Z0]; g = np.clip((h-60)*2.2+60, 0, 235).astype(np.uint8); i, j = np.mgrid[a-X0:c-X0, b-Z0:d-Z0]; k = (i*N+j)*NY+h-Y0; R = (Z["bits"][k >> 3] >> (k & 7)) & 1 > 0; im = np.stack([g, np.where(R, 230, g), g], 2); im = Image.fromarray(im.transpose(1, 0, 2)).resize((930, 1230), 0); D = ImageDraw.Draw(im); [D.ellipse([(p["x"]-a)*3-5, (p["z"]-b)*3-5, (p["x"]-a)*3+5, (p["z"]-b)*3+5], fill=(230, 40, 40)) for p in L]; im.save("/tmp/hab/postes.png")
