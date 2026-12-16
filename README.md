# Mod One Piece (mod de fan, non officiel)

Pour **Minecraft Java 1.21.1** avec **NeoForge 21.1**.

## Installer

1. Installer NeoForge 1.21.1.
2. Télécharger le fichier `.jar` sur la branche [`ci-results`](../../tree/ci-results).
3. Le mettre dans le dossier `mods`.

## Bara Bara no Mi

**Obtenir le fruit** : onglet créatif « Mod One Piece », commande `/fruit donner`, ou à l'établi :

| | | |
|---|---|---|
| Éclat d'améthyste | Teinture rouge | Éclat d'améthyste |
| Teinture rouge | Pomme dorée | Teinture rouge |
| Éclat d'améthyste | Teinture rouge | Éclat d'améthyste |

**Touches** : `B` choisir la technique, `V` la lancer (modifiables dans les options).

| Technique | Effet | Recharge |
|---|---|---|
| Bara Bara Ho | Poing volant | 1,5 s |
| Chi wo Hau Bara Bara Ho | La main rampe, attrape et immobilise 3 s | 5 s |
| Bara Bara Senbei | Les pieds partent en disques tournoyants | 4 s |
| Bara Bara Festival | Le corps se disperse et frappe tout autour | 12 s |
| Kuchu Kirimomi Dai Circus | Saisit, soulève et écrase au sol | 10 s |
| Bara Bara Car | Se transforme en véhicule rapide (activer / désactiver) | 1 s |
| Esquive en morceaux | Bond en arrière (en avant si accroupi), bref instant invulnérable | 2,5 s |
| Désarmement | Fait tomber l'arme de la cible | 8 s |
| Flottaison | Flotte jusqu'à 5 blocs, les pieds restent au sol | 1 s |

**Passifs** : immunité aux lames (épées, haches, houes, cisailles), dégâts de chute réduits de 80 %,
25 % de chances d'esquiver les autres attaques.

**Faiblesses** : explosions, golems de fer, masses et coups de poing de joueurs font 50 % de dégâts en plus.
Dans l'eau profonde ou près du granit marin, les pouvoirs sont bloqués et le joueur coule.

**Granit marin** : 4 éclats de prismarine dans les coins, 4 lingots de fer sur les côtés, de la pierre au centre.

## Développement

`tools/resources.py` génère les textures et les fichiers JSON. Chaque envoi sur `main` compile le mod,
lance un test automatique et publie le résultat sur la branche `ci-results`.
