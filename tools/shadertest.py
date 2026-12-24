"""Prepare un essai avec des shaders : telecharge Sodium, Iris et deux packs connus depuis Modrinth, dans le dossier de jeu donne.

python3 tools/shadertest.py run    -> ecrit les noms des packs, un par ligne. Rien de tout cela n'entre dans le mod ni dans le depot.
Les versions d'Iris et de Sodium sont fixees : les plus recentes demandent un NeoForge plus recent que celui du mod.
"""
import json, os, sys, urllib.parse, urllib.request
JEU = sys.argv[1] if len(sys.argv) > 1 else "run"
API = "https://api.modrinth.com/v2/"
def lire(url): return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "lecailloue/Mod-minecraft-one-piece (essai)"}), timeout=60).read()
def versions(projet, **filtre): return json.loads(lire(API + f"project/{projet}/version?" + "&".join(f"{k}={urllib.parse.quote(json.dumps(v))}" for k, v in filtre.items())))
def poser(v, dossier):
    f = next((x for x in v["files"] if x["primary"]), v["files"][0]); os.makedirs(os.path.join(JEU, dossier), exist_ok=True)
    open(os.path.join(JEU, dossier, f["filename"]), "wb").write(lire(f["url"])); print(v["version_number"], f["filename"], file=sys.stderr); return f["filename"]
iris = next(v for v in versions("iris", loaders=["neoforge"], game_versions=["1.21.1"]) if v["version_number"].startswith("1.8.12"))
poser(iris, "mods")
besoin = next((d["version_id"] for d in iris["dependencies"] if d.get("version_id")), None)
poser(json.loads(lire(API + "version/" + besoin)) if besoin else next(v for v in versions("sodium", loaders=["neoforge"], game_versions=["1.21.1"]) if "0.6.13" in v["version_number"]), "mods")
for p in ("complementary-unbound", "bsl-shaders"):
    nom = poser(versions(p, loaders=["iris"])[0], "shaderpacks"); print(nom)
    # l'ordinateur d'essai n'a pas de carte graphique : des ombres plus legeres
    open(os.path.join(JEU, "shaderpacks", nom + ".txt"), "w").write("shadowMapResolution=1024\nshadowDistance=64.0\n")
