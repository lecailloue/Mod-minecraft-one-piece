"""Ce qui reveille le geolier : trois clefs pendues dans la prison, et la grande serrure sur l'estrade de l'arene (world/Cachots.java). Charge a la fin de ile23_vie.py."""
def fer_(c):   # du fer forge : des nuances, des coups, quelques rayures
    def f(r):
        k = .84+.20*dou(r, 8)+.13*dou(r, 4)+.07*r.random((32, 32))
        for _ in range(7): x, y, l = int(r.integers(32)), int(r.integers(32)), int(r.integers(3, 8)); X_ = (x+np.arange(l)) % 32; Y_ = (y+np.arange(l)//int(r.integers(1, 4))) % 32; k[Y_, X_] *= 1.16; k[(Y_+1) % 32, X_] *= .84
        return im2(c, np.clip(k, .4, 1.3))
    return f
add("fer_geolier", "texture", fer_((104, 86, 92)), "", ""); add("fer_clef", "texture", fer_((150, 120, 108)), "", ""); MAT.update(FJ="@fer_geolier", FK="@fer_clef")
CROC_ = "ps 4 9 14.4 12 15.4 16;AC 4.8 9.8 14 5.8 10.8 14.6;AC 10.2 13.6 14 11.2 14.6 14.6;AC 4.8 13.6 14 5.8 14.6 14.6;AC 10.2 9.8 14 11.2 10.8 14.6;NO 7.2 11.6 11.4 8.8 13 14.6;NO 7.2 13 11.4 8.8 14.4 12.6"
CLEF_ = "FK 5 7.4 12.2 6.4 13 13.4;FK 9.6 7.4 12.2 11 13 13.4;FK 6.4 11.6 12.2 9.6 13 13.4;FK 6.4 7.4 12.2 9.6 8.8 13.4;FK 6.4 6.4 12 9.6 7.6 13.6;FK 7.2 -1.6 12.2 8.8 6.6 13.4;OS 4.4 -1.4 12.2 7.3 0 13.4;OS 3.6 -.1 12.2 5 1.6 13.4;OS 4.4 1.6 12.2 7.3 3 13.4;OV 7 -2.2 12 9 -.6 13.6"
add("crochet_clef", "crochet", None, "Clef au mur", "Hanging Key", "stone", -1, tool="pickaxe", mur=True, el=CROC_+";"+CLEF_, vide=CROC_, bx=[[3, 0, 11, 13, 16, 16]])
def trou_(x): return f"OS {x-2.6} 8 3 {x+2.6} 17.4 4.2;OV {x-2} 8.6 2.7 {x+2} 16.8 3.4;NO {x-1.1} 12.8 2.5 {x+1.1} 15.2 3;NO {x-.55} 9.8 2.5 {x+.55} 12.9 3"
def mise_(x): return f"OS {x-.7} 13.2 -2 {x+.7} 14.6 3.4;OV {x-2.8} 11 -3.2 {x-1.4} 16.8 -1.8;OV {x+1.4} 11 -3.2 {x+2.8} 16.8 -1.8;OV {x-1.4} 15.4 -3.2 {x+1.4} 16.8 -1.8;OV {x-1.4} 11 -3.2 {x+1.4} 12.4 -1.8"
def chaine_bloc(x, y0, y1, z=8): return ";".join(f"NO {x-1.5} {y} {z-.6} {x+1.5} {y+3.4} {z+.6}" if i % 2 else f"NO {x-.6} {y} {z-1.5} {x+.6} {y+3.4} {z+1.5}" for i, y in enumerate(np.arange(y0, y1, 2.6).round(1)))
add("serrure_geolier", "serrure", None, "Grande serrure du geôlier", "Jailer's Great Lock", "stone", -1, tool="pickaxe", light=5, bx=[[1, 0, 2, 16, 30, 14]], clefs=[mise_(x) for x in (24.4, 16, 7.6)],
    el="pf 0 0 1 32 3 15;pf 1.4 3 2.4 30.6 4.6 13.6;FJ 3 4.6 4.2 29 21 12;NO 2.4 4.6 3.8 5 21.4 12.4;NO 27 4.6 3.8 29.6 21.4 12.4;NO 5 18.6 3.8 27 21.4 12.4;NO 5 4.6 3.8 27 7 12.4;"+";".join(f"AG {x} {y} 3.2 {x+1.4} {y+1.4} 4" for x in (3, 27.6) for y in (5.4, 12, 19.2))+";"+";".join(trou_(x) for x in (7.6, 16, 24.4))+";FK 7 21.4 6 10.6 29 10;FK 21.4 21.4 6 25 29 10;FK 8.2 27.4 5.8 23.8 31.6 10.2;NO 6.4 21.4 5.4 11.2 23 10.6;NO 20.8 21.4 5.4 25.6 23 10.6;"+chaine_bloc(1.5, 2.8, 20)+";"+chaine_bloc(30.5, 2.8, 20))
exec(open("tools/ile23_squelettes.py", encoding="utf-8").read())   # les morts de la prison et du vieux chateau
