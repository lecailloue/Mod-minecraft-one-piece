"""Les squelettes de la prison et du vieux chateau (sculptes par tools/vege/squelettes.py, maillages/squelette_*.bin). Charge a la fin de ile23_geolier.py."""
for n, fr, en, bx in (("assis", "Squelette assis", "Sitting Skeleton", [3, 0, 1, 13, 14, 15]), ("accoude", "Squelette casqué", "Helmeted Skeleton", [1, 0, 1, 15, 14, 15]), ("plastron", "Soldat tombé", "Fallen Soldier", [0, 0, 0, 16, 6, 16]),
        ("recroqueville", "Squelette au bouclier brisé", "Skeleton with a Broken Shield", [0, 0, 1, 16, 8, 15]), ("cotte", "Squelette en cotte de mailles", "Chainmail Skeleton", [0, 0, 0, 16, 5, 16]), ("ossements", "Ossements épars", "Scattered Bones", [1, 0, 1, 15, 8, 15]),
        ("roi", "Roi déchu", "Fallen King", [0, 0, 0, 16, 7, 16]), ("heaume", "Chevalier au heaume", "Helmed Knight", [2, 0, 1, 14, 15, 15]), ("sanglier", "Mercenaire tombé", "Fallen Mercenary", [0, 0, 0, 16, 14, 16])):
    add("squelette_"+n, "squelette", None, fr, en, "stone", .6, tool="pickaxe", bx=[bx])
exec(open("tools/ile23_tapis.py", encoding="utf-8").read())   # le vieux tapis des ruines
