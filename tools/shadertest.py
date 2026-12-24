"""Prepare un essai avec des shaders : telecharge Sodium, Iris et deux packs connus depuis Modrinth, dans le dossier de jeu donne.

python3 tools/shadertest.py run    -> ecrit les noms des packs, un par ligne. Rien de tout cela n'entre dans le mod ni dans le depot.
"""
import json, os, sys, urllib.parse, urllib.request
JEU = sys.argv[1] if len(sys.argv) > 1 else "run"
def lire(url): return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "lecailloue/Mod-minecraft-one-piece (essai)"}), timeout=60).read()
def dernier(projet, dossier, **filtre):
    q = "&".join(f"{k}={urllib.parse.quote(json.dumps(v))}" for k, v in filtre.items())
    for v in json.loads(lire(f"https://api.modrinth.com/v2/project/{projet}/version?{q}")):
        f = next((x for x in v["files"] if x["primary"]), v["files"][0]); os.makedirs(os.path.join(JEU, dossier), exist_ok=True); open(os.path.join(JEU, dossier, f["filename"]), "wb").write(lire(f["url"])); print(projet, v["version_number"], f["filename"], file=sys.stderr); return f["filename"]
    raise SystemExit(f"rien pour {projet}")
for p in ("sodium", "iris"): dernier(p, "mods", loaders=["neoforge"], game_versions=["1.21.1"])
for p in ("bsl-shaders", "complementary-unbound"): print(dernier(p, "shaderpacks", loaders=["iris"]))
